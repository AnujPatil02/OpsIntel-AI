"""
Generic st.dialog wrapper allowing a dynamic title per call.

st.dialog(title) normally requires the title to be known when the
function is decorated, not when it's called — decorating fresh inside
show_dialog() on every invocation is what makes a runtime-computed title
possible. Call this the same way you'd call any @st.dialog function
(typically from inside an `if st.button(...):` block).
"""
import streamlit as st


def show_dialog(title: str, body_fn, *args, **kwargs):
    @st.dialog(title)
    def _inner():
        body_fn(*args, **kwargs)
    _inner()