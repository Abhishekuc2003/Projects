from modules.data_processor import (
    extract_gps_points,
    validate_survey_data
)

# Path to ESP32 sample data
file_path = "data/sample_data.txt"

try:

    # Extract GPS coordinates
    gps_data = extract_gps_points(file_path)

    # Validate coordinates
    validate_survey_data(gps_data)

    print("\nGPS DATA EXTRACTED SUCCESSFULLY")

    print("\nCaptured GPS Coordinates:")

    print(gps_data.to_string(index=False))

    print("\nTotal Points:", len(gps_data))

    print("\nDATA VALIDATION: SUCCESS")

except Exception as error:

    print("\nERROR:", error)