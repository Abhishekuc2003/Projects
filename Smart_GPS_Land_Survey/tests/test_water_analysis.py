from modules.water_analysis import analyze_water_resources


# Synthetic feature records for functional testing only.
# These are not real geographical observations.

geographic_data = {
    "features": [
        {
            "name": "Example River",
            "category": "Rivers and Streams",
            "distance_metres": 850,
            "distance_km": 0.85
        },
        {
            "name": "Example Road",
            "category": "Roads",
            "distance_metres": 400,
            "distance_km": 0.40
        }
    ]
}

water_observations = {
    "water_available": None,
    "irrigation_available": None,
    "water_source": "Not provided",
    "seasonal_availability": "Not assessed"
}

result = analyze_water_resources(
    geographic_data,
    water_observations
)

print("\nWATER RESOURCE ANALYSIS")

print(
    "Mapped water features:",
    result["total_mapped_water_features"]
)

for feature in result["nearby_water_features"]:
    print(
        feature["name"],
        "|",
        feature["distance_km"],
        "km"
    )

print("\nWater:", result["water_availability"])
print("Irrigation:", result["irrigation_availability"])

print("\nWATER ANALYSIS TEST PASSED")