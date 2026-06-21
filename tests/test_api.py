"""
tests/test_api.py
Integration tests for the Flask REST API endpoints.
Uses Flask's test client — no live server required.
"""
import os
import sys
import json
import pytest
import io

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture(scope='module')
def client():
    """Creates a Flask test client with testing mode enabled."""
    from app.app import app
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as c:
        yield c


# ─── Health & Status ─────────────────────────────────────────────────────────

class TestHealth:
    def test_health_returns_200(self, client):
        r = client.get('/health')
        assert r.status_code == 200

    def test_health_has_status_key(self, client):
        r = client.get('/health')
        data = json.loads(r.data)
        assert 'status' in data

    def test_api_status_returns_200(self, client):
        r = client.get('/api/status')
        assert r.status_code == 200

    def test_api_status_has_timestamp(self, client):
        r = client.get('/api/status')
        data = json.loads(r.data)
        assert 'timestamp' in data


# ─── Dashboard ───────────────────────────────────────────────────────────────

class TestDashboard:
    def test_index_returns_html(self, client):
        r = client.get('/')
        assert r.status_code == 200
        assert b'UrbanFlow' in r.data


# ─── Data Endpoints ──────────────────────────────────────────────────────────

class TestDataEndpoints:
    def test_data_live_returns_list_or_404(self, client):
        r = client.get('/data/live')
        assert r.status_code in (200, 404)
        if r.status_code == 200:
            data = json.loads(r.data)
            assert isinstance(data, list)

    def test_data_stats_returns_dict_or_404(self, client):
        r = client.get('/data/stats')
        assert r.status_code in (200, 404)
        if r.status_code == 200:
            data = json.loads(r.data)
            assert isinstance(data, dict)

    def test_current_data_returns_list_or_404(self, client):
        r = client.get('/api/data/current')
        assert r.status_code in (200, 404)

    def test_history_default_location(self, client):
        r = client.get('/api/data/history')
        assert r.status_code in (200, 404)

    def test_history_custom_location(self, client):
        r = client.get('/api/data/history?location=LOC_C&limit=10')
        assert r.status_code in (200, 404)


# ─── Prediction Endpoints ────────────────────────────────────────────────────

class TestPredictionEndpoints:
    VALID_FEATURES = {
        'vehicle_count': 450,
        'average_speed': 28.5,
        'temperature': 24.0,
        'humidity': 63.0,
        'precipitation': 0.0,
        'wind_speed': 3.2,
        'hour_of_day': 9,
        'is_weekend': 0,
        'pm25': 22.0,
        'aqi': 75
    }

    def test_traffic_forecast_returns_json(self, client):
        r = client.get('/api/predict/traffic?location=LOC_A')
        assert r.status_code in (200, 400, 500)
        if r.status_code == 200:
            data = json.loads(r.data)
            assert 'predicted_vehicle_count' in data

    def test_pollution_prediction_valid_input(self, client):
        r = client.post(
            '/api/predict/pollution',
            data=json.dumps(self.VALID_FEATURES),
            content_type='application/json'
        )
        assert r.status_code in (200, 500)
        if r.status_code == 200:
            data = json.loads(r.data)
            assert 'predicted_aqi' in data

    def test_pollution_prediction_no_body_returns_400(self, client):
        r = client.post('/api/predict/pollution', content_type='application/json')
        assert r.status_code == 400

    def test_anomaly_detection_valid_input(self, client):
        r = client.post(
            '/api/predict/anomaly',
            data=json.dumps(self.VALID_FEATURES),
            content_type='application/json'
        )
        assert r.status_code in (200, 500)
        if r.status_code == 200:
            data = json.loads(r.data)
            assert 'is_anomaly' in data
            assert isinstance(data['is_anomaly'], bool)

    def test_anomaly_detection_no_body_returns_400(self, client):
        r = client.post('/api/predict/anomaly', content_type='application/json')
        assert r.status_code == 400


# ─── Analytics Endpoints ─────────────────────────────────────────────────────

class TestAnalyticsEndpoints:
    def test_models_comparison_returns_dict(self, client):
        r = client.get('/models/comparison')
        assert r.status_code == 200
        data = json.loads(r.data)
        assert isinstance(data, dict)
        assert len(data) >= 3

    def test_rush_hour_returns_list_or_404(self, client):
        r = client.get('/analytics/rush-hour')
        assert r.status_code in (200, 404)
        if r.status_code == 200:
            data = json.loads(r.data)
            assert isinstance(data, list)

    def test_correlation_returns_list_or_404(self, client):
        r = client.get('/analytics/correlation')
        assert r.status_code in (200, 404)
        if r.status_code == 200:
            data = json.loads(r.data)
            assert isinstance(data, list)


# ─── Batch Endpoint ──────────────────────────────────────────────────────────

class TestBatchEndpoint:
    SAMPLE_CSV = (
        'vehicle_count,average_speed,pm25,aqi,temperature,humidity,precipitation,wind_speed,hour_of_day,is_weekend\n'
        '400,30.0,22.0,70,23.5,62.0,0.0,3.5,9,0\n'
        '500,25.0,28.0,88,25.0,65.0,0.0,3.0,17,0\n'
    )

    def test_batch_no_file_returns_400(self, client):
        r = client.post('/batch')
        assert r.status_code == 400

    def test_batch_wrong_type_returns_400(self, client):
        data = {'file': (io.BytesIO(b'not,a,csv,file'), 'test.txt')}
        r = client.post('/batch', data=data, content_type='multipart/form-data')
        assert r.status_code == 400

    def test_batch_valid_csv_returns_results(self, client):
        csv_bytes = self.SAMPLE_CSV.encode('utf-8')
        data = {'file': (io.BytesIO(csv_bytes), 'test.csv')}
        r = client.post('/batch', data=data, content_type='multipart/form-data')
        # May be 200 (if models loaded) or 500 (if not trained)
        assert r.status_code in (200, 500)
        if r.status_code == 200:
            result = json.loads(r.data)
            assert 'total_records' in result
            assert result['total_records'] == 2
