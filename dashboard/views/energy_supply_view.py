"""
Module 4+5 — Energy Intelligence + Supply Chain Intelligence.

Fixes vs. previous version:
  - CRASH FIX: a stray orphaned line `f"OEE per kWh — Plant {active_plant}",`
    (leftover from an unrelated edit) sat as a bare expression at the top
    of render(), and df_kwh was referenced several lines later without
    ever being fetched — this raised NameError on every load. Removed the
    stray line; added the missing fetch.
  - Peak Shift now renders through kpi_card(text_value=...) instead of a
    hand-rolled st.markdown div, so it renders inside the same fixed-
    height iframe as every other KPI card and can no longer be taller
    than its neighbors (bug #6's actual cause: a plain markdown div
    doesn't get the same hard height clamp an iframe does).
  - Replaced the tall custom hero with the shared render_page_header() —
    the giant duplicate OEE-per-kWh number is gone since the KPI row
    two rows down already shows it.
"""
import streamlit as st
import plotly.express as px
from dashboard.utils import fetch_json
from ui.components import (
    kpi_card, section_header, enterprise_table, recommendation_block,
    empty_state, render_page_header,
)
from ui.components.filters import plant_synced_note
from ui.components.insight_ribbon import render_insight_ribbon
from ui.components.exports import export_row
from ui.theme import get_plotly_template, MODULE_COLORS, COLORS, FONTS, CATEGORICAL_PALETTE
from ui.utilities import spacer

ENERGY_MODULE = "energy"
SUPPLY_MODULE = "supply"


def _compute_energy_insights(plant_id: int) -> list[str]:
    insights = []
    df_shift = fetch_json(f"/energy/energy-by-shift/{plant_id}")
    if not df_shift.empty:
        top = df_shift.sort_values("est_kwh", ascending=False).iloc[0]
        total = float(df_shift["est_kwh"].sum())
        if total > 0:
            pct = float(top["est_kwh"] / total * 100)
            insights.append(f"Shift {top['shift']} accounts for {pct:.0f}% of today's energy consumption.")
    return insights


def render(plant_id: int):
    # NOTE: plant_synced_note(plant_id) intentionally NOT called here per
    # the "remove the Showing data for Plant X line" request (bug #5).
    # If your filters.py version does something else useful besides that
    # line, send me the file and I'll merge rather than drop it outright.
    render_insight_ribbon(_compute_energy_insights(plant_id))

    df_kwh = fetch_json(f"/energy/oee-per-kwh/{plant_id}")
    df_shift = fetch_json(f"/energy/energy-by-shift/{plant_id}")
    df_carbon = fetch_json(f"/energy/carbon-per-unit/{plant_id}")

    total_kwh = float(df_shift["est_kwh"].sum()) if not df_shift.empty else 0.0
    total_co2 = float(df_carbon["co2_kg"].sum()) if not df_carbon.empty else 0.0
    avg_oee_per_kwh = float(df_kwh["oee_per_kwh"].mean()) if not df_kwh.empty else 0.0

    render_page_header(
    f"Energy & Supply Chain — Plant {plant_id}",
    subtitle=f"{total_kwh:,.0f} kWh consumed, producing {total_co2:,.0f} kg CO2 (Scope 2) this period.",
    eyebrow="Energy & Supply Intelligence",
    module=ENERGY_MODULE,
)
    spacer(20)

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        kpi_card("Total Energy", total_kwh, suffix=" kWh", module=ENERGY_MODULE, decimals=0, key="e_total", accent=CATEGORICAL_PALETTE[6])
    with k2:
        kpi_card("OEE per kWh", avg_oee_per_kwh,
                  status="good" if avg_oee_per_kwh >= 1 else "warning", decimals=2, key="e_oee_kwh", accent=CATEGORICAL_PALETTE[1])
    with k3:
        kpi_card("Carbon", total_co2, suffix=" kg CO2", module=ENERGY_MODULE, decimals=0, key="e_carbon", accent=CATEGORICAL_PALETTE[2])
    with k4:
        peak_shift = (df_shift.sort_values("est_kwh", ascending=False).iloc[0]["shift"]
                      if not df_shift.empty else "—")
        kpi_card("Peak Shift", text_value=str(peak_shift), module=ENERGY_MODULE, key="e_peak_shift")

    spacer(32)

    col_trend, col_shift_chart = st.columns([1.4, 1], gap="medium")
    with col_trend:
        section_header(f"OEE per kWh Trend — Plant {plant_id}", module=ENERGY_MODULE)
        if not df_kwh.empty:
            fig = px.line(df_kwh, x="date", y="oee_per_kwh", color="line_id",
                         color_discrete_sequence=CATEGORICAL_PALETTE)
            fig.update_layout(**get_plotly_template(height=340, legend_title_text="Line"))
            st.plotly_chart(fig, use_container_width=True)
        else:
            empty_state("No energy records available for the selected filters.")

    with col_shift_chart:
        section_header("Energy by Shift", module=ENERGY_MODULE)
        if not df_shift.empty:
            fig2 = px.bar(df_shift, x="shift", y="est_kwh", color="shift",
                         color_discrete_sequence=CATEGORICAL_PALETTE)
            fig2.update_layout(**get_plotly_template(height=340, showlegend=False))
            st.plotly_chart(fig2, use_container_width=True)
        else:
            empty_state("No shift energy records available for the selected filters.")

    spacer(24)

    col_carbon, col_dist = st.columns(2, gap="medium")
    with col_carbon:
        section_header(f"Carbon Emissions Trend — Plant {plant_id}", "Scope 2", module=ENERGY_MODULE)
        if not df_carbon.empty:
            fig3 = px.line(df_carbon, x="month", y="co2_per_unit",
                           color_discrete_sequence=[MODULE_COLORS[ENERGY_MODULE]])
            fig3.update_layout(**get_plotly_template(height=300))
            st.plotly_chart(fig3, use_container_width=True)
        else:
            empty_state("No carbon records available for the selected filters.")

    with col_dist:
        section_header("Energy Distribution by Shift", module=ENERGY_MODULE)
        if not df_shift.empty:
            fig4 = px.pie(df_shift, names="shift", values="est_kwh", hole=0.55,
                         color_discrete_sequence=CATEGORICAL_PALETTE)
            fig4.update_layout(**get_plotly_template(height=300))
            st.plotly_chart(fig4, use_container_width=True)
        else:
            empty_state("No shift energy records available for the selected filters.")

    spacer(32)
    st.divider()
    section_header("Supply Chain Intelligence", "Inventory, suppliers, and OEE loss linkage", module=SUPPLY_MODULE)
    spacer(8)

    df_risk = fetch_json("/supply-chain/material-risk")
    df_sup = fetch_json("/supply-chain/supplier-scorecard")
    df_loss = fetch_json(f"/supply-chain/oee-loss-from-supply/{plant_id}")

    sk1, sk2, sk3 = st.columns(3, gap="medium")
    with sk1:
        high_risk_skus = int((df_risk["risk_level"] == "High").sum()) if not df_risk.empty else 0
        kpi_card("High-Risk SKUs", high_risk_skus,
                  status="critical" if high_risk_skus > 0 else "good", decimals=0, key="sc_risk")
    with sk2:
        kpi_card("Suppliers Tracked", len(df_sup) if not df_sup.empty else 0,
                  module=SUPPLY_MODULE, decimals=0, key="sc_suppliers")
    with sk3:
        total_loss_events = len(df_loss) if not df_loss.empty else 0
        kpi_card("Supply-Linked OEE Loss Events", total_loss_events,
                  status="warning" if total_loss_events > 0 else "good", decimals=0, key="sc_loss", accent=CATEGORICAL_PALETTE[0])

    spacer(24)

    col_risk, col_sup = st.columns([1.4, 1], gap="medium")
    with col_risk:
        section_header("Material Stock-Out Risk by SKU", module=SUPPLY_MODULE)
        if not df_risk.empty:
            fig5 = px.bar(df_risk.head(15), x="sku", y="total_shortage_downtime", color="risk_level",
                        color_discrete_map={"High": COLORS["critical"], "Medium": COLORS["warning"], "Low": COLORS["good"]})
            fig5.update_layout(**get_plotly_template(height=340))
            st.plotly_chart(fig5, use_container_width=True)
        else:
            empty_state("No material risk records available for the selected filters.")

    with col_sup:
        section_header("Top Suppliers (OTD)", module=SUPPLY_MODULE)
        otd_col = next((c for c in df_sup.columns if "otd" in c.lower()), None) if not df_sup.empty else None
        supplier_col = next((c for c in df_sup.columns if "supplier" in c.lower()), df_sup.columns[0] if not df_sup.empty else None)
        if otd_col:
            top_sup = df_sup.sort_values(otd_col, ascending=True).head(10)
            fig6 = px.bar(top_sup, x=otd_col, y=supplier_col, orientation="h",
                        color_discrete_sequence=[MODULE_COLORS[SUPPLY_MODULE]])
            fig6.update_layout(**get_plotly_template(height=340, yaxis=dict(title="Supplier")))
            st.plotly_chart(fig6, use_container_width=True)
        else:
            empty_state("No supplier scorecard records available for the selected filters.")
    spacer(32)

    enterprise_table(df_sup, title="Supplier OTD Scorecard", subtitle="SKU-level proxy", module=SUPPLY_MODULE)
    if not df_sup.empty:
        spacer(8)
        export_row(df_sup, filename_base="supplier_scorecard", key_prefix="supplier_export")

    spacer(24)
    enterprise_table(df_loss, title=f"OEE Availability Loss from Supply Chain — Plant {plant_id}", module=SUPPLY_MODULE)

    spacer(32)

    section_header("AI Recommendations", module="ai")
    if not df_risk.empty and (df_risk["risk_level"] == "High").any():
        top_risk_sku = df_risk[df_risk["risk_level"] == "High"].iloc[0]["sku"]
        recommendation_block(
            f"Expedite replenishment for SKU '{top_risk_sku}' — high stock-out risk.",
            reason="This material shows the highest shortage-driven downtime risk this period.",
            action="Coordinate with procurement to confirm supplier lead time before next production run.",
        )
    else:
        empty_state("No AI recommendations available for the current selection.")