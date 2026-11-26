"""
Real activity timeline built from two genuine, already-available sources:
  - Report generation timestamps (file mtime on reports/output/*.pdf)
  - Current high-risk security alerts (from /security/asset-risk)
No fabricated events — if neither source has anything, the empty state
shows honestly rather than inventing placeholder activity.
"""
import os
from datetime import datetime
import streamlit as st
import pandas as pd
from ui.theme import COLORS
from ui.data_states import render_empty_state


def _collect_events(reports_dir: str, df_risk: pd.DataFrame, limit: int = 6) -> list[dict]:
    events = []

    if os.path.isdir(reports_dir):
        for f in os.listdir(reports_dir):
            if f.endswith(".pdf"):
                path = os.path.join(reports_dir, f)
                mtime = datetime.fromtimestamp(os.path.getmtime(path))
                events.append({
                    "time": mtime,
                    "label": f"Report generated: {f}",
                    "kind": "info",
                })

    if not df_risk.empty:
        high = df_risk[df_risk["cyber_risk_score"] >= 0.85].sort_values(
            "cyber_risk_score", ascending=False
        ).head(3)
        for _, row in high.iterrows():
            events.append({
                "time": datetime.now(),  # no real event timestamp exists in this endpoint
                "label": f"High cyber risk: Plant {row['plant_id']} · Line {row['line_id']} · Machine {row['machine_id']} (score {row['cyber_risk_score']:.2f})",
                "kind": "critical",
            })

    events.sort(key=lambda e: e["time"], reverse=True)
    return events[:limit]


def render_activity_timeline(reports_dir: str, df_risk: pd.DataFrame):
    events = _collect_events(reports_dir, df_risk)
    if not events:
        render_empty_state(
            "No recent activity recorded.",
            suggestion="Activity appears here once reports are generated or alerts are flagged."
        )
        return

    kind_color = {"critical": COLORS["critical"], "warning": COLORS["warning"], "info": COLORS["brand_alt"]}
    rows_html = "".join(
        f'<div style="display:flex; align-items:flex-start; gap:10px; padding:8px 0; '
        f'border-bottom:1px solid {COLORS["border"]};">'
        f'<span style="width:6px; height:6px; border-radius:50%; margin-top:6px; flex-shrink:0; '
        f'background:{kind_color.get(e["kind"], COLORS["brand_alt"])};"></span>'
        f'<div style="flex:1;">'
        f'<div style="font-size:12.5px; color:{COLORS["text"]};">{e["label"]}</div>'
        f'<div style="font-size:10.5px; color:{COLORS["text_secondary"]}; margin-top:1px;">'
        f'{e["time"].strftime("%d %b, %I:%M %p")}</div>'
        f'</div></div>'
        for e in events
    )
    html = f'<div class="oi-info-card" style="padding:12px 16px;">{rows_html}</div>'
    st.markdown(html, unsafe_allow_html=True)