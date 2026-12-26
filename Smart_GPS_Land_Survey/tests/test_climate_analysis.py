from modules.database import (
    get_all_surveys,
    get_survey_details
)

from modules.climate_analysis import analyze_climate


def main():

    surveys = get_all_surveys()

    if not surveys:
        print("No completed agricultural surveys available.")
        return

    print("Available surveys:")

    for survey in surveys:
        print(survey["survey_id"])

    survey_id = input(
        "\nEnter agricultural survey ID: "
    ).strip()

    survey = get_survey_details(survey_id)

    if survey is None:
        print("Survey not found.")
        return

    print("\nRetrieving historical climate data...")

    results = analyze_climate(
        survey["points"]
    )

    print("\nCLIMATE ANALYSIS COMPLETED")

    for key, value in results.items():
        print(f"{key}: {value}")


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print("\nCLIMATE ANALYSIS FAILED")
        print(error)