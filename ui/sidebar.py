"""
Sidebar nav — Manufacturing Intelligence Navigation Rail.

Changes vs. previous version:
  - Removed the collapse/expand toggle entirely per direct request — the
    sidebar is now permanently expanded. Forcing width and hiding
    Streamlit's native collapse arrow now happens once, globally, in
    page_layout.inject_global_css() (not here) so it applies no matter
    which page calls render_sidebar().
  - Removed all `collapsed` branching (dead code now that there's no
    collapsed state) — st.session_state.sidebar_collapsed is no longer
    read or written anywhere in the app.
  - Sidebar background color is now themeable via COLORS["sidebar_bg"]
    in ui/theme.py (applied in page_layout.py) instead of being fixed by
    whatever ui/styles/navigation.css happened to hardcode.
"""
import streamlit as st
import base64
from ui.theme import COLORS

def _get_logo_b64() -> str:
    with open("assets/logo.png", "rb") as f:
        return base64.b64encode(f.read()).decode()
    
NAV_ITEMS = [
    ("Command Center",         "⊞", "dashboard", "OVERVIEW",                "brand"),
    ("Production Intelligence", "◎", "oee",       "OPERATIONS",              "oee"),
    ("Quality Intelligence",    "◈", "quality",   "QUALITY",                 "quality"),
    ("Energy & Supply Chain",   "⚡︎", "energy",    "ENERGY & SUPPLY CHAIN",   "energy"),
    ("Security Center",         "⬡", "security",  "SECURITY",                "security"),
    ("Minerva AI",              "✦", "plantgpt",  "ARTIFICIAL INTELLIGENCE", "ai"),
    ("Report Center",           "▤", "reports",   "ADMINISTRATION",          "brand"),
    ("Power BI",      "▣", "bi_center", "BUSINESS INTELLIGENCE",   "brand"),
]

SYSTEM_STATUS_ROWS = [
    ("FastAPI",      "good", "Online"),
    ("PostgreSQL",   "good", "Online"),
    ("TimescaleDB",  "good", "Online"),
    ("Gemini LLM",   "ai",   "Active"),
    ("MLflow",       "good", "Online"),
]


def render_sidebar(default: str = "dashboard") -> str:
    if "oi_active_page" not in st.session_state:
        st.session_state.oi_active_page = default

    active_key = st.session_state.oi_active_page

    with st.sidebar:
        logo_b64 = _get_logo_b64()
        st.markdown(f"""
        <div class="oi-sidebar-brand" style="flex-direction:column; align-items:center; text-align:center; gap:10px;">
            <div class="oi-sidebar-logo" style="width:64px; height:64px;">
                <img src="data:image/png;base64,{logo_b64}" style="width:100%; height:100%; object-fit:contain;">
            </div>
            <div>
                <div class="oi-sidebar-title" style="color:{COLORS['text']};">OpsIntel <span style="color:{COLORS['text']};">AI</span></div>
                <div class="oi-sidebar-tagline">Unified Intelligence. Smarter Operations.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        last_group = None
        for label, icon_char, key, group, module_key in NAV_ITEMS:
            if group != last_group:
                st.markdown(f'<div class="oi-nav-group-label">{group}</div>',
                            unsafe_allow_html=True)
                last_group = group

            is_active = key == active_key
            if st.button(f"{icon_char}  {label}", key=f"nav_{key}",
                         use_container_width=True,
                         type="primary" if is_active else "secondary"):
                st.session_state.oi_active_page = key
                st.rerun()

        status_rows_html = "".join(
            f'<div class="oi-status-row">'
            f'<span class="oi-status-dot {dot_class}"></span>'
            f'<span>{name} — {state}</span></div>'
            for name, dot_class, state in SYSTEM_STATUS_ROWS
        )
        st.markdown(f"""
        <div class="oi-sidebar-footer">
            <div class="oi-nav-group-label" style="padding-top:0;">SYSTEM STATUS</div>
            {status_rows_html}
        </div>
        """, unsafe_allow_html=True)

    return active_key