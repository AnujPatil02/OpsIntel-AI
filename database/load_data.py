import sys
from pathlib import Path
import pandas as pd
from sqlalchemy import text

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.db_connection import get_engine

DATA_DIR = Path(__file__).resolve().parent.parent / "data_generator"

# (csv_filename, table_name, required_columns)
TABLES = [
    ("factory_data.csv", "production_records", [
        "date", "plant_id", "line_id", "machine_id", "shift", "sku",
        "planned_time_min", "run_time_min", "downtime_min", "downtime_reason",
        "cycle_time_std", "total_output", "good_units", "defect_units",
    ]),
    ("dim_supplier.csv", "dim_supplier", [
        "supplier_id", "supplier_name", "contracted_lead_time_days", "region",
    ]),
    ("sku_supplier_map.csv", "sku_supplier_map", ["sku", "supplier_id"]),
    ("dim_ot_asset.csv", "dim_ot_asset", [
        "plant_id", "line_id", "machine_id", "asset_type", "firmware_age_months",
        "network_zone", "criticality", "cyber_risk_score", "last_patch_date",
    ]),
]


def load_one(csv_name: str, table_name: str, required_columns: list, engine):
    csv_path = DATA_DIR / csv_name
    print(f"\nReading {csv_path} ...")
    if not csv_path.exists():
        raise FileNotFoundError(f"{csv_path} not found. Run simulate_factory.py first.")

    df = pd.read_csv(csv_path)
    print(f"Read {len(df):,} rows from {csv_name}.")

    missing_cols = set(required_columns) - set(df.columns)
    if missing_cols:
        raise ValueError(f"{csv_name} is missing required columns: {missing_cols}")

    if df.isnull().any().any():
        null_summary = df.isnull().sum()
        print(f"WARNING: Null values found in {csv_name}:")
        print(null_summary[null_summary > 0])

    print(f"Loading into '{table_name}' (append)...")
    df.to_sql(table_name, engine, if_exists="append", index=False, chunksize=5000, method="multi")

    with engine.connect() as conn:
        db_row_count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name};")).fetchone()[0]

    print(f"{table_name}: CSV rows {len(df):,} | DB rows {db_row_count:,}", end=" ")
    print("✓ match" if db_row_count >= len(df) else "⚠ MISMATCH")


def load_all():
    engine = get_engine()
    for csv_name, table_name, required_cols in TABLES:
        load_one(csv_name, table_name, required_cols, engine)
    print("\nAll tables loaded.")


if __name__ == "__main__":
    load_all()