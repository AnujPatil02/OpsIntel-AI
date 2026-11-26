import streamlit as st
from ui.page_layout import apply_page_config, inject_global_css
from ui.sidebar import render_sidebar
from ui.topbar import render_topbar, render_breadcrumb_row, render_context_strip, render_status_footer
from ui.home_ui import render_dashboard_overview
from dashboard.utils import fetch_json
from dashboard.views import (
    oee_view, quality_view, energy_supply_view,
    security_shift_view, plantgpt_view, reports_view, bi_center_view
) 

apply_page_config("OpsIntel AI", page_icon="assets/logo.png")
inject_global_css()

active_page = render_sidebar(default="dashboard")

if st.session_state.get("_last_active_page") != active_page:
    st.session_state["global_plant"] = 1
    st.session_state["_last_active_page"] = active_page

def _compute_fleet_oee(df_rank):
    if df_rank.empty:
        return 0.0, 0.0, df_rank
    weeks_sorted = sorted(df_rank["week"].unique())
    latest_rows = df_rank[df_rank["week"] == weeks_sorted[-1]]
    fleet_oee = float(latest_rows["avg_oee"].mean())
    fleet_delta = 0.0
    if len(weeks_sorted) > 1:
        prev_rows = df_rank[df_rank["week"] == weeks_sorted[-2]]
        if not prev_rows.empty:
            fleet_delta = fleet_oee - float(prev_rows["avg_oee"].mean())
    ranking = latest_rows.sort_values("avg_oee", ascending=False).reset_index(drop=True)
    return fleet_oee, fleet_delta, ranking


df_rank = fetch_json("/oee/weekly-ranking")
fleet_oee, fleet_delta, plant_ranking = _compute_fleet_oee(df_rank)

df_risk = fetch_json("/security/asset-risk")
active_alerts = int((df_risk["cyber_risk_score"] >= 0.85).sum()) if not df_risk.empty else 0
total_production = 0
for pid in [1, 2, 3, 4, 5]:
    df_summary = fetch_json(f"/oee/plant-summary/{pid}")
    if not df_summary.empty and "total_output" in df_summary.columns:
        total_production += int(df_summary["total_output"].iloc[-1])

# Topbar now receives real data — fills the previously empty center zone
render_topbar(fleet_oee=fleet_oee, active_alerts=active_alerts,
               total_production=total_production)

BREADCRUMBS = {
    "dashboard": ["Overview", "Command Center"],
    "oee":       ["Operations", "Production Intelligence"],
    "quality":   ["Quality", "COPQ"],
    "energy":    ["Energy", "Energy & Supply Chain"],
    "security":  ["Security", "Risk Center"],
    "plantgpt":  ["Artificial Intelligence", "Minerva AI"],
    "reports":   ["Administration", "Report Center"],
    "bi_center": ["Business Intelligence", "Power BI & Tableau"],
}
render_breadcrumb_row(BREADCRUMBS[active_page])
plant_id = render_context_strip(default_plant=1)

if active_page == "dashboard":
    render_dashboard_overview(
        fleet_oee=fleet_oee, fleet_oee_delta=fleet_delta,
        total_production=total_production, active_alerts=active_alerts,
        plant_ranking=plant_ranking, df_rank=df_rank,
        ai_recommendation="Review Line 2 changeover times — SMED opportunity flagged.",
    )
elif active_page == "oee":
    oee_view.render(plant_id)
elif active_page == "quality":
    quality_view.render(plant_id)
elif active_page == "energy":
    energy_supply_view.render(plant_id)
elif active_page == "security":
    security_shift_view.render(plant_id)
elif active_page == "plantgpt":
    plantgpt_view.render(plant_id)
elif active_page == "reports":
    reports_view.render(plant_id)
elif active_page == "bi_center":
    bi_center_view.render(plant_id)
render_status_footer()