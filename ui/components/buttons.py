"""
Button System — 4 variants. Ghost/Danger use Streamlit's key-based
container CSS classes (st-key-*), available in reasonably recent
Streamlit versions. If unsupported, they silently fall back to default
secondary styling.

Fix: primary_button/secondary_button used to wrap themselves in a keyed
st.container() too — but no CSS rule anywhere targets st-key-primary_*
or st-key-secondary_*; their actual look comes entirely from
type="primary"/"secondary", which widgets.css/components.css already
style directly. The container wrap did nothing except add an unnecessary
DOM layer on every button in the app. Only ghost/danger genuinely need
the keyed container, since it's their only styling hook.
"""
import streamlit as st


def primary_button(label: str, key: str, **kwargs) -> bool:
    return st.button(label, key=key, type="primary", **kwargs)


def secondary_button(label: str, key: str, **kwargs) -> bool:
    return st.button(label, key=key, type="secondary", **kwargs)


def ghost_button(label: str, key: str, **kwargs) -> bool:
    with st.container(key=f"ghost_{key}"):
        return st.button(label, key=key, type="secondary", **kwargs)


def danger_button(label: str, key: str, **kwargs) -> bool:
    with st.container(key=f"danger_{key}"):
        return st.button(label, key=key, type="secondary", **kwargs)