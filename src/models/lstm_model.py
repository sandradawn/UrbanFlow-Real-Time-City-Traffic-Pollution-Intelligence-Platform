import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from sklearn.preprocessing import MinMaxScaler
import logging
import os
import joblib

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LSTMTrafficForecaster:
    def __init__(self, sequence_length=24, save_dir='saved_models'):
        self.sequence_length = sequence_length
        self.save_dir = save_dir
        self.models = {}  # Store one model per location for simplicity
        self.scalers = {} # Store scaler per location
        os.makedirs(self.save_dir, exist_ok=True)

    def _create_sequences(self, data):
        X, y = [], []
        for i in range(len(data) - self.sequence_length):
            X.append(data[i:(i + self.sequence_length)])
            y.append(data[i + self.sequence_length])
        return np.array(X), np.array(y)

    def train(self, df):
        """Trains LSTM models for each location."""
        locations = df['location_id'].unique()
        
        for loc in locations:
            logger.info(f"Training LSTM for location: {loc}")
            loc_df = df[df['location_id'] == loc].sort_values('timestamp')
            
            # Using vehicle_count for forecasting
            data = loc_df[['vehicle_count']].values
            if len(data) < self.sequence_length + 10:
                logger.warning(f"Not enough data for location {loc}. Skipping.")
                continue
                
            scaler = MinMaxScaler()
            scaled_data = scaler.fit_transform(data)
            
            X, y = self._create_sequences(scaled_data)
            
            # Build LSTM model
            model = Sequential([
                LSTM(50, activation='relu', input_shape=(self.sequence_length, 1), return_sequences=True),
                Dropout(0.2),
                LSTM(50, activation='relu'),
                Dropout(0.2),
                Dense(1)
            ])
            
            model.compile(optimizer='adam', loss='mse')
            
            # Train (epochs low for mock speed)
            model.fit(X, y, epochs=5, batch_size=32, verbose=0)
            
            self.models[loc] = model
            self.scalers[loc] = scaler
            
            # Save model and scaler
            model.save(os.path.join(self.save_dir, f'lstm_{loc}.h5'))
            joblib.dump(scaler, os.path.join(self.save_dir, f'scaler_lstm_{loc}.pkl'))
            logger.info(f"Saved LSTM model for {loc}.")
            
        for loc in locations:
            model_path = os.path.join(self.save_dir, f'lstm_{loc}.h5')
            scaler_path = os.path.join(self.save_dir, f'scaler_lstm_{loc}.pkl')
            if os.path.exists(model_path) and os.path.exists(scaler_path):
                self.models[loc] = tf.keras.models.load_model(model_path, compile=False)
                self.scalers[loc] = joblib.load(scaler_path)
                logger.info(f"Loaded LSTM model for {loc}")
            else:
                logger.warning(f"Could not find saved models for {loc}")

    def load_models(self, locations):
        """Load saved LSTM models and scalers for given locations.
        If a model file or scaler is missing, a warning is logged.
        """
        for loc in locations:
            model_path = os.path.join(self.save_dir, f'lstm_{loc}.h5')
            scaler_path = os.path.join(self.save_dir, f'scaler_lstm_{loc}.pkl')
            if os.path.exists(model_path) and os.path.exists(scaler_path):
                self.models[loc] = tf.keras.models.load_model(model_path, compile=False)
                self.scalers[loc] = joblib.load(scaler_path)
                logger.info(f"Loaded LSTM model for {loc}")
            else:
                logger.warning(f"Could not find saved models for {loc}")

    def predict(self, loc, recent_data):
        """Predict next value based on sequence of recent data."""
        if loc not in self.models:
            logger.error(f"No trained model for location {loc}")
            return None
            
        scaler = self.scalers[loc]
        model = self.models[loc]
        
        scaled_data = scaler.transform(recent_data)
        X = np.array([scaled_data])
        
        pred_scaled = model.predict(X, verbose=0)
        pred = scaler.inverse_transform(pred_scaled)
        return float(pred[0][0])
