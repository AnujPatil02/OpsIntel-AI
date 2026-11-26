"""
Module 3 — Quality Intelligence.

Fixes vs. previous version:
  - Removed plant_synced_note(plant_id) call (bug #5).
  - Tall custom hero replaced with shared render_page_header() (bug #3).
  - High-risk asset threshold standardized to 0.85 (retained from prior pass).
  - font-family hardcoded instead of FONTS['mono'] — fixed.
  - px.colors.qualitative.Set2 replaced with CATEGORICAL_PALETTE.
"""
import streamlit as st
import plotly.express as px
from dashboard.utils import fetch_json
from ui.components import (
    kpi_card, section_header, enterprise_table, recommendation_block,
    empty_state, render_page_header,
)
from ui.components.insight_ribbon import render_insight_ribbon
from ui.components.exports import export_row
from ui.theme import get_plotly_template, MODULE_COLORS, COLORS, FONTS, CATEGORICAL_PALETTE
from ui.utilities import spacer

MODULE = "quality"


def _compute_quality_insights(plant_id: int) -> list[str]:
    insights = []
    df_risk = fetch_json("/security/asset-risk")
    if not df_risk.empty:
        high = int((df_risk["cyber_risk_score"] >= 0.85).sum())
        if high > 0:
            insights.append(f"Security: {high} high-risk assets flagged — verify inspection equipment integrity.")
    return insights


def render(plant_id: int):
    render_insight_ribbon(_compute_quality_insights(plant_id))

    df_fpy = fetch_json("/quality/fpy-by-sku")
    df_pareto = fetch_json(f"/quality/defect-pareto/{plant_id}")
    df_copq = fetch_json(f"/quality/copq/{plant_id}")
    df_shift = fetch_json(f"/quality/shift-quality-scorecard/{plant_id}")

    avg_fpy = float(df_fpy["fpy_pct"].mean()) if not df_fpy.empty else 0.0
    total_copq = float(df_copq["total_copq_inr"].sum()) if not df_copq.empty else 0.0
    total_defects = float(df_pareto["total_defects"].sum()) if not df_pareto.empty else 0.0

    render_page_header(
    f"Quality & COPQ — Plant {plant_id}",
    subtitle=f"{total_defects:,.0f} defects recorded, contributing ₹{total_copq:,.0f} COPQ this period.",
    eyebrow="Quality Intelligence",
    module=MODULE,
)
    spacer(20)

    k1, k2, k3, k4, k5 = st.columns(5, gap="medium")
    with k1:
        kpi_card("FPY", avg_fpy, suffix="%", status="good" if avg_fpy >= 95 else "warning", key="q_fpy", accent=CATEGORICAL_PALETTE[0])
    with k2:
        kpi_card("Total Defects", total_defects, module=MODULE, decimals=0, key="q_defects", accent=CATEGORICAL_PALETTE[1])
    with k3:
        kpi_card("COPQ", total_copq, prefix="₹", module=MODULE, decimals=0, key="q_copq", accent=CATEGORICAL_PALETTE[2])
    with k4:
        scrap = float(df_copq["scrap_cost_inr"].sum()) if not df_copq.empty and "scrap_cost_inr" in df_copq else 0.0
        kpi_card("Scrap Cost", scrap, prefix="₹", module=MODULE, decimals=0, key="q_scrap", accent=CATEGORICAL_PALETTE[6])
    with k5:
        rework = float(df_copq["rework_cost_inr"].sum()) if not df_copq.empty and "rework_cost_inr" in df_copq else 0.0
        kpi_card("Rework Cost", rework, prefix="₹", module=MODULE, decimals=0, key="q_rework", accent=CATEGORICAL_PALETTE[7])

    spacer(32)

    col_trend, col_pareto = st.columns([1.4, 1], gap="medium")
    with col_trend:
        section_header("First Pass Yield by SKU", module=MODULE)
        if not df_fpy.empty:
            fig = px.bar(df_fpy, x="sku", y="fpy_pct", color="fpy_pct",
                        color_continuous_scale=[COLORS["critical"], COLORS["warning"], COLORS["good"]])
            fig.update_layout(**get_plotly_template(height=340))
            st.plotly_chart(fig, use_container_width=True)
        else:
            empty_state("No FPY records available for the selected filters.")

    with col_pareto:
        section_header(f"Defect Pareto — Plant {plant_id}", module=MODULE)
        if not df_pareto.empty:
            fig2 = px.bar(df_pareto, x="defect_reason", y="total_defects", text="pct_of_total",
                         color_discrete_sequence=[MODULE_COLORS[MODULE]])
            fig2.update_layout(**get_plotly_template(height=340))
            st.plotly_chart(fig2, use_container_width=True)
        else:
            empty_state("No defect records available for the selected filters.")

    spacer(24)

    col_donut, col_shift = st.columns(2, gap="medium")
    with col_donut:
        section_header("Quality Distribution", "Defect share by category", module=MODULE)
        if not df_pareto.empty:
            fig3 = px.pie(df_pareto, names="defect_reason", values="total_defects", hole=0.55,
                         color_discrete_sequence=CATEGORICAL_PALETTE)
            fig3.update_layout(**get_plotly_template(height=320))
            st.plotly_chart(fig3, use_container_width=True)
        else:
            empty_state("No defect records available for the selected filters.")

    with col_shift:
        section_header(f"Shift Quality Scorecard — Plant {plant_id}", module=MODULE)
        if not df_shift.empty:
            fig4 = px.bar(df_shift, x="shift", y="fpy_pct", color="line_id", barmode="group",
                         color_discrete_sequence=CATEGORICAL_PALETTE)
            fig4.update_layout(**get_plotly_template(height=320, legend_title_text="Line"))
            st.plotly_chart(fig4, use_container_width=True)
        else:
            empty_state("No shift quality records available for the selected filters.")

    spacer(32)

    enterprise_table(df_copq, title=f"Cost of Poor Quality — Plant {plant_id}",
                      subtitle="Scrap, rework, and total COPQ by line", module=MODULE)
    if not df_copq.empty:
        spacer(8)
        export_row(df_copq, filename_base=f"plant{plant_id}_copq", key_prefix="quality_export")

    spacer(32)

    section_header("AI Recommendations", module="ai")
    top_defect = df_pareto["defect_reason"].iloc[0] if not df_pareto.empty else None
    if top_defect:
        recommendation_block(
            f"Prioritize corrective action on '{top_defect}' — Plant {plant_id}.",
            reason=f"'{top_defect}' is the leading defect category, driving the majority of this period's COPQ.",
            action="Review inspection checkpoints and tooling calibration for the affected line.",
        )
    else:
        empty_state("No AI recommendations available for the current selection.")