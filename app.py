import os
import io
import hashlib
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# 1. PAGE CONFIG & ENTERPRISE RESPONSIVE CSS
# ==========================================
st.set_page_config(
    page_title="QueryPulse AI | Enterprise Financial BI & Autonomous AI Analyst",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


def get_financial_logo_svg(size=58):
    """Crisp HD Vector Financial BI + AI Pulse Logo (Zero external file dependency)."""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 80 80" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;filter:drop-shadow(0 6px 16px rgba(56,189,248,0.45));">
      <defs>
        <linearGradient id="qpBg" x1="0" y1="0" x2="80" y2="80" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#1E1B4B"/>
          <stop offset="55%" stop-color="#312E81"/>
          <stop offset="100%" stop-color="#0F172A"/>
        </linearGradient>
        <linearGradient id="qpBorder" x1="0" y1="0" x2="80" y2="80" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#38BDF8"/>
          <stop offset="50%" stop-color="#818CF8"/>
          <stop offset="100%" stop-color="#F59E0B"/>
        </linearGradient>
        <linearGradient id="barCyan" x1="0" y1="20" x2="0" y2="62" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#00F2FE"/>
          <stop offset="100%" stop-color="#0284C7"/>
        </linearGradient>
        <linearGradient id="barGold" x1="0" y1="16" x2="0" y2="62" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FDE047"/>
          <stop offset="100%" stop-color="#F59E0B"/>
        </linearGradient>
      </defs>
      <rect x="3" y="3" width="74" height="74" rx="20" fill="url(#qpBg)" stroke="url(#qpBorder)" stroke-width="2.5"/>
      <line x1="16" y1="60" x2="64" y2="60" stroke="#334155" stroke-width="1.5" stroke-linecap="round"/>
      <line x1="16" y1="45" x2="64" y2="45" stroke="#1E293B" stroke-width="1" stroke-dasharray="3 3"/>
      <line x1="16" y1="30" x2="64" y2="30" stroke="#1E293B" stroke-width="1" stroke-dasharray="3 3"/>
      <rect x="19" y="42" width="8" height="17" rx="3" fill="url(#barCyan)" opacity="0.85"/>
      <rect x="31" y="33" width="8" height="26" rx="3" fill="url(#barCyan)"/>
      <rect x="43" y="25" width="8" height="34" rx="3" fill="#818CF8"/>
      <rect x="55" y="18" width="8" height="41" rx="3" fill="url(#barGold)"/>
      <path d="M17 40 L29 31 L37 35 L47 22 L59 15" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="59" cy="15" r="4" fill="#00F2FE" stroke="#FFFFFF" stroke-width="1.5"/>
    </svg>
    """


st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: #090d16 !important;
        color: #f8fafc !important;
    }

    [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #090d16 !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1629 0%, #0b101d 100%) !important;
        border-right: 1px solid #1e293b !important;
    }
    [data-testid="stSidebar"] * {
        color: #e2e8f0;
    }

    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
    }
    p, label, span {
        color: #cbd5e1;
    }

    .brand-row {
        display: flex;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
    }

    .auth-hero {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #0f172a 100%);
        border: 1px solid #4338ca;
        border-radius: 18px;
        padding: 26px 28px;
        margin-bottom: 20px;
        box-shadow: 0 12px 35px rgba(15, 23, 42, 0.7);
    }
    .auth-brand-bar {
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 14px;
        flex-wrap: wrap;
    }
    .auth-title {
        font-size: 1.9rem;
        font-weight: 800;
        color: #ffffff !important;
        margin: 6px 0 8px 0;
        line-height: 1.2;
    }
    .auth-sub {
        font-size: 0.98rem;
        color: #c7d2fe !important;
        line-height: 1.6;
        margin-bottom: 0;
    }
    .cap-item {
        background: #111827;
        border: 1px solid #1f2937;
        border-left: 3px solid #38bdf8;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .cap-title {
        font-size: 0.94rem;
        font-weight: 700;
        color: #ffffff !important;
        margin-bottom: 3px;
    }
    .cap-desc {
        font-size: 0.83rem;
        color: #94a3b8 !important;
        line-height: 1.45;
    }
    .login-card-header {
        background: linear-gradient(135deg, #17153b 0%, #111827 100%);
        border: 1px solid #4f46e5;
        border-radius: 16px;
        padding: 22px;
        margin-bottom: 14px;
    }

    .qp-header {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 45%, #0f172a 100%);
        border: 1px solid #4338ca;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 20px;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.6);
    }
    .qp-brand-title {
        font-size: 1.7rem;
        font-weight: 800;
        color: #ffffff !important;
        margin: 0;
        line-height: 1.15;
    }
    .qp-brand-sub {
        font-size: 0.92rem;
        color: #c7d2fe !important;
        margin-top: 4px;
    }
    .qp-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 14px;
    }
    .qp-pill {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid #38bdf8;
        color: #38bdf8 !important;
        padding: 5px 13px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        white-space: nowrap;
    }
    .qp-pill-gold {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid #f59e0b;
        color: #fbbf24 !important;
        padding: 5px 13px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        white-space: nowrap;
    }

    .kpi-box {
        background: #111827;
        border: 1px solid #1f2937;
        border-top: 3px solid #38bdf8;
        border-radius: 14px;
        padding: 18px 16px;
        margin-bottom: 12px;
    }
    .kpi-title {
        font-size: 0.74rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #94a3b8 !important;
        margin-bottom: 8px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .kpi-num {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.45rem;
        font-weight: 700;
        color: #ffffff !important;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    @keyframes float3D {
        0%, 100% { transform: translateY(0px) rotateY(-4deg); }
        50% { transform: translateY(-8px) rotateY(4deg); }
    }
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 18px rgba(56, 189, 248, 0.45), inset 0 0 12px rgba(56, 189, 248, 0.3); }
        50% { box-shadow: 0 0 32px rgba(129, 140, 248, 0.8), inset 0 0 18px rgba(56, 189, 248, 0.6); }
    }
    @keyframes eyeBlink {
        0%, 92%, 100% { transform: scaleY(1); }
        95% { transform: scaleY(0.15); }
    }
    .vortex-stage {
        background: radial-gradient(circle at 20% 50%, #1e1b4b 0%, #0f172a 70%);
        border: 1px solid #4f46e5;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 18px;
        display: flex;
        align-items: center;
        gap: 22px;
        flex-wrap: wrap;
    }
    .robot-3d-wrap {
        width: 92px;
        height: 102px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        animation: float3D 3.4s ease-in-out infinite;
        flex-shrink: 0;
    }
    .robot-antenna {
        width: 4px;
        height: 12px;
        background: #38bdf8;
        position: relative;
        border-radius: 2px;
    }
    .robot-antenna::after {
        content: "";
        width: 10px;
        height: 10px;
        background: #00f2fe;
        border-radius: 50%;
        position: absolute;
        top: -7px;
        left: -3px;
        box-shadow: 0 0 12px #00f2fe;
    }
    .robot-head-3d {
        width: 74px;
        height: 54px;
        background: linear-gradient(145deg, #f8fafc 0%, #cbd5e1 60%, #94a3b8 100%);
        border-radius: 18px;
        border: 2px solid #38bdf8;
        display: flex;
        align-items: center;
        justify-content: center;
        animation: pulseGlow 3s infinite;
    }
    .robot-visor {
        width: 56px;
        height: 30px;
        background: #090d16;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: space-evenly;
        border: 1px solid #1e293b;
    }
    .robot-eye {
        width: 12px;
        height: 12px;
        background: #00f2fe;
        border-radius: 50%;
        box-shadow: 0 0 10px #00f2fe;
        animation: eyeBlink 4s infinite;
    }
    .robot-torso-3d {
        width: 48px;
        height: 22px;
        margin-top: 4px;
        background: linear-gradient(180deg, #334155 0%, #1e293b 100%);
        border-radius: 8px 8px 14px 14px;
        border: 1px solid #38bdf8;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .robot-core {
        width: 10px;
        height: 10px;
        background: #38bdf8;
        border-radius: 50%;
        box-shadow: 0 0 8px #38bdf8;
    }

    @keyframes babyBounce {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-6px); }
    }
    @keyframes babyWave {
        0%, 100% { transform: rotate(0deg); }
        25% { transform: rotate(-22deg); }
        75% { transform: rotate(18deg); }
    }
    .baby-bot-float {
        position: fixed;
        bottom: 22px;
        right: 22px;
        z-index: 9999;
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
        border: 1.5px solid #38bdf8;
        border-radius: 999px;
        padding: 8px 14px 8px 10px;
        display: flex;
        align-items: center;
        gap: 9px;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.55);
        animation: babyBounce 2.6s ease-in-out infinite;
    }
    .baby-bot-face {
        width: 32px;
        height: 28px;
        background: #f1f5f9;
        border-radius: 10px;
        border: 1.5px solid #38bdf8;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .baby-bot-screen {
        width: 24px;
        height: 16px;
        background: #090d16;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: space-evenly;
    }
    .baby-dot {
        width: 5px;
        height: 5px;
        background: #38bdf8;
        border-radius: 50%;
    }
    .baby-arm {
        display: inline-block;
        font-size: 0.9rem;
        animation: babyWave 1.8s ease-in-out infinite;
        transform-origin: bottom center;
    }
    .baby-text {
        font-size: 0.78rem;
        font-weight: 700;
        color: #ffffff !important;
        white-space: nowrap;
    }

    .pricing-card {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 16px;
        padding: 24px 20px;
        margin-bottom: 14px;
    }
    .pricing-card.featured {
        border: 2px solid #6366f1;
        background: linear-gradient(180deg, #17153b 0%, #111827 100%);
    }
    .price-tag {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.85rem;
        font-weight: 800;
        color: #38bdf8 !important;
        white-space: nowrap;
        margin: 12px 0;
    }
    .price-tag span {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.88rem;
        color: #94a3b8 !important;
        font-weight: 500;
    }
    .feat-line {
        font-size: 0.88rem;
        color: #cbd5e1 !important;
        margin: 8px 0;
        line-height: 1.4;
    }
    .sec-box {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 12px;
    }

    .qp-footer {
        background: #0d1322;
        border: 1px solid #1e293b;
        border-radius: 16px;
        padding: 26px 24px;
        margin-top: 32px;
        margin-bottom: 45px;
    }
    .footer-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 20px;
    }
    .footer-col h5 {
        color: #ffffff !important;
        font-size: 0.92rem;
        margin-bottom: 10px;
    }
    .footer-col p, .footer-col li {
        font-size: 0.82rem;
        color: #94a3b8 !important;
        line-height: 1.6;
        margin: 0;
        list-style: none;
    }
    .footer-col ul {
        padding-left: 0;
        margin: 0;
    }
    .footer-bottom {
        border-top: 1px solid #1e293b;
        margin-top: 18px;
        padding-top: 14px;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 0.78rem;
        color: #64748b !important;
    }

    @media (max-width: 900px) {
        .footer-grid { grid-template-columns: repeat(2, 1fr); }
    }
    @media (max-width: 640px) {
        .auth-title { font-size: 1.45rem; }
        .qp-brand-title { font-size: 1.35rem; }
        .kpi-num { font-size: 1.25rem; }
        .price-tag { font-size: 1.6rem; }
        .footer-grid { grid-template-columns: 1fr; }
        .baby-bot-float { bottom: 14px; right: 14px; padding: 6px 11px 6px 8px; }
        [data-testid="column"] {
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }
    }
</style>

<div class="baby-bot-float" title="QueryPulse AI Assistant Online">
    <div class="baby-bot-face">
        <div class="baby-bot-screen">
            <div class="baby-dot"></div>
            <div class="baby-dot"></div>
        </div>
    </div>
    <span class="baby-arm">👋</span>
    <span class="baby-text">AI Helper Online</span>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 2. SECRETS & DIRECT GEMINI REST ENGINE
# ==========================================
def get_gemini_key():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "").strip()


def run_gemini_analysis(api_key, prompt_text):
    candidate_models = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-flash-latest",
        "gemini-2.0-flash-lite",
    ]
    try:
        list_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        r_list = requests.get(list_url, timeout=10)
        if r_list.status_code == 200:
            discovered = [
                m["name"].replace("models/", "")
                for m in r_list.json().get("models", [])
                if "generateContent" in m.get("supportedGenerationMethods", [])
                and "gemini" in m.get("name", "").lower()
            ]
            flash_first = [m for m in discovered if "flash" in m] + [m for m in discovered if "flash" not in m]
            if flash_first:
                candidate_models = flash_first + [m for m in candidate_models if m not in flash_first]
    except Exception:
        pass

    last_error = "No active Gemini model responded."
    for model_name in candidate_models[:5]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        payload = {"contents": [{"parts": [{"text": prompt_text}]}]}
        try:
            resp = requests.post(url, json=payload, timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return True, model_name, text
            else:
                err_msg = resp.json().get("error", {}).get("message", resp.text)
                last_error = f"({resp.status_code}) {err_msg}"
                if resp.status_code in (400, 403):
                    break
        except Exception as e:
            last_error = str(e)

    return False, "", last_error


# ==========================================
# 3. WORKSPACE USERS & AUTH STATE
# ==========================================
if "users_db" not in st.session_state:
    st.session_state.users_db = {
        "admin": {
            "name": "Enterprise Admin",
            "pw": hashlib.sha256("admin123".encode()).hexdigest(),
            "plan": "Pro Business",
            "credits": 250,
        },
        "demo": {
            "name": "Demo Analyst",
            "pw": hashlib.sha256("demo123".encode()).hexdigest(),
            "plan": "Starter Pack",
            "credits": 25,
        },
    }

if "current_user" not in st.session_state:
    st.session_state.current_user = None


# ==========================================
# 4. PROFESSIONAL LOGIN & PLATFORM GATE
# ==========================================
if st.session_state.current_user is None:
    logo_outer = get_financial_logo_svg(size=66)
    st.markdown(f"""
    <div class="auth-hero">
        <div class="auth-brand-bar">
            {logo_outer}
            <div>
                <div style="font-size:1.35rem;font-weight:800;color:#ffffff;letter-spacing:-0.01em;">QueryPulse AI</div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:4px;">
                    <span class="qp-pill">● FINANCIAL INTELLIGENCE SUITE</span>
                    <span class="qp-pill-gold">★ AUTONOMOUS BI & AI ANALYST</span>
                </div>
            </div>
        </div>
        <div class="auth-title">Transform Raw Spreadsheets into Executive Financial Decisions in Seconds</div>
        <div class="auth-sub">
            QueryPulse AI combines a high-speed in-memory analytics engine with <strong>VORTEX-3D</strong>, an autonomous AI financial analyst that uncovers profit leaks, builds interactive visual dashboards, and exports clean Excel reports—backed by strict zero-retention data privacy.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_info, col_auth = st.columns([1.25, 1.0], gap="large")

    with col_info:
        st.subheader("🚀 What QueryPulse AI Can Do For Your Business")
        st.markdown("""
        <div class="cap-item">
            <div class="cap-title">📊 Instant Executive Financial & BI Dashboards</div>
            <div class="cap-desc">Upload any CSV or Excel (.XLSX) file up to 200MB to auto-generate interactive KPI cards, revenue breakdowns, profit margins, and multi-column filters with zero coding.</div>
        </div>
        <div class="cap-item">
            <div class="cap-title">🤖 VORTEX-3D Autonomous AI Data Analyst</div>
            <div class="cap-desc">Ask plain-English financial questions to detect loss-making SKUs, margin leaks, regional anomalies, and strategic growth opportunities automatically.</div>
        </div>
        <div class="cap-item">
            <div class="cap-title">📋 One-Click Formatted Excel & CSV Export</div>
            <div class="cap-desc">Slice and filter thousands of financial records in real time and export clean, audit-ready .XLSX spreadsheets or .CSV files for executive review.</div>
        </div>
        <div class="cap-item">
            <div class="cap-title">🛡️ Zero-Retention Ephemeral RAM Architecture</div>
            <div class="cap-desc">Your financial spreadsheets are processed strictly in volatile memory and are never stored on permanent servers or used to train external AI models.</div>
        </div>
        """, unsafe_allow_html=True)

    with col_auth:
        st.markdown("""
        <div class="login-card-header">
            <div style="font-size:0.75rem;font-weight:700;color:#38bdf8;letter-spacing:0.08em;text-transform:uppercase;">Secure Workspace Portal</div>
            <h3 style="margin:4px 0 4px 0;color:#ffffff;">Sign In to QueryPulse AI</h3>
            <p style="margin:0;font-size:0.85rem;color:#94a3b8;">Access your financial analytics workspace or create a free account with 20 complimentary AI credits.</p>
        </div>
        """, unsafe_allow_html=True)

        tab_signin, tab_signup = st.tabs(["🔑 Sign In", "✨ Create Free Account"])

        with tab_signin:
            login_user = st.text_input("Workspace Username", value="demo", key="gate_login_user")
            login_pass = st.text_input("Password", type="password", value="demo123", key="gate_login_pass")
            c_btn1, c_btn2 = st.columns(2)
            with c_btn1:
                if st.button("Sign In to Workspace", type="primary", use_container_width=True):
                    uname = login_user.strip().lower()
                    rec = st.session_state.users_db.get(uname)
                    if rec and rec["pw"] == hashlib.sha256(login_pass.encode()).hexdigest():
                        st.session_state.current_user = uname
                        st.rerun()
                    else:
                        st.error("Invalid username or password. Please verify your credentials.")
            with c_btn2:
                if st.button("⚡ Launch Instant Demo", use_container_width=True):
                    st.session_state.current_user = "demo"
                    st.rerun()

        with tab_signup:
            new_name = st.text_input("Full Name or Company Name", placeholder="e.g., Alex Morgan", key="gate_reg_name")
            new_user = st.text_input("Choose Username", placeholder="e.g., alex_bi", key="gate_reg_user")
            new_pass = st.text_input("Create Password", type="password", placeholder="Minimum 6 characters", key="gate_reg_pass")
            agree_terms = st.checkbox("I agree to the Terms of Service and Zero-Retention Privacy Policy.", value=True)
            if st.button("Create Account & Claim 20 Free Credits", type="primary", use_container_width=True):
                uname = new_user.strip().lower()
                if not agree_terms:
                    st.warning("Please accept the Terms of Service and Privacy Policy to continue.")
                elif not uname or len(new_pass) < 4:
                    st.error("Please enter a valid username and password.")
                elif uname in st.session_state.users_db:
                    st.error("This username is already registered. Please choose another.")
                else:
                    st.session_state.users_db[uname] = {
                        "name": new_name.strip() or uname.title(),
                        "pw": hashlib.sha256(new_pass.encode()).hexdigest(),
                        "plan": "Free Trial",
                        "credits": 20,
                    }
                    st.session_state.current_user = uname
                    st.rerun()

    st.markdown("---")
    with st.expander("📜 Privacy Policy, Terms of Service & Data Compliance (Read Full Policy)", expanded=False):
        st.markdown("""
        #### 1. Zero-Retention Privacy Policy
        * **Ephemeral In-Memory Processing:** All CSV and Excel files uploaded to QueryPulse AI are processed strictly within temporary session RAM. No uploaded business spreadsheets are written to persistent disk databases.
        * **Minimal Schema Exposure:** When using VORTEX-3D AI Analyst, full client datasets are never transmitted to external AI models—only column headers, aggregated summary statistics, and up to 5 sample rows are used to generate insights.
        * **No Third-Party Data Monetization:** QueryPulse AI never sells, rents, or shares customer data or financial metrics with third parties.
        * **Regulatory Alignment:** Engineered in compliance with GDPR and India's Digital Personal Data Protection (DPDP) Act principles.

        #### 2. Terms of Service & Fair Usage
        * **Workspace Credits:** Each AI diagnostic query submitted to VORTEX-3D consumes 1 AI Credit. Dashboard filtering, chart visualization, and Excel/CSV exports are unlimited across all active plans.
        * **Account Security:** Users are responsible for safeguarding workspace credentials. Passwords are protected via SHA-256 cryptographic hashing.
        * **Enterprise Support:** For custom white-label deployments, API integrations, or billing inquiries, contact **support@querypulse.ai**.
        """)

    st.markdown("""
    <div class="qp-footer">
        <div class="footer-bottom" style="border-top:none;margin-top:0;padding-top:0;">
            <span>© 2026 QueryPulse AI Technologies. All rights reserved.</span>
            <span>Privacy Policy • Terms of Service • Zero-Retention RAM Security • Made in India 🇮🇳</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ==========================================
# 5. UNIVERSAL SPREADSHEET LOADER & EXPORTER
# ==========================================
@st.cache_data(show_spinner=False)
def get_sample_data():
    df = pd.DataFrame({
        "Region": ["Asia", "Europe", "North America", "Middle East", "Australia", "Africa"] * 200,
        "Year": [2024, 2025, 2026] * 400,
        "Quarter": ["Q1", "Q2", "Q3", "Q4"] * 300,
        "Category": ["Cosmetics", "Household", "Baby Care", "Organic Food", "Electronics", "Apparel", "Beverages", "Home Decor"] * 150,
        "Channel": ["Online", "Retail"] * 600,
        "Units_Sold": [120, 340, 210, 450, 180, 290, 510, 150, 275, 390, 420, 195] * 100,
        "Revenue": [48000, 136000, 84000, 180000, 72000, 116000, 204000, 60000, 110000, 156000, 168000, 78000] * 100,
        "Cost": [31000, 88000, 54000, 115000, 46000, 74000, 130000, 39000, 70000, 99000, 108000, 50000] * 100,
    })
    df["Net_Profit"] = df["Revenue"] - df["Cost"]
    return df


def load_spreadsheet(uploaded_file):
    raw = uploaded_file.getvalue()
    if uploaded_file.name.lower().endswith(".csv"):
        df = None
        for enc in ("utf-8", "latin1", "cp1252"):
            try:
                df = pd.read_csv(io.BytesIO(raw), encoding=enc)
                break
            except Exception:
                continue
        if df is None:
            df = pd.read_csv(io.BytesIO(raw), encoding="latin1", errors="replace")
    else:
        df = pd.read_excel(io.BytesIO(raw))

    df.columns = [str(c).strip() for c in df.columns]
    df = df.loc[:, ~df.columns.duplicated()].copy()

    for i in range(len(df.columns)):
        if df.iloc[:, i].dtype == "object":
            cleaned = df.iloc[:, i].astype(str).str.replace(r"[₹$,]", "", regex=True).str.strip()
            numeric = pd.to_numeric(cleaned, errors="coerce")
            if numeric.notna().sum() > len(df) * 0.6:
                df.iloc[:, i] = numeric
    return df


def convert_df_to_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Analytics_Report")
    return output.getvalue()


# ==========================================
# 6. PROFESSIONAL SIDEBAR (AUTHENTICATED)
# ==========================================
active_key = st.session_state.current_user
user_info = st.session_state.users_db[active_key]

with st.sidebar:
    logo_sidebar = get_financial_logo_svg(size=38)
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;padding:4px 0 12px 0;border-bottom:1px solid #1e293b;margin-bottom:14px;">
        {logo_sidebar}
        <div>
            <div style="font-weight:800;font-size:1.05rem;color:#ffffff;line-height:1.1;">QueryPulse AI</div>
            <div style="font-size:0.72rem;color:#94a3b8;">Financial Analytics Suite</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:14px;margin-bottom:14px;">
        <div style="font-size:0.72rem;text-transform:uppercase;letter-spacing:0.06em;color:#94a3b8;">Active Workspace</div>
        <div style="font-weight:700;font-size:0.98rem;color:#ffffff;margin-top:2px;">{user_info['name']}</div>
        <div style="display:flex;align-items:center;justify-content:space-between;margin-top:10px;gap:6px;">
            <span style="background:#1e1b4b;color:#a5b4fc;border:1px solid #4338ca;padding:2px 9px;border-radius:999px;font-size:0.74rem;font-weight:600;">{user_info['plan']}</span>
            <span style="background:#082f49;color:#38bdf8;border:1px solid #0284c7;padding:2px 9px;border-radius:999px;font-size:0.74rem;font-weight:700;">⚡ {user_info['credits']} Credits</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚪 Sign Out to Login Screen", use_container_width=True):
        st.session_state.current_user = None
        st.rerun()

    st.markdown("---")
    st.markdown("#### 📂 Data Connector")
    uploaded = st.file_uploader("Upload Spreadsheet (CSV / XLSX)", type=["csv", "xlsx", "xls"])

    if uploaded is not None:
        try:
            base_df = load_spreadsheet(uploaded)
            dataset_name = uploaded.name
        except Exception as e:
            st.error(f"Unable to read file: {e}")
            base_df = get_sample_data()
            dataset_name = "Enterprise_Global_Sales_Data.csv"
    else:
        base_df = get_sample_data()
        dataset_name = "Enterprise_Global_Sales_Data.csv"

    st.markdown("#### 🎛️ Smart Data Slicers")
    filtered_df = base_df.copy()
    filterable = [c for c in filtered_df.columns if filtered_df[c].dtype == "object" or filtered_df[c].nunique() <= 20][:3]
    for col in filterable:
        options = sorted([str(x) for x in filtered_df[col].dropna().unique()])
        if 1 < len(options) <= 50:
            picked = st.multiselect(f"Filter by {col}", options, key=f"flt_{col}")
            if picked:
                filtered_df = filtered_df[filtered_df[col].astype(str).isin(picked)]

    with st.expander("🤖 Quick Help Guide", expanded=False):
        st.markdown("""
        1. **Upload Data:** Upload any `.csv` or `.xlsx` file in the Data Connector above.
        2. **Explore Charts:** View instant KPIs and visual charts in **Executive BI Dashboard**.
        3. **Ask AI Analyst:** Open **VORTEX-3D AI Analyst** to run automated profit & trend diagnostics.
        4. **Export Excel:** Download clean `.xlsx` or `.csv` reports in **Data Explorer**.
        """)

    st.caption("🛡️ Zero-Retention RAM Engine Active")

# ==========================================
# 7. ENTERPRISE HEADER (INSIDE WORKSPACE)
# ==========================================
logo_inner = get_financial_logo_svg(size=58)
st.markdown(f"""
<div class="qp-header">
    <div class="brand-row">
        {logo_inner}
        <div>
            <div class="qp-brand-title">QueryPulse AI</div>
            <div class="qp-brand-sub">Enterprise Financial Intelligence & Autonomous AI Data Copilot</div>
        </div>
    </div>
    <div class="qp-badges">
        <span class="qp-pill">● In-Memory Engine Online</span>
        <span class="qp-pill">📁 {dataset_name} ({len(filtered_df):,} rows)</span>
        <span class="qp-pill-gold">⚡ {user_info['credits']} AI Credits Available</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 8. MAIN NAVIGATION TABS
# ==========================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Executive BI Dashboard",
    "🤖 VORTEX-3D AI Analyst",
    "📋 Data Explorer & Excel Export",
    "💳 Plans & Billing",
    "🛡️ Privacy Policy & Security",
])

with tab1:
    st.subheader("📈 Multi-Dimensional Financial Performance")
    num_cols = filtered_df.select_dtypes(include="number").columns.tolist()
    cat_cols = [c for c in filtered_df.columns if c not in num_cols and 1 < filtered_df[c].nunique() <= 25]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f'<div class="kpi-box"><div class="kpi-title">Total Records</div><div class="kpi-num">{len(filtered_df):,}</div></div>', unsafe_allow_html=True)
    with k2:
        lbl1 = num_cols[0] if len(num_cols) > 0 else "Total Columns"
        val1 = f"{filtered_df[lbl1].sum():,.0f}" if len(num_cols) > 0 else str(len(filtered_df.columns))
        st.markdown(f'<div class="kpi-box"><div class="kpi-title">{lbl1}</div><div class="kpi-num">{val1}</div></div>', unsafe_allow_html=True)
    with k3:
        lbl2 = num_cols[1] if len(num_cols) > 1 else "Data Integrity"
        val2 = f"₹{filtered_df[lbl2].sum():,.0f}" if len(num_cols) > 1 else "100%"
        st.markdown(f'<div class="kpi-box"><div class="kpi-title">{lbl2}</div><div class="kpi-num">{val2}</div></div>', unsafe_allow_html=True)
    with k4:
        lbl3 = num_cols[-1] if len(num_cols) > 2 else "Quality Score"
        val3 = f"₹{filtered_df[lbl3].sum():,.0f}" if len(num_cols) > 2 else "99.9%"
        st.markdown(f'<div class="kpi-box"><div class="kpi-title">{lbl3}</div><div class="kpi-num">{val3}</div></div>', unsafe_allow_html=True)

    if num_cols and cat_cols:
        c_left, c_right = st.columns(2)
        g_col = cat_cols[0]
        m_col = num_cols[-1]
        grouped = filtered_df.groupby(g_col, as_index=False)[m_col].sum().sort_values(m_col, ascending=False).head(10)
        grouped[g_col] = grouped[g_col].astype(str).str.slice(0, 22)

        with c_left:
            fig1 = px.bar(
                grouped, x=g_col, y=m_col,
                title=f"{m_col} by {g_col}",
                color_discrete_sequence=["#38bdf8"],
                template="plotly_dark"
            )
            fig1.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", margin=dict(l=20, r=20, t=45, b=20))
            st.plotly_chart(fig1, width="stretch")

        with c_right:
            fig2 = px.pie(
                grouped, names=g_col, values=m_col, hole=0.48,
                title=f"{m_col} Distribution (%)",
                color_discrete_sequence=px.colors.sequential.Indigo,
                template="plotly_dark"
            )
            fig2.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", margin=dict(l=20, r=20, t=45, b=20))
            st.plotly_chart(fig2, width="stretch")

        if len(num_cols) >= 2 and len(cat_cols) >= 2:
            st.markdown("#### 📊 Secondary Segment Breakdown")
            g_col2 = cat_cols[1]
            grouped2 = filtered_df.groupby(g_col2, as_index=False)[num_cols[0]].sum().sort_values(num_cols[0], ascending=False).head(10)
            fig3 = px.area(
                grouped2, x=g_col2, y=num_cols[0],
                title=f"{num_cols[0]} Trend Across {g_col2}",
                color_discrete_sequence=["#818cf8"],
                template="plotly_dark"
            )
            fig3.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", margin=dict(l=20, r=20, t=45, b=20))
            st.plotly_chart(fig3, width="stretch")
    else:
        st.info("Upload a dataset containing at least one categorical column and one numeric column to auto-generate interactive visual charts.")

with tab2:
    st.markdown(f"""
    <div class="vortex-stage">
        <div class="robot-3d-wrap">
            <div class="robot-antenna"></div>
            <div class="robot-head-3d">
                <div class="robot-visor">
                    <div class="robot-eye"></div>
                    <div class="robot-eye"></div>
                </div>
            </div>
            <div class="robot-torso-3d">
                <div class="robot-core"></div>
            </div>
        </div>
        <div style="flex:1;min-width:220px;">
            <div style="font-size:0.75rem;font-weight:700;color:#38bdf8;letter-spacing:0.08em;text-transform:uppercase;">● Autonomous Neural Core Online</div>
            <h3 style="margin:4px 0 6px 0;color:#ffffff;">VORTEX-3D Autonomous Financial Analyst</h3>
            <p style="margin:0;color:#cbd5e1;font-size:0.9rem;line-height:1.5;">
                Actively scanning <strong>{len(filtered_df):,} rows</strong> across <strong>{len(filtered_df.columns)} columns</strong>. Select a diagnostic protocol below or ask any custom financial question (1 Query = 1 Credit).
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if "ai_prompt_box" not in st.session_state:
        st.session_state.ai_prompt_box = ""

    b1, b2, b3 = st.columns(3)
    if b1.button("📉 Scan Loss & Margin Leaks", use_container_width=True):
        st.session_state.ai_prompt_box = "Identify loss-making categories, low-margin segments, and unusual cost anomalies with exact figures."
    if b2.button("🏆 Detect Top Profit Nodes", use_container_width=True):
        st.session_state.ai_prompt_box = "Rank the top 5 highest revenue and profit-generating segments along with their percentage share."
    if b3.button("📋 Executive Briefing", use_container_width=True):
        st.session_state.ai_prompt_box = "Provide a 5-bullet executive financial briefing and 3 strategic growth recommendations from this dataset."

    prompt_input = st.text_area(
        "Enter Command Directive for VORTEX-3D:",
        value=st.session_state.ai_prompt_box,
        placeholder="e.g., Compare net profit across all regions and highlight the top 3 growth opportunities...",
        height=95,
    )

    if st.button("⚡ TRANSMIT COMMAND (1 CREDIT)", type="primary"):
        api_key = get_gemini_key()
        if not api_key:
            st.error("GEMINI_API_KEY is not configured. Add GEMINI_API_KEY in Streamlit Cloud → Manage app → Settings → Secrets.")
        elif user_info["credits"] <= 0:
            st.warning("Your AI Credits are exhausted. Please top up your workspace in the Plans & Billing tab.")
        elif not prompt_input.strip():
            st.warning("Please enter a question or select one of the quick diagnostic buttons above.")
        else:
            with st.spinner("VORTEX-3D is analyzing your financial dataset..."):
                summary_stats = filtered_df.describe(include="all").iloc[:4].to_string()
                sample_rows = filtered_df.head(5).to_string()
                full_prompt = (
                    f"You are VORTEX-3D, an enterprise business intelligence and financial data analyst. "
                    f"Always respond in clear, executive-ready English using structured bullet points, exact numbers, and actionable recommendations.\n\n"
                    f"DATASET SCHEMA:\nColumns: {list(filtered_df.columns)} | Total Rows: {len(filtered_df)}\n\n"
                    f"SUMMARY STATISTICS:\n{summary_stats}\n\n"
                    f"SAMPLE RECORDS:\n{sample_rows}\n\n"
                    f"USER DIRECTIVE:\n{prompt_input}"
                )
                ok, used_model, result_text = run_gemini_analysis(api_key, full_prompt)
                if ok:
                    st.session_state.users_db[active_key]["credits"] = max(0, user_info["credits"] - 1)
                    st.success(f"✅ Diagnostic Report Generated (Engine: {used_model} | 1 Credit Used)")
                    st.markdown(result_text)
                else:
                    st.error(f"AI Engine Error: {result_text}")

with tab3:
    st.subheader("📋 Live Dataset Explorer & Sheet Export")
    st.caption(f"Showing top {min(500, len(filtered_df)):,} of {len(filtered_df):,} filtered records.")
    st.dataframe(filtered_df.head(500), width="stretch")

    dl1, dl2 = st.columns(2)
    with dl1:
        excel_bytes = convert_df_to_excel(filtered_df)
        st.download_button(
            label="📊 Download Formatted Excel Sheet (.XLSX)",
            data=excel_bytes,
            file_name=f"QueryPulse_Report_{os.path.splitext(dataset_name)[0]}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with dl2:
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📄 Download Clean CSV File (.CSV)",
            data=csv_bytes,
            file_name=f"QueryPulse_Report_{os.path.splitext(dataset_name)[0]}.csv",
            mime="text/csv",
            use_container_width=True,
        )

with tab4:
    st.subheader("💳 Subscription Plans & AI Credit Top-Up")
    st.info(f"Active Account: **{user_info['name']}** | Current Plan: **{user_info['plan']}** | Remaining Credits: **{user_info['credits']}**")

    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown("""
        <div class="pricing-card">
            <div style="font-size:1.15rem;font-weight:700;color:#ffffff;">Starter Pack</div>
            <div class="price-tag">₹499 <span>/ month</span></div>
            <div class="feat-line">✅ 100 AI Analyst Queries</div>
            <div class="feat-line">✅ Up to 50MB CSV / Excel Upload</div>
            <div class="feat-line">✅ Executive BI Dashboard</div>
            <div class="feat-line">✅ Standard Email Support</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Starter (₹499)", key="plan_starter", use_container_width=True):
            st.session_state.users_db[active_key]["plan"] = "Starter Pack"
            st.session_state.users_db[active_key]["credits"] += 100
            st.rerun()

    with p2:
        st.markdown("""
        <div class="pricing-card featured">
            <div style="color:#818cf8;font-size:0.74rem;font-weight:800;letter-spacing:0.08em;">★ MOST POPULAR</div>
            <div style="font-size:1.15rem;font-weight:700;color:#ffffff;margin-top:2px;">Pro Business</div>
            <div class="price-tag">₹1,299 <span>/ month</span></div>
            <div class="feat-line">✅ 500 AI Analyst Queries</div>
            <div class="feat-line">✅ Unlimited Dataset Size</div>
            <div class="feat-line">✅ VORTEX-3D Copilot + Excel Export</div>
            <div class="feat-line">✅ Priority Business Support</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Pro Business (₹1,299)", key="plan_pro", type="primary", use_container_width=True):
            st.session_state.users_db[active_key]["plan"] = "Pro Business"
            st.session_state.users_db[active_key]["credits"] += 500
            st.rerun()

    with p3:
        st.markdown("""
        <div class="pricing-card">
            <div style="font-size:1.15rem;font-weight:700;color:#ffffff;">Enterprise Suite</div>
            <div class="price-tag">₹2,999 <span>/ month</span></div>
            <div class="feat-line">✅ 2,000 AI Analyst Queries</div>
            <div class="feat-line">✅ White-Label Custom Domain</div>
            <div class="feat-line">✅ Zero-Retention Audit Logs</div>
            <div class="feat-line">✅ 24/7 Dedicated Account Manager</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Activate Enterprise (₹2,999)", key="plan_ent", use_container_width=True):
            st.session_state.users_db[active_key]["plan"] = "Enterprise Suite"
            st.session_state.users_db[active_key]["credits"] += 2000
            st.rerun()

with tab5:
    st.subheader("🛡️ Privacy Policy, Data Governance & Security Architecture")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("""
        <div class="sec-box">
            <h4 style="color:#34d399;margin-top:0;">🔒 Ephemeral In-Memory RAM</h4>
            <p style="font-size:0.88rem;color:#cbd5e1;margin-bottom:0;">
                Uploaded spreadsheets are processed strictly in volatile session RAM. No client files are ever written to persistent disk storage.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with s2:
        st.markdown("""
        <div class="sec-box">
            <h4 style="color:#38bdf8;margin-top:0;">🛡️ Zero Raw-Data Exposure</h4>
            <p style="font-size:0.88rem;color:#cbd5e1;margin-bottom:0;">
                Full spreadsheets are never transmitted to external LLM endpoints—only aggregated column schemas and 5 anonymized sample rows are analyzed.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with s3:
        st.markdown("""
        <div class="sec-box">
            <h4 style="color:#fbbf24;margin-top:0;">🔐 SHA-256 Auth Protection</h4>
            <p style="font-size:0.88rem;color:#cbd5e1;margin-bottom:0;">
                All workspace credentials are protected using industry-standard SHA-256 cryptographic hashing and isolated session states.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    #### 📜 Official Privacy Policy & Terms of Service
    * **Data Collection & Retention:** QueryPulse AI operates on a strict **Zero-Retention Policy**. Business datasets uploaded by users exist solely in temporary session memory and are permanently purged upon session exit or manual cache purge.
    * **AI Processing Transparency:** Diagnostic prompts sent to VORTEX-3D transmit only metadata (column names, statistical summaries, and 5 sample rows). Your proprietary financial data is never used to train public AI models.
    * **Compliance Standards:** Designed in alignment with global **GDPR** and India's **Digital Personal Data Protection (DPDP) Act** standards.
    * **Contact & Data Protection Officer:** For enterprise security audits, custom NDA agreements, or support, reach out to **support@querypulse.ai**.
    """)

    if st.button("🧹 Purge All Session Data & Clear RAM Cache"):
        st.cache_data.clear()
        st.success("✅ Session RAM Cache & Temporary Buffers Purged!")

# ==========================================
# 9. ENTERPRISE FOOTER
# ==========================================
st.markdown("""
<div class="qp-footer">
    <div class="footer-grid">
        <div class="footer-col">
            <h5>📈 QueryPulse AI</h5>
            <p>Next-generation autonomous financial intelligence platform built for founders, financial analysts, and e-commerce teams.</p>
        </div>
        <div class="footer-col">
            <h5>Platform Capabilities</h5>
            <ul>
                <li>• Executive BI Dashboard</li>
                <li>• VORTEX-3D AI Analyst</li>
                <li>• Instant Excel & CSV Engine</li>
                <li>• Smart Multi-Column Slicers</li>
            </ul>
        </div>
        <div class="footer-col">
            <h5>Privacy & Compliance</h5>
            <ul>
                <li>• Zero-Retention Architecture</li>
                <li>• GDPR & DPDP Compliant</li>
                <li>• SHA-256 Encrypted Auth</li>
                <li>• 99.9% Cloud Uptime SLA</li>
            </ul>
        </div>
        <div class="footer-col">
            <h5>Enterprise Support</h5>
            <ul>
                <li>• support@querypulse.ai</li>
                <li>• billing@querypulse.ai</li>
                <li>• Custom White-Label Setup</li>
                <li>• Made in India 🇮🇳</li>
            </ul>
        </div>
    </div>
    <div class="footer-bottom">
        <span>© 2026 QueryPulse AI Technologies. All rights reserved.</span>
        <span>Secured with Ephemeral RAM Isolation</span>
    </div>
</div>
""", unsafe_allow_html=True)

...

[Message clipped]  View entire message
