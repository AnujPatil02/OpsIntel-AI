"""
SHAP explainability on Isolation Forest anomaly scores.
Run: python ml_models/shap_explainability.py
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import shap

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.db_connection import get_engine

FEATURES = ["availability", "quality_rate", "downtime_min", "total_output", "defect_units"]

def load_data() -> pd.DataFrame:
    engine = get_engine()
    # NOTE: GROUP BY includes date/plant_id/machine_id but SELECT doesn't
    # return them — every row of the resulting feature matrix is anonymous,
    # so a SHAP/anomaly finding here can't be traced back to which plant,
    # machine, or date it belongs to. Every other analytical surface in this
    # app is built around "never show an unexplained number — always show
    # which plant/line/shift it traces to." Left as-is rather than silently
    # changing the returned shape (it may be intentional for this specific
    # notebook), but flagging: consider selecting these columns through so
    # findings here are actionable, not just descriptive.
    sql = """
        SELECT
            SUM(run_time_min)::NUMERIC / NULLIF(SUM(planned_time_min), 0) AS availability,
            SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) AS quality_rate,
            AVG(downtime_min) AS downtime_min,
            SUM(total_output) AS total_output,
            SUM(defect_units) AS defect_units
        FROM production_records
        GROUP BY date, plant_id, machine_id
    """
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    return df.dropna(subset=FEATURES)

def run_shap():
    print("Loading data...")
    df = load_data()

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df[FEATURES])
    X_df = pd.DataFrame(X_scaled, columns=FEATURES)

    print("Training Isolation Forest...")
    model = IsolationForest(contamination=0.05, random_state=42, n_estimators=100)
    model.fit(X_df)

    print("Computing SHAP values (TreeExplainer on IF scores)...")
    # Use score_samples as a surrogate target for SHAP
    scores = model.score_samples(X_df)

    # Train a surrogate XGBoost to explain IF scores
    from xgboost import XGBRegressor
    surrogate = XGBRegressor(n_estimators=50, random_state=42)
    surrogate.fit(X_df, scores)

    explainer = shap.Explainer(surrogate, X_df)
    shap_values = explainer(X_df[:200])

    shap_df = pd.DataFrame({
        "feature": FEATURES,
        "mean_abs_shap": np.abs(shap_values.values).mean(axis=0)
    }).sort_values("mean_abs_shap", ascending=False)

    print("\nSHAP Feature Importance for Anomaly Detection:")
    print(shap_df.to_string(index=False))
    print("\nInterpretation: higher SHAP = more influential in determining anomaly score")

if __name__ == "__main__":
    run_shap()