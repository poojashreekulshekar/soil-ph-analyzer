"""
Analysis Orchestrator
Coordinates the full soil analysis pipeline.
"""

import json
import logging
from datetime import datetime

from .soil_analysis import classify_soil, get_ph_status, get_ph_recommendation
from .nutrient_assessment import assess_all
from .health_score import calculate_health_score
from .fertilizer_engine import recommend_fertilizers
from .crop_engine import recommend_crops
from . import database as db

logger = logging.getLogger(__name__)


def run_full_analysis(soil_ph: float, nitrogen: float, phosphorus: float,
                      potassium: float, location: str = "",
                      sample_date: str = "", soil_type: str = "",
                      previous_crop: str = "") -> dict:
    """
    Run the complete soil analysis pipeline.

    Workflow:
    1. Soil Classification
    2. Nutrient Assessment
    3. Health Score
    4. Fertilizer Recommendation (primary)
    5. Crop Suggestions (secondary)
    6. Store results in SQLite
    7. Return all results

    Args:
        soil_ph, nitrogen, phosphorus, potassium: Soil parameters.
        location, sample_date, soil_type, previous_crop: Optional metadata.

    Returns:
        Complete analysis result dictionary.
    """
    # --- Step 1: Soil Classification ---
    soil_class = classify_soil(soil_ph)
    ph_status = get_ph_status(soil_ph)
    ph_recommendation = get_ph_recommendation(soil_ph)

    # --- Step 2: Nutrient Assessment ---
    nutrient_result = assess_all(nitrogen, phosphorus, potassium)

    # --- Step 3: Health Score ---
    health_result = calculate_health_score(soil_ph, nitrogen, phosphorus, potassium)

    # --- Step 4: Fertilizer Recommendations (PRIMARY) ---
    fertilizer_recs = recommend_fertilizers(
        soil_ph, nitrogen, phosphorus, potassium,
        soil_type=soil_type, crop_type=previous_crop, top_n=3
    )

    # --- Step 5: Crop Suggestions (SECONDARY) ---
    crop_suggestions = recommend_crops(
        soil_ph, nitrogen, phosphorus, potassium, top_n=5
    )

    # --- Step 6: Build Advisory Summary ---
    advisory = _build_advisory(
        soil_class, nutrient_result, health_result,
        fertilizer_recs, crop_suggestions, ph_recommendation
    )

    # --- Step 7: Compose full result ---
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = {
        "timestamp": timestamp,
        "soil_ph": soil_ph,
        "nitrogen": nitrogen,
        "phosphorus": phosphorus,
        "potassium": potassium,
        "location": location,
        "sample_date": sample_date,
        "soil_type": soil_type,
        "previous_crop": previous_crop,
        "soil_classification": soil_class["classification"],
        "soil_classification_detail": soil_class["detail"],
        "ph_status": ph_status,
        "ph_recommendation": ph_recommendation,
        "nutrient_assessment": nutrient_result,
        "health_score": health_result["score"],
        "health_category": health_result["category"],
        "health_components": health_result["components"],
        "fertilizer_recommendations": fertilizer_recs,
        "crop_suggestions": crop_suggestions,
        "advisory_summary": advisory,
    }

    # --- Step 8: Store in database ---
    try:
        record_id = db.insert_analysis(result)
        result["record_id"] = record_id
        logger.info("Analysis stored with record ID %d", record_id)
    except Exception as e:
        logger.error("Failed to store analysis in database: %s", e)
        result["record_id"] = None

    return result


def _build_advisory(soil_class: dict, nutrients: dict, health: dict,
                    fertilizers: list, crops: list, ph_rec: str) -> str:
    """Build a final advisory summary paragraph."""
    lines = []

    # Classification
    lines.append(
        f"Your soil is classified as **{soil_class['classification']}** "
        f"(pH {soil_class['ph_value']})."
    )

    # pH recommendation
    if ph_rec:
        lines.append(ph_rec)

    # Nutrient issues
    issues = nutrients.get("issues", [])
    if issues:
        lines.append(f"Nutrient concerns: {'; '.join(issues)}.")
    else:
        lines.append("All NPK nutrients are within optimal ranges.")

    # Health
    lines.append(
        f"Soil Health Score: **{health['score']}/100** ({health['category']})."
    )

    # Top fertilizer
    if fertilizers:
        top = fertilizers[0]
        lines.append(
            f"Top recommended fertilizer: **{top['name']}** ({top['composition']})."
        )
    if len(fertilizers) > 1:
        others = ", ".join(f["name"] for f in fertilizers[1:])
        lines.append(f"Alternatives: {others}.")

    # Top crop
    if crops:
        top_crops = ", ".join(c["crop"] for c in crops[:3])
        lines.append(f"Suggested crops: {top_crops}.")

    return " ".join(lines)