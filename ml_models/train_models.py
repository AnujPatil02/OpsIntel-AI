"""
Runs all ML training in sequence.
Run: python ml_models/train_models.py
"""

from anomaly_detection import run_benchmark as run_anomaly
from forecasting_prophet_arima import run_benchmark as run_forecast

if __name__ == "__main__":
    print("=== Anomaly Detection Benchmark ===")
    run_anomaly()
    print("\n=== OEE Forecasting Benchmark ===")
    run_forecast(plant_id=1)