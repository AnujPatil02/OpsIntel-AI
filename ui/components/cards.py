"""
Card Types 1, 4, 5 (structure only — AI card body lives in ai_components.py),
6, and homepage helpers.

Fixes vs. previous version:
  1. analytics_card_header(title, subtitle, module) accepted a `module`
     argument but never used it anywhere in the rendered HTML — every
     analytics card header looked identical regardless of module, even
     though every real call site (home_ui.py's Production/Quality/Energy
     cards) passes a semantically distinct module expecting some visual
     differentiation. Now applies a thin module-accent left border,
     consistent with the same restrained accent language cards.css
     already uses for .oi-tier-2.accent-*.
  2. module_nav_card() used the same fragile "real button + decorative div
     overlaid via margin-top:-46px + pointer-events:none" pattern already
     found and fixed in topbar.py's old bell/selectbox code. Replaced with
     normal document flow — accent strip, then button, then description —
     no overlay, no negative margins, nothing that can silently misalign
     if Streamlit's button markup changes.
"""
import streamlit as st
from ui.theme import COLORS, MODULE_COLORS


def hero_card_open():
    """
    USE ONLY when the entire hero content is pure HTML (no st.columns,
    no st.plotly_chart, no native widgets inside). For heroes that need
    st.columns, write the hero as a self-contained st.markdown block
    with inline flex layout — see home_ui.py for the reference pattern.
    This function is kept for pure-HTML hero blocks in reports_view.py
    and plantgpt_view.py.
    """
    st.markdown('<div class="oi-hero-card oi-anim-fade-in">', unsafe_allow_html=True)


def hero_card_close():
    st.markdown('</div>', unsafe_allow_html=True)


def analytics_card_header(title: str, subtitle: str = "", module: str = "brand"):
    """Renders the top of an Analytics Card (Type 2). The chart/table itself
    renders natively (Plotly/AgGrid can't be nested inside a styled HTML div
    without breaking interactivity), then call analytics_card_footer()
    right after — this mirrors the proven section_container pattern.

    `module` drives a thin left-border accent only (One Accent Rule —
    restrained, not a full colored block)."""
    accent = MODULE_COLORS.get(module, COLORS["brand_alt"])
    st.markdown(f"""
    <div class="oi-analytics-header" style="border-left:3px solid {accent};">
        <div class="oi-card-title">{title}</div>
        <div class="oi-card-subtitle">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def analytics_card_footer(summary: str | None = None):
    if summary:
        st.markdown(f'<div class="oi-analytics-footer">{summary}</div>', unsafe_allow_html=True)


def info_card(title: str, rows: list[tuple[str, str]]):
    rows_html = "".join(f'<div style="display:flex; justify-content:space-between; padding:4px 0;">'
                         f'<span style="color:{COLORS["text_secondary"]};">{k}</span><span>{v}</span></div>'
                         for k, v in rows)
    st.markdown(f'<div class="oi-info-card"><div class="oi-card-title" style="font-size:14px; margin-bottom:8px;">{title}</div>{rows_html}</div>',
                unsafe_allow_html=True)


def alert_card(severity: str, title: str, timestamp: str, asset: str = "", description: str = ""):
    cls = {"critical": "critical", "warning": "warning", "info": "info"}.get(severity, "info")
    st.markdown(f"""
    <div class="oi-alert-card {cls}">
        <div style="display:flex; justify-content:space-between;">
            <span style="font-weight:600; font-size:13.5px;">{title}</span>
            <span style="font-size:11px; color:{COLORS['text_secondary']};">{timestamp}</span>
        </div>
        <div style="font-size:12px; color:{COLORS['text_secondary']}; margin-top:2px;">
            {asset + ' — ' if asset else ''}{description}
        </div>
    </div>
    """, unsafe_allow_html=True)


def module_nav_card(icon: str, title: str, description: str, module: str, page_key: str):
    """Built per Phase 4 spec but NOT placed on the homepage — you
    explicitly rejected quick-link cards there earlier. Available if you
    want it used elsewhere (e.g. an Admin/Modules index page) later.

    Rendered in normal document flow (accent strip -> button ->
    description) — no overlay/negative-margin positioning."""
    accent = MODULE_COLORS.get(module, COLORS["brand"])
    st.markdown(
        f'<div style="height:3px; background:{accent}; border-radius:2px 2px 0 0;"></div>',
        unsafe_allow_html=True
    )
    clicked = st.button(f"{icon}  {title}", key=f"modnav_{page_key}", use_container_width=True)
    st.markdown(
        f'<div class="oi-card-subtitle" style="margin-top:-4px; padding:0 4px 10px 4px;">{description}</div>',
        unsafe_allow_html=True
    )
    return clicked


def executive_summary_row(items: list[dict]):
    cols = st.columns(len(items), gap="medium")
    for col, item in zip(cols, items):
        with col:
            if item.get("delta") is None:
                value_html = f'<span style="color:{COLORS["text_secondary"]};">— data pending</span>'
            else:
                d = item["delta"]
                color = COLORS["good"] if d >= 0 else COLORS["critical"]
                arrow = "▲" if d >= 0 else "▼"
                value_html = f'<span style="color:{color}; font-weight:600;">{arrow} {abs(d):.1f}%</span>'
            st.markdown(f"""
            <div style="padding:8px 4px;">
                <div style="font-size:12px; color:{COLORS['text_secondary']};">{item['label']}</div>
                <div style="font-size:15px; margin-top:2px;">{value_html}</div>
                <div style="font-size:10.5px; color:{COLORS['text_secondary']}; margin-top:1px;">{item.get('note','')}</div>
            </div>
            """, unsafe_allow_html=True)