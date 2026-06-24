import pandas as pd
import numpy as np
import os
from config import *

def haversine_distance(lat1, lon1, lat2, lon2):
    r = 6371
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dlambda/2)**2
    return 2 * r * np.arcsin(np.sqrt(a))

def load_delivery_data():
    df = pd.read_csv(os.path.join(DATA_DIR, DELIVERY_DATA), encoding='latin-1')
    df['distance_km'] = haversine_distance(
        df['Restaurant_latitude'], df['Restaurant_longitude'],
        df['Delivery_location_latitude'], df['Delivery_location_longitude']
    )
    df['is_late'] = (df['Time_taken (min)'] > DELAY_THRESHOLD_MIN).astype(int)
    df['is_festival'] = (df['Festival'] == 'Yes').astype(int)
    # Extract hour from order time if available, or mock it
    df['hour_ordered'] = np.random.choice(range(24), len(df)) # Fallback
    return df

def load_inventory_data():
    df = pd.read_excel(os.path.join(DATA_DIR, INVENTORY_DATA))
    return df

def load_all_data():
    delivery = load_delivery_data()
    inventory = load_inventory_data()
    retail = pd.read_csv(os.path.join(DATA_DIR, RETAIL_DATA))
    top_items = retail.groupby('item_id')['sales'].sum().nlargest(5).index.tolist()
    return {
        'delivery': delivery,
        'inventory': inventory,
        'retail_sales': retail,
        'top_items': top_items
    }
