# Contributing to UrbanFlow

Thank you for your interest in contributing to **UrbanFlow — Real-Time City Traffic & Pollution Intelligence Platform**! We welcome contributions from developers, data scientists, and technical writers of all experience levels.

This guide outlines our development workflow and setup instructions to help you get started quickly.

---

## 🛠️ Getting Started

### 1. Prerequisites
Ensure you have the following installed on your machine:
* **Python 3.10+**
* **Git**
* **Java 8+** (Required if using Apache Spark for ETL processing)
* **Docker & Docker Compose** (Optional, for containerized deployment)

### 2. Fork and Clone
1. Fork the repository on GitHub.
2. Clone your fork locally:
   ```bash
   git clone https://github.com/your-username/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform.git
   cd UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform
   ```

### 3. Setup Virtual Environment
Create and activate a Python virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
Install all required packages:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 🚀 Running the Platform

### 1. Ingest Data & Train Models
You can run the end-to-end data processing and model training pipeline using the master script:
```bash
python run_pipeline.py
```
This script runs the following steps:
1. Initializes the database schema (`data/urbanflow.db`).
2. Ingests simulated/synthetic traffic, pollution, and weather readings.
3. Runs the ETL process (Pandas or PySpark) to clean and join tables.
4. Performs feature engineering (rolling averages, time-based features).
5. Trains and serializes the Machine Learning models (LSTM, XGBoost, Isolation Forest) into `saved_models/`.

*Note: Use `python run_pipeline.py --skip-train` to execute the data ingestion and ETL steps without retraining the machine learning models.*

### 2. Start the API & Dashboard
Once data is prepared and models are trained, launch the Flask application:
```bash
python app/app.py
```
Open your browser and navigate to `http://localhost:5000` to view the real-time glassmorphism dashboard.

---

## 🧪 Testing

We use `pytest` for unit and integration testing. All tests are located in the `tests/` directory.

To run the test suite:
```bash
pytest
```

Make sure that any modifications or new features pass all existing tests before submitting a Pull Request.

---

## 📐 Code Style and Standards

To maintain a high-quality codebase, we follow these practices:
* **PEP 8 Guidelines**: Follow Python's style guide for code layout and naming conventions.
* **Docstrings**: Include clear, descriptive docstrings for all modules, classes, and public functions.
* **Git Commit Messages**: Write descriptive commit messages. We prefer semantic prefix headers like:
  * `feat: add real-time AQI prediction warning system`
  * `fix: resolve division by zero in average speed calculations`
  * `docs: update API documentation endpoints`
  * `test: add unit tests for LSTM sequencer`

---

## 📬 Submitting a Pull Request (PR)

1. Create a descriptive branch for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```
2. Commit your changes locally. Ensure your commits are focused and logically grouped.
3. Push the branch to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```
4. Open a Pull Request from your branch against the `main` branch of the upstream repository.
5. Provide a summary of the problem solved, your changes, and any test results in the PR description.
