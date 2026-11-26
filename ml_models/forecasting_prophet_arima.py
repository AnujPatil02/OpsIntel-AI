"""
Prophet vs ARIMA OEE forecasting benchmark.
Run: python ml_models/forecasting_prophet_arima.py
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import warnings
import mlflow
from prophet import Prophet
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")
sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.db_connection import get_engine

def load_oee_series(plant_id: int = 1) -> pd.DataFrame:
    """Daily OEE time series for one plant."""
    engine = get_engine()
    sql = f"""
        WITH daily AS (
            SELECT date, plant_id,
                SUM(run_time_min)::NUMERIC / NULLIF(SUM(planned_time_min), 0) AS availability,
                SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) AS quality
            FROM production_records
            WHERE plant_id = {plant_id}
            GROUP BY date, plant_id
        )
        SELECT date AS ds, ROUND((availability * quality * 100)::NUMERIC, 2) AS y
        FROM daily ORDER BY date;
    """
    with engine.connect() as conn:
        return pd.read_sql(sql, conn)

def evaluate(actual, predicted) -> dict:
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    mape = np.mean(np.abs((actual - predicted) / np.where(actual == 0, 1, actual))) * 100
    return {"mae": round(mae, 4), "rmse": round(rmse, 4), "mape": round(mape, 2)}

def run_benchmark(plant_id: int = 1):
    print(f"Loading OEE series for plant {plant_id}...")
    df = load_oee_series(plant_id)
    df["ds"] = pd.to_datetime(df["ds"])

    # 80/20 temporal split
    split = int(len(df) * 0.8)
    train, test = df.iloc[:split], df.iloc[split:]
    print(f"Train: {len(train)} days | Test: {len(test)} days")

    mlflow.set_experiment("oee_forecasting_benchmark")

    # --- Prophet ---
    with mlflow.start_run(run_name="prophet"):
        model = Prophet(yearly_seasonality=False, weekly_seasonality=True, daily_seasonality=False)
        model.fit(train)
        future = model.make_future_dataframe(periods=len(test))
        forecast = model.predict(future)
        preds = forecast["yhat"].iloc[split:].values
        metrics = evaluate(test["y"].values, preds)
        mlflow.log_param("model", "prophet")
        mlflow.log_metrics(metrics)
        print(f"Prophet  → MAE: {metrics['mae']} | RMSE: {metrics['rmse']} | MAPE: {metrics['mape']}%")

    # --- ARIMA ---
    with mlflow.start_run(run_name="arima"):
        arima = ARIMA(train["y"].values, order=(2, 1, 2))
        arima_fit = arima.fit()
        preds_arima = arima_fit.forecast(steps=len(test))
        metrics_arima = evaluate(test["y"].values, preds_arima)
        mlflow.log_param("model", "arima")
        mlflow.log_param("order", "(2,1,2)")
        mlflow.log_metrics(metrics_arima)
        print(f"ARIMA    → MAE: {metrics_arima['mae']} | RMSE: {metrics_arima['rmse']} | MAPE: {metrics_arima['mape']}%")

    print("\nBenchmark complete. View results: mlflow ui")

if __name__ == "__main__":
    run_benchmark()