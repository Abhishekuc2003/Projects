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
            spaceBefore=15,
            spaceAfter=10
        )
    )

    styles.add(
        ParagraphStyle(
            name="SubHeading",
            parent=styles["Heading2"],
            fontSize=12,
            leading=16,
            textColor=SECONDARY_COLOR,
            spaceBefore=10,
            spaceAfter=6
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportBody",
            parent=styles["BodyText"],
            fontSize=9,
            leading=14,
            spaceAfter=7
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

    table = Table(
        data,
        repeatRows=1,
        colWidths=None,
        hAlign="LEFT"
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), PRIMARY_COLOR),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                LIGHT_GREEN
            ]),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(table)
    story.append(Spacer(1, 8))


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

    image = Image(str(path))

    max_width = 165 * mm
    max_height = 115 * mm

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

    if document.page > 1:

        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(PRIMARY_COLOR)

        canvas.drawString(
            20 * mm,
            height - 12 * mm,
            "SMART AGRICULTURAL LAND SURVEY"
        )

        canvas.setStrokeColor(
            colors.HexColor("#D0D0D0")
        )

        canvas.line(
            20 * mm,
            height - 15 * mm,
            width - 20 * mm,
            height - 15 * mm
        )

    canvas.setStrokeColor(
        colors.HexColor("#D0D0D0")
    )

    canvas.line(
        20 * mm,
        15 * mm,
        width - 20 * mm,
        15 * mm
    )

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)

    canvas.drawString(
        20 * mm,
        10 * mm,
        "Preliminary GPS-based agricultural land assessment"
    )

    canvas.drawRightString(
        width - 20 * mm,
        10 * mm,
        f"Page {document.page}"
    )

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
        chart.drawWidth = 165 * mm
        chart.drawHeight = chart.drawWidth * fig_height / 8.0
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

    story.append(Spacer(1, 45 * mm))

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

    story.append(Spacer(1, 25 * mm))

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
    # 4. GEOGRAPHIC FEATURES
    # ---------------------------------------------

    add_section(
        story,
        "4. Geographic Feature Analysis",
        styles
    )

    if geographic:

        features = geographic.get("features", [])

        feature_data = [
            ["Feature", "Category", "Distance (km)"]
        ]

        for feature in features:

            feature_data.append([
                feature.get("name", "Unnamed"),
                feature.get("category", "Other"),
                safe_value(feature.get("distance_km"))
            ])

        if len(feature_data) > 1:
            add_table(story, feature_data)
        else:
            add_paragraph(
                story,
                "No mapped geographical features were returned.",
                styles
            )

        add_paragraph(
            story,
            "Source: OpenStreetMap. Mapped features require "
            "field verification.",
            styles
        )

    else:

        add_paragraph(
            story,
            "Geographic feature analysis is unavailable.",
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

        water_features = water.get(
            "nearby_water_features", []
        )

        if water_features:

            water_table = [
                ["Water Feature", "Distance (km)"]
            ]

            for feature in water_features:

                water_table.append([
                    feature.get("name", "Unnamed"),
                    safe_value(feature.get("distance_km"))
                ])

            add_table(story, water_table)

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

            good = [c for c in crop_results if c.get("suitability") == "Good Candidate"]
            conditional = [c for c in crop_results if c.get("suitability") == "Conditional Candidate"]
            rejected = [
                c for c in crop_results
                if c.get("suitability") == "Not Recommended by Current Screening"
            ]

            if good:
                add_section(story, "10.1 Higher-scoring candidates", styles)
                rows = [["Crop", "Score", "Supporting factors", "Factors to verify"]]
                for crop in good:
                    rows.append([
                        str(crop.get("crop", "Unknown")),
                        str(crop.get("score", "N/A")),
                        _crop_reason_text(crop, "reasons"),
                        _crop_reason_text(crop, "concerns"),
                    ])
                add_table(story, rows)

            if conditional:
                add_section(story, "10.2 Conditional candidates", styles)
                rows = [["Crop", "Score", "Supporting factors", "Factors to verify"]]
                for crop in conditional:
                    rows.append([
                        str(crop.get("crop", "Unknown")),
                        str(crop.get("score", "N/A")),
                        _crop_reason_text(crop, "reasons"),
                        _crop_reason_text(crop, "concerns"),
                    ])
                add_table(story, rows)

            if rejected:
                add_section(story, "10.3 Not recommended by current screening", styles)
                rows = [["Crop", "Score", "Reasons requiring attention"]]
                for crop in rejected:
                    rows.append([
                        str(crop.get("crop", "Unknown")),
                        str(crop.get("score", "N/A")),
                        _crop_reason_text(crop, "concerns"),
                    ])
                add_table(story, rows)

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
        topMargin=22 * mm,
        bottomMargin=22 * mm,
        title="Smart Agricultural Land Survey Report",
        author="Smart Agricultural Land Survey System"
    )

    document.build(
        story,
        onFirstPage=page_decoration,
        onLaterPages=page_decoration
    )

    return str(output_path.resolve())