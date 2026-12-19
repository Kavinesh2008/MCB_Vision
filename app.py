"""Unified MCB-VISION engineering dashboard and virtual test station."""

from __future__ import annotations

import json
import math
import tempfile
from pathlib import Path
from datetime import datetime

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from controller import build_machine_state
from digital_twin import show_digital_twin
from history_store import append_history, load_history
from iec_engine import IECTestEngine
from report_generator import generate_report
from test_engine import run_test


ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "mcb_xgboost_model.pkl"
RATINGS = [0.5, 1, 2, 4, 6, 10, 16, 20, 25, 32, 40, 50, 63]
TYPES = ["B", "C", "D"]
POLES = ["SP", "SPN", "DP", "TP", "FP"]
SCENARIOS = ["NORMAL", "HIGH CURRENT", "DELAYED TRIP", "FAILED TRIP", "EXCESSIVE I2T", "ABNORMAL WAVEFORM"]
TRIP_TIMES = {"NORMAL": 0.005, "HIGH CURRENT": 0.006, "DELAYED TRIP": 0.015, "FAILED TRIP": 0.09, "EXCESSIVE I2T": 0.012, "ABNORMAL WAVEFORM": 0.005}

st.set_page_config(page_title="MCB-VISION | Virtual Test Platform", page_icon="⚡", layout="wide")


@st.cache_resource
def load_ai_bundle():
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


def init_state():
    if "current_result" not in st.session_state:
        st.session_state.current_result = None


def base_features(result):
    return {
        "rating": result["rating"], "voltage": result["voltage"],
        "frequency": result["frequency"], "resistance": result["resistance"],
        "inductance": result["inductance"], "reactance": result["reactance"],
        "impedance": result["impedance"], "power_factor": result["power_factor"],
        "test_multiplier": result["multiplier"], "test_current": result["test_current"],
        "peak_current": result["peak_current"], "rms_current": result["rms_current"],
        "trip_time": result["trip_time"], "i2t": result["i2t"],
    }


def add_ai_diagnostics(result, bundle):
    result["prediction"] = "UNAVAILABLE"
    result["confidence"] = 0.0
    result["probabilities"] = {}
    result["model_name"] = "Unavailable"
    if bundle is None:
        return result
    feature_order = bundle["feature_order"]
    row = base_features(result)
    features = pd.DataFrame([{name: row[name] for name in feature_order}], columns=feature_order)
    model = bundle["model"]
    encoder = bundle["label_encoder"]
    encoded = int(model.predict(features)[0])
    result["prediction"] = str(encoder.inverse_transform([encoded])[0])
    probabilities = model.predict_proba(features)[0]
    result["probabilities"] = {
        str(label): float(probability)
        for label, probability in zip(encoder.classes_, probabilities)
    }
    result["confidence"] = max(result["probabilities"].values(), default=0.0) * 100
    result["model_name"] = bundle.get("model_name", "XGBoostClassifier")
    return result


def style_page():
    st.markdown("""
    <style>
    :root{--bg:#090d12;--panel:#111a22;--panel2:#0d141a;--edge:#263440;--text:#edf3f8;--muted:#91a0ad;--orange:#ff9b32;--green:#42cc7b;--red:#ed6262;--amber:#f0b44f}
    .stApp{background:radial-gradient(ellipse at 55% -20%,#1a2a36 0%,#090d12 55%);color:var(--text)}
    .block-container{max-width:1580px;padding-top:1.35rem;padding-bottom:2.5rem}
    section[data-testid="stSidebar"]{background:#0c131a;border-right:1px solid #263440}
    .brand{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #263440;padding:5px 0 17px;margin-bottom:18px}
    .brand h1{margin:0;font-size:28px;letter-spacing:-1.2px}.brand h1 span{color:var(--orange)}
    .brand p{margin:4px 0 0;color:var(--muted);font-size:12px}.badge{border:1px solid #3a4a56;border-radius:99px;padding:7px 11px;color:#a8b7c2;font:10px ui-monospace,monospace;letter-spacing:1px}
    .section-title{font-size:20px;font-weight:750;letter-spacing:-.3px;margin:.25rem 0 .15rem}.section-sub{color:var(--muted);font-size:12px;margin:0 0 18px}
    div[data-testid="stMetric"]{background:linear-gradient(150deg,#121d26,#0d141a);border:1px solid #263440;border-radius:11px;padding:14px 16px}
    div[data-testid="stMetricLabel"]{color:#91a0ad}div[data-testid="stMetricValue"]{color:#edf3f8}
    .stButton>button,.stDownloadButton>button{border-radius:8px;border:1px solid #425461;background:linear-gradient(180deg,#17232d,#101820);color:#ecf2f6;font-weight:700;min-height:42px}
    .stButton>button:hover,.stDownloadButton>button:hover{border-color:var(--orange);color:white}
    .stButton button[kind="primary"]{background:linear-gradient(180deg,#ffad50,#ed8118);border-color:#ffad50;color:#17130e}
    .panel{background:linear-gradient(150deg,rgba(18,27,35,.96),rgba(12,18,24,.96));border:1px solid #263440;border-radius:12px;padding:16px 18px;margin:8px 0 14px}
    .small-muted{color:#95a3ae;font-size:12px;line-height:1.5}.status-pass{color:#42cc7b}.status-fail{color:#ed6262}.status-warn{color:#f0b44f}
    div[data-testid="stDataFrame"]{border:1px solid #263440;border-radius:9px;overflow:hidden}
    </style>
    """, unsafe_allow_html=True)


def section_heading(title, description=""):
    st.markdown(f"<div class='section-title'>{title}</div><div class='section-sub'>{description}</div>", unsafe_allow_html=True)


def engineering_metrics(config):
    xl = 2 * math.pi * config["frequency"] * config["inductance"]
    z = math.sqrt(config["resistance"] ** 2 + xl ** 2)
    pf = config["resistance"] / z if z else 0.0
    target = config["rating"] * config["multiplier"]
    return {"reactance": xl, "impedance": z, "power_factor": pf, "target_current": target, "peak_current": math.sqrt(2) * target}


def render_overview(history, result, bundle):
    section_heading("System overview", "Virtual short-circuit testing, engineering assessment and AI screening in one workspace.")
    df = pd.DataFrame(history)
    total = len(df)
    successful = int((df["Test Result"].astype(str) == "PASS").sum()) if total else 0
    abnormal = int((df["Test Result"].astype(str) == "ABNORMAL").sum()) if total else 0
    failures = int((df["Test Result"].astype(str) == "FAIL").sum()) if total else 0
    a, b, c, d = st.columns(4)
    a.metric("Tests recorded", total)
    b.metric("Successful", successful)
    c.metric("Abnormal", abnormal)
    d.metric("Failed response", failures)
    twin_state = result or build_machine_state({}, {"stage": "SYSTEM READY"})
    st.markdown("<div class='panel'><b>Station readiness</b><br><span class='small-muted'>Virtual station ready · K1 open · MCB ready · Python simulation available</span></div>", unsafe_allow_html=True)
    st.caption(f"AI screening model: {'XGBoost available' if bundle else 'Unavailable'} · Model output is advisory; the engineering workflow remains separate.")
    left, right = st.columns([1.05, 1])
    with left:
        st.markdown("#### Latest test")
        if result:
            st.write(f"**{result['test_id']}** · {result['scenario']} · {result['result']}")
            st.write(f"{result['rating']:g} A {result['mcb_type']} MCB · {result['voltage']} V · {result['test_current']:.1f} A target")
            st.write(f"AI: {result['prediction']} ({result['confidence']:.1f}%) · Engineering workflow: {result['iec_overall']}")
        elif total:
            st.write(f"**{df.iloc[-1]['Test ID']}** · {df.iloc[-1]['Scenario']} · {df.iloc[-1]['Test Result']}")
        else:
            st.info("No test has been run in this session yet.")
    with right:
        st.markdown("#### Recent test activity")
        if total:
            st.dataframe(df.tail(5).iloc[::-1][["Test ID", "Timestamp", "Scenario", "Test Result", "AI Prediction"]], use_container_width=True, hide_index=True)
        else:
            st.write("Run a virtual test to populate this activity list.")


def render_configuration(config, values):
    section_heading("MCB test configuration", "Review the selected protection device and calculated series R–L test circuit before starting.")
    a, b, c, d = st.columns(4)
    a.metric("Rated current", f"{config['rating']:g} A")
    b.metric("Characteristic", config["mcb_type"])
    c.metric("Poles", config["poles"])
    d.metric("Voltage / frequency", f"{config['voltage']} V · {config['frequency']} Hz")
    st.markdown("#### Electrical configuration summary")
    table = pd.DataFrame([
        ("Resistance, R", f"{config['resistance']:.4f} Ω"),
        ("Inductance, L", f"{config['inductance']:.5f} H"),
        ("Inductive reactance, XL = 2πfL", f"{values['reactance']:.4f} Ω"),
        ("Impedance, Z = √(R² + XL²)", f"{values['impedance']:.4f} Ω"),
        ("Power factor, PF = R/Z", f"{values['power_factor']:.4f}"),
        ("Test target, Irated × M", f"{values['target_current']:.2f} A"),
        ("Ideal peak reference, √2 × target", f"{values['peak_current']:.2f} A"),
        ("Frequency", f"{config['frequency']} Hz"),
        ("Selected scenario", config["scenario"]),
    ], columns=["Parameter", "Configured value"])
    st.dataframe(table, use_container_width=True, hide_index=True)
    if config["resistance"] <= 0 or config["inductance"] < 0 or config["voltage"] <= 0:
        st.error("Configuration validation failed. Set positive voltage and resistance, and non-negative inductance.")
    else:
        st.success("Configuration validated for the software simulation.")
    st.caption("Power factor is calculated from the selected R and L values; it is not entered independently.")


def run_and_store(config, bundle):
    result = run_test(
        rating=config["rating"], mcb_type=config["mcb_type"], poles=config["poles"],
        voltage=config["voltage"], frequency=config["frequency"], resistance=config["resistance"],
        inductance=config["inductance"], multiplier=config["multiplier"],
        trip_time=TRIP_TIMES[config["scenario"]], scenario=config["scenario"],
    )
    now = datetime.now().astimezone()
    result["test_id"] = f"MCB-{now:%Y%m%d%H%M%S}-{now.microsecond:06d}"
    result["timestamp"] = now.isoformat(timespec="seconds")
    iec = IECTestEngine(
        rating=result["rating"], test_current=result["test_current"], trip_time=result["trip_time"],
        i2t=result["i2t"], trip_detected=result["trip_detected"], simulation_result=result["result"],
    )
    result["iec_results"], result["iec_overall"] = iec.evaluate_test()
    add_ai_diagnostics(result, bundle)
    append_history(result)
    st.session_state.current_result = result


def render_live(config, bundle):
    section_heading("Live testing & 3D digital twin", "The simulation engine determines the waveform and event stream; the twin renders those Python results.")
    result = st.session_state.current_result
    if result:
        twin_config = {**config, "trip_time": result["trip_time"], "trip_detected": result["trip_detected"]}
        twin_state = build_machine_state(twin_config, result["events"][-1], result["events"], result["test_id"])
        st.info(f"Last run: {result['test_id']} · {result['scenario']} · {result['result']} · {result['event_reason'] or 'Trip event detected'}")
    else:
        twin_config = {**config, "trip_time": None, "trip_detected": False}
        twin_state = build_machine_state(twin_config)
        st.caption("Station ready. Start a test to play the Python test engine's event stream in the 3D model.")
    show_digital_twin(twin_config, twin_state)
    st.markdown("#### Test controls")
    start, reset, spacer = st.columns([1.15, .75, 3])
    with start:
        if st.button("⚡ Start virtual test", type="primary", use_container_width=True, key="start_test"):
            with st.spinner("Running the virtual electrical model and engineering assessment…"):
                run_and_store(config, bundle)
            st.rerun()
    with reset:
        if st.button("Reset station", use_container_width=True, key="reset_test"):
            st.session_state.current_result = None
            st.rerun()
    st.caption("Embedded-control demonstration (ESP32-S3 → relay → K1) remains a separate control layer. Current, waveform and trip calculations are virtual Python outputs.")
    if result:
        st.progress(1.0, text="Test sequence complete")
        m1,m2,m3,m4,m5=st.columns(5)
        m1.metric("Test current",f"{result['test_current']:.2f} A")
        m2.metric("Measured RMS",f"{result['rms_current']:.2f} A")
        m3.metric("Peak current",f"{result['peak_current']:.2f} A")
        m4.metric("Trip time",f"{result['trip_time']*1000:.2f} ms" if result["trip_detected"] else "No trip")
        m5.metric("MCB / K1",f"{result['events'][-1]['mcb']} / {result['events'][-1]['contactor']}")
        st.markdown("#### Captured current waveform")
        st.plotly_chart(make_waveform_figure(result,config),use_container_width=True,config={"displaylogo":False,"responsive":True})
        st.write("Event sequence: " + " → ".join(event["stage"] for event in result["events"]))


def render_electrical(config, values, result):
    section_heading("Electrical engineering analysis", "R–L series reference calculations and measured values from the Python virtual test engine.")
    measured = result or {}
    cols = st.columns(4)
    cols[0].metric("R", f"{config['resistance']:.4f} Ω")
    cols[1].metric("XL = 2πfL", f"{values['reactance']:.4f} Ω")
    cols[2].metric("Z = √(R² + XL²)", f"{values['impedance']:.4f} Ω")
    cols[3].metric("PF = R/Z", f"{values['power_factor']:.4f}")
    cols = st.columns(4)
    cols[0].metric("Test current", f"{measured.get('test_current', values['target_current']):.2f} A")
    cols[1].metric("RMS current", f"{measured.get('rms_current', values['target_current']):.2f} A")
    cols[2].metric("Peak current", f"{measured.get('peak_current', values['peak_current']):.2f} A")
    trip = measured.get("trip_time")
    cols[3].metric("Trip time", f"{trip * 1000:.2f} ms" if trip and measured.get("trip_detected") else "No trip")
    cols = st.columns(3)
    cols[0].metric("I²t", f"{measured.get('i2t', 0):.3f} A²s" if result else "—")
    cols[1].metric("Scenario response", measured.get("result", "Ready"))
    cols[2].metric("Engineering workflow", measured.get("iec_overall", "Not run"))
    st.caption("The engine's current generation and waveform measurements remain authoritative. The ideal target-current reference is shown separately from measured RMS and peak values.")
    if result:
        workflow = pd.DataFrame(result["iec_results"])
        workflow["value"] = workflow["value"].map(str)
        st.dataframe(workflow, use_container_width=True, hide_index=True)


def make_waveform_figure(result, config):
    if result:
        t = np.asarray(result["time"]) * 1000
        amps = np.asarray(result["current"])
        trip_ms = result["trip_time"] * 1000 if result["trip_detected"] else None
    else:
        t = np.linspace(0, 100, 1000)
        amps = np.zeros_like(t)
        trip_ms = None
    fig = go.Figure()
    if len(t):
        fig.add_trace(go.Scatter(x=t, y=amps, mode="lines", name="Python simulated current", line=dict(color="#ff9b32", width=2), fill="tozeroy", fillcolor="rgba(255,155,50,.08)"))
        if trip_ms is not None:
            fig.add_vrect(x0=0, x1=trip_ms, fillcolor="rgba(255,155,50,.07)", line_width=0, annotation_text="PRE-TRIP", annotation_position="top left")
            fig.add_vrect(x0=trip_ms, x1=float(t[-1]), fillcolor="rgba(75,180,120,.04)", line_width=0, annotation_text="POST-TRIP", annotation_position="top right")
            fig.add_vline(x=trip_ms, line_dash="dash", line_color="#ff5959", annotation_text=f"Trip {trip_ms:.1f} ms")
        if len(amps):
            fig.add_hline(y=float(np.max(amps)), line_dash="dot", line_color="#8897a3", annotation_text=f"+Peak {np.max(amps):.1f} A")
            fig.add_hline(y=float(np.min(amps)), line_dash="dot", line_color="#687784", annotation_text=f"−Peak {abs(np.min(amps)):.1f} A")
    fig.update_layout(height=440, margin=dict(l=22,r=18,t=36,b=24), paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#0a1117",font=dict(color="#aeb9c2"),xaxis_title="Time (ms)",yaxis_title="Current (A)",xaxis=dict(gridcolor="#263440",zerolinecolor="#52616d"),yaxis=dict(gridcolor="#263440",zerolinecolor="#52616d"),legend=dict(orientation="h",y=1.12),hovermode="x unified")
    return fig


def render_waveform(result, config):
    section_heading("Waveform analysis", "Oscilloscope view of the current generated by the virtual engine, with trip marker and pre/post-trip regions.")
    st.plotly_chart(make_waveform_figure(result, config), use_container_width=True, config={"displaylogo": False, "responsive": True})
    if result:
        a,b,c=st.columns(3)
        a.metric("Measured RMS", f"{result['rms_current']:.2f} A")
        a.metric("Positive peak", f"{float(np.max(result['current'])):.2f} A")
        b.metric("Peak magnitude", f"{result['peak_current']:.2f} A")
        b.metric("I²t over simulated window", f"{result['i2t']:.3f} A²s")
        c.metric("Trip event", "Detected" if result["trip_detected"] else "Timeout")
        c.metric("Trip time", f"{result['trip_time']*1000:.2f} ms" if result["trip_detected"] else "No trip")


def render_ai(result, bundle, history):
    section_heading("AI diagnostics · XGBoost", "XGBoost screens measured simulation features. It does not control an MCB or replace engineering assessment.")
    if bundle is None:
        st.error("XGBoost model is unavailable.")
        return
    st.caption(f"Model: {bundle['model_name']} · 14 ordered features · classes: {', '.join(bundle['class_labels'])} · stratified holdout accuracy: {bundle['validation_accuracy']:.1%}")
    if not result:
        st.info("Run a test to view its prediction and class probabilities.")
        return
    left,right=st.columns([1,1.3])
    with left:
        st.metric("Predicted class", result["prediction"])
        st.metric("Prediction confidence", f"{result['confidence']:.1f}%")
        st.markdown("#### Class probabilities")
        prob=pd.DataFrame({"Class":list(result["probabilities"]),"Probability":list(result["probabilities"].values())})
        st.bar_chart(prob.set_index("Class"),horizontal=True)
        important=sorted(zip(bundle["feature_order"],bundle["model"].feature_importances_),key=lambda x:x[1],reverse=True)
        if important:
            drivers=", ".join(f"{name} ({weight:.1%})" for name,weight in important[:3])
            st.info(f"Largest global model features: {drivers}. These are model-wide importances, not causal explanations for this individual prediction.")
    with right:
        st.markdown("#### Global feature importance")
        importance=pd.DataFrame(important,columns=["Feature","Importance"]).head(10).sort_values("Importance")
        fig=go.Figure(go.Bar(x=importance["Importance"],y=importance["Feature"],orientation="h",marker_color="#ff9b32"))
        fig.update_layout(height=340,margin=dict(l=10,r=15,t=15,b=15),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#0a1117",font=dict(color="#aeb9c2"),xaxis_title="Gain based importance",yaxis=dict(gridcolor="#263440"))
        st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
        previous=[r for r in history if r.get("Test ID")!=result["test_id"] and r.get("AI Prediction")]
        if previous:
            st.markdown("#### Comparison with previous screening")
            prior = previous[-1]
            st.write(f"Latest previous class: **{prior['AI Prediction']}** · current class: **{result['prediction']}**")
            try:
                prior_probabilities = prior.get("AI Probabilities", {})
                if isinstance(prior_probabilities, str):
                    prior_probabilities = json.loads(prior_probabilities)
                if prior_probabilities:
                    labels = sorted(set(result["probabilities"]) | set(prior_probabilities))
                    comparison = pd.DataFrame({
                        "Class": labels,
                        "Current (%)": [result["probabilities"].get(label, 0) * 100 for label in labels],
                        "Previous (%)": [float(prior_probabilities.get(label, 0)) * 100 for label in labels],
                    }).set_index("Class")
                    st.bar_chart(comparison)
            except (TypeError, ValueError, json.JSONDecodeError):
                st.caption("The earlier record has no saved class probabilities to compare.")
    st.warning("AI screening is a statistical classifier trained on the included prototype dataset. It is not a certified trip curve evaluator, and it does not operate physical equipment.")


def render_history(history):
    section_heading("Test history", "Search and filter preserved legacy records alongside new append-only test records.")
    if not history:
        st.info("No test records found.")
        return
    df=pd.DataFrame(history)
    numeric_columns=["Rating","Voltage","Frequency","Test Current","RMS Current","Peak Current","Trip Time (s)","I2t","Power Factor","AI Confidence (%)"]
    for column in numeric_columns:
        if column in df:
            df[column]=pd.to_numeric(df[column],errors="coerce")
    search=st.text_input("Search test ID, scenario, class or result", key="history_search").strip().lower()
    statuses=sorted(df["Test Result"].fillna("").astype(str).unique())
    selected=st.multiselect("Filter by test result",statuses,default=statuses,key="history_status")
    filtered=df[df["Test Result"].fillna("").astype(str).isin(selected)]
    if search:
        mask=filtered.astype(str).apply(lambda col:col.str.lower().str.contains(search,na=False)).any(axis=1)
        filtered=filtered[mask]
    sort_key=st.selectbox("Sort history",["Timestamp","Rating","Test Current","Test Result"],index=0)
    filtered=filtered.sort_values(sort_key,ascending=False,kind="stable")
    st.dataframe(filtered,use_container_width=True,hide_index=True)
    st.download_button("Download filtered CSV",filtered.to_csv(index=False),"mcb_vision_test_history.csv","text/csv")
    ids=filtered["Test ID"].astype(str).tolist()
    if ids:
        selected_id=st.selectbox("Compare a historical record",ids)
        chosen=filtered[filtered["Test ID"].astype(str)==selected_id].iloc[0]
        st.write(f"**{chosen['Test ID']}** · {chosen['Scenario']} · {chosen['Test Result']} · {chosen['AI Prediction']}")


def render_reports(result, config):
    section_heading("Reports", "Generate a downloadable PDF from the current Python simulation result and diagnostic outputs.")
    if not result:
        st.info("Run a test first to generate its report.")
        return
    st.write(f"Report ready for **{result['test_id']}** · {result['result']} · AI {result['prediction']}.")
    with tempfile.TemporaryDirectory(prefix="mcb_vision_report_") as folder:
        filename=Path(folder)/f"{result['test_id']}.pdf"
        generate_report(result,str(filename))
        payload=filename.read_bytes()
    st.download_button("Download engineering report (PDF)",payload,f"{result['test_id']}.pdf","application/pdf",type="primary")
    st.caption("The report labels the IEC workflow as a prototype assessment and includes software-prototype limitations.")


init_state()
style_page()
bundle=load_ai_bundle()

st.markdown("<div class='brand'><div><h1>⚡ MCB<span>-VISION</span></h1><p>Intelligent virtual MCB short-circuit test & analysis platform</p></div><div class='badge'>SOFTWARE PROTOTYPE · R–L MODEL</div></div>",unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### Test configuration")
    rating=st.selectbox("MCB rated current (A)",RATINGS,index=RATINGS.index(16),format_func=lambda x:f"{x:g}")
    mcb_type=st.selectbox("Characteristic",TYPES,index=1)
    poles=st.selectbox("Number of poles",POLES,index=1)
    voltage=st.selectbox("Test voltage (V)",[230,400],index=0)
    frequency=st.selectbox("Frequency (Hz)",[50,60],index=0)
    multiplier=st.selectbox("Test-current multiplier",[5,6,8,10,12],index=3)
    resistance=st.number_input("Resistance R (Ω)",min_value=.01,max_value=10.0,value=.5,step=.01,format="%.2f")
    inductance=st.number_input("Inductance L (H)",min_value=.0001,max_value=.1,value=.002,step=.0001,format="%.4f")
    scenario=st.selectbox("Test scenario",SCENARIOS,index=0)
    st.markdown("---")
    st.caption(f"XGBoost: {'ONLINE' if bundle else 'OFFLINE'}")
    st.caption("Python virtual engine is authoritative. No physical high-current output is controlled by this app.")

config={"rating":rating,"mcb_type":mcb_type,"poles":poles,"voltage":voltage,"frequency":frequency,"multiplier":multiplier,"resistance":resistance,"inductance":inductance,"scenario":scenario}
values=engineering_metrics(config)
history=load_history()
result=st.session_state.current_result
nav=st.sidebar.radio("Navigation",["System overview","MCB test configuration","Live testing & 3D twin","Electrical analysis","Waveform analysis","AI diagnostics","Test history","Reports"],label_visibility="collapsed")

if nav=="System overview":
    render_overview(history,result,bundle)
elif nav=="MCB test configuration":
    render_configuration(config,values)
elif nav=="Live testing & 3D twin":
    render_live(config,bundle)
elif nav=="Electrical analysis":
    render_electrical(config,values,result)
elif nav=="Waveform analysis":
    render_waveform(result,config)
elif nav=="AI diagnostics":
    render_ai(result,bundle,history)
elif nav=="Test history":
    render_history(history)
else:
    render_reports(result,config)

st.markdown("<hr style='border-color:#263440;margin-top:28px'><div class='small-muted'>MCB-VISION is a software virtual prototype. Electrical values are simulated and do not represent a certified physical high-current test system. IEC workflow results are engineering-demo checks, not certification.</div>",unsafe_allow_html=True)
