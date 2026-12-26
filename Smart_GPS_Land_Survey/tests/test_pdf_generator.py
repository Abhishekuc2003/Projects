from modules.database import (
    get_all_surveys,
    get_survey_details
)

from modules.satellite_export import generate_satellite_png
from modules.pdf_generator import generate_survey_pdf


def main():

    surveys = get_all_surveys()

    if not surveys:
        print("No completed agricultural surveys available.")
        print("PDF generation requires actual survey data.")
        return

    print("\nAVAILABLE AGRICULTURAL SURVEYS")

    for survey in surveys:
        print(survey["survey_id"])

    survey_id = input(
        "\nEnter actual agricultural survey ID: "
    ).strip()

    survey_data = get_survey_details(survey_id)

    if survey_data is None:
        print("Survey not found.")
        return

    print("\nGenerating satellite image...")

    map_image = generate_satellite_png(
        survey_data["points"],
        survey_id
    )

    print("Satellite image generated:", map_image)

    print("\nGenerating final PDF report...")

    pdf_file = generate_survey_pdf(
        survey_data=survey_data,
        map_image=map_image
    )

    print("\nPDF GENERATED SUCCESSFULLY")
    print("Survey ID:", survey_id)
    print("PDF Location:", pdf_file)


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print("\nPDF GENERATION FAILED")
        print("Reason:", error)

        