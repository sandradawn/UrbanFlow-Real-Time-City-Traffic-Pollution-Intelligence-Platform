import time
import datetime
import random
import pandas as pd
import logging
import os
import sys
import math

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__name__), '../..')))

from src.database.db_handler import get_db

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

LOCATIONS = ['LOC_A', 'LOC_B', 'LOC_C', 'LOC_D', 'LOC_E']

def generate_weather_data(start_time, end_time, interval_minutes=60):
    """Generates synthetic weather data."""
    data = []
    current_time = start_time
    
    while current_time <= end_time:
        for loc in LOCATIONS:
            # Temperature follows a daily curve
            hour = current_time.hour
            day_of_year = current_time.timetuple().tm_yday
            
            # Base temp based on season
            seasonal_temp = 15 + 10 * math.sin(2 * math.pi * (day_of_year - 80) / 365)
            
            # Daily variation (coldest at 4am, hottest at 3pm)
            daily_variation = 5 * math.sin(2 * math.pi * (hour - 9) / 24)
            
            temperature = seasonal_temp + daily_variation + random.uniform(-2, 2)
            
            # Humidity is generally inversely proportional to temperature
            humidity = max(20, min(100, 100 - (temperature - 10) * 2 + random.uniform(-10, 10)))
            
            # Precipitation (random showers)
            precipitation = 0.0
            if random.random() < 0.1: # 10% chance of rain per hour
                precipitation = random.uniform(0.1, 5.0)
                
            # Wind speed
            wind_speed = max(0, 5 + random.uniform(-3, 10))
            
            data.append({
                'timestamp': current_time,
                'location_id': loc,
                'temperature': round(temperature, 1),
                'humidity': round(humidity, 1),
                'precipitation': round(precipitation, 2),
                'wind_speed': round(wind_speed, 1)
            })
            
        current_time += datetime.timedelta(minutes=interval_minutes)
        
    return pd.DataFrame(data)

def main():
    db = get_db()
    
    # Generate 30 days of past data up to now
    end_time = datetime.datetime.now()
    start_time = end_time - datetime.timedelta(days=30)
    
    logger.info(f"Generating synthetic weather data from {start_time} to {end_time}")
    # Note: Weather data is typically hourly
    df = generate_weather_data(start_time, end_time, interval_minutes=60)
    
    logger.info("Inserting weather data into database...")
    success = db.insert_dataframe(df, 'weather_data')
    if success:
        logger.info("Weather data ingestion complete.")
    else:
        logger.error("Failed to ingest weather data.")

if __name__ == "__main__":
    main()
