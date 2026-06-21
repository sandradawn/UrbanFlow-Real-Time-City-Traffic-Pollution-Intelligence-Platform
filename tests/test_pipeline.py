"""
tests/test_pipeline.py
Tests for the ETL pipeline and feature engineering steps.
"""
import os
import sys
import pytest
import pandas as pd
import tempfile
import sqlite3
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


# ─── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope='module')
def sample_traffic_df():
    """Minimal traffic DataFrame for testing."""
    import datetime
    records = []
    base = datetime.datetime(2025, 1, 1, 0, 0, 0)
    locations = ['LOC_A', 'LOC_B']
    for h in range(48):  # 48 hours
        for loc in locations:
            records.append({
                'timestamp': base + datetime.timedelta(hours=h),
                'location_id': loc,
                'vehicle_count': 300 + h * 10,
                'average_speed': 50.0 - h * 0.5,
                'congestion_level': 'Low'
            })
    return pd.DataFrame(records)


@pytest.fixture(scope='module')
def sample_pollution_df():
    import datetime
    records = []
    base = datetime.datetime(2025, 1, 1, 0, 0, 0)
    locations = ['LOC_A', 'LOC_B']
    for h in range(48):
        for loc in locations:
            records.append({
                'timestamp': base + datetime.timedelta(hours=h),
                'location_id': loc,
                'pm25': 20.0 + h * 0.3,
                'pm10': 30.0 + h * 0.4,
                'no2': 15.0 + h * 0.2,
                'co': 0.8,
                'aqi': 60 + h
            })
    return pd.DataFrame(records)


@pytest.fixture(scope='module')
def sample_weather_df():
    import datetime
    records = []
    base = datetime.datetime(2025, 1, 1, 0, 0, 0)
    locations = ['LOC_A', 'LOC_B']
    for h in range(48):
        for loc in locations:
            records.append({
                'timestamp': base + datetime.timedelta(hours=h),
                'location_id': loc,
                'temperature': 22.0 + h * 0.1,
                'humidity': 60.0,
                'precipitation': 0.0,
                'wind_speed': 3.5
            })
    return pd.DataFrame(records)


# ─── Data Ingestion Tests ────────────────────────────────────────────────────

class TestDataIngestion:
    def test_traffic_df_columns(self, sample_traffic_df):
        required = {'timestamp', 'location_id', 'vehicle_count', 'average_speed', 'congestion_level'}
        assert required.issubset(set(sample_traffic_df.columns))

    def test_traffic_df_not_empty(self, sample_traffic_df):
        assert len(sample_traffic_df) > 0

    def test_traffic_vehicle_count_positive(self, sample_traffic_df):
        assert (sample_traffic_df['vehicle_count'] >= 0).all()

    def test_pollution_df_columns(self, sample_pollution_df):
        required = {'timestamp', 'location_id', 'pm25', 'aqi'}
        assert required.issubset(set(sample_pollution_df.columns))

    def test_weather_df_columns(self, sample_weather_df):
        required = {'timestamp', 'location_id', 'temperature', 'humidity'}
        assert required.issubset(set(sample_weather_df.columns))


# ─── ETL Pipeline Tests ──────────────────────────────────────────────────────

class TestETLPipeline:
    def test_pandas_transform_returns_dataframe(
        self, sample_traffic_df, sample_pollution_df, sample_weather_df
    ):
        from src.pipeline.spark_etl import ETLPipeline
        etl = ETLPipeline(use_spark=False)
        result = etl._transform_pandas(
            sample_traffic_df.copy(),
            sample_pollution_df.copy(),
            sample_weather_df.copy()
        )
        assert isinstance(result, pd.DataFrame)
        assert len(result) > 0

    def test_joined_dataframe_has_required_columns(
        self, sample_traffic_df, sample_pollution_df, sample_weather_df
    ):
        from src.pipeline.spark_etl import ETLPipeline
        etl = ETLPipeline(use_spark=False)
        result = etl._transform_pandas(
            sample_traffic_df.copy(),
            sample_pollution_df.copy(),
            sample_weather_df.copy()
        )
        for col in ['vehicle_count', 'aqi', 'temperature', 'location_id']:
            assert col in result.columns, f"Missing column: {col}"

    def test_joined_dataframe_no_null_keys(
        self, sample_traffic_df, sample_pollution_df, sample_weather_df
    ):
        from src.pipeline.spark_etl import ETLPipeline
        etl = ETLPipeline(use_spark=False)
        result = etl._transform_pandas(
            sample_traffic_df.copy(),
            sample_pollution_df.copy(),
            sample_weather_df.copy()
        )
        assert result['location_id'].notna().all()
        assert result['timestamp'].notna().all()


# ─── Feature Engineering Tests ───────────────────────────────────────────────

class TestFeatureEngineering:
    def _make_features_df(self):
        """Create a minimal model_features-like DataFrame."""
        import datetime
        records = []
        base = datetime.datetime(2025, 6, 9, 0, 0, 0)  # Monday
        for h in range(72):
            records.append({
                'timestamp': base + datetime.timedelta(hours=h),
                'location_id': 'LOC_A',
                'vehicle_count': 300 + h * 5,
                'average_speed': 45.0,
                'pm25': 20.0, 'aqi': 80,
                'temperature': 23.0, 'humidity': 60.0,
                'precipitation': 0.0, 'wind_speed': 3.0,
            })
        return pd.DataFrame(records)

    def test_hour_of_day_feature(self):
        df = self._make_features_df()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour_of_day'] = df['timestamp'].dt.hour
        assert df['hour_of_day'].between(0, 23).all()

    def test_is_weekend_feature(self):
        df = self._make_features_df()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)
        assert df['is_weekend'].isin([0, 1]).all()

    def test_rolling_average_no_nulls_with_min_periods(self):
        df = self._make_features_df()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp').reset_index(drop=True)
        df['traffic_rolling_avg_1h'] = df.groupby('location_id')['vehicle_count'].transform(
            lambda x: x.rolling(window=3, min_periods=1).mean()
        )
        assert df['traffic_rolling_avg_1h'].notna().all()
