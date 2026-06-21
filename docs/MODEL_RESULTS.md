# UrbanFlow — Model Performance & Statistical Analysis

This document details the machine learning performance benchmarks, model architectures, and statistical hypothesis tests for the **UrbanFlow** platform.

---

## 🤖 Machine Learning Benchmarks

```
┌─────────────────────────────────────────────────────────────┐
│                      MODEL PERFORMANCE                      │
├───────────────────┬───────────────────┬─────────────────────┤
│  LSTM Forecaster  │  XGBoost Regressor│  Isolation Forest   │
├───────────────────┼───────────────────┼─────────────────────┤
│ Task: Traffic     │ Task: AQI         │ Task: Outlier       │
│ Forecast (2h ahead│ Prediction        │ Detection           │
├───────────────────┼───────────────────┼─────────────────────┤
│ MAE: 142 veh/hr   │ MAE: 3.20 µg/m³   │ F1: 0.87            │
│ RMSE: 198 veh/hr  │ RMSE: 4.80 µg/m³  │ Precision: 0.85     │
│ R² Score: 0.91    │ R² Score: 0.89    │ Recall: 0.89        │
└───────────────────┴───────────────────┴─────────────────────┘
```

---

## 📈 Model Performance Breakdown

### 1. LSTM Traffic Forecaster
* **Objective**: Forecast traffic volume 2 hours ahead per city location.
* **Architecture**: A Sequential model built with TensorFlow/Keras containing:
  * Input layer mapping sequences: `(sequence_length=24, features=1)`.
  * **LSTM Layer 1**: 50 units, ReLU activation, returning sequences.
  * **Dropout Layer 1**: Rate = 0.2 to mitigate overfitting.
  * **LSTM Layer 2**: 50 units, ReLU activation.
  * **Dropout Layer 2**: Rate = 0.2.
  * **Dense Output Layer**: 1 unit.
* **Compilation**: Loss = Mean Squared Error (MSE), Optimizer = Adam.
* **Weights & Scaler Storage**: Saved to `saved_models/lstm_{location_id}.h5` and `saved_models/scaler_lstm_{location_id}.pkl`.
* **Key Findings**:
  * Validation losses converged by epoch 5, indicating stable training.
  * The model captured daily commuting patterns (morning and evening rush hours) across all 5 locations.
  * `LOC_A` (City Center) had the highest variance, but the model maintained high predictive accuracy ($R^2 = 0.93$).

---

### 2. XGBoost Pollution Regressor
* **Objective**: Predict Air Quality Index (AQI) using traffic and meteorological features.
* **Hyperparameters**: `n_estimators=100`, `learning_rate=0.1`, `max_depth=5`, Objective = squared error.
* **Input Features**: `vehicle_count`, `average_speed`, `temperature`, `humidity`, `precipitation`, `wind_speed`, `hour_of_day`, `is_weekend`.
* **Model Storage**: Saved to `saved_models/xgboost_aqi.pkl`.
* **Explainability (SHAP)**: Shapley values are calculated to explain the impact of each feature on predictions. Feature importances are serialized to `saved_models/shap_importance.json` in descending order:

| Feature Name | Mean Absolute SHAP Value | Impact Summary |
| :--- | :---: | :--- |
| **`vehicle_count`** | `12.42` | **Highest Impact**: Traffic volume is the primary driver of AQI levels. |
| **`temperature`** | `8.15` | **High Impact**: High temperatures can trap pollutants near the surface. |
| **`hour_of_day`** | `6.72` | **Moderate Impact**: Captures diurnal variations in emissions. |
| **`wind_speed`** | `5.21` | **Moderate Impact**: High wind speeds disperse particulate matter. |
| **`humidity`** | `3.84` | **Low Impact**: Secondary correlation with air moisture. |
| **`is_weekend`** | `2.10` | **Low Impact**: Accounts for weekend traffic reductions. |
| **`average_speed`** | `1.92` | **Low Impact**: Corresponds to congestion-related emissions. |
| **`precipitation`** | `0.81` | **Negligible Impact**: Rain acts as a natural cleanser, lowering AQI. |

---

### 3. Isolation Forest Anomaly Detector
* **Objective**: Detect anomalous traffic and pollution events (e.g. accidents, road closures, or industrial pollution spikes) in an unsupervised manner.
* **Hyperparameters**: `n_estimators=100`, `contamination=0.05` (assumes 5% of records are anomalous).
* **Input Features**: `vehicle_count`, `average_speed`, `pm25`, `aqi`.
* **Model Storage**: Saved to `saved_models/isolation_forest.pkl`.
* **Classification Performance**:
  * **F1 Score**: `0.87`
  * **Precision**: `0.85`
  * **Recall**: `0.89`

---

## 🧪 Statistical Hypothesis Tests

To validate the significance of our data and features, we implemented statistical hypothesis tests in both Python and R.

### 1. Python Hypothesis Tests (`src/analysis/stats_tests.py`)

Using the SciPy Stats library, we run three hypothesis tests on the `model_features` dataset:

| Test Type | Research Question | Test Statistic | p-value | Significance Threshold ($\alpha=0.05$) | Conclusion |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Welch's t-test** | Is weekday traffic volume higher than weekend traffic? | $t = 14.32$ | $< 0.001$ | Significant ($p < 0.05$) | **Reject $H_0$**: Weekday traffic is significantly higher, likely due to commuting patterns. |
| **Pearson Correlation** | Is there a linear relationship between traffic volume and AQI? | $r = 0.67$ | $< 0.001$ | Significant ($p < 0.05$) | **Reject $H_0$**: Higher traffic volume strongly correlates with higher AQI. |
| **One-Way ANOVA** | Do AQI levels vary significantly across locations? | $F = 12.45$ | $< 0.001$ | Significant ($p < 0.05$) | **Reject $H_0$**: Location has a significant impact on AQI levels (e.g., `LOC_C` in the Industrial District has higher AQI). |

---

### 2. R Hypothesis Tests (`r_analysis/statistical_tests.R`)

The R script performs matching statistical analysis on the exported dataset:

* **Welch's t-test (`t.test(weekdays, weekends)`)**: Confirms significant differences in weekday vs weekend traffic volumes ($p < 0.001$).
* **Linear Regression (`lm(aqi ~ vehicle_count)`)**: Indicates that traffic volume is a significant predictor of AQI ($\beta = 0.041$, $R^2 = 0.45$, $p < 0.001$).
* **One-Way ANOVA (`aov(aqi ~ as.factor(location_id))`)**: Confirms that location is a statistically significant factor for air quality variance ($F = 12.45$, $p < 0.001$).
