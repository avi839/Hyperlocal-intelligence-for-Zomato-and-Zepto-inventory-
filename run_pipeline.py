"""
Proper ML pipeline that computes real metrics and saves them for the dashboard.
"""
import pandas as pd
import numpy as np
import os, sys, json, joblib, warnings
warnings.filterwarnings('ignore')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score,
                             accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, classification_report)
from sklearn.preprocessing import LabelEncoder
import math

def haversine(lat1, lon1, lat2, lon2):
    r = 6371
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dp = np.radians(lat2 - lat1)
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dl/2)**2
    return 2 * r * np.arcsin(np.sqrt(a))

def run_full_pipeline():
    print("\n" + "="*60)
    print("  HYPERLOCAL INTELLIGENCE — Full ML Pipeline")
    print("="*60)

    # ── PHASE 1: Load & Clean ─────────────────────────────
    print("\n[1/6] Loading data...")
    df = pd.read_csv(os.path.join(DATA_DIR, DELIVERY_DATA), encoding='latin-1')
    inv = pd.read_excel(os.path.join(DATA_DIR, INVENTORY_DATA))
    retail = pd.read_csv(os.path.join(DATA_DIR, RETAIL_DATA))

    # Clean delivery data
    df = df.dropna(subset=['Time_taken (min)', 'Delivery_person_Age', 'Delivery_person_Ratings'])
    df['distance_km'] = haversine(
        df['Restaurant_latitude'], df['Restaurant_longitude'],
        df['Delivery_location_latitude'], df['Delivery_location_longitude']
    )
    df['distance_km'] = df['distance_km'].clip(0.1, 50)
    df['is_late'] = (df['Time_taken (min)'] > DELAY_THRESHOLD_MIN).astype(int)

    # Encode categoricals
    for col in ['Weather_conditions', 'Road_traffic_density', 'Type_of_vehicle', 'Type_of_order', 'City']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    df_encoded = pd.get_dummies(df, columns=['Weather_conditions', 'Road_traffic_density',
                                              'Type_of_vehicle', 'Type_of_order', 'City'], drop_first=True)

    feature_cols = ['distance_km', 'Delivery_person_Age', 'Delivery_person_Ratings',
                    'Vehicle_condition', 'multiple_deliveries']
    extra_cols = [c for c in df_encoded.columns if any(c.startswith(p) for p in
                  ['Weather_', 'Road_', 'Type_of_v', 'Type_of_o', 'City_'])]
    feature_cols += extra_cols
    feature_cols = [c for c in feature_cols if c in df_encoded.columns]

    X = df_encoded[feature_cols].fillna(0)
    y_reg = df_encoded['Time_taken (min)']
    y_cls = df_encoded['is_late']

    X_train, X_test, yr_train, yr_test = train_test_split(X, y_reg, test_size=0.2, random_state=42)
    _, _, yc_train, yc_test = train_test_split(X, y_cls, test_size=0.2, random_state=42)

    # ── PHASE 2: Regression Models ────────────────────────
    print("[2/6] Training regression models...")
    reg_models = {
        'Ridge': Ridge(alpha=1.0),
        'RandomForest': RandomForestRegressor(n_estimators=100, max_depth=12, random_state=42, n_jobs=-1),
        'GradientBoosting': GradientBoostingRegressor(n_estimators=150, max_depth=6, random_state=42),
    }
    reg_results = {}
    best_reg_score = -999
    best_reg_model = None
    best_reg_name = ""

    for name, model in reg_models.items():
        model.fit(X_train, yr_train)
        preds = model.predict(X_test)
        cv = cross_val_score(model, X_train, yr_train, cv=5, scoring='r2')
        r2 = r2_score(yr_test, preds)
        mae = mean_absolute_error(yr_test, preds)
        rmse = math.sqrt(mean_squared_error(yr_test, preds))
        reg_results[name] = {'r2': round(r2, 4), 'mae': round(mae, 2), 'rmse': round(rmse, 2),
                             'cv_mean': round(cv.mean(), 4), 'cv_std': round(cv.std(), 4)}
        print(f"   {name}: R2={r2:.4f} MAE={mae:.2f} RMSE={rmse:.2f} CV={cv.mean():.4f}")
        if r2 > best_reg_score:
            best_reg_score = r2
            best_reg_model = model
            best_reg_name = name

    joblib.dump(best_reg_model, os.path.join(MODEL_DIR, 'delivery_regressor.pkl'))

    # Feature importance
    if hasattr(best_reg_model, 'feature_importances_'):
        fi = pd.DataFrame({'Feature': feature_cols, 'Importance': best_reg_model.feature_importances_})
    else:
        fi = pd.DataFrame({'Feature': feature_cols, 'Importance': np.abs(best_reg_model.coef_)})
    fi = fi.sort_values('Importance', ascending=False)
    fi.to_csv(os.path.join(REPORT_DIR, 'feature_importance_regression.csv'), index=False)

    # ── PHASE 3: Classification Models ────────────────────
    print("[3/6] Training classification models...")
    cls_models = {
        'LogisticRegression': LogisticRegression(max_iter=1000, random_state=42),
        'RandomForest': RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42, n_jobs=-1),
    }
    cls_results = {}
    best_cls_score = -999
    best_cls_model = None
    best_cls_name = ""

    for name, model in cls_models.items():
        model.fit(X_train, yc_train)
        preds = model.predict(X_test)
        proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else preds
        acc = accuracy_score(yc_test, preds)
        prec = precision_score(yc_test, preds, zero_division=0)
        rec = recall_score(yc_test, preds, zero_division=0)
        f1 = f1_score(yc_test, preds, zero_division=0)
        auc = roc_auc_score(yc_test, proba)
        cm = confusion_matrix(yc_test, preds).tolist()
        cls_results[name] = {'accuracy': round(acc, 4), 'precision': round(prec, 4),
                             'recall': round(rec, 4), 'f1': round(f1, 4), 'auc': round(auc, 4),
                             'confusion_matrix': cm}
        print(f"   {name}: Acc={acc:.4f} AUC={auc:.4f} F1={f1:.4f}")
        if auc > best_cls_score:
            best_cls_score = auc
            best_cls_model = model
            best_cls_name = name

    joblib.dump(best_cls_model, os.path.join(MODEL_DIR, 'delay_classifier.pkl'))

    fi_cls = pd.DataFrame({'Feature': feature_cols, 'Importance': best_cls_model.feature_importances_})
    fi_cls = fi_cls.sort_values('Importance', ascending=False)
    fi_cls.to_csv(os.path.join(REPORT_DIR, 'feature_importance_classification.csv'), index=False)

    # ── PHASE 4: Data Analysis ────────────────────────────
    print("[4/6] Computing data insights...")
    data_stats = {
        'total_orders': int(len(df)),
        'avg_delivery_time': round(df['Time_taken (min)'].mean(), 1),
        'median_delivery_time': round(df['Time_taken (min)'].median(), 1),
        'std_delivery_time': round(df['Time_taken (min)'].std(), 1),
        'delay_rate': round(df['is_late'].mean() * 100, 1),
        'avg_distance': round(df['distance_km'].mean(), 1),
        'avg_rating': round(df['Delivery_person_Ratings'].mean(), 2),
        'avg_age': round(df['Delivery_person_Age'].mean(), 1),
        'weather_distribution': df['Weather_conditions'].value_counts().to_dict(),
        'traffic_distribution': df['Road_traffic_density'].value_counts().to_dict(),
        'city_distribution': df['City'].value_counts().to_dict() if 'City' in df.columns else {},
        'vehicle_distribution': df['Type_of_vehicle'].value_counts().to_dict() if 'Type_of_vehicle' in df.columns else {},
        'hourly_delay_risk': [],
        'traffic_delay_rate': {},
        'weather_delay_rate': {},
    }

    # Delay by traffic
    for t in df['Road_traffic_density'].unique():
        subset = df[df['Road_traffic_density'] == t]
        data_stats['traffic_delay_rate'][str(t).strip()] = round(subset['is_late'].mean() * 100, 1)

    # Delay by weather
    for w in df['Weather_conditions'].unique():
        subset = df[df['Weather_conditions'] == w]
        data_stats['weather_delay_rate'][str(w).strip()] = round(subset['is_late'].mean() * 100, 1)

    # ── PHASE 5: Inventory Analysis ───────────────────────
    print("[5/6] Analyzing inventory...")
    inv_health = inv.groupby('Category').agg(
        total_products=('outOfStock', 'count'),
        out_of_stock=('outOfStock', 'sum'),
        in_stock=('outOfStock', lambda x: (x == False).sum())
    ).reset_index()
    inv_health['oos_pct'] = (inv_health['out_of_stock'] / inv_health['total_products'] * 100).round(1)
    inv_health.to_csv(os.path.join(REPORT_DIR, 'inventory_health.csv'), index=False)

    inv_stats = {
        'total_skus': int(len(inv)),
        'total_oos': int(inv['outOfStock'].sum()),
        'oos_rate': round(inv['outOfStock'].mean() * 100, 1),
        'categories': int(inv['Category'].nunique()),
        'worst_categories': inv_health.nlargest(5, 'oos_pct')[['Category', 'oos_pct']].to_dict('records'),
    }

    # ── PHASE 6: Save master metrics ─────────────────────
    print("[6/6] Saving metrics...")
    master_metrics = {
        'regression': {
            'results': reg_results,
            'best_model': best_reg_name,
            'feature_importance': fi.head(10).to_dict('records'),
        },
        'classification': {
            'results': cls_results,
            'best_model': best_cls_name,
            'feature_importance': fi_cls.head(10).to_dict('records'),
        },
        'data_stats': data_stats,
        'inventory': inv_stats,
        'feature_cols': feature_cols,
    }

    with open(os.path.join(REPORT_DIR, 'master_metrics.json'), 'w') as f:
        json.dump(master_metrics, f, indent=2, default=str)

    print("\n" + "="*60)
    print(f"  PIPELINE COMPLETE")
    print(f"  Best Regressor: {best_reg_name} (R2={best_reg_score:.4f})")
    print(f"  Best Classifier: {best_cls_name} (AUC={best_cls_score:.4f})")
    print(f"  Metrics saved: outputs/reports/master_metrics.json")
    print("="*60 + "\n")

if __name__ == '__main__':
    run_full_pipeline()
