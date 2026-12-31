"""
Soil Analysis Module
Classifies soil based on pH, NPK values.
"""

import logging

logger = logging.getLogger(__name__)


# --- pH Classification Ranges ---
PH_RANGES = {
    (0.0, 4.5): ("Very Acidic", "Highly acidic soil. Needs lime treatment. Only acid-loving plants survive."),
    (4.5, 5.5): ("Acidic", "Moderately acidic. Suitable for tea, coffee, potato, and tropical crops."),
    (5.5, 6.5): ("Moderately Acidic", "Slightly acidic. Good for rice, tobacco, sweet potato."),
    (6.5, 7.5): ("Neutral", "Optimal pH range. Suitable for most agricultural crops."),
    (7.5, 8.5): ("Alkaline", "Moderately alkaline. Suitable for barley, sugarbeet, alfalfa."),
    (8.5, 14.0): ("Very Alkaline", "Highly alkaline soil. Needs sulfur/gypsum treatment. Limited crop options."),
}


def classify_soil(ph: float) -> dict:
    """
    Classify soil based on pH value.

    Args:
        ph: Soil pH value (0-14).

    Returns:
        dict with 'classification', 'detail', 'ph_value'.
    """
    ph = max(0.0, min(14.0, float(ph)))

    for (low, high), (label, detail) in PH_RANGES.items():
        if low <= ph < high:
            return {
                "classification": label,
                "detail": detail,
                "ph_value": ph,
            }

    # Edge case: ph == 14.0
    return {
        "classification": "Very Alkaline",
        "detail": "Highly alkaline soil. Needs sulfur/gypsum treatment.",
        "ph_value": ph,
    }


def get_ph_status(ph: float) -> str:
    """Return a short status: Acidic, Neutral, or Alkaline."""
    if ph < 6.5:
        return "Acidic"
    elif ph <= 7.5:
        return "Neutral"
    else:
        return "Alkaline"


def get_ph_recommendation(ph: float) -> str:
    """Return a pH-specific treatment recommendation."""
    if ph < 4.5:
        return "Apply lime (CaCO₃) at 3-5 tons/ha to raise pH significantly."
    elif ph < 5.5:
        return "Apply lime (CaCO₃) at 1-3 tons/ha to raise pH."
    elif ph < 6.5:
        return "Consider light lime application or use acid-tolerant crop varieties."
    elif ph <= 7.5:
        return "pH is optimal. No pH correction needed."
    elif ph <= 8.5:
        return "Apply gypsum (CaSO₄) at 1-2 tons/ha or elemental sulfur to lower pH."
    else:
        return "Apply elemental sulfur at 2-4 tons/ha to lower pH significantly."