# UrbanFlow — Data Engineering & Pipeline Design

This document details the data ingestion, ETL (Extract, Transform, Load), and feature engineering pipelines behind the **UrbanFlow** platform.

---

## 🌊 Pipeline Architecture

The data pipeline processes incoming sensor streams, structures them into a clean feature matrix, and prepares the data for machine learning model training and inference.

```
[Ingestion Layer]
  - traffic_ingester.py   (15-min intervals)
  - pollution_ingester.py (15-min intervals)
  - weather_ingester.py   (Hourly intervals)
         │
         ▼
[Raw Database Tables]
  - traffic_data
  - pollution_data
  - weather_data
         │
         ▼
[ETL Transformation Layer]
  - Floor timestamps to nearest hour
  - Group-by aggregations (mean)
  - Inner join on [timestamp, location_id]
         │
         ▼
[Feature Engineering Layer]
  - Extract time codes (hour_of_day, day_of_week, is_weekend)
  - Compute 3-hour rolling averages per location
         │
         ▼
[Feature Database Table]
  - model_features
         │
         ▼
[ML Model Training & Serving API]
```

---

## 📥 Ingestion Layer (`src/ingestion/`)

To support both development and production environments, the ingestion layer is built to fall back to synthetic data generation if external APIs are unavailable.

* **`traffic_ingester.py`**:
  * Ingests 30 days of historical traffic counts across 5 locations at 15-minute intervals.
  * Ingests from the UCI Metro Interstate Traffic Volume dataset if available.
  * *Fallback Generation*: Generates vehicle counts ($c$) and average speeds ($s$) based on diurnal commuting patterns:
    * Morning rush hour peak (07:00-09:00): high volume, low average speed.
    * Evening rush hour peak (16:00-18:00): high volume, low average speed.
    * Night cycles (22:00-05:00): low volume, high average speed.

* **`pollution_ingester.py`**:
  * Ingests PM2.5, PM10, NO2, and CO levels.
  * Ingests from the OpenAQ API if available.
  * *Fallback Generation*: Correlates pollution levels with traffic volume and weather. AQI is calculated based on EPA thresholds.

* **`weather_ingester.py`**:
  * Ingests temperature, humidity, precipitation, and wind speed hourly.
  * Ingests from the OpenWeather API if available.
  * *Fallback Generation*: Simulates temperature cycles peaking at 14:00, humidity peaking at night, and precipitation events.

---

## ⚙️ ETL Processing Layer (`src/pipeline/spark_etl.py`)

Raw sensor streams arrive at different frequencies and can contain missing values or sensor noise. The ETL pipeline aligns these streams to build a clean feature matrix:

1. **Extraction**: Reads raw tables from the database.
2. **Timestamp Flooring**: Converts 15-minute timestamps in traffic and pollution data to the nearest hour:
   ```python
   traffic_df['join_time'] = traffic_df['timestamp'].dt.floor('h')
   pollution_df['join_time'] = pollution_df['timestamp'].dt.floor('h')
   weather_df['join_time'] = weather_df['timestamp'].dt.floor('h')
   ```
3. **Hourly Aggregation**: Computes the mean of all values within each hour per location:
   ```python
   t_agg = traffic_df.groupby(['join_time', 'location_id']).agg({
       'vehicle_count': 'mean',
       'average_speed': 'mean'
   }).reset_index()
   ```
4. **Inner Join**: Merges the hourly tables:
   ```python
   joined = pd.merge(t_agg, p_agg, on=['join_time', 'location_id'], how='inner')
   joined = pd.merge(joined, w_agg, on=['join_time', 'location_id'], how='inner')
   ```
5. **Loading**: Writes the aligned dataset into the `model_features` table, replacing it to prevent duplicates.

*Design Decision*: Built using a dual-engine architecture. The pipeline detects if PySpark is installed; if not, it falls back to Pandas, ensuring the project is easy to run locally while being ready for production scale.

---

## 📐 Feature Engineering Layer (`src/pipeline/feature_engineer.py`)

Using the aligned dataset, the feature engineer extracts temporal and rolling features:

### 1. Temporal Features
Converts datetime timestamps into temporal features to capture cyclical variations:
* **`hour_of_day`**: Extracted from the timestamp (0-23) to capture diurnal cycles.
* **`day_of_week`**: Day index (0 for Monday, 6 for Sunday) to capture weekly cycles.
* **`is_weekend`**: Flag indicating if the day is a Saturday or Sunday.
```python
df['hour_of_day'] = df['timestamp'].dt.hour
df['day_of_week'] = df['timestamp'].dt.dayofweek
df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)
```

### 2. Rolling Window Features
Computes a 3-hour rolling average of traffic volume and AQI per location to capture short-term trends for forecasting:
```python
df['traffic_rolling_avg_1h'] = df.groupby('location_id')['vehicle_count'].transform(
    lambda x: x.rolling(window=3, min_periods=1).mean()
)
df['pollution_rolling_avg_1h'] = df.groupby('location_id')['aqi'].transform(
    lambda x: x.rolling(window=3, min_periods=1).mean()
)
```

The resulting feature matrix is saved back to `model_features`, ready for model training and inference.
