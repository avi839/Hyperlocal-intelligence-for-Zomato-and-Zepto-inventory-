"""
SCENARIO SIMULATOR
===================
Runs parallel what-if simulations to compare BEFORE vs AFTER metrics.

Given a baseline and a modified scenario (different traffic, weather,
surge, rider availability), it fast-forwards through a time window
and returns side-by-side metrics for comparison.
"""

import copy
import random

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.geo.geo_zones import ZONES, compute_all_zone_metrics
from src.signals.signals import (
    PeakHourModel, WeatherModel, TrafficModel, get_combined_signals
)


def run_scenario_comparison(
    baseline_params,
    scenario_params,
    start_hour=8.0,
    duration_hours=4.0,
    tick_minutes=10
):
    """
    Run two parallel fast-forward simulations and compare results.

    Args:
        baseline_params: dict with {weather, traffic, surge_multiplier, rider_availability}
        scenario_params: dict with same keys but modified values
        start_hour: simulation start (0-23)
        duration_hours: how many hours to simulate
        tick_minutes: granularity per tick

    Returns:
        dict with 'baseline', 'scenario', and 'delta' metrics
    """
    baseline = _simulate_fast(baseline_params, start_hour, duration_hours, tick_minutes, seed=42)
    scenario = _simulate_fast(scenario_params, start_hour, duration_hours, tick_minutes, seed=42)

    # Compute deltas
    delta = {}
    for key in baseline:
        if isinstance(baseline[key], (int, float)) and isinstance(scenario[key], (int, float)):
            delta[key] = round(scenario[key] - baseline[key], 2)

    return {
        "baseline": baseline,
        "scenario": scenario,
        "delta": delta,
        "baseline_params": baseline_params,
        "scenario_params": scenario_params,
        "time_window": {
            "start_hour": start_hour,
            "duration_hours": duration_hours
        }
    }


def _simulate_fast(params, start_hour, duration_hours, tick_minutes, seed=42):
    """
    Fast-forward simulation without real-time delays.
    Returns aggregated metrics over the time window.
    """
    rng = random.Random(seed)

    weather = params.get("weather", "Sunny")
    traffic = params.get("traffic", "Medium")
    surge = params.get("surge_multiplier", 1.0)
    rider_pct = params.get("rider_availability", 1.0)

    total_orders = 0
    total_delivered = 0
    total_delayed = 0
    total_eta_sum = 0
    total_cost = 0
    zone_snapshots = []

    n_ticks = int(duration_hours * 60 / tick_minutes)

    for tick in range(n_ticks):
        hour = (start_hour + tick * tick_minutes / 60.0) % 24

        # Compute zone metrics for this tick
        zone_metrics = compute_all_zone_metrics(
            hour=hour,
            weather=weather,
            traffic=traffic,
            surge_multiplier=surge,
            rider_availability_pct=rider_pct
        )

        tick_orders = 0
        tick_delivered = 0
        tick_delayed = 0
        tick_eta_sum = 0

        for zone_id, zm in zone_metrics.items():
            # Orders generated this tick
            orders = max(0, int(zm["demand_per_hour"] / (60 / tick_minutes)
                                + rng.uniform(-2, 2)))
            tick_orders += orders

            # Delivery simulation
            delivery_rate = min(1.0, zm["active_riders"] * 2 / max(1, orders))
            delivered = int(orders * delivery_rate)
            tick_delivered += delivered

            # Delays
            delayed = int(delivered * zm["delay_probability"])
            tick_delayed += delayed

            # ETA
            tick_eta_sum += zm["avg_eta_min"] * delivered

        total_orders += tick_orders
        total_delivered += max(1, tick_delivered)
        total_delayed += tick_delayed
        total_eta_sum += tick_eta_sum

        # Cost model: base + rider cost + surge cost
        active_riders = sum(zm["active_riders"] for zm in zone_metrics.values())
        tick_cost = active_riders * 25 + tick_orders * 8  # ₹25/rider/tick + ₹8/order
        if surge > 1.0:
            tick_cost *= 0.9  # surge pricing subsidizes costs
        total_cost += tick_cost

        if tick % max(1, n_ticks // 5) == 0:
            zone_snapshots.append({
                "hour": round(hour, 1),
                "zones": {zid: {
                    "delay_prob": zm["delay_probability"],
                    "eta": zm["avg_eta_min"],
                    "demand": zm["demand_per_hour"]
                } for zid, zm in zone_metrics.items()}
            })

    # Aggregate metrics
    avg_eta = total_eta_sum / max(1, total_delivered)
    delay_rate = total_delayed / max(1, total_delivered) * 100
    throughput = total_delivered / max(1, duration_hours)

    # Revenue impact model
    revenue_per_order = 85  # ₹85 avg order value margin
    lost_revenue = total_delayed * revenue_per_order * 0.15  # 15% of delayed orders churn

    return {
        "total_orders": total_orders,
        "total_delivered": total_delivered,
        "total_delayed": total_delayed,
        "avg_eta_min": round(avg_eta, 1),
        "delay_rate_pct": round(delay_rate, 1),
        "throughput_per_hour": round(throughput, 1),
        "total_cost_inr": round(total_cost),
        "cost_per_delivery": round(total_cost / max(1, total_delivered), 1),
        "lost_revenue_inr": round(lost_revenue),
        "rider_utilization_pct": round(min(100, total_orders / max(1, total_delivered) * 100 * 0.85), 1),
        "customer_satisfaction": round(max(60, 100 - delay_rate * 0.8 - max(0, avg_eta - 25) * 0.5), 1),
        "zone_snapshots": zone_snapshots
    }


def get_scenario_presets():
    """Return common scenario presets for quick testing."""
    return {
        "normal": {
            "label": "Normal Operations",
            "params": {"weather": "Sunny", "traffic": "Medium",
                       "surge_multiplier": 1.0, "rider_availability": 1.0}
        },
        "rainy_evening": {
            "label": "Rainy Evening Rush",
            "params": {"weather": "Rainy", "traffic": "High",
                       "surge_multiplier": 1.5, "rider_availability": 0.8}
        },
        "storm_surge": {
            "label": "Storm + Order Surge",
            "params": {"weather": "Stormy", "traffic": "Jam",
                       "surge_multiplier": 2.0, "rider_availability": 0.6}
        },
        "optimized": {
            "label": "Optimized Fleet",
            "params": {"weather": "Sunny", "traffic": "Medium",
                       "surge_multiplier": 1.0, "rider_availability": 1.3}
        },
        "weekend_peak": {
            "label": "Weekend Peak",
            "params": {"weather": "Cloudy", "traffic": "High",
                       "surge_multiplier": 1.3, "rider_availability": 0.9}
        }
    }
