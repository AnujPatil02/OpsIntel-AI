"""
Global page setup: st.set_page_config + CSS loading.

Changes vs. previous version:
  - _UNIVERSAL_HOVER_CSS trimmed to ONLY the 5 card classes that have no
    existing hover rule anywhere in ui/styles/ (.oi-hero-card, .oi-ai-card,
    .oi-alert-card, .oi-info-card, .oi-analytics-header). animations.css
    already defines .oi-tier-2:hover — redefining it here was a second,
    slightly different competing rule for the same class. Confirmed by
    reading all 12 stylesheets directly rather than assuming.
  - Sidebar background color no longer forced here via a separate
    !important override block — tokens.css's --bg-sidebar now resolves
    through --oi-sidebar-bg directly (one-line fix in tokens.css), so
    navigation.css's existing `background-color: var(--bg-sidebar)` rule
    is already correct on its own. Only the structural bits (force-
    expanded width, hide native collapse arrow) remain injected here,
    since those aren't colors and have no natural home in tokens.css.
"""
import streamlit as st
from pathlib import Path
from ui.theme import GOOGLE_FONTS_IMPORT, COLORS, MODULE_COLORS

STYLES_DIR = Path(__file__).parent / "styles"

CSS_LOAD_ORDER = [
    "tokens.css",
    "base.css",
    "widgets.css",
    "cards.css",
    "navigation.css",
    "components.css",
    "tables.css",
    "charts.css",
    "animations.css",
    "utilities.css",
    "responsive.css",
]

_COLOR_VAR_KEYS = [
    "bg", "bg_secondary", "surface", "surface_hover", "surface_elevated",
    "border", "brand", "brand_alt", "orange", "success", "warning",
    "critical", "info", "ai", "quality", "teal", "gold",
    "text", "text_secondary", "text_disabled",
    "sidebar_bg", "sidebar_border",
]
_MODULE_VAR_KEYS = [
    "production", "oee", "quality", "energy", "supply", "security", "ai", "brand",
]

# Only classes with NO existing :hover rule in any of the 12 stylesheets.
# .oi-tier-2 is deliberately excluded — animations.css already owns its hover.
_UNIVERSAL_HOVER_CSS = """
.oi-hero-card, .oi-ai-card, .oi-alert-card, .oi-info-card, .oi-analytics-header {
    transition: transform 160ms cubic-bezier(0.22,1,0.36,1),
                border-color 160ms ease, box-shadow 160ms ease;
}
.oi-hero-card:hover, .oi-ai-card:hover, .oi-alert-card:hover,
.oi-info-card:hover, .oi-analytics-header:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-2);
    border-color: var(--border-color-strong);
}
"""


def apply_page_config(title: str = "OpsIntel AI", page_icon: str = "assets/logo.png"):
    st.set_page_config(page_title=title, page_icon=page_icon, layout="wide",
                        initial_sidebar_state="expanded")

def _build_root_variables() -> str:
    lines = [f"--oi-{key.replace('_', '-')}: {COLORS[key]};" for key in _COLOR_VAR_KEYS]
    lines += [f"--oi-mod-{key.replace('_', '-')}: {MODULE_COLORS[key]};" for key in _MODULE_VAR_KEYS]
    return ":root {\n" + "\n".join(lines) + "\n}"


def inject_global_css():
    """Call ONCE at the top of dashboard/app.py, right after apply_page_config()."""
    st.markdown(f'<link rel="stylesheet" href="{GOOGLE_FONTS_IMPORT}">',
                unsafe_allow_html=True)

    root_vars = _build_root_variables()
    combined = "\n".join((STYLES_DIR / f).read_text() for f in CSS_LOAD_ORDER)
    st.markdown(
        f"<style>{root_vars}\n{combined}\n{_UNIVERSAL_HOVER_CSS}</style>",
        unsafe_allow_html=True
    )

    # Structural-only (not color): permanently expanded sidebar, native
    # collapse arrow hidden. Color is handled entirely by tokens.css now.
    st.markdown("""
    <style>
    section[data-testid="stSidebar"] {
        min-width: 260px !important;
        max-width: 260px !important;
    }
    section[data-testid="stSidebar"] button[kind="header"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    </style>
    """, unsafe_allow_html=True)


def bento_row(n_cols: int, gap: str = "medium"):
    return st.columns(n_cols, gap=gap)