"""
Homepage — Executive Command Center.

Fixes vs. previous version:
  - font-family:'Space Grotesk',sans-serif was hardcoded in the hero block
    instead of FONTS['heading'] — same scattering pattern fixed in
    ai_components.py/animations.py/kpi.py.
  - total_copq called fetch_json(f"/quality/copq/{pid}") TWICE per plant
    (once in the empty-check, once for .sum()) — 10 calls instead of 5.
    Only "worked" because fetch_json is cached, which hid the waste
    rather than avoiding it. Fetches once per plant now.
  - The "Recent Reports" table hardcoded every report's Module column to
    "Quality" regardless of what the report actually is — harmless today
    since only quality reports exist yet, but silently wrong the moment
    any other report type (Energy, Security, Supply Chain — all planned
    per the project spec) gets generated. Changed to a neutral label
    rather than a specific claim the code can't actually verify.
  - Cross-file inconsistency: the "high-risk asset" threshold used here
    (cyber_risk_score >= 0.85, matching app.py) differs from the same
    concept in quality_view.py's insight ribbon (>= 0.7) — see that
    file's fix note below. Both now use 0.85.
"""
import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dashboard.utils import fetch_json
from ui.components.cards import (
    analytics_card_header, analytics_card_footer,
    alert_card, info_card,
)
from ui.components.kpi import kpi_card
from ui.components.ai_components import recommendation_block
from ui.components.empty_states import empty_state
from ui.components.section_headers import section_header
from ui.data_states import render_backend_not_connected
from ui.theme import get_plotly_template, COLORS, FONTS, CATEGORICAL_PALETTE
from ui.utilities import spacer
from ui.motion import animate_once, track_kpi_delta_highlight
from ui.components.activity_timeline import render_activity_timeline

REPORTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "reports", "output"
)


def _build_summary_lines(fleet_oee: float, fleet_oee_delta: float,
                          active_alerts: int) -> list[str]:
    lines = []
    if fleet_oee > 0:
        trend_word = "increased" if fleet_oee_delta >= 0 else "decreased"
        lines.append(
            f"Overall OEE {trend_word} by {abs(fleet_oee_delta):.1f}% this week, "
            f"now at {fleet_oee:.1f}%."
        )
    else:
        lines.append("OEE data is not yet available for the current period.")

    if active_alerts > 0:
        lines.append(
            f"{active_alerts} high-risk OT asset{'s' if active_alerts != 1 else ''} "
            f"flagged — review via Security Center."
        )
    else:
        lines.append("No critical security alerts at this time.")
    return lines


def render_dashboard_overview(fleet_oee: float, fleet_oee_delta: float,
                               total_production: int, active_alerts: int,
                               plant_ranking: pd.DataFrame, df_rank: pd.DataFrame,
                               ai_recommendation: str = ""):

    # ============ HERO ============
    hero_anim = animate_once("home_hero", "oi-anim-fade-up oi-stagger-1")
    summary_lines = _build_summary_lines(fleet_oee, fleet_oee_delta, active_alerts)
    summary_html = "".join(
        f'<div style="font-size:13.5px; margin-top:6px;">• {line}</div>'
        for line in summary_lines
    )
    if ai_recommendation:
        ai_line = (
            f'<div style="font-size:13.5px; margin-top:10px; color:{COLORS["ai"]};">'
            f'Minerva recommends: {ai_recommendation}</div>'
        )
    else:
        ai_line = ""

    if active_alerts == 0:
        fleet_badge = '<span class="oi-badge healthy">Fleet Status: Healthy</span>'
    elif active_alerts <= 5:
        fleet_badge = '<span class="oi-badge warning">Fleet Status: Attention Required</span>'
    else:
        fleet_badge = '<span class="oi-badge critical">Fleet Status: Review Required</span>'

    html = (
        f'<div class="oi-hero-card {hero_anim}" style="padding:20px 26px; min-height:0; '
        f'border-left:3px solid {COLORS["brand_alt"]};">'
        f'<div style="display:flex; gap:40px; align-items:flex-start; flex-wrap:wrap;">'
        f'<div style="flex:1; min-width:220px;">'
        f'<div style="font-family:{FONTS["heading"]}; font-size:32px; font-weight:700; '
        f'color:{COLORS["text"]};">Operations Overview</div>'
        f'<div style="font-size:13.5px; color:{COLORS["text_secondary"]}; margin-top:6px;">'
        f'Enterprise Manufacturing Intelligence Platform</div>'
        f'<div style="margin-top:16px;">{fleet_badge}</div>'
        f'</div>'
        f'<div style="flex:1.4; min-width:260px;">'
        f'<div style="font-size:12px; color:{COLORS["text_secondary"]}; text-transform:uppercase; '
        f'letter-spacing:0.05em; margin-bottom:4px;">Today\'s Operations Summary</div>'
        f'{summary_html}{ai_line}'
        f'</div></div></div>'
    )
    st.markdown(html, unsafe_allow_html=True)

    spacer(24)

    # ============ GLOBAL KPI ROW ============
    active_plant = st.session_state.get("global_plant", 1)   # bug 10 fix on this page
    total_copq = 0.0
    for pid in [1, 2, 3, 4, 5]:
        df_pid_copq = fetch_json(f"/quality/copq/{pid}")
        if not df_pid_copq.empty:
            total_copq += float(df_pid_copq["total_copq_inr"].sum())

    df_fpy = fetch_json("/quality/fpy-by-sku")
    avg_fpy = float(df_fpy["fpy_pct"].mean()) if not df_fpy.empty else 0.0

    # NOTE: no more markdown div-wrapping around st.columns — that pattern
    # doesn't nest (each st.markdown/native widget is its own DOM block in
    # Streamlit) and was the cause of both the stray "</div>" text and the
    # oversized gap below this section (bugs #1 and #4).
    c1, c2, c3, c4, c5 = st.columns(5, gap="medium")
    with c1:
        oee_status = ("good" if fleet_oee >= 85 else
                       "warning" if fleet_oee >= 70 else "critical")
        oee_changed = track_kpi_delta_highlight("home_oee", fleet_oee)
        kpi_card("Overall OEE", fleet_oee, delta=fleet_oee_delta,
                  suffix="%", status=oee_status,
                  key="fleet_oee", highlight=oee_changed)
    with c2:
        prod_changed = track_kpi_delta_highlight("home_prod", float(total_production))
        kpi_card("Production Output", float(total_production),
                  suffix=" units", module="oee", decimals=0,
                  key="kpi_prod_home", highlight=prod_changed)
    with c3:
        fpy_changed = track_kpi_delta_highlight("home_fpy", avg_fpy)
        kpi_card("Avg FPY", avg_fpy, suffix="%",
                  status="good" if avg_fpy >= 95 else "warning",
                  decimals=1, key="kpi_fpy_home", highlight=fpy_changed, accent=CATEGORICAL_PALETTE[7])
    with c4:
        copq_changed = track_kpi_delta_highlight("home_copq", total_copq)
        kpi_card("Total COPQ", total_copq, prefix="₹",
                  module="quality", decimals=0,
                  key="kpi_copq_home", highlight=copq_changed, accent=CATEGORICAL_PALETTE[2])
    with c5:
        alert_status = "critical" if active_alerts > 0 else "good"
        alerts_changed = track_kpi_delta_highlight("home_alerts", float(active_alerts))
        kpi_card("Active Alerts", float(active_alerts),
                  status=alert_status, decimals=0,
                  key="kpi_alerts_home", highlight=alerts_changed)

    spacer(24)

    # ============ PRIMARY ANALYTICS ============
    col_prod, col_health = st.columns([2.2, 1], gap="medium")
    chart_anim = animate_once("home_charts", "oi-anim-fade-up oi-stagger-3")
    st.markdown(f'<div class="{chart_anim}">', unsafe_allow_html=True)
    col_prod, col_health = st.columns([2.2, 1], gap="medium")

    with col_prod:
        analytics_card_header(
            "Production Performance",
            "Fleet-wide weekly OEE trend — all plants",
            module="oee"
        )
        if not df_rank.empty:
            fig = px.line(
                df_rank, x="week", y="avg_oee", color="plant_id",
                markers=True,
                color_discrete_sequence=CATEGORICAL_PALETTE
            )
            fig.update_layout(**get_plotly_template(height=320, legend_title_text="Plant"))
            st.plotly_chart(fig, use_container_width=True)
            watch_plant = (int(plant_ranking["plant_id"].iloc[-1])
                           if not plant_ranking.empty else None)
            summary = (
                f"Plant {watch_plant} ranks lowest this week — "
                f"recommend drill-down via Production Intelligence."
            ) if watch_plant else None
        else:
            empty_state("No production records available for the selected filters.")
            summary = None
        analytics_card_footer(summary)

    with col_health:
        section_header("Plant Health", "Connected systems status", module="brand")
        info_card("System Connectivity", [
            ("API", "● Online"),
            ("Database", "● Online"),
            ("Minerva AI", "● Active"),
        ])
        spacer(8)

        # Replaces the old "Machine-level status telemetry — Not Connected"
        # placeholder. There is no machine-level telemetry endpoint in this
        # project's scope (OpsIntel is BI-on-historical-data, never "live"),
        # so that box was permanently unfixable without fabricating data.
        # This instead reports something REAL, derived from df_rank/
        # plant_ranking (already fetched above for the trend chart) —
        # how many of the 5 configured plants actually reported data this
        # period, and which ones (if any) didn't.
        expected_plants = {1, 2, 3, 4, 5}
        reporting_plants = set(df_rank["plant_id"].unique()) if not df_rank.empty else set()
        missing_plants = expected_plants - reporting_plants

        if not df_rank.empty and not missing_plants:
            data_status_html = (
                f'<div class="oi-info-card">'
                f'<div class="oi-card-title" style="font-size:14px; margin-bottom:8px;">Data Coverage</div>'
                f'<div style="display:flex; justify-content:space-between; padding:4px 0;">'
                f'<span style="color:{COLORS["text_secondary"]};">Plants reporting this period</span>'
                f'<span style="color:{COLORS["success"]};">● {len(reporting_plants)} / 5</span>'
                f'</div></div>'
            )
        elif not df_rank.empty and missing_plants:
            missing_list = ", ".join(f"Plant {p}" for p in sorted(missing_plants))
            data_status_html = (
                f'<div class="oi-info-card">'
                f'<div class="oi-card-title" style="font-size:14px; margin-bottom:8px;">Data Coverage</div>'
                f'<div style="display:flex; justify-content:space-between; padding:4px 0;">'
                f'<span style="color:{COLORS["text_secondary"]};">Plants reporting this period</span>'
                f'<span style="color:{COLORS["warning"]};">● {len(reporting_plants)} / 5</span>'
                f'</div>'
                f'<div class="oi-caption" style="margin-top:4px;">Missing: {missing_list}</div>'
                f'</div>'
            )
        else:
            data_status_html = None

        if data_status_html:
            st.markdown(data_status_html, unsafe_allow_html=True)
        else:
            render_backend_not_connected("Weekly OEE ranking data")
    spacer(32)

    # ============ OPERATIONAL OVERVIEW — Quality + Energy ============
    col_quality, col_energy = st.columns(2, gap="medium")

    with col_quality:
        analytics_card_header(
            "Quality Intelligence",
            "First-pass yield across all SKUs",
            module="quality"
        )
        if not df_fpy.empty:
            fig_q = px.bar(
                df_fpy, x="sku", y="fpy_pct", color="fpy_pct",
                color_continuous_scale=[
                    COLORS["critical"], COLORS["warning"], COLORS["good"]
                ]
            )
            fig_q.update_layout(**get_plotly_template(
                height=280,
                xaxis=dict(
                    tickangle=45,
                    gridcolor="rgba(255,255,255,0.10)",
                    zeroline=False
                )
            ))
            st.plotly_chart(fig_q, use_container_width=True)
            analytics_card_footer(
                f"Fleet-wide Total COPQ this period: ₹{total_copq:,.0f}"
            )
        else:
            empty_state("No quality records available for the selected filters.")
            analytics_card_footer(None)

    with col_energy:
        analytics_card_header(
            "Energy Intelligence",
            "OEE per kWh — Plant 1 (default view)",
            module="energy"
        )
        df_kwh = fetch_json("/energy/oee-per-kwh/1")
        if not df_kwh.empty:
            fig_e = px.line(
                df_kwh, x="date", y="oee_per_kwh", color="line_id",
                color_discrete_sequence=CATEGORICAL_PALETTE
            )
            fig_e.update_layout(**get_plotly_template(
                height=280, legend_title_text="Line"
            ))
            st.plotly_chart(fig_e, use_container_width=True)
            analytics_card_footer(
                "See Energy & Supply Chain for carbon and supplier detail."
            )
        else:
            empty_state("No energy records available for the selected filters.")
            analytics_card_footer(None)

    spacer(32)

    # ============ AI + ALERTS + TIMELINE + REPORTS ============
    alert_anim = animate_once("home_bottom_block", "oi-anim-fade-up oi-stagger-4")
    st.markdown(f'<div class="{alert_anim}">', unsafe_allow_html=True)
    col_left, col_right = st.columns([1.4, 1], gap="medium")

    with col_left:
        section_header("Minerva AI — Today's Recommendation", module="ai")
        if ai_recommendation:
            recommendation_block(ai_recommendation)
            spacer(10)
            if st.button("Open Minerva AI →",
                         key="home_open_plantgpt", type="primary"):
                st.session_state.oi_active_page = "plantgpt"
                st.rerun()
        else:
            empty_state(
                "No AI recommendations generated for the current selection.",
                suggestion="Minerva AI will surface insights as more data is collected."
            )

        spacer(24)

        section_header("Activity Timeline", module="brand")
        df_risk_timeline = fetch_json("/security/asset-risk")
        render_activity_timeline(REPORTS_DIR, df_risk_timeline)

        spacer(24)

        section_header("Recent Reports", module="brand")
        if os.path.isdir(REPORTS_DIR):
            files = [f for f in os.listdir(REPORTS_DIR) if f.endswith(".pdf")]
            if files:
                # "Module" was hardcoded to "Quality" for every file regardless
                # of actual type — accurate only because no other report type
                # exists yet. Left neutral now so it isn't a false claim once
                # Energy/Security/Supply Chain reports (all planned) exist.
                rows = [
                    {"Report": f, "Module": "Report", "Status": "Generated"}
                    for f in sorted(files)
                ]
                st.dataframe(
                    pd.DataFrame(rows),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                empty_state("No reports have been generated yet.")
        else:
            render_backend_not_connected("Reports directory")

    with col_right:
        section_header("Critical Alerts", module="brand")
        df_risk = fetch_json("/security/asset-risk")
        high_risk = (
            df_risk[df_risk["cyber_risk_score"] >= 0.85]
            .sort_values("cyber_risk_score", ascending=False)
            .head(5)
            if not df_risk.empty else pd.DataFrame()
        )
        if not high_risk.empty:
            for _, row in high_risk.iterrows():
                alert_card(
                    "critical",
                    f"Plant {row['plant_id']} · Line {row['line_id']} · Machine {row['machine_id']} — high cyber risk",
                    "Today",
                    asset=f"Score {row['cyber_risk_score']:.2f}",
                    description=f"{row['asset_type']} · {row['network_zone']} zone. Review via Security Center."
                )
        else:
            empty_state(
                "Plant operating normally. No active alerts.",
                suggestion=""
            )

        st.markdown('</div>', unsafe_allow_html=True)

        spacer(24)