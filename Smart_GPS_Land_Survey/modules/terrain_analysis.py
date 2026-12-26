import requests
import math
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from pathlib import Path
from pyproj import CRS, Transformer
from shapely.geometry import Polygon
from shapely.ops import transform


API_URL = "https://api.opentopodata.org/v1/srtm30m"

GRID_SIZE = 10
DEM_RESOLUTION_METRES = 30


def prepare_boundary(points):

    coordinates = [
        (float(p["Longitude"]), float(p["Latitude"]))
        for p in points
    ]

    if len(coordinates) < 3:
        raise ValueError("At least 3 boundary points are required.")

    polygon = Polygon(coordinates)

    if not polygon.is_valid or polygon.is_empty:
        raise ValueError("Invalid agricultural boundary.")

    centroid = polygon.centroid

    crs = CRS.from_proj4(
        f"+proj=aeqd +lat_0={centroid.y} "
        f"+lon_0={centroid.x} "
        "+datum=WGS84 +units=m +no_defs"
    )

    forward = Transformer.from_crs(
        "EPSG:4326", crs, always_xy=True
    )

    inverse = Transformer.from_crs(
        crs, "EPSG:4326", always_xy=True
    )

    projected_polygon = transform(
        forward.transform,
        polygon
    )

    return projected_polygon, forward, inverse


def create_elevation_grid(polygon):

    min_x, min_y, max_x, max_y = polygon.bounds

    # Maintain at least 30 m spacing for the 10 x 10 grid.
    width = max(max_x - min_x, 270)
    height = max(max_y - min_y, 270)

    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2

    x_values = np.linspace(
        center_x - width / 2,
        center_x + width / 2,
        GRID_SIZE
    )

    y_values = np.linspace(
        center_y - height / 2,
        center_y + height / 2,
        GRID_SIZE
    )

    return x_values, y_values


def fetch_elevation_grid(x_values, y_values, inverse):

    locations = []

    for y in y_values:
        for x in x_values:

            longitude, latitude = inverse.transform(
                float(x), float(y)
            )

            locations.append(
                (latitude, longitude)
            )

    location_string = "|".join(
        f"{lat},{lon}" for lat, lon in locations
    )

    response = requests.post(
        API_URL,
        data={
            "locations": location_string,
            "interpolation": "bilinear"
        },
        timeout=90
    )

    response.raise_for_status()

    data = response.json()

    if data.get("status") != "OK":
        raise RuntimeError(
            data.get("error", "Elevation API failed.")
        )

    results = data.get("results", [])

    if len(results) != GRID_SIZE * GRID_SIZE:
        raise RuntimeError("Incomplete elevation response.")

    elevations = []

    for result in results:

        elevation = result.get("elevation")

        if elevation is None:
            raise RuntimeError(
                "DEM does not contain elevation data "
                "for the entire requested area."
            )

        elevation = float(elevation)

        if not math.isfinite(elevation):
            raise RuntimeError("Invalid elevation value.")

        elevations.append(elevation)

    return np.array(elevations).reshape(
        GRID_SIZE, GRID_SIZE
    )


def calculate_terrain_statistics(elevations, x_values, y_values):

    minimum = float(np.min(elevations))
    maximum = float(np.max(elevations))
    average = float(np.mean(elevations))

    variation = maximum - minimum

    dx = float(np.mean(np.diff(x_values)))
    dy = float(np.mean(np.diff(y_values)))

    gradient_y, gradient_x = np.gradient(
        elevations, dy, dx
    )

    slope = np.degrees(
        np.arctan(
            np.sqrt(gradient_x**2 + gradient_y**2)
        )
    )

    return {
        "minimum_elevation_m": round(minimum, 2),
        "maximum_elevation_m": round(maximum, 2),
        "average_elevation_m": round(average, 2),
        "elevation_variation_m": round(variation, 2),
        "average_slope_degrees": round(
            float(np.mean(slope)), 2
        ),
        "maximum_slope_degrees": round(
            float(np.max(slope)), 2
        ),
        "dem_resolution_m": DEM_RESOLUTION_METRES,
        "data_source": "SRTM 30m - OpenTopoData"
    }


def generate_contour_map(
    polygon,
    x_values,
    y_values,
    elevations,
    output_file
):

    output_path = Path(output_file)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    X, Y = np.meshgrid(x_values, y_values)

    fig, ax = plt.subplots(figsize=(10, 8))

    contour_fill = ax.contourf(
        X,
        Y,
        elevations,
        levels=10,
        cmap="terrain"
    )

    contour_lines = ax.contour(
        X,
        Y,
        elevations,
        levels=10,
        colors="black",
        linewidths=0.7
    )

    ax.clabel(
        contour_lines,
        inline=True,
        fontsize=8,
        fmt="%.0f m"
    )

    # Draw actual surveyed agricultural boundary.
    boundary_x, boundary_y = polygon.exterior.xy

    ax.plot(
        boundary_x,
        boundary_y,
        color="red",
        linewidth=2.5,
        label="Surveyed Land Boundary"
    )

    ax.fill(
        boundary_x,
        boundary_y,
        color="red",
        alpha=0.12
    )

    colorbar = fig.colorbar(
        contour_fill,
        ax=ax
    )

    colorbar.set_label("Elevation (metres)")

    ax.set_title(
        "Agricultural Land Terrain and Contour Map"
    )

    ax.set_xlabel("Local Easting (metres)")
    ax.set_ylabel("Local Northing (metres)")

    ax.legend()
    ax.set_aspect("equal", adjustable="box")

    fig.tight_layout()

    fig.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    return str(output_path.resolve())


def analyze_terrain(
    points,
    survey_id
):

    polygon, forward, inverse = prepare_boundary(points)

    x_values, y_values = create_elevation_grid(polygon)

    elevations = fetch_elevation_grid(
        x_values,
        y_values,
        inverse
    )

    statistics = calculate_terrain_statistics(
        elevations,
        x_values,
        y_values
    )

    contour_file = generate_contour_map(
        polygon,
        x_values,
        y_values,
        elevations,
        f"maps/{survey_id}_contour_map.png"
    )

    statistics["contour_map"] = contour_file

    return statistics