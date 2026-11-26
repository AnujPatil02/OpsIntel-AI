"""
Factory Data Simulation Engine
--------------------------------
Generates synthetic multi-plant production records based on
factory_config.yaml. Validates output schema with pandera before
saving, so downstream layers never receive malformed data.

Also generates two static dimension tables (not time-series):
  - dim_supplier.csv / sku_supplier_map.csv
  - dim_ot_asset.csv

Run:
    python data_generator/simulate_factory.py
"""

import numpy as np
import pandas as pd
import yaml
import pandera as pa
from pandera import Column, Check
from datetime import datetime, timedelta
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "factory_config.yaml"


def load_config() -> dict:
    """Load simulation parameters from YAML config file."""
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


def build_schema() -> pa.DataFrameSchema:
    """
    Define expected schema for the generated dataset.
    Any row violating these rules will raise an error before
    the CSV is written — this is the data validation layer.
    """
    return pa.DataFrameSchema(
        {
            "date": Column(str),
            "plant_id": Column(int, Check.greater_than(0)),
            "line_id": Column(int, Check.greater_than(0)),
            "machine_id": Column(int, Check.greater_than(0)),
            "shift": Column(str, Check.isin(["A", "B", "C"])),
            "sku": Column(str),
            "planned_time_min": Column(float, Check.greater_than(0)),
            "run_time_min": Column(float, Check.greater_than_or_equal_to(0)),
            "downtime_min": Column(float, Check.greater_than_or_equal_to(0)),
            "downtime_reason": Column(str),
            "cycle_time_std": Column(float, Check.greater_than(0)),
            "total_output": Column(int, Check.greater_than_or_equal_to(0)),
            "good_units": Column(int, Check.greater_than_or_equal_to(0)),
            "defect_units": Column(int, Check.greater_than_or_equal_to(0)),
        },
        strict=True,   # no unexpected extra columns allowed
        coerce=True,
    )


def generate_records(config: dict) -> pd.DataFrame:
    """Generate synthetic factory production records per the config."""
    np.random.seed(config["simulation"]["random_seed"])

    struct = config["factory_structure"]
    prod = config["products"]
    proc = config["production"]
    qual = config["quality"]
    fault = config["fault_injection"]

    num_plants = struct["num_plants"]
    lines_per_plant = struct["lines_per_plant"]
    machines_per_line = struct["machines_per_line"]
    shifts = struct["shifts"]
    num_days = config["simulation"]["num_days"]
    skus = [f"SKU-{i}" for i in range(1, prod["num_skus"] + 1)]
    downtime_reasons = config["downtime_reasons"]

    start_date = datetime.strptime(config["simulation"]["start_date"], "%Y-%m-%d")

    records = []

    for plant_id in range(1, num_plants + 1):
        # Inject a quality penalty on the configured underperforming plant
        quality_penalty = (
            fault["quality_penalty"] if plant_id == fault["underperforming_plant_id"] else 0.0
        )

        for line_id in range(1, lines_per_plant + 1):
            for machine_id in range(1, machines_per_line + 1):
                for day in range(num_days):
                    current_date = start_date + timedelta(days=day)

                    for shift in shifts:
                        planned_time = float(proc["planned_shift_minutes"])
                        downtime = max(
                            0.0,
                            np.random.normal(
                                proc["downtime_mean_minutes"], proc["downtime_std_minutes"]
                            ),
                        )
                        downtime = min(downtime, planned_time)  # downtime can't exceed the shift itself
                        run_time = max(0.0, planned_time - downtime)

                        cycle_time_std = np.random.uniform(
                            prod["cycle_time_min"], prod["cycle_time_max"]
                        )
                        ideal_output = run_time / cycle_time_std
                        performance_factor = np.random.uniform(
                            proc["performance_factor_min"], proc["performance_factor_max"]
                        )
                        actual_output = ideal_output * performance_factor

                        defect_rate = (
                            np.random.uniform(
                                qual["base_defect_rate_min"], qual["base_defect_rate_max"]
                            )
                            + quality_penalty
                        )
                        defects = int(actual_output * defect_rate)
                        good_units = max(0, int(actual_output) - defects)

                        records.append(
                            {
                                "date": current_date.strftime("%Y-%m-%d"),
                                "plant_id": plant_id,
                                "line_id": line_id,
                                "machine_id": machine_id,
                                "shift": shift,
                                "sku": np.random.choice(skus),
                                "planned_time_min": round(planned_time, 2),
                                "run_time_min": round(run_time, 2),
                                "downtime_min": round(downtime, 2),
                                "downtime_reason": (
                                    np.random.choice(downtime_reasons) if downtime > 5 else "None"
                                ),
                                "cycle_time_std": round(cycle_time_std, 2),
                                "total_output": int(actual_output),
                                "good_units": good_units,
                                "defect_units": defects,
                            }
                        )

    return pd.DataFrame(records)


def generate_dim_supplier(config: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """One-time seed: supplier master + SKU-to-supplier mapping."""
    sup_cfg = config["suppliers"]
    np.random.seed(config["simulation"]["random_seed"])

    num_suppliers = sup_cfg["num_suppliers"]
    suppliers = pd.DataFrame({
        "supplier_id": range(1, num_suppliers + 1),
        "supplier_name": sup_cfg["names"][:num_suppliers],
        "contracted_lead_time_days": np.random.randint(
            sup_cfg["lead_time_min_days"], sup_cfg["lead_time_max_days"] + 1, num_suppliers
        ),
        "region": np.random.choice(["North", "South", "East", "West"], num_suppliers),
    })

    skus = [f"SKU-{i}" for i in range(1, config["products"]["num_skus"] + 1)]
    sku_map = pd.DataFrame({
        "sku": skus,
        "supplier_id": np.random.choice(suppliers["supplier_id"], len(skus)),
    })
    return suppliers, sku_map


def generate_dim_ot_asset(config: dict) -> pd.DataFrame:
    """One-time seed: one row per (plant, line, machine) with static risk attributes."""
    ot_cfg = config["ot_security"]
    struct = config["factory_structure"]
    # Different seed offset so this doesn't correlate with production RNG draws
    np.random.seed(config["simulation"]["random_seed"] + 1)

    rows = []
    zones = list(ot_cfg["network_zone_weights"].keys())
    zone_probs = list(ot_cfg["network_zone_weights"].values())
    exposure_score = {"Isolated": 0.0, "OT-LAN": 0.4, "DMZ": 0.7, "Internet-Accessible": 1.0}
    crit_weight = {"Critical": 1.0, "High": 0.75, "Medium": 0.5, "Low": 0.25}

    for plant_id in range(1, struct["num_plants"] + 1):
        for line_id in range(1, struct["lines_per_plant"] + 1):
            for machine_id in range(1, struct["machines_per_line"] + 1):
                zone = np.random.choice(zones, p=zone_probs)
                firmware_age = int(np.random.randint(
                    ot_cfg["firmware_age_min_months"], ot_cfg["firmware_age_max_months"] + 1
                ))
                asset_type = np.random.choice(ot_cfg["asset_types"])
                criticality = np.random.choice(
                    ["Critical", "High", "Medium", "Low"], p=[0.15, 0.35, 0.35, 0.15]
                )

                firmware_score = firmware_age / ot_cfg["firmware_age_max_months"]
                risk_score = round(
                    (0.4 * firmware_score
                     + 0.4 * exposure_score[zone]
                     + 0.2 * crit_weight[criticality]) * 10,
                    2,
                )

                rows.append({
                    "plant_id": plant_id,
                    "line_id": line_id,
                    "machine_id": machine_id,
                    "asset_type": asset_type,
                    "firmware_age_months": firmware_age,
                    "network_zone": zone,
                    "criticality": criticality,
                    "cyber_risk_score": risk_score,
                    "last_patch_date": (datetime.now() - timedelta(days=firmware_age * 30)).strftime("%Y-%m-%d"),
                })
    return pd.DataFrame(rows)


def main():
    print("Loading configuration...")
    config = load_config()

    print("Generating synthetic factory records...")
    df = generate_records(config)
    print(f"Generated {len(df):,} raw records.")

    print("Validating schema with pandera...")
    schema = build_schema()
    df = schema.validate(df)
    print("Schema validation passed.")

    output_path = Path(config["output"]["csv_path"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df):,} validated records to {output_path}")

    # Quick sanity summary
    print("\n--- Summary ---")
    print(f"Plants: {df['plant_id'].nunique()}")
    print(f"Lines per plant: {df.groupby('plant_id')['line_id'].nunique().iloc[0]}")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Total defect units: {df['defect_units'].sum():,}")

    # --- New: static dimension tables ---
    print("\nGenerating dim_supplier and sku_supplier_map...")
    suppliers_df, sku_map_df = generate_dim_supplier(config)
    supplier_path = output_path.parent / "dim_supplier.csv"
    sku_map_path = output_path.parent / "sku_supplier_map.csv"
    suppliers_df.to_csv(supplier_path, index=False)
    sku_map_df.to_csv(sku_map_path, index=False)
    print(f"Saved dim_supplier ({len(suppliers_df)} rows) to {supplier_path}")
    print(f"Saved sku_supplier_map ({len(sku_map_df)} rows) to {sku_map_path}")

    print("\nGenerating dim_ot_asset...")
    ot_asset_df = generate_dim_ot_asset(config)
    ot_asset_path = output_path.parent / "dim_ot_asset.csv"
    ot_asset_df.to_csv(ot_asset_path, index=False)
    print(f"Saved dim_ot_asset ({len(ot_asset_df)} rows) to {ot_asset_path}")


if __name__ == "__main__":
    main()