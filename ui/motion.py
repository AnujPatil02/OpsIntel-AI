"""
Entrance-animation gating, toast feedback, inline errors, and KPI
delta-change tracking.

Fix vs. previous version: show_inline_error() hardcoded color:#FF3B3B
directly in an inline style attribute. That value happens to equal
COLORS["critical"] today, but nothing enforced that — if the palette
changes in ui/theme.py, this message would silently drift out of sync
since inline Python f-string styles aren't reached by the CSS variable
injection in page_layout.py. Now imports COLORS directly.
"""
import streamlit as st
from ui.theme import COLORS


def animate_once(key: str, anim_class: str = "oi-anim-fade-up") -> str:
    seen_key = f"_oi_animated_{key}"
    if st.session_state.get(seen_key):
        return ""
    st.session_state[seen_key] = True
    return anim_class


def show_success_toast(message: str):
    st.toast(f"✓ {message}", icon="✅")


def show_inline_error(message: str, retry_key: str) -> bool:
    st.markdown(f"""
    <div class="oi-tier-2 accent-danger oi-anim-fade-in" style="padding:14px 18px; margin-bottom:12px;">
        <span style="color:{COLORS['critical']}; font-weight:600; font-size:13.5px;">⚠ {message}</span>
    </div>
    """, unsafe_allow_html=True)
    return st.button("Retry", key=retry_key)


def track_kpi_delta_highlight(kpi_key: str, current_value: float) -> bool:
    prev_key = f"_oi_kpi_prev_{kpi_key}"
    prev_value = st.session_state.get(prev_key)
    changed = prev_value is not None and prev_value != current_value
    st.session_state[prev_key] = current_value
    return changed