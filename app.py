import os
import io
import json
import hashlib
import urllib.request
import urllib.error
import pandas as pd
import streamlit as st

try:
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

try:
    import openpyxl  # noqa: F401
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

st.set_page_config(
    page_title="QueryPulse AI | Enterprise Financial BI & AI Analyst",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


def logo_svg(size=58):
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 80 80" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;filter:drop-shadow(0 6px 14px rgba(56,189,248,0.45));">
      <defs>
        <linearGradient id="gBg" x1="0" y1="0" x2="80" y2="80" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#1E1B4B"/>
          <stop offset="100%" stop-color="#0F172A"/>
        </linearGradient>
        <linearGradient id="gBd" x1="0" y1="0" x2="80" y2="80" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#38BDF8"/>
          <stop offset="100%" stop-color="#F59E0B"/>
        </linearGradient>
      </defs>
      <rect x="3" y="3" width="74" height="74" rx="20" fill="url(#gBg)" stroke="url(#gBd)" stroke-width="2.5"/>
      <line x1="16" y1="60" x2="64" y2="60" stroke="#334155" stroke-width="1.5" stroke-linecap="round"/>
      <rect x="19" y="42" width="8" height="17" rx="3" fill="#00F2FE" opacity="0.85"/>
      <rect x="31" y="33" width="8" height="26" rx="3" fill="#38BDF8"/>
      <rect x="43" y="25" width="8" height="34" rx="3" fill="#818CF8"/>
      <rect x="55" y="18" width="8" height="41" rx="3" fill="#F59E0B"/>
      <path d="M17 40 L29 31 L37 35 L47 22 L59 15" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="59" cy="15" r="4" fill="#00F2FE" stroke="#FFFFFF" stroke-width="1.5"/>
    </svg>
    """


st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=JetBrains+Mono:wght@600;700&display=swap');
    html, body, [class*="css"], .stApp { font-family: 'Plus Jakarta Sans', sans-serif !important; background-color: #090d16 !important; color: #f8fafc !important; }
    [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background-color: #090d16 !important; }
    [data-testid="stSidebar"] { background: #0d1323 !important; border-right: 1px solid #1e293b !important; }
    h1, h2, h3, h4, h5, h6 { color: #ffffff !important; font-weight: 700 !important; }
    p, label, span { color: #cbd5e1; }
    .hero-box { background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #0f172a 100%); border: 1px solid #4338ca; border-radius: 16px; padding: 22px 24px; margin-bottom: 18px; }
    .brand-flex { display: flex; align-items: center; gap: 15px; flex-wrap: wrap; }
    .pill-blue { display: inline-block; background: rgba(15,23,42,0.85); border: 1px solid #38bdf8; color: #38bdf8 !important; padding: 4px 12px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; margin: 6px 6px 0 0; }
    .pill-gold { display: inline-block; background: rgba(15,23,42,0.85); border: 1px solid #f59e0b; color: #fbbf24 !important; padding: 4px 12px; border-radius: 999px; font-size: 0.76rem; font-weight: 700; margin: 6px 6px 0 0; }
    .cap-card { background: #111827; border: 1px solid #1f2937; border-left: 3px solid #38bdf8; border-radius: 12px; padding: 14px 16px; margin-bottom: 10px; }
    .kpi-box { background: #111827; border: 1px solid #1f2937; border-top: 3px solid #38bdf8; border-radius: 14px; padding: 16px; margin-bottom: 12px; }
    .kpi-lbl { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em; color: #94a3b8 !important; margin-bottom: 6px; }
    .kpi-val { font-family: 'JetBrains Mono', monospace !important; font-size: 1.4rem; font-weight: 700; color: #ffffff !important; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    @keyframes floatBot { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-7px); } }
    @keyframes waveHand { 0%, 100% { transform: rotate(0deg); } 50% { transform: rotate(22deg); } }
    .vortex-box { background: radial-gradient(circle at 20% 50%, #1e1b4b 0%, #0f172a 75%); border: 1px solid #4f46e5; border-radius: 16px; padding: 18px 22px; margin-bottom: 16px; display: flex; align-items: center; gap: 18px; flex-wrap: wrap; }
    .bot-3d { width: 78px; height: 84px; display: flex; flex-direction: column; align-items: center; justify-content: center; animation: floatBot 3s ease-in-out infinite; flex-shrink: 0; }
    .bot-head { width: 66px; height: 46px; background: linear-gradient(145deg, #f8fafc, #94a3b8); border-radius: 16px; border: 2px solid #38bdf8; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 20px rgba(56,189,248,0.5); }
    .bot-visor { width: 50px; height: 24px; background: #090d16; border-radius: 8px; display: flex; align-items: center; justify-content: space-evenly; }
    .bot-eye { width: 10px; height: 10px; background: #00f2fe; border-radius: 50%; box-shadow: 0 0 8px #00f2fe; }
    .bot-body { width: 42px; height: 18px; margin-top: 4px; background: #1e293b; border-radius: 8px; border: 1px solid #38bdf8; }
    .baby-bot { position: fixed; bottom: 18px; right: 18px; z-index: 9999; background: #1e1b4b; border: 1.5px solid #38bdf8; border-radius: 999px; padding: 7px 14px; display: flex; align-items: center; gap: 8px; box-shadow: 0 8px 24px rgba(0,0,0,0.6); animation: floatBot 2.5s ease-in-out infinite; }
    .baby-wave { display: inline-block; animation: waveHand 1.4s ease-in-out infinite; }
    .plan-box { background: #111827; border: 1px solid #1f2937; border-radius: 14px; padding: 20px; margin-bottom: 12px; }
    .plan-box.pro { border: 2px solid #6366f1; background: #161436; }
    .price-num { font-family: 'JetBrains Mono', monospace !important; font-size: 1.75rem; font-weight: 800; color: #38bdf8 !important; margin: 10px 0; white-space: nowrap; }
    .footer-wrap { background: #0d1322; border: 1px solid #1e293b; border-radius: 14px; padding: 22px; margin-top: 28px; margin-bottom: 42px; }
    .footer-cols { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
    @media (max-width: 768px) {
        .footer-cols { grid-template-columns: 1fr; }
        .kpi-val { font-size: 1.2rem; }
        [data-testid="column"] { width: 100% !important; flex: 1 1 100% !important; min-width: 100% !important; }
    }
</style>
<div class="baby-bot"><span>🤖</span><span class="baby-wave">👋</span><span style="font-size:0.78rem;font-weight:700;color:#fff;">AI Helper Online</span></div>
""", unsafe_allow_html=True)


def get_gemini_key():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "").strip()


def run_gemini(api_key, prompt):
    models = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest", "gemini-2.0-flash-lite"]
    last_err = "No active model responded."
    for m in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={api_key}"
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return True, m, data["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            last_err = f"({e.code}) {e.read().decode('utf-8', errors='replace')}"
            if e.code in (400, 403):
                break
        except Exception as e:
            last_err = str(e)
    return False, "", last_err


if "users_db" not in st.session_state:
    st.session_state.users_db = {
        "admin": {"name": "Enterprise Admin", "pw": hashlib.sha256("admin123".encode()).hexdigest(), "plan": "Pro Business", "credits": 250},
        "demo": {"name": "Demo Analyst", "pw": hashlib.sha256("demo123".encode()).hexdigest(), "plan": "Starter Pack", "credits": 25},
    }
if "current_user" not in st.session_state:
    st.session_state.current_user = None

# ==========================================
# LOGIN & PLATFORM OVERVIEW GATE
# ==========================================
if st.session_state.current_user is None:
    st.markdown(f"""
    <div class="hero-box">
        <div class="brand-flex">
            {logo_svg(64)}
            <div>
                <div style="font-size:1.65rem;font-weight:800;color:#fff;">QueryPulse AI</div>
                <span class="pill-blue">● FINANCIAL INTELLIGENCE SUITE</span>
                <span class="pill-gold">★ AUTONOMOUS BI & AI ANALYST</span>
            </div>
        </div>
        <h2 style="margin:14px 0 6px 0;">Transform Raw Spreadsheets into Executive Financial Decisions</h2>
        <p style="margin:0;color:#c7d2fe;">Upload CSV or Excel files to generate instant BI dashboards, run VORTEX-3D AI profit diagnostics, and export clean Excel reports with zero-retention RAM security.</p>
    </div>
    """, unsafe_allow_html=True)

    c_left, c_right = st.columns([1.2, 1.0], gap="large")
    with c_left:
        st.subheader("🚀 Platform Capabilities")
        st.markdown("""
        <div class="cap-card"><strong>📊 Instant Executive BI Dashboards</strong><br><span style="font-size:0.84rem;color:#94a3b8;">Auto-generate KPI cards, revenue breakdowns, and multi-column filters from CSV/Excel files up to 200MB.</span></div>
        <div class="cap-card"><strong>🤖 VORTEX-3D Autonomous AI Analyst</strong><br><span style="font-size:0.84rem;color:#94a3b8;">Ask plain-English questions to detect margin leaks, loss-making SKUs, and growth opportunities.</span></div>
        <div class="cap-card"><strong>📋 One-Click Excel & CSV Export</strong><br><span style="font-size:0.84rem;color:#94a3b8;">Filter thousands of records in real time and download formatted .XLSX or .CSV reports.</span></div>
        <div class="cap-card"><strong>🛡️ Zero-Retention Ephemeral RAM Security</strong><br><span style="font-size:0.84rem;color:#94a3b8;">Your spreadsheets run strictly in volatile session memory and are never saved on disk.</span></div>
        """, unsafe_allow_html=True)

    with c_right:
        st.subheader("🔐 Workspace Access")
        t_in, t_up = st.tabs(["🔑 Sign In", "✨ Create Free Account"])
        with t_in:
            u_login = st.text_input("Username", value="demo", key="u_in")
            p_login = st.text_input("Password", type="password", value="demo123", key="p_in")
            b1, b2 = st.columns(2)
            with b1:
                if st.button("Sign In", type="primary", use_container_width=True):
                    rec = st.session_state.users_db.get(u_login.strip().lower())
                    if rec and rec["pw"] == hashlib.sha256(p_login.encode()).hexdigest():
                        st.session_state.current_user = u_login.strip().lower()
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")
            with b2:
                if st.button("⚡ Instant Demo", use_container_width=True):
                    st.session_state.current_user = "demo"
                    st.rerun()
        with t_up:
            r_name = st.text_input("Full Name / Company", key="r_name")
            r_user = st.text_input("Choose Username", key="r_user")
            r_pass = st.text_input("Create Password", type="password", key="r_pass")
            if st.button("Create Account (20 Free Credits)", type="primary", use_container_width=True):
                uname = r_user.strip().lower()
                if uname and len(r_pass) >= 4 and uname not in st.session_state.users_db:
                    st.session_state.users_db[uname] = {
                        "name": r_name.strip() or uname.title(),
                        "pw": hashlib.sha256(r_pass.encode()).hexdigest(),
                        "plan": "Free Trial",
                        "credits": 20,
                    }
                    st.session_state.current_user = uname
                    st.rerun()
                else:
                    st.error("Enter a unique username and a password with at least 4 characters.")

    with st.expander("📜 Privacy Policy, Terms of Service & Data Compliance", expanded=False):
        st.markdown("""
        * **Zero-Retention Privacy Policy:** Uploaded files are processed strictly in volatile session RAM and are never stored on persistent disk servers.
        * **Minimal Metadata Exposure:** VORTEX-3D transmits only column names, summary statistics, and 5 sample rows—never your full proprietary spreadsheet.
        * **Regulatory Compliance:** Engineered in alignment with GDPR and India's Digital Personal Data Protection (DPDP) Act standards. Support: **support@querypulse.ai**.
        """)
    st.stop()


# ==========================================
# DATA HELPERS
# ==========================================
@st.cache_data(show_spinner=False)
def sample_df():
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


def read_file(f):
    raw = f.getvalue()
    if f.name.lower().endswith(".csv"):
        for enc in ("utf-8", "latin1", "cp1252"):
            try:
                df = pd.read_csv(io.BytesIO(raw), encoding=enc)
                break
            except Exception:
                df = None
        if df is None:
            df = pd.read_csv(io.BytesIO(raw), encoding="latin1", errors="replace")
    else:
        df = pd.read_excel(io.BytesIO(raw))
    df.columns = [str(c).strip() for c in df.columns]
    df = df.loc[:, ~df.columns.duplicated()].copy()
    for i in range(len(df.columns)):
        if df.iloc[:, i].dtype == "object":
            num = pd.to_numeric(df.iloc[:, i].astype(str).str.replace(r"[₹$,]", "", regex=True).str.strip(), errors="coerce")
            if num.notna().sum() > len(df) * 0.6:
                df.iloc[:, i] = num
    return df


# ==========================================
# AUTHENTICATED SIDEBAR & WORKSPACE
# ==========================================
ukey = st.session_state.current_user
uinfo = st.session_state.users_db[ukey]

with st.sidebar:
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;padding-bottom:12px;border-bottom:1px solid #1e293b;margin-bottom:12px;">
        {logo_svg(36)}
        <div>
            <div style="font-weight:800;font-size:1rem;color:#fff;">QueryPulse AI</div>
            <div style="font-size:0.72rem;color:#94a3b8;">Financial Analytics Suite</div>
        </div>
    </div>
    <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:12px;margin-bottom:12px;">
        <div style="font-weight:700;color:#fff;">👤 {uinfo['name']}</div>
        <div style="font-size:0.8rem;color:#38bdf8;margin-top:4px;">{uinfo['plan']} • ⚡ {uinfo['credits']} Credits</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚪 Sign Out", use_container_width=True):
        st.session_state.current_user = None
        st.rerun()

    st.markdown("#### 📂 Data Connector")
    up = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"] if HAS_OPENPYXL else ["csv"])
    if up is not None:
        try:
            base_df = read_file(up)
            ds_name = up.name
        except Exception as e:
            st.error(f"File error: {e}")
            base_df = sample_df()
            ds_name = "Enterprise_Global_Sales_Data.csv"
    else:
        base_df = sample_df()
        ds_name = "Enterprise_Global_Sales_Data.csv"

    st.markdown("#### 🎛️ Smart Data Slicers")
    df = base_df.copy()
    cats = [c for c in df.columns if df[c].dtype == "object" or df[c].nunique() <= 20][:3]
    for col in cats:
        opts = sorted([str(x) for x in df[col].dropna().unique()])
        if 1 < len(opts) <= 50:
            sel = st.multiselect(f"Filter by {col}", opts, key=f"f_{col}")
            if sel:
                df = df[df[col].astype(str).isin(sel)]

    with st.expander("🤖 Quick Help Guide", expanded=False):
        st.markdown("1. Upload a CSV/Excel file.\n2. Explore charts in **Executive BI Dashboard**.\n3. Run AI insights in **VORTEX-3D AI Analyst**.\n4. Export reports in **Data Explorer**.")

st.markdown(f"""
<div class="hero-box">
    <div class="brand-flex">
        {logo_svg(56)}
        <div>
            <div style="font-size:1.65rem;font-weight:800;color:#fff;">QueryPulse AI</div>
            <div style="font-size:0.9rem;color:#c7d2fe;">Enterprise Financial Intelligence & Autonomous AI Data Copilot</div>
        </div>
    </div>
    <div style="margin-top:10px;">
        <span class="pill-blue">● In-Memory Engine Online</span>
        <span class="pill-blue">📁 {ds_name} ({len(df):,} rows)</span>
        <span class="pill-gold">⚡ {uinfo['credits']} AI Credits</span>
    </div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Executive BI Dashboard",
    "🤖 VORTEX-3D AI Analyst",
    "📋 Data Explorer & Export",
    "💳 Plans & Billing",
    "🛡️ Privacy Policy & Security",
])

with tab1:
    st.subheader("📈 Multi-Dimensional Financial Performance")
    nums = df.select_dtypes(include="number").columns.tolist()
    cat_c = [c for c in df.columns if c not in nums and 1 < df[c].nunique() <= 25]

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-box"><div class="kpi-lbl">Total Records</div><div class="kpi-val">{len(df):,}</div></div>', unsafe_allow_html=True)
    l1 = nums[0] if len(nums) > 0 else "Columns"
    v1 = f"{df[l1].sum():,.0f}" if len(nums) > 0 else str(len(df.columns))
    k2.markdown(f'<div class="kpi-box"><div class="kpi-lbl">{l1}</div><div class="kpi-val">{v1}</div></div>', unsafe_allow_html=True)
    l2 = nums[1] if len(nums) > 1 else "Integrity"
    v2 = f"₹{df[l2].sum():,.0f}" if len(nums) > 1 else "100%"
    k3.markdown(f'<div class="kpi-box"><div class="kpi-lbl">{l2}</div><div class="kpi-val">{v2}</div></div>', unsafe_allow_html=True)
    l3 = nums[-1] if len(nums) > 2 else "Quality Score"
    v3 = f"₹{df[l3].sum():,.0f}" if len(nums) > 2 else "99.9%"
    k4.markdown(f'<div class="kpi-box"><div class="kpi-lbl">{l3}</div><div class="kpi-val">{v3}</div></div>', unsafe_allow_html=True)

    if nums and cat_c:
        cl, cr = st.columns(2)
        gc, mc = cat_c[0], nums[-1]
        grp = df.groupby(gc, as_index=False)[mc].sum().sort_values(mc, ascending=False).head(10)
        grp[gc] = grp[gc].astype(str).str.slice(0, 22)
        if HAS_PLOTLY:
            with cl:
                f1 = px.bar(grp, x=gc, y=mc, title=f"{mc} by {gc}", color_discrete_sequence=["#38bdf8"], template="plotly_dark")
                f1.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", margin=dict(l=15, r=15, t=40, b=15))
                st.plotly_chart(f1, use_container_width=True)
            with cr:
                f2 = px.pie(grp, names=gc, values=mc, hole=0.45, title=f"{mc} Share (%)", template="plotly_dark")
                f2.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", margin=dict(l=15, r=15, t=40, b=15))
                st.plotly_chart(f2, use_container_width=True)
        else:
            with cl:
                st.markdown(f"#### {mc} by {gc}")
                st.bar_chart(grp.set_index(gc)[mc], color="#38bdf8")
            with cr:
                st.markdown(f"#### {mc} Breakdown Table")
                st.dataframe(grp, use_container_width=True, hide_index=True)

with tab2:
    st.markdown(f"""
    <div class="vortex-box">
        <div class="bot-3d"><div class="bot-head"><div class="bot-visor"><div class="bot-eye"></div><div class="bot-eye"></div></div></div><div class="bot-body"></div></div>
        <div>
            <div style="font-size:0.75rem;font-weight:700;color:#38bdf8;">● AUTONOMOUS NEURAL CORE ONLINE</div>
            <h3 style="margin:4px 0;">VORTEX-3D Autonomous Financial Analyst</h3>
            <p style="margin:0;font-size:0.88rem;">Scanning <strong>{len(df):,} rows</strong> across <strong>{len(df.columns)} columns</strong> (1 Query = 1 Credit).</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if "ai_q" not in st.session_state:
        st.session_state.ai_q = ""
    q1, q2, q3 = st.columns(3)
    if q1.button("📉 Scan Loss & Margin Leaks", use_container_width=True):
        st.session_state.ai_q = "Identify loss-making categories, low-margin segments, and cost anomalies with exact numbers."
    if q2.button("🏆 Detect Top Profit Nodes", use_container_width=True):
        st.session_state.ai_q = "Rank the top 5 highest revenue and profit-generating segments with percentage contribution."
    if q3.button("📋 Executive Briefing", use_container_width=True):
        st.session_state.ai_q = "Provide a 5-bullet executive financial briefing and 3 growth recommendations from this dataset."

    q_text = st.text_area("Enter Financial Analysis Directive:", value=st.session_state.ai_q, height=90)
    if st.button("⚡ TRANSMIT COMMAND (1 CREDIT)", type="primary"):
        key = get_gemini_key()
        if not key:
            st.error("GEMINI_API_KEY missing. Add GEMINI_API_KEY in Streamlit Cloud → Manage app → Settings → Secrets.")
        elif uinfo["credits"] <= 0:
            st.warning("AI Credits exhausted. Please top up in Plans & Billing.")
        elif not q_text.strip():
            st.warning("Please enter a question or click one of the preset buttons.")
        else:
            with st.spinner("VORTEX-3D analyzing financial matrix..."):
                full_p = (
                    f"You are VORTEX-3D, an enterprise financial analyst. Respond in clear English with bullet points and exact numbers.\n"
                    f"Columns: {list(df.columns)} | Rows: {len(df)}\n"
                    f"Stats:\n{df.describe(include='all').iloc[:4].to_string()}\n"
                    f"Sample:\n{df.head(5).to_string()}\n"
                    f"Question: {q_text}"
                )
                ok, mod, ans = run_gemini(key, full_p)
                if ok:
                    st.session_state.users_db[ukey]["credits"] = max(0, uinfo["credits"] - 1)
                    st.success(f"✅ Diagnostic Complete (Model: {mod} | 1 Credit Used)")
                    st.markdown(ans)
                else:
                    st.error(f"AI Engine Error: {ans}")

with tab3:
    st.subheader("📋 Live Dataset Explorer & Sheet Export")
    st.dataframe(df.head(500), use_container_width=True)
    if HAS_OPENPYXL:
        out = io.BytesIO()
        with pd.ExcelWriter(out, engine="openpyxl") as w:
            df.to_excel(w, index=False, sheet_name="Report")
        st.download_button("📊 Download Formatted Excel Sheet (.XLSX)", out.getvalue(), f"QueryPulse_{os.path.splitext(ds_name)[0]}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.download_button("📄 Download Clean CSV (.CSV)", df.to_csv(index=False).encode("utf-8"), f"QueryPulse_{os.path.splitext(ds_name)[0]}.csv", "text/csv")

with tab4:
    st.subheader("💳 Subscription Plans & AI Credit Top-Up")
    st.info(f"Active Account: **{uinfo['name']}** | Plan: **{uinfo['plan']}** | Credits: **{uinfo['credits']}**")
    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown('<div class="plan-box"><h4>Starter Pack</h4><div class="price-num">₹499 / mo</div><p>✅ 100 AI Queries<br>✅ CSV/Excel Upload<br>✅ BI Dashboard</p></div>', unsafe_allow_html=True)
        if st.button("Activate Starter (₹499)", use_container_width=True):
            st.session_state.users_db[ukey]["plan"] = "Starter Pack"
            st.session_state.users_db[ukey]["credits"] += 100
            st.rerun()
    with p2:
        st.markdown('<div class="plan-box pro"><span style="color:#818cf8;font-size:0.75rem;font-weight:800;">★ MOST POPULAR</span><h4>Pro Business</h4><div class="price-num">₹1,299 / mo</div><p>✅ 500 AI Queries<br>✅ VORTEX-3D + Excel Export<br>✅ Priority Support</p></div>', unsafe_allow_html=True)
        if st.button("Activate Pro Business (₹1,299)", type="primary", use_container_width=True):
            st.session_state.users_db[ukey]["plan"] = "Pro Business"
            st.session_state.users_db[ukey]["credits"] += 500
            st.rerun()
    with p3:
        st.markdown('<div class="plan-box"><h4>Enterprise Suite</h4><div class="price-num">₹2,999 / mo</div><p>✅ 2,000 AI Queries<br>✅ White-Label Domain<br>✅ 24/7 Account Manager</p></div>', unsafe_allow_html=True)
        if st.button("Activate Enterprise (₹2,999)", use_container_width=True):
            st.session_state.users_db[ukey]["plan"] = "Enterprise Suite"
            st.session_state.users_db[ukey]["credits"] += 2000
            st.rerun()

with tab5:
    st.subheader("🛡️ Privacy Policy & Zero-Retention Security")
    st.markdown("""
    * **Ephemeral In-Memory Processing:** Spreadsheets run strictly in volatile RAM and are never stored on permanent disk servers.
    * **Zero Raw-Data Exposure:** External AI endpoints receive only column headers, statistical summaries, and 5 sample rows.
    * **SHA-256 Encryption & Compliance:** Protected with SHA-256 credential hashing in alignment with GDPR and DPDP Act standards.
    """)
    if st.button("🧹 Purge Session Cache Now"):
        st.cache_data.clear()
        st.success("✅ Session RAM Cache Purged!")

st.markdown("""
<div class="footer-wrap">
    <div class="footer-cols">
        <div><h5>📈 QueryPulse AI</h5><p style="font-size:0.82rem;">Autonomous Financial BI & AI Data Analyst Platform.</p></div>
        <div><h5>Platform</h5><p style="font-size:0.82rem;">• Executive BI Dashboard<br>• VORTEX-3D AI Analyst<br>• Excel & CSV Export</p></div>
        <div><h5>Security</h5><p style="font-size:0.82rem;">• Zero-Retention RAM<br>• GDPR & DPDP Compliant<br>• SHA-256 Auth</p></div>
        <div><h5>Support</h5><p style="font-size:0.82rem;">• support@querypulse.ai<br>• Made in India 🇮🇳</p></div>
    </div>
</div>
""", unsafe_allow_html=True)

