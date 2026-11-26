"""
Standalone scheduler process — run this separately from the Streamlit app
(e.g. `python reports/scheduler_runner.py`, or registered as a Windows
Task Scheduler job) since Streamlit itself has no persistent background
process to run scheduled jobs from.

Requires: pip install apscheduler
"""
import json
import os
from pathlib import Path
from apscheduler.schedulers.blocking import BlockingScheduler
from generate_pdf import build_weekly_report

SCHEDULE_FILE = Path(__file__).parent / "schedule_config.json"


def run_due_reports():
    if not SCHEDULE_FILE.exists():
        return
    with open(SCHEDULE_FILE, "r") as f:
        schedules = json.load(f)
    for sched in schedules:
        build_weekly_report(sched["plant_id"])
        print(f"Generated scheduled report for Plant {sched['plant_id']}")


if __name__ == "__main__":
    scheduler = BlockingScheduler()
    scheduler.add_job(run_due_reports, "cron", hour=6, minute=0)  # runs daily at 6 AM
    print("Scheduler started. Press Ctrl+C to exit.")
    scheduler.start()