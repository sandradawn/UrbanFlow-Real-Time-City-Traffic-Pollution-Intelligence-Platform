-- SQLite Database Schema for UrbanFlow

-- Traffic Data Table
CREATE TABLE IF NOT EXISTS traffic_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    location_id TEXT NOT NULL,
    vehicle_count INTEGER NOT NULL,
    average_speed REAL NOT NULL,
    congestion_level TEXT NOT NULL
);

-- Pollution Data Table
CREATE TABLE IF NOT EXISTS pollution_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    location_id TEXT NOT NULL,
    pm25 REAL NOT NULL,
    pm10 REAL NOT NULL,
    no2 REAL NOT NULL,
    co REAL NOT NULL,
    aqi INTEGER NOT NULL
);

-- Weather Data Table
CREATE TABLE IF NOT EXISTS weather_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    location_id TEXT NOT NULL,
    temperature REAL NOT NULL,
    humidity REAL NOT NULL,
    precipitation REAL NOT NULL,
    wind_speed REAL NOT NULL
);

-- Processed Features Table (for ML Models)
CREATE TABLE IF NOT EXISTS model_features (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    location_id TEXT NOT NULL,
    -- Traffic
    vehicle_count INTEGER,
    average_speed REAL,
    -- Pollution
    pm25 REAL,
    aqi INTEGER,
    -- Weather
    temperature REAL,
    humidity REAL,
    precipitation REAL,
    wind_speed REAL,
    -- Engineered Features
    hour_of_day INTEGER,
    day_of_week INTEGER,
    is_weekend BOOLEAN,
    traffic_rolling_avg_1h REAL,
    pollution_rolling_avg_1h REAL
);

-- Model Predictions Table
CREATE TABLE IF NOT EXISTS model_predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    location_id TEXT NOT NULL,
    prediction_type TEXT NOT NULL, -- 'traffic_forecast', 'pollution_index', 'anomaly'
    prediction_value REAL,
    confidence_score REAL,
    is_anomaly BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indices for performance
CREATE INDEX IF NOT EXISTS idx_traffic_timestamp ON traffic_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_pollution_timestamp ON pollution_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_weather_timestamp ON weather_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_features_timestamp ON model_features(timestamp);
CREATE INDEX IF NOT EXISTS idx_predictions_timestamp ON model_predictions(timestamp);

-- Views for Analytics
CREATE VIEW IF NOT EXISTS v_hourly_congestion AS
SELECT 
    strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
    location_id,
    AVG(vehicle_count) as avg_vehicle_count,
    AVG(average_speed) as avg_speed
FROM traffic_data
GROUP BY hour, location_id;

CREATE VIEW IF NOT EXISTS v_daily_aqi_summary AS
SELECT 
    date(timestamp) as date,
    location_id,
    MAX(aqi) as max_aqi,
    AVG(aqi) as avg_aqi,
    AVG(pm25) as avg_pm25
FROM pollution_data
GROUP BY date, location_id;
