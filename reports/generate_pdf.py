"""
Generates weekly executive PDF reports using ReportLab.
Run: python reports/generate_pdf.py
Output: reports/output/weekly_plant_report.pdf

Fix: Sections 2 (Downtime Pareto), 3 (COPQ), and 4 (Material Risk) had no
fallback when fetch() returned an error or an empty list — only Section 1
(OEE ranking) had one. A failed/empty API call in those three sections
left a bare heading with no table and no explanation, which reads as a
broken/unfinished PDF rather than an honestly-reported "unavailable."
"""

import sys
import io
from pathlib import Path
import pandas as pd
import requests
from datetime import datetime
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

sys.path.append(str(Path(__file__).resolve().parent.parent))

API_BASE = "http://localhost:8000"
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

def fetch(endpoint: str) -> list:
    try:
        r = requests.get(f"{API_BASE}{endpoint}", timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return [{"error": str(e)}]


def _table_style():
    return TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#16213e")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.whitesmoke, colors.white]),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("FONTSIZE", (0,0), (-1,-1), 9),
    ])


def build_weekly_report(plant_id: int = 1):
    output_path = OUTPUT_DIR / f"weekly_plant{plant_id}_report.pdf"
    doc = SimpleDocTemplate(str(output_path), pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", fontSize=18, spaceAfter=12,
                                  textColor=colors.HexColor("#1a1a2e"), fontName="Helvetica-Bold")
    h2_style = ParagraphStyle("h2", fontSize=13, spaceAfter=8, spaceBefore=12,
                               textColor=colors.HexColor("#16213e"), fontName="Helvetica-Bold")
    body_style = styles["BodyText"]

    elements = []

    elements.append(Paragraph("OpsIntel AI — Weekly Plant Performance Report", title_style))
    elements.append(Paragraph(f"Plant {plant_id} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", body_style))
    elements.append(Spacer(1, 0.5*cm))

    # --- OEE Section ---
    elements.append(Paragraph("1. OEE Weekly Ranking", h2_style))
    oee_data = fetch("/oee/weekly-ranking")
    if oee_data and "error" not in oee_data[0]:
        table_data = [["Week", "Plant", "Avg OEE %", "Rank"]]
        for row in oee_data[:15]:
            week = str(row.get("week", ""))[:10]
            table_data.append([week, row.get("plant_id"), row.get("avg_oee"), row.get("oee_rank")])
        t = Table(table_data, colWidths=[4*cm, 3*cm, 3*cm, 3*cm])
        t.setStyle(_table_style())
        elements.append(t)
    else:
        elements.append(Paragraph("OEE data unavailable.", body_style))
    elements.append(Spacer(1, 0.4*cm))

    # --- Downtime Pareto ---
    elements.append(Paragraph("2. Top Downtime Reasons", h2_style))
    pareto = fetch(f"/oee/downtime-pareto/{plant_id}")
    if pareto and "error" not in pareto[0]:
        table_data = [["Downtime Reason", "Total Minutes"]]
        for row in pareto:
            table_data.append([row.get("downtime_reason"), round(row.get("total_downtime", 0), 1)])
        t = Table(table_data, colWidths=[9*cm, 5*cm])
        t.setStyle(_table_style())
        elements.append(t)
    else:
        elements.append(Paragraph("Downtime data unavailable.", body_style))
    elements.append(Spacer(1, 0.4*cm))

    # --- COPQ ---
    elements.append(Paragraph("3. Cost of Poor Quality (COPQ)", h2_style))
    copq = fetch(f"/quality/copq/{plant_id}")
    if copq and "error" not in copq[0]:
        table_data = [["Line", "Total Defects", "Scrap (INR)", "Rework (INR)", "Total COPQ (INR)"]]
        total_copq = 0
        for row in copq:
            table_data.append([
                row.get("line_id"), row.get("total_defects"),
                f"₹{row.get('scrap_cost_inr',0):,}",
                f"₹{row.get('rework_cost_inr',0):,}",
                f"₹{row.get('total_copq_inr',0):,}"
            ])
            total_copq += row.get("total_copq_inr", 0)
        t = Table(table_data, colWidths=[2*cm, 3*cm, 3*cm, 3*cm, 4*cm])
        t.setStyle(_table_style())
        elements.append(t)
        elements.append(Spacer(1, 0.2*cm))
        elements.append(Paragraph(f"<b>Total COPQ: ₹{total_copq:,}</b>", body_style))
    else:
        elements.append(Paragraph("COPQ data unavailable.", body_style))
    elements.append(Spacer(1, 0.4*cm))

    # --- Supply Chain Risk ---
    elements.append(Paragraph("4. Material Stock-Out Risk", h2_style))
    risk = fetch("/supply-chain/material-risk")
    if risk and "error" not in risk[0]:
        table_data = [["SKU", "Shortage Events", "Total Downtime (min)", "Risk Level"]]
        for row in risk[:10]:
            table_data.append([
                row.get("sku"), row.get("shortage_events"),
                row.get("total_shortage_downtime"), row.get("risk_level")
            ])
        t = Table(table_data, colWidths=[3*cm, 4*cm, 4*cm, 4*cm])
        t.setStyle(_table_style())
        elements.append(t)
    else:
        elements.append(Paragraph("Material risk data unavailable.", body_style))
    elements.append(Spacer(1, 0.4*cm))

    elements.append(Paragraph(
        "This report was auto-generated by OpsIntel AI. Data sourced from TimescaleDB production records.",
        ParagraphStyle("footer", fontSize=8, textColor=colors.grey)
    ))

    doc.build(elements)
    print(f"Report saved to {output_path}")
    return str(output_path)


if __name__ == "__main__":
    for pid in [1, 2, 3]:
        build_weekly_report(plant_id=pid)