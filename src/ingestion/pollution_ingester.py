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

def generate_pollution_data(start_time, end_time, interval_minutes=15):
    """Generates synthetic pollution data."""
    data = []
    current_time = start_time
    
    while current_time <= end_time:
        for loc in LOCATIONS:
            # Pollution increases during day, slightly higher in rush hours
            hour = current_time.hour
            is_day = 6 <= hour <= 20
            
            base_pm25 = 20 if is_day else 10
            pm25 = max(0, base_pm25 + random.uniform(-5, 15))
            
            pm10 = pm25 * 1.5 + random.uniform(-2, 5)
            no2 = pm25 * 0.8 + random.uniform(-1, 3)
            co = max(0, 0.5 + random.uniform(0.1, 1.5))
            
            # Simple AQI calculation approximation
            aqi = int(pm25 * 2.5 + pm10 * 0.5 + no2 * 1.2)
            
            data.append({
                'timestamp': current_time,
                'location_id': loc,
                'pm25': round(pm25, 2),
                'pm10': round(pm10, 2),
                'no2': round(no2, 2),
                'co': round(co, 2),
                'aqi': aqi
            })
            
        current_time += datetime.timedelta(minutes=interval_minutes)
        
    return pd.DataFrame(data)

def main():
    db = get_db()
    
    # Generate 30 days of past data up to now
    end_time = datetime.datetime.now()
    start_time = end_time - datetime.timedelta(days=30)
    
    logger.info(f"Generating synthetic pollution data from {start_time} to {end_time}")
    df = generate_pollution_data(start_time, end_time)
    
    logger.info("Inserting pollution data into database...")
    success = db.insert_dataframe(df, 'pollution_data')
    if success:
        logger.info("Pollution data ingestion complete.")
    else:
        logger.error("Failed to ingest pollution data.")

if __name__ == "__main__":
    main()
