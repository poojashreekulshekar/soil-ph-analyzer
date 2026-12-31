"""
Nutrient Assessment Module
Analyzes NPK values to detect deficiencies and excesses.
"""

import logging

logger = logging.getLogger(__name__)

# --- Optimal Ranges for NPK (kg/ha) ---
# Based on standard agricultural guidelines
NPK_RANGES = {
    "nitrogen": {
        "low": (0, 20),
        "optimal": (20, 80),
        "high": (80, 500),
        "unit": "kg/ha",
        "name": "Nitrogen (N)",
    },
    "phosphorus": {
        "low": (0, 15),
        "optimal": (15, 60),
        "high": (60, 200),
        "unit": "kg/ha",
        "name": "Phosphorus (P)",
    },
    "potassium": {
        "low": (0, 25),
        "optimal": (25, 80),
        "high": (80, 500),
        "unit": "kg/ha",
        "name": "Potassium (K)",
    },
}

# Fertilizer suggestions for each deficiency
DEFICIENCY_RECOMMENDATIONS = {
    "nitrogen_low": "Apply Urea (46% N) at 50-80 kg/ha or Ammonium Sulfate (21% N).",
    "nitrogen_high": "Reduce nitrogen application. Excess N can leach into water and delay crop maturity.",
    "phosphorus_low": "Apply DAP (18% N, 46% P₂O₅) at 40-60 kg/ha or Single Super Phosphate.",
    "phosphorus_high": "Reduce phosphate application. Excess P can cause environmental runoff.",
    "potassium_low": "Apply MOP (60% K₂O) at 30-50 kg/ha or Potash-based fertilizers.",
    "potassium_high": "Reduce potash application. Excess K can interfere with Ca and Mg uptake.",
}


def assess_nutrient(value: float, nutrient: str) -> dict:
    """
    Assess a single nutrient level.

    Returns dict with status, detail, and recommendation.
    """
    ranges = NPK_RANGES.get(nutrient)
    if not ranges:
        return {"status": "Unknown", "detail": "Nutrient not recognised.", "recommendation": ""}

    name = ranges["name"]
    low_min, low_max = ranges["low"]
    opt_min, opt_max = ranges["optimal"]
    high_min, high_max = ranges["high"]

    if value < low_max:
        status = "Low"
        detail = f"{name}: {value} {ranges['unit']} — Below optimal ({low_max}-{opt_max}). Deficiency detected."
        rec_key = f"{nutrient}_low"
        recommendation = DEFICIENCY_RECOMMENDATIONS.get(rec_key, "")
    elif value <= opt_max:
        status = "Optimal"
        detail = f"{name}: {value} {ranges['unit']} — Within optimal range ({opt_min}-{opt_max})."
        recommendation = "No supplementation needed."
    else:
        status = "High"
        detail = f"{name}: {value} {ranges['unit']} — Above optimal ({opt_min}-{opt_max}). Excess detected."
        rec_key = f"{nutrient}_high"
        recommendation = DEFICIENCY_RECOMMENDATIONS.get(rec_key, "")

    return {
        "nutrient": nutrient,
        "value": value,
        "status": status,
        "detail": detail,
        "recommendation": recommendation,
        "optimal_range": f"{opt_min}-{opt_max} {ranges['unit']}",
    }


def assess_all(nitrogen: float, phosphorus: float, potassium: float) -> dict:
    """
    Perform a full NPK assessment.

    Returns dict with individual assessments and overall summary.
    """
    n = assess_nutrient(nitrogen, "nitrogen")
    p = assess_nutrient(phosphorus, "phosphorus")
    k = assess_nutrient(potassium, "potassium")

    # Count issues
    issues = []
    if n["status"] == "Low":
        issues.append("Nitrogen deficiency")
    elif n["status"] == "High":
        issues.append("Nitrogen excess")
    if p["status"] == "Low":
        issues.append("Phosphorus deficiency")
    elif p["status"] == "High":
        issues.append("Phosphorus excess")
    if k["status"] == "Low":
        issues.append("Potassium deficiency")
    elif k["status"] == "High":
        issues.append("Potassium excess")

    if not issues:
        summary = "All nutrient levels are within optimal ranges. Soil is well-balanced."
    else:
        summary = f"Detected {len(issues)} issue(s): {'; '.join(issues)}."

    return {
        "nitrogen": n,
        "phosphorus": p,
        "potassium": k,
        "issues": issues,
        "summary": summary,
    }