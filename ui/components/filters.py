"""
Filter Bar — reduced to only what's backend-supported.

Change in this pass: plant_synced_note() is no longer called from any
view file — its "Showing data for Plant X — change plant via the context
strip above" line was bug #5's second redundant line (the first,
"Date Range / DATA AS OF / Data Source", was removed from
topbar.render_context_strip() directly). The function is kept defined
here, unused, rather than deleted outright — nothing else in the app
imports it destructively, and it's a one-line re-add if ever wanted back
for a specific page. Do NOT call this from new view code without
checking it doesn't reintroduce bug #5.
"""
import streamlit as st
from ui.theme import COLORS


def plant_synced_note(plant_id: int):
    """DEPRECATED — no longer called by any view. See module docstring."""
    st.markdown(f'<div class="oi-caption" style="margin-bottom:16px;">'
                f'Showing data for <b style="color:{COLORS["text"]};">Plant {plant_id}</b> — '
                f'change plant via the context strip above.</div>', unsafe_allow_html=True)


def chip_filter(label: str, options: list[str], key: str):
    """Valid — used for genuinely backend-supported single-select toggles
    if a module adds one later. Requires Streamlit ~1.36+ for
    st.segmented_control; no fallback if your pinned version predates it."""
    return st.segmented_control(label, options, key=key)