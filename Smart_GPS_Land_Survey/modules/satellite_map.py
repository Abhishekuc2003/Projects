import folium
import math

from pathlib import Path


SATELLITE_TILES = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/"
    "World_Imagery/MapServer/tile/{z}/{y}/{x}"
)

SATELLITE_ATTRIBUTION = (
    "Tiles © Esri — Sources: Esri, Maxar, Earthstar Geographics"
)


def generate_satellite_map(
    points,
    output_file="maps/agricultural_satellite_map.html"
):

    if hasattr(points, "to_dict"):
        points = points.to_dict(orient="records")

    if not 3 <= len(points) <= 10:
        raise ValueError(
            "A valid agricultural survey requires 3–10 GPS points."
        )

    coordinates = []

    for index, point in enumerate(points, start=1):

        lat = float(point["Latitude"])
        lon = float(point["Longitude"])

        if not math.isfinite(lat) or not math.isfinite(lon):
            raise ValueError("Invalid GPS coordinates.")

        if not -90 <= lat <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= lon <= 180:
            raise ValueError("Invalid longitude.")

        if int(point["Point"]) != index:
            raise ValueError("GPS points must be in boundary order.")

        coordinates.append([lat, lon])

    center_lat = sum(p[0] for p in coordinates) / len(coordinates)
    center_lon = sum(p[1] for p in coordinates) / len(coordinates)

    # Create map
    land_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=19,
        tiles=None,
        control_scale=True
    )

    # Satellite imagery
    folium.TileLayer(
        tiles=SATELLITE_TILES,
        attr=SATELLITE_ATTRIBUTION,
        name="Satellite Imagery",
        overlay=False,
        control=True,
        show=True
    ).add_to(land_map)

    # Street map alternative
    folium.TileLayer(
        tiles="OpenStreetMap",
        name="Street Map",
        overlay=False,
        control=True,
        show=False
    ).add_to(land_map)

    # Boundary markers
    for index, coordinate in enumerate(coordinates, start=1):

        folium.Marker(
            location=coordinate,
            tooltip=f"Boundary Point {index}",
            popup=(
                f"Point {index}<br>"
                f"Latitude: {coordinate[0]:.6f}<br>"
                f"Longitude: {coordinate[1]:.6f}"
            ),
            icon=folium.DivIcon(
                html=f"""
                <div style="
                    background:#1976D2;
                    color:white;
                    border-radius:50%;
                    width:30px;
                    height:30px;
                    text-align:center;
                    line-height:30px;
                    font-weight:bold;
                    border:2px solid white;
                ">{index}</div>
                """
            )
        ).add_to(land_map)

    # Agricultural plot boundary
    folium.Polygon(
        locations=coordinates,
        color="#00FF66",
        weight=4,
        fill=True,
        fill_color="#00CC66",
        fill_opacity=0.25,
        tooltip="Surveyed Agricultural Land"
    ).add_to(land_map)

    # Fit map to surveyed boundary
    land_map.fit_bounds(coordinates, padding=(40, 40))

    folium.LayerControl(
        position="topright"
    ).add_to(land_map)

    # Save map
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    land_map.save(str(output_path))

    return str(output_path.resolve())