from datetime import datetime


WATER_CATEGORIES = [
    "Rivers and Streams",
    "Lakes and Water Bodies",
    "Agricultural Infrastructure"
]


def analyze_water_resources(
    geographic_data,
    water_observations=None
):

    water_observations = water_observations or {}

    features = geographic_data.get("features", [])

    water_features = []

    for feature in features:

        category = feature.get("category")

        if category not in WATER_CATEGORIES:
            continue

        water_features.append({
            "name": feature.get("name", "Unnamed"),
            "category": category,
            "distance_metres": feature.get("distance_metres"),
            "distance_km": feature.get("distance_km"),
            "source": "OpenStreetMap",
            "verification": "Mapped, not field verified"
        })

    water_features.sort(
        key=lambda item: (
            item["distance_metres"]
            if item["distance_metres"] is not None
            else float("inf")
        )
    )

    # Manual observations
    water_available = water_observations.get(
        "water_available"
    )

    irrigation_available = water_observations.get(
        "irrigation_available"
    )

    water_source = water_observations.get(
        "water_source", "Not provided"
    )

    seasonal_availability = water_observations.get(
        "seasonal_availability", "Not assessed"
    )

    if water_available is True:
        water_status = "Water availability reported"
    elif water_available is False:
        water_status = "Water availability reported as unavailable"
    else:
        water_status = "Requires field verification"

    if irrigation_available is True:
        irrigation_status = "Irrigation reported as available"
    elif irrigation_available is False:
        irrigation_status = "Irrigation reported as unavailable"
    else:
        irrigation_status = "Requires field verification"

    return {

        "nearby_water_features": water_features,

        "total_mapped_water_features": len(water_features),

        "water_availability": water_status,

        "irrigation_availability": irrigation_status,

        "reported_water_source": water_source,

        "seasonal_availability": seasonal_availability,

        "irrigation_assessment": (
            "Preliminary assessment. Water quantity, "
            "quality, reliability and legal access "
            "require field verification."
        ),

        "data_source": "OpenStreetMap and manual observations",

        "assessment_date": datetime.now().strftime("%Y-%m-%d")
    }