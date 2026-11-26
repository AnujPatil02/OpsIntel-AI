import streamlit as st
from datetime import datetime

def spacer(px: int = 20):
    st.markdown(f'<div style="height:{px}px;"></div>', unsafe_allow_html=True)

def format_datetime(dt: datetime | None = None) -> str:
    """Single canonical format used everywhere (§28 audit fix):
    '08 Aug 2026, 09:42 AM'"""
    dt = dt or datetime.now()
    return dt.strftime("%d %b %Y, %I:%M %p")