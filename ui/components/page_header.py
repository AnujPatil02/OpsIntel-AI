"""
Restyled per the WindSense-AI reference: an icon badge + large title on
one line, a small pill badge (module-colored) beside the title, subtitle
below. `icon` auto-defaults per module so existing call sites (which
don't pass icon=) still render correctly without edits.
"""
import streamlit as st
from ui.theme import COLORS, FONTS, MODULE_COLORS

_DEFAULT_ICONS = {
    "brand": "🧭", "oee": "⚙️", "quality": "🛡️",
    "energy": "⚡", "supply": "⚡", "security": "🔒", "ai": "✨",
}


def render_page_header(title: str, subtitle: str = "", eyebrow: str = "",
                        module: str = "brand", icon: str = ""):
    accent = MODULE_COLORS.get(module, COLORS["brand_alt"])
    display_icon = icon or _DEFAULT_ICONS.get(module, "🧭")

    pill_html = (
        f'<span class="oi-badge" style="background:{accent}22; color:{accent}; '
        f'border:1px solid {accent}55; margin-left:12px; vertical-align:middle;">{eyebrow}</span>'
        if eyebrow else ""
    )
    subtitle_html = (
        f'<div style="font-size:13.5px; color:{COLORS["text_secondary"]}; margin-top:6px; margin-left:46px;">{subtitle}</div>'
        if subtitle else ""
    )

    html = (
        f'<div class="oi-hero-card" style="padding:20px 26px; margin-bottom:0; '
        f'min-height:0; border-left:3px solid {accent};">'
        f'<div style="display:flex; align-items:center; gap:12px;">'
        f'<span class="oi-page-icon" style="background:{accent}1F;">{display_icon}</span>'
        f'<span style="font-family:{FONTS["heading"]}; font-size:30px; font-weight:700; '
        f'color:{COLORS["text"]}; line-height:1.2;">{title}</span>'
        f'{pill_html}'
        f'</div>'
        f'{subtitle_html}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)