from modules.data_processor import extract_gps_points
from modules.map_generator import generate_land_map


# Sample ESP32 data file
DATA_FILE = "data/sample_data.txt"

try:

    print("\nReading ESP32 GPS data...")

    gps_data = extract_gps_points(DATA_FILE)

    print("GPS data loaded successfully.")

    print("\nGenerating agricultural land map...")

    map_file = generate_land_map(gps_data)

    print("\nMAP GENERATED SUCCESSFULLY!")

    print("Total GPS points:", len(gps_data))

    print("Map location:", map_file)

    print("\nOpen the generated HTML file in your browser.")

except Exception as error:

    print("\nMAP GENERATION FAILED!")

    print("Error:", error)