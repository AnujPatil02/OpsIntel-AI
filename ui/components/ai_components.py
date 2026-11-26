"""
AI Components. Confidence values are NEVER fabricated — if the caller
doesn't pass one, the field is omitted entirely rather than shown as a
guessed number.

Fix: 'IBM Plex Mono',monospace was hardcoded twice instead of using
FONTS["mono"] from theme.py — same scattering issue fixed elsewhere.
"""
import streamlit as st
from ui.theme import COLORS, FONTS


def recommendation_block(recommendation: str, reason: str | None = None,
                          priority: str | None = None, confidence: str | None = None,
                          action: str | None = None):
    rows = ""
    for lbl, val in [("Reason", reason), ("Priority", priority),
                     ("Confidence", confidence), ("Suggested Action", action)]:
        if val:
            rows += (f'<div style="margin-top:8px;"><span style="color:{COLORS["text_secondary"]}; '
                      f'font-size:11.5px; text-transform:uppercase; letter-spacing:0.05em;">{lbl}</span>'
                      f'<div style="font-size:13.5px; margin-top:2px;">{val}</div></div>')

    st.markdown(f"""
    <div class="oi-ai-card">
        <div class="oi-badge ai" style="margin-bottom:10px;">AI Generated</div>
        <div style="font-size:15px; font-weight:600;">{recommendation}</div>
        {rows}
    </div>
    """, unsafe_allow_html=True)


def ai_recommendation_card(text: str):
    """Legacy alias — old call sites used this simpler single-text version."""
    recommendation_block(text)


def prediction_card(current: float, predicted: float, confidence: str | None = None,
                     trend: str | None = None, unit: str = ""):
    conf_html = f'<span class="oi-badge ai">{confidence}</span>' if confidence else '<span class="oi-badge ai">Unknown</span>'
    st.markdown(f"""
    <div class="oi-ai-card">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <div style="font-size:11px; color:{COLORS['text_secondary']};">CURRENT</div>
                <div style="font-family:{FONTS['mono']}; font-size:22px;">{current}{unit}</div>
            </div>
            <div style="font-size:20px; color:{COLORS['text_secondary']};">→</div>
            <div>
                <div style="font-size:11px; color:{COLORS['text_secondary']};">PREDICTED</div>
                <div style="font-family:{FONTS['mono']}; font-size:22px; color:{COLORS['ai']};">{predicted}{unit}</div>
            </div>
            {conf_html}
        </div>
        {f'<div style="font-size:12px; color:{COLORS["text_secondary"]}; margin-top:8px;">{trend}</div>' if trend else ''}
    </div>
    """, unsafe_allow_html=True)


def confidence_badge(level: str = "unknown"):
    """level: high | medium | low | unknown — never a fabricated %."""
    st.markdown(f'<span class="oi-badge ai">{level.capitalize()} Confidence</span>', unsafe_allow_html=True)