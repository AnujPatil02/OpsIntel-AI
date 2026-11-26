"""
Shared API helper. fetch_json() now returns an EMPTY DataFrame on any
request failure instead of raising — this is what makes show_inline_error's
Retry pattern actually reachable, and it also means every existing view
file's `if not df.empty:` check already handles failures gracefully
without needing to be rewritten. fetch_json_status() is a companion for
call sites that specifically want to distinguish "empty but reachable"
from "backend unreachable" (used by the inline-error pattern).
"""
import requests
import pandas as pd
import streamlit as st

API_BASE = "http://localhost:8000"


@st.cache_data(ttl=300)
def fetch_json(endpoint: str) -> pd.DataFrame:
    try:
        response = requests.get(f"{API_BASE}{endpoint}", timeout=8)
        response.raise_for_status()
        return pd.DataFrame(response.json())
    except requests.RequestException:
        return pd.DataFrame()


def fetch_json_status(endpoint: str) -> tuple[pd.DataFrame, bool]:
    """Returns (dataframe, reachable). Use this at call sites that need to
    show a Retry button specifically on connection failure, distinct from
    a legitimately empty result set."""
    try:
        response = requests.get(f"{API_BASE}{endpoint}", timeout=8)
        response.raise_for_status()
        return pd.DataFrame(response.json()), True
    except requests.RequestException:
        return pd.DataFrame(), False