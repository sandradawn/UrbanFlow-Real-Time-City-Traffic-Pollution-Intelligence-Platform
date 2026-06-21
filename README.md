# 🌆 UrbanFlow — Real-Time City Traffic & Pollution Intelligence Platform

> **Predict. Detect. Optimize. A production-grade smart city analytics platform leveraging big data ETL, deep learning, explainable AI, and unsupervised anomaly detection.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Flask 3.0](https://img.shields.io/badge/Flask-3.0-green.svg?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![TensorFlow 2.13](https://img.shields.io/badge/TensorFlow-2.13-orange.svg?logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-Regressor-blueviolet.svg?logo=xgboost&logoColor=white)](https://xgboost.readthedocs.io/)
[![Apache Spark](https://img.shields.io/badge/Apache_Spark-PySpark-red.svg?logo=apache-spark&logoColor=white)](https://spark.apache.org/)
[![Docker Compose](https://img.shields.io/badge/Docker-Compose-blue.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Pytest-47%20Passed-brightgreen.svg?logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📖 Table of Contents
- [Project Overview](#-project-overview)
- [Why This Project Is Strong](#-why-this-project-is-strong)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [End-to-End Workflow](#-end-to-end-workflow)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Frontend Deep Dive](#-frontend-deep-dive)
- [Backend Deep Dive](#-backend-deep-dive)
- [Database Deep Dive](#-database-deep-dive)
- [ETL Pipeline Deep Dive](#-etl-pipeline-deep-dive)
- [Machine Learning Deep Dive](#-machine-learning-deep-dive)
- [Testing Deep Dive](#-testing-deep-dive)
- [Docker & Deployment](#-docker--deployment)
- [Screenshots](#-screenshots)
- [What Makes This Project Portfolio-Worthy](#-what-makes-this-project-portfolio-worthy)
- [Future Enhancements](#-future-enhancements)
- [License](#-license)
- [Author](#-author)

---

## 🌆 Project Overview

Modern metropolitan cities face a dual crisis: **traffic congestion** and **air pollution**. These two challenges are intimately linked—heavy traffic congestion leads to idling vehicles, resulting in localized spikes in air pollutants (PM2.5, PM10, CO, NO2). However, municipal monitoring systems typically analyze traffic and air quality in silos.

**UrbanFlow** is an integrated smart city intelligence platform that bridges this gap. It ingests multi-frequency environmental and transportation datasets, processes them through a PySpark-compatible ETL pipeline, and feeds the resulting feature-engineered dataset into a suite of Machine Learning models:
* **LSTM Neural Networks** predict traffic volume 2 hours ahead.
* **XGBoost Regressors** predict Air Quality Index (AQI) with SHAP-based feature importances.
* **Isolation Forest Outliers** identify unsupervised anomalies (traffic accidents, industrial smog events).

All predictions, analytics, and raw data streams are served via an asynchronous Flask REST API and presented on a modern glassmorphism dark-themed dashboard.

---

## 🚀 Why This Project Is Strong

This repository is built to demonstrate production-level software, data, and ML engineering patterns. It is structurally complete, fully tested, and easily deployable.

### ✔ Full Stack Development
* **Frontend**: Crafted as a single-page application (SPA) using vanilla HTML5/CSS3 and JavaScript, utilizing a responsive CSS grid, beautiful glassmorphism dark theme, live-updating widgets, and a custom auto-refresh mechanism.
* **Backend**: Powered by Flask, utilizing structured route modularity, rotating logs, CORS management, and custom JSON responders.

### ✔ Data Engineering
* **ETL Pipeline**: The ETL module utilizes Pandas with standard fallback interfaces for PySpark. It handles timestamp floor alignment, group-by aggregations, and inner joins to compile multi-frequency sensors into a single unified `model_features` table.
* **Feature Engineering**: Incorporates temporal features (`hour_of_day`, `day_of_week`, `is_weekend`) and rolling window averages (3-hour rolling mean of traffic and AQI) to capture recent trends for forecasting.

### ✔ Machine Learning Engineering
* **Deep Learning (LSTM)**: Sequential traffic forecasting using a stacked Long Short-Term Memory network built with TensorFlow/Keras.
* **Supervised Regression (XGBoost)**: Fast and optimized gradient booster for predicting continuous AQI indices.
* **Explainable AI (SHAP)**: Employs Shapley Additive exPlanations to quantify and serialize the exact contribution of each feature (traffic count, temperature, wind speed) to the AQI predictions.
* **Unsupervised Anomaly Detection**: Isolation Forest model automatically flags anomalous events without labeled inputs.

### ✔ Software Architecture
* Decoupled layered design (Ingestion $\rightarrow$ Database $\rightarrow$ ETL Pipeline $\rightarrow$ Feature Engineering $\rightarrow$ ML Modeling $\rightarrow$ REST API $\rightarrow$ Frontend UI).
* Uses Python singletons, custom file managers, and environmental variables for flexible settings overrides.

### ✔ Data Analytics
* Rich SQL analytics suite inside [analytics_queries.sql](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/sql/analytics_queries.sql) featuring 5 distinct database views and 15 complex business queries.
* Comprehensive hypothesis testing suite in both Python (SciPy) and R (Welch's t-test, linear regression, One-Way ANOVA, Mann-Whitney U test) to prove the significance of the datasets.

### ✔ DevOps & MLOps
* Complete containerization using a multi-stage Docker build that minimizes runtime image sizes.
* Orchestrates services (App, PostgreSQL, MongoDB) with isolated volumes and health checks via Docker Compose.
* Standardized validation checks, unit testing, and pipeline assertions.

---

## 📊 Key Features

1. **Real-time Glassmorphism Dashboard**: Fully responsive dashboard that updates automatically every 30 seconds with a visual countdown indicator.
2. **2-Hour Ahead Traffic Volume Forecasting**: Displays predictions from LSTM neural networks trained per location.
3. **AQI Predictor & Risk Meter**: Real-time pollution regression modeling showcasing the current AQI value, safety categories, and dynamically styled gauges.
4. **Unsupervised Anomaly Scanner**: System-wide status checks showing `System Online` or transitioning to a red pulsing `⚠ ANOMALY` banner if traffic or AQI surges.
5. **Interactive Data Visualization**: Real-time multi-axis time-series, rush hour patterns, and scatter correlation charts powered by Chart.js.
6. **Detailed Descriptive Statistics**: Renders complete analytical profiles (`mean`, `std`, `min`, `max`, percentiles) on the fly.
7. **Batch Predictions via Drag-and-Drop**: Users can upload a custom CSV file to compute bulk predictions and download the output results sheet.
8. **11 Production REST API Endpoints**: Modular endpoints supporting health probes, historical lookups, and single/batch ML inferences.
9. **Robust Test Coverage**: 47 automated tests validating pipeline integrity, model saving/loading, and API response contracts.

---

## 📐 System Architecture

The following Mermaid diagram outlines the complete flow of data through the UrbanFlow platform:

```mermaid
graph TD
    %% Ingestion Layer
    subgraph Data Sources & Ingestion
        A[UCI Metro Traffic Sensor] --> IngestTraffic[traffic_ingester.py]
        B[OpenAQ API / Synthetic Gen] --> IngestPollution[pollution_ingester.py]
        C[OpenWeather API / Synth Gen] --> IngestWeather[weather_ingester.py]
    end

    %% Storage Layer
    subgraph Raw Database Storage
        IngestTraffic -->|Insert| T1[(traffic_data Table)]
        IngestPollution -->|Insert| T2[(pollution_data Table)]
        IngestWeather -->|Insert| T3[(weather_data Table)]
    end

    %% Pipeline Layer
    subgraph ETL & Feature Engineering
        T1 & T2 & T3 -->|Extract Raw Data| ETL[spark_etl.py]
        ETL -->|Inner Join & Hour Floor| Features[(Raw model_features Table)]
        Features -->|Calculate Time & Rolling Avgs| FE[feature_engineer.py]
        FE -->|Save Enriched Data| ModelFeatures[(Enriched model_features Table)]
    end

    %% Machine Learning Layer
    subgraph ML Pipeline & Serialization
        ModelFeatures -->|Fetch Clean Features| Trainer[trainer.py]
        Trainer -->|Train LSTM| LSTM[lstm_model.py]
        Trainer -->|Train XGBoost| XGB[xgboost_model.py]
        Trainer -->|Train Isolation Forest| IF[anomaly_model.py]
        LSTM -->|Save weights| S1[lstm_LOC_*.h5 / Scalers]
        XGB -->|Save model| S2[xgboost_aqi.pkl / SHAP json]
        IF -->|Save model| S3[isolation_forest.pkl]
    end

    %% Serving & Presentation Layer
    subgraph Serving & UI
        S1 & S2 & S3 & ModelFeatures -->|Model Load & SQL Query| Flask[app.py Flask API]
        Flask -->|REST JSON Endpoints| JS[dashboard.js AJAX Client]
        JS -->|Render DOM & Charts| HTML[index.html SPA UI]
    end

    classDef ing fill:#234,stroke:#345,stroke-width:2px,color:#fff;
    classDef db fill:#131,stroke:#242,stroke-width:2px,color:#fff;
    classDef pipe fill:#442,stroke:#553,stroke-width:2px,color:#fff;
    classDef ml fill:#424,stroke:#535,stroke-width:2px,color:#fff;
    classDef ui fill:#133,stroke:#244,stroke-width:2px,color:#fff;

    class IngestTraffic,IngestPollution,IngestWeather ing;
    class T1,T2,T3,Features,ModelFeatures db;
    class ETL,FE pipe;
    class LSTM,XGB,IF,Trainer ml;
    class Flask,JS,HTML ui;
```

---

## 🔄 End-to-End Workflow

The platform operates as a continuous pipeline divided into distinct computational stages:

### Step 1: Raw Ingestion
Data is generated in parallel at 15-minute intervals across 5 geographical sectors (`LOC_A` to `LOC_E`). If web services are available, the scripts pull live metrics; otherwise, they generate realistic, correlated synthetic distributions that mimic urban commutations, thermal weather inversions, and rain-cleansing factors. The data is written to standard relational tables.

### Step 2: Big Data ETL Alignment
Sensor timestamps are floored to the nearest hour. Traffic, pollution, and weather tables are joined using a SQL inner join:
$$\text{Traffic} \bowtie_{\text{hour, location}} \text{Pollution} \bowtie_{\text{hour, location}} \text{Weather}$$
This eliminates partial records and yields a standardized base feature table.

### Step 3: Rolling Feature Engineering
Using the base feature table, the feature engineer extracts categorical temporal embeddings (`hour_of_day`, `day_of_week`, `is_weekend`) and computes 3-hour rolling averages per location. This ensures the ML models have access to temporal context and localized history.

### Step 4: Model Training and Serialization
Trained models and data scalers are serialized to `saved_models/` for offline/online serving.
* **Traffic LSTM**: Trained independently per location on vehicle counts.
* **Pollution XGBoost**: Trained globally on environmental metrics, and outputs SHAP values to explain feature contribution.
* **Isolation Forest**: Fits unsupervised variables to detect multi-dimensional outlier events.

### Step 5: Web API & Frontend Presentation
The Flask server loads the models on startup. The frontend requests the latest metrics using AJAX calls every 30 seconds. If an anomaly is scanned, the UI highlights it. Users can request on-demand predictions, review model evaluation metrics, or drag-and-drop CSV files for bulk processing.

---

## 🛠 Technology Stack

| Category | Technologies | Detail |
|----------|--------------|--------|
| **Frontend UI** | HTML5, CSS3 (Vanilla), JavaScript (ES6) | Responsive SPA, glassmorphism dark theme, dynamic CSS gauges. |
| **Data Visualization** | Chart.js 4.4 | Dual-axis line charts, rush hour bar charts, scatter correlation plots. |
| **Backend REST API** | Flask 3.1.3, Flask-CORS | Python REST server, rotatable logs, custom error handlers. |
| **Database Engines** | SQLite 3, PostgreSQL 15, MongoDB 6.0 | SQLite local fallback, relational time-series, NoSQL log storage. |
| **Data Engineering** | Pandas 2.2.1, PySpark 3.5.0 | Multi-frequency time-series joins, rolling window aggregations. |
| **Deep Learning** | TensorFlow 2.13.0, Keras | Sequential forecasting via stacked LSTM layers. |
| **Gradient Boosting** | XGBoost 2.0.3, SHAP | Air Quality regression, Shapley Additive Explainability. |
| **Outlier Detection** | Scikit-learn 1.5.0 (Isolation Forest) | Unsupervised contamination filtering for anomaly detection. |
| **Statistical Testing** | SciPy, Statsmodels, R 4.x | t-test, ANOVA, Pearson correlation, regression, Mann-Whitney. |
| **Testing Framework** | Pytest 7.4.2 | 47 integration and unit tests validating API & ML weights. |
| **Deployment & DevOps** | Docker, Docker Compose | Multi-stage slim builds, named persistent volumes, health probes. |

---

## 📂 Project Structure

```
UrbanFlow/
├── config.yaml                     # Database & model configurations
├── run_pipeline.py                 # Master pipeline runner (Steps 1 to 7)
├── run_pipeline.bat                # Windows batch command for pipeline execution
├── run_server.bat                  # Windows batch command for Flask server startup
├── requirements.txt                # Pinned production python packages
├── LICENSE                         # MIT License file
├── CONTRIBUTING.md                 # Guidelines for developers and contributors
│
├── app/                            # Web Serving Layer
│   ├── app.py                      # Flask Server (11 endpoints, model loading, API routing)
│   ├── templates/
│   │   └── index.html              # Main single-page application dashboard template
│   └── static/
│       ├── css/
│       │   └── style.css           # Premium glassmorphism layout & animations stylesheet
│       ├── js/
│       │   └── dashboard.js        # Main AJAX client, charting logic, auto-refresh system
│       └── sample.csv              # Downloadable CSV template for batch processing
│
├── src/                            # Application Logic & Processing Modules
│   ├── database/
│   │   ├── db_handler.py           # SQLite handler with Pandas read/write interfaces
│   │   └── schema.sql              # Core SQLite schemas, indexes, and views
│   ├── ingestion/
│   │   ├── traffic_ingester.py     # Simulates/Ingests traffic counts at 15-min intervals
│   │   ├── pollution_ingester.py   # Simulates/Ingests PM2.5, PM10, NO2, CO, and AQI
│   │   └── weather_ingester.py     # Simulates/Ingests temperature, humidity, precipitation
│   ├── pipeline/
│   │   ├── spark_etl.py            # Joins traffic, pollution, and weather on hour floor
│   │   └── feature_engineer.py     # Adds temporal codes and 3-hour rolling averages
│   ├── models/
│   │   ├── lstm_model.py           # TensorFlow LSTM class for traffic time-series prediction
│   │   ├── xgboost_model.py        # XGBoost regressor class with SHAP explainability
│   │   ├── anomaly_model.py        # Isolation Forest outlier model class
│   │   └── trainer.py              # Training script that orchestrates all ML models
│   ├── analysis/
│   │   └── stats_tests.py          # Python hypothesis tests (t-test, correlation, ANOVA)
│   └── utils/
│       ├── logger.py               # Custom colorized logging module
│       └── metrics.py              # Performance calculations (MAE, RMSE, R2, F1, Precision)
│
├── sql/                            # Database Analytics View & Business Logic
│   └── analytics_queries.sql       # 5 views and 15 complex analytic queries
│
├── r_analysis/                     # R Analysis Assets
│   └── statistical_tests.R         # R script performing t-tests, regressions, and ANOVAs
│
├── docker/                         # Containerization Assets
│   ├── Dockerfile                  # Multi-stage production container build file
│   └── docker-compose.yml          # Container configuration for App, Postgres, and MongoDB
│
├── docs/                           # Project Documentation
│   ├── ARCHITECTURE.md             # Systems design & component breakdown
│   ├── API.md                      # JSON REST API documentation and examples
│   ├── MODEL_RESULTS.md            # Statistical findings & machine learning metrics
│   ├── DATABASE_SCHEMA.md          # Deep-dive of tables, view aggregations, indexes
│   ├── DATA_PIPELINE.md            # Data engineering design & ETL operations guide
│   └── screenshots/                # Real-time dashboard view screenshots
│
└── tests/                          # Automated Testing Suite
    ├── test_api.py                 # Integration tests for Flask routing
    ├── test_models.py              # Unit tests for LSTM, XGBoost, and anomaly weights
    └── test_pipeline.py            # Unit tests for database inserts and ETL joins
```

---

## 🎨 Frontend Deep Dive

The UI is built as a single-page application (SPA) that communicates with the Flask server using asynchronous AJAX calls. It is divided into four sections: **Dashboard**, **Analytics**, **AI Models**, and **Batch**.

* **Dashboard View**: Contains five KPI cards (Traffic, AQI, Temperature, Average Speed, Humidity) and an AQI safety gauge. It also features a dual-axis line chart tracking Traffic and AQI trends over the last 24 hours.
* **Analytics View**: Displays a table of descriptive statistics for all sensor readings alongside traffic distribution histograms.
* **AI Models View**: Renders performance metrics for the three models, showing MAE, RMSE, R² scores, and F1 metrics.
* **Batch View**: Displays a file drop zone where users can upload a CSV, trigger real-time bulk predictions, and download the results.

All features are tied into the state object in [dashboard.js](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/app/static/js/dashboard.js):
```javascript
const state = {
  location: 'LOC_A',
  historyChart:      null,
  trafficSparkline:  null,
  rushHourChart:     null,
  correlationChart:  null,
  analyticsLoaded:   false,
  modelsLoaded:      false,
};
```
Whenever a user switches the location selector dropdown, `loadDashboard()` fetches the updated metrics and triggers animation updates.

---

## 🔌 Backend Deep Dive

The Flask server ([app.py](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/app/app.py)) handles all API routing. Below is the API routing matrix:

| Method | Endpoint | Description | Query / Request Parameters | Response Keys |
|--------|----------|-------------|----------------------------|---------------|
| **GET** | `/` | Renders HTML Dashboard. | None | HTML Document |
| **GET** | `/health` | In-depth service health check. | None | `status`, `db`, `models` (lstm, xgboost, anomaly), `timestamp` |
| **GET** | `/api/status` | Lightweight liveness probe. | None | `status`, `timestamp` |
| **GET** | `/data/live` | Latest 100 system-wide readings. | None | Array of `timestamp`, `location_id`, `vehicle_count`, `aqi`, `temperature` |
| **GET** | `/data/stats` | Descriptive statistics. | None | Objects containing stats (`count`, `mean`, `std`, `min`, `max`, etc.) |
| **GET** | `/api/data/current` | Latest reading for each location. | None | Array of location records. |
| **GET** | `/api/data/history` | Historical metrics for charts. | `location` (default LOC_A), `limit` (default 24) | Array of records matching location. |
| **POST/GET** | `/api/predict/traffic` | Traffic volume forecast. | `location` (default LOC_A) | `location`, `predicted_vehicle_count` |
| **POST** | `/api/predict/pollution` | AQI regression forecast. | JSON body of environmental features. | `predicted_aqi` |
| **POST** | `/api/predict/anomaly` | Scan readings for anomalies. | JSON body of sensor features. | `is_anomaly`, `severity` |
| **POST** | `/batch` | Run bulk predictions. | Multipart file upload (`file` parameter) | `total_records`, `anomalies_found`, `results` |

### JSON Request/Response Example (`/api/predict/pollution`)
* **Request (POST)**:
  ```json
  {
    "vehicle_count": 450,
    "average_speed": 28.5,
    "temperature": 24.0,
    "humidity": 63.0,
    "precipitation": 0.0,
    "wind_speed": 3.2,
    "hour_of_day": 9,
    "is_weekend": 0
  }
  ```
* **Response (200 OK)**:
  ```json
  {
    "predicted_aqi": 82.4
  }
  ```

---

## 💾 Database Deep Dive

UrbanFlow uses SQLite as its default database engine (with PostgreSQL support configured for containerized environments). The schema contains four core tables:

```
┌─────────────────────────────────────────────────────────────┐
│                       DATABASE SCHEMA                       │
├───────────────────┬───────────────────┬─────────────────────┤
│   traffic_data    │  pollution_data   │    weather_data     │
├───────────────────┼───────────────────┼─────────────────────┤
│ id (PK)           │ id (PK)           │ id (PK)             │
│ timestamp         │ timestamp         │ timestamp           │
│ location_id       │ location_id       │ location_id         │
│ vehicle_count     │ pm25              │ temperature         │
│ average_speed     │ pm10              │ humidity            │
│ congestion_level  │ no2               │ precipitation       │
│                   │ co                │ wind_speed          │
│                   │ aqi               │                     │
└───────────────────┴───────────────────┴─────────────────────┘
                                  │
                                  ▼
                    ┌───────────────────────────┐
                    │      model_features       │
                    ├───────────────────────────┤
                    │ id (PK)                   │
                    │ timestamp (Indexed)       │
                    │ location_id               │
                    │ vehicle_count             │
                    │ average_speed             │
                    │ pm25                      │
                    │ aqi                       │
                    │ temperature               │
                    │ humidity                  │
                    │ precipitation             │
                    │ wind_speed                │
                    │ hour_of_day               │
                    │ day_of_week               │
                    │ is_weekend                │
                    │ traffic_rolling_avg_1h    │
                    │ pollution_rolling_avg_1h  │
                    └───────────────────────────┘
```

Performance is optimized via timestamp indices:
```sql
CREATE INDEX IF NOT EXISTS idx_features_timestamp ON model_features(timestamp);
```
Analytical views aggregate these metrics for reporting. For instance, the weekday vs weekend traffic comparison view aggregates vehicle counts to analyze commuting patterns:
```sql
CREATE VIEW IF NOT EXISTS v_weekend_comparison AS
SELECT 
    is_weekend,
    location_id,
    AVG(vehicle_count) as avg_volume,
    AVG(average_speed) as avg_speed
FROM model_features
GROUP BY is_weekend, location_id;
```

---

## ⚙️ ETL Pipeline Deep Dive

The ETL pipeline [spark_etl.py](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/src/pipeline/spark_etl.py) aligns and consolidates incoming streams into clean features:

1. **Extraction**: Reads raw tables (`traffic_data`, `pollution_data`, `weather_data`).
2. **Transformation**:
   * Timestamps are floored to the nearest hour.
   * Group-by aggregations run on `timestamp` and `location_id` to compute hourly means.
   * An inner join merges the tables, creating a consistent row for each hour/location.
3. **Loading**: Writes the aligned dataset into the `model_features` table, replacing it to prevent duplicates.

```
[Raw Tables] ────> [Floor Timestamp to Hour] ────> [Calculate Means] ────> [Inner Join] ────> [Save to model_features]
```

### Business Value
Raw sensor streams are messy and arrive at different frequencies. Aligning traffic counts, pollution data, and weather metrics into an hourly format makes the data ready for machine learning models and analytics.

---

## 🤖 Machine Learning Deep Dive

```
                                      ┌───────────────┐
                          ┌──────────>│   Traffic     │───> [ 2h Forecast ]
                          │           │  LSTM Model   │
                          │           └───────────────┘
  ┌───────────────────┐   │           ┌───────────────┐
  │  model_features   │───┼──────────>│  AQI XGBoost  │───> [ AQI Regression ]
  └───────────────────┘   │           │     Model     │
                          │           └───────────────┘
                          │           ┌───────────────┐
                          └──────────>│   Isolation   │───> [ Anomaly Flag ]
                                      │ Forest Outlier│
                                      └───────────────┘
```

### 1. LSTM Traffic Forecaster
* **Why LSTM?** Long Short-Term Memory networks are well-suited for capturing seasonal trends and time-series dependencies in traffic data.
* **Input**: A 24-hour sequence of vehicle counts.
* **Architecture**: A Sequential network featuring two stacked LSTM layers (50 units each, ReLU activation), Dropout layers (0.2) to prevent overfitting, and a Dense output layer.
* **Training**: Scaled using a per-location MinMaxScaler, trained for 5 epochs using MSE loss and the Adam optimizer.
* **Output**: Predicted vehicle count for 2 hours ahead.

### 2. XGBoost Pollution Regressor
* **Why XGBoost?** Extreme Gradient Boosting is fast, highly accurate, and excels at tabular regression tasks.
* **Features Used**: `vehicle_count`, `average_speed`, `temperature`, `humidity`, `precipitation`, `wind_speed`, `hour_of_day`, `is_weekend`.
* **Explainability (SHAP)**: On training, the pipeline computes Shapley values using `shap.Explainer` to identify key feature importance and saves the results to `shap_importance.json` for visualization.
* **Output**: Continuous AQI value.

### 3. Unsupervised Isolation Forest Anomaly Detector
* **Why Isolation Forest?** Isolates anomalous patterns by randomly partitioning features. Outliers require fewer splits to isolate, making them easy to identify.
* **Input features**: `vehicle_count`, `average_speed`, `pm25`, `aqi`.
* **Output**: Binary flag (anomaly vs normal).

---

## 🧪 Testing Deep Dive

Our test suite is written using `pytest` and contains **47 unit and integration tests** checking:
* [test_api.py](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/tests/test_api.py): Validates API route responses, error codes, payload formats, and batch prediction uploads.
* [test_models.py](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/tests/test_models.py): Verifies shape validations, model serialization, predictions, and MinMaxScaler transforms.
* [test_pipeline.py](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/tests/test_pipeline.py): Assures SQL connection stability, ETL transformations, and feature engineering calculations.

### Test Results
```
tests\test_api.py .................                             [ 36%]
tests\test_models.py ...................                        [ 76%]
tests\test_pipeline.py ...........                              [100%]

============================= 47 passed in 10.96s =============================
```
Passing all 47 tests ensures the pipeline, database operations, and machine learning models are reliable and behave as expected.

---

## 🐳 Docker & Deployment

The platform is containerized using a multi-stage Docker build, and Docker Compose orchestrates the three services:

* **`urbanflow` (App Service)**: Runs the Flask backend on port 5000. It executes the data pipeline on startup before launching the web server.
* **`postgres` (Relational DB)**: PostgreSQL instance storing the structured time-series tables on port 5432.
* **`mongo` (Document Store)**: MongoDB instance on port 27017 used to store raw logs and unstructured predictions.

```
             ┌───────────────────┐
             │  Docker Compose   │
             └─────────┬─────────┘
                       │
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼
┌──────────────┐┌──────────────┐┌──────────────┐
│  urbanflow   ││   postgres   ││    mongo     │
│ Flask on 5000││ DB on port   ││ DB on port   │
└──────────────┘└──────────────┘└──────────────┘
```

### Local Deployment
To build and start the containers, run:
```bash
cd docker
docker-compose up --build -d
```
Once started, the dashboard is available at `http://localhost:5000`.

---

## 🖼️ Screenshots

Below are screenshots of the dashboard sections:

### 1. Main Dashboard View (Location A)
Displays live metrics, the AQI safety gauge, predictions, and a 24-hour historical trend chart.

![Main Dashboard View](docs/screenshots/dashboard_main.png)

---

### 2. Sector Selection (Location C - Anomaly Flag)
Demonstrates location switching. Location C triggers an unsupervised anomaly flag, updating the header banner.

![Location C Anomaly View](docs/screenshots/dashboard_loc_c.png)

---

### 3. Analytics View
Displays descriptive statistics and correlation charts.

![Analytics View](docs/screenshots/dashboard_analytics.png)

---

### 4. Machine Learning Model Performance
Displays validation metrics for the LSTM, XGBoost, and Isolation Forest models.

![Model Performance View](docs/screenshots/dashboard_models.png)

---

### 5. CSV Batch Upload
Allows drag-and-drop batch predictions.

![Batch Processing View](docs/screenshots/dashboard_batch.png)

---

## 🌟 What Makes This Project Portfolio-Worthy?

UrbanFlow stands out as a portfolio project because it integrates software, data, and ML engineering into a single system:

1. **System Integration**: Shows how ingestion, database storage, ETL, ML modeling, and a web API connect to form a cohesive application.
2. **Robust Fallbacks**: The code handles missing resources gracefully (e.g. falling back from PySpark to Pandas, or using location averages if historical data is insufficient for LSTM).
3. **Pristine UI Design**: Uses modern CSS styles (glassmorphism, custom scrollbars, transitions) to create an engaging user interface.
4. **Complete Test Suite**: Standardizes testing across data, model, and API layers to ensure code quality.

---

## 🔮 Future Enhancements

* **Apache Kafka Ingestion**: Hook up Kafka for real-time streaming ingestion.
* **Kubernetes Orchestration**: Create Helm charts for scalable Kubernetes deployment.
* **Model Drift Monitoring**: Implement drift tracking using tools like Evidently AI.
* **CI/CD Pipeline**: Create GitHub Actions to automate unit testing and Docker builds.

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author
**Sandra Dawn**  
* GitHub: [@sandradawn](https://github.com/sandradawn)  
* Project Link: [UrbanFlow Platform](https://github.com/sandradawn/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform)
