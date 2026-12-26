import math
from pyproj import Geod

from modules.map_generator import normalize_gps_points


def calculate_land_area(points):
    """
    Calculate land area and perimeter using GPS coordinates.

    Returns:
        Area in square metres, hectares and acres.
        Perimeter in metres.
    """

    gps_points = normalize_gps_points(points)
    if len(gps_points) < 3:
        raise ValueError("At least 3 GPS points are required.")

    latitudes = [point["Latitude"] for point in gps_points]
    longitudes = [point["Longitude"] for point in gps_points]

    # WGS84 geodetic calculation
    geod = Geod(ellps="WGS84")

    area, perimeter = geod.polygon_area_perimeter(
        longitudes,
        latitudes
    )

    area = abs(area)

    if not math.isfinite(area) or not math.isfinite(perimeter):
        raise ValueError("Invalid area or perimeter calculation.")

    if area <= 0 or perimeter <= 0:
        raise ValueError("Invalid land boundary. Check GPS points.")

    # Unit conversions
    area_hectares = area / 10000
    area_acres = area / 4046.8564224

    return {
        "area_sq_m": round(area, 2),
        "area_hectares": round(area_hectares, 4),
        "area_acres": round(area_acres, 4),
        "perimeter_m": round(perimeter, 2)
    }
