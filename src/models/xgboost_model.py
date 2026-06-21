import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import numpy as np
import shap
import logging
import os
import joblib
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class XGBoostPollutionModel:
    def __init__(self, save_dir='saved_models'):
        self.save_dir = save_dir
        self.model = None
        self.features = ['vehicle_count', 'average_speed', 'temperature', 'humidity', 'precipitation', 'wind_speed', 'hour_of_day', 'is_weekend']
        os.makedirs(self.save_dir, exist_ok=True)

    def train(self, df):
        """Trains XGBoost model to predict AQI."""
        logger.info("Preparing data for XGBoost training")
        
        # Drop rows with missing features
        df_clean = df.dropna(subset=self.features + ['aqi'])
        
        if df_clean.empty:
            logger.error("No valid data for training XGBoost.")
            return False
            
        X = df_clean[self.features]
        y = df_clean['aqi']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        logger.info("Training XGBoost Regressor")
        self.model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100, learning_rate=0.1, max_depth=5)
        self.model.fit(X_train, y_train)
        
        # Evaluate
        preds = self.model.predict(X_test)
        rmse = np.sqrt(mean_squared_error(y_test, preds))
        r2 = r2_score(y_test, preds)
        
        logger.info(f"XGBoost Model Performance - RMSE: {rmse:.2f}, R2: {r2:.2f}")
        
        # SHAP Explainability
        logger.info("Computing SHAP values")
        explainer = shap.Explainer(self.model, X_train)
        shap_values = explainer(X_test)
        
        # Save mean absolute SHAP values for feature importance
        feature_importance = pd.DataFrame({
            'feature': self.features,
            'importance': abs(shap_values.values).mean(axis=0)
        }).sort_values('importance', ascending=False)
        
        fi_dict = feature_importance.set_index('feature')['importance'].to_dict()
        with open(os.path.join(self.save_dir, 'shap_importance.json'), 'w') as f:
            json.dump(fi_dict, f, indent=4)
        
        # Save model
        joblib.dump(self.model, os.path.join(self.save_dir, 'xgboost_aqi.pkl'))
        logger.info("Saved XGBoost model.")
        return True
        
    def load_model(self):
        """Loads trained model."""
        model_path = os.path.join(self.save_dir, 'xgboost_aqi.pkl')
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
            logger.info("Loaded XGBoost model.")
            return True
        else:
            logger.error("XGBoost model file not found.")
            return False

    def predict(self, features_dict):
        """Predict AQI given a dictionary of features."""
        if self.model is None:
            logger.error("Model not loaded.")
            return None
            
        df = pd.DataFrame([features_dict])
        
        # Ensure correct column order
        missing = [f for f in self.features if f not in df.columns]
        if missing:
            logger.error(f"Missing features for prediction: {missing}")
            return None
            
        X = df[self.features]
        pred = self.model.predict(X)[0]
        return float(pred)
