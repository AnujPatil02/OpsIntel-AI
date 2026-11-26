"""
OEE endpoints — plant/line OEE, weekly ranking, downtime Pareto.
Consumed by Streamlit (Step 5) and Power BI.
"""

from fastapi import APIRouter
import pandas as pd
from database.db_connection import get_engine

router = APIRouter()


def run_query(sql: str) -> list[dict]:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    return df.to_dict(orient="records")


@router.get("/weekly-ranking")
def weekly_oee_ranking():
    """Weekly OEE per plant, ranked best to worst."""
    sql = """
        WITH daily AS (
            SELECT date, plant_id,
                SUM(run_time_min)::NUMERIC / NULLIF(SUM(planned_time_min), 0) AS availability,
                SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) AS quality
            FROM production_records
            GROUP BY date, plant_id
        ), weekly AS (
            SELECT date_trunc('week', date) AS week, plant_id,
                ROUND(AVG(availability * quality * 100), 2) AS avg_oee
            FROM daily
            GROUP BY date_trunc('week', date), plant_id
        )
        SELECT week, plant_id, avg_oee,
            ROW_NUMBER() OVER (PARTITION BY week ORDER BY avg_oee DESC) AS oee_rank
        FROM weekly
        ORDER BY week, oee_rank;
    """
    return run_query(sql)


@router.get("/downtime-pareto/{plant_id}")
def downtime_pareto(plant_id: int):
    """Top 5 downtime reason codes for a given plant."""
    sql = f"""
        SELECT downtime_reason, SUM(downtime_min) AS total_downtime
        FROM production_records
        WHERE downtime_reason != 'None' AND plant_id = {plant_id}
        GROUP BY downtime_reason
        ORDER BY total_downtime DESC
        LIMIT 5;
    """
    return run_query(sql)


@router.get("/plant-summary/{plant_id}")
def plant_summary(plant_id: int):
    """Daily summary for one plant (used by OEE waterfall chart)."""
    sql = f"SELECT * FROM daily_plant_summary WHERE plant_id = {plant_id} ORDER BY date;"
    return run_query(sql)