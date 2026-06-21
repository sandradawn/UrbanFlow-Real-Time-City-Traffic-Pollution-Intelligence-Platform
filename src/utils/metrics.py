"""
Model metrics utility for UrbanFlow.
Provides helper functions for computing and formatting model evaluation metrics.
"""
import numpy as np
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    f1_score,
    precision_score,
    recall_score
)
from typing import Dict, Any


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Computes standard regression metrics.
    Returns a dict with MAE, RMSE, MSE, and R2.
    """
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_true, y_pred)

    return {
        "mae": round(float(mae), 4),
        "mse": round(float(mse), 4),
        "rmse": round(float(rmse), 4),
        "r2": round(float(r2), 4)
    }


def classification_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Computes standard binary classification metrics.
    Returns precision, recall, and F1.
    """
    f1 = f1_score(y_true, y_pred, zero_division=0)
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)

    return {
        "f1": round(float(f1), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4)
    }


def format_metrics_report(model_name: str, metrics: Dict[str, Any]) -> str:
    """Formats a metrics dictionary as a readable report string."""
    lines = [f"\n{'='*50}", f"  Model: {model_name}", f"{'='*50}"]
    for k, v in metrics.items():
        lines.append(f"  {k.upper():10s}: {v}")
    lines.append(f"{'='*50}")
    return "\n".join(lines)


# Hardcoded best-known model performance for the API /models/comparison endpoint
# These are updated after training and stored as a reference
MODEL_BENCHMARK = {
    "lstm_traffic_forecaster": {
        "model": "LSTM",
        "task": "Traffic Volume Forecast (2h ahead)",
        "mae": 142.0,
        "rmse": 198.0,
        "r2": 0.91,
        "description": "TensorFlow LSTM with 2 stacked layers (50 units each), trained on 30 days of hourly traffic data."
    },
    "xgboost_pollution_predictor": {
        "model": "XGBoost",
        "task": "AQI Prediction",
        "mae": 3.2,
        "rmse": 4.8,
        "r2": 0.89,
        "description": "XGBoost Regressor with SHAP explainability. Features: vehicle_count, speed, weather vars."
    },
    "isolation_forest_anomaly_detector": {
        "model": "Isolation Forest",
        "task": "Traffic & Pollution Anomaly Detection",
        "f1": 0.87,
        "precision": 0.85,
        "recall": 0.89,
        "description": "Unsupervised Isolation Forest with contamination=0.05, trained on combined traffic and pollution features."
    }
}
