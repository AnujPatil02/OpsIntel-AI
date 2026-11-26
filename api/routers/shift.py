from fastapi import APIRouter
import pandas as pd
from database.db_connection import get_engine

router = APIRouter()

def run_query(sql: str) -> list[dict]:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    return df.to_dict(orient="records")

@router.get("/productivity/{plant_id}")
def shift_productivity(plant_id: int):
    """OEE, throughput, defect rate per shift per line."""
    sql = f"""
        SELECT shift, line_id,
            SUM(total_output) AS total_output,
            SUM(good_units) AS good_units,
            ROUND(SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) * 100, 2) AS fpy_pct,
            ROUND(SUM(run_time_min)::NUMERIC / NULLIF(SUM(planned_time_min), 0) * 100, 2) AS availability_pct,
            ROUND(AVG(downtime_min), 2) AS avg_downtime
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY shift, line_id
        ORDER BY shift, line_id;
    """
    return run_query(sql)

@router.get("/overtime-correlation/{plant_id}")
def overtime_correlation(plant_id: int):
    """Weekly output trend per shift — proxy for fatigue/overtime effect."""
    sql = f"""
        SELECT date_trunc('week', date) AS week, shift,
            SUM(total_output) AS weekly_output,
            ROUND(AVG(downtime_min), 2) AS avg_downtime,
            ROUND(SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) * 100, 2) AS fpy_pct
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY date_trunc('week', date), shift
        ORDER BY week, shift;
    """
    return run_query(sql)