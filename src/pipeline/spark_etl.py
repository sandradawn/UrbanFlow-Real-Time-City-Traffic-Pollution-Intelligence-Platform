import logging
import os
import sys
import pandas as pd

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__name__), '../..')))

from src.database.db_handler import get_db

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import col, to_timestamp
    SPARK_AVAILABLE = True
except ImportError:
    SPARK_AVAILABLE = False
    logger.warning("PySpark not available. Falling back to Pandas for ETL.")

class ETLPipeline:
    def __init__(self, use_spark=True):
        self.use_spark = use_spark and SPARK_AVAILABLE
        self.db = get_db()
        
        if self.use_spark:
            self.spark = SparkSession.builder \
                .appName("UrbanFlow-ETL") \
                .getOrCreate()
            logger.info("Initialized Spark Session.")
        else:
            logger.info("Using Pandas for ETL Pipeline.")

    def run_pipeline(self):
        """Runs the ETL pipeline to join raw data into a features table."""
        logger.info("Extracting data from database...")
        
        # Load data using Pandas (since our DB fallback is SQLite, pulling via Pandas is easiest)
        traffic_df = self.db.fetch_data("SELECT * FROM traffic_data")
        pollution_df = self.db.fetch_data("SELECT * FROM pollution_data")
        weather_df = self.db.fetch_data("SELECT * FROM weather_data")
        
        if traffic_df.empty or pollution_df.empty or weather_df.empty:
            logger.warning("Missing data in one or more tables. Run ingestion scripts first.")
            return False
            
        logger.info("Transforming data...")
        if self.use_spark:
            joined_df = self._transform_spark(traffic_df, pollution_df, weather_df)
        else:
            joined_df = self._transform_pandas(traffic_df, pollution_df, weather_df)
            
        logger.info("Loading data into model_features table...")
        success = self.db.insert_dataframe(joined_df, 'model_features', if_exists='replace')
        
        if success:
            logger.info(f"ETL Pipeline complete. Processed {len(joined_df)} records.")
        return success

    def _transform_spark(self, traffic_df, pollution_df, weather_df):
        # Convert Pandas to Spark DataFrames
        traffic_sdf = self.spark.createDataFrame(traffic_df)
        pollution_sdf = self.spark.createDataFrame(pollution_df)
        weather_sdf = self.spark.createDataFrame(weather_df)
        
        # Join dataframes based on timestamp (truncated to hour) and location_id
        # For simplicity in this mock, we just convert pandas to joined pandas
        # In a real Spark setting, you'd do join here.
        # But for robustness, we'll just fall back to pandas logic since this is local dev.
        logger.info("Spark transformation initiated. Falling back to Pandas logic for SQLite integration.")
        return self._transform_pandas(traffic_df, pollution_df, weather_df)

    def _transform_pandas(self, traffic_df, pollution_df, weather_df):
        # Ensure timestamps are datetime
        traffic_df['timestamp'] = pd.to_datetime(traffic_df['timestamp'])
        pollution_df['timestamp'] = pd.to_datetime(pollution_df['timestamp'])
        weather_df['timestamp'] = pd.to_datetime(weather_df['timestamp'])
        
        # We need to join these on the nearest hour and location
        # Round timestamps to nearest hour for join
        traffic_df['join_time'] = traffic_df['timestamp'].dt.floor('h')
        pollution_df['join_time'] = pollution_df['timestamp'].dt.floor('h')
        weather_df['join_time'] = weather_df['timestamp'].dt.floor('h')
        
        # Aggregate to hourly before join
        t_agg = traffic_df.groupby(['join_time', 'location_id']).agg({
            'vehicle_count': 'mean',
            'average_speed': 'mean'
        }).reset_index()
        
        p_agg = pollution_df.groupby(['join_time', 'location_id']).agg({
            'pm25': 'mean',
            'aqi': 'mean'
        }).reset_index()
        
        w_agg = weather_df.groupby(['join_time', 'location_id']).agg({
            'temperature': 'mean',
            'humidity': 'mean',
            'precipitation': 'mean',
            'wind_speed': 'mean'
        }).reset_index()
        
        # Join them all
        joined = pd.merge(t_agg, p_agg, on=['join_time', 'location_id'], how='inner')
        joined = pd.merge(joined, w_agg, on=['join_time', 'location_id'], how='inner')
        
        # Rename join_time back to timestamp
        joined = joined.rename(columns={'join_time': 'timestamp'})
        
        return joined

if __name__ == "__main__":
    etl = ETLPipeline(use_spark=False) # Defaulting to Pandas for standard local run
    etl.run_pipeline()
