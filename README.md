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



## 🌆  Overview

Modern metropolitan cities face a dual crisis: **traffic congestion** and **air pollution**. These two challenges are intimately linked—heavy traffic congestion leads to idling vehicles, resulting in localized spikes in air pollutants (PM2.5, PM10, CO, NO2). However, municipal monitoring systems typically analyze traffic and air quality in silos.

**UrbanFlow** is an integrated smart city intelligence platform that bridges this gap. It ingests multi-frequency environmental and transportation datasets, processes them through a PySpark-compatible ETL pipeline, and feeds the resulting feature-engineered dataset into a suite of Machine Learning models:
* **LSTM Neural Networks** predict traffic volume 2 hours ahead.
* **XGBoost Regressors** predict Air Quality Index (AQI) with SHAP-based feature importances.
* **Isolation Forest Outliers** identify unsupervised anomalies (traffic accidents, industrial smog events).

All predictions, analytics, and raw data streams are served via an asynchronous Flask REST API and presented on a modern glassmorphism dark-themed dashboard.

---

## 🚀 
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



## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author
**Sandra Dawn**  
* GitHub: [@sandradawn](https://github.com/sandradawn)  
* Project Link: [UrbanFlow Platform](https://github.com/sandradawn/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform)
