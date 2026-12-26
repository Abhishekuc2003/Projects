from modules.database import get_all_surveys
from modules.geographic_analysis import analyze_geographic_features


def main():

    surveys = get_all_surveys()

    if not surveys:
        print("No completed agricultural surveys available.")
        print("Geographic analysis requires an actual field survey.")
        return

    print("Available completed surveys:")

    for survey in surveys:
        print(
            survey["survey_id"],
            survey["survey_date"]
        )

    survey_id = input(
        "\nEnter actual agricultural survey ID: "
    ).strip()

    from modules.database import get_survey_details

    survey_data = get_survey_details(survey_id)

    if survey_data is None:
        print("Survey not found.")
        return

    points = survey_data["points"]

    print("\nAnalyzing nearby geographical features...")

    result = analyze_geographic_features(points)

    print("\nGEOGRAPHIC ANALYSIS COMPLETED")

    print("Features found:", result["features_found"])

    for feature in result["features"]:

        print(
            feature["category"],
            "|",
            feature["name"],
            "|",
            feature["distance_km"],
            "km"
        )


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print("GEOGRAPHIC ANALYSIS FAILED:", error)