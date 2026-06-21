# UrbanFlow — System Architecture & Design Specification

This document provides a deep dive into the software architecture, data design, and technical decisions behind the **UrbanFlow — Real-Time City Traffic & Pollution Intelligence Platform**.

---

## 🏗️ Architectural Overview

UrbanFlow is designed as a decoupled, multi-tier system. It balances resource constraints in local development environments (using SQLite/Pandas fallbacks) with scalability specifications for containerized production environments (using PySpark, PostgreSQL, and MongoDB).

The system architecture is organized into five main layers:

```
┌────────────────────────────────────────────────────────────────────────┐
│                          PRESENTATION LAYER                            │
│                 Vanilla HTML5 / CSS3 / ES6 SPA UI                      │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │ HTTPS / JSON REST
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                            SERVICE LAYER                               │
│              Flask REST API (app.py) & Gunicorn Server                 │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │ SQL Queries / Model Inferences
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        MACHINE LEARNING LAYER                          │
│     TF Keras LSTM  |  XGBoost Regressor  |  Isolation Forest Outlier   │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │ Feature Matrix Extraction
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                      ETL & BIG DATA PIPELINE                           │
│        PySpark / Pandas ETL Engine  & Feature Engineer                 │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │ Database Inserts / Joins
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                           STORAGE LAYER                                │
│       SQLite (Local Dev)  |  PostgreSQL 15  |  MongoDB 6 (Logs)        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🔌 Decoupled Multi-Tier Structure

### 1. Ingestion Layer (`src/ingestion/`)
Responsible for collecting raw measurements at different frequencies:
* **Traffic Ingester**: Simulated inductive-loop detectors writing traffic volume and speed measurements every 15 minutes.
* **Pollution Ingester**: Simulated air quality sensors tracking particulate counts (PM2.5, PM10) and gases (NO2, CO), computing the raw AQI index every 15 minutes.
* **Weather Ingester**: Tracks meteorological readings (temperature, humidity, precipitation, wind speed) hourly.

*Design Decision*: Data is stored in separate tables (`traffic_data`, `pollution_data`, `weather_data`) to decouple data collection from downstream processing.

### 2. ETL and Feature Engineering Layer (`src/pipeline/`)
Bridges the gap between raw data and machine learning features:
* **Temporal Alignment**: Resamples and floors the 15-minute readings to the nearest hour.
* **Aggregations**: Computes hourly averages for each sensor type per location.
* **Inner Join**: Joins the tables to produce a structured feature matrix:
  $$\text{Traffic} \bowtie_{\text{hour, location}} \text{Pollution} \bowtie_{\text{hour, location}} \text{Weather}$$
* **Feature Engineering**: Calculates time-based features (`hour_of_day`, `day_of_week`, `is_weekend`) and rolling window averages (3-hour rolling mean of traffic and AQI).

*Design Decision*: Built using a dual-engine adapter class. If PySpark is available, it uses Spark DataFrames to join the datasets; otherwise, it falls back to Pandas.

### 3. Machine Learning Layer (`src/models/`)
Performs inference using three model types:
* **LSTM (Keras/TensorFlow)**: Renders a 2-hour ahead forecast using a sequence look-back window of 24 hours. Models are trained per location to capture sector-specific trends.
* **XGBoost (Regression)**: Predicts continuous AQI levels. Uses SHAP explainability to compute feature impact factors.
* **Isolation Forest (Scikit-Learn)**: Evaluates multi-dimensional feature vectors to flag anomalous events (traffic accidents, industrial smog) in an unsupervised manner.

### 4. Storage Layer (`src/database/`)
* **Relational Storage**: SQLite stores time-series metrics locally in `data/urbanflow.db`. PostgreSQL is used for structured storage in containerized production deployments.
* **NoSQL Document Storage**: MongoDB stores raw API responses and prediction history logs for model drift audits.

### 5. Serving and Presentation Layer (`app/`)
* **API Service**: Flask serves as the backend controller. It loads serialized models on startup and serves 11 JSON endpoints.
* **Web UI**: A single-page application built with vanilla HTML/CSS/JS. It auto-refreshes every 30 seconds to display real-time metrics, safety gauges, predictions, and analytical charts.

---

## 🔄 Sequence Diagram: Data Pipeline to Inference

This diagram illustrates how data flows through the system, from ingestion to frontend visualization:

```mermaid
sequenceDiagram
    autonumber
    participant Ingestion as Ingestion Scripts
    participant DB as SQLite DB
    participant ETL as ETL & Feature Eng
    participant Models as ML Models (saved_models/)
    participant Flask as Flask REST API
    participant JS as dashboard.js (AJAX)
    participant UI as HTML/CSS Dashboard

    %% 1. Ingestion Phase
    Note over Ingestion, DB: 1. Ingestion Phase (Runs on schedule)
    Ingestion->>DB: Write raw traffic (15-min)
    Ingestion->>DB: Write raw pollution (15-min)
    Ingestion->>DB: Write raw weather (hourly)

    %% 2. Pipeline Phase
    Note over DB, ETL: 2. ETL & Feature Engineering Phase
    ETL->>DB: Read raw tables
    ETL->>ETL: Resample & floor timestamps to hour
    ETL->>ETL: Inner join & compute 3-hour rolling averages
    ETL->>DB: Save aligned rows to model_features table

    %% 3. Training / Model Loading
    Note over DB, Models: 3. Model Bootstrapping
    Models->>DB: Fetch features for training
    Models->>Models: Train LSTM, XGBoost, and Isolation Forest
    Models->>Models: Serialize weights & scalers to disk

    %% 4. Execution / UI Render
    Note over Models, UI: 4. Execution & API Serving
    Flask->>Models: Load models & scalers on startup
    JS->>Flask: GET /api/data/current (every 30s)
    Flask->>DB: SELECT latest record per location
    DB-->>Flask: Return latest metrics
    Flask-->>JS: Send current metrics (JSON)
    JS->>UI: Update KPI cards & AQI gauge
    
    JS->>Flask: GET /api/predict/traffic?location=LOC_A
    Flask->>DB: SELECT last 24h traffic readings
    DB-->>Flask: Return sequence
    Flask->>Models: Feed sequence into LSTM
    Models-->>Flask: Return 2h traffic forecast
    Flask-->>JS: Send traffic forecast (JSON)
    JS->>UI: Render forecast widget & Chart.js plots
```

---

## ⚡ Key Architectural Decisions & Tradeoffs

### Dual ETL Engine (Spark / Pandas fallback)
* **Context**: Production smart city deployments ingest gigabytes of sensor readings hourly, making Apache Spark necessary. However, requiring Spark locally makes setup difficult for local developers.
* **Decision**: We implemented a dual-engine architecture in [spark_etl.py](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/src/pipeline/spark_etl.py). The pipeline detects if PySpark is installed; if not, it falls back to Pandas, ensuring the project remains easy to run locally while being ready for production scale.

### Decoupled Model Inference
* **Context**: Models require different runtimes (Keras/TensorFlow, XGBoost, Scikit-Learn) and sequence sizes.
* **Decision**: We modularized each model into its own class (e.g., `LSTMTrafficForecaster`, `XGBoostPollutionModel`, `AnomalyDetector`). The Flask server loads these modules independently on startup. If a model file is missing or corrupted, the server starts in a degraded state instead of crashing, falling back to historical averages.

### Glassmorphism Dark SPA Architecture
* **Context**: Dashboard applications often reload the page when filters change, causing high server loads and screen flicker.
* **Decision**: We designed the UI as a Single Page Application (SPA). Sections are switched by toggling visibility classes, and data is updated by making asynchronous AJAX calls. This keeps the application responsive and minimizes bandwidth usage.
