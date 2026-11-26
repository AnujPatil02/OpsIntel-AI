"""
Topbar — restyled to match the WindSense-AI reference: brand block, then
individual bordered stat cards (not one merged fleet bar), status pills,
bell, and a live clock on the far right.
"""
import streamlit as st
import streamlit.components.v1 as components
from ui.icons import icon
from ui.theme import COLORS, DATA_STATUS_LABEL
import base64

def _get_logo_b64() -> str:
    with open("assets/logo.png", "rb") as f:
        return base64.b64encode(f.read()).decode()
@st.dialog("Notifications")

def _notifications_dialog():
    st.caption("Recent operational events.")
    for level, title, meta in [
        ("critical", "Line 2 — 3 unplanned stoppages",   "Plant 2 · 12 min ago"),
        ("warning",  "Supplier OTD below 80%",            "Plant 4 · 1 hr ago"),
        ("info",     "Weekly COPQ report generated",      "System · 3 hr ago"),
    ]:
        badge_cls = {"critical": "danger", "warning": "warning", "info": "neutral"}[level]
        html = (
            f'<div class="oi-tier-2" style="margin-bottom:8px; padding:10px 14px;">'
            f'<span class="oi-badge {badge_cls}">{level.upper()}</span>'
            f'<div style="font-size:13.5px; color:{COLORS["text"]}; margin-top:5px; font-weight:600;">{title}</div>'
            f'<div class="oi-caption" style="margin-top:1px;">{meta}</div>'
            f'</div>'
        )
        st.markdown(html, unsafe_allow_html=True)


def _stat_card(label: str, value: str, dot_color: str) -> str:
    """One bordered mini stat card — matches WindSense-AI's TURBINES/
    FLEET HLTH/ALERTS individual boxes, replacing the old single merged bar."""
    return (
        f'<div class="oi-stat-card">'
        f'<div class="oi-stat-label">{label}</div>'
        f'<div class="oi-stat-value">{value}</div>'
        f'<span class="oi-stat-dot" style="background:{dot_color};"></span>'
        f'</div>'
    )


def _render_live_clock():
    html = f"""<html><head><style>
        html,body {{ margin:0; padding:0; background:transparent;
                     display:flex; align-items:center; justify-content:flex-end; height:100%; }}
        .clock-wrap {{ display:flex; flex-direction:column; align-items:flex-end; }}
        .clock-time {{ font-family:'IBM Plex Mono',monospace; font-size:13px;
                       color:{COLORS['text']}; font-weight:600; white-space:nowrap; }}
        .clock-label {{ font-size:9px; color:{COLORS['text_secondary']};
                        text-transform:uppercase; letter-spacing:0.06em; margin-top:2px; }}
    </style></head>
    <body>
        <div class="clock-wrap">
            <div class="clock-time" id="oi-clock">--</div>
            <div class="clock-label">Session Time</div>
        </div>
        <script>
            function pad(n) {{ return n < 10 ? '0' + n : n; }}
            function tick() {{
                const now = new Date();
                const months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
                const dateStr = pad(now.getDate()) + " " + months[now.getMonth()] + " " + now.getFullYear();
                let h = now.getHours();
                const ampm = h >= 12 ? "PM" : "AM";
                h = h % 12; h = h ? h : 12;
                const timeStr = pad(h) + ":" + pad(now.getMinutes()) + ":" + pad(now.getSeconds()) + " " + ampm;
                document.getElementById("oi-clock").textContent = dateStr + " · " + timeStr;
            }}
            tick();
            setInterval(tick, 1000);
        </script>
    </body></html>"""
    components.html(html, height=40)


def render_topbar(fleet_oee: float = 0.0, active_alerts: int = 0,
                   total_production: int = 0):
    oee_color = (COLORS["success"] if fleet_oee >= 85
                 else COLORS["warning"] if fleet_oee >= 70 else COLORS["critical"])
    alert_color = COLORS["critical"] if active_alerts > 0 else COLORS["success"]

    col_brand, col_fleet, col_badges, col_time, col_bell = st.columns(
        [2.2, 3.4, 2.4, 2.4, 0.5], gap="small"
    )

    with col_brand:
        logo_b64 = _get_logo_b64()
        html = (
            f'<div style="padding:14px 0 10px 0; display:flex; align-items:center; gap:10px;">'
            f'<img src="data:image/png;base64,{logo_b64}" style="width:34px; height:34px; object-fit:contain;">'
            f'<div>'
            f'<div class="oi-topbar-logo" style="color:{COLORS["text"]};">OpsIntel <span style="color:{COLORS["text"]};">AI</span></div>'
            f'<div class="oi-topbar-subtitle">Unified Intelligence. Smarter Operations.</div>'
            f'</div>'
            f'</div>'
        )
        st.markdown(html, unsafe_allow_html=True)
    with col_fleet:
        # Single wide merged bar — one box, three stat groups inside,
        # replacing the earlier 3-separate-boxes attempt.
        html = (
            f'<div class="oi-topbar-fleet" style="margin:6px 0 16px 0;">'
            f'<div class="oi-fleet-stat"><div class="oi-fleet-label">FLEET OEE</div>'
            f'<div class="oi-fleet-value" style="color:{oee_color};">{fleet_oee:.1f}%</div></div>'
            f'<div class="oi-fleet-sep"></div>'
            f'<div class="oi-fleet-stat"><div class="oi-fleet-label">PRODUCTION TODAY</div>'
            f'<div class="oi-fleet-value">{total_production:,} units</div></div>'
            f'<div class="oi-fleet-sep"></div>'
            f'<div class="oi-fleet-stat"><div class="oi-fleet-label">ACTIVE ALERTS</div>'
            f'<div class="oi-fleet-value" style="color:{alert_color};">{active_alerts}</div></div>'
            f'</div>'
        )
        st.markdown(html, unsafe_allow_html=True)

    with col_badges:
        html = (
            f'<div style="padding-top:19px; display:flex; gap:8px; flex-wrap:wrap;">'
            f'<span class="oi-status-badge" style="background:rgba(139,92,246,0.16); border-color:{COLORS["ai"]}55;">'
            f'<span style="display:inline-block; width:6px; height:6px; border-radius:50%; '
            f'background:{COLORS["ai"]}; margin-right:5px;"></span>Minerva AI Active</span>'
            f'<span class="oi-status-badge connected">'
            f'<span style="display:inline-block; width:6px; height:6px; border-radius:50%; '
            f'background:{COLORS["success"]}; margin-right:5px;"></span>Connected</span>'
            f'</div>'
        )
        st.markdown(html, unsafe_allow_html=True)

    with col_time:
        st.markdown('<div style="padding-top:6px;"></div>', unsafe_allow_html=True)
        _render_live_clock()


def render_breadcrumb_row(segments: list[str]):
    parts = []
    for i, seg in enumerate(segments):
        if i > 0:
            parts.append(f'<span class="oi-crumb-sep">{icon("chevron-right", 11, COLORS["text_secondary"])}</span>')
        cls = "oi-crumb-current" if i == len(segments) - 1 else "oi-crumb"
        parts.append(f'<span class="{cls}">{seg}</span>')
    html = f'<div class="oi-breadcrumb" style="margin:10px 0 0 0;">{"".join(parts)}</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_context_strip(default_plant: int = 1) -> int:
    """
    No longer passes `index=` alongside `key=` — session_state["global_plant"]
    (set either by app.py's page-change reset, or by the user's own prior
    selection on THIS SAME page) is now the single source of truth the
    selectbox reads from, eliminating the display/content race entirely.
    """
    if "global_plant" not in st.session_state:
        st.session_state["global_plant"] = default_plant

    st.markdown("""
    <style>
    .st-key-oi_plant_select div[data-baseweb="select"] > div {
        height: 38px !important; min-height: 38px !important;
        border-radius: 10px !important;
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        font-size: 13px !important; font-weight: 600 !important;
        transition: border-color 150ms ease;
    }
    .st-key-oi_plant_select div[data-baseweb="select"] > div:hover {
        border-color: var(--accent-brand) !important;
    }
    </style>
    """, unsafe_allow_html=True)

    _, col_plant = st.columns([6.5, 1.1], gap="small")
    with col_plant:
        with st.container(key="oi_plant_select"):
            plant_id = st.selectbox(
                "Plant",
                options=[1, 2, 3, 4, 5],
                format_func=lambda p: f"🏭 Plant {p}",
                label_visibility="collapsed",
                key="global_plant",
            )
    return plant_id


def render_status_footer(version: str = "v1.0"):
    html = (
        f'<div class="oi-app-footer">'
        f'<span style="font-family:\'IBM Plex Mono\',monospace;">OpsIntel AI {version}</span>'
        f'<span class="sep"></span><span>API Connected</span>'
        f'<span class="sep"></span><span>Minerva AI Active</span></div>'
    )
    st.markdown(html, unsafe_allow_html=True)