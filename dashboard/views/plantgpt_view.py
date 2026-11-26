"""
Module 7 — Minerva AI.

Fixes vs. previous version:
  - CRASH FIX: the compact-hero rewrite used a local variable named
    `html` for the hero markup string, which shadowed `import html` at
    the top of this file (used later for html.escape() on Recent
    Questions). Once shadowed, `html` was a plain str for the rest of
    render() — hence "AttributeError: 'str' object has no attribute
    'escape'" the moment a recent question tried to render. Renamed the
    local variable to `hero_html` throughout; `import html` now stays
    the module for the whole function.
  - Hero kept compact (min-height:0, single-line f-string) from the
    prior fix — this crash was a naming collision in that fix, not a
    reason to revert it.
"""
import html as html_lib
import streamlit as st
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
from genai.plantgpt import ask_plantgpt
from ui.components import section_header, empty_state
from ui.animations import typing_stream
from ui.theme import COLORS, FONTS
from ui.utilities import spacer

MODULE = "ai"

SUGGESTED_PROMPTS = [
    "Summarize today's production.",
    "Why did OEE drop this week?",
    "Which line has the highest energy consumption?",
    "Show recent quality issues.",
]


def render(plant_id: int):
    accent = COLORS["ai"]
    hero_html = (
        f'<div class="oi-hero-card" style="padding:20px 26px; margin-bottom:0; min-height:0; '
        f'border-left:3px solid {accent};">'
        f'<div style="display:flex; align-items:center; gap:10px;">'
        f'<span class="oi-badge ai">AI Active</span>'
        f'<span class="oi-badge neutral">Plant {plant_id}</span>'
        f'</div>'
        f'<div style="font-family:{FONTS["heading"]}; font-size:32px; font-weight:700; '
        f'color:{COLORS["text"]}; margin-top:12px;">Minerva AI</div>'
        f'<div style="font-size:13.5px; color:{COLORS["text_secondary"]}; margin-top:6px;">'
        f'Ask natural-language questions about OEE, quality, energy, supply chain, or security. '
        f'Answers come directly from your live SQL analytics and ML models.</div>'
        f'</div>'
    )
    st.markdown(hero_html, unsafe_allow_html=True)
    spacer(20)

    col_chat, col_rail = st.columns([2, 1], gap="large")

    with col_chat:
        section_header("Conversation", f"Plant {plant_id} context", module=MODULE)
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        for role, msg in st.session_state.chat_history:
            st.chat_message(role).write(msg)
        question = st.chat_input("Ask about OEE, quality, energy, supply chain, or security...")
        if question:
            st.session_state.chat_history.append(("user", question))
            st.chat_message("user").write(question)
            with st.spinner("Minerva is analyzing..."):
                answer = ask_plantgpt(question, plant_id)
            st.session_state.chat_history.append(("assistant", answer))
            with st.chat_message("assistant"):
                typing_stream(answer, key=f"msg_{len(st.session_state.chat_history)}")

    with col_rail:
        section_header("Suggested Prompts", module=MODULE)
        for idx, prompt in enumerate(SUGGESTED_PROMPTS):
            if st.button(prompt, key=f"prompt_{idx}", use_container_width=True):
                st.session_state.chat_history.append(("user", prompt))
                with st.spinner("Minerva is analyzing..."):
                    answer = ask_plantgpt(prompt, plant_id)
                st.session_state.chat_history.append(("assistant", answer))
                st.rerun()

        spacer(20)
        section_header("Recent Questions", module=MODULE)
        recent = [m for role, m in st.session_state.get("chat_history", []) if role == "user"][-5:]
        if recent:
            for r in reversed(recent):
                item_html = (f'<div class="oi-info-card" style="margin-bottom:6px; '
                              f'font-size:12.5px;">{html_lib.escape(r)}</div>')
                st.markdown(item_html, unsafe_allow_html=True)
        else:
            empty_state("No recent questions yet.")

        spacer(20)
        section_header("Knowledge Sources", module=MODULE)
        sources_html = (
            f'<div class="oi-info-card" style="font-size:12.5px; color:{COLORS["text_secondary"]};">'
            f'OEE Engine · Quality Module · Energy Analytics · Supply Chain Module · OT Security Module</div>'
        )
        st.markdown(sources_html, unsafe_allow_html=True)