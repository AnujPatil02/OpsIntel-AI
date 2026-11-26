"""
Fix: previous version used a multi-line triple-quoted f-string where
{subtitle_html} sat alone on its own line. When subtitle="" (the majority
of call sites — "Suggested Prompts", "First Pass Yield by SKU", etc.),
that line became pure whitespace. CommonMark treats a whitespace-only
line as blank, which terminates the HTML block early — everything after
it (the closing </div></div>, indented 8 spaces) then gets parsed as an
indented code block and rendered as literal text. That's the "</div>"
box seen on every page. Building the whole thing as ONE continuous
string with no embedded newlines makes this failure mode impossible
regardless of which arguments are empty.

Also fixed: margin-bottom was -10px (negative), which pulled subtitle
text up far enough to overlap the chart rendered immediately after it
(bug: "graph title overlapped with the graph"). Changed to a small
positive value.
"""
import streamlit as st
from ui.theme import MODULE_COLORS, COLORS


def section_header(title: str, subtitle: str = "", module: str = "brand"):
    accent = MODULE_COLORS.get(module, COLORS["brand_alt"])
    subtitle_html = f'<div class="oi-card-subtitle">{subtitle}</div>' if subtitle else ""
    html = (
        f'<div style="margin-bottom:8px; display:flex; align-items:flex-start; gap:8px;">'
        f'<span style="width:6px; height:6px; border-radius:50%; background:{accent}; '
        f'flex-shrink:0; margin-top:6px;"></span>'
        f'<div><div class="oi-card-title">{title}</div>{subtitle_html}</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def section_container(title: str, subtitle: str = "", module: str = "brand"):
    """Legacy alias — every existing view file calls this name."""
    section_header(title, subtitle, module)