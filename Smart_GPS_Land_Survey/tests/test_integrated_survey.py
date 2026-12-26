from modules.data_processor import extract_gps_points
from modules.area_calculator import calculate_land_area
from modules.map_generator import generate_land_map


DATA_FILE = "data/sample_data.txt"

try:

    print("\n================================")
    print(" SMART AGRICULTURAL LAND SURVEY")
    print("================================")

    # Step 1: Extract GPS coordinates
    print("\n1. Reading GPS coordinates...")

    gps_data = extract_gps_points(DATA_FILE)

    print("GPS data loaded successfully.")

    # Step 2: Calculate land area
    print("\n2. Calculating land area...")

    results = calculate_land_area(gps_data)

    # Step 3: Prepare survey summary
    survey_summary = {
        "total_points": len(gps_data),
        **results
    }

    # Step 4: Generate integrated map
    print("\n3. Generating integrated land map...")

    map_file = generate_land_map(
        gps_data,
        survey_summary=survey_summary
    )

    print("\n================================")
    print(" SURVEY COMPLETED SUCCESSFULLY")
    print("================================")

    print("Total GPS Points:", len(gps_data))
    print("Area:", results["area_sq_m"], "m²")
    print("Area:", results["area_hectares"], "Hectares")
    print("Area:", results["area_acres"], "Acres")
    print("Perimeter:", results["perimeter_m"], "Metres")

    print("\nMap Generated At:")
    print(map_file)

except Exception as error:

    print("\nSURVEY FAILED!")
    print("Error:", error)
    