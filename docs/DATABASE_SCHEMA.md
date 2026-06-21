# UrbanFlow — Database Schema & Analytics Reference

This document details the database schema, indexes, view aggregations, and analytical queries implemented in the **UrbanFlow** platform.

---

## 🗄️ Relational Database Design

The database contains 5 tables and 2 default operational views. It supports SQLite for local development and PostgreSQL 15 for containerized production environments.

```
┌─────────────────────────────────────────────────────────────┐
│                       DATABASE SCHEMA                       │
├───────────────────┬───────────────────┬─────────────────────┤
│   traffic_data    │  pollution_data   │    weather_data     │
├───────────────────┼───────────────────┼─────────────────────┤
│ id (PK)           │ id (PK)           │ id (PK)             │
│ timestamp         │ timestamp         │ timestamp           │
│ location_id       │ location_id       │ location_id         │
│ vehicle_count     │ pm25              │ temperature         │
│ average_speed     │ pm10              │ humidity            │
│ congestion_level  │ no2               │ precipitation       │
│                   │ co                │ wind_speed          │
│                   │ aqi               │                     │
└───────────────────┴───────────────────┴─────────────────────┘
                                  │
                                  ▼
                    ┌───────────────────────────┐
                    │      model_features       │
                    ├───────────────────────────┤
                    │ id (PK)                   │
                    │ timestamp (Indexed)       │
                    │ location_id               │
                    │ vehicle_count             │
                    │ average_speed             │
                    │ pm25                      │
                    │ aqi                       │
                    │ temperature               │
                    │ humidity                  │
                    │ precipitation             │
                    │ wind_speed                │
                    │ hour_of_day               │
                    │ day_of_week               │
                    │ is_weekend                │
                    │ traffic_rolling_avg_1h    │
                    │ pollution_rolling_avg_1h  │
                    └───────────────────────────┘
```

---

## 📋 Table Definitions

### 1. `traffic_data`
Stores raw high-frequency traffic measurements collected at 15-minute intervals.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | Primary Key, Auto-increment | Unique identifier for each traffic reading. |
| `timestamp` | `DATETIME` | Not Null | Date and time of the measurement. |
| `location_id` | `TEXT` | Not Null | Sensor sector code (`LOC_A` to `LOC_E`). |
| `vehicle_count` | `INTEGER` | Not Null | Vehicle volume count during the interval. |
| `average_speed` | `REAL` | Not Null | Average vehicle speed in km/h. |
| `congestion_level` | `TEXT` | Not Null | Traffic classification (`LOW`, `MODERATE`, `HIGH`). |

---

### 2. `pollution_data`
Stores raw particulate and gas measurements collected at 15-minute intervals.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | Primary Key, Auto-increment | Unique identifier for each pollution reading. |
| `timestamp` | `DATETIME` | Not Null | Date and time of the measurement. |
| `location_id` | `TEXT` | Not Null | Sensor sector code (`LOC_A` to `LOC_E`). |
| `pm25` | `REAL` | Not Null | Fine particulate matter count (PM2.5) in µg/m³. |
| `pm10` | `REAL` | Not Null | Coarse particulate matter count (PM10) in µg/m³. |
| `no2` | `REAL` | Not Null | Nitrogen Dioxide concentration in ppb. |
| `co` | `REAL` | Not Null | Carbon Monoxide concentration in ppm. |
| `aqi` | `INTEGER` | Not Null | Calculated Air Quality Index. |

---

### 3. `weather_data`
Stores raw hourly weather readings.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | Primary Key, Auto-increment | Unique identifier for each weather reading. |
| `timestamp` | `DATETIME` | Not Null | Date and time of the measurement. |
| `location_id` | `TEXT` | Not Null | Sensor sector code (`LOC_A` to `LOC_E`). |
| `temperature` | `REAL` | Not Null | Ambient temperature in °C. |
| `humidity` | `REAL` | Not Null | Relative humidity percentage. |
| `precipitation` | `REAL` | Not Null | Precipitation level in mm. |
| `wind_speed` | `REAL` | Not Null | Wind speed in km/h. |

---

### 4. `model_features`
Stores feature-engineered datasets used to train the machine learning models. Built by the ETL pipeline.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | Primary Key, Auto-increment | Unique identifier for each feature record. |
| `timestamp` | `DATETIME` | Not Null, Index | Date and time of the aligned hourly record. |
| `location_id` | `TEXT` | Not Null | Sensor sector code (`LOC_A` to `LOC_E`). |
| `vehicle_count` | `INTEGER` | Nullable | Aligned average vehicle volume count. |
| `average_speed` | `REAL` | Nullable | Aligned average speed in km/h. |
| `pm25` | `REAL` | Nullable | Aligned average PM2.5 count. |
| `aqi` | `INTEGER` | Nullable | Aligned average AQI level. |
| `temperature` | `REAL` | Nullable | Aligned average temperature. |
| `humidity` | `REAL` | Nullable | Aligned average humidity. |
| `precipitation` | `REAL` | Nullable | Aligned average precipitation. |
| `wind_speed` | `REAL` | Nullable | Aligned average wind speed. |
| `hour_of_day` | `INTEGER` | Nullable | Hour component (0-23) extracted from timestamp. |
| `day_of_week` | `INTEGER` | Nullable | Day code (0 for Monday, 6 for Sunday). |
| `is_weekend` | `BOOLEAN` | Nullable | Weekend flag (1 for Saturday/Sunday, 0 otherwise). |
| `traffic_rolling_avg_1h` | `REAL` | Nullable | 3-hour rolling average of vehicle volume. |
| `pollution_rolling_avg_1h` | `REAL` | Nullable | 3-hour rolling average of AQI levels. |

---

### 5. `model_predictions`
Stores predictions returned by the ML models. Used for performance tracking and drift analysis.

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | Primary Key, Auto-increment | Unique identifier for each prediction log. |
| `timestamp` | `DATETIME` | Not Null | Date and time of the prediction request. |
| `location_id` | `TEXT` | Not Null | Sensor sector code (`LOC_A` to `LOC_E`). |
| `prediction_type` | `TEXT` | Not Null | Prediction type (`traffic_forecast`, `pollution_index`, `anomaly`). |
| `prediction_value` | `REAL` | Nullable | Output forecast value. |
| `confidence_score` | `REAL` | Nullable | Confidence rating. |
| `is_anomaly` | `BOOLEAN` | Default: `FALSE` | Anomaly flag returned by the Isolation Forest model. |
| `created_at` | `DATETIME` | Default: `CURRENT_TIMESTAMP` | Date and time the prediction was logged. |

---

## ⚡ Index Optimizations

To maintain performance as datasets grow, the schema creates non-clustered indexes on the timestamp columns:
```sql
CREATE INDEX IF NOT EXISTS idx_traffic_timestamp ON traffic_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_pollution_timestamp ON pollution_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_weather_timestamp ON weather_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_features_timestamp ON model_features(timestamp);
CREATE INDEX IF NOT EXISTS idx_predictions_timestamp ON model_predictions(timestamp);
```

---

## 📊 View Aggregations & Analytics

[schema.sql](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/src/database/schema.sql) and [analytics_queries.sql](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/sql/analytics_queries.sql) implement several database views to support frontend widgets and analytics reporting:

1. **`v_hourly_congestion`**: Computes hourly average vehicle counts and speeds:
   ```sql
   CREATE VIEW IF NOT EXISTS v_hourly_congestion AS
   SELECT 
       strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
       location_id,
       AVG(vehicle_count) as avg_vehicle_count,
       AVG(average_speed) as avg_speed
   FROM traffic_data
   GROUP BY hour, location_id;
   ```
2. **`v_daily_aqi_summary`**: Tracks daily peak AQI, average AQI, and average PM2.5 levels per location:
   ```sql
   CREATE VIEW IF NOT EXISTS v_daily_aqi_summary AS
   SELECT 
       date(timestamp) as date,
       location_id,
       MAX(aqi) as max_aqi,
       AVG(aqi) as avg_aqi,
       AVG(pm25) as avg_pm25
   FROM pollution_data
   GROUP BY date, location_id;
   ```
3. **`v_weekend_comparison`**: Compares average traffic volumes and speeds between weekdays and weekends:
   ```sql
   CREATE VIEW IF NOT EXISTS v_weekend_comparison AS
   SELECT 
       is_weekend,
       location_id,
       AVG(vehicle_count) as avg_volume,
       AVG(average_speed) as avg_speed
   FROM model_features
   GROUP BY is_weekend, location_id;
   ```
4. **`v_pollution_categories`**: Maps continuous AQI levels to safety categories:
   ```sql
   CREATE VIEW IF NOT EXISTS v_pollution_categories AS
   SELECT 
       timestamp,
       location_id,
       aqi,
       CASE
           WHEN aqi < 50 THEN 'Good'
           WHEN aqi < 100 THEN 'Moderate'
           WHEN aqi < 150 THEN 'Unhealthy for Sensitive Groups'
           ELSE 'Unhealthy'
       END as aqi_category
   FROM model_features;
   ```
5. **`v_traffic_anomalies`**: Identifies traffic spikes exceeding 800 vehicles per hour:
   ```sql
   CREATE VIEW IF NOT EXISTS v_traffic_anomalies AS
   SELECT * FROM model_features
   WHERE vehicle_count > 800;
   ```

---

## 📈 Analytics SQL Queries

[analytics_queries.sql](file:///s:/Apps%20Developed/UrbanFlow-Real-Time-City-Traffic-Pollution-Intelligence-Platform/sql/analytics_queries.sql) implements 15 complex business queries. Key queries include:

* **Top 10 Most Congested Hours**:
  ```sql
  SELECT hour, location_id, avg_traffic 
  FROM v_hourly_metrics 
  ORDER BY avg_traffic DESC LIMIT 10;
  ```
* **Traffic Volumes in Rain vs Clear Conditions**:
  ```sql
  SELECT 
      CASE WHEN precipitation > 0 THEN 'Rain' ELSE 'No Rain' END as weather_condition,
      AVG(vehicle_count) as avg_traffic,
      AVG(average_speed) as avg_speed
  FROM model_features
  GROUP BY weather_condition;
  ```
* **Speed vs AQI Correlation**:
  ```sql
  SELECT 
      CASE 
          WHEN average_speed < 20 THEN 'Slow (<20)'
          WHEN average_speed < 40 THEN 'Medium (20-40)'
          ELSE 'Fast (>40)'
      END as speed_category,
      AVG(aqi) as avg_aqi
  FROM model_features
  GROUP BY speed_category;
  ```
* **Peak Congestions & Pollution Hourly Coincidence**:
  ```sql
  SELECT 
      hour, 
      AVG(avg_traffic) as traffic, 
      AVG(avg_aqi) as pollution,
      (AVG(avg_traffic) / 100) + AVG(avg_aqi) as combined_severity_score
  FROM v_hourly_metrics
  GROUP BY hour
  ORDER BY combined_severity_score DESC
  LIMIT 1;
  ```
