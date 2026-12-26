from pathlib import Path

from modules.database import get_survey_details
from modules.geographic_analysis import analyze_geographic_features
from modules.terrain_analysis import analyze_terrain
from modules.climate_analysis import analyze_climate
from modules.water_analysis import analyze_water_resources
from modules.agriculture_analysis import (
    assess_agricultural_suitability,
    recommend_crops,
)
from modules.satellite_export import generate_satellite_png
from modules.pdf_generator import generate_survey_pdf


def _run_optional(name, function, *args, **kwargs):
    """Run an external-data analysis without hiding its failure."""
    try:
        return function(*args, **kwargs), None
    except Exception as exc:
        return None, f"{name}: {type(exc).__name__}: {exc}"


def generate_complete_survey_report(
    survey_id,
    soil=None,
    water_observations=None,
    include_online_analysis=True,
):
    """
    Build a report from one saved SQLite survey.

    Online analysis failures are recorded and the PDF still clearly
    marks unavailable sections. No synthetic/sample coordinates are used.
    """
    survey_data = get_survey_details(survey_id)
    if not survey_data:
        raise ValueError(f"Survey not found in database: {survey_id}")

    points = survey_data["points"]
    if not 3 <= len(points) <= 10:
        raise ValueError("Saved survey must contain 3 to 10 points.")

    soil = soil or {}
    water_observations = water_observations or {}
    errors = []

    geographic = terrain = climate = water = agriculture = None
    satellite_image = None

    # Optional online sources. Each section is isolated so one API failure
    # does not prevent the remaining report sections from being produced.
    if include_online_analysis:
        geographic, error = _run_optional(
            "Geographic feature analysis",
            analyze_geographic_features,
            points,
        )
        if error:
            errors.append(error)

        terrain, error = _run_optional(
            "Terrain analysis",
            analyze_terrain,
            points,
            survey_id,
        )
        if error:
            errors.append(error)

        climate, error = _run_optional(
            "Historical climate analysis",
            analyze_climate,
            points,
        )
        if error:
            errors.append(error)

        satellite_image, error = _run_optional(
            "Satellite image export",
            generate_satellite_png,
            points,
            survey_id,
        )
        if error:
            errors.append(error)

    water_data = geographic if geographic is not None else {"features": []}

    water, error = _run_optional(
        "Water resource analysis",
        analyze_water_resources,
        water_data,
        water_observations=water_observations,
    )

    if error:
        errors.append(error)

    # Crop screening requires verified/manual soil inputs and successful
    # climate + terrain outputs. Never substitute made-up soil values.
    required_soil = ("soil_type", "ph", "drainage", "irrigation_available")
    if (
        climate is not None
        and terrain is not None
        and all(soil.get(key) not in (None, "") for key in required_soil)
    ):
        try:
            suitability = assess_agricultural_suitability(
                climate, terrain, soil, water_observations
            )
            crop_result = recommend_crops(
                climate, terrain, soil, water_observations
            )
            agriculture = {
                "suitability": suitability,
                "crops": crop_result,
            }
        except Exception as exc:
            errors.append(
                f"Agricultural screening: {type(exc).__name__}: {exc}"
            )

    # Include errors in the report's data limitations section by adding
    # an explicit status object to the available analysis dictionary.
    analysis_status = {
        "online_analysis_requested": include_online_analysis,
        "errors": errors,
        "soil_assessment_available": bool(soil),
        "crop_screening_available": agriculture is not None,
    }

    output_path = Path("reports") / f"{survey_id}_complete_report.pdf"
    pdf_path = generate_survey_pdf(
        survey_data=survey_data,
        output_file=output_path,
        climate=climate,
        terrain=terrain,
        geographic=geographic,
        water=water,
        agriculture=agriculture,
        soil=soil if soil else None,
        map_image=satellite_image,
    )

    return {
        "survey_id": survey_id,
        "pdf_path": pdf_path,
        "climate": climate,
        "terrain": terrain,
        "geographic": geographic,
        "water": water,
        "agriculture": agriculture,
        "satellite_image": satellite_image,
        "analysis_status": analysis_status,
    }
