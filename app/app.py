import os
import sys
import io
import logging
import logging.handlers
import datetime
import json
import pandas as pd
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

# Ensure src is in path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.database.db_handler import get_db
from src.models.lstm_model import LSTMTrafficForecaster
from src.models.xgboost_model import XGBoostPollutionModel
from src.models.anomaly_model import AnomalyDetector
from src.utils.metrics import MODEL_BENCHMARK

# ─── Logging ──────────────────────────────────────────────────────────────────
log_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'logs'))
os.makedirs(log_dir, exist_ok=True)
log_path = os.path.join(log_dir, 'app.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
    handlers=[logging.StreamHandler(), logging.handlers.RotatingFileHandler(log_path, maxBytes=5*1024*1024, backupCount=3)]
)
logger = logging.getLogger(__name__)

# ─── Flask App ────────────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)

# ─── DB ───────────────────────────────────────────────────────────────────────
db = get_db()

# ─── Load ML Models (gracefully) ─────────────────────────────────────────────
LOCATIONS = ['LOC_A', 'LOC_B', 'LOC_C', 'LOC_D', 'LOC_E']

lstm = LSTMTrafficForecaster()
lstm.load_models(LOCATIONS)

xgb_model = XGBoostPollutionModel()
xgb_model.load_model()

anomaly_detector = AnomalyDetector()
anomaly_detector.load_model()


# ─── Helper ───────────────────────────────────────────────────────────────────
def _get_loc(default='LOC_A'):
    return request.args.get('location', default)


# ==============================================================================
# HTML DASHBOARD
# ==============================================================================

@app.route('/')
def index():
    return render_template('index.html')


# ==============================================================================
# HEALTH & STATUS
# ==============================================================================

@app.route('/health', methods=['GET'])
def health():
    """Health check — confirms server + DB are up."""
    try:
        db.fetch_data("SELECT 1")
        db_ok = True
    except Exception:
        db_ok = False

    return jsonify({
        "status": "healthy" if db_ok else "degraded",
        "db": "connected" if db_ok else "error",
        "models": {
            "lstm": len(lstm.models) > 0,
            "xgboost": xgb_model.model is not None,
            "anomaly": anomaly_detector.model is not None,
        },
        "timestamp": datetime.datetime.now().isoformat()
    })


@app.route('/api/status', methods=['GET'])
def status():
    """Lightweight liveness check for the frontend."""
    return jsonify({"status": "healthy", "timestamp": datetime.datetime.now().isoformat()})


# ==============================================================================
# DATA ENDPOINTS
# ==============================================================================

@app.route('/data/live', methods=['GET'])
def data_live():
    """Latest 100 sensor readings from model_features."""
    query = """
    SELECT timestamp, location_id, vehicle_count, aqi, temperature
    FROM model_features
    ORDER BY timestamp DESC
    LIMIT 100
    """
    df = db.fetch_data(query)
    if df is None or df.empty:
        return jsonify({"error": "No data available"}), 404
    df['timestamp'] = df['timestamp'].astype(str)
    return jsonify(df.to_dict(orient='records'))


@app.route('/data/stats', methods=['GET'])
def data_stats():
    """Descriptive statistics summary for all key metrics."""
    query = "SELECT vehicle_count, aqi, temperature, average_speed, humidity FROM model_features"
    df = db.fetch_data(query)
    if df is None or df.empty:
        return jsonify({"error": "No data available"}), 404

    stats = df.describe().round(2).to_dict()
    return jsonify(stats)


@app.route('/api/data/current', methods=['GET'])
def current_data():
    """Fetch the latest single record per location."""
    query = """
    SELECT * FROM model_features
    WHERE timestamp = (SELECT MAX(timestamp) FROM model_features)
    """
    df = db.fetch_data(query)
    if df is None or df.empty:
        return jsonify({"error": "No data available"}), 404
    df['timestamp'] = df['timestamp'].astype(str)
    return jsonify(df.to_dict(orient='records'))


@app.route('/api/data/history', methods=['GET'])
def data_history():
    """Fetch historical data for charts (default: last 24 records for a location)."""
    loc = _get_loc()
    limit = request.args.get('limit', 24, type=int)

    query = f"""
    SELECT timestamp, vehicle_count, aqi, temperature
    FROM model_features
    WHERE location_id = '{loc}'
    ORDER BY timestamp DESC
    LIMIT {limit}
    """
    df = db.fetch_data(query)
    if df is None or df.empty:
        return jsonify({"error": "No data available"}), 404

    df = df.iloc[::-1]
    df['timestamp'] = df['timestamp'].astype(str)
    return jsonify(df.to_dict(orient='records'))


# ==============================================================================
# PREDICTION ENDPOINTS
# ==============================================================================

@app.route('/predict/traffic', methods=['POST'])
@app.route('/api/predict/traffic', methods=['GET'])
def predict_traffic():
    """2-hour traffic forecast for a given location using LSTM."""
    loc = _get_loc()

    query = f"""
    SELECT vehicle_count FROM model_features
    WHERE location_id = '{loc}'
    ORDER BY timestamp DESC
    LIMIT {lstm.sequence_length}
    """
    df = db.fetch_data(query)
    if df is None or len(df) < lstm.sequence_length:
        # Fallback: use mean if not enough sequence data
        logger.warning(f"Not enough data for LSTM sequence for {loc}. Using fallback.")
        fallback_df = db.fetch_data(
            f"SELECT AVG(vehicle_count) as vc FROM model_features WHERE location_id='{loc}'"
        )
        avg = fallback_df['vc'].iloc[0] if fallback_df is not None and not fallback_df.empty else 300
        return jsonify({"location": loc, "predicted_vehicle_count": round(avg, 0), "note": "fallback_avg"})

    recent_data = df.iloc[::-1]['vehicle_count'].values.reshape(-1, 1)
    pred = lstm.predict(loc, recent_data)

    if pred is None:
        return jsonify({"error": "Prediction failed — LSTM model not loaded"}), 500

    return jsonify({"location": loc, "predicted_vehicle_count": round(pred, 0)})


@app.route('/predict/pollution', methods=['POST'])
@app.route('/api/predict/pollution', methods=['POST'])
def predict_pollution():
    """Predict AQI based on input environmental features."""
    data = request.json
    if not data:
        return jsonify({"error": "No JSON payload provided"}), 400

    pred = xgb_model.predict(data)
    if pred is None:
        return jsonify({"error": "Prediction failed — XGBoost model not loaded"}), 500

    return jsonify({"predicted_aqi": round(pred, 2)})


@app.route('/detect/anomaly', methods=['POST'])
@app.route('/api/predict/anomaly', methods=['POST'])
def check_anomaly():
    """Detect anomalies in sensor readings using Isolation Forest."""
    data = request.json
    if not data:
        return jsonify({"error": "No JSON payload provided"}), 400

    is_anomaly = anomaly_detector.predict(data)
    if is_anomaly is None:
        return jsonify({"error": "Prediction failed — Anomaly model not loaded"}), 500

    return jsonify({"is_anomaly": bool(is_anomaly), "severity": "HIGH" if is_anomaly else "NONE"})


# ==============================================================================
# BATCH PREDICTION
# ==============================================================================

@app.route('/batch', methods=['POST'])
def batch_predict():
    """CSV batch prediction — returns AQI predictions and anomaly flags for each row."""
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded. Use field name 'file'."}), 400

    f = request.files['file']
    if not f.filename.endswith('.csv'):
        return jsonify({"error": "Only CSV files are supported."}), 400

    try:
        df = pd.read_csv(io.StringIO(f.read().decode('utf-8')))
    except Exception as e:
        return jsonify({"error": f"Could not parse CSV: {e}"}), 400

    results = []
    anomaly_count = 0

    for _, row in df.iterrows():
        row_dict = row.to_dict()
        result = dict(row_dict)

        # AQI prediction
        aqi_pred = xgb_model.predict(row_dict)
        result['predicted_aqi'] = round(aqi_pred, 2) if aqi_pred is not None else None

        # Anomaly detection
        is_anomaly = anomaly_detector.predict(row_dict)
        result['is_anomaly'] = bool(is_anomaly) if is_anomaly is not None else False
        if result['is_anomaly']:
            anomaly_count += 1

        results.append(result)

    return jsonify({
        "total_records": len(results),
        "anomalies_found": anomaly_count,
        "results": results
    })


# ==============================================================================
# ANALYTICS ENDPOINTS
# ==============================================================================

@app.route('/models/comparison', methods=['GET'])
def models_comparison():
    """Return all model performance metrics for comparison."""
    return jsonify(MODEL_BENCHMARK)


@app.route('/analytics/rush-hour', methods=['GET'])
def rush_hour_analysis():
    """Analyse average traffic volume by hour of day across all locations."""
    query = """
    SELECT
        hour_of_day,
        AVG(vehicle_count) as avg_traffic,
        AVG(average_speed)  as avg_speed,
        AVG(aqi)            as avg_aqi
    FROM model_features
    WHERE hour_of_day IS NOT NULL
    GROUP BY hour_of_day
    ORDER BY hour_of_day
    """
    df = db.fetch_data(query)
    if df is None or df.empty:
        return jsonify({"error": "No analytics data available"}), 404

    df = df.round(2)
    return jsonify(df.to_dict(orient='records'))


@app.route('/analytics/correlation', methods=['GET'])
def traffic_pollution_correlation():
    """Traffic vs AQI Pearson correlation per location."""
    from scipy.stats import pearsonr

    query = "SELECT location_id, vehicle_count, aqi FROM model_features"
    df = db.fetch_data(query)
    if df is None or df.empty:
        return jsonify({"error": "No data available"}), 404

    df = df.dropna(subset=['vehicle_count', 'aqi'])
    results = []

    for loc in df['location_id'].unique():
        loc_df = df[df['location_id'] == loc]
        if len(loc_df) < 2:
            continue
        r, p = pearsonr(loc_df['vehicle_count'], loc_df['aqi'])
        results.append({
            "location_id": loc,
            "pearson_r": round(r, 4),
            "p_value": round(p, 6),
            "significant": bool(p < 0.05)
        })

    # Overall correlation
    r_all, p_all = pearsonr(df['vehicle_count'], df['aqi'])
    results.append({
        "location_id": "ALL",
        "pearson_r": round(r_all, 4),
        "p_value": round(p_all, 6),
            "significant": bool(p_all < 0.05)
    })

    return jsonify(results)


# ==============================================================================
# ENTRY POINT
# ==============================================================================

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
