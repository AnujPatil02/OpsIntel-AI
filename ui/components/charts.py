import streamlit as st
import plotly.graph_objects as go
from ui.theme import COLORS, FONTS, get_plotly_template, status_color


def oee_gauge(value: float, title: str = "Overall OEE"):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value,
        number={"suffix": "%", "font": {"family": FONTS["mono"], "size": 36, "color": COLORS["text"]}},
        title={"text": title, "font": {"family": FONTS["heading"], "size": 14, "color": COLORS["text_secondary"]}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": COLORS["text_secondary"]},
            "bar": {"color": status_color(value)},
            "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
            "steps": [
                {"range": [0, 70], "color": "rgba(255,59,59,0.12)"},
                {"range": [70, 85], "color": "rgba(255,197,61,0.12)"},
                {"range": [85, 100], "color": "rgba(0,196,140,0.12)"},
            ],
        },
    ))
    fig.update_layout(**get_plotly_template(height=260, margin=dict(l=20, r=20, t=40, b=10)))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})