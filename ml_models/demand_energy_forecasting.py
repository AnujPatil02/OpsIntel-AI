"""
XGBoost energy demand forecasting with SHAP feature importance.
Run: python ml_models/demand_energy_forecasting.py
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error
import shap
import mlflow

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.db_connection import get_engine

def load_energy_data() -> pd.DataFrame:
    engine = get_engine()
    sql = """
        SELECT date, plant_id, line_id, shift,
            SUM(total_output * cycle_time_std * 0.05) AS est_kwh,
            SUM(total_output) AS total_output,
            AVG(downtime_min) AS avg_downtime,
            AVG(cycle_time_std) AS avg_cycle_time
        FROM production_records
        GROUP BY date, plant_id, line_id, shift
        ORDER BY date;
    """
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    df["date"] = pd.to_datetime(df["date"])
    df["dayofweek"] = df["date"].dt.dayofweek
    df["month"] = df["date"].dt.month
    return df

def run_forecast():
    print("Loading energy data...")
    df = load_energy_data()

    features = ["plant_id", "line_id", "total_output", "avg_downtime",
                "avg_cycle_time", "dayofweek", "month"]
    target = "est_kwh"

    X = df[features].fillna(0)
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, shuffle=False  # temporal split
    )

    mlflow.set_experiment("energy_demand_forecasting")
    with mlflow.start_run(run_name="xgboost_energy"):
        model = XGBRegressor(n_estimators=100, max_depth=4, random_state=42)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        mae = mean_absolute_error(y_test, preds)
        rmse = np.sqrt(mean_squared_error(y_test, preds))
        mape = np.mean(np.abs((y_test - preds) / np.where(y_test == 0, 1, y_test))) * 100

        mlflow.log_param("model", "xgboost")
        mlflow.log_metric("mae", round(mae, 4))
        mlflow.log_metric("rmse", round(rmse, 4))
        mlflow.log_metric("mape", round(mape, 2))

        print(f"XGBoost Energy Forecast → MAE: {mae:.4f} | RMSE: {rmse:.4f} | MAPE: {mape:.2f}%")

        # SHAP feature importance
        explainer = shap.Explainer(model, X_train)
        shap_values = explainer(X_test[:100])
        print("\nTop SHAP feature importances:")
        shap_df = pd.DataFrame({
            "feature": features,
            "mean_abs_shap": np.abs(shap_values.values).mean(axis=0)
        }).sort_values("mean_abs_shap", ascending=False)
        print(shap_df.to_string(index=False))

if __name__ == "__main__":
    run_forecast()