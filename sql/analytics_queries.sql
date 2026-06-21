-- UrbanFlow Analytics SQL Queries & Views

-- ==============================================================================
-- 5 DATABASE VIEWS
-- ==============================================================================

-- View 1: Hourly Aggregated Traffic and Pollution Data
CREATE VIEW IF NOT EXISTS v_hourly_metrics AS
SELECT 
    strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
    location_id,
    AVG(vehicle_count) as avg_traffic,
    AVG(aqi) as avg_aqi
FROM model_features
GROUP BY hour, location_id;

-- View 2: Daily Summaries per Location
CREATE VIEW IF NOT EXISTS v_daily_summary AS
SELECT 
    date(timestamp) as day,
    location_id,
    MAX(aqi) as peak_aqi,
    MAX(vehicle_count) as peak_traffic,
    AVG(temperature) as avg_temp
FROM model_features
GROUP BY day, location_id;

-- View 3: Anomaly Events Record (Assuming threshold or mocked from ML)
CREATE VIEW IF NOT EXISTS v_traffic_anomalies AS
SELECT * FROM model_features
WHERE vehicle_count > 800; -- Simple rule-based anomaly

-- View 4: Weekend vs Weekday Traffic Comparison
CREATE VIEW IF NOT EXISTS v_weekend_comparison AS
SELECT 
    is_weekend,
    location_id,
    AVG(vehicle_count) as avg_volume,
    AVG(average_speed) as avg_speed
FROM model_features
GROUP BY is_weekend, location_id;

-- View 5: Pollution Severity Categories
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

-- ==============================================================================
-- 15 ANALYTICS QUERIES
-- ==============================================================================

-- 1. Get top 10 most congested hours across all locations
SELECT hour, location_id, avg_traffic 
FROM v_hourly_metrics 
ORDER BY avg_traffic DESC LIMIT 10;

-- 2. Average AQI by location
SELECT location_id, AVG(aqi) as overall_avg_aqi 
FROM model_features 
GROUP BY location_id ORDER BY overall_avg_aqi DESC;

-- 3. Number of 'Unhealthy' pollution events per location
SELECT location_id, COUNT(*) as unhealthy_events 
FROM v_pollution_categories 
WHERE aqi_category = 'Unhealthy' 
GROUP BY location_id;

-- 4. Traffic volume during rain vs no rain
SELECT 
    CASE WHEN precipitation > 0 THEN 'Rain' ELSE 'No Rain' END as weather_condition,
    AVG(vehicle_count) as avg_traffic,
    AVG(average_speed) as avg_speed
FROM model_features
GROUP BY weather_condition;

-- 5. Peak traffic hour for each location
SELECT location_id, strftime('%H', timestamp) as hour_of_day, AVG(vehicle_count) as avg_traffic
FROM model_features
GROUP BY location_id, hour_of_day
ORDER BY avg_traffic DESC;

-- 6. Correlation check: Does lower speed correlate with higher AQI?
SELECT 
    CASE 
        WHEN average_speed < 20 THEN 'Slow (<20)'
        WHEN average_speed < 40 THEN 'Medium (20-40)'
        ELSE 'Fast (>40)'
    END as speed_category,
    AVG(aqi) as avg_aqi
FROM model_features
GROUP BY speed_category;

-- 7. Monthly average temperature and pollution
SELECT 
    strftime('%Y-%m', timestamp) as month,
    AVG(temperature) as avg_temp,
    AVG(aqi) as avg_aqi
FROM model_features
GROUP BY month;

-- 8. Find locations with the highest variance in traffic
SELECT location_id, MAX(vehicle_count) - MIN(vehicle_count) as traffic_variance
FROM model_features
GROUP BY location_id
ORDER BY traffic_variance DESC;

-- 9. Daily peak AQI over the last 7 days
SELECT day, location_id, peak_aqi
FROM v_daily_summary
WHERE day >= date('now', '-7 days')
ORDER BY day DESC, peak_aqi DESC;

-- 10. How much does traffic drop on weekends?
SELECT location_id,
       MAX(CASE WHEN is_weekend = 0 THEN avg_volume END) as weekday_traffic,
       MAX(CASE WHEN is_weekend = 1 THEN avg_volume END) as weekend_traffic
FROM v_weekend_comparison
GROUP BY location_id;

-- 11. Count of anomalies per location
SELECT location_id, COUNT(*) as anomaly_count
FROM v_traffic_anomalies
GROUP BY location_id;

-- 12. Most polluted day of the week
SELECT 
    CAST(strftime('%w', timestamp) AS INTEGER) as day_of_week,
    AVG(aqi) as avg_aqi
FROM model_features
GROUP BY day_of_week
ORDER BY avg_aqi DESC;

-- 13. Average speed during unhealthy pollution
SELECT AVG(average_speed) as avg_speed_during_smog
FROM model_features
WHERE aqi > 100;

-- 14. Percentage of time each location spends in 'Good' AQI
SELECT 
    location_id,
    SUM(CASE WHEN aqi_category = 'Good' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as good_aqi_percentage
FROM v_pollution_categories
GROUP BY location_id;

-- 15. The hour with the worst combined traffic and pollution
SELECT 
    hour, 
    AVG(avg_traffic) as traffic, 
    AVG(avg_aqi) as pollution,
    (AVG(avg_traffic) / 100) + AVG(avg_aqi) as combined_severity_score
FROM v_hourly_metrics
GROUP BY hour
ORDER BY combined_severity_score DESC
LIMIT 1;
