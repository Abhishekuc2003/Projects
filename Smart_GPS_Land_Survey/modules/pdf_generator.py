from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Image,
    KeepTogether
)


# -------------------------------------------------
# CONFIGURATION
# -------------------------------------------------

REPORT_DIRECTORY = Path("reports")

PRIMARY_COLOR = colors.HexColor("#176B45")
SECONDARY_COLOR = colors.HexColor("#2476B9")
LIGHT_GREEN = colors.HexColor("#EAF4ED")
LIGHT_BLUE = colors.HexColor("#EAF1F8")


# -------------------------------------------------
# DOCUMENT STYLES
# -------------------------------------------------

def get_report_styles():

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            fontSize=25,
            leading=32,
            alignment=TA_CENTER,
            textColor=PRIMARY_COLOR,
            spaceAfter=15
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading1"],
            fontSize=16,
            leading=21,
            textColor=PRIMARY_COLOR,
            spaceBefore=18,
            spaceAfter=11,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="SubHeading",
            parent=styles["Heading2"],
            fontSize=12,
            leading=16,
            textColor=SECONDARY_COLOR,
            spaceBefore=12,
            spaceAfter=7,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportBody",
            parent=styles["BodyText"],
            fontSize=9.2,
            leading=14.5,
            textColor=colors.HexColor("#26332D"),
            spaceAfter=8
        )
    )

    styles.add(
        ParagraphStyle(
            name="SmallNote",
            parent=styles["BodyText"],
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#555555")
        )
    )

    return styles


# -------------------------------------------------
# GENERAL HELPERS
# -------------------------------------------------

def safe_value(value, suffix=""):

    if value is None or value == "":
        return "Not available"

    return f"{value}{suffix}"


def add_section(story, title, styles):

    story.append(
        Paragraph(title, styles["SectionHeading"])
    )


def add_paragraph(story, text, styles):

    story.append(
        Paragraph(str(text), styles["ReportBody"])
    )


def add_table(story, data):
    """Add a page-width table with wrapped cells and consistent alignment."""
    if not data:
        return

    available_width = A4[0] - (40 * mm)
    column_count = max(len(row) for row in data)

    if column_count == 2:
        proportions = [0.38, 0.62]
    elif column_count == 3:
        proportions = [0.16, 0.20, 0.64]
    elif column_count == 4:
        proportions = [0.14, 0.12, 0.37, 0.37]
    else:
        proportions = [1 / column_count] * column_count

    total = sum(proportions)
    col_widths = [available_width * value / total for value in proportions]

    wrapped_data = []
    cell_style = ParagraphStyle(
        "TableCell",
        fontName="Helvetica",
        fontSize=7.7,
        leading=10,
        textColor=colors.HexColor("#26332D"),
        wordWrap="CJK",
        spaceAfter=0,
    )
    header_style = ParagraphStyle(
        "TableHeader",
        parent=cell_style,
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10,
        textColor=colors.white,
    )

    for row_index, row in enumerate(data):
        wrapped_row = []
        for col_index in range(column_count):
            value = row[col_index] if col_index < len(row) else ""
            value = str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            value = value.replace("\\n", "<br/>")
            wrapped_row.append(Paragraph(
                value, header_style if row_index == 0 else cell_style
            ))
        wrapped_data.append(wrapped_row)

    table = Table(
        wrapped_data,
        colWidths=col_widths,
        repeatRows=1,
        hAlign="CENTER",
        splitByRow=1,
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY_COLOR),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C9D7CE")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GREEN]),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(table)
    story.append(Spacer(1, 10))


def add_image(story, image_path, caption, styles):

    if not image_path:
        return

    path = Path(image_path)

    if not path.exists():
        add_paragraph(
            story,
            f"{caption}: Image not available.",
            styles
        )
        return

    image = Image(str(path), hAlign="CENTER")

    max_width = 160 * mm
    max_height = 112 * mm

    scale = min(
        max_width / image.imageWidth,
        max_height / image.imageHeight
    )

    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale

    story.append(image)
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(caption, styles["SmallNote"])
    )

    story.append(Spacer(1, 10))


# -------------------------------------------------
# PAGE HEADER AND FOOTER
# -------------------------------------------------

def page_decoration(canvas, document):
    canvas.saveState()
    width, height = A4
    left = 20 * mm
    right = width - 20 * mm

    canvas.setFillColor(PRIMARY_COLOR)
    canvas.rect(0, height - 4 * mm, width, 4 * mm, stroke=0, fill=1)

    if document.page > 1:
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(PRIMARY_COLOR)
        canvas.drawString(left, height - 13 * mm, "SMART AGRICULTURAL LAND SURVEY")
        canvas.setStrokeColor(colors.HexColor("#D7E3DA"))
        canvas.setLineWidth(0.7)
        canvas.line(left, height - 16 * mm, right, height - 16 * mm)

    canvas.setStrokeColor(colors.HexColor("#D7E3DA"))
    canvas.setLineWidth(0.6)
    canvas.line(left, 15 * mm, right, 15 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#68756D"))
    canvas.drawString(left, 10 * mm, "Preliminary GPS-based agricultural land assessment")
    canvas.drawRightString(right, 10 * mm, f"Page {document.page}")
    canvas.restoreState()


# -------------------------------------------------


def build_crop_suitability_chart(crop_results):
    """Create a readable horizontal score chart for the PDF."""
    if not crop_results:
        return None
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from io import BytesIO

        ordered = sorted(
            crop_results,
            key=lambda item: (float(item.get("score", 0)), str(item.get("crop", ""))),
        )
        labels = [str(item.get("crop", "Unknown")) for item in ordered]
        scores = [float(item.get("score", 0)) for item in ordered]

        fig_height = max(3.8, 0.38 * len(ordered) + 1.0)
        fig, ax = plt.subplots(figsize=(8.0, fig_height))
        bars = ax.barh(labels, scores)
        ax.set_xlim(0, 100)
        ax.set_xlabel("Preliminary screening score (out of 100)")
        ax.set_title("Crop Suitability Screening")
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.set_axisbelow(True)

        for bar, score in zip(bars, scores):
            ax.text(
                min(score + 1.5, 96),
                bar.get_y() + bar.get_height() / 2,
                f"{score:.0f}",
                va="center",
                fontsize=8,
            )

        fig.tight_layout()
        buffer = BytesIO()
        fig.savefig(buffer, format="png", dpi=180, bbox_inches="tight")
        plt.close(fig)
        buffer.seek(0)
        chart = Image(buffer)
        chart.drawWidth = 158 * mm
        chart.drawHeight = chart.drawWidth * fig_height / 8.0
        chart.hAlign = "CENTER"
        return chart
    except Exception:
        return None


def _crop_reason_text(item, key):
    values = item.get(key, []) or []
    return "; ".join(str(value) for value in values) if values else "No additional notes."


# PDF GENERATOR
# -------------------------------------------------

def generate_survey_pdf(
    survey_data,
    output_file=None,
    climate=None,
    terrain=None,
    geographic=None,
    water=None,
    agriculture=None,
    soil=None,
    map_image=None
):

    survey = survey_data["survey"]
    points = survey_data["points"]

    if not 3 <= len(points) <= 10:
        raise ValueError(
            "A completed survey must contain 3 to 10 GPS points."
        )

    if len(points) != survey["total_points"]:
        raise ValueError("Survey point count mismatch.")

    if output_file is None:

        output_file = (
            REPORT_DIRECTORY /
            f"{survey['survey_id']}_report.pdf"
        )

    output_path = Path(output_file)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    styles = get_report_styles()

    story = []

    # ---------------------------------------------
    # COVER PAGE
    # ---------------------------------------------

    story.append(Spacer(1, 38 * mm))

    story.append(
        Paragraph(
            "SMART AGRICULTURAL<br/>LAND SURVEY",
            styles["ReportTitle"]
        )
    )

    story.append(
        Paragraph(
            "GPS-Based Land Surveying and Area Estimation System",
            styles["ReportBody"]
        )
    )

    story.append(Spacer(1, 20 * mm))

    cover_data = [
        ["Survey Identification", survey["survey_id"]],
        ["Survey Date", survey["survey_date"]],
        ["GPS Boundary Points", str(survey["total_points"])],
        ["Survey Status", survey["survey_status"]]
    ]

    add_table(story, cover_data)

    story.append(Spacer(1, 20 * mm))

    story.append(
        Paragraph(
            "Prepared using GPS boundary coordinates, "
            "geographical datasets and preliminary "
            "agricultural assessment methods.",
            styles["SmallNote"]
        )
    )

    story.append(PageBreak())

    # ---------------------------------------------
    # 1. SURVEY SUMMARY
    # ---------------------------------------------

    add_section(
        story,
        "1. Survey Summary",
        styles
    )

    summary_data = [
        ["Parameter", "Survey Result"],
        ["Survey ID", survey["survey_id"]],
        ["Survey Date", survey["survey_date"]],
        ["Total GPS Points", str(survey["total_points"])],
        ["Land Area", f"{survey['area_sq_m']:.2f} m²"],
        ["Area in Hectares", f"{survey['area_hectares']:.6f}"],
        ["Area in Acres", f"{survey['area_acres']:.6f}"],
        ["Land Perimeter", f"{survey['perimeter_m']:.2f} m"]
    ]

    add_table(story, summary_data)

    add_paragraph(
        story,
        "The land area and perimeter are calculated from "
        "the recorded GPS boundary coordinates.",
        styles
    )

    # ---------------------------------------------
    # 2. GEOGRAPHIC COORDINATES
    # ---------------------------------------------

    add_section(
        story,
        "2. Geographic Coordinates",
        styles
    )

    add_paragraph(
        story,
        "2.1 Site Identification and Description",
        styles
    )

    add_paragraph(
        story,
        "The surveyed site is represented by the GPS "
        "boundary coordinates recorded during the field survey. "
        "Administrative location and site classification "
        "require verified geographical information.",
        styles
    )

    coordinate_data = [
        ["Point", "Latitude", "Longitude"]
    ]

    for point in points:

        coordinate_data.append([
            str(point["Point"]),
            f"{point['Latitude']:.6f}",
            f"{point['Longitude']:.6f}"
        ])

    add_table(story, coordinate_data)

    # ---------------------------------------------
    # 3. SATELLITE MAP
    # ---------------------------------------------

    add_section(
        story,
        "3. Satellite Map and Land Boundary",
        styles
    )

    if map_image:
        add_image(
            story,
            map_image,
            "Figure 1: Surveyed agricultural land boundary "
            "over satellite imagery.",
            styles
        )
    else:
        add_paragraph(
            story,
            "Satellite map image has not been supplied "
            "to the PDF generator.",
            styles
        )

    # ---------------------------------------------
    # 4. NEARBY WATER BODIES
    # ---------------------------------------------

    add_section(
        story,
        "4. Nearby Water Bodies (Within 50 km)",
        styles
    )

    def is_water_feature(feature):
        """Exclude roads, settlements, markets and other non-water features."""
        tags = feature.get("tags") or {}
        category = str(feature.get("category", "")).strip().lower()

        waterway = str(tags.get("waterway", "")).lower()
        water = str(tags.get("water", "")).lower()
        natural = str(tags.get("natural", "")).lower()
        landuse = str(tags.get("landuse", "")).lower()
        man_made = str(tags.get("man_made", "")).lower()

        if waterway in {"river", "stream", "dam", "weir"}:
            return True
        if water in {"lake", "pond", "reservoir"}:
            return True
        if natural == "water":
            return True
        if landuse == "reservoir" or man_made in {"reservoir", "dam"}:
            return True

        water_categories = {
            "river", "rivers", "stream", "streams", "dam", "dams",
            "reservoir", "reservoirs", "lake", "lakes", "pond",
            "ponds", "water body", "water bodies", "lake / water body",
            "rivers and streams", "lakes and water bodies"
        }
        return category in water_categories

    def water_feature_type(feature):
        """Return a concise water-resource type, using OSM tags where possible."""
        tags = feature.get("tags") or {}
        waterway = str(tags.get("waterway", "")).lower()
        water = str(tags.get("water", "")).lower()
        natural = str(tags.get("natural", "")).lower()
        landuse = str(tags.get("landuse", "")).lower()
        man_made = str(tags.get("man_made", "")).lower()
        category = str(feature.get("category", "")).lower()

        if waterway in {"dam", "weir"} or man_made == "dam":
            return "Dam"
        if water == "reservoir" or landuse == "reservoir" or man_made == "reservoir":
            return "Reservoir"
        if waterway == "river":
            return "River"
        if waterway == "stream":
            return "Stream"
        if water == "pond":
            return "Pond"
        if water == "lake":
            return "Lake"
        if natural == "water":
            return "Water body (type unspecified)"

        for label in ("river", "stream", "dam", "reservoir", "lake", "pond"):
            if label in category:
                return label.capitalize()
        return "Water body"

    if geographic is not None:

        features = geographic.get("features", []) or []
        water_features = [
            feature for feature in features
            if isinstance(feature, dict) and is_water_feature(feature)
        ]

        # Deduplicate by displayed name and type.
        unique_features = []
        seen_water_features = set()
        for feature in water_features:
            name = feature.get("name") or "Unnamed water body"
            feature_type = water_feature_type(feature)
            key = (str(name).strip().lower(), feature_type.lower())
            if key not in seen_water_features:
                seen_water_features.add(key)
                unique_features.append((name, feature_type))

        if unique_features:
            water_table = [["Water Body", "Type"]]
            water_table.extend([
                [str(name), feature_type]
                for name, feature_type in unique_features
            ])
            add_table(story, water_table)
        else:
            add_paragraph(
                story,
                "No mapped rivers, streams, dams, reservoirs, lakes or ponds "
                "were found within 50 km of the surveyed land. This does not "
                "confirm that no water body exists; unmapped features may be present.",
                styles
            )

        add_paragraph(
            story,
            "Source: OpenStreetMap. Only mapped water resources are listed; "
            "their presence and field conditions require on-site verification.",
            styles
        )

    else:
        add_paragraph(
            story,
            "Water-body mapping is unavailable. No nearby water resources "
            "can be confirmed from the available geographic data.",
            styles
        )

    # ---------------------------------------------
    # 5. TERRAIN
    # ---------------------------------------------

    add_section(
        story,
        "5. Terrain and Contour Analysis",
        styles
    )

    if terrain:

        terrain_data = [
            ["Parameter", "Result"],
            [
                "Minimum Elevation",
                safe_value(terrain.get("minimum_elevation_m"), " m")
            ],
            [
                "Maximum Elevation",
                safe_value(terrain.get("maximum_elevation_m"), " m")
            ],
            [
                "Average Elevation",
                safe_value(terrain.get("average_elevation_m"), " m")
            ],
            [
                "Elevation Variation",
                safe_value(terrain.get("elevation_variation_m"), " m")
            ],
            [
                "Average Slope",
                safe_value(terrain.get("average_slope_degrees"), "°")
            ],
            [
                "Maximum Slope",
                safe_value(terrain.get("maximum_slope_degrees"), "°")
            ]
        ]

        add_table(story, terrain_data)

        add_image(
            story,
            terrain.get("contour_map"),
            "Figure 2: Preliminary terrain contour map.",
            styles
        )

        add_paragraph(
            story,
            "Elevation results are based on the stated DEM "
            "source and resolution. They are not a substitute "
            "for field-level surveying.",
            styles
        )

    else:

        add_paragraph(
            story,
            "Terrain analysis has not been supplied.",
            styles
        )

    # ---------------------------------------------
    # 6. CLIMATE
    # ---------------------------------------------

    add_section(
        story,
        "6. Climate and Rainfall Analysis",
        styles
    )

    if climate:

        climate_data = [
            ["Parameter", "Result"],
            [
                "Historical Period",
                safe_value(climate.get("historical_period"))
            ],
            [
                "Average Annual Rainfall",
                safe_value(
                    climate.get("average_annual_rainfall_mm"),
                    " mm"
                )
            ],
            [
                "Average Temperature",
                safe_value(
                    climate.get("average_temperature_c"),
                    " °C"
                )
            ],
            [
                "Average Maximum Temperature",
                safe_value(
                    climate.get("average_maximum_temperature_c"),
                    " °C"
                )
            ],
            [
                "Average Minimum Temperature",
                safe_value(
                    climate.get("average_minimum_temperature_c"),
                    " °C"
                )
            ],
            [
                "Average Humidity",
                safe_value(
                    climate.get("average_humidity_percent"),
                    "%"
                )
            ]
        ]

        add_table(story, climate_data)

        add_paragraph(
            story,
            f"Data source: {climate.get('data_source', 'Not specified')}. "
            "Historical model-based weather information "
            "does not represent direct measurements at the plot.",
            styles
        )

    else:

        add_paragraph(
            story,
            "Climate analysis has not been supplied.",
            styles
        )

    # ---------------------------------------------
    # 7. SOIL
    # ---------------------------------------------

    add_section(
        story,
        "7. Soil Information",
        styles
    )

    if soil:

        soil_data = [
            ["Parameter", "Reported Information"],
            ["Soil Type", safe_value(soil.get("soil_type"))],
            ["Soil pH", safe_value(soil.get("ph"))],
            ["Drainage", safe_value(soil.get("drainage"))],
            [
                "Soil Test Source",
                safe_value(soil.get("source"))
            ]
        ]

        add_table(story, soil_data)

    else:

        add_paragraph(
            story,
            "Soil characteristics have not been entered. "
            "Laboratory testing or verified field information "
            "is required.",
            styles
        )

    # ---------------------------------------------
    # 8. WATER
    # ---------------------------------------------

    add_section(
        story,
        "8. Water Resources and Irrigation",
        styles
    )

    if water:

        water_data = [
            ["Parameter", "Assessment"],
            [
                "Water Availability",
                safe_value(water.get("water_availability"))
            ],
            [
                "Irrigation Availability",
                safe_value(water.get("irrigation_availability"))
            ],
            [
                "Water Source",
                safe_value(water.get("reported_water_source"))
            ],
            [
                "Seasonal Availability",
                safe_value(water.get("seasonal_availability"))
            ]
        ]

        add_table(story, water_data)

        # Nearby mapped water bodies are listed once in Section 4.
        # Do not repeat distance-based feature listings here.

        add_paragraph(
            story,
            water.get("irrigation_assessment", ""),
            styles
        )

    else:

        add_paragraph(
            story,
            "Water resource assessment has not been supplied.",
            styles
        )

    # ---------------------------------------------
    # 9. AGRICULTURAL SUITABILITY
    # ---------------------------------------------

    add_section(
        story,
        "9. Agricultural Suitability Assessment",
        styles
    )

    if agriculture:

        suitability = agriculture.get("suitability", {})

        add_table(
            story,
            [
                ["Parameter", "Result"],
                [
                    "Suitability Score",
                    safe_value(suitability.get("suitability_score"))
                ],
                [
                    "Classification",
                    safe_value(suitability.get("classification"))
                ]
            ]
        )

        for observation in suitability.get("observations", []):

            add_paragraph(
                story,
                "• " + observation,
                styles
            )

        missing = suitability.get(
            "missing_information", []
        )

        if missing:

            add_paragraph(
                story,
                "Information requiring verification: "
                + ", ".join(missing),
                styles
            )

    else:

        add_paragraph(
            story,
            "Agricultural suitability assessment has not "
            "been supplied.",
            styles
        )

    # ---------------------------------------------
    # ---------------------------------------------
    # 10. CROP RECOMMENDATIONS
    # ---------------------------------------------

    add_section(story, "10. Crop Recommendations", styles)

    if agriculture:
        crop_results = agriculture.get("crops", {}).get("recommendations", [])

        if crop_results:
            add_paragraph(
                story,
                "These are preliminary rule-based screening results, not yield "
                "forecasts or a substitute for local agronomic advice.",
                styles
            )

            chart = build_crop_suitability_chart(crop_results)
            if chart is not None:
                story.append(chart)
                story.append(Spacer(1, 8))
            else:
                add_paragraph(
                    story,
                    "The crop score chart could not be generated. The tables below "
                    "show the available screening results.",
                    styles
                )

            score_note = agriculture.get("crops", {}).get("score_note")
            if score_note:
                add_paragraph(story, score_note, styles)
        else:
            add_paragraph(
                story,
                "No crop screening results supplied. Check whether climate, terrain "
                "and verified soil inputs are available.",
                styles
            )
    else:
        add_paragraph(story, "Crop recommendations have not been supplied.", styles)

    # 11. CONCLUSION
    # ---------------------------------------------

    add_section(
        story,
        "11. Overall Assessment and Conclusion",
        styles
    )

    add_paragraph(
        story,
        "This report presents a preliminary GPS-based "
        "assessment of the surveyed agricultural land. "
        "Its findings depend on the available survey "
        "coordinates, geographical datasets and manually "
        "provided agricultural information.",
        styles
    )

    add_paragraph(
        story,
        "Crop selection, soil fertility, irrigation "
        "feasibility and agricultural investment decisions "
        "should be confirmed using local agricultural "
        "expertise and field observations.",
        styles
    )

    # ---------------------------------------------
    # 12. METHODOLOGY AND LIMITATIONS
    # ---------------------------------------------

    add_section(
        story,
        "12. Methodology, Data Sources and Limitations",
        styles
    )

    limitations = [
        "GPS-based area and perimeter are estimates and "
        "are not official cadastral measurements.",

        "Satellite imagery and OpenStreetMap features "
        "depend on external data coverage.",

        "Terrain and contour results depend on DEM resolution.",

        "Historical climate data may be model-based "
        "rather than direct site observations.",

        "Soil information requires laboratory testing "
        "or verified field observations.",

        "Crop recommendations are preliminary screening "
        "results, not guaranteed yield predictions.",

        "Water availability and legal access require "
        "field verification."
    ]

    for item in limitations:

        add_paragraph(
            story,
            "• " + item,
            styles
        )

    add_paragraph(
        story,
        "Report generated on: "
        + datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        styles
    )

    # ---------------------------------------------
    # BUILD PDF
    # ---------------------------------------------

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=23 * mm,
        bottomMargin=21 * mm,
        title="Smart Agricultural Land Survey Report",
        author="Smart Agricultural Land Survey System"
    )

    document.build(
        story,
        onFirstPage=page_decoration,
        onLaterPages=page_decoration
    )

    return str(output_path.resolve())