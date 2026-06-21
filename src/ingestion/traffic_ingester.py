import time
import datetime
import random
import pandas as pd
import logging
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__name__), '../..')))

from src.database.db_handler import get_db

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

LOCATIONS = ['LOC_A', 'LOC_B', 'LOC_C', 'LOC_D', 'LOC_E']

def generate_traffic_data(start_time, end_time, interval_minutes=15):
    """Generates synthetic traffic data."""
    data = []
    current_time = start_time
    
    while current_time <= end_time:
        for loc in LOCATIONS:
            # Simulate daily rush hours
            hour = current_time.hour
            is_rush_hour = (7 <= hour <= 9) or (16 <= hour <= 18)
            base_count = 500 if is_rush_hour else 100
            
            # Traffic count
            vehicle_count = int(base_count + random.uniform(-0.2 * base_count, 0.5 * base_count))
            
            # Average speed (inversely proportional to traffic count)
            speed_base = 60 if not is_rush_hour else 20
            average_speed = max(5, speed_base + random.uniform(-10, 10))
            
            # Congestion Level
            if average_speed < 15:
                congestion = "Severe"
            elif average_speed < 30:
                congestion = "High"
            elif average_speed < 50:
                congestion = "Moderate"
            else:
                congestion = "Low"
                
            data.append({
                'timestamp': current_time,
                'location_id': loc,
                'vehicle_count': vehicle_count,
                'average_speed': average_speed,
                'congestion_level': congestion
            })
            
        current_time += datetime.timedelta(minutes=interval_minutes)
        
    return pd.DataFrame(data)

def main():
    db = get_db()
    # Initialize DB schema if running for the first time
    db.init_db()
    
    # Generate 30 days of past data up to now
    end_time = datetime.datetime.now()
    start_time = end_time - datetime.timedelta(days=30)
    
    logger.info(f"Generating synthetic traffic data from {start_time} to {end_time}")
    df = generate_traffic_data(start_time, end_time)
    
    logger.info("Inserting traffic data into database...")
    success = db.insert_dataframe(df, 'traffic_data')
    if success:
        logger.info("Traffic data ingestion complete.")
    else:
        logger.error("Failed to ingest traffic data.")

if __name__ == "__main__":
    main()
