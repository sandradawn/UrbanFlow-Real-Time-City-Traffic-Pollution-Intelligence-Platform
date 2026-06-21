# UrbanFlow — REST API Reference Guide

This document specifies the REST API endpoints served by the **UrbanFlow** backend Flask server. 

* **Base URL**: `http://localhost:5000`
* **Response Content-Type**: `application/json` (All successful endpoints return a JSON payload).
* **Cross-Origin Resource Sharing (CORS)**: Enabled globally via `flask_cors`.

---

## 🗺️ API Routing Matrix

| HTTP Method | Route Endpoint | Purpose | Request Parameters / JSON Body | Output Response JSON Keys |
| :--- | :--- | :--- | :--- | :--- |
| **GET** | `/` | Serves dashboard UI. | None | *Raw HTML page* |
| **GET** | `/health` | In-depth status check. | None | `status`, `db`, `models`, `timestamp` |
| **GET** | `/api/status` | Lightweight liveness probe. | None | `status`, `timestamp` |
| **GET** | `/data/live` | Fetches 100 recent rows. | None | Array of sensor records |
| **GET** | `/data/stats` | Computes descriptive stats. | None | Nested keys of statistical values |
| **GET** | `/api/data/current` | Latest row for each location. | None | Array of location records |
| **GET** | `/api/data/history` | Historical timeline for charts. | `location` (string), `limit` (int) | Array of sorted records |
| **POST/GET** | `/api/predict/traffic` | LSTM traffic forecast. | `location` (string) | `location`, `predicted_vehicle_count` |
| **POST** | `/api/predict/pollution` | XGBoost AQI predictor. | Input features dictionary | `predicted_aqi` |
| **POST** | `/api/predict/anomaly` | Scan for anomalies. | Input features dictionary | `is_anomaly`, `severity` |
| **POST** | `/batch` | Bulk CSV forecast upload. | CSV Multipart File | `total_records`, `anomalies_found`, `results` |

---

## 📡 Endpoint Specifications & Examples

### 1. Health Probe (`GET /health`)
Determines the health status of the application, database connectivity, and serialized model loading status.

* **Request Example**:
  ```bash
  curl -X GET http://localhost:5000/health
  ```
* **Response Payload (200 OK)**:
  ```json
  {
    "status": "healthy",
    "db": "connected",
    "models": {
      "lstm": true,
      "xgboost": true,
      "anomaly": true
    },
    "timestamp": "2026-06-21T21:14:00.123456"
  }
  ```

---

### 2. Lightweight Probe (`GET /api/status`)
Lightweight liveness ping used by the dashboard UI to monitor backend connectivity.

* **Request Example**:
  ```bash
  curl -X GET http://localhost:5000/api/status
  ```
* **Response Payload (200 OK)**:
  ```json
  {
    "status": "healthy",
    "timestamp": "2026-06-21T21:14:02.123456"
  }
  ```

---

### 3. Descriptive Stats (`GET /data/stats`)
Computes metrics (count, mean, standard deviation, min, max, and percentiles) for the core variables in the database.

* **Request Example**:
  ```bash
  curl -X GET http://localhost:5000/data/stats
  ```
* **Response Payload (200 OK)**:
  ```json
  {
    "vehicle_count": {
      "count": 720.0,
      "mean": 345.12,
      "std": 142.34,
      "min": 45.0,
      "25%": 210.0,
      "50%": 340.0,
      "75%": 480.0,
      "max": 820.0
    },
    "aqi": {
      "count": 720.0,
      "mean": 84.5,
      "std": 32.1,
      "min": 12.0,
      "25%": 54.0,
      "50%": 81.0,
      "75%": 105.0,
      "max": 195.0
    },
    "temperature": {
      "count": 720.0,
      "mean": 22.45,
      "std": 5.12,
      "min": 10.2,
      "25%": 18.4,
      "50%": 22.1,
      "75%": 26.8,
      "max": 35.4
    }
  }
  ```

---

### 4. Location History Timeline (`GET /api/data/history`)
Fetches historical records for a location, sorted chronologically. Used to plot analytics and historical trend charts.

* **Query Parameters**:
  * `location` (Optional, string): Target location (`LOC_A` to `LOC_E`). Defaults to `LOC_A`.
  * `limit` (Optional, integer): Number of records to return. Defaults to `24`.
* **Request Example**:
  ```bash
  curl -X GET "http://localhost:5000/api/data/history?location=LOC_C&limit=2"
  ```
* **Response Payload (200 OK)**:
  ```json
  [
    {
      "timestamp": "2026-06-21 19:00:00",
      "vehicle_count": 482.0,
      "aqi": 112.0,
      "temperature": 26.4
    },
    {
      "timestamp": "2026-06-21 20:00:00",
      "vehicle_count": 512.0,
      "aqi": 118.0,
      "temperature": 25.8
    }
  }
  ```

---

### 5. LSTM Traffic Volume Forecast (`GET /api/predict/traffic`)
Retrieves the 24-hour historical window from the database, feeds it into the LSTM neural network, and returns a 2-hour ahead traffic volume forecast.

* **Query Parameters**:
  * `location` (Optional, string): Target location (`LOC_A` to `LOC_E`). Defaults to `LOC_A`.
* **Request Example**:
  ```bash
  curl -X GET "http://localhost:5000/api/predict/traffic?location=LOC_A"
  ```
* **Response Payload (200 OK)**:
  ```json
  {
    "location": "LOC_A",
    "predicted_vehicle_count": 342.0
  }
  ```

---

### 6. XGBoost AQI Regression Forecast (`POST /api/predict/pollution`)
Predicts the AQI index based on input traffic and meteorological features using the trained XGBoost Regressor model.

* **JSON Body Parameters**:
  * `vehicle_count` (Integer): Count of vehicles per hour.
  * `average_speed` (Float): Average vehicle speed in km/h.
  * `temperature` (Float): Local ambient temperature in °C.
  * `humidity` (Float): Relative humidity percentage.
  * `precipitation` (Float): Hourly precipitation level in mm.
  * `wind_speed` (Float): Local wind speed in km/h.
  * `hour_of_day` (Integer): Hour (0-23).
  * `is_weekend` (Integer): Weekend flag (1 for Saturday/Sunday, 0 otherwise).
* **Request Example**:
  ```bash
  curl -X POST http://localhost:5000/api/predict/pollution \
    -H "Content-Type: application/json" \
    -d '{"vehicle_count":520,"average_speed":32.5,"temperature":28.0,"humidity":55.0,"precipitation":0.0,"wind_speed":4.5,"hour_of_day":17,"is_weekend":0}'
  ```
* **Response Payload (200 OK)**:
  ```json
  {
    "predicted_aqi": 102.45
  }
  ```

---

### 7. Outlier Anomaly Scanner (`POST /api/predict/anomaly`)
Scans a sensor packet for anomalies (e.g., traffic incidents or pollution spikes) using the trained Isolation Forest model.

* **JSON Body Parameters**:
  * `vehicle_count` (Integer): Count of vehicles per hour.
  * `average_speed` (Float): Average vehicle speed in km/h.
  * `pm25` (Float): Fine particulate matter concentration in µg/m³.
  * `aqi` (Float): Air Quality Index.
* **Request Example**:
  ```bash
  curl -X POST http://localhost:5000/api/predict/anomaly \
    -H "Content-Type: application/json" \
    -d '{"vehicle_count":950,"average_speed":6.2,"pm25":110.0,"aqi":185.0}'
  ```
* **Response Payload (200 OK)**:
  ```json
  {
    "is_anomaly": true,
    "severity": "HIGH"
  }
  ```

---

### 8. Bulk CSV Batch Processing (`POST /batch`)
Processes a CSV file containing sensor records, running AQI predictions and anomaly scans on each row, and returns the compiled results.

* **Request Format**: `multipart/form-data`
* **File Key**: `file` (Upload must be a `.csv` file).
* **Required CSV Columns**: `vehicle_count`, `average_speed`, `pm25`, `aqi`, `temperature`, `humidity`, `precipitation`, `wind_speed`, `hour_of_day`, `is_weekend`.
* **Request Example**:
  ```bash
  curl -X POST http://localhost:5000/batch \
    -F "file=@app/static/sample.csv"
  ```
* **Response Payload (200 OK)**:
  ```json
  {
    "total_records": 3,
    "anomalies_found": 1,
    "results": [
      {
        "vehicle_count": 300,
        "average_speed": 45.0,
        "predicted_aqi": 68.20,
        "is_anomaly": false
      },
      {
        "vehicle_count": 920,
        "average_speed": 8.0,
        "predicted_aqi": 142.50,
        "is_anomaly": true
      }
    ]
  }
  ```

---

## ❌ Error Codes & Troubleshooting

When a request fails, the API returns a structured error response:

```json
{
  "error": "Error message description details"
}
```

### Common HTTP Status Codes
* **`400 Bad Request`**: Missing request payloads, invalid JSON, or wrong upload file extensions (e.g., uploading a non-CSV file to `/batch`).
* **`404 Not Found`**: Returned when the database is empty or queries return zero rows.
* **`500 Internal Server Error`**: Returned when a machine learning model file fails to load or inference fails.
