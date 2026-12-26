from modules.database import get_survey_details
from modules.satellite_map import generate_satellite_map


def create_survey_satellite_map(survey_id):

    survey_data = get_survey_details(survey_id)

    if survey_data is None:
        raise ValueError("Survey not found.")

    points = survey_data["points"]

    return generate_satellite_map(
        points,
        output_file=f"maps/{survey_id}_satellite.html"
    )