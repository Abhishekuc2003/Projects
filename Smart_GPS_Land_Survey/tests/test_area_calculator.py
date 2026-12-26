from modules.data_processor import extract_gps_points
from modules.area_calculator import calculate_land_area

DATA_FILE = "data/sample_data.txt"

try:
    print("\nReading GPS coordinates...")

    gps_data = extract_gps_points(DATA_FILE)

    print("GPS data loaded successfully.")

    print("\nCalculating agricultural land area...")

    result = calculate_land_area(gps_data)

    print("\n========== LAND SURVEY RESULTS ==========")

    print("Total GPS Points:", len(gps_data))

    print("Land Area:")
    print(result["area_sq_m"], "Square Metres")
    print(result["area_hectares"], "Hectares")
    print(result["area_acres"], "Acres")

    print("\nLand Perimeter:")
    print(result["perimeter_m"], "Metres")

    print("=========================================")

except Exception as error:
    print("\nAREA CALCULATION FAILED!")
    print("Error:", error)