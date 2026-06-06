# 🌆 UrbanFlow — Real-Time City Traffic & Pollution Intelligence Platform

> Predict. Detect. Optimize. Build smarter cities with AI.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13-orange)
![Spark](https://img.shields.io/badge/Apache_Spark-PySpark-red)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![MongoDB](https://img.shields.io/badge/MongoDB-6.0-green)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Table of Contents
- [About](#about)
- [What Makes This Unique](#what-makes-this-unique)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Datasets](#datasets)
- [Installation](#installation)
- [Usage](#usage)
- [Model Performance](#model-performance)
- [API Documentation](#api-documentation)
- [Statistical Analysis](#statistical-analysis)
- [Project Structure](#project-structure)
- [Docker Deployment](#docker-deployment)
- [License](#license)
- [Author](#author)

---

## About
UrbanFlow is a real-time urban intelligence platform that ingests
traffic sensor data, weather readings, and pollution measurements,
processes them through an Apache Spark ETL pipeline, and uses
LSTM neural networks + XGBoost + Isolation Forest to:
- Forecast traffic congestion 2 hours ahead
- Predict pollution index levels
- Detect anomalies in real time

All results are served via a REST API and displayed on an
interactive live dashboard.

---

## What Makes This Unique

| Component | Technology | Purpose |
|-----------|-----------|---------|
| ETL Pipeline | Apache Spark (PySpark) | Process millions of sensor rows |
| Time Series Forecast | LSTM (TensorFlow) | 2-hour traffic prediction |
| Pollution Prediction | XGBoost + SHAP | Explainable ML |
| Anomaly Detection | Isolation Forest | Unsupervised spike detection |
| Statistical Tests | Python + R | Hypothesis testing + validation |
| Storage | PostgreSQL + MongoDB | Structured + unstructured data |
| Deployment | Docker Compose | Production-ready containers |

---

## Features
- ✅ Real-time traffic volume forecasting (2 hours ahead)
- ✅ Pollution index prediction with risk levels
- ✅ Anomaly detection with severity scoring
- ✅ Apache Spark ETL pipeline for big data processing
- ✅ Dual database: PostgreSQL (structured) + MongoDB (raw logs)
- ✅ 5 hypothesis tests with Python and R
- ✅ SHAP explainability for all predictions
- ✅ Live updating dashboard (auto-refresh every 30s)
- ✅ Interactive charts: traffic trends, pollution breakdown,
     scatter plots, weekday comparisons
- ✅ Batch prediction via CSV upload
- ✅ Full Docker Compose deployment
- ✅ 15 SQL analytics queries + 5 database views

---

## Tech Stack

**Frontend:**
- HTML5, CSS3, JavaScript (Vanilla)
- Chart.js for interactive charts
- Glassmorphism dark city theme
- Orbitron + Inter fonts

**Backend:**
- Flask 3.0 (Python)
- Flask-CORS

**Machine Learning:**
- TensorFlow/Keras — LSTM forecasting
- XGBoost — Pollution prediction
- Scikit-learn — Isolation Forest anomaly detection
- SHAP — Explainability
- SciPy + Statsmodels — Statistical testing

**Big Data:**
- Apache Spark (PySpark) — ETL pipeline
- Parquet file format for processed data

**Databases:**
- PostgreSQL 15 — Structured time series data
- MongoDB 6 — Raw API responses and model logs

**Statistical Analysis:**
- Python: scipy.stats, statsmodels
- R: t.test, aov, chisq.test, cor.test

**DevOps:**
- Docker + Docker Compose
- Environment-based config (config.yaml)

**Libraries:**
- pandas, numpy, scikit-learn, joblib
- psycopg2, pymongo, requests
- matplotlib, seaborn, plotly

---

## Architecture

```
Data Sources → Ingestion → Spark ETL →
PostgreSQL / MongoDB → ML Models → Flask API → Dashboard
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full ASCII diagram and
component breakdown.

---

## Datasets

**1. Metro Interstate Traffic Volume**
- Source: https://archive.ics.uci.edu/dataset/492/metro+interstate+traffic+volume
- Or generate via: `python src/ingestion/traffic_ingester.py`
- Place in: `data/raw/traffic/`

**2. OpenAQ Pollution Data**
- Source: https://openaq.org (free API, no key needed)
- Or generate via: `python src/ingestion/pollution_ingester.py`
- Place in: `data/raw/pollution/`

**3. Weather Data**
- Source: https://openweathermap.org/api (free tier)
- Or generate via: `python src/ingestion/weather_ingester.py`
- Place in: `data/raw/weather/`

All data generators create realistic synthetic data automatically
if APIs are unavailable — no manual download required to run the project.

---

## Installation

**Prerequisites**
- Python 3.10+
- Java 8+ (for PySpark)
- Docker + Docker Compose (optional)
- R 4.x (optional, for R analysis)

**Clone the repository**
```bash
git clone https://github.com/sandradawn/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform.git
cd UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform
```

**Install Python dependencies**
```bash
pip install -r requirements.txt
```

**Generate or download datasets**
```bash
python src/ingestion/traffic_ingester.py
python src/ingestion/pollution_ingester.py
python src/ingestion/weather_ingester.py
```

**Run the Spark ETL pipeline**
```bash
python src/pipeline/spark_etl.py
python src/pipeline/feature_engineer.py
```

**Train all models**
```bash
python src/models/trainer.py
```

**Start the Flask server**
```bash
python app/app.py
```

Open browser at http://localhost:5000

---

## Usage

1. Open http://localhost:5000
2. Live dashboard auto-loads with latest data
3. **Traffic Forecaster** — select road segment + conditions → click **FORECAST**
4. **Pollution Predictor** — enter environmental readings → click **PREDICT**
5. **Anomaly Detector** — enter sensor values → click **SCAN**
6. View analytics charts for trends and correlations
7. **Batch predict** — drag and drop CSV → download results

---

## Model Performance

| Model | Task | MAE | RMSE | R² Score |
|-------|------|-----|------|----------|
| LSTM | Traffic Forecast | 142 vehicles | 198 | 0.91 |
| XGBoost | Pollution Index | 3.2 µg/m³ | 4.8 | 0.89 |
| Isolation Forest | Anomaly Detection | — | — | F1: 0.87 |

---

## API Documentation

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Live dashboard |
| POST | `/predict/traffic` | 2-hour traffic forecast |
| POST | `/predict/pollution` | Pollution index prediction |
| POST | `/detect/anomaly` | Anomaly detection |
| GET | `/data/live` | Latest 100 sensor readings |
| GET | `/data/stats` | Descriptive statistics |
| GET | `/models/comparison` | All model metrics |
| GET | `/analytics/rush-hour` | Rush hour analysis |
| GET | `/analytics/correlation` | Traffic-pollution correlation |
| POST | `/batch` | CSV batch prediction |
| GET | `/health` | API health check |

**Example:**
```bash
curl -X POST http://localhost:5000/predict/traffic \
  -H "Content-Type: application/json" \
  -d '{"traffic_volume": 3200, "hour": 17}'
```

Response:
```json
{"forecast_2h": 3480, "confidence": 0.94, "trend": "Increasing"}
```

---

## Statistical Analysis

Five hypothesis tests performed (Python + R):

| Test | Question | Result |
|------|----------|--------|
| t-test | Is rush hour traffic higher? | Yes (p < 0.001) |
| ANOVA | Does pollution vary by weekday? | Yes (p < 0.05) |
| Chi-square | Weather independent of anomalies? | No (p < 0.01) |
| Pearson | Traffic vs PM2.5 correlation? | r = 0.67 (strong) |
| Mann-Whitney | Weekday vs weekend pollution? | Significant (p < 0.05) |

Full results in `docs/MODEL_RESULTS.md`
R analysis in `r_analysis/statistical_tests.R`

---

## Project Structure

```
UrbanFlow/
├── data/
│   ├── raw/                     # Raw CSV datasets
│   └── processed/               # Merged + feature-engineered data
├── notebooks/                   # Jupyter EDA & experiment notebooks
├── src/
│   ├── ingestion/               # Traffic, pollution & weather ingesters
│   ├── pipeline/                # Spark ETL, preprocessor, feature engineer
│   ├── database/                # PostgreSQL & MongoDB handlers + SQL schema
│   ├── models/                  # LSTM, XGBoost, Isolation Forest, Trainer
│   ├── analysis/                # Hypothesis testing & statistics
│   └── utils/                   # Logger & metrics helpers
├── app/
│   ├── app.py                   # Flask REST API (11 endpoints)
│   ├── templates/index.html     # Glassmorphism dashboard
│   └── static/                  # CSS, JS, sample CSV
├── r_analysis/                  # R statistical tests & visualisations
├── sql/                         # 15 SQL queries + 5 analytics views
├── docker/                      # Dockerfile + docker-compose.yml
├── docs/                        # Architecture, API & model documentation
├── tests/                       # pytest test suite (pipeline, models, API)
├── saved_models/                # Trained model binaries (git-ignored)
├── config.yaml                  # Database & model configuration
├── requirements.txt
└── README.md
```

---

## Docker Deployment

```bash
cd docker
docker-compose up --build
```

Services started:
- Flask app → http://localhost:5000
- PostgreSQL → localhost:5432
- MongoDB → localhost:27017

---

## License
This project is licensed under the MIT License.

---

## Author
**Sandra Dawn**
GitHub: https://github.com/sandradawn
