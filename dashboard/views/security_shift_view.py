"""
Module 6 — OT Security Center + Shift Analytics.

Fixes vs. previous version:
  - Removed plant_synced_note(plant_id) call (bug #5).
  - Tall custom hero replaced with shared render_page_header() (bug #3).
  - high_risk threshold standardized to 0.85 (retained from prior pass).
  - font-family hardcoded instead of FONTS['mono'] — fixed.
  - px.colors.qualitative.Set2 (4 occurrences) replaced with CATEGORICAL_PALETTE.
"""
import streamlit as st
import plotly.express as px
from dashboard.utils import fetch_json
from ui.components import (
    kpi_card, section_header, enterprise_table, recommendation_block,
    empty_state, status_badge, render_page_header,
)
from ui.components.insight_ribbon import render_insight_ribbon
from ui.components.exports import export_row
from ui.theme import get_plotly_template, COLORS, FONTS, CATEGORICAL_PALETTE
from ui.utilities import spacer

MODULE = "security"
HIGH_RISK_THRESHOLD = 0.85


def _compute_security_insights(plant_id: int) -> list[str]:
    insights = []
    df_prod = fetch_json(f"/shift/productivity/{plant_id}")
    if not df_prod.empty and "availability_pct" in df_prod:
        low = df_prod[df_prod["availability_pct"] < 80]
        if not low.empty:
            insights.append(f"Production: Shift {low.iloc[0]['shift']} shows reduced availability — cross-check for security-linked stoppages.")
    return insights


def render(plant_id: int):
    render_insight_ribbon(_compute_security_insights(plant_id))

    df_risk = fetch_json("/security/asset-risk")
    if not df_risk.empty:
        df_risk["asset_label"] = (
            "P" + df_risk["plant_id"].astype(str)
            + "-L" + df_risk["line_id"].astype(str)
            + "-M" + df_risk["machine_id"].astype(str)
        )
    df_corr = fetch_json(f"/security/cyber-oee-correlation/{plant_id}")
    df_inc = fetch_json(f"/security/incident-timeline/{plant_id}")

    high_risk = int((df_risk["cyber_risk_score"] >= HIGH_RISK_THRESHOLD).sum()) if not df_risk.empty else 0
    total_assets = len(df_risk) if not df_risk.empty else 0
    avg_risk = float(df_risk["cyber_risk_score"].mean()) if not df_risk.empty else 0.0

    render_page_header(
    f"Security Center — Plant {plant_id}",
    subtitle=f"{total_assets} assets monitored · {high_risk} flagged high-risk (score ≥ {HIGH_RISK_THRESHOLD}).",
    eyebrow="OT Security & Risk Analytics",
    module=MODULE,
)
    spacer(20)

    k1, k2, k3, k4, k5 = st.columns(5, gap="medium")
    with k1:
        kpi_card("Connected Assets", total_assets, module=MODULE, decimals=0, key="s_assets", accent=CATEGORICAL_PALETTE[0])
    with k2:
        kpi_card("High-Risk Assets", high_risk, status="critical" if high_risk > 0 else "good", decimals=0, key="s_highrisk")
    with k3:
        incidents = len(df_inc) if not df_inc.empty else 0
        kpi_card("Logged Incidents", incidents, status="warning" if incidents > 0 else "good", decimals=0, key="s_incidents")
    with k4:
        kpi_card("Avg Risk Score", avg_risk, status="critical" if avg_risk >= 0.7 else "warning" if avg_risk >= 0.4 else "good",
                 decimals=2, key="s_avgrisk", accent=CATEGORICAL_PALETTE[2])
    with k5:
        avail_corr = float(df_corr["availability_pct"].mean()) if not df_corr.empty else 0.0
        kpi_card("Avg Availability (Correlated Lines)", avail_corr, suffix="%", status="good" if avail_corr >= 85 else "warning", key="s_avail")

    spacer(32)

    col_risk, col_corr = st.columns([1.4, 1], gap="medium")
    with col_risk:
        section_header("OT Asset Cyber Risk Scores", "Top 20 machines", module=MODULE)
        if not df_risk.empty:
            fig = px.bar(df_risk, x="asset_label", y="cyber_risk_score", color="cyber_risk_score",
                                  color_continuous_scale=["#8A2F35", COLORS["warning"], COLORS["critical"]])
            fig.update_layout(**get_plotly_template(height=340))
            st.plotly_chart(fig, use_container_width=True)
            status_badge(f"{high_risk} high-risk assets flagged" if high_risk else "No high-risk assets",
                        level="critical" if high_risk else "good", pulse=high_risk > 0)
        else:
            empty_state("No asset risk records available for the selected filters.")

    with col_corr:
        section_header(f"Cyber-OEE Correlation — Plant {plant_id}", module=MODULE)
        if not df_corr.empty:
            fig2 = px.scatter(df_corr, x="security_events", y="availability_pct", color="line_id",
                             trendline="ols", color_discrete_sequence=CATEGORICAL_PALETTE)
            fig2.update_layout(**get_plotly_template(height=340, legend_title_text="Line"))
            st.plotly_chart(fig2, use_container_width=True)
        else:
            empty_state("No correlation data available for the selected filters.")

    spacer(24)

    section_header(f"Incident Timeline — Plant {plant_id}", module=MODULE)
    if not df_inc.empty:
        enterprise_table(df_inc, title="", subtitle="")
        if "severity" in df_inc.columns:
            spacer(16)
            fig3 = px.pie(df_inc, names="severity", hole=0.55, color_discrete_sequence=CATEGORICAL_PALETTE)
            fig3.update_layout(**get_plotly_template(height=280))
            st.plotly_chart(fig3, use_container_width=True)
    else:
        empty_state("No security incidents recorded for the selected filters.")

    spacer(32)
    st.divider()
    section_header("Shift Analytics", "Production-floor shift performance", module="production")
    spacer(8)

    df_prod = fetch_json(f"/shift/productivity/{plant_id}")
    df_ot = fetch_json(f"/shift/overtime-correlation/{plant_id}")

    if not df_prod.empty:
        col_fpy, col_avail = st.columns(2, gap="medium")
        with col_fpy:
            section_header(f"Shift Productivity — Plant {plant_id}", "FPY %", module="production")
            fig4 = px.bar(df_prod, x="shift", y="fpy_pct", color="line_id", barmode="group",
                        color_discrete_sequence=CATEGORICAL_PALETTE)
            fig4.update_layout(**get_plotly_template(height=300, legend_title_text="Line"))
            st.plotly_chart(fig4, use_container_width=True)
        with col_avail:
            section_header(f"Shift Availability — Plant {plant_id}", module="production")
            fig5 = px.bar(df_prod, x="shift", y="availability_pct", color="line_id", barmode="group",
                        color_discrete_sequence=CATEGORICAL_PALETTE)
            fig5.update_layout(**get_plotly_template(height=300, legend_title_text="Line"))
            st.plotly_chart(fig5, use_container_width=True)
    else:
        empty_state("No shift productivity records available for the selected filters.")

    spacer(24)
    section_header(f"Weekly Output Trend by Shift — Plant {plant_id}", module="production")
    if not df_ot.empty:
        fig6 = px.line(df_ot, x="week", y="weekly_output", color="shift", color_discrete_sequence=CATEGORICAL_PALETTE)
        fig6.update_layout(**get_plotly_template(height=300, legend_title_text="Shift"))
        st.plotly_chart(fig6, use_container_width=True)
    else:
        empty_state("No overtime correlation records available for the selected filters.")

    spacer(32)
    if not df_risk.empty:
        export_row(df_risk, filename_base="ot_asset_risk", key_prefix="security_export")
        spacer(24)

    section_header("AI Recommendations", module="ai")
    if not df_risk.empty and high_risk > 0:
        top_asset = df_risk.sort_values("cyber_risk_score", ascending=False).iloc[0]
        recommendation_block(
            f"Prioritize firmware/network review for {top_asset['asset_label']} ({top_asset['asset_type']}).",
            reason=f"Highest cyber risk score on record ({top_asset['cyber_risk_score']:.2f}), "
                   f"{top_asset['network_zone']} zone, firmware {top_asset['firmware_age_months']} months old.",
            action="Schedule OT network segmentation review before next maintenance window.",
        )
    else:
        empty_state("No AI recommendations available for the current selection.")