"""
EXTERNAL SIGNALS MODULE
========================
Simulates real-world external factors that affect delivery operations:
  - Peak hour demand patterns (time-based)
  - Weather conditions and impact factors
  - Traffic levels by time-of-day and zone type

All signals are deterministic given the same inputs, enabling
reproducible scenario simulations.
"""

import math
import random

# ═══════════════════════════════════════════════════════════════
#  PEAK HOUR MODEL — Time-based demand spikes
# ═══════════════════════════════════════════════════════════════

class PeakHourModel:
    """
    Models realistic demand patterns across a 24-hour cycle.
    Three peaks: breakfast (8-10am), lunch (12-2pm), dinner (7-10pm)
    """

    # Gaussian peak definitions: (center_hour, amplitude, width_sigma)
    PEAKS = [
        (9.0,  0.55, 1.2),   # breakfast peak
        (13.0, 1.00, 1.5),   # lunch peak (strongest)
        (20.0, 0.95, 1.8),   # dinner peak (wide, strong)
    ]

    BASE_LEVEL = 0.05  # minimum demand multiplier (late night)

    @classmethod
    def get_demand_multiplier(cls, hour):
        """
        Get demand multiplier for a fractional hour (0.0 - 23.99).
        Returns a value between ~0.05 (dead night) and ~1.0 (peak lunch/dinner).
        """
        h = float(hour) % 24
        total = cls.BASE_LEVEL
        for center, amplitude, sigma in cls.PEAKS:
            total += amplitude * math.exp(-0.5 * ((h - center) / sigma) ** 2)
        return round(min(1.0, total), 3)

    @classmethod
    def is_peak_hour(cls, hour):
        """Returns True if the hour falls within a peak window."""
        mult = cls.get_demand_multiplier(hour)
        return mult >= 0.6

    @classmethod
    def get_peak_info(cls, hour):
        """Return structured peak info for display."""
        mult = cls.get_demand_multiplier(hour)
        if mult >= 0.85:
            return {"level": "extreme", "label": "🔴 EXTREME PEAK", "color": "#ff4757"}
        elif mult >= 0.6:
            return {"level": "high", "label": "🟠 HIGH DEMAND", "color": "#f59e0b"}
        elif mult >= 0.35:
            return {"level": "moderate", "label": "🟡 MODERATE", "color": "#ffd32a"}
        else:
            return {"level": "low", "label": "🟢 LOW DEMAND", "color": "#2ed573"}

    @classmethod
    def get_24h_curve(cls):
        """Return demand multiplier for every hour (for charting)."""
        return [cls.get_demand_multiplier(h) for h in range(24)]


# ═══════════════════════════════════════════════════════════════
#  WEATHER MODEL — Condition impact on operations
# ═══════════════════════════════════════════════════════════════

class WeatherModel:
    """
    Models weather impact on delivery speed, delay probability, and demand.

    Rain increases demand (people don't want to go out) but also increases
    delivery time and delay risk.
    """

    CONDITIONS = {
        "Sunny": {
            "speed_factor": 1.00,    # no speed penalty
            "delay_add": 0.00,       # no additional delay probability
            "demand_mult": 1.00,     # normal demand
            "icon": "☀️",
            "severity": 0
        },
        "Cloudy": {
            "speed_factor": 0.95,
            "delay_add": 0.03,
            "demand_mult": 1.05,
            "icon": "⛅",
            "severity": 1
        },
        "Windy": {
            "speed_factor": 0.88,
            "delay_add": 0.06,
            "demand_mult": 0.95,
            "icon": "💨",
            "severity": 2
        },
        "Rainy": {
            "speed_factor": 0.65,
            "delay_add": 0.18,
            "demand_mult": 1.30,
            "icon": "🌧️",
            "severity": 4
        },
        "Stormy": {
            "speed_factor": 0.40,
            "delay_add": 0.30,
            "demand_mult": 1.40,
            "icon": "⛈️",
            "severity": 5
        },
        "Fog": {
            "speed_factor": 0.55,
            "delay_add": 0.15,
            "demand_mult": 0.90,
            "icon": "🌫️",
            "severity": 3
        }
    }

    @classmethod
    def get_impact(cls, weather):
        """Get full impact data for a weather condition."""
        return cls.CONDITIONS.get(weather, cls.CONDITIONS["Sunny"])

    @classmethod
    def get_speed_factor(cls, weather):
        """How much weather slows down riders (1.0 = no effect)."""
        return cls.CONDITIONS.get(weather, {}).get("speed_factor", 1.0)

    @classmethod
    def get_delay_addition(cls, weather):
        """Additional delay probability due to weather."""
        return cls.CONDITIONS.get(weather, {}).get("delay_add", 0.0)

    @classmethod
    def get_demand_multiplier(cls, weather):
        """How weather affects order demand."""
        return cls.CONDITIONS.get(weather, {}).get("demand_mult", 1.0)

    @classmethod
    def simulate_weather_at_hour(cls, hour, seed=None):
        """
        Simulate a realistic weather condition for a given hour.
        Rain is more likely in the afternoon (2-6pm in Bangalore).
        """
        if seed is not None:
            rng = random.Random(seed + hour)
        else:
            rng = random.Random()

        # Bangalore afternoon rain probability
        rain_prob = 0.05
        if 14 <= hour <= 18:
            rain_prob = 0.25
        elif 19 <= hour <= 21:
            rain_prob = 0.15

        r = rng.random()
        if r < rain_prob * 0.3:
            return "Stormy"
        elif r < rain_prob:
            return "Rainy"
        elif r < rain_prob + 0.1:
            return "Cloudy"
        elif r < rain_prob + 0.15:
            return "Windy"
        elif hour < 7:
            return "Fog" if rng.random() < 0.2 else "Sunny"
        else:
            return "Sunny"


# ═══════════════════════════════════════════════════════════════
#  TRAFFIC MODEL — Zone-aware traffic levels
# ═══════════════════════════════════════════════════════════════

class TrafficModel:
    """
    Models traffic density by time-of-day and zone type.

    Tech hubs: heavy morning (9-10am) and evening (5-7pm) commute traffic
    Commercial: consistent daytime traffic
    Residential: moderate, inverse of commercial
    """

    # Traffic level by zone type and hour bracket
    # Format: {zone_type: {hour_range: traffic_level}}
    TRAFFIC_PATTERNS = {
        "premium": {
            "default": "Medium",
            "peaks": [(8, 10, "High"), (12, 14, "High"), (17, 20, "Jam"), (21, 23, "Medium")]
        },
        "tech_hub": {
            "default": "Low",
            "peaks": [(8, 10, "Jam"), (12, 14, "Medium"), (17, 19, "Jam"), (19, 21, "High")]
        },
        "commercial": {
            "default": "Medium",
            "peaks": [(9, 11, "High"), (12, 14, "High"), (16, 19, "Jam")]
        },
        "residential": {
            "default": "Low",
            "peaks": [(8, 10, "Medium"), (12, 14, "Medium"), (18, 21, "High")]
        },
        "suburban": {
            "default": "Low",
            "peaks": [(8, 10, "Medium"), (17, 19, "Medium")]
        }
    }

    TRAFFIC_SPEED = {
        "Low": 1.0,
        "Medium": 0.72,
        "High": 0.48,
        "Jam": 0.28
    }

    @classmethod
    def get_traffic_level(cls, zone_type, hour):
        """Get traffic level string for a zone type at a given hour."""
        pattern = cls.TRAFFIC_PATTERNS.get(zone_type, cls.TRAFFIC_PATTERNS["residential"])
        for start, end, level in pattern.get("peaks", []):
            if start <= hour < end:
                return level
        return pattern["default"]

    @classmethod
    def get_speed_multiplier(cls, traffic_level):
        """Convert traffic level to a speed multiplier (1.0 = free flow)."""
        return cls.TRAFFIC_SPEED.get(traffic_level, 0.72)

    @classmethod
    def get_eta_addition_minutes(cls, traffic_level, distance_km):
        """Extra minutes added to ETA due to traffic."""
        speed_mult = cls.get_speed_multiplier(traffic_level)
        # At free flow ~25 km/h in city, so base time = dist/25*60
        base_time = distance_km / 25 * 60
        actual_time = base_time / max(0.1, speed_mult)
        return round(actual_time - base_time, 1)


# ═══════════════════════════════════════════════════════════════
#  COMBINED SIGNAL BLENDER
# ═══════════════════════════════════════════════════════════════

def get_combined_signals(hour, weather=None, traffic=None, zone_type="residential", seed=None):
    """
    Blend all external signals into a single impact assessment.

    Returns:
        dict with combined multipliers and impact summary
    """
    # Auto-generate weather if not provided
    if weather is None:
        weather = WeatherModel.simulate_weather_at_hour(hour, seed=seed)

    peak_info = PeakHourModel.get_peak_info(hour)
    weather_impact = WeatherModel.get_impact(weather)

    # Use user-specified traffic if provided, otherwise compute from zone/hour
    if traffic and traffic in TrafficModel.TRAFFIC_SPEED:
        traffic_level = traffic
    else:
        traffic_level = TrafficModel.get_traffic_level(zone_type, hour)
    traffic_speed = TrafficModel.get_speed_multiplier(traffic_level)

    # Combined speed factor (worst of weather + traffic)
    combined_speed = min(weather_impact["speed_factor"], traffic_speed)

    # Combined delay risk
    combined_delay_add = (
        weather_impact["delay_add"] +
        (1 - traffic_speed) * 0.3 +
        (PeakHourModel.get_demand_multiplier(hour) - 0.3) * 0.15
    )

    # Combined demand multiplier
    combined_demand = (
        PeakHourModel.get_demand_multiplier(hour) *
        weather_impact["demand_mult"]
    )

    return {
        "hour": hour,
        "weather": weather,
        "weather_icon": weather_impact["icon"],
        "weather_severity": weather_impact["severity"],
        "traffic_level": traffic_level,
        "traffic_speed": traffic_speed,
        "peak_info": peak_info,
        "demand_multiplier": round(combined_demand, 3),
        "speed_factor": round(combined_speed, 3),
        "delay_risk_add": round(min(0.5, combined_delay_add), 3),
        "is_peak": PeakHourModel.is_peak_hour(hour),
        "operational_stress": round(min(1.0, combined_delay_add + (1 - combined_speed) * 0.5), 3)
    }
