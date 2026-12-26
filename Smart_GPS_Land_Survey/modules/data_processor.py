import re
import pandas as pd


def extract_gps_points(file_path):
    """
    Extract GPS coordinates from ESP32 serial monitor log.
    """

    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    # Extract point number, latitude and longitude
    pattern = (
        r"Point Number:\s*(\d+)\s*"
        r"Latitude:\s*(-?\d+(?:\.\d+)?)\s*"
        r"Longitude:\s*(-?\d+(?:\.\d+)?)"
    )

    matches = re.findall(pattern, content)

    if not matches:
        raise ValueError("No GPS points found in the input file.")

    points = []

    for match in matches:

        point_number = int(match[0])
        latitude = float(match[1])
        longitude = float(match[2])

        # Validate coordinate ranges
        if not -90 <= latitude <= 90:
            raise ValueError(
                f"Invalid latitude for point {point_number}"
            )

        if not -180 <= longitude <= 180:
            raise ValueError(
                f"Invalid longitude for point {point_number}"
            )

        points.append({
            "Point": point_number,
            "Latitude": latitude,
            "Longitude": longitude
        })

    # Convert to DataFrame
    df = pd.DataFrame(points)

    # Check duplicate point numbers
    if df["Point"].duplicated().any():
        raise ValueError("Duplicate point numbers detected.")

    # Sort points by capture sequence
    df = df.sort_values("Point").reset_index(drop=True)

    return df


def validate_survey_data(df):
    """
    Validate GPS survey data before map generation.
    """

    if df.empty:
        raise ValueError("Survey contains no GPS points.")

    if len(df) < 3:
        raise ValueError(
            "At least 3 GPS points are required."
        )

    if len(df) > 10:
        raise ValueError(
            "Maximum allowed GPS points are 10."
        )

    return True