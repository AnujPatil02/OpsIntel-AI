from fastapi import APIRouter
import pandas as pd
from database.db_connection import get_engine

router = APIRouter()

def run_query(sql: str) -> list[dict]:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    return df.to_dict(orient="records")


@router.get("/asset-risk")
def asset_risk():
    """
    OT asset risk scores from the static asset registry (dim_ot_asset).
    Risk score is precomputed at generation time from firmware age,
    network exposure, and criticality — not derived from downtime events.
    """
    sql = """
        SELECT
            plant_id, line_id, machine_id,
            asset_type,
            firmware_age_months,
            network_zone,
            criticality,
            cyber_risk_score,
            last_patch_date
        FROM dim_ot_asset
        ORDER BY cyber_risk_score DESC
        LIMIT 20;
    """
    return run_query(sql)


@router.get("/cyber-oee-correlation/{plant_id}")
def cyber_oee_correlation(plant_id: int):
    """
    Correlation between unplanned breakdown events and OEE availability
    loss per line, per week. This measures an observed statistical
    relationship — not a claim that breakdowns are confirmed cyber events.
    """
    sql = f"""
        SELECT line_id,
            date_trunc('week', date) AS week,
            SUM(CASE WHEN downtime_reason = 'Unplanned Breakdown' THEN 1 ELSE 0 END) AS security_events,
            ROUND(SUM(run_time_min) / NULLIF(SUM(planned_time_min), 0) * 100, 2) AS availability_pct
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY line_id, date_trunc('week', date)
        ORDER BY line_id, week;
    """
    return run_query(sql)


@router.get("/incident-timeline/{plant_id}")
def incident_timeline(plant_id: int):
    """Timeline of all unplanned breakdown events per machine, joined to asset metadata."""
    sql = f"""
        SELECT
            pr.date, pr.machine_id, pr.line_id, pr.shift,
            pr.downtime_min AS incident_duration_min,
            pr.downtime_reason,
            oa.asset_type,
            oa.criticality,
            oa.cyber_risk_score
        FROM production_records pr
        LEFT JOIN dim_ot_asset oa
            ON pr.plant_id = oa.plant_id
            AND pr.line_id = oa.line_id
            AND pr.machine_id = oa.machine_id
        WHERE pr.plant_id = {plant_id}
            AND pr.downtime_reason = 'Unplanned Breakdown'
            AND pr.downtime_min > 20
        ORDER BY pr.date DESC, incident_duration_min DESC
        LIMIT 100;
    """
    return run_query(sql)


@router.get("/asset-risk-by-plant/{plant_id}")
def asset_risk_by_plant(plant_id: int):
    """Full asset risk list scoped to one plant — used for the Streamlit security drilldown."""
    sql = f"""
        SELECT
            line_id, machine_id, asset_type,
            firmware_age_months, network_zone, criticality,
            cyber_risk_score, last_patch_date
        FROM dim_ot_asset
        WHERE plant_id = {plant_id}
        ORDER BY cyber_risk_score DESC;
    """
    return run_query(sql)