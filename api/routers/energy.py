from fastapi import APIRouter
import pandas as pd
from database.db_connection import get_engine

router = APIRouter()

def run_query(sql: str) -> list[dict]:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    return df.to_dict(orient="records")

@router.get("/oee-per-kwh/{plant_id}")
def oee_per_kwh(plant_id: int):
    """OEE per kWh — energy productivity metric.
    Energy simulated as: total_output * cycle_time_std * 0.05 kWh per machine."""
    sql = f"""
        SELECT date, line_id,
            SUM(good_units) AS good_units,
            ROUND(SUM(total_output * cycle_time_std * 0.05), 2) AS est_kwh,
            ROUND(SUM(good_units)::NUMERIC /
                NULLIF(SUM(total_output * cycle_time_std * 0.05), 0), 3) AS oee_per_kwh
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY date, line_id
        ORDER BY date, line_id;
    """
    return run_query(sql)

@router.get("/energy-by-shift/{plant_id}")
def energy_by_shift(plant_id: int):
    """Energy consumption proxy per shift — identifies which shift wastes most."""
    sql = f"""
        SELECT shift,
            ROUND(SUM(total_output * cycle_time_std * 0.05), 2) AS est_kwh,
            SUM(good_units) AS good_units,
            ROUND(SUM(good_units)::NUMERIC /
                NULLIF(SUM(total_output * cycle_time_std * 0.05), 0), 3) AS efficiency
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY shift
        ORDER BY est_kwh DESC;
    """
    return run_query(sql)

@router.get("/carbon-per-unit/{plant_id}")
def carbon_per_unit(plant_id: int):
    """Scope 2 carbon estimate — India grid factor 0.82 kg CO2/kWh."""
    sql = f"""
        SELECT date_trunc('month', date) AS month,
            ROUND(SUM(total_output * cycle_time_std * 0.05), 2) AS est_kwh,
            ROUND(SUM(total_output * cycle_time_std * 0.05) * 0.82, 2) AS co2_kg,
            ROUND(SUM(total_output * cycle_time_std * 0.05) * 0.82 /
                NULLIF(SUM(good_units), 0), 4) AS co2_per_unit
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY date_trunc('month', date)
        ORDER BY month;
    """
    return run_query(sql)