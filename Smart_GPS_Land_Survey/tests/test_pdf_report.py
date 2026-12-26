from modules.data_processor import extract_gps_points
from modules.area_calculator import calculate_land_area
from modules.report_generator import generate_survey_pdf


DATA_FILE = "data/sample_data.txt"

try:

    print("\nLoading GPS data...")

    gps_data = extract_gps_points(DATA_FILE)

    print("GPS data loaded.")

    print("\nCalculating land area...")

    results = calculate_land_area(gps_data)

    print("\nGenerating PDF report...")

    pdf_file = generate_survey_pdf(
        points=gps_data,
        results=results,
        survey_id="TEST-SURVEY-001"
    )

    print("\nPDF GENERATED SUCCESSFULLY!")
    print("File:", pdf_file)

except Exception as error:

    print("\nPDF GENERATION FAILED!")
    print("Error:", error)