from xgboost import XGBClassifier
import pandas as pd
import os
from config import *
import joblib

def train_classification_models(X, y, feature_cols):
    model = XGBClassifier(n_estimators=100, random_state=RANDOM_STATE)
    model.fit(X, y)
    joblib.dump(model, os.path.join(MODEL_DIR, 'delay_classifier.pkl'))
    
    fi = pd.DataFrame({'Feature': feature_cols, 'Importance': model.feature_importances_})
    fi.to_csv(os.path.join(REPORT_DIR, 'feature_importance_classification.csv'), index=False)
    
    return model, {}, fi
