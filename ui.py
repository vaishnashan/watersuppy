import streamlit as st


INK = "#0F172A"
MUTED = "#64748B"


def inject_styles():
    st.markdown("""
    <style>
      #MainMenu, footer {visibility:hidden;}
      [data-testid="stHeader"] {background:transparent;}
      [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at 88% 4%, rgba(8,145,178,.09), transparent 24rem), #F8FAFC;
      }
      .block-container {max-width:1320px; padding:1.45rem 2.2rem 4rem;}
      [data-testid="stSidebar"] {background:#FFFFFF; border-right:1px solid #E2E8F0;}
      [data-testid="stSidebar"] .block-container {padding-top:1.25rem;}
      .sidebar-brand {padding:.5rem .2rem 1.15rem;}
      .brand-mark {width:42px; height:42px; display:grid; place-items:center; border-radius:13px;
        color:white; font-size:1.25rem; background:linear-gradient(145deg,#0369A1,#14B8A6);
        box-shadow:0 8px 20px rgba(8,145,178,.24); margin-bottom:.8rem;}
      .sidebar-brand h2 {font-size:1.08rem; margin:0; color:#0F172A; letter-spacing:-.01em;}
      .sidebar-brand p {font-size:.78rem; color:#64748B; margin:.3rem 0 0; line-height:1.45;}
      .nav-label {font-size:.69rem; font-weight:700; letter-spacing:.12em; color:#94A3B8;
        text-transform:uppercase; margin:.45rem 0 .35rem;}
      .custom-nav {display:flex; align-items:center; gap:.7rem; padding:.68rem .75rem; margin:.18rem 0;
        border-radius:10px; color:#334155 !important; text-decoration:none !important; font-size:.86rem;
        font-weight:650; transition:background .15s ease,color .15s ease,transform .15s ease;}
      .custom-nav:hover {background:#F1F5F9; color:#0E7490 !important; transform:translateX(2px);}
      .custom-nav.active {background:#ECFEFF; color:#0E7490 !important; box-shadow:inset 3px 0 0 #06B6D4;}
      .custom-nav-icon {width:1.15rem; text-align:center; font-size:.95rem;}
      .product-hero {display:flex; justify-content:space-between; align-items:flex-end; gap:1.5rem;
        padding:1.55rem 1.7rem; border:1px solid #CFFAFE; border-radius:20px;
        background:linear-gradient(125deg,#FFFFFF 0%,#ECFEFF 58%,#F0FDFA 100%);
        box-shadow:0 12px 34px rgba(15,23,42,.06); margin-bottom:1.35rem;}
      .hero-kicker {font-size:.7rem; font-weight:800; letter-spacing:.13em; color:#0891B2;
        text-transform:uppercase; margin-bottom:.45rem;}
      .product-hero h1 {font-size:clamp(1.75rem,3vw,2.55rem); line-height:1.08; letter-spacing:-.035em;
        color:#0F172A; margin:0 0 .45rem;}
      .product-hero p {font-size:.95rem; color:#64748B; margin:0; max-width:720px; line-height:1.55;}
      .hero-status {white-space:nowrap; display:inline-flex; align-items:center; gap:.45rem;
        padding:.55rem .8rem; border:1px solid #A5F3FC; border-radius:999px; background:white;
        color:#155E75; font-size:.76rem; font-weight:700;}
      .hero-status:before {content:""; width:7px; height:7px; border-radius:50%; background:#10B981;
        box-shadow:0 0 0 4px rgba(16,185,129,.12);}
      .section-title {margin:.2rem 0 1rem;}
      .section-title h3 {font-size:1.13rem; color:#0F172A; letter-spacing:-.015em; margin:0;}
      .section-title p {font-size:.82rem; color:#64748B; margin:.28rem 0 0;}
      div[data-testid="stMetric"] {background:#FFFFFF; border:1px solid #E2E8F0; border-radius:16px;
        padding:1rem 1.05rem; box-shadow:0 6px 20px rgba(15,23,42,.045); min-height:116px;}
      div[data-testid="stMetricLabel"] {font-size:.78rem; color:#64748B; font-weight:650;}
      div[data-testid="stMetricValue"] {font-size:1.75rem; color:#0F172A; letter-spacing:-.03em;
        white-space:normal; overflow-wrap:break-word; line-height:1.15;}
      div[data-testid="stMetricDelta"] {font-size:.7rem;}
      [data-testid="stVerticalBlockBorderWrapper"] {border-color:#E2E8F0 !important; border-radius:16px !important;
        background:#FFFFFF; box-shadow:0 6px 20px rgba(15,23,42,.035);}
      .insight-row {display:flex; justify-content:space-between; gap:1rem; padding:.72rem 0;
        border-bottom:1px solid #F1F5F9;}
      .insight-row:last-child {border-bottom:0;}
      .insight-label {color:#64748B; font-size:.78rem;}
      .insight-value {color:#0F172A; font-size:.82rem; font-weight:750; text-align:right;}
      .record-state {padding:.7rem .85rem; border-radius:11px; background:#ECFEFF; color:#155E75;
        border:1px solid #CFFAFE; font-size:.8rem; margin-bottom:.85rem;}
      button[kind="primary"] {border-radius:10px !important; box-shadow:0 6px 16px rgba(8,145,178,.18);}
      [data-testid="stTabs"] [data-baseweb="tab-list"] {gap:.3rem; border-bottom:1px solid #E2E8F0;}
      [data-testid="stTabs"] [data-baseweb="tab"] {height:2.8rem; padding:0 .85rem; font-weight:650;}
      [data-testid="stDataFrame"] {border:1px solid #E2E8F0; border-radius:12px; overflow:hidden;}
      .app-footer {color:#94A3B8; font-size:.72rem; text-align:center; padding-top:2.2rem;}
      @media (max-width:760px) {
        .block-container {padding-left:1rem; padding-right:1rem;}
        .product-hero {align-items:flex-start; flex-direction:column;}
      }
    </style>
    """, unsafe_allow_html=True)


def sidebar_navigation(active="overview"):
    items = [
        ("/", "overview", "🏠", "Overview & records"),
        ("/Monthly_Trends", "monthly", "📊", "Monthly trends"),
        ("/Yearly_Comparison", "yearly", "📈", "Yearly comparison"),
    ]
    links = "".join(
        f'<a class="custom-nav{" active" if key == active else ""}" href="{path}" target="_self">'
        f'<span class="custom-nav-icon">{icon}</span><span>{label}</span></a>'
        for path, key, icon, label in items
    )
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-brand">
          <div class="brand-mark">💧</div>
          <h2>Water Supply Intelligence</h2>
          <p>Meter and billing workspace</p>
        </div>
        <div class="nav-label">Workspace</div>
        """, unsafe_allow_html=True)
        st.markdown(links, unsafe_allow_html=True)


def hero(title, subtitle, status="Database connected"):
    st.markdown(
        f"""
        <div class="product-hero">
          <div><div class="hero-kicker">Water supply operations</div><h1>{title}</h1><p>{subtitle}</p></div>
          <div class="hero-status">{status}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(title, description):
    st.markdown(
        f'<div class="section-title"><h3>{title}</h3><p>{description}</p></div>',
        unsafe_allow_html=True,
    )


def insight(label, value):
    st.markdown(
        f'<div class="insight-row"><span class="insight-label">{label}</span>'
        f'<span class="insight-value">{value}</span></div>',
        unsafe_allow_html=True,
    )


def style_chart(fig, y_title=None, x_title=None, show_legend=False):
    title_text = fig.layout.title.text
    layout = dict(
        template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", color=MUTED, size=12),
        margin=dict(l=18, r=18, t=54 if title_text else 20, b=18),
        hoverlabel=dict(bgcolor=INK, font_color="white", bordercolor=INK),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0), showlegend=show_legend,
    )
    if y_title is not None:
        layout["yaxis_title"] = y_title
    if x_title is not None:
        layout["xaxis_title"] = x_title
    if title_text:
        layout["title"] = dict(text=title_text, x=0, xanchor="left", font=dict(size=15, color=INK))
    fig.update_layout(**layout)
    fig.update_xaxes(showgrid=False, linecolor="#E2E8F0", tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor="#E2E8F0", zeroline=False, tickfont=dict(color=MUTED))
    return fig


def footer():
    st.markdown('<div class="app-footer">Water Supply Intelligence · District operations workspace</div>', unsafe_allow_html=True)
