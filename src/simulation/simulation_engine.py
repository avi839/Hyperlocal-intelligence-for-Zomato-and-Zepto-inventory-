"""
REAL-TIME DELIVERY SIMULATION ENGINE
======================================
Simulates live delivery operations across Bangalore zones:
  - Order generation based on demand curves and zone capacity
  - Rider spawning and movement along paths (lat/lng interpolation)
  - Dynamic ETA updates as conditions change
  - Traffic/weather-aware speed calculation

The simulation is deterministic with a seed for reproducible results.
Each tick represents a configurable number of simulation minutes.
"""

import time
import math
import random
import threading
from collections import defaultdict

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.geo.geo_zones import (
    ZONES, get_all_zones, generate_random_point_in_zone,
    haversine_km, get_demand_multiplier
)
from src.signals.signals import (
    PeakHourModel, WeatherModel, TrafficModel, get_combined_signals
)


# ═══════════════════════════════════════════════════════════════
#  ORDER MODEL
# ═══════════════════════════════════════════════════════════════

class Order:
    """Represents a single delivery order."""

    _counter = 0

    def __init__(self, zone_id, pickup_lat, pickup_lng,
                 dropoff_lat, dropoff_lng, sim_time):
        Order._counter += 1
        self.id = f"ORD-{Order._counter:05d}"
        self.zone_id = zone_id
        self.pickup = [pickup_lat, pickup_lng]
        self.dropoff = [dropoff_lat, dropoff_lng]
        self.distance_km = haversine_km(pickup_lat, pickup_lng,
                                         dropoff_lat, dropoff_lng)
        self.created_at = sim_time
        self.assigned_rider = None
        self.status = "pending"      # pending → picked_up → delivered
        self.estimated_eta = 0
        self.actual_time = 0

    def to_dict(self):
        return {
            "id": self.id,
            "zone_id": self.zone_id,
            "pickup": self.pickup,
            "dropoff": self.dropoff,
            "distance_km": round(self.distance_km, 2),
            "status": self.status,
            "rider": self.assigned_rider,
            "eta": round(self.estimated_eta, 1),
            "created_at": round(self.created_at, 1)
        }


# ═══════════════════════════════════════════════════════════════
#  RIDER MODEL
# ═══════════════════════════════════════════════════════════════

class Rider:
    """Represents a delivery rider with position and load tracking."""

    _counter = 0
    NAMES = [
        "Arjun", "Ravi", "Suresh", "Kiran", "Vikram", "Deepak", "Rajesh",
        "Manoj", "Anil", "Sanjay", "Pradeep", "Ramesh", "Ganesh", "Venkat",
        "Krishna", "Srinivas", "Prasad", "Mahesh", "Naveen", "Harish",
        "Akash", "Rohit", "Sachin", "Amit", "Nitin", "Varun", "Rahul",
        "Vivek", "Ashok", "Mohan", "Sunil", "Satish", "Girish", "Dinesh",
        "Pavan", "Chetan", "Arun", "Uday", "Anand", "Vinod"
    ]

    def __init__(self, zone_id, lat, lng):
        Rider._counter += 1
        self.id = f"RDR-{Rider._counter:04d}"
        self.name = random.choice(Rider.NAMES)
        self.zone_id = zone_id
        self.lat = lat
        self.lng = lng
        self.target_lat = lat
        self.target_lng = lng
        self.speed_kmh = 22.0       # base speed in km/h
        self.current_orders = []     # list of Order objects
        self.max_orders = 3
        self.total_delivered = 0
        self.rating = round(random.uniform(3.8, 4.9), 1)
        self.status = "idle"         # idle → en_route → delivering

    @property
    def load(self):
        return len(self.current_orders)

    @property
    def is_available(self):
        return self.load < self.max_orders

    def assign_order(self, order):
        """Assign an order to this rider."""
        self.current_orders.append(order)
        order.assigned_rider = self.id
        order.status = "picked_up"
        self.status = "delivering"
        # Set target to order's dropoff
        self.target_lat = order.dropoff[0]
        self.target_lng = order.dropoff[1]

    def move_toward_target(self, dt_hours, speed_factor=1.0):
        """
        Move the rider toward their target position.
        dt_hours: time elapsed in hours
        speed_factor: multiplier from traffic/weather (0-1)
        """
        if not self.current_orders and self.status == "idle":
            # Idle riders drift slightly (random patrol)
            self.lat += random.uniform(-0.0003, 0.0003)
            self.lng += random.uniform(-0.0003, 0.0003)
            return []

        effective_speed = self.speed_kmh * speed_factor
        # Overload penalty: each extra order beyond 1 reduces speed by 12%
        overload_mult = max(0.5, 1.0 - (self.load - 1) * 0.12)
        effective_speed *= overload_mult

        dist_can_travel = effective_speed * dt_hours  # km

        delivered = []
        for order in list(self.current_orders):
            target = order.dropoff
            dist_to_target = haversine_km(self.lat, self.lng,
                                           target[0], target[1])

            if dist_to_target <= dist_can_travel * 0.8:
                # Close enough — deliver
                self.lat = target[0]
                self.lng = target[1]
                order.status = "delivered"
                order.actual_time = round(order.estimated_eta + random.uniform(-2, 5), 1)
                self.total_delivered += 1
                delivered.append(order)
            else:
                # Move toward target (linear interpolation)
                fraction = min(1.0, dist_can_travel / max(0.01, dist_to_target))
                self.lat += (target[0] - self.lat) * fraction
                self.lng += (target[1] - self.lng) * fraction
                break  # handle one order at a time

        for order in delivered:
            self.current_orders.remove(order)

        if not self.current_orders:
            self.status = "idle"

        return delivered

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "zone_id": self.zone_id,
            "lat": round(self.lat, 6),
            "lng": round(self.lng, 6),
            "load": self.load,
            "max_orders": self.max_orders,
            "status": self.status,
            "rating": self.rating,
            "total_delivered": self.total_delivered,
            "orders": [o.id for o in self.current_orders]
        }


# ═══════════════════════════════════════════════════════════════
#  SIMULATION ENGINE
# ═══════════════════════════════════════════════════════════════

class SimulationEngine:
    """
    Main simulation controller. Manages the simulation loop,
    order generation, rider assignment, and state broadcasting.
    """

    def __init__(self, seed=42):
        self.seed = seed
        self.rng = random.Random(seed)
        Order._counter = 0
        Rider._counter = 0

        # Simulation state
        self.sim_time = 8.0          # start at 8:00 AM
        self.tick_minutes = 5        # each tick = 5 sim minutes
        self.speed_mult = 1.0        # real-time speed multiplier
        self.running = False
        self.paused = False

        # Scenario parameters (can be modified)
        self.weather = "Sunny"
        self.traffic_override = None   # None = auto from TrafficModel
        self.surge_multiplier = 1.0
        self.rider_availability = 1.0

        # Entities
        self.riders = {}    # id → Rider
        self.orders = {}    # id → Order
        self.active_orders = []
        self.delivered_orders = []

        # Metrics
        self.metrics_history = []
        self.zone_metrics = {}

        # SSE subscribers
        self.subscribers = []

        # Thread
        self._thread = None

        # Initialize riders in each zone
        self._spawn_initial_riders()

    def _spawn_initial_riders(self):
        """Place initial riders across all zones."""
        for zone_id, zone in ZONES.items():
            n_riders = int(zone["base_riders"] * self.rider_availability)
            for _ in range(n_riders):
                pos = generate_random_point_in_zone(zone_id)
                if pos:
                    rider = Rider(zone_id, pos[0], pos[1])
                    self.riders[rider.id] = rider

    def _generate_orders(self):
        """Generate new orders based on current demand across zones."""
        new_orders = []
        hour = self.sim_time % 24
        demand_mult = PeakHourModel.get_demand_multiplier(hour)
        weather_demand = WeatherModel.get_demand_multiplier(self.weather)

        for zone_id, zone in ZONES.items():
            # Expected orders per tick (5 min)
            expected = (zone["base_demand"] * demand_mult * weather_demand
                        * self.surge_multiplier) / 12  # per 5 min

            # Poisson draw
            n_orders = self.rng.randint(0, max(0, int(expected * 2)))
            if self.rng.random() < (expected % 1):
                n_orders = max(n_orders, 1) if expected > 0.5 else n_orders

            n_orders = min(n_orders, 8)  # cap per tick per zone

            for _ in range(n_orders):
                pickup = generate_random_point_in_zone(zone_id)
                # Dropoff can be in same zone or adjacent
                dropoff = generate_random_point_in_zone(zone_id)
                if pickup and dropoff:
                    order = Order(zone_id, pickup[0], pickup[1],
                                  dropoff[0], dropoff[1], self.sim_time)
                    # Estimate ETA
                    speed_factor = self._get_zone_speed(zone_id)
                    base_eta = 10 + order.distance_km * 2.5 / max(0.2, speed_factor)
                    order.estimated_eta = round(base_eta + self.rng.uniform(-3, 5), 1)
                    self.orders[order.id] = order
                    self.active_orders.append(order)
                    new_orders.append(order)

        return new_orders

    def _get_zone_speed(self, zone_id):
        """Get combined speed factor for a zone."""
        zone = ZONES.get(zone_id, {})
        zone_type = zone.get("zone_type", "residential")
        hour = int(self.sim_time % 24)

        if self.traffic_override:
            traffic = self.traffic_override
        else:
            traffic = TrafficModel.get_traffic_level(zone_type, hour)

        traffic_speed = TrafficModel.get_speed_multiplier(traffic)
        weather_speed = WeatherModel.get_speed_factor(self.weather)
        return min(traffic_speed, weather_speed)

    def _assign_orders(self):
        """Assign pending orders to nearest available riders."""
        pending = [o for o in self.active_orders if o.status == "pending"]

        for order in pending:
            # Find nearest available rider
            best_rider = None
            best_dist = float('inf')

            for rider in self.riders.values():
                if not rider.is_available:
                    continue
                dist = haversine_km(rider.lat, rider.lng,
                                    order.pickup[0], order.pickup[1])
                # Prefer riders in same zone
                if rider.zone_id == order.zone_id:
                    dist *= 0.7
                if dist < best_dist:
                    best_dist = dist
                    best_rider = rider

            if best_rider:
                best_rider.assign_order(order)

    def _move_riders(self):
        """Move all riders toward their targets."""
        dt_hours = self.tick_minutes / 60.0
        all_delivered = []

        for rider in self.riders.values():
            speed_factor = self._get_zone_speed(rider.zone_id)
            delivered = rider.move_toward_target(dt_hours, speed_factor)
            all_delivered.extend(delivered)

        # Move delivered orders from active to delivered
        for order in all_delivered:
            if order in self.active_orders:
                self.active_orders.remove(order)
            self.delivered_orders.append(order)

        return all_delivered

    def _compute_metrics(self):
        """Compute current simulation metrics."""
        total_active = len(self.active_orders)
        total_delivered = len(self.delivered_orders)
        total_riders = len(self.riders)
        busy_riders = sum(1 for r in self.riders.values() if r.status != "idle")
        idle_riders = total_riders - busy_riders

        # Average ETA of active orders
        avg_eta = 0
        if self.active_orders:
            avg_eta = sum(o.estimated_eta for o in self.active_orders) / len(self.active_orders)

        # Delay rate (orders that exceeded estimated ETA)
        delayed = sum(1 for o in self.delivered_orders
                      if o.actual_time > o.estimated_eta * 1.2)
        delay_rate = delayed / max(1, total_delivered) * 100

        # Per-zone metrics
        zone_metrics = {}
        for zone_id in ZONES:
            zone_active = [o for o in self.active_orders if o.zone_id == zone_id]
            zone_delivered = [o for o in self.delivered_orders if o.zone_id == zone_id]
            zone_riders = [r for r in self.riders.values() if r.zone_id == zone_id]
            busy_zone = sum(1 for r in zone_riders if r.status != "idle")

            z_delay_rate = 0
            if zone_delivered:
                z_delayed = sum(1 for o in zone_delivered
                                if o.actual_time > o.estimated_eta * 1.2)
                z_delay_rate = z_delayed / len(zone_delivered) * 100

            z_avg_eta = 0
            if zone_active:
                z_avg_eta = sum(o.estimated_eta for o in zone_active) / len(zone_active)

            speed = self._get_zone_speed(zone_id)
            delay_prob = min(0.95, 0.08 + (1 - speed) * 0.35 +
                             max(0, len(zone_active) - len(zone_riders)) * 0.08)

            zone_metrics[zone_id] = {
                "active_orders": len(zone_active),
                "delivered": len(zone_delivered),
                "riders": len(zone_riders),
                "busy_riders": busy_zone,
                "avg_eta": round(z_avg_eta, 1),
                "delay_rate": round(z_delay_rate, 1),
                "delay_probability": round(delay_prob, 3),
                "speed_factor": round(speed, 2)
            }

        self.zone_metrics = zone_metrics

        hour = self.sim_time % 24
        signals = get_combined_signals(
            int(hour), self.weather,
            seed=self.seed
        )

        metrics = {
            "sim_time": round(self.sim_time, 2),
            "hour": round(hour, 1),
            "hour_display": f"{int(hour):02d}:{int((hour % 1) * 60):02d}",
            "total_orders": len(self.orders),
            "active_orders": total_active,
            "delivered_orders": total_delivered,
            "pending_orders": sum(1 for o in self.active_orders if o.status == "pending"),
            "total_riders": total_riders,
            "busy_riders": busy_riders,
            "idle_riders": idle_riders,
            "avg_eta": round(avg_eta, 1),
            "delay_rate": round(delay_rate, 1),
            "utilization": round(busy_riders / max(1, total_riders) * 100, 1),
            "weather": self.weather,
            "signals": signals,
            "zones": zone_metrics
        }

        self.metrics_history.append(metrics)
        return metrics

    def get_state(self):
        """Get full current state for API response."""
        metrics = self._compute_metrics()
        return {
            "running": self.running,
            "paused": self.paused,
            "metrics": metrics,
            "riders": [r.to_dict() for r in self.riders.values()],
            "active_orders": [o.to_dict() for o in self.active_orders[:50]],
            "recent_delivered": [o.to_dict() for o in self.delivered_orders[-20:]],
        }

    def tick(self):
        """Execute one simulation tick."""
        if not self.running or self.paused:
            return None

        # Advance simulation time
        self.sim_time += self.tick_minutes / 60.0

        # Generate new orders
        new_orders = self._generate_orders()

        # Assign pending orders to riders
        self._assign_orders()

        # Move riders
        delivered = self._move_riders()

        # Compute metrics
        metrics = self._compute_metrics()

        return {
            "metrics": metrics,
            "new_orders": [o.to_dict() for o in new_orders],
            "delivered": [o.to_dict() for o in delivered],
            "riders": [r.to_dict() for r in self.riders.values()],
            "active_orders": [o.to_dict() for o in self.active_orders[:50]],
        }

    def start(self, weather="Sunny", traffic=None,
              surge=1.0, rider_pct=1.0, start_hour=8.0):
        """Start the simulation with given parameters."""
        self.weather = weather
        self.traffic_override = traffic
        self.surge_multiplier = surge
        self.rider_availability = rider_pct
        self.sim_time = start_hour
        self.running = True
        self.paused = False

        # Reset state
        Order._counter = 0
        Rider._counter = 0
        self.orders = {}
        self.active_orders = []
        self.delivered_orders = []
        self.riders = {}
        self.metrics_history = []
        self.rng = random.Random(self.seed)
        self._spawn_initial_riders()

    def stop(self):
        """Stop the simulation."""
        self.running = False

    def pause(self):
        """Pause/unpause the simulation."""
        self.paused = not self.paused

    def update_params(self, weather=None, traffic=None, surge=None, rider_pct=None):
        """Update simulation parameters on the fly."""
        if weather is not None:
            self.weather = weather
        if traffic is not None:
            self.traffic_override = traffic if traffic != "Auto" else None
        if surge is not None:
            self.surge_multiplier = surge
        if rider_pct is not None:
            self.rider_availability = rider_pct


# ═══════════════════════════════════════════════════════════════
#  SINGLETON INSTANCE
# ═══════════════════════════════════════════════════════════════

# Global simulation instance used by the Flask app
simulation = SimulationEngine(seed=42)
