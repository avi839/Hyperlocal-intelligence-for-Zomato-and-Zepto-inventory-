import pandas as pd
import numpy as np

def engineer_delivery_features(df):
    feature_cols = ['distance_km', 'hour_ordered', 'multiple_deliveries', 'is_festival']
    # Add dummy categorical encoding for weather and traffic if they exist
    if 'Weather_conditions' in df.columns:
        df = pd.get_dummies(df, columns=['Weather_conditions', 'Road_traffic_density'], drop_first=True)
    
    # Update feature_cols with dummies
    feature_cols = [c for c in df.columns if c in feature_cols or 'Weather_' in c or 'Road_' in c]
    
    X = df[feature_cols].fillna(0)
    y_reg = df['Time_taken (min)']
    y_cls = df['is_late']
    
    return X, y_reg, y_cls, feature_cols
