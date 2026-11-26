"""
Standardized data-state system. Every card/chart/table in every future
module should route through one of these four functions instead of
inventing its own "no data" message — this is what Phase 1 §14 requires
so the app never shows inconsistent placeholder text.

Usage pattern in a view file:
    df = fetch_json("/some/endpoint")
    if df is None:
        render_backend_not_connected("Quality API")
    elif df.empty:
        render_empty_state("No records for the selected filters.")
    else:
        <render real chart>
"""
import streamlit as st


def render_skeleton(height: int = 200):
    """Use in place of st.spinner for cards/charts — never show a bare spinner."""
    st.markdown(f'<div class="oi-skeleton" style="height:{height}px; width:100%;"></div>',
                unsafe_allow_html=True)


def render_empty_state(message: str = "No records available for the selected filters.",
                        suggestion: str = "Try changing the date range or resetting the filters."):
    suggestion_html = (
        f'<div class="oi-caption" style="margin-top:4px;">{suggestion}</div>'
        if suggestion else ""
    )
    st.markdown(f"""
    <div class="oi-tier-2 oi-anim-fade-in" style="text-align:center; padding:40px 20px;">
        <div style="font-size:28px; margin-bottom:8px;">◇</div>
        <div class="oi-card-title" style="font-size:15px;">{message}</div>
        {suggestion_html}
    </div>
    """, unsafe_allow_html=True)


def render_backend_not_connected(source_name: str = "this data source"):
    st.markdown(f"""
    <div class="oi-tier-2 accent-info oi-anim-fade-in" style="padding:24px;">
        <div class="oi-badge neutral" style="margin-bottom:8px;">Not Connected</div>
        <div class="oi-card-title" style="font-size:15px;">
            {source_name} has not been connected yet.
        </div>
        <div class="oi-caption" style="margin-top:4px;">
            This module will populate once the endpoint is available.
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_error_state(message: str = "Unable to retrieve data. Please try again.",
                        retry_key: str = "retry") -> bool:
    """Returns True if the user clicked Retry, so the caller can re-fetch."""
    st.markdown(f"""
    <div class="oi-tier-2 accent-danger oi-anim-fade-in" style="padding:24px;">
        <div class="oi-badge danger" style="margin-bottom:8px;">Error</div>
        <div class="oi-card-title" style="font-size:15px;">{message}</div>
    </div>
    """, unsafe_allow_html=True)
    return st.button("Retry", key=retry_key)