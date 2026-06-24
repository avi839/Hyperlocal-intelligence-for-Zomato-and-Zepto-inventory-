"""
ADVANCED DECISION ENGINE v2
============================
Intelligent decision system that replaces the stub rule-based engine.

Components:
  1. Zone Risk Scorer — aggregates delay/demand/supply into risk scores
  2. Rider Rebalancer — heuristic optimization for rider redistribution
  3. Surge Pricing Engine — dynamic pricing based on supply/demand ratio
  4. Inventory Redistributor — cross-zone stock transfer recommendations
  5. Impact Estimator — quantifies "If X → delay reduces by Y%"

All recommendations include cost vs delay tradeoff analysis.
"""

import math
from collections import defaultdict

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.geo.geo_zones import ZONES, compute_all_zone_metrics
from src.signals.signals import PeakHourModel, WeatherModel, TrafficModel


# ═══════════════════════════════════════════════════════════════
#  ZONE RISK SCORER
# ═══════════════════════════════════════════════════════════════

def score_zone_risk(zone_metrics):
    """
    Compute a composite risk score (0-100) for a zone.

    Factors:
      - Delay probability (40% weight)
      - Supply/demand imbalance (30% weight)
      - Average ETA vs target (20% weight)
      - Speed factor degradation (10% weight)
    """
    delay_score = zone_metrics["delay_probability"] * 100 * 0.4

    # Supply/demand: ratio < 0.5 is bad
    sd_ratio = zone_metrics.get("supply_demand_ratio", 1.0)
    sd_score = max(0, (1 - sd_ratio) * 100) * 0.3

    # ETA: target is 25 min, penalty for exceeding
    eta = zone_metrics.get("avg_eta_min", 25)
    eta_score = max(0, min(100, (eta - 20) * 3)) * 0.2

    # Speed degradation
    speed = zone_metrics.get("speed_factor", 1.0)
    speed_score = (1 - speed) * 100 * 0.1

    total = round(min(100, delay_score + sd_score + eta_score + speed_score), 1)

    if total >= 70:
        level = "critical"
    elif total >= 50:
        level = "high"
    elif total >= 30:
        level = "medium"
    else:
        level = "low"

    return {
        "score": total,
        "level": level,
        "breakdown": {
            "delay_contrib": round(delay_score, 1),
            "supply_demand_contrib": round(sd_score, 1),
            "eta_contrib": round(eta_score, 1),
            "speed_contrib": round(speed_score, 1)
        }
    }


# ═══════════════════════════════════════════════════════════════
#  RIDER REBALANCER
# ═══════════════════════════════════════════════════════════════

def recommend_rider_rebalancing(zone_metrics_dict):
    """
    Analyze rider distribution and recommend transfers between zones.

    Strategy:
      - Identify over-supplied zones (low demand, many idle riders)
      - Identify under-supplied zones (high demand, few riders)
      - Recommend transfers with estimated delay reduction

    Returns:
        list of transfer recommendations
    """
    transfers = []

    # Compute supply/demand scores
    zone_scores = {}
    for zone_id, zm in zone_metrics_dict.items():
        demand = zm.get("demand_per_hour", 0)
        riders = zm.get("active_riders", 0)
        ratio = riders / max(1, demand) * 10  # normalized
        zone_scores[zone_id] = {
            "demand": demand,
            "riders": riders,
            "ratio": ratio,
            "delay_prob": zm.get("delay_probability", 0),
            "name": zm.get("zone_name", zone_id)
        }

    # Sort: most over-supplied first
    over_supplied = sorted(
        [(zid, zs) for zid, zs in zone_scores.items() if zs["ratio"] > 1.5],
        key=lambda x: -x[1]["ratio"]
    )

    # Sort: most under-supplied first
    under_supplied = sorted(
        [(zid, zs) for zid, zs in zone_scores.items() if zs["ratio"] < 0.8],
        key=lambda x: x[1]["ratio"]
    )

    for dest_id, dest in under_supplied:
        if not over_supplied:
            break

        src_id, src = over_supplied[0]

        # How many riders to transfer
        riders_needed = max(1, int((1.0 - dest["ratio"]) * dest["demand"] / 10))
        riders_available = max(0, src["riders"] - int(src["demand"] / 10 * 0.8))
        transfer_count = min(riders_needed, riders_available, 3)  # cap at 3

        if transfer_count > 0:
            # Estimate delay reduction
            # Each rider handles ~3 orders/hour, reducing delay for those orders
            orders_covered = transfer_count * 3
            delay_reduction = min(25, orders_covered / max(1, dest["demand"]) * 100 * 1.5)

            transfers.append({
                "action": "rider_transfer",
                "from_zone": src["name"],
                "from_zone_id": src_id,
                "to_zone": dest["name"],
                "to_zone_id": dest_id,
                "riders": transfer_count,
                "estimated_delay_reduction_pct": round(delay_reduction, 1),
                "estimated_eta_improvement_min": round(delay_reduction * 0.3, 1),
                "cost_inr": transfer_count * 50,  # ₹50 incentive per rider transfer
                "priority": "high" if dest["delay_prob"] > 0.5 else "medium",
                "reason": f"{dest['name']} has {dest['riders']} riders for {round(dest['demand'],0)} orders/hr (ratio: {round(dest['ratio'],2)})"
            })

            # Update source availability
            src["riders"] -= transfer_count
            src["ratio"] = src["riders"] / max(1, src["demand"]) * 10
            if src["ratio"] <= 1.5:
                over_supplied.pop(0)

    return transfers


# ═══════════════════════════════════════════════════════════════
#  SURGE PRICING ENGINE
# ═══════════════════════════════════════════════════════════════

def recommend_surge_pricing(zone_metrics_dict):
    """
    Determine which zones need surge pricing to balance supply/demand.

    Surge triggers when:
      - Supply/demand ratio < 0.6
      - Delay probability > 0.5
      - Demand is in top 30% across zones

    Returns:
        list of surge pricing recommendations
    """
    recommendations = []
    demands = [zm["demand_per_hour"] for zm in zone_metrics_dict.values()]
    demand_threshold = sorted(demands, reverse=True)[max(0, len(demands) // 3)]

    for zone_id, zm in zone_metrics_dict.items():
        ratio = zm.get("supply_demand_ratio", 1.0)
        delay_prob = zm.get("delay_probability", 0)
        demand = zm.get("demand_per_hour", 0)

        # Determine surge multiplier
        surge_mult = 1.0
        reason = ""

        if ratio < 0.4 and delay_prob > 0.6:
            surge_mult = 1.8
            reason = "Critical supply shortage + high delay risk"
        elif ratio < 0.6 and delay_prob > 0.4:
            surge_mult = 1.5
            reason = "Supply shortage, rising delays"
        elif ratio < 0.8 and demand >= demand_threshold:
            surge_mult = 1.2
            reason = "High demand zone approaching capacity"
        else:
            continue

        # Estimate impact
        # Surge reduces demand by ~15% per 0.5x multiplier and attracts ~10% more riders
        demand_reduction = (surge_mult - 1.0) * 30  # % demand drop
        rider_attraction = (surge_mult - 1.0) * 20  # % more riders
        delay_improvement = min(20, demand_reduction * 0.4 + rider_attraction * 0.3)
        revenue_increase = demand * (1 - demand_reduction / 100) * surge_mult * 85  # ₹85 avg

        recommendations.append({
            "action": "surge_pricing",
            "zone": zm.get("zone_name", zone_id),
            "zone_id": zone_id,
            "surge_multiplier": surge_mult,
            "estimated_demand_reduction_pct": round(demand_reduction, 1),
            "estimated_rider_attraction_pct": round(rider_attraction, 1),
            "estimated_delay_improvement_pct": round(delay_improvement, 1),
            "revenue_impact_inr": round(revenue_increase),
            "priority": "critical" if surge_mult >= 1.5 else "high",
            "reason": reason
        })

    return sorted(recommendations, key=lambda x: -x["surge_multiplier"])


# ═══════════════════════════════════════════════════════════════
#  INVENTORY REDISTRIBUTOR
# ═══════════════════════════════════════════════════════════════

def recommend_inventory_redistribution(zone_metrics_dict):
    """
    Recommend inventory transfers between zones based on demand patterns.

    High-demand zones with low restaurant density should receive
    pre-positioned inventory from lower-demand areas.
    """
    recommendations = []

    for zone_id, zm in zone_metrics_dict.items():
        zone_data = ZONES.get(zone_id, {})
        demand = zm.get("demand_per_hour", 0)
        density = zone_data.get("restaurant_density", 0.5)

        # High demand + low restaurant density = needs inventory
        if demand > 50 and density < 0.6:
            # Find a source zone with low demand and high density
            for src_id, src_zm in zone_metrics_dict.items():
                src_data = ZONES.get(src_id, {})
                src_demand = src_zm.get("demand_per_hour", 0)
                src_density = src_data.get("restaurant_density", 0.5)

                if src_demand < 30 and src_density > 0.7:
                    recommendations.append({
                        "action": "inventory_transfer",
                        "from_zone": src_zm.get("zone_name", src_id),
                        "from_zone_id": src_id,
                        "to_zone": zm.get("zone_name", zone_id),
                        "to_zone_id": zone_id,
                        "items": "top-20 SKUs by demand",
                        "estimated_oos_reduction_pct": round(min(30, (demand - 30) * 0.5), 1),
                        "cost_inr": 2000,
                        "priority": "medium",
                        "reason": f"{zm.get('zone_name', zone_id)} has high demand ({round(demand)}/ hr) but low restaurant density ({density})"
                    })
                    break

    return recommendations


# ═══════════════════════════════════════════════════════════════
#  MASTER DECISION FUNCTION
# ═══════════════════════════════════════════════════════════════

def get_all_decisions(hour=12, weather="Sunny", traffic="Medium",
                      surge_multiplier=1.0, rider_availability=1.0):
    """
    Run all decision engines and return unified recommendations.

    Returns:
        dict with zone_risks, rider_transfers, surge_pricing,
        inventory_transfers, and a summary
    """
    # Compute zone metrics
    zone_metrics = compute_all_zone_metrics(
        hour=hour, weather=weather, traffic=traffic,
        surge_multiplier=surge_multiplier,
        rider_availability_pct=rider_availability
    )

    # Zone risk scores
    zone_risks = {}
    high_risk_count = 0
    for zone_id, zm in zone_metrics.items():
        risk = score_zone_risk(zm)
        zone_risks[zone_id] = {
            "zone_name": zm["zone_name"],
            **risk
        }
        if risk["level"] in ("high", "critical"):
            high_risk_count += 1

    # Rider rebalancing
    rider_transfers = recommend_rider_rebalancing(zone_metrics)

    # Surge pricing
    surge_recs = recommend_surge_pricing(zone_metrics)

    # Inventory
    inventory_recs = recommend_inventory_redistribution(zone_metrics)

    # Total estimated impact
    total_delay_reduction = sum(t.get("estimated_delay_reduction_pct", 0) for t in rider_transfers)
    total_delay_reduction += sum(s.get("estimated_delay_improvement_pct", 0) for s in surge_recs)
    total_cost = (sum(t.get("cost_inr", 0) for t in rider_transfers) +
                  sum(i.get("cost_inr", 0) for i in inventory_recs))

    # Summary
    all_actions = []
    for t in rider_transfers:
        all_actions.append({
            "type": "rider_transfer",
            "icon": "🚴",
            "title": f"Transfer {t['riders']} riders: {t['from_zone']} → {t['to_zone']}",
            "impact": f"Delay reduces by ~{t['estimated_delay_reduction_pct']}%",
            "cost": f"₹{t['cost_inr']}",
            "priority": t["priority"]
        })
    for s in surge_recs:
        all_actions.append({
            "type": "surge_pricing",
            "icon": "💰",
            "title": f"Activate {s['surge_multiplier']}x surge in {s['zone']}",
            "impact": f"Delay improves by ~{s['estimated_delay_improvement_pct']}%, demand drops ~{s['estimated_demand_reduction_pct']}%",
            "cost": "Revenue positive",
            "priority": s["priority"]
        })
    for i in inventory_recs:
        all_actions.append({
            "type": "inventory_transfer",
            "icon": "📦",
            "title": f"Pre-position inventory: {i['from_zone']} → {i['to_zone']}",
            "impact": f"OOS reduces by ~{i['estimated_oos_reduction_pct']}%",
            "cost": f"₹{i['cost_inr']}",
            "priority": i["priority"]
        })

    # Sort by priority
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    all_actions.sort(key=lambda x: priority_order.get(x["priority"], 3))

    return {
        "zone_risks": zone_risks,
        "rider_transfers": rider_transfers,
        "surge_pricing": surge_recs,
        "inventory_transfers": inventory_recs,
        "actions": all_actions[:8],  # top 8 actions
        "summary": {
            "total_actions": len(all_actions),
            "high_risk_zones": high_risk_count,
            "total_zones": len(zone_metrics),
            "estimated_total_delay_reduction_pct": round(min(40, total_delay_reduction), 1),
            "estimated_total_cost_inr": total_cost,
            "overall_status": "critical" if high_risk_count >= 4 else
                              "warning" if high_risk_count >= 2 else "healthy"
        },
        "zone_metrics": {zid: {
            "zone_name": zm["zone_name"],
            "demand": zm["demand_per_hour"],
            "riders": zm["active_riders"],
            "delay_prob": zm["delay_probability"],
            "eta": zm["avg_eta_min"],
            "risk": zone_risks[zid]["score"],
            "risk_level": zone_risks[zid]["level"]
        } for zid, zm in zone_metrics.items()}
    }
