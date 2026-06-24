import pandas as pd
import os
from config import *

def optimize_inventory(retail_df, inventory_df, forecasts, classification):
    # Simplified logic to generate inventory_health.csv
    health = inventory_df.groupby('Category').agg(
        total_products=('outOfStock', 'count'),
        out_of_stock=('outOfStock', 'sum'),
        in_stock=('outOfStock', lambda x: (x == False).sum())
    ).reset_index()
    
    health.to_csv(os.path.join(REPORT_DIR, 'inventory_health.csv'), index=False)
    return {}, {}, health
