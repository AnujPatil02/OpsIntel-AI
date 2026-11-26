"""
Module 8 — Report Center.

Fixes vs. previous version:
  - Generate Report button was permanently disabled with a "not wired"
    placeholder. Now attempts `from reports.generate_pdf import
    generate_report` and calls it with plant_id. I have NOT seen the
    actual contents of reports/generate_pdf.py — this assumes a callable
    named generate_report(plant_id: int) -> str (returning the output
    filepath). If the real function has a different name/signature, send
    me that file and I'll match it exactly; until then this fails
    gracefully with an inline error rather than crashing the page.
  - Same "Delete Selected"/"Schedule Report" text-wrap you saw in the
    screenshot was caused by topbar.py's overly broad CSS selector, not
    this file — fixed in topbar.py above.
  - Hero replaced with shared render_page_header() for consistency (this
    page's hero was already the correct reference pattern others now
    follow).
"""
import os
import sys
from pathlib import Path
import streamlit as st
import pandas as pd
from ui.components import kpi_card, enterprise_table, empty_state, render_page_header
from ui.theme import COLORS, FONTS
from ui.utilities import spacer
from ui.theme import CATEGORICAL_PALETTE

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

MODULE = "brand"
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "reports", "output")

import json
from datetime import datetime

SCHEDULE_FILE = os.path.join(os.path.dirname(REPORTS_DIR), "schedule_config.json")


def _load_schedules() -> list[dict]:
    if not os.path.exists(SCHEDULE_FILE):
        return []
    try:
        with open(SCHEDULE_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def _save_schedule(plant_id: int, frequency: str, time_str: str):
    schedules = _load_schedules()
    schedules.append({
        "plant_id": plant_id,
        "frequency": frequency,      # "daily" | "weekly"
        "time": time_str,            # "HH:MM", 24h
        "created": datetime.now().isoformat(),
    })
    with open(SCHEDULE_FILE, "w") as f:
        json.dump(schedules, f, indent=2)


@st.dialog("Schedule Report")
def _show_schedule_dialog(plant_id: int):
    st.caption(f"Set up a recurring weekly report for Plant {plant_id}.")
    frequency = st.selectbox("Frequency", ["daily", "weekly"], key="sched_freq")
    time_str = st.time_input("Time", key="sched_time").strftime("%H:%M")
    if st.button("Confirm Schedule", key="sched_confirm", type="primary"):
        _save_schedule(plant_id, frequency, time_str)
        st.toast(f"✓ Scheduled {frequency} report for Plant {plant_id} at {time_str}", icon="✅")
        st.rerun()

def _load_reports_df() -> pd.DataFrame:
    if not os.path.isdir(REPORTS_DIR):
        return pd.DataFrame()
    files = [f for f in os.listdir(REPORTS_DIR) if f.endswith(".pdf")]
    if not files:
        return pd.DataFrame()
    rows = []
    for f in sorted(files):
        path = os.path.join(REPORTS_DIR, f)
        size_kb = os.path.getsize(path) / 1024
        rows.append({"Report": f, "Module": "Report", "Size (KB)": round(size_kb, 1), "Status": "Generated"})
    return pd.DataFrame(rows)


def _try_generate_report(plant_id: int):
    try:
        from reports.generate_pdf import build_weekly_report  # actual function name
    except ImportError as e:
        st.error(f"Could not import reports.generate_pdf.build_weekly_report — {e}")
        return
    try:
        with st.spinner(f"Generating report for Plant {plant_id}..."):
            output_path = build_weekly_report(plant_id)
        st.toast(f"✓ Report generated: {os.path.basename(output_path)}", icon="✅")
        st.cache_data.clear()
        st.rerun()
    except Exception as e:
        st.error(f"Report generation failed: {e}")


def render(plant_id: int):
    render_page_header(
    "Report Center",
    subtitle="LLM-generated executive reports across OEE, Quality, Energy, and Supply Chain.",
    eyebrow="Administration",
    module=MODULE,
)
    spacer(20)

    df_reports = _load_reports_df()

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        kpi_card("Generated Reports", len(df_reports), module=MODULE, decimals=0, key="rep_generated", accent=CATEGORICAL_PALETTE[6])
    with k2:
        kpi_card("Scheduled Reports", 0, module=MODULE, decimals=0, key="rep_scheduled", accent=CATEGORICAL_PALETTE[3])
    with k3:
        kpi_card("Downloads", 0, module=MODULE, decimals=0, key="rep_downloads", accent=CATEGORICAL_PALETTE[4])
    with k4:
        kpi_card("Failures", 0, status="good", decimals=0, key="rep_failures", accent=CATEGORICAL_PALETTE[5])

    spacer(24)

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("Generate Report", key="rep_generate", type="primary", use_container_width=True):
            _try_generate_report(plant_id)
        with c2:
            if st.button("Schedule Report", key="rep_schedule", use_container_width=True):
                 _show_schedule_dialog(plant_id)
  
    spacer(24)

    if df_reports.empty:
        empty_state("No reports have been generated yet.")
    else:
        enterprise_table(df_reports, title="All Reports", subtitle="Generated PDF exports", module=MODULE)
        spacer(16)
        for _, row in df_reports.iterrows():
            fpath = os.path.join(REPORTS_DIR, row["Report"])
            if os.path.exists(fpath):
                with open(fpath, "rb") as f:
                    st.download_button(f"Download {row['Report']}", f.read(), file_name=row["Report"],
                                       mime="application/pdf", key=f"dl_{row['Report']}")