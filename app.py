import streamlit as st
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

from test_engine import run_test


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="MCB-VISION",
    page_icon="⚡",
    layout="wide"
)


# =========================================================
# LOAD ML MODEL
# =========================================================

@st.cache_resource
def load_model():

    return joblib.load(
        "models/mcb_anomaly_model.pkl"
    )


model = load_model()


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
    :root {
        --bg: #090d12;
        --panel: #111a22;
        --panel-strong: #151f2b;
        --panel-soft: #0d141a;
        --border: #1d2a35;
        --text: #edf3fb;
        --muted: #aab3bf;
        --label: #7e8b99;
        --orange: #ff9d2e;
        --green: #3ecf78;
        --amber: #f0b14a;
        --red: #eb5c5c;
    }

    .stApp {
        background: var(--bg);
        color: var(--text);
    }

    .main .block-container {
        padding-top: 1.5rem;
        padding-right: 1.5rem;
        padding-left: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1520px;
    }

    div[data-testid="stSidebar"] {
        background: var(--panel-soft);
        border-right: 1px solid var(--border);
    }

    section[data-testid="stSidebar"] > div {
        background: var(--panel-soft);
    }

    .stSidebar .block-container {
        padding-top: 1.2rem;
        padding-bottom: 1.5rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .stSidebar .stSelectbox label,
    .stSidebar .stNumberInput label,
    .stSidebar .stTextInput label,
    .stSidebar .stRadio label {
        color: var(--label);
        font-size: 0.68rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        font-weight: 600;
    }

    .stSidebar [data-baseweb="select"] > div,
    .stSidebar .stNumberInput input,
    .stSidebar .stTextInput input {
        background: var(--panel-strong);
        border: 1px solid var(--border);
        border-radius: 10px;
        color: var(--text);
        min-height: 42px;
    }

    .stSidebar .stDivider {
        background-color: rgba(255,255,255,0.06);
    }

    .hero {
        padding-bottom: 0.8rem;
    }

    .hero-title {
        font-size: clamp(3rem, 4vw, 5rem);
        font-weight: 900;
        letter-spacing: -0.08em;
        line-height: 0.95;
        margin: 0;
        color: var(--text);
    }

    .hero-subtitle {
        margin-top: 0.8rem;
        margin-bottom: 0.35rem;
        font-size: clamp(1.1rem, 1.6vw, 1.7rem);
        font-weight: 700;
        line-height: 1.35;
        color: var(--text);
        max-width: 980px;
    }

    .hero-copy {
        margin: 0;
        color: var(--muted);
        font-size: 0.96rem;
        max-width: 760px;
        line-height: 1.6;
    }

    .summary-row {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.85rem;
        margin: 1.3rem 0 1.5rem;
    }

    .summary-card {
        background: linear-gradient(180deg, rgba(18, 25, 33, 0.95) 0%, rgba(12, 17, 23, 0.96) 100%);
        border: 1px solid var(--border);
        border-radius: 12px;
        min-height: 106px;
        padding: 0.95rem 1.1rem;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    .summary-card .label {
        font-size: 0.68rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--label);
        margin-bottom: 0.5rem;
    }

    .summary-card .value {
        font-size: clamp(1.4rem, 2vw, 2.3rem);
        font-weight: 800;
        letter-spacing: -0.05em;
        color: var(--text);
    }

    .primary-button .stButton > button {
        width: 100%;
        background: linear-gradient(180deg, rgba(255,157,46,0.14) 0%, rgba(27, 19, 11, 0.9) 100%);
        border: 1px solid rgba(255,157,46,0.8);
        border-radius: 12px;
        color: var(--text);
        font-size: 1.05rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 0.95rem 1rem;
        box-shadow: inset 0 0 0 1px rgba(255,255,255,0.04), 0 0 0 1px rgba(255,157,46,0.16);
    }

    .primary-button .stButton > button:hover {
        background: linear-gradient(180deg, rgba(255,157,46,0.2) 0%, rgba(32, 21, 10, 0.95) 100%);
        border-color: rgba(255,180,94,0.95);
        box-shadow: 0 0 18px rgba(255,157,46,0.18);
    }

    .section-head {
        display: block;
        margin-top: 1.6rem;
        margin-bottom: 0.8rem;
        font-size: 0.76rem;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        font-weight: 700;
        color: var(--label);
    }

    .result-banner {
        display: flex;
        align-items: center;
        gap: 1rem;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        border: 1px solid var(--border);
        margin: 0.7rem 0 1rem;
    }

    .result-banner.normal {
        background: rgba(62,207,120,0.12);
        border-color: rgba(62,207,120,0.6);
    }

    .result-banner.abnormal {
        background: rgba(240,177,74,0.12);
        border-color: rgba(240,177,74,0.6);
    }

    .result-banner.fail {
        background: rgba(235,92,92,0.12);
        border-color: rgba(235,92,92,0.6);
    }

    .result-symbol {
        font-size: 2rem;
        line-height: 1;
    }

    .result-text {
        font-size: clamp(1.2rem, 2vw, 2rem);
        font-weight: 800;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }

    .metric-box {
        background: linear-gradient(180deg, rgba(18, 25, 33, 0.95) 0%, rgba(12, 17, 23, 0.96) 100%);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 0.8rem 0.9rem;
    }

    .metric-box .label {
        color: var(--label);
        font-size: 0.66rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        display: block;
        margin-bottom: 0.5rem;
    }

    .metric-box .value {
        font-size: clamp(1.3rem, 2vw, 2.1rem);
        font-weight: 800;
        letter-spacing: -0.05em;
        color: var(--text);
    }

    .ai-card {
        background: linear-gradient(180deg, rgba(18, 25, 33, 0.94) 0%, rgba(12, 17, 23, 0.96) 100%);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1rem 1.1rem;
        margin-top: 0.9rem;
    }

    .ai-pill {
        display: inline-block;
        padding: 0.4rem 0.7rem;
        border-radius: 999px;
        font-size: 0.7rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        border: 1px solid var(--border);
        background: rgba(255,255,255,0.02);
    }

    .ai-pill.normal { background: rgba(62,207,120,0.12); border-color: rgba(62,207,120,0.6); }
    .ai-pill.abnormal { background: rgba(240,177,74,0.12); border-color: rgba(240,177,74,0.6); }
    .ai-pill.fail { background: rgba(235,92,92,0.12); border-color: rgba(235,92,92,0.6); }

    .muted-copy {
        color: var(--muted);
        font-size: 0.9rem;
        line-height: 1.6;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 10px;
        overflow: hidden;
    }

    th {
        background: rgba(255,255,255,0.02);
        color: var(--label);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-size: 0.72rem;
    }

    td {
        color: var(--text);
    }

    .stDownloadButton > button {
        background: transparent;
        border: 1px solid rgba(255,157,46,0.7);
        border-radius: 10px;
        color: var(--text);
        padding: 0.7rem 1rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    @media (max-width: 1100px) {
        .summary-row { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }

    @media (max-width: 720px) {
        .summary-row { grid-template-columns: 1fr; }
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER
# =========================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">⚡ MCB-VISION</div>
        <div class="hero-subtitle">Intelligent Virtual MCB Short-Circuit Test & Analysis System</div>
        <p class="hero-copy">Software prototype for virtual MCB testing, waveform analysis and ML-based anomaly detection.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# =========================================================
# SIDEBAR â€” MCB CONFIGURATION
# =========================================================

st.sidebar.header("MCB Configuration")


rating = st.sidebar.selectbox(
    "MCB Rating (A)",
    [
        0.5, 1, 2, 4, 6,
        10, 16, 20, 25,
        32, 40, 50, 63
    ],
    index=6
)


mcb_type = st.sidebar.selectbox(
    "MCB Characteristic",
    ["B", "C", "D"],
    index=1
)


poles = st.sidebar.selectbox(
    "Number of Poles",
    ["SP", "SPN", "DP", "TP", "FP"]
)


voltage = st.sidebar.selectbox(
    "Test Voltage (V)",
    [230, 400]
)


summary_html = "".join([
    "<div class='summary-card'><span class='label'>MCB Rating</span><span class='value'>" + f"{rating} A" + "</span></div>",
    "<div class='summary-card'><span class='label'>Characteristic</span><span class='value'>" + mcb_type + "</span></div>",
    "<div class='summary-card'><span class='label'>Poles</span><span class='value'>" + poles + "</span></div>",
    "<div class='summary-card'><span class='label'>Voltage</span><span class='value'>" + f"{voltage} V" + "</span></div>"
])

st.markdown(f"<div class='summary-row'>{summary_html}</div>", unsafe_allow_html=True)

st.divider()


# =========================================================
# TEST PARAMETERS
# =========================================================

st.sidebar.header("Test Parameters")


multiplier = st.sidebar.selectbox(
    "Test Current Multiplier",
    [5, 6, 8, 10, 12],
    index=3
)


resistance = st.sidebar.number_input(
    "Resistance R (Ω)",
    min_value=0.01,
    max_value=5.0,
    value=0.5,
    step=0.01
)


inductance = st.sidebar.number_input(
    "Inductance L (H)",
    min_value=0.0001,
    max_value=0.02,
    value=0.002,
    step=0.0001,
    format="%.4f"
)


# =========================================================
# FAULT SCENARIO
# =========================================================

st.sidebar.header("Test Scenario")


scenario = st.sidebar.selectbox(
    "Select Test Scenario",
    [
        "NORMAL",
        "HIGH CURRENT",
        "DELAYED TRIP",
        "FAILED TRIP",
        "EXCESSIVE I2T",
        "ABNORMAL WAVEFORM"
    ]
)


# =========================================================
# TRIP TIME
# =========================================================

if scenario == "NORMAL":

    trip_time = 0.004

elif scenario == "HIGH CURRENT":

    trip_time = 0.004

elif scenario == "DELAYED TRIP":

    trip_time = 0.015

elif scenario == "FAILED TRIP":

    trip_time = 0.09

elif scenario == "EXCESSIVE I2T":

    trip_time = 0.012

else:

    trip_time = 0.005


# =========================================================
# DISPLAY CONFIGURATION
# =========================================================

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "MCB Rating",
        f"{rating} A"
    )


with col2:

    st.metric(
        "Characteristic",
        mcb_type
    )


with col3:

    st.metric(
        "Poles",
        poles
    )


with col4:

    st.metric(
        "Voltage",
        f"{voltage} V"
    )


st.divider()


# =========================================================
# START TEST
# =========================================================

if st.button(
    "⚡ START VIRTUAL TEST",
    use_container_width=True,
    key="start_virtual_test_button"
):

    with st.spinner(
        "Running virtual MCB short-circuit test..."
    ):

        results = run_test(

            rating=rating,

            mcb_type=mcb_type,

            poles=poles,

            voltage=voltage,

            frequency=50,

            resistance=resistance,

            inductance=inductance,

            multiplier=multiplier,

            trip_time=trip_time,

            scenario=scenario
        )


    # =====================================================
    # TEST STATUS
    # =====================================================

    st.markdown('<div class="section-head">Test Result</div>', unsafe_allow_html=True)

    if results["result"] == "PASS":
        status_label = "NORMAL"
        result_class = "normal"
        symbol = "✓"
    elif results["result"] == "FAIL":
        status_label = "FAIL"
        result_class = "fail"
        symbol = "✕"
    else:
        status_label = "ABNORMAL"
        result_class = "abnormal"
        symbol = "⚠"

    st.markdown(
        f'<div class="result-banner {result_class}"><div class="result-symbol">{symbol}</div><div class="result-text">{status_label}</div></div>',
        unsafe_allow_html=True
    )


    # =====================================================
    # ELECTRICAL MEASUREMENTS
    # =====================================================

    st.markdown('<div class="section-head">Live Electrical Parameters</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(
            "<div class='metric-box'><span class='label'>Test Current</span><span class='value'>" + f"{results['test_current']:.2f} A" + "</span></div>",
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            "<div class='metric-box'><span class='label'>Peak Current</span><span class='value'>" + f"{results['peak_current']:.2f} A" + "</span></div>",
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            "<div class='metric-box'><span class='label'>RMS Current</span><span class='value'>" + f"{results['rms_current']:.2f} A" + "</span></div>",
            unsafe_allow_html=True
        )

    with c4:
        st.markdown(
            "<div class='metric-box'><span class='label'>Trip Time</span><span class='value'>" + f"{results['trip_time'] * 1000:.2f} ms" + "</span></div>",
            unsafe_allow_html=True
        )

    c5, c6, c7 = st.columns(3)

    with c5:
        st.markdown(
            "<div class='metric-box'><span class='label'>R</span><span class='value'>" + f"{resistance:.4f} Ω" + "</span></div>",
            unsafe_allow_html=True
        )

    with c6:
        st.markdown(
            "<div class='metric-box'><span class='label'>XL</span><span class='value'>" + f"{results['reactance']:.4f} Ω" + "</span></div>",
            unsafe_allow_html=True
        )

    with c7:
        st.markdown(
            "<div class='metric-box'><span class='label'>I²t</span><span class='value'>" + f"{results['i2t']:.2f} A²s" + "</span></div>",
            unsafe_allow_html=True
        )


    st.divider()


    # =====================================================
    # CURRENT WAVEFORM
    # =====================================================

    st.markdown('<div class="section-head">Fault Current Waveform</div>', unsafe_allow_html=True)


    fig, ax = plt.subplots(
        figsize=(12, 5)
    )


    ax.plot(
        results["time"] * 1000,
        results["current"]
    )


    ax.set_xlabel(
        "Time (ms)"
    )


    ax.set_ylabel(
        "Current (A)"
    )


    ax.set_title(
        "Simulated Short-Circuit Current"
    )


    ax.grid()


    st.pyplot(fig)


    # =====================================================
    # ML PREDICTION
    # =====================================================

    st.markdown('<div class="section-head">AI Diagnostics</div>', unsafe_allow_html=True)


    # Create feature dataframe using
    # measurements generated by test engine

    features = pd.DataFrame([{

        "rating":
            rating,

        "voltage":
            voltage,

        "frequency":
            50,

        "resistance":
            resistance,

        "inductance":
            inductance,

        "reactance":
            results["reactance"],

        "impedance":
            results["impedance"],

        "power_factor":
            results["power_factor"],

        "test_multiplier":
            multiplier,

        "test_current":
            results["test_current"],

        "peak_current":
            results["peak_current"],

        "rms_current":
            results["rms_current"],

        "trip_time":
            results["trip_time"],

        "i2t":
            results["i2t"]

    }])


    prediction = model.predict(
        features
    )[0]


    probabilities = model.predict_proba(
        features
    )[0]


    classes = model.classes_


    # =====================================================
    # AI RESULT
    # =====================================================

    if prediction == "NORMAL":
        ai_class = "normal"
        ai_text = "NORMAL"
    elif prediction == "FAIL":
        ai_class = "fail"
        ai_text = "FAIL"
    else:
        ai_class = "abnormal"
        ai_text = "ABNORMAL"

    confidence_pct = float(np.max(probabilities) * 100)

    st.markdown(
        f"""
        <div class="ai-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:1rem; margin-bottom:0.8rem;">
                <div style="font-size:0.7rem; letter-spacing:0.12em; text-transform:uppercase; color: var(--label);">AI Prediction</div>
                <div class="ai-pill {ai_class}">{ai_text}</div>
            </div>
            <div style="font-size:2.1rem; font-weight:800; letter-spacing:-0.05em; margin-bottom:0.3rem;">{confidence_pct:.0f}%</div>
            <div class="muted-copy">AI-assisted anomaly classification based on measured virtual test parameters.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    confidence_data = pd.DataFrame({
        "Class": classes,
        "Confidence (%)": probabilities * 100
    })

    st.bar_chart(
        confidence_data.set_index("Class")
    )


    # =====================================================
    # TEST SUMMARY
    # =====================================================

    st.divider()


    st.markdown('<div class="section-head">Test Summary</div>', unsafe_allow_html=True)


    summary = pd.DataFrame({

        "Parameter": [

            "MCB Rating",

            "MCB Characteristic",

            "Poles",

            "Voltage",

            "Scenario",

            "Test Current",

            "Peak Current",

            "RMS Current",

            "Trip Time",

            "I²t",

            "Power Factor",

            "Physical Test Status",

            "AI Prediction"

        ],

        "Value": [

            f"{rating} A",

            mcb_type,

            poles,

            f"{voltage} V",

            scenario,

            f"{results['test_current']:.2f} A",

            f"{results['peak_current']:.2f} A",

            f"{results['rms_current']:.2f} A",

            f"{results['trip_time'] * 1000:.2f} ms",

            f"{results['i2t']:.2f} A²s",

            f"{results['power_factor']:.3f}",

            results["result"],

            prediction

        ]

    })


    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )
