"""
Module 1+2 — Production Intelligence + OEE Analytics.

Fixes vs. previous version:
  - Removed plant_synced_note(plant_id) call — bug #5's redundant
    "Showing data for Plant X" line. render_page_header() below is now
    the sole page-identity element.
  - Tall custom hero replaced with shared render_page_header() (bug #3) —
    no more duplicated giant OEE number the KPI row already shows.
  - `avail` zero-guard fix retained from prior pass.
  - font-family hardcoded instead of FONTS['mono'] — fixed.
  - px.colors.qualitative.Set2 replaced with CATEGORICAL_PALETTE.
"""
import streamlit as st
import plotly.express as px
from dashboard.utils import fetch_json
from ui.components import (
    kpi_card, section_header, oee_gauge, enterprise_table,
    recommendation_block, empty_state, render_page_header,
)
from ui.components.insight_ribbon import render_insight_ribbon, compute_production_insights
from ui.components.exports import export_row
from ui.theme import get_plotly_template, MODULE_COLORS, COLORS, FONTS, CATEGORICAL_PALETTE
from ui.utilities import spacer

MODULE = "oee"


def render(plant_id: int):
    render_insight_ribbon(compute_production_insights(plant_id))

    df_rank = fetch_json("/oee/weekly-ranking")
    df_pareto = fetch_json(f"/oee/downtime-pareto/{plant_id}")
    df_summary = fetch_json(f"/oee/plant-summary/{plant_id}")

    latest_oee = 0.0
    if not df_rank.empty:
        plant_rows = df_rank[df_rank["plant_id"] == plant_id]
        if not plant_rows.empty:
            latest_oee = float(plant_rows["avg_oee"].iloc[-1])

    total_output = int(df_summary["total_output"].iloc[-1]) if not df_summary.empty else 0
    total_downtime = float(df_pareto["total_downtime"].sum()) if not df_pareto.empty else 0.0

    render_page_header(
    f"Production Intelligence — Plant {plant_id}",
    subtitle=f"{total_output:,} units produced · {total_downtime:,.0f} min downtime logged this period.",
    eyebrow="OEE & Throughput Analytics",
    module=MODULE,
)
    spacer(20)

    k1, k2, k3, k4, k5 = st.columns(5, gap="medium")
    with k1:
        kpi_card("Total Production", total_output, suffix=" units", module=MODULE, decimals=0, key="kpi_total_prod", accent=CATEGORICAL_PALETTE[0])
    with k2:
        avail = (float(df_summary["total_run_min"].iloc[-1] / df_summary["total_planned_min"].iloc[-1] * 100)
                 if not df_summary.empty and df_summary["total_planned_min"].iloc[-1] else 0.0)
        kpi_card("Availability", avail, suffix="%", status="good" if avail >= 85 else "warning", key="kpi_avail")
    with k3:
        kpi_card("Downtime", total_downtime, suffix=" min", module=MODULE, decimals=0, key="kpi_downtime", accent=CATEGORICAL_PALETTE[2])
    with k4:
        util = (float(df_summary["total_output"].iloc[-1] / df_summary["total_run_min"].iloc[-1])
                if not df_summary.empty and df_summary["total_run_min"].iloc[-1] else 0.0)
        kpi_card("Throughput", util, suffix=" u/min", module=MODULE, key="kpi_throughput", accent=CATEGORICAL_PALETTE[7])
    with k5:
        kpi_card("Overall OEE", latest_oee, suffix="%",
                  status="good" if latest_oee >= 85 else "warning" if latest_oee >= 70 else "critical",
                  key="kpi_oee_row", accent=CATEGORICAL_PALETTE[3])

    spacer(32)

    col_trend, col_downtime = st.columns([1.6, 1], gap="medium")
    with col_trend:
        section_header("Production & OEE Trend", "Weekly average OEE — all plants", module=MODULE)
        if not df_rank.empty:
            fig = px.line(df_rank, x="week", y="avg_oee", color="plant_id", markers=True,
                          color_discrete_sequence=CATEGORICAL_PALETTE)
            fig.update_layout(**get_plotly_template(height=360, legend_title_text="Plant"))
            st.plotly_chart(fig, use_container_width=True)
        else:
            empty_state("No production records available for the selected filters.")

    with col_downtime:
        section_header(f"Downtime Pareto — Plant {plant_id}", module=MODULE)
        if not df_pareto.empty:
            fig2 = px.bar(df_pareto, x="downtime_reason", y="total_downtime",
                          color_discrete_sequence=[MODULE_COLORS[MODULE]])
            fig2.update_layout(**get_plotly_template(height=360))
            st.plotly_chart(fig2, use_container_width=True)
        else:
            empty_state("No downtime records available for the selected filters.")

    spacer(24)

    section_header("Shift Performance", "Availability by shift and line", module=MODULE)
    df_shift = fetch_json(f"/shift/productivity/{plant_id}")
    if not df_shift.empty:
        fig3 = px.bar(df_shift, x="shift", y="availability_pct", color="line_id", barmode="group",
                      color_discrete_sequence=CATEGORICAL_PALETTE)
        fig3.update_layout(**get_plotly_template(height=320, legend_title_text="Line"))
        st.plotly_chart(fig3, use_container_width=True)
    else:
        empty_state("No shift performance records available for the selected filters.")

    spacer(32)

    enterprise_table(df_summary, title=f"Daily Summary — Plant {plant_id}",
                      subtitle="Machine and line output records", module=MODULE)
    if not df_summary.empty:
        spacer(8)
        export_row(df_summary, filename_base=f"plant{plant_id}_production_summary", key_prefix="oee_export")

    spacer(32)

    section_header("AI Recommendations", module="ai")
    top_reason = df_pareto["downtime_reason"].iloc[0] if not df_pareto.empty else None
    if top_reason:
        recommendation_block(
            f"Inspect and address recurring '{top_reason}' downtime on Plant {plant_id}.",
            reason=f"'{top_reason}' is the leading downtime cause this period, contributing {float(df_pareto['total_downtime'].iloc[0]):,.0f} minutes of lost run time.",
            action="Review maintenance logs and shift handover notes for affected lines.",
        )
    else:
        empty_state("No AI recommendations available for the current selection.")