"""
Fixes:
  - takt_vs_cycle hardcoded 480.0 as "available production time" — but
    the actual planned shift length is a config value (factory_config.yaml's
    planned_shift_minutes) that simulate_factory.py already writes into
    every row as planned_time_min. If that config value is ever anything
    other than exactly 480, this endpoint silently disagreed with every
    other Availability calculation in the app, which correctly reads
    planned_time_min from the table. Now reads the real column.
  - takt_time = planned_time_min / demand_units had no zero-guard;
    demand_units is a caller-supplied query param (default 200, but
    callable as 0), which would raise a raw Postgres division-by-zero
    error. Added NULLIF.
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

@router.get("/takt-vs-cycle/{plant_id}")
def takt_vs_cycle(plant_id: int, demand_units: int = 200):
    """Takt Time vs avg Cycle Time per line — identifies bottleneck stations."""
    sql = f"""
        SELECT line_id,
            ROUND(AVG(cycle_time_std), 3) AS avg_cycle_time,
            ROUND(AVG(planned_time_min) / NULLIF({demand_units}, 0), 3) AS takt_time,
            CASE
                WHEN AVG(cycle_time_std) > AVG(planned_time_min) / NULLIF({demand_units}, 0) THEN 'Bottleneck'
                ELSE 'OK'
            END AS status
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY line_id
        ORDER BY line_id;
    """
    return run_query(sql)

@router.get("/wip/{plant_id}")
def wip_little_law(plant_id: int):
    """WIP per line via Little's Law: WIP = Throughput x Lead Time proxy."""
    sql = f"""
        SELECT line_id,
            ROUND(AVG(total_output), 2) AS avg_throughput_per_shift,
            ROUND(AVG(cycle_time_std), 3) AS avg_lead_time_proxy,
            ROUND(AVG(total_output) * AVG(cycle_time_std), 2) AS wip_estimate
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY line_id
        ORDER BY wip_estimate DESC;
    """
    return run_query(sql)

@router.get("/smed/{plant_id}")
def smed_changeover(plant_id: int):
    """Changeover time Pareto per SKU — SMED improvement targets."""
    sql = f"""
        SELECT sku,
            COUNT(*) AS changeover_events,
            ROUND(AVG(downtime_min), 2) AS avg_changeover_min,
            ROUND(MAX(downtime_min), 2) AS max_changeover_min
        FROM production_records
        WHERE plant_id = {plant_id} AND downtime_reason = 'Changeover'
        GROUP BY sku
        ORDER BY avg_changeover_min DESC
        LIMIT 10;
    """
    return run_query(sql)