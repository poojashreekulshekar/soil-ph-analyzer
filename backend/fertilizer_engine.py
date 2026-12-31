"""
Fertilizer Recommendation Engine (PRIMARY FEATURE)
Recommends Top 3 fertilizers based on soil parameters and the fertilizer dataset.
Uses similarity-based matching against the Fertilizer_Prediction.csv dataset.
"""

import numpy as np
import pandas as pd
import logging
from .dataset_loader import get_loader

logger = logging.getLogger(__name__)


# --- Fertilizer Descriptions ---
FERTILIZER_INFO = {
    "Urea": {
        "composition": "46% Nitrogen",
        "use": "Best for nitrogen-deficient soils. Promotes leafy vegetative growth.",
        "application": "Apply 50-80 kg/ha at sowing or as top-dressing.",
    },
    "DAP": {
        "composition": "18% N, 46% P₂O₅",
        "use": "Ideal for phosphorus-deficient soils. Also supplies nitrogen. Best applied at sowing.",
        "application": "Apply 40-60 kg/ha at sowing in the seed row.",
    },
    "14-35-14": {
        "composition": "14% N, 35% P₂O₅, 14% K₂O",
        "use": "Balanced NPK fertilizer for soils needing all three nutrients. Good all-rounder.",
        "application": "Apply 50-70 kg/ha as basal dose.",
    },
    "28-28": {
        "composition": "28% N, 28% P₂O₅",
        "use": "High N+P fertilizer for intensive cropping. Promotes both root and shoot growth.",
        "application": "Apply 40-60 kg/ha at sowing.",
    },
    "17-17-17": {
        "composition": "17% N, 17% P₂O₅, 17% K₂O",
        "use": "Perfectly balanced NPK fertilizer. Ideal for general soil maintenance.",
        "application": "Apply 60-80 kg/ha as basal or split application.",
    },
    "20-20": {
        "composition": "20% N, 20% P₂O₅",
        "use": "Equal N and P. Good for early growth stages when both nutrients are needed.",
        "application": "Apply 50-70 kg/ha at sowing.",
    },
    "10-26-26": {
        "composition": "10% N, 26% P₂O₅, 26% K₂O",
        "use": "High P+K with some N. Excellent for root crops and fruiting plants.",
        "application": "Apply 50-70 kg/ha as basal dose.",
    },
}


def recommend_fertilizers(soil_ph: float, nitrogen: float, phosphorus: float,
                          potassium: float, soil_type: str = "",
                          crop_type: str = "", top_n: int = 3) -> list[dict]:
    """
    Recommend Top N fertilizers using similarity matching against the dataset.

    Algorithm:
    1. Compute Euclidean distance between input (N, P, K) and each dataset row.
    2. Weight matches by soil type and crop type similarity.
    3. Aggregate scores per fertilizer type.
    4. Return top N fertilizers ranked by score.

    Args:
        soil_ph: Soil pH value.
        nitrogen: Nitrogen value (kg/ha).
        phosphorus: Phosphorus value (kg/ha).
        potassium: Potassium value (kg/ha).
        soil_type: User-specified soil type (optional).
        crop_type: User-specified crop type (optional).
        top_n: Number of recommendations to return (default 3).

    Returns:
        List of dicts with rank, name, score, explanation.
    """
    loader = get_loader()
    df = loader.get_fertilizer_data()

    if df.empty:
        return _fallback_recommendations(nitrogen, phosphorus, potassium, top_n)

    # Identify columns (handle naming variations)
    n_col = _find_col(df, ["Nitrogen", "nitrogen", "N"])
    p_col = _find_col(df, ["Phosphorous", "phosphorous", "Phosphorus", "P"])
    k_col = _find_col(df, ["Potassium", "potassium", "K"])
    fert_col = _find_col(df, ["Fertilizer Name", "fertilizer"])
    soil_col = _find_col(df, ["Soil Type", "soil"])
    crop_col = _find_col(df, ["Crop Type", "crop"])

    if not all([n_col, p_col, k_col, fert_col]):
        logger.warning("Required columns not found in fertilizer dataset. Using fallback.")
        return _fallback_recommendations(nitrogen, phosphorus, potassium, top_n)

    # Calculate distance for each row
    input_vec = np.array([nitrogen, phosphorus, potassium], dtype=float)

    scores = []
    for _, row in df.iterrows():
        row_vec = np.array([row[n_col], row[p_col], row[k_col]], dtype=float)
        distance = np.linalg.norm(input_vec - row_vec)

        # Convert distance to similarity score (0-100, higher is better)
        # Max possible distance in NPK space ~ 500
        similarity = max(0, 100 - (distance / 500 * 100))

        # Bonus for matching soil type
        if soil_col and soil_type and str(row.get(soil_col, "")).lower() == soil_type.lower():
            similarity = min(100, similarity + 10)

        # Bonus for matching crop type
        if crop_col and crop_type and str(row.get(crop_col, "")).lower() == crop_type.lower():
            similarity = min(100, similarity + 10)

        scores.append({
            "fertilizer": row[fert_col],
            "similarity": round(similarity, 1),
        })

    # Aggregate: average similarity per fertilizer, count of matches
    score_df = pd.DataFrame(scores)
    agg = score_df.groupby("fertilizer").agg(
        avg_similarity=("similarity", "mean"),
        match_count=("similarity", "count"),
    ).reset_index()
    agg["final_score"] = agg["avg_similarity"] * (1 + agg["match_count"] * 0.05)
    agg = agg.sort_values("final_score", ascending=False)

    # Build recommendations
    recommendations = []
    for rank, (_, row) in enumerate(agg.head(top_n).iterrows(), 1):
        fert_name = row["fertilizer"]
        info = FERTILIZER_INFO.get(fert_name, {})
        explanation = _build_explanation(
            fert_name, info, nitrogen, phosphorus, potassium, soil_ph
        )
        recommendations.append({
            "rank": rank,
            "name": fert_name,
            "score": round(row["final_score"], 1),
            "similarity": round(row["avg_similarity"], 1),
            "composition": info.get("composition", "N/A"),
            "use": info.get("use", "Suitable fertilizer for the given soil conditions."),
            "application": info.get("application", "Follow standard application rates."),
            "explanation": explanation,
        })

    return recommendations


def _build_explanation(fert_name: str, info: dict, n: float, p: float,
                       k: float, ph: float) -> str:
    """Build a human-readable explanation for a fertilizer recommendation."""
    reasons = []
    if n < 20 and "N" in info.get("composition", ""):
        reasons.append(f"Nitrogen is low ({n} kg/ha) and {fert_name} supplies nitrogen")
    if p < 15 and ("P" in info.get("composition", "") or "P₂O₅" in info.get("composition", "")):
        reasons.append(f"Phosphorus is low ({p} kg/ha) and {fert_name} supplies phosphorus")
    if k < 25 and ("K" in info.get("composition", "") or "K₂O" in info.get("composition", "")):
        reasons.append(f"Potassium is low ({k} kg/ha) and {fert_name} supplies potassium")

    if not reasons:
        reasons.append(f"{fert_name} is a good match for the current soil NPK profile "
                       f"(N={n}, P={p}, K={k}) based on dataset similarity")

    if ph < 5.5:
        reasons.append("Note: Acidic soil — consider liming before fertilizer application")
    elif ph > 8.5:
        reasons.append("Note: Alkaline soil — consider gypsum/sulfur before fertilizer application")

    return "; ".join(reasons) + "."


def _fallback_recommendations(n: float, p: float, k: float, top_n: int) -> list[dict]:
    """Fallback recommendations when dataset is unavailable."""
    recs = []
    if n < 20:
        recs.append(("Urea", "Nitrogen deficiency detected. Urea (46% N) is the primary recommendation."))
    if p < 15:
        recs.append(("DAP", "Phosphorus deficiency detected. DAP supplies both P and N."))
    if k < 25:
        recs.append(("MOP", "Potassium deficiency detected. Muriate of Potash (60% K₂O) recommended."))

    if not recs:
        recs.append(("17-17-17", "Balanced NPK. All nutrients are adequate — use maintenance dose."))

    results = []
    for rank, (name, explanation) in enumerate(recs[:top_n], 1):
        info = FERTILIZER_INFO.get(name, {})
        results.append({
            "rank": rank,
            "name": name,
            "score": 0,
            "similarity": 0,
            "composition": info.get("composition", "N/A"),
            "use": info.get("use", ""),
            "application": info.get("application", ""),
            "explanation": explanation,
        })
    return results


def _find_col(df: pd.DataFrame, candidates: list) -> str | None:
    """Find a column matching any candidate name (case-insensitive)."""
    for c in candidates:
        for col in df.columns:
            if col.strip().lower() == c.lower():
                return col
    return None