import folium
import math
from pathlib import Path


def normalize_gps_points(points):
    """
    Normalize GPS data into a list of dictionaries.

    Supports:
    - Python list of dictionaries
    - Pandas DataFrame
    """

    if hasattr(points, "to_dict"):
        points = points.to_dict(orient="records")

    if len(points) < 3:
        raise ValueError("At least 3 GPS points are required.")

    if len(points) > 10:
        raise ValueError("Maximum 10 GPS points are allowed.")

    normalized_points = []

    for point in points:

        point_number = int(point["Point"])
        latitude = float(point["Latitude"])
        longitude = float(point["Longitude"])

        if not math.isfinite(latitude) or not math.isfinite(longitude):
            raise ValueError("GPS coordinates must be finite numbers.")

        if not -90 <= latitude <= 90:
            raise ValueError(f"Invalid latitude: {latitude}")

        if not -180 <= longitude <= 180:
            raise ValueError(f"Invalid longitude: {longitude}")

        normalized_points.append({
            "Point": point_number,
            "Latitude": latitude,
            "Longitude": longitude
        })

    normalized_points.sort(key=lambda p: p["Point"])

    point_numbers = [p["Point"] for p in normalized_points]

    if len(point_numbers) != len(set(point_numbers)):
        raise ValueError("Duplicate point numbers detected.")

    return normalized_points


def generate_land_map(
    points,
    output_file="maps/land_boundary_map.html",
    survey_summary=None
):
    """
    Generate an interactive agricultural land boundary map.
    """

    # Step 1: Validate GPS points

    gps_points = normalize_gps_points(points)

    # Step 2: Extract coordinates

    coordinates = [
        [point["Latitude"], point["Longitude"]]
        for point in gps_points
    ]

    # Step 3: Calculate map center

    center_latitude = sum(p[0] for p in coordinates) / len(coordinates)

    center_longitude = sum(p[1] for p in coordinates) / len(coordinates)

    # Step 4: Create base map

    land_map = folium.Map(
        location=[center_latitude, center_longitude],
        zoom_start=18,
        tiles="OpenStreetMap",
        control_scale=True
    )

    # Step 5: Add numbered GPS markers

    for point in gps_points:

        latitude = point["Latitude"]
        longitude = point["Longitude"]
        point_number = point["Point"]

        popup_content = f"""
        <b>Survey Point {point_number}</b><br>
        Latitude: {latitude:.6f}<br>
        Longitude: {longitude:.6f}
        """

        folium.Marker(
            location=[latitude, longitude],
            tooltip=f"Point {point_number}",
            popup=folium.Popup(popup_content, max_width=250),
            icon=folium.DivIcon(
                html=f"""
                <div style="
                    background-color:#1976D2;
                    color:white;
                    border-radius:50%;
                    width:28px;
                    height:28px;
                    text-align:center;
                    line-height:28px;
                    font-weight:bold;
                    border:2px solid white;
                    box-shadow:0 1px 4px rgba(0,0,0,0.4);
                ">
                    {point_number}
                </div>
                """
            )
        ).add_to(land_map)

    # Step 6: Draw boundary polygon

    folium.Polygon(
        locations=coordinates,
        color="green",
        weight=3,
        fill=True,
        fill_color="green",
        fill_opacity=0.25,
        tooltip="Agricultural Land Boundary",
        popup="Surveyed Agricultural Land"
    ).add_to(land_map)

    # Step 7: Fit map to surveyed area

    land_map.fit_bounds(coordinates, padding=(30, 30))

        # Add survey information panel
    if survey_summary:

        summary_html = f"""
        <div style="
            position: fixed;
            top: 20px;
            right: 20px;
            width: 260px;
            background-color: white;
            padding: 18px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.3);
            z-index: 9999;
            font-family: Arial;
        ">

            <h3 style="margin-top:0; color:#1976D2;">
                Land Survey Results
            </h3>

            <hr>

            <p>
                <b>GPS Points:</b>
                {survey_summary['total_points']}
            </p>

            <p>
                <b>Area:</b>
                {survey_summary['area_sq_m']} m²
            </p>

            <p>
                <b>Hectares:</b>
                {survey_summary['area_hectares']}
            </p>

            <p>
                <b>Acres:</b>
                {survey_summary['area_acres']}
            </p>

            <p>
                <b>Perimeter:</b>
                {survey_summary['perimeter_m']} m
            </p>

            <hr>

            <small>GPS-Based Land Survey System</small>

        </div>
        """

        from branca.element import Element

        land_map.get_root().html.add_child(
            Element(summary_html)
        )

    # Step 8: Save map

    output_path = Path(output_file)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    land_map.save(str(output_path))

    return str(output_path.resolve())