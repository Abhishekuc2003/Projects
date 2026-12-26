from modules.database import (
    get_all_surveys,
    get_survey_details
)

from modules.terrain_analysis import analyze_terrain


def main():

    surveys = get_all_surveys()

    if not surveys:
        print("No actual agricultural surveys available.")
        print("Terrain analysis requires a completed field survey.")
        return

    print("Available surveys:")

    for survey in surveys:
        print(survey["survey_id"])

    survey_id = input(
        "\nEnter agricultural survey ID: "
    ).strip()

    survey_data = get_survey_details(survey_id)

    if survey_data is None:
        print("Survey not found.")
        return

    print("\nRetrieving elevation information...")

    results = analyze_terrain(
        survey_data["points"],
        survey_id
    )

    print("\nTERRAIN ANALYSIS COMPLETED")

    for key, value in results.items():
        print(f"{key}: {value}")


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print("\nTERRAIN ANALYSIS FAILED")
        print(error)