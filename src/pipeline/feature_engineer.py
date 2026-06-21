import logging
import os
import sys
import pandas as pd

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__name__), '../..')))

from src.database.db_handler import get_db

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FeatureEngineer:
    def __init__(self):
        self.db = get_db()

    def engineer_features(self):
        """Adds engineered features to the model_features table."""
        logger.info("Extracting data from model_features table...")
        df = self.db.fetch_data("SELECT * FROM model_features")
        
        if df.empty:
            logger.warning("No data found in model_features. Run spark_etl.py first.")
            return False
            
        logger.info("Engineering features...")
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Sort values properly to compute rolling averages
        df = df.sort_values(by=['location_id', 'timestamp']).reset_index(drop=True)
        
        # Time-based features
        df['hour_of_day'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)
        
        # Rolling averages (1 hour - since our data is hourly, we can do 3 hour rolling)
        df['traffic_rolling_avg_1h'] = df.groupby('location_id')['vehicle_count'].transform(lambda x: x.rolling(window=3, min_periods=1).mean())
        df['pollution_rolling_avg_1h'] = df.groupby('location_id')['aqi'].transform(lambda x: x.rolling(window=3, min_periods=1).mean())
        
        logger.info("Updating database with engineered features...")
        
        # Replace the model_features table with the new data
        success = self.db.insert_dataframe(df, 'model_features', if_exists='replace')
        
        if success:
            logger.info("Feature engineering complete.")
            
        return success

if __name__ == "__main__":
    fe = FeatureEngineer()
    fe.engineer_features()
