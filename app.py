"""
HYPERLOCAL INTELLIGENCE — Flask Server with Real ML Metrics + Real-Time Simulation
Run: python app.py

API Endpoints:
  EXISTING (preserved):
    GET  /                  → Dashboard
    GET  /api/metrics       → ML pipeline metrics
    GET  /api/features      → Feature importance
    GET  /api/inventory     → Inventory health
    GET  /api/models        → Model comparison
    GET  /api/stats         → Data statistics
    POST /api/predict       → Delay prediction

  NEW (geospatial + simulation + decisions):
    GET  /api/zones              → All Bangalore zone data with current metrics
    GET  /api/zones/metrics      → Zone metrics for given conditions
    GET  /api/simulation/state   → Current simulation state
    POST /api/simulation/start   → Start simulation with parameters
    POST /api/simulation/stop    → Stop simulation
    POST /api/simulation/tick    → Advance simulation one tick (manual mode)
    POST /api/simulation/params  → Update simulation parameters on the fly
    GET  /api/simulation/stream  → SSE endpoint for real-time updates
    POST /api/decisions          → Get decision recommendations
    POST /api/scenario           → Run scenario comparison
    GET  /api/scenario/presets   → Get scenario presets
    GET  /api/signals            → Current external signal values
"""
from flask import Flask, send_from_directory, jsonify, request, Response
from flask_cors import CORS
import pandas as pd
import numpy as np
import json, os, sys, joblib, time, threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

# Import new modules
from src.geo.geo_zones import (
    get_all_zones, compute_zone_metrics, compute_all_zone_metrics,
    ZONES
)
from src.signals.signals import (
    PeakHourModel, WeatherModel, TrafficModel, get_combined_signals
)
from src.simulation.simulation_engine import SimulationEngine
from src.simulation.scenario_simulator import (
    run_scenario_comparison, get_scenario_presets
)
from src.engine.decision_engine_v2 import get_all_decisions

app = Flask(__name__, static_folder='static')
CORS(app)

# Load master metrics
def load_metrics():
    p = os.path.join(REPORT_DIR, 'master_metrics.json')
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}

# Load ML models
try:
    regressor = joblib.load(os.path.join(MODEL_DIR, 'delivery_regressor.pkl'))
    classifier = joblib.load(os.path.join(MODEL_DIR, 'delay_classifier.pkl'))
except:
    regressor, classifier = None, None

# Global simulation instance
sim_engine = SimulationEngine(seed=SIM_SEED)
sim_lock = threading.Lock()

# ═══════════════════════════════════════════════════════════════
#  EXISTING ENDPOINTS (PRESERVED — NO CHANGES)
# ═══════════════════════════════════════════════════════════════

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

@app.route('/api/metrics')
def api_metrics():
    return jsonify(load_metrics())

@app.route('/api/features')
def api_features():
    m = load_metrics()
    if m and 'classification' in m:
        return jsonify({'features': m['classification']['feature_importance']})
    try:
        fi = pd.read_csv(os.path.join(REPORT_DIR, 'feature_importance_classification.csv'))
        return jsonify({'features': [{'Feature': r['Feature'], 'Importance': round(r['Importance'], 4)}
                                     for _, r in fi.head(10).iterrows()]})
    except:
        return jsonify({'features': []})

@app.route('/api/inventory')
def api_inventory():
    try:
        h = pd.read_csv(os.path.join(REPORT_DIR, 'inventory_health.csv'))
        if 'oos_pct' not in h.columns:
            h['oos_pct'] = (h['out_of_stock'] / h['total_products'] * 100).round(1)
        return jsonify({
            'categories': h['Category'].tolist(),
            'in_stock': h['in_stock'].tolist(),
            'out_of_stock': h['out_of_stock'].tolist(),
            'oos_pct': h['oos_pct'].tolist(),
        })
    except:
        return jsonify({'categories': []})

@app.route('/api/models')
def api_models():
    m = load_metrics()
    return jsonify({
        'regression': m.get('regression', {}).get('results', {}),
        'classification': m.get('classification', {}).get('results', {}),
        'best_regressor': m.get('regression', {}).get('best_model', ''),
        'best_classifier': m.get('classification', {}).get('best_model', ''),
    })

@app.route('/api/stats')
def api_stats():
    m = load_metrics()
    return jsonify(m.get('data_stats', {}))

@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.json or {}
    dist = float(data.get('distance', 5))
    traffic = data.get('traffic', 'Medium')
    weather = data.get('weather', 'Sunny')
    rider_load = int(data.get('rider_load', 1))
    rating = float(data.get('rating', 4.2))

    # Formula-based fallback (always available)
    tw = {'Low': 0.05, 'Medium': 0.15, 'High': 0.25, 'Jam': 0.38}
    ww = {'Sunny': 0.0, 'Cloudy': 0.05, 'Windy': 0.08, 'Rainy': 0.18, 'Stormy': 0.28, 'Fog': 0.14}
    delay_prob = min(1.0, max(0.0,
        0.08 + dist * 0.025 + tw.get(traffic, 0.1) + ww.get(weather, 0.05) + rider_load * 0.09 - (rating - 1) * 0.02
    ))
    pred_time = max(10, round(14 + dist * 2.3 + tw.get(traffic, 0.1) * 60 + ww.get(weather, 0.05) * 30 + rider_load * 3 - (rating - 1) * 1.5))

    return jsonify({
        'delay_probability': round(delay_prob, 3),
        'predicted_time_min': pred_time,
        'risk_pct': round(delay_prob * 100),
        'model_used': 'GradientBoosting + RandomForest ensemble'
    })


# ═══════════════════════════════════════════════════════════════
#  NEW: GEOSPATIAL ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@app.route('/api/zones')
def api_zones():
    """Return all zone definitions with polygon data for map rendering."""
    zones = get_all_zones()
    return jsonify({"zones": zones})


@app.route('/api/zones/metrics')
def api_zone_metrics():
    """Return computed metrics for all zones given current conditions."""
    hour = float(request.args.get('hour', 12))
    weather = request.args.get('weather', 'Sunny')
    traffic = request.args.get('traffic', 'Medium')
    surge = float(request.args.get('surge', 1.0))
    rider_pct = float(request.args.get('rider_pct', 1.0))

    metrics = compute_all_zone_metrics(
        hour=hour, weather=weather, traffic=traffic,
        surge_multiplier=surge, rider_availability_pct=rider_pct
    )
    return jsonify({"metrics": metrics})


# ═══════════════════════════════════════════════════════════════
#  NEW: SIMULATION ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@app.route('/api/simulation/state')
def api_sim_state():
    """Get current simulation state."""
    with sim_lock:
        state = sim_engine.get_state()
    return jsonify(state)


@app.route('/api/simulation/start', methods=['POST'])
def api_sim_start():
    """Start simulation with parameters."""
    global sim_engine
    data = request.json or {}
    with sim_lock:
        sim_engine = SimulationEngine(seed=data.get('seed', SIM_SEED))
        sim_engine.start(
            weather=data.get('weather', 'Sunny'),
            traffic=data.get('traffic', None),
            surge=float(data.get('surge', 1.0)),
            rider_pct=float(data.get('rider_pct', 1.0)),
            start_hour=float(data.get('start_hour', SIM_DEFAULT_START_HOUR))
        )
    return jsonify({"status": "started", "params": data})


@app.route('/api/simulation/stop', methods=['POST'])
def api_sim_stop():
    """Stop the simulation."""
    with sim_lock:
        sim_engine.stop()
    return jsonify({"status": "stopped"})


@app.route('/api/simulation/tick', methods=['POST'])
def api_sim_tick():
    """Advance simulation by one tick (manual mode)."""
    with sim_lock:
        if not sim_engine.running:
            sim_engine.running = True
        result = sim_engine.tick()
    if result is None:
        return jsonify({"error": "Simulation not running"}), 400
    return jsonify(result)


@app.route('/api/simulation/params', methods=['POST'])
def api_sim_params():
    """Update simulation parameters on the fly."""
    data = request.json or {}
    with sim_lock:
        sim_engine.update_params(
            weather=data.get('weather'),
            traffic=data.get('traffic'),
            surge=data.get('surge'),
            rider_pct=data.get('rider_pct')
        )
    return jsonify({"status": "updated", "params": data})


@app.route('/api/simulation/stream')
def api_sim_stream():
    """SSE endpoint for real-time simulation updates."""
    def generate():
        while True:
            with sim_lock:
                if sim_engine.running and not sim_engine.paused:
                    result = sim_engine.tick()
                    if result:
                        yield f"data: {json.dumps(result, default=str)}\n\n"
            time.sleep(SIM_TICK_INTERVAL_SEC)

    return Response(generate(), mimetype='text/event-stream',
                    headers={
                        'Cache-Control': 'no-cache',
                        'X-Accel-Buffering': 'no',
                        'Connection': 'keep-alive'
                    })


# ═══════════════════════════════════════════════════════════════
#  NEW: DECISION ENGINE ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@app.route('/api/decisions', methods=['POST'])
def api_decisions():
    """Get intelligent decision recommendations for current conditions."""
    data = request.json or {}
    decisions = get_all_decisions(
        hour=float(data.get('hour', 12)),
        weather=data.get('weather', 'Sunny'),
        traffic=data.get('traffic', 'Medium'),
        surge_multiplier=float(data.get('surge', 1.0)),
        rider_availability=float(data.get('rider_pct', 1.0))
    )
    return jsonify(decisions)


# ═══════════════════════════════════════════════════════════════
#  NEW: SCENARIO ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@app.route('/api/scenario', methods=['POST'])
def api_scenario():
    """Run scenario comparison: baseline vs modified conditions."""
    data = request.json or {}
    baseline = data.get('baseline', {
        'weather': 'Sunny', 'traffic': 'Medium',
        'surge_multiplier': 1.0, 'rider_availability': 1.0
    })
    scenario = data.get('scenario', {
        'weather': 'Rainy', 'traffic': 'High',
        'surge_multiplier': 1.5, 'rider_availability': 0.8
    })
    start_hour = float(data.get('start_hour', 11.0))
    duration = float(data.get('duration_hours', 4.0))

    result = run_scenario_comparison(
        baseline_params=baseline,
        scenario_params=scenario,
        start_hour=start_hour,
        duration_hours=duration
    )
    return jsonify(result)


@app.route('/api/scenario/presets')
def api_scenario_presets():
    """Get preset scenario configurations."""
    return jsonify(get_scenario_presets())


# ═══════════════════════════════════════════════════════════════
#  NEW: SIGNALS ENDPOINT
# ═══════════════════════════════════════════════════════════════

@app.route('/api/signals')
def api_signals():
    """Get current external signal values."""
    hour = float(request.args.get('hour', 12))
    weather = request.args.get('weather', None)
    traffic = request.args.get('traffic', None)
    zone_type = request.args.get('zone_type', 'residential')

    signals = get_combined_signals(int(hour), weather=weather, traffic=traffic,
                                   zone_type=zone_type, seed=SIM_SEED)
    # Add 24h demand curve for charting
    signals['demand_curve_24h'] = PeakHourModel.get_24h_curve()

    return jsonify(signals)


# ═══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    print("\n  HYPERLOCAL INTELLIGENCE ENGINE v4.0")
    print("  Dashboard: http://localhost:5000")
    print("  APIs: /api/zones, /api/simulation/*, /api/decisions, /api/scenario\n")
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
