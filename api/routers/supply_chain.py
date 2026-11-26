from fastapi import APIRouter
import pandas as pd
from database.db_connection import get_engine

router = APIRouter()

def run_query(sql: str) -> list[dict]:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    return df.to_dict(orient="records")


@router.get("/material-risk")
def material_risk():
    """Materials at stock-out risk — based on downtime from Material Shortage."""
    sql = """
        SELECT sku,
            SUM(downtime_min) AS total_shortage_downtime,
            COUNT(*) AS shortage_events,
            ROUND(SUM(downtime_min) / NULLIF(COUNT(*), 0), 2) AS avg_downtime_per_event,
            CASE
                WHEN SUM(downtime_min) > 500 THEN 'High'
                WHEN SUM(downtime_min) > 200 THEN 'Medium'
                ELSE 'Low'
            END AS risk_level
        FROM production_records
        WHERE downtime_reason = 'Material Shortage'
        GROUP BY sku
        ORDER BY total_shortage_downtime DESC;
    """
    return run_query(sql)


@router.get("/supplier-scorecard")
def supplier_scorecard():
    """
    Real supplier scorecard — aggregates SKU-level shortage/downtime proxy
    up to the actual supplier via sku_supplier_map, instead of scoring
    per-SKU as if each SKU were its own supplier.
    """
    sql = """
        WITH sku_stats AS (
            SELECT sku,
                COUNT(*) AS total_shifts,
                SUM(CASE WHEN downtime_reason = 'Material Shortage' THEN 1 ELSE 0 END) AS shortage_shifts
            FROM production_records
            GROUP BY sku
        ),
        supplier_stats AS (
            SELECT
                ds.supplier_id,
                ds.supplier_name,
                ds.contracted_lead_time_days,
                ds.region,
                SUM(ss.total_shifts) AS total_shifts,
                SUM(ss.shortage_shifts) AS shortage_shifts
            FROM sku_stats ss
            JOIN sku_supplier_map sm ON ss.sku = sm.sku
            JOIN dim_supplier ds ON sm.supplier_id = ds.supplier_id
            GROUP BY ds.supplier_id, ds.supplier_name, ds.contracted_lead_time_days, ds.region
        )
        SELECT
            supplier_id, supplier_name, region, contracted_lead_time_days,
            total_shifts, shortage_shifts,
            ROUND((1 - shortage_shifts::NUMERIC / NULLIF(total_shifts, 0)) * 100, 2) AS otd_score,
            CASE
                WHEN (1 - shortage_shifts::NUMERIC / NULLIF(total_shifts, 0)) > 0.95 THEN 'Green'
                WHEN (1 - shortage_shifts::NUMERIC / NULLIF(total_shifts, 0)) > 0.85 THEN 'Amber'
                ELSE 'Red'
            END AS status
        FROM supplier_stats
        ORDER BY otd_score ASC;
    """
    return run_query(sql)


@router.get("/oee-loss-from-supply/{plant_id}")
def oee_loss_from_supply(plant_id: int):
    """OEE availability loss attributable to material shortages per line."""
    sql = f"""
        SELECT line_id,
            ROUND(SUM(CASE WHEN downtime_reason = 'Material Shortage'
                THEN downtime_min ELSE 0 END) /
                NULLIF(SUM(planned_time_min), 0) * 100, 2) AS availability_loss_pct,
            SUM(CASE WHEN downtime_reason = 'Material Shortage'
                THEN downtime_min ELSE 0 END) AS shortage_downtime_min
        FROM production_records
        WHERE plant_id = {plant_id}
        GROUP BY line_id
        ORDER BY availability_loss_pct DESC;
    """
    return run_query(sql)


@router.get("/supplier-materials/{supplier_id}")
def supplier_materials(supplier_id: int):
    """All SKUs sourced from a given supplier — supports drill-through from scorecard."""
    sql = f"""
        SELECT sm.sku, ds.supplier_name, ds.contracted_lead_time_days
        FROM sku_supplier_map sm
        JOIN dim_supplier ds ON sm.supplier_id = ds.supplier_id
        WHERE sm.supplier_id = {supplier_id};
    """
    return run_query(sql)