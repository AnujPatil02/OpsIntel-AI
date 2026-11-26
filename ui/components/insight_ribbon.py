"""
Cross-module insight ribbon. Pulls ONE real signal from other modules'
actual endpoints, never a fabricated claim. If a cross-module signal
can't be computed from real data, the ribbon is simply omitted for that
slot rather than showing a generic placeholder sentence.

Fixes vs. previous version:
  - `COLORS['bg_secondary'] if 'bg_secondary' in COLORS else '#10151D'`
    hedged against a key that has always existed in theme.py — the else
    branch could never execute, and duplicated the hex value anyway.
  - compute_production_insights() checked for the "pct_of_total" column
    before reading it, but then unconditionally read df_defect["defect_reason"]
    right after — if a future API response ever had one column without
    the other, this would raise KeyError while building the insight text.
    Now checks both.
"""
import streamlit as st
from dashboard.utils import fetch_json
from ui.theme import COLORS


def render_insight_ribbon(insights: list[str]):
    if not insights:
        return
    items_html = "".join(
        f'<span style="font-size:12.5px; color:{COLORS["text_secondary"]};">• {ins}</span>'
        for ins in insights
    )
    st.markdown(f"""
    <div style="display:flex; gap:20px; align-items:center; flex-wrap:wrap;
                background:{COLORS['bg_secondary']};
                border:1px solid {COLORS['border']}; border-radius:10px;
                padding:8px 16px; margin:4px 0 20px 0;">
        <span style="font-size:10.5px; color:{COLORS['ai']}; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;">
            Cross-Module Insight
        </span>
        {items_html}
    </div>
    """, unsafe_allow_html=True)


def compute_production_insights(plant_id: int) -> list[str]:
    """Real cross-module signals for the Production/OEE page — pulled from
    Quality's actual defect data, not invented. Returns [] if nothing
    genuinely correlates, rather than forcing a sentence to exist."""
    insights = []
    df_defect = fetch_json(f"/quality/defect-pareto/{plant_id}")
    if not df_defect.empty and "pct_of_total" in df_defect and "defect_reason" in df_defect:
        top_defect_pct = float(df_defect["pct_of_total"].iloc[0])
        if top_defect_pct > 15:
            insights.append(f"Quality: '{df_defect['defect_reason'].iloc[0]}' accounts for "
                             f"{top_defect_pct:.1f}% of defects — may affect throughput.")
    return insights