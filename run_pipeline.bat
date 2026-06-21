@echo off
set PYTHONPATH=%cd%
echo Running Data Pipeline...

echo --- Ingesting Traffic Data ---
venv\Scripts\python.exe src\ingestion\traffic_ingester.py

echo --- Ingesting Pollution Data ---
venv\Scripts\python.exe src\ingestion\pollution_ingester.py

echo --- Ingesting Weather Data ---
venv\Scripts\python.exe src\ingestion\weather_ingester.py

echo --- Running ETL ---
venv\Scripts\python.exe src\pipeline\spark_etl.py

echo --- Feature Engineering ---
venv\Scripts\python.exe src\pipeline\feature_engineer.py

echo --- Training Models ---
venv\Scripts\python.exe src\models\trainer.py

echo Pipeline Complete!
