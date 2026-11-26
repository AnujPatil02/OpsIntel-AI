"""
Isolation Forest vs Z-score anomaly detection benchmark.
Run: python ml_models/anomaly_detection.py
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import mlflow

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.db_connection import get_engine

def load_data() -> pd.DataFrame:
    engine = get_engine()
    sql = """
        SELECT date, plant_id, line_id, machine_id, shift,
            run_time_min, downtime_min, total_output, good_units,
            defect_units, cycle_time_std,
            good_units::NUMERIC / NULLIF(total_output, 0) AS quality_rate,
            run_time_min::NUMERIC / NULLIF(planned_time_min, 0) AS availability
        FROM production_records
    """
    with engine.connect() as conn:
        return pd.read_sql(sql, conn)

def z_score_anomalies(df: pd.DataFrame, features: list, threshold: float = 3.0) -> pd.Series:
    """Flag anomalies where any feature exceeds threshold standard deviations."""
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df[features])
    z_scores = np.abs(scaled)
    return (z_scores > threshold).any(axis=1)

def isolation_forest_anomalies(df: pd.DataFrame, features: list, contamination: float = 0.05) -> pd.Series:
    """Isolation Forest multi-variable anomaly detection."""
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df[features])
    model = IsolationForest(contamination=contamination, random_state=42, n_estimators=100)
    preds = model.fit_predict(scaled)
    return preds == -1   # -1 = anomaly

def run_benchmark():
    print("Loading data...")
    df = load_data()

    features = ["availability", "quality_rate", "downtime_min", "total_output", "defect_units"]
    df = df.dropna(subset=features)

    mlflow.set_experiment("anomaly_detection_benchmark")

    # --- Z-score ---
    with mlflow.start_run(run_name="zscore"):
        z_flags = z_score_anomalies(df, features)
        z_count = z_flags.sum()
        z_rate = z_count / len(df)
        mlflow.log_param("method", "z_score")
        mlflow.log_param("threshold", 3.0)
        mlflow.log_metric("anomaly_count", int(z_count))
        mlflow.log_metric("anomaly_rate", round(float(z_rate), 4))
        print(f"Z-Score  → Anomalies: {z_count} ({z_rate:.2%})")

    # --- Isolation Forest ---
    with mlflow.start_run(run_name="isolation_forest"):
        if_flags = isolation_forest_anomalies(df, features)
        if_count = if_flags.sum()
        if_rate = if_count / len(df)
        mlflow.log_param("method", "isolation_forest")
        mlflow.log_param("contamination", 0.05)
        mlflow.log_metric("anomaly_count", int(if_count))
        mlflow.log_metric("anomaly_rate", round(float(if_rate), 4))
        print(f"Isolation Forest → Anomalies: {if_count} ({if_rate:.2%})")

    # Save flagged anomalies
    df["zscore_anomaly"] = z_flags
    df["iforest_anomaly"] = if_flags
    output = df[df["iforest_anomaly"]].head(50)
    output.to_csv("ml_models/anomalies_detected.csv", index=False)
    print("Top 50 Isolation Forest anomalies saved to ml_models/anomalies_detected.csv")

if __name__ == "__main__":
    run_benchmark()