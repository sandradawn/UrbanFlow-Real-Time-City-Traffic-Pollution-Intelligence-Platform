"""
run_pipeline.py
───────────────
Master pipeline runner for UrbanFlow.
Executes all steps sequentially:
  1. Initialize database schema
  2. Ingest traffic data
  3. Ingest pollution data
  4. Ingest weather data
  5. Run Spark/Pandas ETL (join raw tables → model_features)
  6. Run feature engineering (add time & rolling features)
  7. Train all ML models (LSTM, XGBoost, Isolation Forest)

Run from the project root:
    python run_pipeline.py
    python run_pipeline.py --skip-train   # skip model training (use saved)
"""

import os
import sys
import logging
import argparse
import datetime

# ─── Path setup ───────────────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger('UrbanFlow.Pipeline')

DIVIDER = '─' * 60


def step(name: str):
    logger.info(f'\n{DIVIDER}')
    logger.info(f'  ▶  {name}')
    logger.info(DIVIDER)


def run_pipeline(skip_train: bool = False):
    start = datetime.datetime.now()
    logger.info(f'\n{"═" * 60}')
    logger.info(f'  UrbanFlow — Full Pipeline Run')
    logger.info(f'  Started: {start.strftime("%Y-%m-%d %H:%M:%S")}')
    logger.info(f'{"═" * 60}')

    # ── Step 1: Init DB ──────────────────────────────────────────────────────
    step('Step 1/7 — Initialising database schema')
    from src.database.db_handler import get_db
    db = get_db()
    ok = db.init_db('src/database/schema.sql')
    if not ok:
        logger.error('Failed to initialise database. Exiting.')
        return False
    logger.info('✓ Database schema ready.')

    # ── Step 2: Traffic Ingestion ────────────────────────────────────────────
    step('Step 2/7 — Ingesting traffic data')
    try:
        from src.ingestion.traffic_ingester import main as ingest_traffic
        ingest_traffic()
        logger.info('✓ Traffic data ingested.')
    except Exception as e:
        logger.error(f'Traffic ingestion failed: {e}')
        return False

    # ── Step 3: Pollution Ingestion ──────────────────────────────────────────
    step('Step 3/7 — Ingesting pollution data')
    try:
        from src.ingestion.pollution_ingester import main as ingest_pollution
        ingest_pollution()
        logger.info('✓ Pollution data ingested.')
    except Exception as e:
        logger.error(f'Pollution ingestion failed: {e}')
        return False

    # ── Step 4: Weather Ingestion ────────────────────────────────────────────
    step('Step 4/7 — Ingesting weather data')
    try:
        from src.ingestion.weather_ingester import main as ingest_weather
        ingest_weather()
        logger.info('✓ Weather data ingested.')
    except Exception as e:
        logger.error(f'Weather ingestion failed: {e}')
        return False

    # ── Step 5: ETL Pipeline ─────────────────────────────────────────────────
    step('Step 5/7 — Running ETL pipeline (join raw tables → model_features)')
    try:
        from src.pipeline.spark_etl import ETLPipeline
        etl = ETLPipeline(use_spark=False)
        ok = etl.run_pipeline()
        if not ok:
            logger.error('ETL pipeline failed.')
            return False
        logger.info('✓ ETL pipeline complete.')
    except Exception as e:
        logger.error(f'ETL failed: {e}')
        return False

    # ── Step 6: Feature Engineering ─────────────────────────────────────────
    step('Step 6/7 — Feature engineering')
    try:
        from src.pipeline.feature_engineer import FeatureEngineer
        fe = FeatureEngineer()
        ok = fe.engineer_features()
        if not ok:
            logger.error('Feature engineering failed.')
            return False
        logger.info('✓ Feature engineering complete.')
    except Exception as e:
        logger.error(f'Feature engineering failed: {e}')
        return False

    # ── Step 7: Model Training (optional) ───────────────────────────────────
    if skip_train:
        logger.info('\n  ⏭  Skipping model training (--skip-train flag set).')
    else:
        step('Step 7/7 — Training ML models (LSTM + XGBoost + Isolation Forest)')
        try:
            from src.models.trainer import train_all
            ok = train_all()
            if not ok:
                logger.error('Model training failed.')
                return False
            logger.info('✓ All models trained and saved.')
        except Exception as e:
            logger.error(f'Model training failed: {e}')
            return False

    # ── Summary ──────────────────────────────────────────────────────────────
    elapsed = datetime.datetime.now() - start
    logger.info(f'\n{"═" * 60}')
    logger.info(f'  ✅ Pipeline completed successfully in {elapsed.total_seconds():.1f}s')
    logger.info(f'  Start the Flask server: python app/app.py')
    logger.info(f'  Dashboard: http://localhost:5000')
    logger.info(f'{"═" * 60}\n')
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='UrbanFlow — run the full data + ML pipeline.'
    )
    parser.add_argument(
        '--skip-train', action='store_true',
        help='Skip model training (use previously saved models).'
    )
    args = parser.parse_args()
    success = run_pipeline(skip_train=args.skip_train)
    sys.exit(0 if success else 1)
