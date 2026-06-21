import pandas as pd
from sklearn.ensemble import IsolationForest
import logging
import os
import joblib

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AnomalyDetector:
    def __init__(self, save_dir='saved_models'):
        self.save_dir = save_dir
        self.model = None
        self.features = ['vehicle_count', 'average_speed', 'pm25', 'aqi']
        os.makedirs(self.save_dir, exist_ok=True)

    def train(self, df):
        """Trains Isolation Forest to detect anomalies in traffic and pollution."""
        logger.info("Preparing data for Anomaly Detection")
        
        # Drop rows with missing features
        df_clean = df.dropna(subset=self.features)
        
        if df_clean.empty:
            logger.error("No valid data for training Isolation Forest.")
            return False
            
        X = df_clean[self.features]
        
        logger.info("Training Isolation Forest")
        self.model = IsolationForest(contamination=0.05, random_state=42)
        self.model.fit(X)
        
        # Save model
        joblib.dump(self.model, os.path.join(self.save_dir, 'isolation_forest.pkl'))
        logger.info("Saved Isolation Forest model.")
        return True
        
    def load_model(self):
        """Loads trained model."""
        model_path = os.path.join(self.save_dir, 'isolation_forest.pkl')
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
            logger.info("Loaded Isolation Forest model.")
            return True
        else:
            logger.error("Isolation Forest model file not found.")
            return False

    def predict(self, features_dict):
        """Predict if a given point is an anomaly (-1) or normal (1)."""
        if self.model is None:
            logger.error("Model not loaded.")
            return None
            
        df = pd.DataFrame([features_dict])
        
        # Ensure correct column order
        missing = [f for f in self.features if f not in df.columns]
        if missing:
            logger.error(f"Missing features for anomaly prediction: {missing}")
            return None
            
        X = df[self.features]
        pred = self.model.predict(X)[0]
        
        # Isolation Forest returns 1 for inliers and -1 for outliers
        is_anomaly = (pred == -1)
        return is_anomaly
