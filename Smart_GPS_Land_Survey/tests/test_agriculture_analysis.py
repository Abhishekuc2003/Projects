from modules.agriculture_analysis import (
    assess_agricultural_suitability,
    recommend_crops
)


# Synthetic inputs for software-function testing only.
# Not actual agricultural survey information.

climate = {
    "average_annual_rainfall_mm": 800,
    "average_temperature_c": 26
}

terrain = {
    "average_slope_degrees": 3
}

soil = {
    "soil_type": "black soil",
    "ph": 7.0,
    "drainage": "moderate",
    "irrigation_available": True
}

water = {
    "water_available": True
}


suitability = assess_agricultural_suitability(
    climate,
    terrain,
    soil,
    water
)

crops = recommend_crops(
    climate,
    terrain,
    soil,
    water
)

print("\nAGRICULTURAL SUITABILITY TEST")

print("Score:", suitability["suitability_score"])
print("Classification:", suitability["classification"])

print("\nCROP SCREENING TEST")

for crop in crops["recommendations"]:

    print(
        crop["crop"],
        "|",
        crop["score"],
        "|",
        crop["suitability"]
    )

print("\nFUNCTIONAL TEST COMPLETED")
