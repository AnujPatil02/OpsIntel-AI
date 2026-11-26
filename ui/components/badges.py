"""
Status Badge System — exactly 5 canonical types.

Fix (this pass): status_badge() accepted a `pulse` parameter but never
used it — security_shift_view.py calls status_badge(..., pulse=True)
expecting a visual pulse, and cards.css's .oi-pulse-dot/oiPulse keyframe
has existed since it was defined with nothing ever triggering it. Now
wired: pulse=True renders a small pulsing dot before the badge.

Previous fix still in place: unrecognized status defaults to "warning"
(visible), not "healthy" (false all-clear); "danger" maps to "critical".
"""
import streamlit as st

_LEVEL_MAP = {
    "healthy": ("healthy", "● Running"),
    "warning": ("warning", "● Attention"),
    "critical": ("critical", "● Critical"),
    "info": ("info", "● Info"),
    "ai": ("ai", "AI Generated"),
}


def badge(text: str | None = None, level: str = "healthy"):
    cls, default_text = _LEVEL_MAP.get(level, _LEVEL_MAP["warning"])
    st.markdown(f'<span class="oi-badge {cls}">{text or default_text}</span>', unsafe_allow_html=True)


def status_badge(text: str, level: str = "good", pulse: bool = False):
    """Legacy alias — old call sites used level='good'/'critical'/'danger'
    with a `pulse` flag."""
    level_map = {"good": "healthy", "warning": "warning",
                 "critical": "critical", "danger": "critical"}
    cls = level_map.get(level, "warning")
    if pulse:
        dot_cls = "critical" if cls == "critical" else ""
        st.markdown(
            f'<span class="oi-pulse-dot {dot_cls}"></span>'
            f'<span class="oi-badge {cls}">{text}</span>',
            unsafe_allow_html=True
        )
    else:
        badge(text, cls)