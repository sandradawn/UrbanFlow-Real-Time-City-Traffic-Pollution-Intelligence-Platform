import logging
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__name__), '../..')))

from src.database.db_handler import get_db
from src.models.lstm_model import LSTMTrafficForecaster
from src.models.xgboost_model import XGBoostPollutionModel
from src.models.anomaly_model import AnomalyDetector

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def train_all():
    logger.info("Starting model training pipeline.")
    
    db = get_db()
    
    # Fetch features
    df = db.fetch_data("SELECT * FROM model_features")
    if df.empty:
        logger.error("No features found in database. Run ETL pipeline first.")
        return False
        
    logger.info(f"Loaded {len(df)} records for training.")
    
    # 1. Train LSTM
    logger.info("--- Training LSTM Traffic Forecaster ---")
    lstm = LSTMTrafficForecaster()
    lstm.train(df)
    
    # 2. Train XGBoost
    logger.info("--- Training XGBoost Pollution Model ---")
    xgb_model = XGBoostPollutionModel()
    xgb_model.train(df)
    
    # 3. Train Anomaly Detector
    logger.info("--- Training Anomaly Detector ---")
    anomaly = AnomalyDetector()
    anomaly.train(df)
    
    logger.info("All models trained and saved successfully.")
    return True

if __name__ == "__main__":
    train_all()
