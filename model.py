import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import datetime

class WindPredictor:
    def __init__(self):
        self.horizons = ['30m', '60m', '90m', '120m']
        self.models_speed = {h: RandomForestRegressor(n_estimators=50, random_state=42) for h in self.horizons}
        self.models_dir = {h: RandomForestRegressor(n_estimators=50, random_state=42) for h in self.horizons}
        self.is_trained = False

    def prepare_data(self, df):
        if df.empty:
            return None

        df = df.copy()
        if 'datetime_obj' not in df.columns:
             if 'timestamp_obj' in df.columns:
                 df['datetime_obj'] = pd.to_datetime(df['timestamp_obj'])
             else:
                 return None
        
        df = df.set_index('datetime_obj').sort_index()
        
        df_resampled = df.resample('30min').last().ffill()
        
        df_resampled['hour'] = df_resampled.index.hour
        df_resampled['month'] = df_resampled.index.month
        
        return df_resampled

    def train(self, df):
        df_processed = self.prepare_data(df)
        if df_processed is None or len(df_processed) < 10:
            print("Not enough data to train (need at least ~5 hours history).")
            return

        print(f"Training models on {len(df_processed)} samples (30-min intervals)...")
        
        X_base = df_processed[['hour', 'wind_speed', 'wind_dir']]
        
        shifts = {'30m': -1, '60m': -2, '90m': -3, '120m': -4}
        
        for horizon, shift_val in shifts.items():
            y_speed = df_processed['wind_speed'].shift(shift_val)
            y_dir = df_processed['wind_dir'].shift(shift_val)
            
            valid_indices = ~np.isnan(y_speed) & ~np.isnan(y_dir)
            
            if valid_indices.sum() > 5:
                X_train = X_base[valid_indices]
                y_speed_train = y_speed[valid_indices]
                y_dir_train = y_dir[valid_indices]
                
                self.models_speed[horizon].fit(X_train, y_speed_train)
                self.models_dir[horizon].fit(X_train, y_dir_train)
            else:
                pass
                
        self.is_trained = True

    def predict(self, current_observation):
        if not self.is_trained:
            s = current_observation['wind_speed']
            d = current_observation['wind_dir']
            return {h: (s, d) for h in self.horizons}
            
        hour = current_observation['datetime_obj'].hour
        speed = current_observation['wind_speed']
        direction = current_observation['wind_dir']
        
        X = pd.DataFrame([[hour, speed, direction]], columns=['hour', 'wind_speed', 'wind_dir'])
        
        results = {}
        for h in self.horizons:
            try:
                pred_s = self.models_speed[h].predict(X)[0]
                pred_d = self.models_dir[h].predict(X)[0]
                results[h] = (pred_s, pred_d)
            except:
                results[h] = (speed, direction)
        
        return results
