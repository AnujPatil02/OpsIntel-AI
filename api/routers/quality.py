from fastapi import APIRouter
import pandas as pd
from database.db_connection import get_engine

router = APIRouter()

def run_query(sql: str) -> list[dict]:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    return df.to_dict(orient="records")

@router.get("/fpy-by-sku")
def fpy_by_sku():
    """First Pass Yield per SKU."""
    sql = """
        SELECT sku,
            ROUND(SUM(good_units)::NUMERIC / NULLIF(SUM(total_output),0) * 100, 2) AS fpy_pct,
            SUM(total_output) AS total_output,
            SUM(defect_units) AS total_defects
        FROM production_records
        GROUP BY sku
        ORDER BY fpy_pct ASC;
    """
    return run_query(sql)

@router.get("/defect-pareto/{plant_id}")
def defect_pareto(plant_id: int):
    """Top defect reasons by volume for a plant."""
    sql = f"""
        SELECT downtime_reason AS defect_reason,
            SUM(defect_units) AS total_defects,
            ROUND(SUM(defect_units)::NUMERIC / SUM(SUM(defect_units)) OVER () * 100, 2) AS pct_of_total
        FROM production_records
        WHERE plant_id = {plant_id} AND downtime_reason != 'None'
        GROUP BY downtime_reason
        ORDER BY total_defects DESC;
    """
    return run_query(sql)

@router.get("/copq/{plant_id}")
def copq(plant_id: int):
    """Cost of Poor Quality per line — scrap + rework cost in INR."""
    # Assumptions: material cost = INR 500/unit, rework labor = INR 200/unit
    sql = f"""
        SELECT line_id,
            SUM(defect_units) AS total_defects,
            SUM(defect_units) * 500 AS scrap_cost_inr,
            SUM(defect_units) * 200 AS rework_cost_inr,
            SUM(defect_units) * 700 AS total_copq_inr
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY line_id
        ORDER BY total_copq_inr DESC;
    """
    return run_query(sql)

@router.get("/shift-quality-scorecard/{plant_id}")
def shift_quality_scorecard(plant_id: int):
    """FPY and defect rate per shift per line."""
    sql = f"""
        SELECT line_id, shift,
            ROUND(SUM(good_units)::NUMERIC / NULLIF(SUM(total_output),0) * 100, 2) AS fpy_pct,
            ROUND(SUM(defect_units)::NUMERIC / NULLIF(SUM(total_output),0) * 100, 2) AS defect_rate_pct
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY line_id, shift
        ORDER BY line_id, shift;
    """
    return run_query(sql)