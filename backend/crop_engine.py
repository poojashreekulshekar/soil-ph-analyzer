"""
Crop Suggestion Engine (SECONDARY FEATURE)
Recommends Top 3-5 crops based on soil parameters using the crop dataset.
"""

import numpy as np
import pandas as pd
import logging
from .dataset_loader import get_loader

logger = logging.getLogger(__name__)


def recommend_crops(soil_ph: float, nitrogen: float, phosphorus: float,
                    potassium: float, top_n: int = 5) -> list[dict]:
    """
    Recommend Top N crops using similarity matching against the crop dataset.

    Algorithm:
    1. Compute weighted Euclidean distance between input (N, P, K, pH)
       and each dataset row.
    2. Aggregate by crop label and take best average distance.
    3. Return top N crops ranked by suitability.

    Args:
        soil_ph: Soil pH value.
        nitrogen: Nitrogen value (kg/ha).
        phosphorus: Phosphorus value (kg/ha).
        potassium: Potassium value (kg/ha).
        top_n: Number of crop suggestions (3-5, default 5).

    Returns:
        List of dicts with rank, crop, suitability, and explanation.
    """
    top_n = max(3, min(5, top_n))  # Clamp to 3-5

    loader = get_loader()
    df = loader.get_crop_data()

    if df.empty:
        return _fallback_crop_suggestions(soil_ph, top_n)

    # Find columns
    n_col = _find_col(df, ["N", "nitrogen"])
    p_col = _find_col(df, ["P", "phosphorus"])
    k_col = _find_col(df, ["K", "potassium"])
    ph_col = _find_col(df, ["ph", "pH"])
    label_col = _find_col(df, ["label", "crop"])

    if not all([n_col, p_col, k_col, ph_col, label_col]):
        logger.warning("Required columns not found in crop dataset. Using fallback.")
        return _fallback_crop_suggestions(soil_ph, top_n)

    # Normalise input to match dataset scale
    # Crop dataset N ranges 0-140, P 5-145, K 5-205, pH 3.5-10
    input_vec = np.array([
        nitrogen,
        phosphorus,
        potassium,
        soil_ph,
    ], dtype=float)

    # Normalise each dimension to 0-1 for fair distance calculation
    norms = {
        n_col: (df[n_col].min(), df[n_col].max()),
        p_col: (df[p_col].min(), df[p_col].max()),
        k_col: (df[k_col].min(), df[k_col].max()),
        ph_col: (df[ph_col].min(), df[ph_col].max()),
    }

    def normalise(val, col):
        lo, hi = norms[col]
        return (val - lo) / (hi - lo) if hi > lo else 0.5

    input_norm = np.array([
        normalise(nitrogen, n_col),
        normalise(phosphorus, p_col),
        normalise(potassium, k_col),
        normalise(soil_ph, ph_col),
    ])

    distances = []
    for _, row in df.iterrows():
        row_norm = np.array([
            normalise(row[n_col], n_col),
            normalise(row[p_col], p_col),
            normalise(row[k_col], k_col),
            normalise(row[ph_col], ph_col),
        ])
        dist = np.linalg.norm(input_norm - row_norm)
        distances.append({
            "crop": row[label_col],
            "distance": dist,
        })

    dist_df = pd.DataFrame(distances)

    # Aggregate by crop: use mean distance and count
    agg = dist_df.groupby("crop").agg(
        avg_distance=("distance", "mean"),
        match_count=("distance", "count"),
    ).reset_index()

    # Convert distance to suitability score (0-100)
    max_dist = agg["avg_distance"].max()
    min_dist = agg["avg_distance"].min()
    if max_dist > min_dist:
        agg["suitability"] = round(100 - ((agg["avg_distance"] - min_dist) / (max_dist - min_dist)) * 60, 1)
    else:
        agg["suitability"] = 70.0

    agg = agg.sort_values("avg_distance", ascending=True)

    # Build results
    suggestions = []
    for rank, (_, row) in enumerate(agg.head(top_n).iterrows(), 1):
        crop_name = row["crop"].capitalize()
        suitability = row["suitability"]
        explanation = _build_crop_explanation(crop_name, soil_ph, nitrogen, phosphorus, potassium)

        suggestions.append({
            "rank": rank,
            "crop": crop_name,
            "suitability": suitability,
            "explanation": explanation,
        })

    return suggestions


def _build_crop_explanation(crop: str, ph: float, n: float, p: float, k: float) -> str:
    """Build a short explanation for a crop suggestion."""
    parts = [f"{crop} is suitable for the given soil conditions"]

    if 6.0 <= ph <= 7.5:
        parts.append("pH is in the optimal range")
    elif ph < 6.0:
        parts.append("tolerates acidic soil")
    else:
        parts.append("tolerates alkaline soil")

    if n >= 40:
        parts.append("sufficient nitrogen available")
    if p >= 30:
        parts.append("adequate phosphorus")
    if k >= 40:
        parts.append("good potassium levels")

    return ". ".join(parts) + "."


def _fallback_crop_suggestions(ph: float, top_n: int) -> list[dict]:
    """Fallback crop suggestions when dataset is unavailable."""
    ph_crops = {
        "acidic": [
            ("Rice", 85, "Thrives in slightly acidic, water-logged conditions."),
            ("Tea", 80, "Requires acidic soil for optimal growth."),
            ("Coffee", 75, "Prefers acidic, well-drained soil."),
            ("Potato", 70, "Tolerates moderately acidic soil."),
            ("Sweet Potato", 65, "Grows well in acidic to neutral soil."),
        ],
        "neutral": [
            ("Wheat", 90, "Optimal growth in neutral, well-drained soil."),
            ("Maize", 88, "Wide pH tolerance, prefers neutral soil."),
            ("Sugarcane", 85, "Prefers neutral to slightly alkaline soil."),
            ("Cotton", 80, "Grows well in neutral to slightly alkaline soil."),
            ("Soybean", 78, "Performs best in neutral soil with good drainage."),
        ],
        "alkaline": [
            ("Barley", 85, "Tolerates alkaline soil conditions well."),
            ("Sugarbeet", 80, "Prefers alkaline to neutral soil."),
            ("Alfalfa", 75, "Thrives in alkaline soil with good drainage."),
            ("Spinach", 70, "Tolerates alkaline conditions."),
            ("Asparagus", 65, "Prefers alkaline, well-drained soil."),
        ],
    }

    if ph < 6.0:
        key = "acidic"
    elif ph <= 7.5:
        key = "neutral"
    else:
        key = "alkaline"

    results = []
    for rank, (name, suit, expl) in enumerate(ph_crops[key][:top_n], 1):
        results.append({
            "rank": rank,
            "crop": name,
            "suitability": suit,
            "explanation": expl,
        })
    return results


def _find_col(df: pd.DataFrame, candidates: list) -> str | None:
    """Find a column matching any candidate name (case-insensitive)."""
    for c in candidates:
        for col in df.columns:
            if col.strip().lower() == c.lower():
                return col
    return None