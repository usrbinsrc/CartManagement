"""Shared look-and-feel: light/dark themes, stylesheet and small visual components."""
import html
import base64
import mimetypes
from pathlib import Path

import streamlit as st

from modules.auth import avatar_data_uri

BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- themes
THEMES = {
    "light": {
        "bg": "#f5f6fa", "surface": "#ffffff", "field": "#ffffff", "line": "#e4e7ef",
        "ink": "#0f172a", "ink2": "#334155", "muted": "#64748b",
        "accent": "#4f46e5", "accent_h": "#4338ca", "soft": "#eef0ff", "accent_ink": "#4338ca",
        "shadow": "0 1px 2px rgba(16,24,40,.05), 0 6px 18px rgba(16,24,40,.04)",
        "hero": "linear-gradient(115deg,#1e1b4b 0%,#3730a3 55%,#6366f1 100%)",
        "warn_bg": "#fff4df", "warn_ink": "#9a6410", "out_bg": "#fde8e6", "out_ink": "#b0382c",
        "info_bg": "#e6edf9", "info_ink": "#355a94", "ship_bg": "#e0f2f4", "ship_ink": "#1d6a73",
        "star": "#f59e0b",
    },
    "dark": {
        "bg": "#0c0e16", "surface": "#141722", "field": "#1a1e2c", "line": "#272c3d",
        "ink": "#eef0f7", "ink2": "#c3c9da", "muted": "#939bb0",
        "accent": "#6366f1", "accent_h": "#7c7ff5", "soft": "#1e2240", "accent_ink": "#a5b4fc",
        "shadow": "0 1px 2px rgba(0,0,0,.4), 0 6px 18px rgba(0,0,0,.25)",
        "hero": "linear-gradient(115deg,#12142b 0%,#262a6b 55%,#4547b8 100%)",
        "warn_bg": "#3a2d12", "warn_ink": "#f2c46b", "out_bg": "#3d1f1e", "out_ink": "#f0a39b",
        "info_bg": "#1b2a42", "info_ink": "#9bbcf0", "ship_bg": "#12303a", "ship_ink": "#7fd0d9",
        "star": "#fbbf24",
    },
}


def current_theme():
    return st.session_state.get("theme", "light")


STATIC_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

/* ---------- base ---------- */
html, body, .stApp, button, input, textarea, select { font-family:'Inter',sans-serif; }
[data-testid="stIconMaterial"], .material-symbols-rounded { font-family:'Material Symbols Rounded' !important; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background:var(--bg); color:var(--ink); }
.block-container { max-width:1380px; padding-top:3.6rem; padding-bottom:3rem; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5 { font-family:'Plus Jakarta Sans','Inter',sans-serif !important; letter-spacing:-.03em; color:var(--ink) !important; }
.stApp h1 { font-size:2rem !important; font-weight:800 !important; }
.stApp h2 { font-size:1.45rem !important; font-weight:750 !important; }
.stApp h3 { font-size:1.1rem !important; font-weight:700 !important; }
.stApp h4 { font-size:1.05rem !important; font-weight:750 !important; margin-bottom:.4rem !important; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li, [data-testid="stMarkdownContainer"] strong,
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label, label { color:var(--ink); font-size:.92rem; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color:var(--muted) !important; }
hr { border-color:var(--line) !important; }
a { color:var(--accent_ink); }

/* ---------- Streamlit chrome: keep the header (sidebar re-open button) visible ---------- */
[data-testid="stHeader"] { background:transparent !important; }
[data-testid="stToolbarActions"], [data-testid="stMainMenu"], [data-testid="stAppDeployButton"],
[data-testid="stDecoration"], [data-testid="stHeaderActionElements"], #MainMenu, footer { display:none !important; }
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"] button {
  visibility:visible !important; opacity:1 !important; color:var(--ink) !important; }
[data-testid="stExpandSidebarButton"] { background:var(--surface) !important; border:1px solid var(--line) !important; border-radius:10px !important; box-shadow:var(--shadow); }

/* ---------- cards ---------- */
[class*="st-key-card_"] { background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:1.05rem 1.15rem; box-shadow:var(--shadow); }
[class*="st-key-card_"] [class*="st-key-card_"] { box-shadow:none; }

/* ---------- controls ---------- */
.stButton>button, .stDownloadButton>button, .stFormSubmitButton>button { border-radius:10px; min-height:2.5rem; font-weight:600; border:1px solid var(--line);
  font-size:.88rem; transition:all .15s ease; background:var(--surface); color:var(--ink); }
.stButton>button p, .stDownloadButton>button p, .stFormSubmitButton>button p { color:inherit !important; white-space:normal; line-height:1.25; }
.stButton>button:hover, .stDownloadButton>button:hover { border-color:var(--accent); color:var(--accent_ink); background:var(--soft); }
.stButton>button[kind="primary"], .stFormSubmitButton>button, .stDownloadButton>button[kind="primary"] { background:var(--accent); border-color:var(--accent); color:#fff; }
.stButton>button[kind="primary"] p, .stFormSubmitButton>button p, .stDownloadButton>button[kind="primary"] p { color:#fff !important; }
.stButton>button[kind="primary"]:hover, .stFormSubmitButton>button:hover, .stDownloadButton>button[kind="primary"]:hover { background:var(--accent_h); border-color:var(--accent_h); color:#fff; }
.stTextInput input, .stNumberInput input, .stTextArea textarea { background:var(--field) !important; color:var(--ink) !important; border-radius:10px; }
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"] { background:var(--field) !important; border-color:var(--line) !important; border-radius:10px !important; }
[data-baseweb="select"] > div { background:var(--field) !important; border-color:var(--line) !important; border-radius:10px !important; }
[data-baseweb="select"] *, [data-baseweb="select"] svg { color:var(--ink) !important; }
::placeholder { color:var(--muted) !important; opacity:.85 !important; }
[data-testid="stNumberInput"] button { background:var(--field) !important; color:var(--ink) !important; border-color:var(--line) !important; }
[data-baseweb="popover"] > div, [data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] ul { background:var(--surface) !important; color:var(--ink) !important; }
[data-baseweb="popover"] > div { border:1px solid var(--line); border-radius:12px; box-shadow:var(--shadow); }
[data-baseweb="popover"] li, [data-baseweb="popover"] li * { color:var(--ink) !important; }
[data-baseweb="popover"] li:hover { background:var(--soft) !important; }
div[role="dialog"] { background:var(--surface) !important; color:var(--ink); border-radius:16px; }
[data-testid="stToast"] { background:var(--surface) !important; color:var(--ink) !important; border:1px solid var(--line); }
[data-testid="stToast"] * { color:var(--ink) !important; }
[data-testid="stMetric"] { background:var(--surface); border:1px solid var(--line); padding:15px 17px; border-radius:14px; box-shadow:var(--shadow); }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p { font-size:.78rem !important; color:var(--muted) !important; }
[data-testid="stMetricValue"] { font-size:1.35rem !important; font-weight:750 !important; color:var(--ink) !important; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
[data-testid="stExpander"] details { background:var(--surface); border:1px solid var(--line) !important; border-radius:12px; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color:var(--ink) !important; }
[data-testid="stTabs"] [data-baseweb="tab"] { font-weight:600; color:var(--muted); }
[data-testid="stTabs"] [data-baseweb="tab"] p { color:inherit !important; }
[data-testid="stTabs"] [aria-selected="true"], [data-testid="stTabs"] [aria-selected="true"] p { color:var(--accent_ink) !important; }
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { background:var(--accent) !important; }
[data-testid="stTabs"] [data-baseweb="tab-border"] { background:var(--line) !important; }
button[data-testid="stBaseButton-pills"] { background:var(--surface); border:1px solid var(--line); color:var(--ink); }
button[data-testid="stBaseButton-pills"] p { color:var(--ink) !important; }
button[data-testid="stBaseButton-pillsActive"] { background:var(--soft); border:1px solid var(--accent); color:var(--accent_ink); }
button[data-testid="stBaseButton-pillsActive"] p { color:var(--accent_ink) !important; }
[data-testid="stFileUploaderDropzone"] { background:var(--field) !important; border:1px dashed var(--line) !important; border-radius:12px; }
[data-testid="stFileUploaderDropzone"] *:not(button):not(svg) { color:var(--muted) !important; }
[data-testid="stCheckbox"] label p, [data-testid="stRadio"] label p, [data-testid="stToggle"] label p { color:var(--ink) !important; }

/* ---------- every non-primary button gets the themed surface (popover, pills, uploader, downloads...) ---------- */
[data-testid="stPopover"] > button, [data-testid="stPopoverButton"], button[data-testid="stBaseButton-secondary"],
button[data-testid="stBaseButton-secondaryFormSubmit"], button[data-testid="stBaseButton-pills"], .stDownloadButton button[data-testid="stBaseButton-secondary"],
[data-testid="stFileUploader"] button, [data-testid="stNumberInput"] button {
  background:var(--surface) !important; color:var(--ink) !important; border:1px solid var(--line) !important; }
[data-testid="stPopover"] > button *, [data-testid="stPopoverButton"] *, button[data-testid="stBaseButton-secondary"] *,
button[data-testid="stBaseButton-secondaryFormSubmit"] *, button[data-testid="stBaseButton-pills"] *, [data-testid="stFileUploader"] button *,
[data-testid="stNumberInput"] button * { color:var(--ink) !important; }
[data-testid="stPopover"] > button:hover, [data-testid="stPopoverButton"]:hover, button[data-testid="stBaseButton-secondary"]:hover,
button[data-testid="stBaseButton-pills"]:hover, [data-testid="stFileUploader"] button:hover { background:var(--soft) !important; border-color:var(--accent) !important; }
[data-testid="stPopover"] > button:hover *, button[data-testid="stBaseButton-secondary"]:hover *, button[data-testid="stBaseButton-pills"]:hover *,
[data-testid="stFileUploader"] button:hover * { color:var(--accent_ink) !important; }
button[data-testid="stBaseButton-pillsActive"] { background:var(--soft) !important; border:1px solid var(--accent) !important; }
button[data-testid="stBaseButton-pillsActive"] * { color:var(--accent_ink) !important; }
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] { background:transparent !important; border-color:transparent !important; }
[data-testid="stSidebar"] .st-key-logout_btn button[data-testid="stBaseButton-secondary"], [data-testid="stSidebar"] .st-key-theme_side button[data-testid="stBaseButton-secondary"] { border-color:var(--line) !important; }
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover { background:var(--soft) !important; }
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] { background:var(--soft) !important; border-color:transparent !important; }
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] * { color:var(--accent_ink) !important; }
[data-testid="stSelectbox"] [data-baseweb="select"] > div, [data-testid="stSelectbox"] [data-baseweb="select"] input { background:var(--field) !important; color:var(--ink) !important; }
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"], [data-testid="stTextAreaRootElement"] { background:var(--field) !important; border-color:var(--line) !important; }

/* ---------- alerts (st.info / success / warning / error) ---------- */
[data-testid="stAlert"], [data-testid="stAlertContainer"] {
  background:var(--surface) !important; border:1px solid var(--line) !important;
  border-radius:12px !important; filter:none !important; }
[data-testid="stAlert"] *, [data-testid="stAlertContainer"] * { color:var(--ink) !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) { border-left:4px solid #6366f1 !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) { border-left:4px solid #22c55e !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) { border-left:4px solid #f59e0b !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) { border-left:4px solid #ef4444 !important; }

/* ---------- category pills (Shop page) ---------- */
[data-testid="stButtonGroup"] button, button[kind="pills"], button[data-testid="stBaseButton-pills"] {
  background:var(--surface) !important; border:1px solid var(--line) !important; color:var(--ink) !important; }
[data-testid="stButtonGroup"] button *, button[kind="pills"] * { color:var(--ink) !important; }
[data-testid="stButtonGroup"] button:hover { background:var(--soft) !important; border-color:var(--accent) !important; }
[data-testid="stButtonGroup"] button[aria-checked="true"], [data-testid="stButtonGroup"] button[aria-pressed="true"],
button[kind="pillsActive"], button[data-testid="stBaseButton-pillsActive"] {
  background:var(--soft) !important; border:1px solid var(--accent) !important; }
[data-testid="stButtonGroup"] button[aria-checked="true"] *, [data-testid="stButtonGroup"] button[aria-pressed="true"] *,
button[kind="pillsActive"] *, button[data-testid="stBaseButton-pillsActive"] * { color:var(--accent_ink) !important; font-weight:700; }

/* ---------- tooltips (the box that appears when you hover a button with help=...) ---------- */
[data-testid="stTooltipContent"], [data-baseweb="tooltip"], [data-baseweb="tooltip"] > div,
[role="tooltip"], [role="tooltip"] > div, div[data-baseweb="popover"]:has([data-testid="stTooltipContent"]) > div {
  background:var(--surface) !important; color:var(--ink) !important;
  border:1px solid var(--line) !important; border-radius:8px !important; box-shadow:var(--shadow) !important; }
[data-testid="stTooltipContent"] *, [role="tooltip"] * { color:var(--ink) !important; background:transparent !important; }
[data-baseweb="popover"] [data-baseweb="tooltip"] [class*="Arrow"], [role="tooltip"] [class*="arrow"] { background:var(--surface) !important; }

/* ---------- sidebar navigation ---------- */
[data-testid="stSidebar"] { background:var(--surface) !important; border-right:1px solid var(--line); }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap:.3rem; }
[data-testid="stSidebar"] .stButton>button { justify-content:flex-start; text-align:left; border:none; background:transparent; color:var(--ink2); font-size:.92rem; min-height:2.6rem; padding-left:.8rem; }
[data-testid="stSidebar"] .stButton>button > div { justify-content:flex-start; }
[data-testid="stSidebar"] .stButton>button:hover { background:var(--soft); color:var(--accent_ink); }
[data-testid="stSidebar"] .stButton>button[kind="primary"] { background:var(--soft); color:var(--accent_ink); font-weight:700; }
[data-testid="stSidebar"] .stButton>button[kind="primary"] p { color:var(--accent_ink) !important; }
[data-testid="stSidebar"] .st-key-logout_btn button, [data-testid="stSidebar"] .st-key-theme_side button { border:1px solid var(--line); justify-content:center; }
[data-testid="stSidebar"] .st-key-logout_btn button > div, [data-testid="stSidebar"] .st-key-theme_side button > div { justify-content:center; }
.brand { display:flex; align-items:center; gap:10px; font:800 1.45rem 'Plus Jakarta Sans',sans-serif; color:var(--ink); letter-spacing:-.04em; }
.brand .logo { width:34px; height:34px; border-radius:10px; background:linear-gradient(135deg,#4f46e5,#8b5cf6); color:#fff; display:flex; align-items:center; justify-content:center; font-size:1.1rem; }
.brand img.logo { width: 34px; height: 34px; object-fit: contain; border-radius: 8px; flex: none;
}
.brand-sub { font-size:.64rem; letter-spacing:.18em; color:var(--muted); font-weight:700; margin:4px 0 0 44px; }
.user-chip { display:flex; align-items:center; gap:11px; padding:11px 12px; border:1px solid var(--line); border-radius:13px; background:var(--bg); margin:14px 0 10px; }
.avatar, .avatar-img { border-radius:50%; flex:none; }
.avatar { background:linear-gradient(135deg,#4f46e5,#8b5cf6); color:#fff; display:flex; align-items:center; justify-content:center; font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; }
.avatar-img { object-fit:cover; display:block; border:2px solid var(--line); }
.user-name { font-weight:700; font-size:.9rem; line-height:1.2; color:var(--ink); }
.user-role { font-size:.74rem; color:var(--muted); }
.nav-label { font-size:.66rem; letter-spacing:.14em; font-weight:700; color:var(--muted); margin:16px 0 8px 4px; line-height:1; }

/* ---------- top bar (never wraps, so menu / cart / theme stay reachable on phones) ---------- */
.stApp [class*="st-key-topbar"] [data-testid="stHorizontalBlock"] { display:flex !important; flex-wrap:nowrap !important; gap:.55rem !important; align-items:center; }
.stApp [class*="st-key-topbar"] [data-testid="stColumn"] { min-width:0 !important; width:auto !important; flex:1 1 0 !important; }
.stApp [class*="st-key-topbar"] [data-testid="stColumn"].tb-fixed, .stApp [class*="st-key-topbar"] [data-testid="stColumn"]:not(:nth-child(2)) { flex:0 0 auto !important; }
.st-key-shop_search input { min-height:2.75rem; }
.st-key-hdr_cart button, .st-key-hdr_menu button, .st-key-theme_top button { min-height:2.75rem; }
.st-key-hdr_menu button, .st-key-theme_top button { min-width:2.75rem; }

/* ---------- page header ---------- */
.eyebrow { text-transform:uppercase; letter-spacing:.14em; font-size:.68rem; font-weight:700; color:var(--accent_ink); margin-bottom:9px; }
.page-head { margin:6px 0 18px; }
.page-head h1 { margin:0; padding:0; }
.page-head .sub { color:var(--muted); font-size:.93rem; margin-top:4px; }
.section-head h2 { margin:24px 0 8px; }

/* ---------- hero ---------- */
.stApp .hero { background:var(--hero); color:#fff; padding:38px 40px; border-radius:20px; margin:6px 0 14px; }
.stApp .hero h1 { color:#fff !important; font-size:2.3rem !important; margin:0 0 8px 0; }
.stApp .hero p { color:#dfe2ff; font-size:1rem; margin:0; }
.stApp .hero .eyebrow { color:#c7cbff; }

/* ---------- product grid: wraps by available width, so text is never squeezed ---------- */
.stApp [class*="st-key-pgrid_"] [data-testid="stHorizontalBlock"] { display:grid !important; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:1rem !important; }
.stApp [class*="st-key-pgrid_"] [data-testid="stColumn"] { width:auto !important; min-width:0 !important; flex:none !important; }
.product-title { font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; font-size:1rem; line-height:1.35; min-height:2.7rem; margin-top:8px; color:var(--ink); overflow-wrap:anywhere; }
.product-price { font-size:1.08rem; font-weight:750; color:var(--ink); margin:.2rem 0 .35rem; }
.product-meta { color:var(--muted); font-size:.77rem; }
.product-desc { color:var(--muted); font-size:.8rem; line-height:1.4; height:2.25rem; overflow:hidden; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; margin:.45rem 0 .6rem; }
.rating-line { font-size:.78rem; color:var(--muted); height:1.2rem; margin:.1rem 0 .15rem; }
.stars { color:var(--star); letter-spacing:1px; }
.stars .off { color:var(--line); }
.incart { color:var(--accent_ink); font-size:.74rem; font-weight:700; margin:-2px 0 4px; height:1.1rem; }
.qty { text-align:center; padding:.5rem 0; font-weight:700; color:var(--ink); }
.pill { display:inline-block; border-radius:20px; padding:4px 10px; font-size:.68rem; font-weight:700; background:var(--soft); color:var(--accent_ink); }
.pill-warn { background:var(--warn_bg); color:var(--warn_ink); }
.pill-out { background:var(--out_bg); color:var(--out_ink); }
.pill-info { background:var(--info_bg); color:var(--info_ink); }
.pill-ship { background:var(--ship_bg); color:var(--ship_ink); }
.small-note { color:var(--muted); font-size:.78rem; }
.thumb { width:64px; height:64px; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:1.7rem; }
.ph { border-radius:12px; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:6px; color:var(--muted); font:600 11px 'Inter',sans-serif; letter-spacing:.12em; text-transform:uppercase; }
.ph .em { font-size:2.6rem; letter-spacing:0; }


/* ---------- quantity stepper: always one row, +/- always visible ---------- */
.stApp [class*="st-key-qty_"] [data-testid="stHorizontalBlock"] { display:flex !important; flex-wrap:nowrap !important; gap:.4rem !important; align-items:center; }
.stApp [class*="st-key-qty_"] [data-testid="stColumn"] { min-width:0 !important; width:auto !important; flex:1 1 0 !important; }
.stApp [class*="st-key-qty_"] [data-testid="stColumn"]:nth-child(odd) { flex:0 0 2.8rem !important; }
.stApp [class*="st-key-qty_"] .stButton>button { padding:0 !important; min-width:2.8rem; width:2.8rem; font-size:1.25rem; font-weight:700; line-height:1; justify-content:center; }
.stApp [class*="st-key-qty_"] .stButton>button p { font-size:1.25rem; overflow:visible; }

/* ---------- category tiles ---------- */
.cat-tile { background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:16px 16px 10px; margin-bottom:6px; box-shadow:var(--shadow); }
.cat-tile b { font-family:'Plus Jakarta Sans',sans-serif; font-size:1rem; color:var(--ink); }

/* ---------- stepper & tracker ---------- */
.steps { display:flex; gap:10px; margin:2px 0 18px; flex-wrap:wrap; }
.step { display:flex; align-items:center; gap:9px; padding:7px 15px 7px 8px; border-radius:30px; background:var(--surface); border:1px solid var(--line); color:var(--muted); font-weight:600; font-size:.82rem; }
.step i { width:24px; height:24px; border-radius:50%; background:var(--bg); display:flex; align-items:center; justify-content:center; font-style:normal; font-size:.74rem; }
.step.on { color:var(--accent_ink); border-color:var(--accent); background:var(--soft); }
.step.on i { background:var(--accent); color:#fff; }
.step.done i { background:var(--soft); color:var(--accent_ink); }
.track { display:flex; align-items:center; margin:10px 0 12px; overflow-x:auto; }
.track .node { display:flex; flex-direction:column; align-items:center; gap:5px; min-width:78px; font-size:.72rem; color:var(--muted); font-weight:600; }
.track .dot { width:14px; height:14px; border-radius:50%; background:var(--line); }
.track .node.on { color:var(--accent_ink); }
.track .node.on .dot { background:var(--accent); }
.track .bar { flex:1; height:3px; background:var(--line); margin-bottom:19px; max-width:120px; min-width:20px; }
.track .bar.on { background:var(--accent); }

/* ---------- order & summary ---------- */
.order-head { display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; }
.order-head .oid { font:750 1.02rem 'Plus Jakarta Sans',sans-serif; color:var(--ink); }
.sum-row { display:flex; justify-content:space-between; gap:12px; padding:5px 0; font-size:.92rem; color:var(--ink2); }
.sum-row b { color:var(--ink); white-space:nowrap; }
.sum-total {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 10px;
  padding: 10px 0 4px;
  font: 750 1rem 'Plus Jakarta Sans', sans-serif;
  border-top: 1px solid var(--line);
  margin: 8px 0 12px;
  color: var(--ink);
}
.sum-total span:last-child {
  white-space: nowrap;
}
.stApp .success-card { background:var(--hero); color:#fff; border-radius:20px; padding:30px 34px; margin-bottom:16px; }
.stApp .success-card h1 { color:#fff !important; margin:0 0 6px !important; }
.stApp .success-card p { color:#dfe2ff; margin:0; }
.check { width:46px; height:46px; border-radius:50%; background:rgba(255,255,255,.18); display:flex; align-items:center; justify-content:center; font-size:1.4rem; margin-bottom:14px; color:#fff; }
.empty { text-align:center; padding:38px 10px 14px; }
.empty .big { font:800 1.25rem 'Plus Jakarta Sans',sans-serif; margin-bottom:4px; color:var(--ink); }
.empty .small-note { margin-bottom:12px; }
.addr-box { background:var(--bg); border:1px solid var(--line); border-radius:12px; padding:12px 14px; font-size:.88rem; color:var(--ink2); line-height:1.5; }

/* ---------- product detail & reviews ---------- */
.pd-title { font:800 1.9rem 'Plus Jakarta Sans',sans-serif; letter-spacing:-.03em; line-height:1.2; margin:8px 0 6px; color:var(--ink); }
.pd-price { font:800 1.75rem 'Plus Jakarta Sans',sans-serif; color:var(--ink); margin:10px 0 6px; }
.spec { width:100%; border-collapse:collapse; font-size:.9rem; }
.spec td { padding:10px 4px; border-bottom:1px solid var(--line); color:var(--ink2); }
.spec td:first-child { color:var(--muted); width:38%; }
.hl-list { margin:.4rem 0 0 0; padding-left:1.1rem; color:var(--ink2); line-height:1.8; font-size:.92rem; }
.rev-score { font:800 2.6rem 'Plus Jakarta Sans',sans-serif; line-height:1; color:var(--ink); }
.bar-row { display:flex; align-items:center; gap:9px; font-size:.78rem; color:var(--muted); margin:5px 0; }
.bar-row .track-bg { flex:1; height:7px; border-radius:6px; background:var(--line); overflow:hidden; }
.bar-row .fill { height:100%; background:var(--star); border-radius:6px; }
.review { padding:14px 0; border-bottom:1px solid var(--line); }
.review:last-child { border-bottom:none; }
.review .who { font-weight:650; font-size:.9rem; color:var(--ink); }
.review .when { color:var(--muted); font-size:.74rem; }
.review .rt { font-weight:650; margin:6px 0 2px; color:var(--ink); }
.review .rc { color:var(--ink2); font-size:.9rem; line-height:1.55; overflow-wrap:anywhere; }

/* ---------- account ---------- */
.info-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(220px,1fr)); gap:12px; margin-top:14px; }
.info-grid .cell { background:var(--bg); border:1px solid var(--line); border-radius:12px; padding:11px 14px; }
.info-grid .k { font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); font-weight:700; }
.info-grid .v { font-size:.92rem; color:var(--ink); margin-top:3px; overflow-wrap:anywhere; }

/* ---------- auth screen ---------- */
.stApp .auth-hero { background:var(--hero); color:#fff; border-radius:24px; padding:44px 42px; min-height:560px; display:flex; flex-direction:column; justify-content:space-between; }
.stApp .auth-hero .brand { color:#fff; font-size:1.7rem; }
.stApp .auth-hero .brand-sub { color:#c7cbff; }
.stApp .auth-hero h1 { color:#fff !important; font-size:2.6rem !important; line-height:1.1; margin:0 0 14px !important; }
.stApp .auth-hero p { color:#dfe2ff; font-size:1.02rem; max-width:420px; }
.auth-points { display:flex; flex-direction:column; gap:12px; margin-top:26px; }
.stApp .auth-points div { display:flex; gap:11px; align-items:center; color:#eceeff; font-size:.92rem; }
.auth-points span { width:26px; height:26px; border-radius:50%; background:rgba(255,255,255,.16); display:flex; align-items:center; justify-content:center; font-size:.78rem; flex:none; }
.stApp .auth-foot { color:#b9bdf5; font-size:.76rem; }
.auth-title { font:800 1.7rem 'Plus Jakarta Sans',sans-serif; letter-spacing:-.04em; margin:6px 0 2px; color:var(--ink); }

/* ---------- small screens ---------- */
@media (max-width:900px) {
  .block-container { padding-left:1rem; padding-right:1rem; }
  .stApp .hero { padding:26px 22px; } .stApp .hero h1 { font-size:1.7rem !important; }
  .pd-title { font-size:1.5rem; }
}
@media (max-width:640px) {
  .st-key-hdr_menu button p, .st-key-theme_top button p { display:none; }
  .st-key-hdr_menu button, .st-key-theme_top button { padding-left:.6rem; padding-right:.6rem; }
}
@media (max-width:780px) {
  .stApp .auth-hero { min-height:0; padding:26px 24px; gap:18px; } .stApp .auth-hero h1 { font-size:1.8rem !important; }
  .auth-points, .auth-foot { display:none; }
}
"""

DARK_EXTRA = """
[data-testid="stDataFrame"] { filter:invert(.92) hue-rotate(180deg); }
"""

AUTH_CSS = """
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] { display:none !important; }
.block-container { padding-top:2.2rem; max-width:1150px; }
"""


def inject_css(auth_screen=False):
    tokens = THEMES.get(current_theme(), THEMES["light"])
    root = ":root{" + ";".join(f"--{k}:{v}" for k, v in tokens.items()) + ";color-scheme:" + current_theme() + "}"
    css = root + STATIC_CSS + (DARK_EXTRA if current_theme() == "dark" else "") + (AUTH_CSS if auth_screen else "")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# ---------------- formatting helpers ----------------
def money(value):
    return f"PKR {float(value):,.0f}"


def esc(text):
    return html.escape(str(text if text is not None else ""))


def initials(name):
    parts = [p for p in str(name).replace("_", " ").split() if p]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def brand_html(sub=True):
    sub_html = '<div class="brand-sub">ONLINE STORE</div>' if sub else ""
    return f'<div class="brand"><span class="logo">S</span>Shopify</div>{sub_html}'


def avatar_html(user, size=38):
    uri = avatar_data_uri(user)
    if uri:
        return f'<img class="avatar-img" src="{uri}" style="width:{size}px;height:{size}px" alt="Profile photo">'
    name = (user or {}).get("full_name") or (user or {}).get("username", "?")
    return f'<div class="avatar" style="width:{size}px;height:{size}px;font-size:{int(size * 0.36)}px">{esc(initials(name))}</div>'


def stars_html(avg):
    full = int(round(avg))
    return f'<span class="stars">{"★" * full}<span class="off">{"★" * (5 - full)}</span></span>'


# ---------------- components ----------------
def card(key):
    """A bordered surface. Use as: with ui.card("name"): ..."""
    return st.container(key=f"card_{key}")


def page_header(title, subtitle="", eyebrow=""):
    eyebrow_html = f'<div class="eyebrow">{esc(eyebrow)}</div>' if eyebrow else ""
    sub_html = f'<div class="sub">{esc(subtitle)}</div>' if subtitle else ""
    st.markdown(f'<div class="page-head">{eyebrow_html}<h1>{esc(title)}</h1>{sub_html}</div>', unsafe_allow_html=True)


def section_head(title):
    st.markdown(f'<div class="section-head"><h2>{esc(title)}</h2></div>', unsafe_allow_html=True)


def stock_label(stock):
    if stock <= 0:
        return '<span class="pill pill-out">Out of stock</span>'
    if stock <= 5:
        return f'<span class="pill pill-warn">Low stock · {stock} left</span>'
    return '<span class="pill">In stock</span>'


CATEGORY_EMOJI = {"Electronics": "🎧", "Fashion": "👕", "Home & Kitchen": "🏠", "Beauty & Personal Care": "🧴",
                  "Stationery": "✏️", "Accessories": "👜", "Sports & Outdoors": "⚽"}


def _tint(category):
    """Soft gradient whose hue comes from the category and adapts to the theme."""
    hue = (sum(ord(c) for c in str(category)) * 37) % 360
    if current_theme() == "dark":
        return f"linear-gradient(135deg,hsl({hue} 30% 20%),hsl({(hue + 30) % 360} 30% 15%))"
    return f"linear-gradient(135deg,hsl({hue} 70% 95%),hsl({(hue + 30) % 360} 60% 90%))"


def _local_image(path_text):
    candidate = Path(path_text)
    if not candidate.is_absolute():
        candidate = BASE_DIR / candidate
    return candidate if candidate.exists() else None


def _resolve_image(product):
    source = str(product.get("image", "") or "").strip()
    if not source:
        return None
    if source.lower().startswith(("http://", "https://")):
        return source
    local = _local_image(source)
    return str(local) if local else None


def product_image(product, height=170):
    source = _resolve_image(product)
    if source:
        try:
            st.image(source, width="stretch")
            return
        except Exception:
            pass
    category = product.get("category", "Product")
    emoji = CATEGORY_EMOJI.get(category, "🛍️")
    st.markdown(f'<div class="ph" style="height:{height}px;background:{_tint(category)}"><div class="em">{emoji}</div>{esc(category)}</div>',
                unsafe_allow_html=True)


def product_thumb(product):
    source = _resolve_image(product)
    if source:
        try:
            st.image(source, width=64)
            return
        except Exception:
            pass
    emoji = CATEGORY_EMOJI.get(product.get("category", ""), "🛍️")
    st.markdown(f'<div class="thumb" style="background:{_tint(product.get("category", ""))}">{emoji}</div>', unsafe_allow_html=True)


def status_pill(status):
    cls = {"Processing": "pill-warn", "Packed": "pill-info", "Shipped": "pill-ship",
           "Delivered": "", "Cancelled": "pill-out"}.get(status, "pill-info")
    return f'<span class="pill {cls}">{esc(status)}</span>'


def order_tracker(status):
    stages = ["Processing", "Packed", "Shipped", "Delivered"]
    if status == "Cancelled":
        return '<div class="small-note">This order was cancelled.</div>'
    reached = stages.index(status) if status in stages else 0
    parts = []
    for i, stage in enumerate(stages):
        parts.append(f'<div class="node {"on" if i <= reached else ""}"><div class="dot"></div>{stage}</div>')
        if i < len(stages) - 1:
            parts.append(f'<div class="bar {"on" if i < reached else ""}"></div>')
    return f'<div class="track">{"".join(parts)}</div>'


def stepper(current):
    labels = ["Cart", "Checkout", "Confirmation"]
    order = ["cart", "checkout", "done"]
    idx = order.index(current)
    parts = []
    for i, label in enumerate(labels):
        cls = "on" if i == idx else ("done" if i < idx else "")
        mark = "✓" if i < idx else str(i + 1)
        parts.append(f'<div class="step {cls}"><i>{mark}</i>{label}</div>')
    st.markdown(f'<div class="steps">{"".join(parts)}</div>', unsafe_allow_html=True)


def bill_summary(bill):
    rows = [f'<div class="sum-row"><span>Subtotal</span><b>{money(bill["subtotal"])}</b></div>']
    if bill.get("discount_percent"):
        rows.append(f'<div class="sum-row"><span>Discount ({bill["discount_percent"]:g}%)</span><b>−{money(bill["discount_amount"])}</b></div>')
    if "delivery_fee" in bill:
        rows.append(f'<div class="sum-row"><span>Delivery fee</span><b>{money(bill["delivery_fee"])}</b></div>')
    elif bill.get("tax_amount"):  # orders placed before delivery fees replaced tax
        rows.append(f'<div class="sum-row"><span>Tax ({bill.get("tax_rate", 0) * 100:.0f}%)</span><b>{money(bill["tax_amount"])}</b></div>')
    rows.append(f'<div class="sum-total"><span>Total</span><span>{money(bill["total"])}</span></div>')
    st.markdown("".join(rows), unsafe_allow_html=True)


def empty_state(title, text):
    st.markdown(f'<div class="empty"><div class="big">{esc(title)}</div><div class="small-note">{esc(text)}</div></div>', unsafe_allow_html=True)

def _logo_data_uri(path_text="images/Logo.png"):
    local = _local_image(path_text)
    if not local:
        return None
    mime_type, _ = mimetypes.guess_type(local.name)
    if not mime_type:
        mime_type = "image/png"
    encoded = base64.b64encode(local.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def brand_html(sub=True, logo_path="images/Logo.png"):
    sub_html = '<div class="brand-sub">ONLINE STORE</div>' if sub else ""
    uri = _logo_data_uri(logo_path)
    if uri:
        logo_el = f'<img class="logo" src="{uri}" alt="Store logo">'
    else:
        logo_el = '<span class="logo">S</span>'
    return f'<div class="brand">{logo_el}Shopify</div>{sub_html}'