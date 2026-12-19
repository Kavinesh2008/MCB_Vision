import streamlit as st
import pandas as pd
import numpy as np
import joblib
import time
import os
import plotly.graph_objects as go

from controller import update_machine_state


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="MCB-VISION",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# SESSION STATE
# ============================================================

if "test_running" not in st.session_state:
    st.session_state.test_running = False

if "test_completed" not in st.session_state:
    st.session_state.test_completed = False

if "result" not in st.session_state:
    st.session_state.result = "--"

if "confidence" not in st.session_state:
    st.session_state.confidence = 0.0

if "last_test" not in st.session_state:
    st.session_state.last_test = None

if "history" not in st.session_state:
    st.session_state.history = []


# ============================================================
# LOAD MODEL
# ============================================================

MODEL_PATH = os.path.join(
    "models",
    "mcb_anomaly_model.pkl"
)

try:
    model = joblib.load(MODEL_PATH)
    model_loaded = True
except Exception:
    model = None
    model_loaded = False


# ============================================================
# PREMIUM INDUSTRIAL CSS
# ============================================================

st.markdown(
    """
    <style>

    /* =====================================================
       IMPORTS & GLOBAL RESET
       ===================================================== */

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    *, *::before, *::after {
        box-sizing: border-box;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }


    /* =====================================================
       GLOBAL BACKGROUND
       ===================================================== */

    .stApp {
        background:
            radial-gradient(
                ellipse at 90% 0%,
                rgba(255, 148, 24, 0.04) 0%,
                transparent 45%
            ),
            radial-gradient(
                ellipse at 10% 80%,
                rgba(30, 100, 255, 0.025) 0%,
                transparent 40%
            ),
            #080B10;
        color: #E8EAED;
    }

    .main .block-container {
        max-width: 1400px;
        padding-top: 1.2rem;
        padding-bottom: 1.5rem;
        padding-left: 1.8rem;
        padding-right: 1.8rem;
    }


    /* =====================================================
       HIDE STREAMLIT CHROME
       ===================================================== */

    #MainMenu,
    footer,
    header,
    .stDeployButton,
    div[data-testid="stToolbar"] {
        display: none !important;
    }

    div[data-testid="stDecoration"] {
        display: none !important;
    }


    /* =====================================================
       SIDEBAR
       ===================================================== */

    section[data-testid="stSidebar"] {
        background:
            linear-gradient(
                180deg,
                #0E1219 0%,
                #0B0E14 100%
            ) !important;
        width: 272px !important;
        min-width: 272px !important;
        max-width: 272px !important;
        border-right: 1px solid #1E2530 !important;
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 0 !important;
    }

    section[data-testid="stSidebar"] .block-container {
        padding: 0 1rem 1rem 1rem !important;
    }

    /* Sidebar labels */
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {
        color: #9DA5B4 !important;
        font-size: 0.72rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
    }

    section[data-testid="stSidebar"] h2 {
        color: #ffffff !important;
        font-size: 0.85rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Sidebar h3 as section divider */
    section[data-testid="stSidebar"] h3 {
        color: #FF9418 !important;
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.12em !important;
        text-transform: uppercase !important;
        padding-top: 4px !important;
    }


    /* =====================================================
       SIDEBAR SELECT / NUMBER INPUTS
       ===================================================== */

    div[data-baseweb="select"] > div {
        background-color: #0D1118 !important;
        border: 1px solid #1E2530 !important;
        border-radius: 5px !important;
        min-height: 38px !important;
    }

    div[data-baseweb="select"] > div:hover {
        border-color: #FF9418 !important;
    }

    div[data-baseweb="select"] span {
        color: #E8EAED !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
    }

    div[data-testid="stNumberInput"] > div {
        background-color: #0D1118 !important;
        border: 1px solid #1E2530 !important;
        border-radius: 5px !important;
    }

    div[data-testid="stNumberInput"] > div:hover {
        border-color: #FF9418 !important;
    }

    div[data-testid="stNumberInput"] input {
        color: #E8EAED !important;
        font-size: 0.88rem !important;
        font-family: 'JetBrains Mono', monospace !important;
        background-color: transparent !important;
    }

    div[data-testid="stNumberInput"] button {
        color: #9DA5B4 !important;
        background: transparent !important;
        border: none !important;
    }

    div[data-testid="stNumberInput"] button:hover {
        color: #FF9418 !important;
    }

    /* Dropdown list items */
    ul[data-testid="stSelectboxVirtualDropdown"] li,
    div[role="listbox"] li {
        background: #0E1219 !important;
        color: #E8EAED !important;
    }

    div[role="option"]:hover {
        background: #1A2030 !important;
    }


    /* =====================================================
       PRIMARY BUTTON — START VIRTUAL TEST
       ===================================================== */

    div.stButton > button {
        background: linear-gradient(
            180deg,
            rgba(18, 22, 30, 0.97) 0%,
            rgba(13, 17, 24, 0.97) 100%
        ) !important;
        color: #FF9418 !important;
        border: 1px solid rgba(255, 148, 24, 0.7) !important;
        border-radius: 6px !important;
        height: 52px !important;
        font-size: 14px !important;
        font-weight: 700 !important;
        letter-spacing: 0.14em !important;
        text-transform: uppercase !important;
        transition: all 0.22s ease !important;
        box-shadow:
            0 0 0 0 rgba(255, 148, 24, 0),
            inset 0 1px 0 rgba(255,255,255,0.03) !important;
        font-family: 'Inter', sans-serif !important;
    }

    div.stButton > button:hover {
        border-color: #FF9418 !important;
        box-shadow:
            0 0 24px rgba(255, 148, 24, 0.18),
            0 0 8px rgba(255, 148, 24, 0.12),
            inset 0 1px 0 rgba(255,255,255,0.05) !important;
        color: #FFB445 !important;
        background: linear-gradient(
            180deg,
            rgba(24, 28, 38, 0.98) 0%,
            rgba(18, 22, 30, 0.98) 100%
        ) !important;
    }

    div.stButton > button:active {
        box-shadow:
            0 0 8px rgba(255, 148, 24, 0.25) !important;
        transform: translateY(1px) !important;
    }


    /* Download button */
    div.stDownloadButton > button {
        background: transparent !important;
        color: #9DA5B4 !important;
        border: 1px solid #1E2530 !important;
        border-radius: 5px !important;
        height: 40px !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        letter-spacing: 0.1em !important;
        text-transform: uppercase !important;
        transition: all 0.2s ease !important;
    }

    div.stDownloadButton > button:hover {
        border-color: #FF9418 !important;
        color: #FF9418 !important;
    }


    /* =====================================================
       PROGRESS BAR
       ===================================================== */

    div[data-testid="stProgress"] > div > div {
        background: #FF9418 !important;
    }

    div[data-testid="stProgress"] > div {
        background: #1A2030 !important;
    }


    /* =====================================================
       DATAFRAME (History Table)
       ===================================================== */

    div[data-testid="stDataFrame"] > div {
        border: 1px solid #1E2530 !important;
        border-radius: 6px !important;
    }

    div[data-testid="stDataFrame"] {
        --dataframe-header-bg: #0D1118;
        --dataframe-cell-bg: #0A0E14;
        background: #0A0E14;
    }


    /* =====================================================
       KEYFRAME ANIMATIONS
       ===================================================== */

    @keyframes pulse-orange {
        0%, 100% {
            box-shadow:
                0 0 0 0 rgba(255, 148, 24, 0.55),
                0 0 6px rgba(255, 148, 24, 0.3);
        }
        50% {
            box-shadow:
                0 0 0 5px rgba(255, 148, 24, 0),
                0 0 12px rgba(255, 148, 24, 0.15);
        }
    }

    @keyframes pulse-green {
        0%, 100% {
            opacity: 1;
            box-shadow: 0 0 0 0 rgba(74, 222, 128, 0.5);
        }
        50% {
            opacity: 0.7;
            box-shadow: 0 0 0 4px rgba(74, 222, 128, 0);
        }
    }

    @keyframes flow-anim {
        0% { transform: translateX(-4px); opacity: 0.6; }
        50% { transform: translateX(2px); opacity: 1; }
        100% { transform: translateX(-4px); opacity: 0.6; }
    }

    @keyframes scan-line {
        0% { background-position: 0 0; }
        100% { background-position: 0 100%; }
    }

    @keyframes fade-in {
        from { opacity: 0; transform: translateY(4px); }
        to { opacity: 1; transform: translateY(0); }
    }


    /* =====================================================
       BRAND HEADER
       ===================================================== */

    .brand-container {
        animation: fade-in 0.4s ease;
    }

    .brand-top {
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 2px;
    }

    .brand-lightning {
        color: #FF9418;
        font-size: 38px;
        line-height: 1;
        text-shadow:
            0 0 20px rgba(255, 148, 24, 0.4),
            0 0 40px rgba(255, 148, 24, 0.15);
        filter: drop-shadow(0 0 6px rgba(255, 148, 24, 0.5));
    }

    .brand-wordmark {
        display: flex;
        flex-direction: column;
        gap: 2px;
    }

    .brand-title {
        color: #F5F6F8;
        font-size: 36px;
        font-weight: 800;
        letter-spacing: -1px;
        line-height: 1;
        font-family: 'Inter', sans-serif;
    }

    .brand-title span {
        color: #FF9418;
        text-shadow: 0 0 20px rgba(255, 148, 24, 0.3);
    }

    .brand-tagline-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-top: 8px;
    }

    .brand-badge {
        background: rgba(255, 148, 24, 0.08);
        border: 1px solid rgba(255, 148, 24, 0.25);
        border-radius: 4px;
        padding: 3px 8px;
        color: #FF9418;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        white-space: nowrap;
    }

    .brand-subtitle {
        color: #CBD0DA;
        font-size: 15px;
        font-weight: 600;
        letter-spacing: -0.1px;
    }

    .brand-description {
        color: #6B7280;
        font-size: 12px;
        margin-top: 5px;
        letter-spacing: 0.01em;
    }


    /* =====================================================
       SECTION DIVIDER
       ===================================================== */

    .hline {
        height: 1px;
        background: linear-gradient(
            90deg,
            transparent 0%,
            #1E2530 10%,
            #1E2530 90%,
            transparent 100%
        );
        margin: 20px 0;
    }


    /* =====================================================
       SPEC BAR (Configuration Summary)
       ===================================================== */

    .spec-bar {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        background: linear-gradient(135deg, #0E1219 0%, #0B0E14 100%);
        border: 1px solid #1E2530;
        border-radius: 7px;
        overflow: hidden;
        position: relative;
    }

    .spec-bar::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(
            90deg,
            transparent,
            rgba(255, 148, 24, 0.3),
            transparent
        );
    }

    .spec-cell {
        padding: 16px 22px;
        border-right: 1px solid #1A2030;
        position: relative;
        transition: background 0.2s;
    }

    .spec-cell:last-child {
        border-right: none;
    }

    .spec-cell:hover {
        background: rgba(255, 148, 24, 0.03);
    }

    .spec-label-row {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-bottom: 6px;
    }

    .spec-icon {
        color: #FF9418;
        font-size: 12px;
        opacity: 0.85;
    }

    .spec-label {
        color: #6B7280;
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
    }

    .spec-value {
        color: #F5F6F8;
        font-size: 26px;
        font-weight: 700;
        letter-spacing: -0.5px;
        font-family: 'Inter', sans-serif;
        line-height: 1;
    }


    /* =====================================================
       PANEL BASE
       ===================================================== */

    .panel {
        background: linear-gradient(
            160deg,
            #0E1219 0%,
            #0B0E14 100%
        );
        border: 1px solid #1A2030;
        border-radius: 7px;
        padding: 16px;
        height: 100%;
        position: relative;
        overflow: hidden;
    }

    .panel::before {
        content: '';
        position: absolute;
        top: 0;
        left: 16px;
        right: 16px;
        height: 1px;
        background: linear-gradient(
            90deg,
            transparent,
            rgba(255,255,255,0.04),
            transparent
        );
    }

    .panel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 14px;
    }

    .panel-title {
        color: #CBD0DA;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        display: flex;
        align-items: center;
        gap: 7px;
    }

    .panel-title-icon {
        color: #FF9418;
        font-size: 13px;
    }

    .panel-subtitle {
        color: #4B5563;
        font-size: 11px;
        margin-top: -8px;
        margin-bottom: 14px;
        letter-spacing: 0.01em;
    }


    /* =====================================================
       SIDEBAR INNER COMPONENTS
       ===================================================== */

    .sidebar-header {
        background: linear-gradient(
            135deg,
            rgba(255, 148, 24, 0.06) 0%,
            rgba(255, 148, 24, 0.02) 100%
        );
        border-bottom: 1px solid #1E2530;
        padding: 14px 0 12px 0;
        margin: 0 -1rem 16px -1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .sidebar-header-title {
        color: #F5F6F8;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 0.1em;
        text-transform: uppercase;
    }

    .sidebar-header-sub {
        color: #4B5563;
        font-size: 10px;
        margin-top: 2px;
        letter-spacing: 0.04em;
    }

    .sidebar-section-label {
        display: flex;
        align-items: center;
        gap: 7px;
        color: #FF9418;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        border-top: 1px solid #1A2030;
        padding-top: 14px;
        margin-top: 8px;
        margin-bottom: 10px;
    }

    .sidebar-section-label::before {
        content: '';
        display: inline-block;
        width: 12px;
        height: 1px;
        background: #FF9418;
        opacity: 0.6;
    }

    .quick-info {
        background: rgba(13, 17, 24, 0.6);
        border: 1px solid #1A2030;
        border-left: 2px solid rgba(255, 148, 24, 0.35);
        border-radius: 5px;
        padding: 11px 13px;
        margin-top: 16px;
    }

    .quick-info-title {
        color: #9DA5B4;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 6px;
    }

    .quick-info-text {
        color: #4B5563;
        font-size: 11px;
        line-height: 1.6;
    }


    /* =====================================================
       TIMELINE (Test Status)
       ===================================================== */

    .timeline-wrap {
        display: flex;
        flex-direction: column;
        gap: 2px;
    }

    .tl-row {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 4px 0;
        position: relative;
    }

    .tl-connector {
        position: absolute;
        left: 14px;
        top: 26px;
        width: 1px;
        height: 14px;
        background: #1A2030;
    }

    .tl-row:last-child .tl-connector {
        display: none;
    }

    .tl-num {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 11px;
        font-weight: 700;
        flex-shrink: 0;
        border: 1px solid #1E2530;
        background: #0A0E14;
        color: #3D4756;
        font-family: 'JetBrains Mono', monospace;
        transition: all 0.3s ease;
        position: relative;
        z-index: 1;
    }

    .tl-num.tl-active {
        background: #FF9418;
        border-color: #FF9418;
        color: #0A0800;
        font-weight: 800;
        animation: pulse-orange 1.8s ease-in-out infinite;
    }

    .tl-num.tl-done {
        background: rgba(16, 185, 129, 0.12);
        border-color: rgba(16, 185, 129, 0.4);
        color: #10B981;
        font-weight: 700;
    }

    .tl-num.tl-done::after {
        content: '';
        position: absolute;
        inset: -1px;
        border-radius: 50%;
        border: 1px solid rgba(16, 185, 129, 0.2);
    }

    .tl-num.tl-fail {
        background: rgba(239, 68, 68, 0.12);
        border-color: rgba(239, 68, 68, 0.4);
        color: #EF4444;
    }

    .tl-label {
        color: #3D4756;
        font-size: 11.5px;
        font-weight: 500;
        letter-spacing: 0.02em;
        transition: color 0.3s ease;
        line-height: 1;
    }

    .tl-label.tl-label-active {
        color: #F5F6F8;
        font-weight: 600;
    }

    .tl-label.tl-label-done {
        color: #6B7280;
    }


    /* =====================================================
       MEASUREMENT CARDS
       ===================================================== */

    .meas-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
    }

    .meas-card {
        background: #080B10;
        border: 1px solid #1A2030;
        border-radius: 5px;
        padding: 12px 14px;
        transition: border-color 0.2s;
    }

    .meas-card:hover {
        border-color: #2A3040;
    }

    .meas-card.full-width {
        grid-column: span 2;
    }

    .meas-label {
        display: flex;
        align-items: center;
        gap: 5px;
        color: #4B5563;
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .meas-label-icon {
        color: #FF9418;
        font-size: 11px;
        opacity: 0.7;
    }

    .meas-value {
        color: #E8EAED;
        font-size: 20px;
        font-weight: 600;
        font-family: 'JetBrains Mono', monospace;
        letter-spacing: -0.5px;
        line-height: 1;
    }

    .meas-value.meas-pending {
        color: #2A3040;
        font-size: 18px;
    }


    /* =====================================================
       DIGITAL TWIN PANEL
       ===================================================== */

    .dt-connected-badge {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.25);
        border-radius: 4px;
        padding: 3px 8px;
        font-size: 10px;
        font-weight: 700;
        color: #10B981;
        letter-spacing: 0.08em;
    }

    .dt-connected-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #10B981;
        animation: pulse-green 2s ease-in-out infinite;
    }

    .dt-flow {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 3px;
        margin-top: 16px;
        padding: 12px 0;
    }

    .dt-node {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 8px;
        flex: 1;
    }

    .dt-circle {
        width: 44px;
        height: 44px;
        border-radius: 50%;
        border: 1px solid rgba(255, 148, 24, 0.35);
        background: linear-gradient(
            145deg,
            rgba(255, 148, 24, 0.06) 0%,
            rgba(0, 0, 0, 0.3) 100%
        );
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 17px;
        color: #FF9418;
        position: relative;
        transition: all 0.3s ease;
    }

    .dt-circle::after {
        content: '';
        position: absolute;
        inset: -3px;
        border-radius: 50%;
        border: 1px solid rgba(255, 148, 24, 0.08);
    }

    .dt-node-name {
        color: #4B5563;
        font-size: 8.5px;
        font-weight: 700;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        line-height: 1.3;
    }

    .dt-arrow {
        color: #1E2530;
        font-size: 14px;
        flex-shrink: 0;
        animation: flow-anim 2.5s ease-in-out infinite;
    }


    /* =====================================================
       AI DIAGNOSTICS
       ===================================================== */

    .ai-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
        margin-bottom: 10px;
    }

    .ai-card {
        background: #080B10;
        border: 1px solid #1A2030;
        border-radius: 5px;
        padding: 12px 14px;
    }

    .ai-card-label {
        color: #4B5563;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 7px;
    }

    .ai-card-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 15px;
        font-weight: 600;
        color: #E8EAED;
        line-height: 1;
    }

    .ai-card-value.ai-normal {
        color: #10B981;
    }

    .ai-card-value.ai-abnormal {
        color: #F59E0B;
    }

    .ai-card-value.ai-fail {
        color: #EF4444;
    }

    .ai-card-value.ai-pending {
        color: #2A3040;
    }

    .ai-card-value.ai-purple {
        color: #A78BFA;
    }

    .ai-status-row {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 10px;
        background: rgba(167, 139, 250, 0.04);
        border: 1px solid rgba(167, 139, 250, 0.12);
        border-radius: 4px;
        margin-top: 2px;
    }

    .ai-status-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #A78BFA;
        flex-shrink: 0;
    }

    .ai-status-text {
        color: #6B7280;
        font-size: 10px;
        font-weight: 500;
    }

    .ai-model-label {
        color: #A78BFA;
        font-size: 10px;
        font-weight: 600;
    }

    .ai-disclaimer {
        color: #374151;
        font-size: 10px;
        line-height: 1.5;
        margin-top: 10px;
        border-top: 1px solid #1A2030;
        padding-top: 8px;
    }


    /* =====================================================
       TEST RESULT
       ===================================================== */

    .result-wrap {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 8px 0;
    }

    .result-ring {
        width: 86px;
        height: 86px;
        border-radius: 50%;
        border: 5px solid #1A2030;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 12px auto;
        position: relative;
        transition: all 0.4s ease;
    }

    .result-ring::after {
        content: '';
        position: absolute;
        inset: -8px;
        border-radius: 50%;
        border: 1px solid rgba(255,255,255,0.03);
    }

    .result-ring.normal {
        border-color: #10B981;
        box-shadow:
            0 0 20px rgba(16, 185, 129, 0.15),
            0 0 40px rgba(16, 185, 129, 0.06);
    }

    .result-ring.abnormal {
        border-color: #F59E0B;
        box-shadow:
            0 0 20px rgba(245, 158, 11, 0.15),
            0 0 40px rgba(245, 158, 11, 0.06);
    }

    .result-ring.fail {
        border-color: #EF4444;
        box-shadow:
            0 0 20px rgba(239, 68, 68, 0.15),
            0 0 40px rgba(239, 68, 68, 0.06);
    }

    .result-symbol {
        font-size: 26px;
        font-weight: 700;
        color: #2A3040;
        font-family: 'Inter', sans-serif;
        line-height: 1;
    }

    .result-symbol.normal { color: #10B981; }
    .result-symbol.abnormal { color: #F59E0B; }
    .result-symbol.fail { color: #EF4444; }

    .result-label {
        color: #6B7280;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        text-align: center;
    }

    .result-label.normal { color: #10B981; }
    .result-label.abnormal { color: #F59E0B; }
    .result-label.fail { color: #EF4444; }

    .result-hint {
        text-align: center;
        color: #374151;
        font-size: 10px;
        margin-top: 8px;
        line-height: 1.4;
    }


    /* =====================================================
       WAVEFORM SECTION TITLE
       ===================================================== */

    .wave-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 6px;
    }

    .wave-badge {
        background: rgba(255, 148, 24, 0.08);
        border: 1px solid rgba(255, 148, 24, 0.2);
        border-radius: 3px;
        padding: 2px 7px;
        color: #FF9418;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }


    /* =====================================================
       HISTORY SECTION
       ===================================================== */

    .history-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 12px;
    }

    .history-empty {
        text-align: center;
        color: #2A3040;
        font-size: 12px;
        padding: 20px 0 10px;
    }


    /* =====================================================
       FOOTER
       ===================================================== */

    .footer {
        margin-top: 24px;
        padding: 12px 0;
        border-top: 1px solid #1A2030;
        text-align: center;
    }

    .footer-main {
        color: #374151;
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    .footer-disclaimer {
        color: #1E2530;
        font-size: 10px;
        margin-top: 5px;
        line-height: 1.5;
    }

    .footer-disclaimer span {
        color: #F59E0B;
        font-size: 10px;
    }


    /* =====================================================
       RESPONSIVE
       ===================================================== */

    @media (max-width: 1200px) {
        .brand-title { font-size: 28px; }
        .brand-subtitle { font-size: 13px; }
        .spec-value { font-size: 22px; }
        .dt-flow { gap: 2px; }
        .dt-circle { width: 36px; height: 36px; font-size: 14px; }
        .dt-node-name { font-size: 7.5px; }
    }

    @media (max-width: 1024px) {
        .spec-value { font-size: 18px; }
        .meas-value { font-size: 17px; }
    }


    /* =====================================================
       STREAMLIT ELEMENT CLEANUP
       ===================================================== */

    div[data-testid="stAlert"] {
        border-radius: 5px !important;
    }

    .stInfo {
        background: rgba(59, 130, 246, 0.06) !important;
        border: 1px solid rgba(59, 130, 246, 0.2) !important;
    }

    .stWarning {
        background: rgba(245, 158, 11, 0.06) !important;
        border: 1px solid rgba(245, 158, 11, 0.2) !important;
    }

    /* Remove padding artifacts around plotly */
    div[data-testid="stPlotlyChart"] {
        border-radius: 5px;
        overflow: hidden;
    }

    /* Tighten up column gaps */
    div[data-testid="stHorizontalBlock"] {
        gap: 12px !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-header">
            <div class="sidebar-header-title">⚡ MCB-VISION</div>
            <div class="sidebar-header-sub">Virtual Test Platform</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("## MCB Configuration")

    rating = st.selectbox(
        "MCB Rating (A)",
        [
            0.5, 1, 2, 4, 6,
            10, 16, 20, 25,
            32, 40, 50, 63
        ],
        index=6
    )

    characteristic = st.selectbox(
        "MCB Characteristic",
        ["B", "C", "D"],
        index=1
    )

    poles = st.selectbox(
        "Number of Poles",
        ["SP", "SPN", "DP", "TP", "FP"]
    )

    voltage = st.selectbox(
        "Test Voltage (V)",
        [230, 400, 415],
        index=0
    )

    st.markdown(
        '<div class="sidebar-section-label">Test Parameters</div>',
        unsafe_allow_html=True
    )

    test_multiplier = st.selectbox(
        "Test Current Multiplier",
        list(range(1, 21)),
        index=9
    )

    resistance = st.number_input(
        "Resistance R (Ω)",
        min_value=0.01,
        max_value=10.0,
        value=0.50,
        step=0.01,
        format="%.2f"
    )

    inductance = st.number_input(
        "Inductance L (H)",
        min_value=0.0001,
        max_value=0.1,
        value=0.0020,
        step=0.0001,
        format="%.4f"
    )

    power_factor = st.number_input(
        "Power Factor",
        min_value=0.10,
        max_value=1.00,
        value=0.62,
        step=0.01,
        format="%.2f"
    )

    st.markdown(
        """
        <div class="quick-info">
            <div class="quick-info-title">ⓘ Quick Info</div>
            <div class="quick-info-text">
                Adjust the configuration and parameters,
                then start the virtual test. All values
                are used for virtual simulation and analysis.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# ELECTRICAL CALCULATIONS (UNCHANGED)
# ============================================================

frequency = 50

reactance = (
    2 *
    np.pi *
    frequency *
    inductance
)

impedance = np.sqrt(
    resistance ** 2 +
    reactance ** 2
)

test_current = (
    rating *
    test_multiplier
)

peak_current = (
    test_current *
    np.sqrt(2)
)

rms_current = test_current


# ============================================================
# HEADER
# ============================================================

st.markdown(
    f"""
    <div class="brand-container">

        <div class="brand-top">
            <div class="brand-lightning">ϟ</div>
            <div class="brand-wordmark">
                <div class="brand-title">MCB<span>-VISION</span></div>
            </div>
        </div>

        <div class="brand-tagline-row">
            <div class="brand-badge">IEC 60898-1</div>
            <div class="brand-subtitle">
                Intelligent Virtual MCB Short-Circuit Test &amp; Analysis System
            </div>
        </div>

        <div class="brand-description">
            Software prototype for virtual MCB testing, waveform analysis
            and ML-based anomaly detection.
            &nbsp;·&nbsp; Rating: <strong style="color:#9DA5B4">{rating:g} A</strong>
            &nbsp;·&nbsp; Test Current: <strong style="color:#FF9418">{test_current:.1f} A</strong>
        </div>

    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SPEC BAR (Configuration Summary)
# ============================================================

st.markdown(
    f"""
    <div class="spec-bar" style="margin-top:16px">

        <div class="spec-cell">
            <div class="spec-label-row">
                <span class="spec-icon">◉</span>
                <span class="spec-label">MCB Rating</span>
            </div>
            <div class="spec-value">{rating:g} <span style="font-size:16px;color:#4B5563;font-weight:500">A</span></div>
        </div>

        <div class="spec-cell">
            <div class="spec-label-row">
                <span class="spec-icon">⌁</span>
                <span class="spec-label">Characteristic</span>
            </div>
            <div class="spec-value">{characteristic}</div>
        </div>

        <div class="spec-cell">
            <div class="spec-label-row">
                <span class="spec-icon">Ⅱ</span>
                <span class="spec-label">Poles</span>
            </div>
            <div class="spec-value">{poles}</div>
        </div>

        <div class="spec-cell">
            <div class="spec-label-row">
                <span class="spec-icon">ϟ</span>
                <span class="spec-label">Voltage</span>
            </div>
            <div class="spec-value">{voltage} <span style="font-size:16px;color:#4B5563;font-weight:500">V</span></div>
        </div>

    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# START BUTTON
# ============================================================

st.markdown(
    "<div style='height:16px'></div>",
    unsafe_allow_html=True
)

start_test = st.button(
    "ϟ   START VIRTUAL TEST",
    use_container_width=True
)


# ============================================================
# TEST LOGIC (ALL UNCHANGED — only UI output wrappers improved)
# ============================================================

if start_test:

    st.session_state.test_running = True
    st.session_state.test_completed = False

    # --------------------------------------------------------
    # VIRTUAL TEST VALUES (UNCHANGED)
    # --------------------------------------------------------

    trip_time = np.random.uniform(
        0.008,
        0.020
    )

    i2t = (
        test_current ** 2 *
        trip_time
    )

    # --------------------------------------------------------
    # WAVEFORM (UNCHANGED)
    # --------------------------------------------------------

    duration = 0.05

    t = np.linspace(
        0,
        duration,
        1000
    )

    waveform = (
        test_current *
        np.sqrt(2) *
        np.sin(
            2 *
            np.pi *
            frequency *
            t
        )
    )

    progress = st.progress(0)

    status_box = st.empty()

    steps_list = [
        "SYSTEM PRE-CHECK",
        "SAFETY INTERLOCK",
        "R / XL CONFIGURATION",
        "CONTACTOR K1 ON",
        "FAULT CURRENT",
        "DATA ACQUISITION",
        "MCB TRIP",
        "CONTACTOR OFF",
        "TEST ANALYSIS",
        "AI DIAGNOSTICS"
    ]

    def render_running_timeline(active_step_num):
        html = '<div class="timeline-wrap">'
        for i, name in enumerate(steps_list):
            num = i + 1
            if num < active_step_num:
                nc = "tl-num tl-done"
                lc = "tl-label tl-label-done"
                sym = "✓"
            elif num == active_step_num:
                nc = "tl-num tl-active"
                lc = "tl-label tl-label-active"
                sym = str(num)
            else:
                nc = "tl-num"
                lc = "tl-label"
                sym = str(num)

            conn = '<div class="tl-connector"></div>' if i < len(steps_list) - 1 else ''

            html += f"""
            <div class="tl-row">
                <div class="{nc}">{sym}</div>
                {conn}
                <div class="{lc}">{name}</div>
            </div>
            """
        html += '</div>'
        return html

    timeline_box = st.empty()


    # ========================================================
    # STEP 1
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(1)}</div>',
        unsafe_allow_html=True
    )

    status_box.info("SYSTEM PRE-CHECK")

    update_machine_state(
        "PRE-CHECK",
        "OFF",
        "READY",
        0,
        0,
        rating,
        1
    )

    progress.progress(10)
    time.sleep(0.7)


    # ========================================================
    # STEP 2
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(2)}</div>',
        unsafe_allow_html=True
    )

    status_box.info("SAFETY INTERLOCK")

    update_machine_state(
        "SAFETY INTERLOCK",
        "OFF",
        "READY",
        0,
        0,
        rating,
        2
    )

    progress.progress(20)
    time.sleep(0.7)


    # ========================================================
    # STEP 3
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(3)}</div>',
        unsafe_allow_html=True
    )

    status_box.info("R / XL CONFIGURATION")

    update_machine_state(
        "R/XL CONFIGURATION",
        "OFF",
        "READY",
        0,
        0,
        rating,
        3
    )

    progress.progress(30)
    time.sleep(0.7)


    # ========================================================
    # STEP 4
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(4)}</div>',
        unsafe_allow_html=True
    )

    status_box.info("CONTACTOR K1 ON")

    update_machine_state(
        "CONTACTOR ON",
        "ON",
        "READY",
        0,
        0,
        rating,
        4
    )

    progress.progress(40)
    time.sleep(0.7)


    # ========================================================
    # STEP 5
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(5)}</div>',
        unsafe_allow_html=True
    )

    status_box.warning(
        f"FAULT CURRENT → {test_current:.2f} A"
    )

    update_machine_state(
        "FAULT CURRENT",
        "ON",
        "TESTING",
        round(test_current, 2),
        0,
        rating,
        5
    )

    progress.progress(55)
    time.sleep(0.7)


    # ========================================================
    # STEP 6
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(6)}</div>',
        unsafe_allow_html=True
    )

    status_box.info("DATA ACQUISITION")

    update_machine_state(
        "DATA ACQUISITION",
        "ON",
        "TESTING",
        round(test_current, 2),
        0,
        rating,
        6
    )

    progress.progress(65)
    time.sleep(0.7)


    # ========================================================
    # STEP 7
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(7)}</div>',
        unsafe_allow_html=True
    )

    status_box.warning(
        f"MCB TRIP → {trip_time * 1000:.2f} ms"
    )

    update_machine_state(
        "MCB TRIPPED",
        "ON",
        "TRIPPED",
        round(test_current, 2),
        round(trip_time * 1000, 3),
        rating,
        7
    )

    progress.progress(75)
    time.sleep(0.7)


    # ========================================================
    # STEP 8
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(8)}</div>',
        unsafe_allow_html=True
    )

    status_box.info("CONTACTOR OFF")

    update_machine_state(
        "CONTACTOR OFF",
        "OFF",
        "TRIPPED",
        0,
        round(trip_time * 1000, 3),
        rating,
        8
    )

    progress.progress(82)
    time.sleep(0.7)


    # ========================================================
    # STEP 9
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(9)}</div>',
        unsafe_allow_html=True
    )

    status_box.info("TEST ANALYSIS")

    update_machine_state(
        "TEST ANALYSIS",
        "OFF",
        "TRIPPED",
        0,
        round(trip_time * 1000, 3),
        rating,
        9
    )

    progress.progress(90)
    time.sleep(0.7)


    # ========================================================
    # STEP 10 — AI PREDICTION (UNCHANGED)
    # ========================================================

    timeline_box.markdown(
        f'<div class="panel"><div class="panel-header"><div class="panel-title">'
        f'<span class="panel-title-icon">◈</span>TEST STATUS</div></div>'
        f'{render_running_timeline(10)}</div>',
        unsafe_allow_html=True
    )

    status_box.info("AI DIAGNOSTICS")

    features = pd.DataFrame(
        [{
            "rating": rating,
            "voltage": voltage,
            "frequency": frequency,
            "resistance": resistance,
            "inductance": inductance,
            "reactance": reactance,
            "impedance": impedance,
            "power_factor": power_factor,
            "test_multiplier": test_multiplier,
            "test_current": test_current,
            "peak_current": peak_current,
            "rms_current": rms_current,
            "trip_time": trip_time,
            "i2t": i2t
        }]
    )

    if model_loaded:

        prediction = model.predict(
            features
        )[0]

        probabilities = model.predict_proba(
            features
        )[0]

        confidence = (
            float(np.max(probabilities)) *
            100
        )

    else:

        prediction = "MODEL OFFLINE"
        confidence = 0.0


    # ========================================================
    # FINAL MACHINE STATE (UNCHANGED)
    # ========================================================

    update_machine_state(
        "TEST COMPLETE",
        "OFF",
        str(prediction),
        0,
        round(trip_time * 1000, 3),
        rating,
        10
    )

    progress.progress(100)
    time.sleep(0.5)


    # ========================================================
    # SAVE SESSION RESULT (UNCHANGED)
    # ========================================================

    st.session_state.test_running = False
    st.session_state.test_completed = True
    st.session_state.result = str(prediction)
    st.session_state.confidence = confidence

    st.session_state.last_test = {
        "test_current": test_current,
        "peak_current": peak_current,
        "rms_current": rms_current,
        "trip_time": trip_time * 1000,
        "i2t": i2t
    }

    # --------------------------------------------------------
    # HISTORY (UNCHANGED)
    # --------------------------------------------------------

    st.session_state.history.append(
        {
            "Timestamp":
                pd.Timestamp.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),

            "MCB Rating (A)":
                rating,

            "Type":
                characteristic,

            "Poles":
                poles,

            "Voltage (V)":
                voltage,

            "Test Current (A)":
                round(test_current, 2),

            "Peak Current (A)":
                round(peak_current, 2),

            "Trip Time (ms)":
                round(trip_time * 1000, 3),

            "I²t (A²s)":
                round(i2t, 2),

            "AI Result":
                prediction,

            "Confidence (%)":
                round(confidence, 2)
        }
    )

    st.rerun()


# ============================================================
# DASHBOARD BODY
# ============================================================

st.markdown(
    "<div class='hline'></div>",
    unsafe_allow_html=True
)


# ============================================================
# ROW 1 — TEST STATUS | LIVE MEASUREMENTS | DIGITAL TWIN
# ============================================================

col1, col2, col3 = st.columns(
    [1.0, 1.3, 1.55],
    gap="small"
)


# ============================================================
# TEST STATUS
# ============================================================

with col1:

    steps_display = [
        "SYSTEM PRE-CHECK",
        "SAFETY INTERLOCK",
        "R / XL CONFIGURATION",
        "CONTACTOR K1 ON",
        "FAULT CURRENT",
        "DATA ACQUISITION",
        "MCB TRIP",
        "CONTACTOR OFF",
        "TEST ANALYSIS",
        "AI DIAGNOSTICS"
    ]

    tl_html = '<div class="timeline-wrap">'

    for i, step_name in enumerate(steps_display):
        num = i + 1

        if st.session_state.test_completed:
            nc = "tl-num tl-done"
            lc = "tl-label tl-label-done"
            sym = "✓"
        elif num == 1:
            nc = "tl-num tl-active"
            lc = "tl-label tl-label-active"
            sym = "1"
        else:
            nc = "tl-num"
            lc = "tl-label"
            sym = str(num)

        conn = '<div class="tl-connector"></div>' if i < len(steps_display) - 1 else ''

        tl_html += f"""
        <div class="tl-row">
            <div class="{nc}">{sym}</div>
            {conn}
            <div class="{lc}">{step_name}</div>
        </div>
        """

    tl_html += '</div>'

    status_suffix = ""
    if st.session_state.test_completed:
        result_val = st.session_state.result
        if result_val == "NORMAL":
            status_suffix = '<span style="color:#10B981;font-size:10px;font-weight:700;margin-left:8px">● PASS</span>'
        elif result_val == "ABNORMAL":
            status_suffix = '<span style="color:#F59E0B;font-size:10px;font-weight:700;margin-left:8px">● WARN</span>'
        else:
            status_suffix = '<span style="color:#6B7280;font-size:10px;font-weight:700;margin-left:8px">● DONE</span>'

    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-header">
                <div class="panel-title">
                    <span class="panel-title-icon">◈</span>
                    TEST STATUS
                    {status_suffix}
                </div>
            </div>
            {tl_html}
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# LIVE MEASUREMENTS
# ============================================================

with col2:

    if st.session_state.last_test:
        d = st.session_state.last_test
        tc_val = f"{d['test_current']:.2f} A"
        pc_val = f"{d['peak_current']:.2f} A"
        rc_val = f"{d['rms_current']:.2f} A"
        tt_val = f"{d['trip_time']:.2f} ms"
        i2t_val = f"{d['i2t']:.1f} A²s"
        val_cls = "meas-value"
    else:
        tc_val = "—"
        pc_val = "—"
        rc_val = "—"
        tt_val = "—"
        i2t_val = "—"
        val_cls = "meas-value meas-pending"

    st.markdown(
        f"""
        <div class="panel">

            <div class="panel-header">
                <div class="panel-title">
                    <span class="panel-title-icon">◒</span>
                    LIVE MEASUREMENTS
                </div>
            </div>

            <div class="meas-grid">

                <div class="meas-card">
                    <div class="meas-label">
                        <span class="meas-label-icon">ϟ</span>
                        Test Current
                    </div>
                    <div class="{val_cls}">{tc_val}</div>
                </div>

                <div class="meas-card">
                    <div class="meas-label">
                        <span class="meas-label-icon">◒</span>
                        Peak Current
                    </div>
                    <div class="{val_cls}">{pc_val}</div>
                </div>

                <div class="meas-card">
                    <div class="meas-label">
                        <span class="meas-label-icon">∿</span>
                        RMS Current
                    </div>
                    <div class="{val_cls}">{rc_val}</div>
                </div>

                <div class="meas-card">
                    <div class="meas-label">
                        <span class="meas-label-icon">◷</span>
                        Trip Time
                    </div>
                    <div class="{val_cls}">{tt_val}</div>
                </div>

                <div class="meas-card full-width">
                    <div class="meas-label">
                        <span class="meas-label-icon">∫</span>
                        I²t &nbsp;(Joule Integral)
                    </div>
                    <div class="{val_cls}">{i2t_val}</div>
                </div>

            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# DIGITAL TWIN
# ============================================================

with col3:

    st.markdown(
        """
        <div class="panel">

            <div class="panel-header">
                <div class="panel-title">
                    <span class="panel-title-icon">◈</span>
                    DIGITAL TWIN
                </div>
                <div class="dt-connected-badge">
                    <div class="dt-connected-dot"></div>
                    CONNECTED
                </div>
            </div>

            <div class="panel-subtitle">
                Real-time virtual representation of the MCB test station
            </div>

            <div class="dt-flow">

                <div class="dt-node">
                    <div class="dt-circle">ϟ</div>
                    <div class="dt-node-name">HIGH<br>CURRENT<br>SOURCE</div>
                </div>

                <div class="dt-arrow">→</div>

                <div class="dt-node">
                    <div class="dt-circle">≋</div>
                    <div class="dt-node-name">R<br>BANK</div>
                </div>

                <div class="dt-arrow">→</div>

                <div class="dt-node">
                    <div class="dt-circle">∿</div>
                    <div class="dt-node-name">XL<br>BANK</div>
                </div>

                <div class="dt-arrow">→</div>

                <div class="dt-node">
                    <div class="dt-circle">⚙</div>
                    <div class="dt-node-name">K1<br>CONTACTOR</div>
                </div>

                <div class="dt-arrow">→</div>

                <div class="dt-node">
                    <div class="dt-circle">▣</div>
                    <div class="dt-node-name">MCB<br>UNDER<br>TEST</div>
                </div>

                <div class="dt-arrow">→</div>

                <div class="dt-node">
                    <div class="dt-circle">⛨</div>
                    <div class="dt-node-name">ARC<br>CHUTE</div>
                </div>

            </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        "<div style='height:8px'></div>",
        unsafe_allow_html=True
    )

    if st.button(
        "↗   OPEN DIGITAL TWIN",
        use_container_width=True
    ):
        st.info(
            "🔗 Digital Twin: http://localhost:8000  —  "
            "Serve the digital_twin/ folder with a local HTTP server "
            "(e.g. python -m http.server 8000 --directory digital_twin)"
        )


# ============================================================
# ROW 2 — WAVEFORM | AI DIAGNOSTICS | RESULT
# ============================================================

st.markdown(
    "<div style='height:10px'></div>",
    unsafe_allow_html=True
)

wave_col, ai_col, result_col = st.columns(
    [1.75, 1.15, 0.80],
    gap="small"
)


# ============================================================
# FAULT CURRENT WAVEFORM
# ============================================================

with wave_col:

    waveform_current = (
        st.session_state.last_test["test_current"]
        if st.session_state.last_test
        else test_current
    )

    t_wave = np.linspace(0, 0.05, 1000)

    current_wave = (
        waveform_current *
        np.sqrt(2) *
        np.sin(
            2 *
            np.pi *
            frequency *
            t_wave
        )
    )

    # Optional: add DC offset decay to simulate asymmetric fault current
    dc_offset = (
        waveform_current *
        0.9 *
        np.exp(-t_wave / 0.015)
    )

    current_wave_fault = current_wave + dc_offset

    fig = go.Figure()

    # DC offset envelope (subtle)
    fig.add_trace(
        go.Scatter(
            x=t_wave * 1000,
            y=dc_offset,
            mode="lines",
            name="DC Offset",
            line=dict(
                color="rgba(255,148,24,0.18)",
                width=1,
                dash="dot"
            ),
            hoverinfo="skip"
        )
    )

    # Main fault current waveform
    fig.add_trace(
        go.Scatter(
            x=t_wave * 1000,
            y=current_wave_fault,
            mode="lines",
            name=f"Fault Current ({waveform_current:.1f} A rms)",
            line=dict(
                color="#FF9418",
                width=2
            ),
            fill="tozeroy",
            fillcolor="rgba(255,148,24,0.04)"
        )
    )

    fig.update_layout(
        height=240,
        margin=dict(l=52, r=12, t=28, b=44),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#080B10",
        font=dict(
            color="#4B5563",
            size=10,
            family="JetBrains Mono, monospace"
        ),
        xaxis=dict(
            title="Time (ms)",
            gridcolor="#0E1219",
            gridwidth=1,
            zerolinecolor="#1A2030",
            zerolinewidth=1,
            tickfont=dict(size=10, color="#4B5563"),
            title_font=dict(size=10, color="#6B7280"),
            showline=True,
            linecolor="#1A2030"
        ),
        yaxis=dict(
            title="Current (A)",
            gridcolor="#0E1219",
            gridwidth=1,
            zerolinecolor="#1A2030",
            zerolinewidth=1,
            tickfont=dict(size=10, color="#4B5563"),
            title_font=dict(size=10, color="#6B7280"),
            showline=True,
            linecolor="#1A2030"
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            y=1.08,
            x=0.0,
            font=dict(size=9, color="#6B7280"),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)"
        )
    )

    # Panel wrapper
    st.markdown(
        """
        <div class="panel" style="padding-bottom:6px">
            <div class="wave-header">
                <div class="panel-title">
                    <span class="panel-title-icon">〽</span>
                    FAULT CURRENT WAVEFORM
                </div>
                <div class="wave-badge">50 Hz</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "responsive": True
        }
    )


# ============================================================
# AI DIAGNOSTICS
# ============================================================

with ai_col:

    pred_val = st.session_state.result

    # Color class mapping
    if pred_val == "NORMAL":
        pred_cls = "ai-normal"
        status_color = "#10B981"
    elif pred_val == "ABNORMAL":
        pred_cls = "ai-abnormal"
        status_color = "#F59E0B"
    elif pred_val not in ["--", "MODEL OFFLINE"]:
        pred_cls = "ai-fail"
        status_color = "#EF4444"
    else:
        pred_cls = "ai-pending"
        status_color = "#374151"

    conf_display = (
        f"{st.session_state.confidence:.1f}%"
        if st.session_state.test_completed
        else "—"
    )

    model_status_display = "ONLINE" if model_loaded else "OFFLINE"
    model_name = "Random Forest"
    model_status_color = "#10B981" if model_loaded else "#EF4444"

    st.markdown(
        f"""
        <div class="panel">

            <div class="panel-header">
                <div class="panel-title">
                    <span class="panel-title-icon" style="color:#A78BFA">◉</span>
                    AI DIAGNOSTICS
                </div>
            </div>

            <div class="ai-grid">

                <div class="ai-card">
                    <div class="ai-card-label">AI Prediction</div>
                    <div class="ai-card-value {pred_cls}">{pred_val}</div>
                </div>

                <div class="ai-card">
                    <div class="ai-card-label">Confidence</div>
                    <div class="ai-card-value ai-purple">{conf_display}</div>
                </div>

                <div class="ai-card">
                    <div class="ai-card-label">Model Status</div>
                    <div class="ai-card-value" style="color:{model_status_color};font-size:13px">
                        {model_status_display}
                    </div>
                </div>

                <div class="ai-card">
                    <div class="ai-card-label">Model</div>
                    <div class="ai-card-value ai-purple" style="font-size:11px;line-height:1.3">
                        {model_name}
                    </div>
                </div>

            </div>

            <div class="ai-status-row">
                <div class="ai-status-dot" style="background:{status_color}"></div>
                <div class="ai-status-text">
                    AI-assisted anomaly classification based on
                    measured virtual test parameters.
                </div>
            </div>

            <div class="ai-disclaimer">
                ⚠ Engineering demonstrator only. AI output does not constitute
                IEC certification or laboratory-grade validation.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# TEST RESULT
# ============================================================

with result_col:

    result = st.session_state.result

    if result == "NORMAL":
        ring_cls = "normal"
        sym_cls = "normal"
        symbol = "✓"
        label = "NORMAL"
        hint = "MCB tripped within<br>expected parameters."
    elif result == "ABNORMAL":
        ring_cls = "abnormal"
        sym_cls = "abnormal"
        symbol = "!"
        label = "ABNORMAL"
        hint = "Anomalous behaviour<br>detected by AI model."
    elif result not in ["--", "MODEL OFFLINE"]:
        ring_cls = "fail"
        sym_cls = "fail"
        symbol = "✕"
        label = "FAIL"
        hint = "Test parameters<br>outside limits."
    else:
        ring_cls = ""
        sym_cls = ""
        symbol = "—"
        label = ""
        hint = "Result will appear<br>after test completion."

    st.markdown(
        f"""
        <div class="panel">

            <div class="panel-header">
                <div class="panel-title">
                    <span class="panel-title-icon">✦</span>
                    TEST RESULT
                </div>
            </div>

            <div class="result-wrap">

                <div class="result-ring {ring_cls}">
                    <div class="result-symbol {sym_cls}">{symbol}</div>
                </div>

                <div class="result-label {sym_cls}">{label}</div>

                <div class="result-hint">{hint}</div>

            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# ROW 3 — TEST HISTORY
# ============================================================

st.markdown(
    "<div style='height:10px'></div>",
    unsafe_allow_html=True
)

# History header
st.markdown(
    """
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px">
        <div class="panel-title" style="font-size:11px">
            <span class="panel-title-icon">▦</span>
            TEST HISTORY
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

if len(st.session_state.history) > 0:

    history_df = pd.DataFrame(
        st.session_state.history
    )

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    col_dl, col_spacer = st.columns([1, 4])

    with col_dl:

        csv_data = history_df.to_csv(
            index=False
        )

        st.download_button(
            "⇩  DOWNLOAD TEST REPORT",
            data=csv_data,
            file_name="MCB_VISION_Test_Report.csv",
            mime="text/csv"
        )

else:

    st.markdown(
        """
        <div class="panel" style="padding:20px;text-align:center">
            <div style="color:#1A2030;font-size:24px;margin-bottom:8px">▦</div>
            <div style="color:#2A3040;font-size:11px;font-weight:600;letter-spacing:0.08em;text-transform:uppercase">
                No Test Records
            </div>
            <div style="color:#1E2530;font-size:10px;margin-top:4px">
                Run a virtual test to populate the history table.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        <div class="footer-main">
            MCB-VISION &nbsp;·&nbsp; Automated Virtual MCB Testing Platform
            &nbsp;·&nbsp; IEC 60898-1 Engineering Demonstrator
        </div>
        <div class="footer-disclaimer">
            <span>⚠</span>
            This software prototype is a virtual engineering demonstrator
            and does not replace certified laboratory testing.
            Results are for research and educational purposes only.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)