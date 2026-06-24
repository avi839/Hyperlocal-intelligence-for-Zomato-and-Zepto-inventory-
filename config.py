import os

# --- PATHS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = BASE_DIR
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
MODEL_DIR = os.path.join(OUTPUT_DIR, "models")
PLOT_DIR = os.path.join(OUTPUT_DIR, "plots")
REPORT_DIR = os.path.join(OUTPUT_DIR, "reports")
SQL_DIR = os.path.join(OUTPUT_DIR, "sql_results")

for d in [MODEL_DIR, PLOT_DIR, REPORT_DIR, SQL_DIR]:
    os.makedirs(d, exist_ok=True)

# --- THRESHOLDS ---
DELAY_THRESHOLD_MIN = 35
DELAY_RISK_PROBABILITY = 0.6
SURGE_HOURS = [11, 12, 13, 14, 18, 19, 20, 21, 22]
RANDOM_STATE = 42

# --- DATA FILES ---
DELIVERY_DATA = "Zomato Dataset.csv"
RETAIL_DATA = "retail_sales.csv"
INVENTORY_DATA = "zepto_v1.xlsx"

# --- SIMULATION CONFIG ---
SIM_TICK_INTERVAL_SEC = 1.5       # real seconds between simulation ticks
SIM_TICK_MINUTES = 5              # simulated minutes per tick
SIM_DEFAULT_START_HOUR = 8.0      # simulation starts at 8 AM
SIM_SEED = 42                     # deterministic seed

# --- DECISION ENGINE THRESHOLDS ---
SURGE_TRIGGER_RATIO = 0.6         # supply/demand ratio below this triggers surge
SURGE_MAX_MULTIPLIER = 2.0        # maximum surge pricing multiplier
RIDER_TRANSFER_MAX = 3            # max riders to transfer at once
RISK_SCORE_CRITICAL = 70          # zone risk score threshold for critical
RISK_SCORE_HIGH = 50              # zone risk score threshold for high

# --- GEOSPATIAL ---
BANGALORE_CENTER = [12.9716, 77.5946]
MAP_DEFAULT_ZOOM = 12
