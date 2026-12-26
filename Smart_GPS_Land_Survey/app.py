import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path

from modules.database import (
    initialize_database,
    get_all_surveys,
    get_survey_details,
)
from modules.serial_client import get_available_ports
from modules.survey_service import import_completed_survey
from modules.map_generator import generate_land_map
from modules.report_service import generate_complete_survey_report


st.set_page_config(
    page_title="Smart Agricultural Land Survey",
    page_icon="🌾",
    layout="wide",
)

initialize_database()

st.markdown("""
<style>
.main-title {font-size: 32px; font-weight: 700; color: #1976D2;}
.subtitle {color: #777; font-size: 16px;}
</style>
""", unsafe_allow_html=True)


def show_survey(survey_id):
    data = get_survey_details(survey_id)
    if not data:
        st.error("Survey record not found.")
        return

    survey = data["survey"]
    points = data["points"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Area (m²)", f'{survey["area_sq_m"]:.2f}')
    c2.metric("Area (acres)", f'{survey["area_acres"]:.4f}')
    c3.metric("Perimeter (m)", f'{survey["perimeter_m"]:.2f}')
    c4.metric("GPS points", survey["total_points"])

    st.caption(
        f'ID: {survey["survey_id"]} | Date: {survey["survey_date"]} | '
        f'Source: {survey["data_source"]}'
    )

    st.subheader("Agricultural land boundary")
    try:
        Path("maps").mkdir(exist_ok=True)
        map_path = generate_land_map(
            points,
            output_file=f'maps/{survey_id}_boundary.html',
            survey_summary=survey,
        )
        components.html(
            Path(map_path).read_text(encoding="utf-8"),
            height=560,
            scrolling=True,
        )
    except Exception as exc:
        st.warning(f"Interactive map unavailable: {exc}")

    st.subheader("GPS coordinate details")
    st.dataframe(points, use_container_width=True, hide_index=True)

    st.info(
        "Preliminary GPS area estimate only; this is not an official "
        "cadastral or legally certified survey."
    )


st.sidebar.title("🌾 Land Survey System")
st.sidebar.caption("GPS-Based Agricultural Land Survey")
page = st.sidebar.radio(
    "MAIN MENU",
    ["Dashboard", "New Survey", "Survey History", "Reports", "About Project"],
)
st.sidebar.caption("Version 1.2")


if page == "New Survey":
    st.title("USB GPS Survey Import")
    st.write("Receive a completed ESP32 survey through USB Serial.")

    ports = get_available_ports()
    if not ports:
        st.error("No serial device detected. Connect the ESP32 using USB.")
        st.stop()

    labels = {
        f'{p["device"]} — {p["description"]}': p["device"]
        for p in ports
    }
    label = st.selectbox("ESP32 COM port", list(labels))
    selected_port = labels[label]

    st.warning(
        "Close Arduino Serial Monitor/Plotter first. Click the button below "
        "to open the serial connection, then operate START, MARK and FINISH. "
        "Keep the USB cable connected."
    )

    if st.button("Connect and wait for completed survey", type="primary"):
        try:
            with st.spinner(
                "Listening for a completed survey (up to 5 minutes)..."
            ):
                result = import_completed_survey(selected_port)

            st.session_state["last_imported_survey"] = result["survey_id"]
            st.success(
                f'Survey {result["survey_id"]} saved; acknowledgement sent.'
            )
            st.rerun()
        except Exception as exc:
            st.error(f"Survey import failed: {type(exc).__name__}: {exc}")

    last_id = st.session_state.get("last_imported_survey")
    if last_id:
        st.divider()
        st.subheader("Last imported survey")
        show_survey(last_id)
    st.stop()


if page == "Survey History":
    st.title("Survey History")
    surveys = get_all_surveys()
    if not surveys:
        st.info("No completed surveys are stored yet.")
        st.stop()

    st.dataframe(surveys, use_container_width=True, hide_index=True)
    selected_id = st.selectbox(
        "Select survey to view",
        [row["survey_id"] for row in surveys],
    )
    show_survey(selected_id)
    st.stop()


if page == "Reports":
    st.title("Complete Agricultural Survey Report")
    surveys = get_all_surveys()
    if not surveys:
        st.info("No saved survey is available. Import an actual field survey first.")
        st.stop()

    selected_id = st.selectbox(
        "Select saved survey",
        [row["survey_id"] for row in surveys],
    )

    st.subheader("Manual soil information")
    st.caption(
        "Enter values only when supported by field observations or a soil "
        "laboratory report. Leave unavailable values blank."
    )

    with st.form("report_inputs"):
        soil_type = st.text_input("Soil type (e.g. black soil, red soil)")
        soil_ph_text = st.text_input("Soil pH (optional)")
        drainage = st.selectbox(
            "Soil drainage",
            ["", "good", "moderate", "poor"],
        )
        soil_source = st.text_input(
            "Soil information source (lab report / field observation)"
        )
        irrigation_choice = st.selectbox(
            "Irrigation availability",
            ["Not verified", "Available", "Unavailable"],
        )
        water_choice = st.selectbox(
            "Water availability",
            ["Not verified", "Available", "Unavailable"],
        )
        water_source = st.text_input("Reported water source")
        seasonal_availability = st.text_input("Seasonal water availability")
        run_online = st.checkbox(
            "Run online geographic, terrain, climate and satellite analyses",
            value=True,
        )
        submitted = st.form_submit_button(
            "Generate complete survey report",
            type="primary",
        )

    if submitted:
        soil = {}
        if soil_type.strip():
            soil["soil_type"] = soil_type.strip()
        if soil_ph_text.strip():
            try:
                soil["ph"] = float(soil_ph_text)
            except ValueError:
                st.error("Soil pH must be numeric.")
                st.stop()
        if drainage:
            soil["drainage"] = drainage
        if soil_source.strip():
            soil["source"] = soil_source.strip()
        if irrigation_choice != "Not verified":
            soil["irrigation_available"] = irrigation_choice == "Available"

        water_observations = {
            "water_available": (
                None if water_choice == "Not verified"
                else water_choice == "Available"
            ),
            "irrigation_available": (
                None if irrigation_choice == "Not verified"
                else irrigation_choice == "Available"
            ),
            "water_source": water_source.strip() or "Not provided",
            "seasonal_availability": (
                seasonal_availability.strip() or "Not assessed"
            ),
        }

        # Agricultural scoring requires complete verified soil inputs.
        missing_soil = [
            key for key in ("soil_type", "ph", "drainage", "irrigation_available")
            if soil.get(key) in (None, "")
        ]
        if missing_soil:
            st.warning(
                "Crop suitability screening will be omitted until these "
                "inputs are available: " + ", ".join(missing_soil)
            )

        try:
            with st.spinner(
                "Running available analyses and generating the PDF. "
                "Online data requests may take a few minutes."
            ):
                result = generate_complete_survey_report(
                    selected_id,
                    soil=soil or None,
                    water_observations=water_observations,
                    include_online_analysis=run_online,
                )

            st.success("PDF report generated.")
            st.session_state["last_report_path"] = result["pdf_path"]
            st.session_state["last_report_id"] = selected_id

            status = result["analysis_status"]
            if status["errors"]:
                st.warning("Some online analyses were unavailable:")
                for error in status["errors"]:
                    st.write(f"- {error}")
            if not result["agriculture"]:
                st.info(
                    "Crop screening was not performed because verified soil, "
                    "climate or terrain inputs were incomplete."
                )

        except Exception as exc:
            st.error(f"Report generation failed: {type(exc).__name__}: {exc}")

    report_path = st.session_state.get("last_report_path")
    if (
        report_path
        and st.session_state.get("last_report_id") == selected_id
        and Path(report_path).exists()
    ):
        st.download_button(
            "Download PDF report",
            data=Path(report_path).read_bytes(),
            file_name=Path(report_path).name,
            mime="application/pdf",
        )
    st.stop()


if page == "About Project":
    st.title("About the Project")
    st.markdown("""
**Smart GPS-Based Agricultural Land Surveying and Area Estimation System**

The ESP32 and GPS receiver capture manually marked agricultural plot
boundary points. The desktop application validates and stores those points,
calculates estimated area and perimeter, displays a boundary map, and can
prepare a report using available geographic, terrain, climate and manually
entered agricultural information.

**Important limitations**
- GPS area and perimeter are preliminary estimates, not cadastral measurements.
- OpenStreetMap, satellite and climate information depend on external data
  availability and coverage.
- SRTM 30 m elevation data is not a plot-level engineering survey.
- Soil data must come from verified field observations or laboratory testing.
- Crop recommendations are preliminary screening, not agronomic guarantees.
""")
    st.stop()


# DASHBOARD
st.markdown(
    '<div class="main-title">🌾 Smart Agricultural Land Survey</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="subtitle">GPS-Based Land Surveying and Area Estimation System</div>',
    unsafe_allow_html=True,
)
st.divider()

surveys = get_all_surveys()
if not surveys:
    st.info(
        "No actual field surveys are stored yet. Use New Survey to import "
        "a completed ESP32 survey. Sample/terrace coordinates are not loaded."
    )
    st.stop()

latest = surveys[0]
st.subheader("Latest saved survey")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Area (m²)", f'{latest["area_sq_m"]:.2f}')
c2.metric("Area (acres)", f'{latest["area_acres"]:.4f}')
c3.metric("Perimeter (m)", f'{latest["perimeter_m"]:.2f}')
c4.metric("GPS points", latest["total_points"])

st.caption(f'Latest survey: {latest["survey_id"]} | {latest["survey_date"]}')
st.subheader("Recent surveys")
st.dataframe(surveys[:10], use_container_width=True, hide_index=True)
show_survey(latest["survey_id"])
