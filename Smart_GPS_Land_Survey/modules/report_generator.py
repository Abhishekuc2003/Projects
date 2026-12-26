from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    Flowable
)


class BoundarySketch(Flowable):
    """Draw a simple GPS boundary diagram in the PDF."""

    def __init__(self, points, width=155*mm, height=75*mm):
        super().__init__()
        self.points = points
        self.width = width
        self.height = height

    def draw(self):
        canvas = self.canv

        latitudes = [p["Latitude"] for p in self.points]
        longitudes = [p["Longitude"] for p in self.points]

        min_lat, max_lat = min(latitudes), max(latitudes)
        min_lon, max_lon = min(longitudes), max(longitudes)

        lat_range = max(max_lat - min_lat, 1e-9)
        lon_range = max(max_lon - min_lon, 1e-9)

        margin = 18

        available_width = self.width - 2 * margin
        available_height = self.height - 2 * margin

        scale = min(
            available_width / lon_range,
            available_height / lat_range
        )

        drawing_width = lon_range * scale
        drawing_height = lat_range * scale

        offset_x = (self.width - drawing_width) / 2
        offset_y = (self.height - drawing_height) / 2

        coordinates = []

        for point in self.points:
            x = offset_x + (point["Longitude"] - min_lon) * scale
            y = offset_y + (point["Latitude"] - min_lat) * scale
            coordinates.append((x, y))

        canvas.setStrokeColor(colors.green)
        canvas.setFillColor(colors.Color(0.1, 0.6, 0.2, alpha=0.15))
        canvas.setLineWidth(2)

        path = canvas.beginPath()
        path.moveTo(*coordinates[0])

        for x, y in coordinates[1:]:
            path.lineTo(x, y)

        path.close()
        canvas.drawPath(path, stroke=1, fill=1)

        for index, (x, y) in enumerate(coordinates):

            canvas.setFillColor(colors.HexColor("#1976D2"))
            canvas.circle(x, y, 5, fill=1, stroke=0)

            canvas.setFillColor(colors.black)
            canvas.setFont("Helvetica-Bold", 8)
            canvas.drawString(x + 7, y + 5, str(index + 1))


def normalize_points(points):

    if hasattr(points, "to_dict"):
        points = points.to_dict(orient="records")

    if len(points) < 3 or len(points) > 10:
        raise ValueError("Survey must contain between 3 and 10 points.")

    normalized = []

    for point in points:
        normalized.append({
            "Point": int(point["Point"]),
            "Latitude": float(point["Latitude"]),
            "Longitude": float(point["Longitude"])
        })

    return normalized


def generate_survey_pdf(
    points,
    results,
    output_file="reports/land_survey_report.pdf",
    survey_id="SURVEY-001"
):

    gps_points = normalize_points(points)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=18*mm,
        leftMargin=18*mm,
        topMargin=18*mm,
        bottomMargin=18*mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1976D2"),
        fontSize=20
    )

    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1976D2"),
        spaceBefore=12
    )

    story = []

    # Report heading
    story.append(
        Paragraph(
            "SMART AGRICULTURAL LAND SURVEY",
            title_style
        )
    )

    story.append(
        Paragraph(
            "GPS-Based Land Surveying and Area Estimation System",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 10))

    # Survey metadata
    survey_date = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    metadata = [
        ["Survey ID", survey_id],
        ["Survey Date", survey_date],
        ["Survey Status", "Completed"],
        ["Data Source", "GPS Coordinates"]
    ]

    metadata_table = Table(metadata, colWidths=[45*mm, 115*mm])

    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8F1FA")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold")
    ]))

    story.append(metadata_table)

    # Survey results
    story.append(
        Paragraph("Land Survey Results", section_style)
    )

    result_data = [
        ["Parameter", "Calculated Result"],
        ["Total GPS Points", str(len(gps_points))],
        ["Area (Square Metres)", f"{results['area_sq_m']} m²"],
        ["Area (Hectares)", str(results["area_hectares"])],
        ["Area (Acres)", str(results["area_acres"])],
        ["Perimeter", f"{results['perimeter_m']} metres"]
    ]

    result_table = Table(
        result_data,
        colWidths=[75*mm, 85*mm]
    )

    result_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1976D2")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")
    ]))

    story.append(result_table)

    # Boundary diagram
    story.append(
        Paragraph("Surveyed Land Boundary", section_style)
    )

    story.append(
        BoundarySketch(gps_points)
    )

    # GPS coordinate details
    story.append(
        Paragraph("GPS Coordinate Details", section_style)
    )

    coordinate_data = [
        ["Point", "Latitude", "Longitude"]
    ]

    for point in gps_points:
        coordinate_data.append([
            str(point["Point"]),
            f"{point['Latitude']:.6f}",
            f"{point['Longitude']:.6f}"
        ])

    coordinate_table = Table(
        coordinate_data,
        colWidths=[35*mm, 65*mm, 65*mm]
    )

    coordinate_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1976D2")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")
    ]))

    story.append(coordinate_table)

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "<b>Disclaimer:</b> This report provides a preliminary "
            "GPS-based land area estimate. It is not an official "
            "cadastral or legal land survey.",
            styles["Normal"]
        )
    )

    # Generate PDF
    document.build(story)

    return str(output_path.resolve())