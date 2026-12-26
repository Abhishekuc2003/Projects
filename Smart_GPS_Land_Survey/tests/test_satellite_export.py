from modules.database import (
    get_all_surveys,
    get_survey_details
)

from modules.satellite_export import generate_satellite_png


def main():

    surveys = get_all_surveys()

    if not surveys:
        print("No completed agricultural surveys available.")
        print("Satellite export requires actual GPS survey data.")
        return

    print("\nAVAILABLE SURVEYS")

    for survey in surveys:
        print(survey["survey_id"])

    survey_id = input(
        "\nEnter actual agricultural survey ID: "
    ).strip()

    survey_data = get_survey_details(survey_id)

    if survey_data is None:
        print("Survey not found.")
        return

    print("\nDownloading satellite imagery...")

    image_path = generate_satellite_png(
        points=survey_data["points"],
        survey_id=survey_id
    )

    print("\nSATELLITE IMAGE GENERATED")
    print("Image location:", image_path)


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print("\nSATELLITE EXPORT FAILED")
        print("Reason:", error)
        