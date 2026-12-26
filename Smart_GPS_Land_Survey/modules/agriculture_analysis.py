import math


# Preliminary crop screening profiles.
# These are broad screening ranges, not official
# district-specific agronomic recommendations.

CROP_PROFILES = {

    "Rice": {
        "rainfall": (1000, 2500),
        "temperature": (20, 35),
        "ph": (5.5, 7.5),
        "soil": ["clay", "clay loam", "loam"],
        "max_slope": 3,
        "irrigation_required": True
    },

    "Sugarcane": {
        "rainfall": (1000, 2500),
        "temperature": (20, 35),
        "ph": (6.0, 8.0),
        "soil": ["loam", "clay loam", "black soil"],
        "max_slope": 5,
        "irrigation_required": True
    },

    "Soybean": {
        "rainfall": (600, 1200),
        "temperature": (20, 32),
        "ph": (6.0, 7.5),
        "soil": ["loam", "clay loam", "black soil"],
        "max_slope": 5,
        "irrigation_required": False
    },

    "Cotton": {
        "rainfall": (500, 1200),
        "temperature": (21, 35),
        "ph": (5.5, 8.0),
        "soil": ["black soil", "loam", "clay loam"],
        "max_slope": 5,
        "irrigation_required": False
    },

    "Maize": {
        "rainfall": (500, 1200),
        "temperature": (18, 32),
        "ph": (5.5, 7.5),
        "soil": ["loam", "sandy loam", "clay loam"],
        "max_slope": 5,
        "irrigation_required": False
    },

    "Jowar": {
        "rainfall": (400, 1000),
        "temperature": (25, 35),
        "ph": (5.5, 8.5),
        "soil": ["black soil", "loam", "sandy loam"],
        "max_slope": 8,
        "irrigation_required": False
    },

    "Bajra": {
        "rainfall": (300, 700),
        "temperature": (25, 35),
        "ph": (5.5, 8.5),
        "soil": ["sandy loam", "loam"],
        "max_slope": 8,
        "irrigation_required": False
    },

    "Wheat": {
        "rainfall": (400, 900),
        "temperature": (10, 25),
        "ph": (6.0, 7.5),
        "soil": ["loam", "clay loam", "black soil"],
        "max_slope": 5,
        "irrigation_required": True
    },

    "Tur (Pigeon Pea)": {
        "rainfall": (600, 1200),
        "temperature": (20, 35),
        "ph": (6.0, 8.0),
        "soil": ["loam", "black soil", "sandy loam"],
        "max_slope": 8,
        "irrigation_required": False
    },

    "Chickpea": {
        "rainfall": (400, 800),
        "temperature": (15, 30),
        "ph": (6.0, 8.0),
        "soil": ["loam", "black soil", "sandy loam"],
        "max_slope": 5,
        "irrigation_required": False
    },

    "Groundnut": {
        "rainfall": (500, 1000),
        "temperature": (20, 30),
        "ph": (5.5, 7.5),
        "soil": ["sandy loam", "loam"],
        "max_slope": 5,
        "irrigation_required": False
    }
}


def validate_number(value, field):

    if value is None:
        raise ValueError(f"{field} is required.")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"Invalid {field}.")

    return value


def validate_bool(value, field):
    """Parse boolean values safely, including Yes/No strings."""
    if isinstance(value, bool):
        return value
    if value is None:
        raise ValueError(f"{field} is required.")
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    normalized = str(value).strip().lower()
    if normalized in {"yes", "true", "1", "available", "present"}:
        return True
    if normalized in {"no", "false", "0", "unavailable", "absent"}:
        return False
    raise ValueError(f"{field} must be Yes/No or True/False.")


def assess_agricultural_suitability(
    climate,
    terrain,
    soil,
    water
):

    rainfall = validate_number(
        climate["average_annual_rainfall_mm"],
        "Annual rainfall"
    )

    temperature = validate_number(
        climate["average_temperature_c"],
        "Average temperature"
    )

    slope = validate_number(
        terrain["average_slope_degrees"],
        "Average slope"
    )

    soil_type = str(
        soil["soil_type"]
    ).strip().lower()

    ph = validate_number(
        soil["ph"],
        "Soil pH"
    )

    drainage = str(
        soil["drainage"]
    ).strip().lower()

    irrigation = validate_bool(
        soil["irrigation_available"], "Irrigation availability"
    )

    water_available = validate_bool(
        water["water_available"], "Water availability"
    )

    if not 0 <= ph <= 14:
        raise ValueError("Soil pH must be between 0 and 14.")

    if not 0 <= slope <= 90:
        raise ValueError("Invalid slope.")

    score = 0
    observations = []
    missing_information = []

    # Climate assessment: 40 points
    if rainfall >= 400:
        score += 20
        observations.append("Rainfall is available for agricultural screening.")
    else:
        observations.append("Low annual rainfall requires careful water planning.")

    if 15 <= temperature <= 35:
        score += 20
        observations.append("Average temperature is within a broad crop-growing range.")
    else:
        observations.append("Temperature conditions may restrict crop choices.")

    # Terrain assessment: 25 points
    if slope <= 3:
        score += 25
        observations.append("Relatively gentle terrain.")
    elif slope <= 8:
        score += 18
        observations.append("Moderate slope; erosion control may be necessary.")
    elif slope <= 15:
        score += 8
        observations.append("Steeper terrain; conservation measures are important.")
    else:
        observations.append("Steep terrain requires specialist assessment.")

    # Soil assessment: 25 points
    if soil_type:
        score += 10
    else:
        missing_information.append("Soil type")

    if 5.5 <= ph <= 8.0:
        score += 10
        observations.append("Soil pH is within a broad range suitable for several crops.")
    else:
        observations.append("Soil pH may require crop-specific management.")

    if drainage in ["good", "moderate"]:
        score += 5
    else:
        observations.append("Drainage needs attention.")

    # Water assessment: 10 points
    if water_available:
        score += 5

    if irrigation:
        score += 5
        observations.append("Irrigation facility is reported as available.")
    else:
        observations.append("Rainfed agricultural planning may be necessary.")

    if score >= 80:
        classification = "High Preliminary Suitability"
    elif score >= 60:
        classification = "Moderate Preliminary Suitability"
    elif score >= 40:
        classification = "Limited Preliminary Suitability"
    else:
        classification = "Low Preliminary Suitability"

    return {
        "suitability_score": score,
        "classification": classification,
        "observations": observations,
        "missing_information": missing_information,
        "assessment_type": "Preliminary rule-based assessment"
    }


def recommend_crops(
    climate,
    terrain,
    soil,
    water
):

    rainfall = validate_number(
        climate["average_annual_rainfall_mm"],
        "Annual rainfall"
    )

    temperature = validate_number(
        climate["average_temperature_c"],
        "Average temperature"
    )

    slope = validate_number(
        terrain["average_slope_degrees"],
        "Average slope"
    )

    soil_type = str(
        soil["soil_type"]
    ).strip().lower()

    ph = validate_number(
        soil["ph"],
        "Soil pH"
    )

    irrigation = validate_bool(
        soil["irrigation_available"], "Irrigation availability"
    )

    water_available = validate_bool(
        water["water_available"], "Water availability"
    )

    recommendations = []

    for crop, profile in CROP_PROFILES.items():

        score = 0
        reasons = []
        concerns = []
        score_breakdown = {
            "rainfall": 0, "temperature": 0, "soil_type": 0,
            "soil_ph": 0, "terrain": 0, "water": 0,
        }

        # Rainfall compatibility
        low, high = profile["rainfall"]

        if low <= rainfall <= high:
            score += 30
            score_breakdown["rainfall"] = 30
            reasons.append("Rainfall within screening range.")
        else:
            concerns.append("Rainfall outside screening range.")

        # Temperature compatibility
        low, high = profile["temperature"]

        if low <= temperature <= high:
            score += 25
            score_breakdown["temperature"] = 25
            reasons.append("Temperature within screening range.")
        else:
            concerns.append("Temperature outside screening range.")

        # Soil compatibility
        if soil_type in profile["soil"]:
            score += 20
            score_breakdown["soil_type"] = 20
            reasons.append("Reported soil type matches crop profile.")
        else:
            concerns.append(
                f"Reported soil type ('{soil_type}') is not listed in this crop's screening profile."
            )

        # Soil pH
        low, high = profile["ph"]

        if low <= ph <= high:
            score += 10
            score_breakdown["soil_ph"] = 10
            reasons.append("Soil pH within screening range.")
        else:
            concerns.append("Soil pH outside screening range.")

        # Terrain
        if slope <= profile["max_slope"]:
            score += 10
            score_breakdown["terrain"] = 10
            reasons.append("Terrain slope within screening limit.")
        else:
            concerns.append("Terrain slope exceeds screening limit.")

        # Water requirement
        if profile["irrigation_required"]:

            if irrigation and water_available:
                score += 5
                score_breakdown["water"] = 5
                reasons.append("Reported irrigation and water availability.")
            else:
                concerns.append(
                    "Reliable irrigation and water availability required."
                )

        else:
            score += 5
            score_breakdown["water"] = 5

        if score >= 80:
            suitability = "Good Candidate"
        elif score >= 60:
            suitability = "Conditional Candidate"
        else:
            suitability = "Not Recommended by Current Screening"

        recommendations.append({
            "crop": crop,
            "score": score,
            "suitability": suitability,
            "reasons": reasons,
            "concerns": concerns,
            "score_breakdown": score_breakdown,
        })

    recommendations.sort(
        key=lambda item: (-item["score"], item["crop"].lower())
    )

    for rank, item in enumerate(recommendations, start=1):
        item["rank"] = rank

    return {
        "recommendations": recommendations,
        "method": "Rule-based preliminary crop screening",
        "data_source": "Entered soil, climate and terrain information",
        "score_note": (
            "Scores are screening indicators, not yield predictions. "
            "Equal scores can occur when crops receive the same points "
            "for the measured inputs."
        ),
        "input_summary": {
            "annual_rainfall_mm": rainfall,
            "average_temperature_c": temperature,
            "average_slope_degrees": slope,
            "reported_soil_type": soil_type,
            "reported_soil_ph": ph,
            "irrigation_available": irrigation,
            "water_available": water_available,
        },
    }