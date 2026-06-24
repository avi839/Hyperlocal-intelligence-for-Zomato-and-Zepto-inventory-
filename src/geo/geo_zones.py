"""
GEOSPATIAL INTELLIGENCE MODULE
================================
Defines 12 Bangalore delivery zones with real coordinates, polygon boundaries,
and functions to compute zone-level delivery metrics.

Each zone has:
  - Real centroid lat/lng for Bangalore neighborhoods
  - Approximate polygon boundary for map overlay
  - Base demand curve, rider capacity, and average distances
  - Functions to compute delay risk, ETA, and order density per zone
"""

import math
import random
import numpy as np

# ═══════════════════════════════════════════════════════════════
#  BANGALORE ZONE DEFINITIONS — Real Coordinates
# ═══════════════════════════════════════════════════════════════

ZONES = {
    "koramangala": {
        "id": "koramangala",
        "name": "Koramangala",
        "centroid": [12.9352, 77.6245],
        "color": "#00f5d4",
        "polygon": [
            [12.9420, 77.6150], [12.9420, 77.6340],
            [12.9280, 77.6340], [12.9280, 77.6150]
        ],
        "base_demand": 85,       # orders/hour at peak
        "base_riders": 22,
        "avg_distance_km": 3.2,
        "restaurant_density": 0.92,  # 0-1 scale
        "zone_type": "premium"
    },
    "indiranagar": {
        "id": "indiranagar",
        "name": "Indiranagar",
        "centroid": [12.9784, 77.6408],
        "color": "#9b72ff",
        "polygon": [
            [12.9850, 77.6310], [12.9850, 77.6510],
            [12.9720, 77.6510], [12.9720, 77.6310]
        ],
        "base_demand": 78,
        "base_riders": 20,
        "avg_distance_km": 2.8,
        "restaurant_density": 0.88,
        "zone_type": "premium"
    },
    "whitefield": {
        "id": "whitefield",
        "name": "Whitefield",
        "centroid": [12.9698, 77.7500],
        "color": "#ff6eb4",
        "polygon": [
            [12.9800, 77.7350], [12.9800, 77.7650],
            [12.9600, 77.7650], [12.9600, 77.7350]
        ],
        "base_demand": 65,
        "base_riders": 16,
        "avg_distance_km": 4.5,
        "restaurant_density": 0.62,
        "zone_type": "tech_hub"
    },
    "hsr_layout": {
        "id": "hsr_layout",
        "name": "HSR Layout",
        "centroid": [12.9116, 77.6389],
        "color": "#f59e0b",
        "polygon": [
            [12.9200, 77.6280], [12.9200, 77.6500],
            [12.9030, 77.6500], [12.9030, 77.6280]
        ],
        "base_demand": 72,
        "base_riders": 18,
        "avg_distance_km": 3.0,
        "restaurant_density": 0.78,
        "zone_type": "residential"
    },
    "btm_layout": {
        "id": "btm_layout",
        "name": "BTM Layout",
        "centroid": [12.9166, 77.6101],
        "color": "#2ed573",
        "polygon": [
            [12.9250, 77.6000], [12.9250, 77.6200],
            [12.9080, 77.6200], [12.9080, 77.6000]
        ],
        "base_demand": 60,
        "base_riders": 15,
        "avg_distance_km": 2.5,
        "restaurant_density": 0.72,
        "zone_type": "residential"
    },
    "jayanagar": {
        "id": "jayanagar",
        "name": "Jayanagar",
        "centroid": [12.9250, 77.5838],
        "color": "#ff4757",
        "polygon": [
            [12.9350, 77.5740], [12.9350, 77.5940],
            [12.9150, 77.5940], [12.9150, 77.5740]
        ],
        "base_demand": 55,
        "base_riders": 14,
        "avg_distance_km": 2.8,
        "restaurant_density": 0.68,
        "zone_type": "residential"
    },
    "jp_nagar": {
        "id": "jp_nagar",
        "name": "JP Nagar",
        "centroid": [12.9063, 77.5857],
        "color": "#1e90ff",
        "polygon": [
            [12.9160, 77.5760], [12.9160, 77.5960],
            [12.8970, 77.5960], [12.8970, 77.5760]
        ],
        "base_demand": 48,
        "base_riders": 12,
        "avg_distance_km": 3.5,
        "restaurant_density": 0.58,
        "zone_type": "residential"
    },
    "electronic_city": {
        "id": "electronic_city",
        "name": "Electronic City",
        "centroid": [12.8440, 77.6593],
        "color": "#ff8c00",
        "polygon": [
            [12.8560, 77.6450], [12.8560, 77.6740],
            [12.8320, 77.6740], [12.8320, 77.6450]
        ],
        "base_demand": 58,
        "base_riders": 14,
        "avg_distance_km": 5.0,
        "restaurant_density": 0.45,
        "zone_type": "tech_hub"
    },
    "marathahalli": {
        "id": "marathahalli",
        "name": "Marathahalli",
        "centroid": [12.9591, 77.6974],
        "color": "#e056fd",
        "polygon": [
            [12.9680, 77.6870], [12.9680, 77.7080],
            [12.9500, 77.7080], [12.9500, 77.6870]
        ],
        "base_demand": 62,
        "base_riders": 15,
        "avg_distance_km": 3.8,
        "restaurant_density": 0.65,
        "zone_type": "tech_hub"
    },
    "mg_road": {
        "id": "mg_road",
        "name": "MG Road",
        "centroid": [12.9756, 77.6068],
        "color": "#00d2d3",
        "polygon": [
            [12.9830, 77.5970], [12.9830, 77.6170],
            [12.9680, 77.6170], [12.9680, 77.5970]
        ],
        "base_demand": 70,
        "base_riders": 18,
        "avg_distance_km": 2.2,
        "restaurant_density": 0.85,
        "zone_type": "commercial"
    },
    "yelahanka": {
        "id": "yelahanka",
        "name": "Yelahanka",
        "centroid": [13.1007, 77.5963],
        "color": "#a29bfe",
        "polygon": [
            [13.1100, 77.5850], [13.1100, 77.6080],
            [13.0910, 77.6080], [13.0910, 77.5850]
        ],
        "base_demand": 35,
        "base_riders": 10,
        "avg_distance_km": 4.8,
        "restaurant_density": 0.38,
        "zone_type": "suburban"
    },
    "banashankari": {
        "id": "banashankari",
        "name": "Banashankari",
        "centroid": [12.9255, 77.5468],
        "color": "#fdcb6e",
        "polygon": [
            [12.9350, 77.5370], [12.9350, 77.5570],
            [12.9160, 77.5570], [12.9160, 77.5370]
        ],
        "base_demand": 42,
        "base_riders": 11,
        "avg_distance_km": 3.6,
        "restaurant_density": 0.52,
        "zone_type": "residential"
    }
}


# ═══════════════════════════════════════════════════════════════
#  DEMAND CURVE — Realistic hourly demand multiplier
# ═══════════════════════════════════════════════════════════════

# 24-hour demand multiplier: morning lull → lunch peak → afternoon dip → dinner peak
HOURLY_DEMAND_CURVE = [
    0.05, 0.03, 0.02, 0.02, 0.03, 0.05,   # 0-5am: minimal
    0.12, 0.25, 0.40, 0.35, 0.50, 0.75,    # 6-11am: breakfast ramp
    1.00, 0.95, 0.70, 0.45, 0.40, 0.55,    # 12-5pm: lunch peak + afternoon
    0.80, 1.00, 0.95, 0.80, 0.55, 0.25     # 6-11pm: dinner peak
]


def get_all_zones():
    """Return all zone data for map rendering."""
    return list(ZONES.values())


def get_zone_by_id(zone_id):
    """Get a specific zone by its ID."""
    return ZONES.get(zone_id)


def get_zone_for_point(lat, lng):
    """Determine which zone a lat/lng point falls in using bounding box check."""
    for zone_id, zone in ZONES.items():
        poly = zone["polygon"]
        min_lat = min(p[0] for p in poly)
        max_lat = max(p[0] for p in poly)
        min_lng = min(p[1] for p in poly)
        max_lng = max(p[1] for p in poly)
        if min_lat <= lat <= max_lat and min_lng <= lng <= max_lng:
            return zone_id
    return None


def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate great-circle distance between two points in km."""
    r = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def get_demand_multiplier(hour):
    """Get demand multiplier for a given hour (0-23)."""
    return HOURLY_DEMAND_CURVE[int(hour) % 24]


def compute_zone_metrics(zone_id, hour=12, weather="Sunny", traffic="Medium",
                         surge_multiplier=1.0, rider_availability_pct=1.0):
    """
    Compute real-time metrics for a zone given current conditions.

    Returns:
        dict with: demand, active_riders, delay_probability, avg_eta,
                   order_density, risk_level, supply_demand_ratio
    """
    zone = ZONES.get(zone_id)
    if not zone:
        return None

    # --- Demand calculation ---
    base_demand = zone["base_demand"]
    hourly_mult = get_demand_multiplier(hour)
    demand = base_demand * hourly_mult * surge_multiplier

    # Weather impact on demand (rain increases food delivery demand)
    weather_demand_mult = {
        "Sunny": 1.0, "Cloudy": 1.05, "Windy": 0.95,
        "Rainy": 1.25, "Stormy": 1.35, "Fog": 0.90
    }
    demand *= weather_demand_mult.get(weather, 1.0)

    # --- Rider supply ---
    active_riders = max(1, int(zone["base_riders"] * rider_availability_pct *
                                hourly_mult * 1.2))  # riders scale with demand but lag

    # --- Supply/demand ratio ---
    supply_demand_ratio = active_riders / max(1, demand) * 10  # normalized

    # --- Traffic speed factor ---
    traffic_speed = {"Low": 1.0, "Medium": 0.75, "High": 0.50, "Jam": 0.30}
    speed_factor = traffic_speed.get(traffic, 0.75)

    # Weather speed penalty
    weather_speed = {
        "Sunny": 1.0, "Cloudy": 0.95, "Windy": 0.90,
        "Rainy": 0.70, "Stormy": 0.50, "Fog": 0.60
    }
    speed_factor *= weather_speed.get(weather, 1.0)

    # --- ETA calculation ---
    base_eta = 12 + zone["avg_distance_km"] * 2.5  # base minutes
    traffic_add = zone["avg_distance_km"] / max(0.1, speed_factor) * 1.5
    overload_penalty = max(0, (demand / max(1, active_riders) - 3)) * 5
    avg_eta = round(base_eta + traffic_add + overload_penalty, 1)

    # --- Delay probability ---
    # Factors: supply/demand ratio, traffic, weather, distance
    delay_prob = 0.08  # base
    delay_prob += max(0, 0.3 - supply_demand_ratio * 0.15)  # supply shortage
    delay_prob += (1 - speed_factor) * 0.4                   # traffic/weather
    delay_prob += zone["avg_distance_km"] * 0.02              # distance
    delay_prob += overload_penalty * 0.03                     # overload
    delay_prob = round(min(0.95, max(0.02, delay_prob)), 3)

    # --- Risk level ---
    if delay_prob < 0.25:
        risk_level = "low"
    elif delay_prob < 0.50:
        risk_level = "medium"
    elif delay_prob < 0.75:
        risk_level = "high"
    else:
        risk_level = "critical"

    return {
        "zone_id": zone_id,
        "zone_name": zone["name"],
        "demand_per_hour": round(demand, 1),
        "active_riders": active_riders,
        "delay_probability": delay_prob,
        "avg_eta_min": avg_eta,
        "order_density": round(demand / 10, 1),  # orders per sq km approx
        "risk_level": risk_level,
        "supply_demand_ratio": round(supply_demand_ratio, 2),
        "speed_factor": round(speed_factor, 2),
        "centroid": zone["centroid"],
        "color": zone["color"]
    }


def compute_all_zone_metrics(hour=12, weather="Sunny", traffic="Medium",
                             surge_multiplier=1.0, rider_availability_pct=1.0):
    """Compute metrics for all zones at once."""
    results = {}
    for zone_id in ZONES:
        results[zone_id] = compute_zone_metrics(
            zone_id, hour, weather, traffic,
            surge_multiplier, rider_availability_pct
        )
    return results


def generate_random_point_in_zone(zone_id):
    """Generate a random lat/lng within a zone's bounding box."""
    zone = ZONES.get(zone_id)
    if not zone:
        return None
    poly = zone["polygon"]
    min_lat = min(p[0] for p in poly)
    max_lat = max(p[0] for p in poly)
    min_lng = min(p[1] for p in poly)
    max_lng = max(p[1] for p in poly)
    return [
        round(random.uniform(min_lat, max_lat), 6),
        round(random.uniform(min_lng, max_lng), 6)
    ]
