"""Shared color palette, CSS, and page-config helpers."""
import streamlit as st

# ── Palette ────────────────────────────────────────────────────────────────
RED       = "#C8102E"
RED_DARK  = "#8B0000"
RED_MID   = "#E04055"
RED_PALE  = "#FDECEA"
YELLOW    = "#E8A020"
GRAY      = "#6B6B6B"
GRAY_LT   = "#9B9B9B"
GRID      = "#F0F0F0"
TEXT      = "#1C1C1C"
WHITE     = "#FFFFFF"
BG        = "#F5F5F5"

# ── Shared page_config kwargs ──────────────────────────────────────────────
PAGE_CFG = dict(
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="auto",
)

# ── CSS ────────────────────────────────────────────────────────────────────
_CSS = f"""
<style>
/* ── Global ──────────────────────────────────────────────────────────── */
.stApp {{ background-color: {BG}; }}
.block-container {{
  padding-top: 1.4rem !important;
  padding-bottom: 2.5rem !important;
  max-width: 1280px;
}}

/* ── Sidebar ─────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {{ background-color: #1A1A1A !important; }}
[data-testid="stSidebarNav"] span {{
  color: #BBBBBB !important;
  font-size: 0.84rem;
  letter-spacing: 0.04em;
}}
[data-testid="stSidebarNav"] a:hover span {{ color: {RED} !important; }}
[data-testid="stSidebarNav"] li[aria-selected="true"] span {{
  color: {WHITE} !important;
  font-weight: 700;
}}

/* ── KPI / Metric cards ──────────────────────────────────────────────── */
[data-testid="metric-container"] {{
  background: {WHITE};
  border-left: 4px solid {RED};
  border-radius: 6px;
  padding: 16px 18px !important;
  box-shadow: 0 2px 10px rgba(0,0,0,0.07);
}}
[data-testid="stMetricValue"] {{
  color: {RED} !important;
  font-weight: 800 !important;
  font-size: 1.85rem !important;
  line-height: 1.1;
}}
[data-testid="stMetricLabel"] {{
  color: {GRAY} !important;
  font-size: 0.67rem !important;
  text-transform: uppercase !important;
  letter-spacing: 0.13em !important;
  font-weight: 600 !important;
}}

/* ── Tabs ────────────────────────────────────────────────────────────── */
button[data-baseweb="tab"] {{
  font-size: 0.76rem !important;
  font-weight: 700 !important;
  letter-spacing: 0.1em !important;
  text-transform: uppercase !important;
  color: {GRAY} !important;
  padding-bottom: 10px;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
  color: {RED} !important;
}}
[data-baseweb="tab-highlight"] {{
  background-color: {RED} !important;
}}

/* ── Cards ───────────────────────────────────────────────────────────── */
.card {{
  background: {WHITE};
  border-radius: 8px;
  padding: 20px 22px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  margin-bottom: 16px;
}}

/* ── Section labels ──────────────────────────────────────────────────── */
.section-label {{
  font-size: 0.67rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: {RED};
  margin: 0 0 8px 0;
  display: block;
}}

/* ── Hero header (page banners) ──────────────────────────────────────── */
.hero {{
  background: linear-gradient(135deg, {RED_DARK} 0%, {RED} 60%, {RED_MID} 100%);
  border-radius: 8px;
  padding: 26px 30px;
  margin-bottom: 24px;
  box-shadow: 0 4px 18px rgba(139,0,0,0.22);
}}
.hero-eyebrow {{
  font-size: 0.62rem;
  letter-spacing: 0.22em;
  color: rgba(255,255,255,0.52);
  text-transform: uppercase;
  margin-bottom: 5px;
}}
.hero h1 {{
  color: {WHITE};
  margin: 0;
  font-size: 2rem;
  font-weight: 900;
  letter-spacing: 0.03em;
  line-height: 1.1;
}}
.hero-sub {{
  color: rgba(255,255,255,0.65);
  margin-top: 7px;
  font-size: 0.8rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}}

/* ── Player card (search result header) ──────────────────────────────── */
.player-hero {{
  background: linear-gradient(135deg, {RED_DARK} 0%, {RED} 100%);
  border-radius: 8px;
  padding: 22px 26px;
  margin-bottom: 20px;
}}
.player-hero h2 {{
  color: {WHITE};
  margin: 0;
  font-size: 1.5rem;
  font-weight: 800;
  letter-spacing: 0.03em;
}}
.player-hero-sub {{
  color: rgba(255,255,255,0.7);
  font-size: 0.78rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  margin-top: 4px;
}}

/* ── Callout / info box ──────────────────────────────────────────────── */
.callout {{
  background: {RED_PALE};
  border-left: 3px solid {RED};
  border-radius: 4px;
  padding: 10px 14px;
  font-size: 0.82rem;
  color: {TEXT};
  margin-bottom: 14px;
}}

/* ── Footer ──────────────────────────────────────────────────────────── */
.footer {{
  margin-top: 36px;
  border-top: 1px solid {GRID};
  padding-top: 12px;
  text-align: center;
  color: {GRAY_LT};
  font-size: 0.7rem;
  letter-spacing: 0.07em;
}}

/* ── Responsive: ≤640 px (smartphone) ───────────────────────────────── */
@media (max-width: 640px) {{
  .hero {{ padding: 18px 20px; }}
  .hero h1 {{ font-size: 1.45rem !important; }}
  .card {{ padding: 14px 16px; }}
  [data-testid="stMetricValue"] {{ font-size: 1.4rem !important; }}
  [data-testid="stMetricLabel"] {{ font-size: 0.62rem !important; }}
  .player-hero {{ padding: 16px 18px; }}
  .player-hero h2 {{ font-size: 1.2rem !important; }}
  .block-container {{ padding-left: 1rem !important; padding-right: 1rem !important; }}
}}

/* ── Responsive: 641–900 px (tablet) ────────────────────────────────── */
@media (min-width: 641px) and (max-width: 900px) {{
  .hero h1 {{ font-size: 1.65rem !important; }}
  [data-testid="stMetricValue"] {{ font-size: 1.6rem !important; }}
}}
</style>
"""


def inject_css() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)
    st.logo("assets/logo1.jpeg")


def footer() -> None:
    st.markdown(
        '<div class="footer">LAGUN ARTEA · GARÍNOAIN — Datos históricos Liga Cidacos</div>',
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str = "", eyebrow: str = "Lagun Artea · Garínoain") -> None:
    st.markdown(
        f'<div class="hero">'
        f'  <div class="hero-eyebrow">{eyebrow}</div>'
        f'  <h1>{title}</h1>'
        f'  {"<div class=hero-sub>" + subtitle + "</div>" if subtitle else ""}'
        f'</div>',
        unsafe_allow_html=True,
    )
