"""
tests/test_models.py
Tests for ML model classes: LSTM, XGBoost, and Isolation Forest.
"""
import os
import sys
import pytest
import numpy as np
import pandas as pd
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


# ─── Shared Fixtures ──────────────────────────────────────────────────────────

@pytest.fixture(scope='module')
def sample_features_df():
    """Generates a realistic model_features DataFrame for training tests."""
    import datetime
    np.random.seed(42)
    n = 200
    base = datetime.datetime(2025, 1, 1)
    records = []
    for i in range(n):
        for loc in ['LOC_A', 'LOC_B']:
            h = i % 24
            records.append({
                'timestamp': base + datetime.timedelta(hours=i),
                'location_id': loc,
                'vehicle_count': int(300 + 200 * np.sin(h / 24 * 2 * np.pi) + np.random.randint(-30, 30)),
                'average_speed': float(40 + 15 * np.cos(h / 24 * 2 * np.pi) + np.random.uniform(-5, 5)),
                'pm25': float(18 + 8 * np.sin(h / 12 * np.pi) + np.random.uniform(0, 4)),
                'aqi': int(60 + 30 * np.sin(h / 12 * np.pi) + np.random.randint(-5, 10)),
                'temperature': float(20 + 6 * np.sin((h - 6) / 24 * 2 * np.pi) + np.random.uniform(-1, 1)),
                'humidity': float(60 + np.random.uniform(-5, 5)),
                'precipitation': float(0.0),
                'wind_speed': float(3 + np.random.uniform(0, 2)),
                'hour_of_day': h,
                'day_of_week': (i // 24) % 7,
                'is_weekend': 1 if (i // 24) % 7 >= 5 else 0,
                'traffic_rolling_avg_1h': float(300 + np.random.randint(-20, 20)),
                'pollution_rolling_avg_1h': float(60 + np.random.randint(-5, 5)),
            })
    return pd.DataFrame(records)


@pytest.fixture(scope='function')
def tmp_save_dir(tmp_path):
    return str(tmp_path)


# ─── LSTM Tests ───────────────────────────────────────────────────────────────

class TestLSTMModel:
    def test_create_sequences(self, sample_features_df):
        from src.models.lstm_model import LSTMTrafficForecaster
        model = LSTMTrafficForecaster(sequence_length=10)
        data = np.random.rand(50, 1)
        X, y = model._create_sequences(data)
        assert X.shape == (40, 10, 1)
        assert y.shape == (40, 1)

    def test_train_saves_model(self, sample_features_df, tmp_save_dir):
        from src.models.lstm_model import LSTMTrafficForecaster
        model = LSTMTrafficForecaster(sequence_length=10, save_dir=tmp_save_dir)
        model.train(sample_features_df)
        assert len(model.models) > 0
        assert len(model.scalers) > 0

    def test_predict_returns_float(self, sample_features_df, tmp_save_dir):
        from src.models.lstm_model import LSTMTrafficForecaster
        model = LSTMTrafficForecaster(sequence_length=10, save_dir=tmp_save_dir)
        model.train(sample_features_df)
        loc = list(model.models.keys())[0]
        recent = np.random.rand(10, 1) * 500
        pred = model.predict(loc, recent)
        assert isinstance(pred, float)

    def test_predict_unknown_location_returns_none(self, tmp_save_dir):
        from src.models.lstm_model import LSTMTrafficForecaster
        model = LSTMTrafficForecaster(sequence_length=10, save_dir=tmp_save_dir)
        result = model.predict('LOC_ZZZ', np.random.rand(10, 1))
        assert result is None


# ─── XGBoost Tests ───────────────────────────────────────────────────────────

class TestXGBoostModel:
    def test_train_success(self, sample_features_df, tmp_save_dir):
        from src.models.xgboost_model import XGBoostPollutionModel
        model = XGBoostPollutionModel(save_dir=tmp_save_dir)
        result = model.train(sample_features_df)
        assert result is True
        assert model.model is not None

    def test_predict_valid_input(self, sample_features_df, tmp_save_dir):
        from src.models.xgboost_model import XGBoostPollutionModel
        model = XGBoostPollutionModel(save_dir=tmp_save_dir)
        model.train(sample_features_df)
        features = {
            'vehicle_count': 400,
            'average_speed': 35.0,
            'temperature': 24.0,
            'humidity': 65.0,
            'precipitation': 0.0,
            'wind_speed': 3.2,
            'hour_of_day': 9,
            'is_weekend': 0
        }
        pred = model.predict(features)
        assert isinstance(pred, float)
        assert pred >= 0

    def test_predict_missing_features_returns_none(self, sample_features_df, tmp_save_dir):
        from src.models.xgboost_model import XGBoostPollutionModel
        model = XGBoostPollutionModel(save_dir=tmp_save_dir)
        model.train(sample_features_df)
        pred = model.predict({'vehicle_count': 300})  # missing required features
        assert pred is None

    def test_predict_without_train_returns_none(self, tmp_save_dir):
        from src.models.xgboost_model import XGBoostPollutionModel
        model = XGBoostPollutionModel(save_dir=tmp_save_dir)
        pred = model.predict({'vehicle_count': 300})
        assert pred is None


# ─── Isolation Forest Tests ───────────────────────────────────────────────────

class TestAnomalyDetector:
    def test_train_success(self, sample_features_df, tmp_save_dir):
        from src.models.anomaly_model import AnomalyDetector
        model = AnomalyDetector(save_dir=tmp_save_dir)
        result = model.train(sample_features_df)
        assert result is True
        assert model.model is not None

    def test_predict_normal_returns_bool(self, sample_features_df, tmp_save_dir):
        from src.models.anomaly_model import AnomalyDetector
        model = AnomalyDetector(save_dir=tmp_save_dir)
        model.train(sample_features_df)
        normal_features = {
            'vehicle_count': 350,
            'average_speed': 38.0,
            'pm25': 20.0,
            'aqi': 70
        }
        result = model.predict(normal_features)
        assert isinstance(result, (bool, np.bool_))

    def test_predict_extreme_values_likely_anomaly(self, sample_features_df, tmp_save_dir):
        from src.models.anomaly_model import AnomalyDetector
        model = AnomalyDetector(save_dir=tmp_save_dir)
        model.train(sample_features_df)
        extreme = {
            'vehicle_count': 9999,
            'average_speed': 0.1,
            'pm25': 999.9,
            'aqi': 500
        }
        result = model.predict(extreme)
        # Extreme values should usually be flagged as anomalies
        assert result is not None

    def test_predict_missing_features_returns_none(self, sample_features_df, tmp_save_dir):
        from src.models.anomaly_model import AnomalyDetector
        model = AnomalyDetector(save_dir=tmp_save_dir)
        model.train(sample_features_df)
        result = model.predict({'vehicle_count': 300})  # missing required features
        assert result is None


# ─── Metrics Utility Tests ────────────────────────────────────────────────────

class TestMetricsUtils:
    def test_regression_metrics_keys(self):
        from src.utils.metrics import regression_metrics
        y_true = np.array([1.0, 2.0, 3.0, 4.0])
        y_pred = np.array([1.1, 1.9, 3.2, 3.8])
        metrics = regression_metrics(y_true, y_pred)
        assert set(metrics.keys()) == {'mae', 'mse', 'rmse', 'r2'}

    def test_regression_metrics_values_in_range(self):
        from src.utils.metrics import regression_metrics
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.0, 2.0, 3.0])  # perfect prediction
        m = regression_metrics(y_true, y_pred)
        assert m['mae'] == pytest.approx(0.0, abs=1e-5)
        assert m['r2'] == pytest.approx(1.0, abs=1e-5)

    def test_model_benchmark_has_all_models(self):
        from src.utils.metrics import MODEL_BENCHMARK
        expected = {
            'lstm_traffic_forecaster',
            'xgboost_pollution_predictor',
            'isolation_forest_anomaly_detector'
        }
        assert expected.issubset(set(MODEL_BENCHMARK.keys()))
