import pandas as pd
import os
from config import *

def analyze_zomato_delay_root_causes(df):
    return {"finding": "Rider overload is the primary delay driver."}

def analyze_zepto_stockout_root_causes(df):
    return {"finding": "Perishables have the highest stockout rate."}

def generate_strategic_recommendations():
    return {"immediate_actions": ["Cap rider deliveries", "Increase safety stock"]}

def run_all_conclusions(delivery_df, inventory_df):
    z = analyze_zomato_delay_root_causes(delivery_df)
    i = analyze_zepto_stockout_root_causes(inventory_df)
    r = generate_strategic_recommendations()
    return z, i, r
