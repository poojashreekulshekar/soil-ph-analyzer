"""
Soil Health Score Module
Calculates a comprehensive soil health score (0-100).
"""

import numpy as np
import logging

logger = logging.getLogger(__name__)


# --- Scoring Weights ---
WEIGHTS = {
    "ph": 0.30,
    "nitrogen": 0.25,
    "phosphorus": 0.25,
    "potassium": 0.20,
}

# --- Category Thresholds ---
HEALTH_CATEGORIES = [
    (80, "Excellent"),
    (60, "Good"),
    (40, "Moderate"),
    (0, "Poor"),
]


def _ph_score(ph: float) -> float:
    """
    Calculate pH contribution to health score (0-100).
    Optimal range is 6.5-7.5 (score ~100).
    Score drops as pH deviates from neutral.
    """
    ph = max(0.0, min(14.0, float(ph)))
    # Optimal centre is 7.0
    deviation = abs(ph - 7.0)
    # Score drops 12 points per unit of deviation
    score = max(0, 100 - (deviation * 12))
    return round(score, 1)


def _nutrient_score(value: float, optimal_min: float, optimal_max: float,
                    abs_min: float = 0, abs_max: float = 300) -> float:
    """
    Calculate nutrient contribution to health score (0-100).
    Full score within optimal range, drops outside.
    """
    if optimal_min <= value <= optimal_max:
        return 100.0
    elif value < optimal_min:
        # Percentage of optimal minimum reached
        pct = max(0, value / optimal_min) if optimal_min > 0 else 0
        return round(pct * 100, 1)
    else:
        # Above optimal — gradual penalty
        excess = value - optimal_max
        penalty = min(50, excess / (abs_max - optimal_max) * 50) if abs_max > optimal_max else 50
        return round(max(20, 100 - penalty), 1)


def calculate_health_score(ph: float, nitrogen: float,
                           phosphorus: float, potassium: float) -> dict:
    """
    Calculate the overall soil health score (0-100) with breakdown.

    Returns dict with total score, category, and component scores.
    """
    # Individual scores
    ph_s = _ph_score(ph)
    n_s = _nutrient_score(nitrogen, 20, 80, 0, 300)
    p_s = _nutrient_score(phosphorus, 15, 60, 0, 200)
    k_s = _nutrient_score(potassium, 25, 80, 0, 300)

    # Weighted total
    total = (
        ph_s * WEIGHTS["ph"]
        + n_s * WEIGHTS["nitrogen"]
        + p_s * WEIGHTS["phosphorus"]
        + k_s * WEIGHTS["potassium"]
    )
    total = round(total, 1)

    # Category
    category = "Poor"
    for threshold, label in HEALTH_CATEGORIES:
        if total >= threshold:
            category = label
            break

    return {
        "score": total,
        "category": category,
        "components": {
            "ph": {"score": ph_s, "weight": WEIGHTS["ph"], "contribution": round(ph_s * WEIGHTS["ph"], 1)},
            "nitrogen": {"score": n_s, "weight": WEIGHTS["nitrogen"], "contribution": round(n_s * WEIGHTS["nitrogen"], 1)},
            "phosphorus": {"score": p_s, "weight": WEIGHTS["phosphorus"], "contribution": round(p_s * WEIGHTS["phosphorus"], 1)},
            "potassium": {"score": k_s, "weight": WEIGHTS["potassium"], "contribution": round(k_s * WEIGHTS["potassium"], 1)},
        },
    }