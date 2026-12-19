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
NAV_ITEMS = ["Overview", "Setup", "Live Test", "Analysis", "Waveform", "AI Insights", "History", "Reports"]
DEFAULT_CONFIG = {"rating": 16, "mcb_type": "C", "poles": "SPN", "voltage": 230, "frequency": 50, "multiplier": 10, "resistance": .5, "inductance": .002, "scenario": "NORMAL"}

st.set_page_config(page_title="MCB-VISION | Virtual Test Platform", page_icon="⚡", layout="wide", initial_sidebar_state="collapsed")


@st.cache_resource
def load_ai_bundle():
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


def init_state():
    if "current_result" not in st.session_state:
        st.session_state.current_result = None
    if "configuration" not in st.session_state:
        st.session_state.configuration = DEFAULT_CONFIG.copy()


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
    .block-container{max-width:1580px;padding-top:1.1rem;padding-bottom:2.5rem}
    section[data-testid="stSidebar"]{display:none}
    .brand{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #2b3945;padding:6px 0 18px;margin:0 0 14px}
    .brand h1{margin:0;font-size:38px;letter-spacing:-1.5px}.brand h1 span{color:var(--orange)}
    .brand p{margin:6px 0 0;color:#a8b6c1;font-size:16px}.badge{border:1px solid #3d594a;border-radius:99px;padding:9px 14px;color:#7ee0a5;font-size:12px;font-weight:750;letter-spacing:1px;background:rgba(44,137,78,.08)}
    .section-title{font-size:28px;font-weight:780;letter-spacing:-.4px;margin:.35rem 0 .35rem}.section-sub{color:#a8b6c1;font-size:16px;margin:0 0 21px}
    div[data-testid="stMetric"]{background:linear-gradient(150deg,#14212b,#0d151c);border:1px solid #2a3a47;border-radius:13px;padding:17px 19px}
    div[data-testid="stMetricLabel"]{color:#a8b6c1;font-size:15px}div[data-testid="stMetricValue"]{color:#f1f5f8;font-size:30px}
    div[data-testid="stRadio"]{margin:0 0 22px}
    div[data-testid="stRadio"] [role="radiogroup"]{display:flex;flex-wrap:wrap;gap:7px;padding:8px;border:1px solid #263744;border-radius:12px;background:#0d151c}
    div[data-testid="stRadio"] label{margin:0!important;padding:9px 15px!important;border:1px solid transparent;border-radius:9px;background:#111c25;min-height:42px;transition:all .18s ease}
    div[data-testid="stRadio"] label:has(input:checked){background:linear-gradient(180deg,#ffad50,#ed8118);border-color:#ffc16e;color:#17130e}
    div[data-testid="stRadio"] label>div:first-child{display:none}
    div[data-testid="stRadio"] label p{font-size:15px!important;font-weight:700!important;margin:0!important}
    div[data-testid*="Segmented"] [role="radio"][aria-checked="true"],div[data-testid*="Segmented"] [aria-checked="true"],div[data-testid*="Segmented"] [aria-selected="true"]{background:linear-gradient(180deg,#ffad50,#ed8118)!important;color:#17130e!important;border-color:#ffc16e!important;box-shadow:0 4px 14px rgba(255,155,50,.18)!important}
    [role="radio"][aria-checked="true"],button[aria-pressed="true"]{background:linear-gradient(180deg,#ffad50,#ed8118)!important;color:#17130e!important;border-color:#ffc16e!important}
    div[data-testid*="Segmented"] button:hover{border-color:#ffb254!important;color:#fff!important}
    div[data-testid="stSelectbox"] label,div[data-testid="stNumberInput"] label{font-size:15px!important;color:#c3ced6!important}
    div[data-testid="stSelectbox"] [data-baseweb="select"],div[data-testid="stNumberInput"] input{font-size:16px!important}
    p,li{font-size:16px}
    .stButton>button,.stDownloadButton>button{border-radius:8px;border:1px solid #425461;background:linear-gradient(180deg,#17232d,#101820);color:#ecf2f6;font-weight:700;min-height:42px}
    .stButton>button:hover,.stDownloadButton>button:hover{border-color:var(--orange);color:white}
    .stButton button[kind="primary"]{background:linear-gradient(180deg,#ffad50,#ed8118);border-color:#ffad50;color:#17130e}
    div[data-testid="stForm"] button{background:linear-gradient(180deg,#ffad50,#ed8118)!important;border:1px solid #ffbd6b!important;color:#17130e!important}
    button[kind="primary"]{background:linear-gradient(180deg,#ffad50,#ed8118)!important;border-color:#ffbd6b!important;color:#17130e!important}
    .panel{background:linear-gradient(150deg,rgba(18,27,35,.96),rgba(12,18,24,.96));border:1px solid #263440;border-radius:12px;padding:16px 18px;margin:8px 0 14px}
    .small-muted{color:#a8b6c1;font-size:14px;line-height:1.55}.status-pass{color:#42cc7b}.status-fail{color:#ed6262}.status-warn{color:#f0b44f}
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
    section_heading("Overview", "View station status, recent test activity, and your latest result.")
    df = pd.DataFrame(history)
    total = len(df)
    successful = int((df["Test Result"].astype(str) == "PASS").sum()) if total else 0
    abnormal = int((df["Test Result"].astype(str) == "ABNORMAL").sum()) if total else 0
    failures = int((df["Test Result"].astype(str) == "FAIL").sum()) if total else 0
    a, b, c, d = st.columns(4)
    a.metric("Tests recorded", total)
    b.metric("Passed", successful)
    c.metric("Abnormal results", abnormal)
    d.metric("Trip failures", failures)
    st.markdown("<div class='panel'><b>Station readiness</b><br><span class='small-muted'>Ready for a test · All station components idle</span></div>", unsafe_allow_html=True)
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
    section_heading("Test setup", "Choose the breaker and test conditions. Your selections are saved for the next test.")
    with st.form("configuration_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            rating = st.selectbox("Rated current", RATINGS, index=RATINGS.index(config["rating"]), format_func=lambda x: f"{x:g} A")
            mcb_type = st.selectbox("Breaker characteristic", TYPES, index=TYPES.index(config["mcb_type"]))
            poles = st.selectbox("Number of poles", POLES, index=POLES.index(config["poles"]))
        with col2:
            voltage = st.selectbox("Test voltage", [230, 400], index=[230, 400].index(config["voltage"]), format_func=lambda x: f"{x} V")
            frequency = st.selectbox("Frequency", [50, 60], index=[50, 60].index(config["frequency"]), format_func=lambda x: f"{x} Hz")
            multiplier = st.selectbox("Test-current multiplier", [5, 6, 8, 10, 12], index=[5, 6, 8, 10, 12].index(config["multiplier"]))
        with col3:
            resistance = st.number_input("Series resistance R (Ω)", min_value=.01, max_value=10.0, value=float(config["resistance"]), step=.01, format="%.2f")
            inductance = st.number_input("Series inductance L (H)", min_value=.0001, max_value=.1, value=float(config["inductance"]), step=.0001, format="%.4f")
            scenario = st.selectbox("Test scenario", SCENARIOS, index=SCENARIOS.index(config["scenario"]))
        submitted = st.form_submit_button("Save test setup", type="primary", use_container_width=True)
    if submitted:
        updated = {"rating": rating, "mcb_type": mcb_type, "poles": poles, "voltage": voltage, "frequency": frequency, "multiplier": multiplier, "resistance": resistance, "inductance": inductance, "scenario": scenario}
        if updated != st.session_state.configuration:
            st.session_state.current_result = None
        st.session_state.configuration = updated
        st.rerun()

    config = st.session_state.configuration
    values = engineering_metrics(config)
    st.markdown("#### Setup summary")
    a, b, c, d = st.columns(4)
    a.metric("Breaker", f"{config['rating']:g} A · Type {config['mcb_type']}")
    b.metric("Poles", config["poles"])
    c.metric("Voltage", f"{config['voltage']} V")
    d.metric("Power factor", f"{values['power_factor']:.2f}")
    table = pd.DataFrame([
        ("Test frequency", f"{config['frequency']} Hz"),
        ("Resistance", f"{config['resistance']:.3f} Ω"),
        ("Inductance", f"{config['inductance']:.4f} H"),
        ("Calculated impedance", f"{values['impedance']:.3f} Ω"),
        ("Calculated power factor", f"{values['power_factor']:.3f}"),
        ("Test current target", f"{values['target_current']:.1f} A"),
        ("Scenario", config["scenario"].replace("_", " ").title()),
    ], columns=["Parameter", "Configured value"])
    st.dataframe(table, use_container_width=True, hide_index=True)
    if config["resistance"] <= 0 or config["inductance"] < 0 or config["voltage"] <= 0:
        st.error("Configuration validation failed. Set positive voltage and resistance, and non-negative inductance.")
    else:
        st.success("Configuration validated for the software simulation.")
    st.caption("Power factor is calculated from the selected resistance and inductance.")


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
    section_heading("Live test", "Run a test and monitor the station response.")
    result = st.session_state.current_result
    if result:
        twin_config = {**config, "trip_time": result["trip_time"], "trip_detected": result["trip_detected"]}
        twin_state = build_machine_state(twin_config, result["events"][-1], result["events"], result["test_id"])
        st.info(f"Last run: {result['test_id']} · {result['scenario']} · {result['result']} · {result['event_reason'] or 'Trip event detected'}")
    else:
        twin_config = {**config, "trip_time": None, "trip_detected": False}
        twin_state = build_machine_state(twin_config)
        st.caption("The virtual test station is ready.")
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
    section_heading("Electrical analysis", "Calculated circuit values and measurements from the latest test.")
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
    section_heading("AI insights", "Review the model's assessment and confidence alongside the test result.")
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
    st.caption("AI insights are advisory and are shown separately from the engineering assessment.")


def render_history(history):
    section_heading("Test history", "Find and compare previous test results.")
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
    section_heading("Reports", "Create a PDF summary for the latest test.")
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

latest_result = st.session_state.current_result
header_status = "TEST COMPLETE" if latest_result else "READY"
st.markdown(f"<div class='brand'><div><h1>MCB<span>-VISION</span></h1><p>Intelligent MCB testing platform</p></div><div class='badge'>{header_status}</div></div>",unsafe_allow_html=True)

if hasattr(st, "segmented_control"):
    nav = st.segmented_control("Main navigation", NAV_ITEMS, default="Overview", label_visibility="collapsed", key="header_navigation", width="stretch")
else:
    nav = st.radio("Main navigation", NAV_ITEMS, horizontal=True, label_visibility="collapsed", key="header_navigation")
config=st.session_state.configuration.copy()
values=engineering_metrics(config)
history=load_history()
result=st.session_state.current_result

if nav=="Overview":
    render_overview(history,result,bundle)
elif nav=="Setup":
    render_configuration(config,values)
elif nav=="Live Test":
    render_live(config,bundle)
elif nav=="Analysis":
    render_electrical(config,values,result)
elif nav=="Waveform":
    render_waveform(result,config)
elif nav=="AI Insights":
    render_ai(result,bundle,history)
elif nav=="History":
    render_history(history)
else:
    render_reports(result,config)
