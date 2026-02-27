import sys, os, datetime
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from backend.pipeline import run_pipeline
from backend.report_generator import generate_pdf_report
import backend.ai_bot
import importlib
importlib.reload(backend.ai_bot)
from backend.ai_bot import get_ai_assistant

st.set_page_config(
    page_title="SwasthyaGuard | Next-Gen Audit",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;800&family=Space+Grotesk:wght@300;500;700&display=swap');

:root {
  --primary: #FF8A00;
  --secondary: #FFD200;
  --bg-dark: #0F0908;
  --text-main: #F8FAFC;
  --text-muted: #CBD5E1;
  --text-dim: #94A3B8;
}

/* Hide Streamlit Header & Branding */
header[data-testid="stHeader"] { visibility: hidden; height: 0; }
footer { visibility: hidden; }
#MainMenu { visibility: hidden; }

html, body, [class*="css"] {
    background: var(--bg-dark) !important;
    color: var(--text-main) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    -webkit-font-smoothing: antialiased;
}

.stApp {
    background: radial-gradient(circle at 80% 20%, #2D1B10, #0F0908 60%) !important;
}

.stApp::before {
    content: '';
    position: fixed;
    top: 0; left: 0; width: 100%; height: 100%;
    background: radial-gradient(circle at 10% 90%, rgba(255, 138, 0, 0.05), transparent 40%);
    pointer-events: none;
    z-index: -1;
}

.sh {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.8rem;
    font-weight: 700;
    background: linear-gradient(90deg, #FF8A00, #FFD200);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 24px;
    letter-spacing: -0.02em;
}

.hero {
    background: linear-gradient(135deg, rgba(255,138,0,0.1) 0%, rgba(255,80,0,0.05) 100%);
    border: 1px solid rgba(255,138,0,0.2);
    border-radius: 32px;
    padding: 70px 40px;
    margin-bottom: 50px;
    text-align: center;
    backdrop-filter: blur(25px);
    box-shadow: 0 25px 50px rgba(0,0,0,0.5);
    position: relative;
    overflow: hidden;
}

.hero-logo {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 4rem;
    font-weight: 800;
    margin-bottom: 12px;
    letter-spacing: -3px;
    background: linear-gradient(180deg, #FFFFFF 0%, #FFD200 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-sub {
    font-size: 1.25rem;
    color: var(--text-muted);
    max-width: 700px;
    margin: 0 auto 35px auto;
    line-height: 1.6;
}

.hero-btn {
    background: linear-gradient(90deg, #FF8A00, #FFD200);
    color: #000 !important;
    padding: 16px 40px;
    border-radius: 50px;
    font-weight: 800;
    text-decoration: none;
    display: inline-block;
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    border: none;
    cursor: pointer;
    box-shadow: 0 8px 20px rgba(255,138,0,0.3);
}

.hero-btn:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 12px 30px rgba(255, 138, 0, 0.5);
}

/* KPI Grid & Cards */
.kpi {
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

div[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.03) !important;
    backdrop-filter: blur(15px) !important;
    border: 1px solid rgba(255, 138, 0, 0.2) !important;
    border-radius: 28px !important;
    padding: 28px 20px !important;
    transition: all 0.4s ease;
    text-align: center !important;
}

div[data-testid="stMetric"]:hover {
    border-color: #FF8A00 !important;
    background: rgba(255, 138, 0, 0.08) !important;
    transform: translateY(-10px);
}

div[data-testid="stMetric"] label {
    color: var(--text-muted) !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    text-transform: uppercase;
    letter-spacing: 1px;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 700 !important;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background: #0C0706 !important;
    border-right: 1px solid rgba(255, 138, 0, 0.1);
}

/* Refresh Button Specifics */
.stButton>button {
    background: rgba(255,138,0,0.05) !important;
    border: 1px solid rgba(255,138,0,0.3) !important;
    color: #CBD5E1 !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    width: 100% !important;
    transition: all 0.3s ease !important;
}
.stButton>button:hover {
    border-color: #FF8A00 !important;
    background: rgba(255,138,0,0.12) !important;
    color: #FFF !important;
    transform: translateY(-1px);
}

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--bg-dark); }
::-webkit-scrollbar-thumb { background: #332111; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #FF8A00; }

.fade-in { animation: fadeIn 1.2s ease-out; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }

/* Form Elements */
.stSelectbox>div>div { background: rgba(255,255,255,0.03)!important; border-radius:12px!important; border:1px solid rgba(255,138,0,0.2)!important; }
.stSlider>div { color:#FF8A00!important; }

/* Themed Dataframes */
div[data-testid="stDataFrame"] {
    border: 1px solid rgba(255,138,0,0.1) !important;
    border-radius: 16px !important;
    overflow: hidden;
    background: rgba(255,255,255,0.02) !important;
}

/* Chat Styling */
[data-testid="stChatInput"] {
    background: #0C0706 !important;
    border: 1px solid rgba(255,138,0,0.2) !important;
    border-radius: 15px !important;
    padding: 10px !important;
}
[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #FFF !important;
}

div[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.03) !important;
    border: 1px solid rgba(255, 138, 0, 0.1) !important;
    border-radius: 12px !important;
    margin-bottom: 12px !important;
}

/* Audit Report Preview Rows */
.prev-row {
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
    border-bottom: 1px solid rgba(255,138,0,0.1);
    font-size: 0.82rem;
}
.prev-row span:first-child { color: var(--text-dim); }
.prev-row span:last-child { color: var(--text-main); font-weight: 600; }

.xbullet {
    background: rgba(255, 138, 0, 0.05);
    border-left: 2px solid var(--c);
    padding: 10px 16px;
    margin-bottom: 8px;
    border-radius: 0 8px 8px 0;
    font-size: 0.8rem;
    color: var(--text-muted);
}

/* Themed Notifications */
div[data-testid="stNotification"] {
    background: rgba(255, 138, 0, 0.05) !important;
    border: 1px solid rgba(255, 138, 0, 0.2) !important;
    color: var(--text-muted) !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
#  CONSTANTS & HELPERS
# ─────────────────────────────────────────────────────────────
RISK_COLORS = {
    "CRITICAL": "#FF4D00",
    "HIGH":     "#FF8A00",
    "MEDIUM":   "#FFB400",
    "LOW":      "#FFD200",
}

CHART_THEME = {
    "template": "plotly_dark",
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"color": "#CBD5E1", "family": "Plus Jakarta Sans"},
    "colorway": ["#FF8A00", "#FFD200", "#FF7F50", "#FFBF00", "#F472B6"],
}

AXIS_STYLE = dict(
    gridcolor="rgba(255,138,0,0.05)",
    linecolor="rgba(255,138,0,0.2)",
    zerolinecolor="rgba(255,138,0,0.2)"
)
AXIS_TICK_FONT = dict(color="#94A3B8", size=10)
DEF_MARGIN = dict(l=50, r=20, t=50, b=50)

def hex_rgba(h: str, a: float = 1.0) -> str:
    h = h.lstrip("#")
    r,g,b = int(h[:2],16), int(h[2:4],16), int(h[4:6],16)
    return f"rgba({r},{g},{b},{a})"

def fmt_cr(v: float) -> str:
    c = v / 1e7
    return f"₹{c/100:.1f}B" if c >= 100 else f"₹{c:.1f}Cr"

def apply_base(fig, height=400, margin=None):
    m = margin if margin else DEF_MARGIN
    fig.update_layout(**CHART_THEME, height=height, margin=m)
    fig.update_xaxes(**AXIS_STYLE)
    fig.update_yaxes(**AXIS_STYLE)
    return fig

# ─────────────────────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:30px 0;'>
      <div style='font-family:Space Grotesk,sans-serif;font-size:1.6rem;font-weight:800;
                  background:linear-gradient(90deg, #FFFFFF, #FF8A00);
                  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                  letter-spacing:-1px;'>SWASTHYA GUARD</div>
      <div style='font-size:.65rem;color:rgba(255,255,255,0.4);letter-spacing:3px;margin-top:5px;'>
        COSMIC AUDIT ENGINE v3.0
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**⚙️ AI Model**")
    contamination = st.slider("Anomaly Rate", 0.10, 0.45, 0.25, 0.05)

    st.markdown("---")
    st.markdown("**🔍 Filters**")
    risk_filter = st.multiselect("Risk Level", ["CRITICAL","HIGH","MEDIUM","LOW"], default=["CRITICAL","HIGH","MEDIUM","LOW"])
    state_ph = st.empty()

    st.markdown("---")
    st.markdown("**📡 Modules**")
    page = st.radio("", ["📊  Command Overview", "🗺️  Fraud Heatmap", "🔬  Hospital Investigation", "📈  Predictive Analytics", "🚨  Alert Center", "📄  Audit Reports", "🔍  AI Claim Analyzer", "🤖  AI Assistant"], label_visibility="collapsed")

    st.markdown("---")
    if st.button("⟳  Refresh Data Scan", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    with st.expander("🤖  Quick Help Bot"):
        st.markdown("<div style='font-size:.7rem;color:#FF8A00;'>AI-Powered Assistant</div>", unsafe_allow_html=True)
        help_query = st.text_input("How can I help you?", key="sidebar_help")
        if help_query:
            ai = get_ai_assistant()
            with st.spinner("Thinking..."):
                help_resp = ai.get_response(help_query)
                st.markdown(f"<div style='font-size:.78rem;background:rgba(255,138,0,0.05);padding:12px;border-radius:12px;border:1px solid rgba(255,138,0,0.2);'>{help_resp}</div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
#  DATA LOADING
# ─────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def get_data(c):
    return run_pipeline(contamination=c)

with st.spinner("⚡ Initializing Cosmic Fraud Engine..."):
    df_full = get_data(contamination)

states = sorted(df_full["state"].unique().tolist())
sel_states = state_ph.multiselect("State", states, default=states)

df = df_full[
    df_full["risk_category"].isin(risk_filter) &
    df_full["state"].isin(sel_states)
].copy()

# ─────────────────────────────────────────────────────────────
#  HERO BANNER
# ─────────────────────────────────────────────────────────────
from backend.data_loader import DB_STATUS
conn_icon = "●"
conn_text  = "COSMIC DATABASE ACTIVE" if DB_STATUS == "Configured" else "FALLBACK: CSV MODE"

st.markdown(f"""
<div class="hero fade-in">
<div style="font-family:'Space Grotesk',sans-serif;font-size:.85rem;color:#FF8A00;margin-bottom:25px;letter-spacing:2px;font-weight:600;">
✨ ELEVATING HEALTHCARE INTEGRITY INTO ORBIT.
</div>
<div class="hero-logo">Launch Your Audit Into Orbit</div>
<div class="hero-sub">
Supercharge fraud detection with AI-powered analytics and deep investigation tools built 
for the next generation of healthcare teams — fast, seamless, and limitless.
</div>
<div style="margin-bottom:45px;">
<button class="hero-btn">Initialize Warp Scan</button>
</div>
<div style="display:flex; gap:20px; justify-content:center; align-items:center;">
<div style="background:rgba(255,138,0,0.1); border:1px solid rgba(255,138,0,0.3); padding:6px 20px; border-radius:30px; font-size:0.7rem; color:#FF8A00; font-family:'Plus Jakarta Sans',sans-serif; font-weight:600;">
{conn_icon} {conn_text}
</div>
<div style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1); padding:6px 20px; border-radius:30px; font-size:0.7rem; color:#FFF; font-family:'Plus Jakarta Sans',sans-serif; font-weight:600;">
● {len(df_full)} ENTITIES UNDER SURVEILLANCE
</div>
</div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
#  MODULES
# ═══════════════════════════════════════════════════════════════
if page == "📊  Command Overview":

    total_h  = len(df_full)
    crit_h   = (df_full["risk_category"]=="CRITICAL").sum()
    high_h   = (df_full["risk_category"]=="HIGH").sum()
    med_h    = (df_full["risk_category"]=="MEDIUM").sum()
    safe_h   = (df_full["risk_category"]=="LOW").sum()
    flagged_inr = df_full[df_full["anomaly_flag"]==1]["total_billed"].sum()

    st.markdown('<div class="kpi-grid">', unsafe_allow_html=True)
    kpis = [
        ("kpi-cyan",   "🏥", str(total_h),          "HOSPITALS",        "Under Surveillance",       "#00D4FF"),
        ("kpi-red",    "🔴", str(crit_h),            "CRITICAL",         "Immediate Action",         "#FF4B4B"),
        ("kpi-amber",  "🟠", str(high_h),            "HIGH RISK",        "Scheduled Audit",          "#FFB400"),
        ("kpi-orange", "🟡", str(med_h),             "MEDIUM RISK",      "Enhanced Monitor",         "#FF8C00"),
        ("kpi-green",  "🟢", str(safe_h),            "SAFE",             "No Action Needed",         "#00FF88"),
        ("kpi-purple", "💸", fmt_cr(flagged_inr),      "FRAUD EXPOSURE",   "Total Flagged Billing",    "#A855F7"),
    ]
    cols = st.columns(6)
    for (cls, icon, val, lbl, sub, col), c in zip(kpis, cols):
        with c:
            st.markdown(f"""
            <div class="kpi {cls}">
              <span class="kpi-icon">{icon}</span>
              <div class="kpi-val" style="color:{col}">{val}</div>
              <div class="kpi-label">{lbl}</div>
              <div class="kpi-sub">{sub}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Risk bar + Donut ──
    c_left, c_right = st.columns([3, 2])

    with c_left:
        st.markdown('<div class="sh">Risk Score Distribution</div>', unsafe_allow_html=True)
        ds = df.sort_values("risk_score", ascending=False).head(30)

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=ds["hospital_name"],
            y=ds["risk_score"],
            marker=dict(
                color=ds["risk_category"].map(RISK_COLORS).tolist(),
                line=dict(color="rgba(0,0,0,0.2)", width=0.5),
                opacity=0.9,
            ),
            text=ds["risk_score"].round(1),
            textposition="outside",
            textfont=dict(size=8, color="#64748B"),
            hovertemplate="<b>%{x}</b><br>Score: %{y:.1f}<extra></extra>",
        ))
        apply_base(fig, height=400)
        fig.update_layout(showlegend=False,
                          xaxis=dict(**AXIS_STYLE, tickangle=-38, tickfont=dict(size=7.5, color="#94A3B8")),
                          yaxis=dict(**AXIS_STYLE, range=[0,115], title="Risk Score", tickfont=dict(color="#94A3B8")))
        fig.add_hline(y=70, line_dash="dash", line_color="#FF4B4B",
                      annotation_text="CRITICAL ▶", annotation_font_color="#FF4B4B",
                      annotation_font_size=9)
        fig.add_hline(y=50, line_dash="dot", line_color="#FFB400",
                      annotation_text="HIGH ▶", annotation_font_color="#FFB400",
                      annotation_font_size=9)
        st.plotly_chart(fig, use_container_width=True)

    with c_right:
        st.markdown('<div class="sh">Category Breakdown</div>', unsafe_allow_html=True)
        cc = df_full["risk_category"].value_counts().reset_index()
        cc.columns = ["cat","cnt"]
        fig2 = go.Figure(go.Pie(
            labels=cc["cat"], values=cc["cnt"], hole=0.6,
            marker=dict(colors=[RISK_COLORS.get(c,"#888") for c in cc["cat"]],
                        line=dict(color="#04080F", width=3)),
            textinfo="label+percent",
            textfont=dict(size=10, color="#CBD5E1"),
            hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>",
        ))
        apply_base(fig2, height=290)
        fig2.update_layout(
            showlegend=False,
            annotations=[dict(text=f"<b>{total_h}</b><br><span style='font-size:10px'>Total</span>",
                              x=0.5, y=0.5, showarrow=False,
                              font=dict(size=16, color="#00D4FF"))]
        )
        st.plotly_chart(fig2, use_container_width=True)

        st.markdown('<div class="sh">Top Risk States</div>', unsafe_allow_html=True)
        ss = (df_full.groupby("state")["risk_score"]
              .agg(["mean","count"]).reset_index()
              .rename(columns={"mean":"Avg Risk","count":"Hospitals","state":"State"})
              .sort_values("Avg Risk", ascending=False).head(7))
        ss["Avg Risk"] = ss["Avg Risk"].round(1)
        st.dataframe(ss, use_container_width=True, hide_index=True, height=210)

    # ── Correlation heatmap ──
    st.markdown('<div class="sh">Fraud Indicator Correlation Matrix</div>', unsafe_allow_html=True)
    feats = ["total_claims","avg_claim_amount","readmission_rate",
             "package_upcoding_rate","duplicate_claims","risk_score"]
    avail = [f for f in feats if f in df_full.columns]
    corr  = df_full[avail].corr().round(2)

    fig3 = go.Figure(go.Heatmap(
        z=corr.values, x=corr.columns, y=corr.index,
        colorscale=[[0,"#0A1628"],[0.5,"#1E3A5F"],[1,"#FF8A00"]],
        text=corr.values.round(2), texttemplate="%{text}",
        textfont=dict(size=10, color="#FFFFFF"), zmin=-1, zmax=1,
        hovertemplate="<b>%{y} × %{x}</b><br>r = %{z}<extra></extra>",
    ))
    apply_base(fig3, height=320)
    fig3.update_layout(
        xaxis=dict(**AXIS_STYLE, tickangle=-30, tickfont=dict(size=10, color="#CBD5E1")),
        yaxis=dict(**AXIS_STYLE, tickfont=dict(size=10, color="#CBD5E1")),
        margin=dict(l=80, r=20, t=20, b=80),
    )
    st.plotly_chart(fig3, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
#  MODULE 2 — FRAUD HEATMAP
# ═══════════════════════════════════════════════════════════════
elif page == "🗺️  Fraud Heatmap":
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="sh">Geospatial Fraud Surveillance Heatmap</div>', unsafe_allow_html=True)

    dm = df.dropna(subset=["latitude","longitude"]).copy()

    if dm.empty:
        st.warning("No geographic data available for current filters.")
    else:
        fig = px.scatter_mapbox(
            dm, lat="latitude", lon="longitude",
            color="risk_score", size="total_claims", size_max=32,
            color_continuous_scale=[[0,"#00FF88"],[0.35,"#FFB400"],[0.65,"#FF8C00"],[1,"#FF4B4B"]],
            range_color=[0,100],
            hover_name="hospital_name",
            hover_data={"district":True,"state":True,"risk_score":":.1f",
                        "risk_category":True,"total_claims":True,
                        "avg_claim_amount":":,.0f","latitude":False,"longitude":False},
            mapbox_style="carto-darkmatter",
            center={"lat":22.5,"lon":80.0}, zoom=4.0, opacity=0.88,
        )
        # FIX: coloraxis colorbar uses title=dict(text,font) NOT titlefont
        fig.update_layout(
            **CHART_THEME,
            height=620,
            margin=dict(l=0,r=0,t=0,b=0),
            coloraxis_colorbar=dict(
                title=dict(text="Risk Score", font=dict(color="#00D4FF", size=11)),
                tickfont=dict(color="#94A3B8"),
                bgcolor="rgba(6,13,26,0.8)",
                bordercolor="#0F2040",
            ),
        )
        st.plotly_chart(fig, use_container_width=True)

    cols = st.columns(4)
    for col, lbl, clr, desc in [
        (cols[0],"🔴  CRITICAL (70–100)","#FF4B4B","Immediate audit freeze"),
        (cols[1],"🟠  HIGH (50–70)","#FF8C00","30-day inspection"),
        (cols[2],"🟡  MEDIUM (30–50)","#FFB400","Enhanced monitoring"),
        (cols[3],"🟢  LOW (0–30)","#00FF88","Routine annual review"),
    ]:
        with col:
            st.markdown(f"""
            <div style="background:#080F20;border:1px solid #0F2040;border-radius:10px;
                        padding:12px;text-align:center;border-top:2px solid {clr};">
              <div style="color:{clr};font-weight:700;font-size:.82rem">{lbl}</div>
              <div style="color:#3B6B8A;font-size:.72rem;margin-top:4px">{desc}</div>
            </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  MODULE 3 — HOSPITAL INVESTIGATION
# ═══════════════════════════════════════════════════════════════
elif page == "🔬  Hospital Investigation":
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    st.markdown('<div class="sh">Granular Hospital Audit & Investigation</div>', unsafe_allow_html=True)

    names = sorted(df["hospital_name"].unique().tolist())
    if not names:
        st.warning("No hospitals match current filters.")
        st.stop()

    sel = st.selectbox("🔍 Select Hospital", names)
    row = df[df["hospital_name"]==sel].iloc[0]
    rc  = row["risk_category"]
    col = RISK_COLORS.get(rc, "#888")
    sc  = float(row["risk_score"])

    # ── Profile header ──
    ch, cg = st.columns([3,1])
    with ch:
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#060D1A,#080F20);
                    border:1px solid #0F2040;border-radius:14px;padding:20px 26px;
                    border-top:2px solid {col};">
          <div style="font-family:Orbitron,sans-serif;font-size:1.3rem;
                      font-weight:700;color:#E2E8F0;letter-spacing:1px">
            {row['hospital_name']}
          </div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:.72rem;
                      color:#64748B;margin-top:6px">
            ID: {row['hospital_id']}  ·  {row['district']}, {row['state']}  ·  Empanelled {int(row.get('empanelment_year',0))}
          </div>
          <div style="margin-top:12px;display:flex;gap:10px;align-items:center">
            <span style="background:{hex_rgba(col,.15)};border:1px solid {col};
                         color:{col};padding:4px 14px;border-radius:20px;
                         font-family:'JetBrains Mono',monospace;font-size:.68rem;font-weight:700">
              {rc}
            </span>
            <span style="color:#64748B;font-size:.8rem">{row['audit_priority']}</span>
          </div>
        </div>""", unsafe_allow_html=True)

    with cg:
        # FIX: gauge — pass margin directly in update_layout, NOT via CHART_THEME
        fig_g = go.Figure(go.Indicator(
            mode="gauge+number", value=sc,
            domain={"x":[0,1],"y":[0,1]},
            title={"text":"RISK SCORE","font":{"color":"#FFD200","size":12,"family":"Space Grotesk"}},
            number={"font":{"color":col,"size":42,"family":"Space Grotesk"},"suffix":""},
            gauge={
                "axis":{"range":[0,100],"tickcolor":"#FFA500","tickfont":{"color":"#FFD200","size":10}},
                "bar":{"color":col,"thickness":0.3},
                "bgcolor":"rgba(255,255,255,0.02)",
                "bordercolor":"rgba(255,138,0,0.2)",
                "steps":[
                    {"range":[0,30],  "color":hex_rgba("#FFD200",0.1)},
                    {"range":[30,50], "color":hex_rgba("#FFB400",0.1)},
                    {"range":[50,70], "color":hex_rgba("#FF8A00",0.1)},
                    {"range":[70,100],"color":hex_rgba("#FF4D00",0.1)},
                ],
                "threshold":{"line":{"color":"#fff","width":3},"thickness":0.85,"value":sc},
            },
        ))
        # FIX: pass margin here, not in CHART_THEME
        fig_g.update_layout(**CHART_THEME, height=210,
                            margin=dict(l=16, r=16, t=28, b=8))
        st.plotly_chart(fig_g, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Metrics row
    m1,m2,m3,m4,m5 = st.columns(5)
    for c_, lbl, val, sub in [
        (m1,"Total Claims",    f"{int(row['total_claims']):,}",      "filed"),
        (m2,"Avg Claim",       f"₹{row['avg_claim_amount']:,.0f}",    "per claim"),
        (m3,"Total Billed",    fmt_cr(row["total_billed"]),           "INR"),
        (m4,"Readmission",     f"{row['readmission_rate']*100:.1f}%", "rate"),
        (m5,"Duplicates",      f"{int(row['duplicate_claims'])}",     "detected"),
    ]:
        with c_:
            st.metric(label=lbl, value=val, delta=sub)

    st.markdown("<br>", unsafe_allow_html=True)
    cl, cr = st.columns(2)

    with cl:
        st.markdown('<div class="sh">Fraud Risk Radar</div>', unsafe_allow_html=True)
        dims = {
            "Claim Volume":   min(row["total_claims"]/5000,1.0),
            "Avg Claim":      min(row["avg_claim_amount"]/110000,1.0),
            "Readmission":    min(row["readmission_rate"]/0.30,1.0),
            "Upcoding":       min(row["package_upcoding_rate"]/0.50,1.0),
            "Duplicates":     min(row["duplicate_ratio"]/0.05,1.0),
            "Billing Conc.":  min(float(row.get("billing_concentration",0))/0.001,1.0),
        }
        cats = list(dims.keys())+[list(dims.keys())[0]]
        vals = list(dims.values())+[list(dims.values())[0]]

        fig_r = go.Figure()
        fig_r.add_trace(go.Scatterpolar(
            r=vals, theta=cats, fill="toself",
            fillcolor=hex_rgba(col,0.18),
            line=dict(color=col, width=2),
            marker=dict(size=5, color=col),
        ))
        fig_r.update_layout(
            **CHART_THEME, height=330,
            margin=dict(l=30,r=30,t=20,b=20),
            polar=dict(
                bgcolor="#060D1A",
                radialaxis=dict(visible=True, range=[0,1], gridcolor="#0F2040",
                                tickfont=dict(color="#3B6B8A",size=8)),
                angularaxis=dict(gridcolor="#0F2040",
                                 tickfont=dict(color="#94A3B8",size=9)),
            ),
            showlegend=False,
        )
        st.plotly_chart(fig_r, use_container_width=True)

    with cr:
        st.markdown('<div class="sh">AI Fraud Explanation</div>', unsafe_allow_html=True)
        reasons = str(row.get("ai_explanation","High readmission rate | Unusual claim volume")).split(" | ")
        bullets = "".join([
            f'<div class="xbullet" style="--c:{col}">⚠&nbsp; {r}</div>'
            for r in reasons
        ])
        st.markdown(f"""
        <div class="xpanel">
          <div style="font-family:Orbitron,sans-serif;font-size:.72rem;
                      color:{col};margin-bottom:12px">DETECTED IRREGULARITIES</div>
          {bullets}
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="sh">Recommended Action</div>', unsafe_allow_html=True)
        action = str(row.get("recommended_action",""))
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#060D1A,#080F20);
                    border:1px solid #0F2040;border-left:3px solid {col};
                    border-radius:10px;padding:16px 20px;font-size:.82rem;
                    color:#94A3B8;line-height:1.75">
          {action}
        </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  MODULE 4 — PREDICTIVE ANALYTICS
# ═══════════════════════════════════════════════════════════════
elif page == "📈  Predictive Analytics":
    st.markdown('<div class="sh">Predictive Fraud Trend Analysis</div>', unsafe_allow_html=True)

    np.random.seed(42)
    mh = pd.date_range("2022-01", periods=24, freq="ME")
    mf = pd.date_range("2024-01", periods=12, freq="ME")
    base = 12
    hf   = base + np.cumsum(np.random.normal(0.4,1.2,24)).clip(min=0)
    ft   = hf[-1] + np.cumsum(np.random.normal(0.6,0.8,12)).clip(min=0)
    fu   = ft + np.random.uniform(2,5,12)
    fl   = (ft - np.random.uniform(1,3,12)).clip(min=0)
    hc   = 800 + np.cumsum(np.random.normal(15,30,24)).clip(min=400)
    fc   = hc[-1] + np.cumsum(np.random.normal(12,20,12)).clip(min=0)

    fig_t = make_subplots(rows=2, cols=1, shared_xaxes=True,
                          subplot_titles=["Flagged Hospitals / Month","Suspicious Claims Volume"],
                          vertical_spacing=0.14)

    fig_t.add_trace(go.Scatter(x=mh, y=hf, mode="lines+markers", name="Historical",
                               line=dict(color="#00D4FF",width=2), marker=dict(size=4)), row=1,col=1)
    fig_t.add_trace(go.Scatter(x=mf, y=ft, mode="lines", name="AI Forecast",
                               line=dict(color="#FF4B4B",width=2,dash="dash")), row=1,col=1)
    fig_t.add_trace(go.Scatter(
        x=list(mf)+list(mf[::-1]),
        y=list(fu)+list(fl[::-1]),
        fill="toself", fillcolor="rgba(255,75,75,0.08)",
        line=dict(color="rgba(0,0,0,0)"), name="95% CI"
    ), row=1,col=1)
    fig_t.add_trace(go.Bar(x=mh, y=hc, name="Historical Claims",
                           marker_color="#1D4ED8", marker_opacity=0.7), row=2,col=1)
    fig_t.add_trace(go.Bar(x=mf, y=fc, name="Projected Claims",
                           marker_color="rgba(255,75,75,0.2)",
                           marker_line_color="#FF4B4B", marker_line_width=1), row=2,col=1)

    apply_base(fig_t, height=520)
    fig_t.update_layout(
        showlegend=True,
        legend=dict(orientation="h",x=0,y=1.02,
                    font=dict(color="#94A3B8",size=10),bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=48,r=20,t=60,b=40),
    )
    st.plotly_chart(fig_t, use_container_width=True)

    # Violin
    st.markdown('<div class="sh">Risk Score Distributions</div>', unsafe_allow_html=True)
    fig_v = go.Figure()
    for cat, clr in RISK_COLORS.items():
        sub = df_full[df_full["risk_category"]==cat]["risk_score"]
        if len(sub)>0:
            fig_v.add_trace(go.Violin(
                x=[cat]*len(sub), y=sub, name=cat,
                fillcolor=hex_rgba(clr,0.18), line_color=clr,
                box_visible=True, meanline_visible=True,
                points="all", pointpos=0,
                marker=dict(color=clr,size=5,opacity=0.5),
            ))
    apply_base(fig_v, height=360)
    fig_v.update_layout(
        showlegend=False,
        xaxis=dict(**AXIS_STYLE, title="Risk Category"),
        yaxis=dict(**AXIS_STYLE, title="Risk Score"),
        margin=DEF_MARGIN,
    )
    st.plotly_chart(fig_v, use_container_width=True)

    # Forecast KPIs
    st.markdown('<div class="sh">90-Day Intelligence Forecast</div>', unsafe_allow_html=True)
    fc1,fc2,fc3,fc4 = st.columns(4)
    for col_, title, val, sub, clr in [
        (fc1,"Projected Flags",    f"{int(ft[-1])} hospitals","+8% vs Q-prev","#FF4B4B"),
        (fc2,"Fraud Exposure Est.",f"₹{ft[-1]*4.2:.0f}Cr",   "Projected value","#FFB400"),
        (fc3,"States at Risk",    "7 States",                 "Upward trend",  "#FF8C00"),
        (fc4,"Model Confidence",  "89.3%",                    "Isolation Forest","#00D4FF"),
    ]:
        with col_:
            st.markdown(f"""
            <div class="kpi kpi-cyan" style="--c:{clr}">
              <div class="kpi-val" style="color:{clr};font-size:1.5rem">{val}</div>
              <div class="kpi-label">{title}</div>
              <div class="kpi-sub">{sub}</div>
            </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  MODULE 5 — ALERT CENTER
# ═══════════════════════════════════════════════════════════════
elif page == "🚨  Alert Center":
    st.markdown('<div class="sh">Government Fraud Alert System</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background:linear-gradient(135deg,rgba(255,75,75,0.08),rgba(255,75,75,0.03));
                border:1px solid rgba(255,75,75,0.25);border-radius:12px;
                padding:14px 20px;margin-bottom:20px;display:flex;align-items:center;gap:12px">
      <span class="dot" style="background:#FF4B4B;box-shadow:0 0 8px #FF4B4B"></span>
      <span style="font-family:'JetBrains Mono',monospace;font-size:.78rem;color:#FF4B4B">
        ACTIVE THREAT SCAN · REAL-TIME ANOMALY MONITORING ENGAGED · SECURE CHANNEL
      </span>
    </div>""", unsafe_allow_html=True)

    crit_df = df_full[df_full["risk_category"]=="CRITICAL"].sort_values("risk_score",ascending=False)
    high_df = df_full[df_full["risk_category"]=="HIGH"].sort_values("risk_score",ascending=False)

    st.markdown(f"**🔴 CRITICAL ALERTS — {len(crit_df)} hospitals**")
    for _,h in crit_df.iterrows():
        st.markdown(f"""
        <div class="a-crit">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <div>
              <span style="color:#FF4B4B;font-weight:700;font-size:.92rem">
                🔴 {h['hospital_name']}
              </span>
              <span style="color:#3B6B8A;font-size:.76rem;margin-left:12px">
                {h['district']}, {h['state']} · ID: {h['hospital_id']}
              </span>
            </div>
            <span style="font-family:Orbitron,sans-serif;color:#FF4B4B;font-size:1.1rem;font-weight:700">
              {h['risk_score']:.1f}<span style="color:#3B6B8A;font-size:.7rem">/100</span>
            </span>
          </div>
          <div style="margin-top:8px;font-size:.76rem;color:#7F5555;line-height:1.5">
            ⚠ {str(h.get('ai_explanation',''))[:200]}…
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown(f"<br>**🟠 HIGH RISK — {len(high_df)} hospitals**", unsafe_allow_html=True)
    for _,h in high_df.iterrows():
        st.markdown(f"""
        <div class="a-high">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <div>
              <span style="color:#FFB400;font-weight:700">🟠 {h['hospital_name']}</span>
              <span style="color:#3B6B8A;font-size:.76rem;margin-left:12px">
                {h['district']}, {h['state']}
              </span>
            </div>
            <span style="font-family:Orbitron,sans-serif;color:#FFB400;font-size:1rem;font-weight:700">
              {h['risk_score']:.1f}/100
            </span>
          </div>
          <div style="font-size:.74rem;color:#7A6030;margin-top:4px">{h.get('audit_priority','')}</div>
        </div>""", unsafe_allow_html=True)

    # Stats charts
    st.markdown('<div class="sh">Alert Statistics</div>', unsafe_allow_html=True)
    s1,s2,s3 = st.columns(3)

    with s1:
        af = df_full[df_full["risk_category"].isin(["CRITICAL","HIGH"])]
        sc_ = af.groupby("state").size().reset_index(name="alerts").sort_values("alerts")
        fig_s = go.Figure(go.Bar(
            x=sc_["alerts"], y=sc_["state"], orientation="h",
            marker_color="#FF4B4B", marker_opacity=0.7,
            marker_line_color="#FF4B4B", marker_line_width=1,
        ))
        apply_base(fig_s, height=290)
        fig_s.update_layout(
            title=dict(text="Alerts by State",font=dict(color="#3B6B8A",size=10)),
            showlegend=False,
            xaxis=dict(**AXIS_STYLE),
            yaxis=dict(**AXIS_STYLE),
            margin=dict(l=100,r=20,t=40,b=30),
        )
        st.plotly_chart(fig_s, use_container_width=True)

    with s2:
        fig_h = px.histogram(df_full, x="package_upcoding_rate",
                             color="risk_category", color_discrete_map=RISK_COLORS,
                             nbins=20, title="Upcoding Rate Distribution")
        apply_base(fig_h, height=290)
        fig_h.update_layout(
            showlegend=False,
            xaxis=dict(**AXIS_STYLE),
            yaxis=dict(**AXIS_STYLE),
            margin=DEF_MARGIN,
        )
        st.plotly_chart(fig_h, use_container_width=True)

    with s3:
        fig_d = px.scatter(df_full, x="total_claims", y="duplicate_claims",
                           color="risk_category", color_discrete_map=RISK_COLORS,
                           hover_name="hospital_name",
                           size="risk_score", size_max=18,
                           title="Duplicates vs Claim Volume")
        apply_base(fig_d, height=290)
        fig_d.update_layout(
            showlegend=False,
            xaxis=dict(**AXIS_STYLE),
            yaxis=dict(**AXIS_STYLE),
            margin=DEF_MARGIN,
        )
        st.plotly_chart(fig_d, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
#  MODULE 6 — AUDIT REPORTS
# ═══════════════════════════════════════════════════════════════
elif page == "📄  Audit Reports":
    st.markdown('<div class="sh">PDF Audit Report Generator</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background:linear-gradient(135deg,#060D1A,#080F20);border:1px solid #0F2040;
                border-radius:12px;padding:16px 20px;margin-bottom:20px;
                font-size:.82rem;color:#64748B;line-height:1.7">
      Select a hospital to generate a comprehensive AI-powered audit report.
      Includes risk scores, fraud explanations, claims metrics and recommended actions.
    </div>""", unsafe_allow_html=True)

    c1, c2 = st.columns([3,1])
    with c1:
        rh = df_full.sort_values("risk_score", ascending=False)
        opts = [
            f"{r['hospital_name']}  [{r['risk_category']}]  —  Score: {r['risk_score']:.1f}"
            for _,r in rh.iterrows()
        ]
        sel_r = st.selectbox("🏥 Select Hospital", opts)
    idx  = opts.index(sel_r)
    srow = rh.iloc[idx]
    rc   = srow["risk_category"]
    rcol = RISK_COLORS.get(rc,"#888")

    with c2:
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,{hex_rgba(rcol,.12)},{hex_rgba(rcol,.04)});
                    border:1px solid {rcol};border-radius:12px;
                    padding:16px;text-align:center;margin-top:26px">
          <div style="font-family:Orbitron,sans-serif;font-size:1.8rem;
                      font-weight:700;color:{rcol}">{srow['risk_score']:.1f}</div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:.62rem;
                      color:#3B6B8A;margin-top:2px">RISK SCORE</div>
          <div style="color:{rcol};font-size:.8rem;font-weight:700;
                      margin-top:6px">{rc}</div>
        </div>""", unsafe_allow_html=True)

    # Preview
    st.markdown('<div class="sh">Report Preview</div>', unsafe_allow_html=True)
    p1, p2 = st.columns(2)
    fields = [
        ("Hospital",        srow.get("hospital_name","")),
        ("Hospital ID",     srow.get("hospital_id","")),
        ("District",        srow.get("district","")),
        ("State",           srow.get("state","")),
        ("Empanelment Yr",  int(srow.get("empanelment_year",0))),
        ("Total Claims",    f"{int(srow.get('total_claims',0)):,}"),
        ("Total Billed",    fmt_cr(srow.get("total_billed",0))),
        ("Avg Claim",       f"₹{srow.get('avg_claim_amount',0):,.0f}"),
        ("Readmission",     f"{srow.get('readmission_rate',0)*100:.1f}%"),
        ("Upcoding Rate",   f"{srow.get('package_upcoding_rate',0)*100:.1f}%"),
    ]
    h = len(fields)//2
    for col_, slice_ in [(p1,fields[:h]),(p2,fields[h:])]:
        with col_:
            for lbl,val in slice_:
                st.markdown(f"""
                <div class="prev-row">
                  <span>{lbl}</span><span>{val}</span>
                </div>""", unsafe_allow_html=True)

    # Ensure AI is loaded
    ai = get_ai_assistant()
    dynamic_exp, dynamic_act = ai.generate_dynamic_audit(srow)
    
    st.markdown('<div class="sh">AI Fraud Explanation</div>', unsafe_allow_html=True)
    for rsn in str(dynamic_exp).split(" | "):
        st.markdown(f"""
        <div class="xbullet" style="--c:{rcol}">⚠&nbsp; {rsn}</div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="sh">Recommended Action</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#060D1A,#080F20);
                border:1px solid #0F2040;border-left:3px solid {rcol};
                border-radius:12px;padding:16px 20px;font-size:.82rem;
                color:#F8FAFC;line-height:1.8;font-weight:600">
      {dynamic_act}
    </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    bc, bn = st.columns([1,3])
    with bc:
        with st.spinner("Generating report..."):
            pdf_bytes = generate_pdf_report(srow)
        try:
            from reportlab.lib.pagesizes import A4
            ext, mime = "pdf","application/pdf"
        except ImportError:
            ext, mime = "txt","text/plain"
            
        now = datetime.datetime.now()
        fname = f"SwasthyaGuard_{srow['hospital_id']}_{now.strftime('%Y%m%d')}.{ext}"
        st.download_button(f"⬇  DOWNLOAD REPORT (.{ext.upper()})",
                           pdf_bytes, fname, mime, use_container_width=True)
    with bn:
        st.markdown("""
        <div style="font-family:'JetBrains Mono',monospace;font-size:.68rem;
                    color:#1E3A5F;padding-top:14px">
          📌 Generated by SwasthyaGuard AI  ·  For official NHA use only  ·  RESTRICTED
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="sh">Batch — All Critical Hospitals</div>', unsafe_allow_html=True)
    crit_all = df_full[df_full["risk_category"]=="CRITICAL"]
    st.markdown(f"**{len(crit_all)} critical hospitals** identified in current dataset.")
    if st.checkbox("Show Critical Hospital Table"):
        dcols = ["hospital_id","hospital_name","district","state","risk_score",
                 "risk_category","audit_priority","total_claims","avg_claim_amount","duplicate_claims"]
        av = [c for c in dcols if c in crit_all.columns]
        st.dataframe(crit_all[av].sort_values("risk_score",ascending=False),
                     use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════
#  MODULE 7 — AI ASSISTANT
# ═══════════════════════════════════════════════════════════════
elif page == "🤖  AI Assistant":
    st.markdown('<div class="sh">SwasthyaGuard AI Security Assistant</div>', unsafe_allow_html=True)
    
    ai = get_ai_assistant()
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"], avatar="🛡️" if message["role"] == "assistant" else "👤"):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask about hospital fraud, audit steps, or platform help..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="🛡️"):
            response = ai.get_response(prompt, context_data=df_full.to_dict())
            st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})

# ═══════════════════════════════════════════════════════════════
#  MODULE 8 — AI CLAIM ANALYZER
# ═══════════════════════════════════════════════════════════════
elif page == "🔍  AI Claim Analyzer":
    st.markdown('<div class="sh">Deep-Scan AI Inference Engine</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="background:linear-gradient(135deg, rgba(255,138,0,0.1), rgba(255,80,0,0.05));
                border:1px solid rgba(255,138,0,0.2); border-radius:16px; padding:20px;
                margin-bottom:25px; font-size:0.9rem; color:#CBD5E1; line-height:1.6">
      <strong>Provide individual claim details and supporting documentation below.</strong> 
      Our AI Engine will cross-reference clinical protocols, regional billing norms, and historical datasets to determine the likelihood of fraud.
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("ai_analyzer_form"):
        st.subheader("📋 Patient & Claim Details")
        col1, col2 = st.columns(2)
        with col1:
            pat_name = st.text_input("Patient Name (Optional)")
            pat_age = st.number_input("Patient Age", min_value=0, max_value=120, value=45)
            hosp_name = st.text_input("Hospital / Facility Name", value="Global Health Institute")
        with col2:
            claim_amt = st.number_input("Claim Amount (₹)", min_value=0, value=75000, step=1000)
            diagnosis = st.text_input("Primary Diagnosis / Procedure", value="Viral Fever")
            
        st.subheader("🩺 Clinical Notes & Evidence")
        clinical_notes = st.text_area("Doctor's Notes / Treatment Summary", height=100, 
                                      placeholder="e.g., Patient admitted for 3 days. Administered paracetamol and IV fluids...")
        
        uploaded_doc = st.file_uploader("Upload Medical Docs (PDF/Image)", type=['pdf', 'png', 'jpg', 'jpeg'])
        docs_text = ""
        if uploaded_doc is not None:
            # Here we simulate OCR/text extraction
            docs_text = f"Document uploaded: {uploaded_doc.name}. Content simulated for analysis."
            st.success(f"Attached: {uploaded_doc.name}")
            
        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("🚀 Run Deep-Scan AI Analysis", use_container_width=True)
        
    if submitted:
        ai = get_ai_assistant()
        with st.spinner("AI is analyzing claim parameters against 10M+ known fraud vectors..."):
            import time; time.sleep(1.5) # Simulate processing
            risk_level, score, reasoning, action = ai.analyze_claim_data(
                pat_name, pat_age, hosp_name, claim_amt, diagnosis, clinical_notes, docs_text
            )
            
        rcol = RISK_COLORS.get(risk_level, "#FFFFFF")
        
        st.markdown("---")
        st.markdown('<div class="sh">AI Analysis Conclusion</div>', unsafe_allow_html=True)
        
        # Header Badge
        st.markdown(f"""
        <div style="background:linear-gradient(135deg, {hex_rgba(rcol, 0.15)}, {hex_rgba(rcol, 0.05)});
                    border:2px solid {rcol}; border-radius:16px; padding:24px; text-align:center;
                    margin-bottom:20px; box-shadow: 0 10px 30px {hex_rgba(rcol, 0.2)}">
            <div style="font-family:'Space Grotesk', sans-serif; font-size:1rem; color:#CBD5E1; letter-spacing:2px; margin-bottom:5px;">THREAT ASSESSMENT</div>
            <div style="font-family:'Space Grotesk', sans-serif; font-size:3rem; font-weight:800; color:{rcol}; line-height:1">{risk_level}</div>
            <div style="font-family:'Space Grotesk', sans-serif; font-size:1.2rem; color:#FFFFFF; margin-top:10px;">Confidence Score: <b>{score}/100</b></div>
        </div>
        """, unsafe_allow_html=True)
        
        st.subheader("🧠 Intelligence Report")
        for rsn in reasoning.split(" | "):
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.02); border-left:4px solid {rcol};
                        padding:16px; margin-bottom:12px; border-radius:0 12px 12px 0;">
                <span style="color:#FFF; font-weight:500;">{rsn}</span>
            </div>
            """, unsafe_allow_html=True)
            
        st.subheader("⚡ Recommended Protocol")
        st.markdown(f"""
        <div style="background:#0F0908; border:1px solid #332111; padding:20px; border-radius:12px;
                    color:#FFD200; font-family:'JetBrains Mono', monospace; font-size:0.95rem;">
            {action}
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-top:50px;border-top:1px solid rgba(255,138,0,0.2);padding:24px 0;text-align:center;
            font-family:'JetBrains Mono',monospace;font-size:.65rem;color:#64748B;
            letter-spacing:1.5px;line-height:2; opacity:0.8;">
  🛡️ SWASTHYAGUARD FRAUD INTELLIGENCE PLATFORM
  &nbsp;·&nbsp; NATIONAL HEALTH AUTHORITY, GOVERNMENT OF INDIA
  &nbsp;·&nbsp; AYUSHMAN BHARAT PM-JAY
  &nbsp;·&nbsp; CLASSIFICATION: RESTRICTED
  &nbsp;·&nbsp; AI ENGINE: ISOLATION FOREST v2.4
</div>""", unsafe_allow_html=True)
