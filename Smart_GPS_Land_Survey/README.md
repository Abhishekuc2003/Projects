# Smart GPS-Based Agricultural Land Surveying and Area Estimation System

**Project type:** ESP32-based GPS data acquisition + Python/Streamlit desktop application  
**Primary purpose:** Record an agricultural plot boundary, estimate its area and perimeter, store the survey, visualize the boundary, and generate a preliminary agricultural land assessment report.

> **Customer and operator notice:** This system provides preliminary GPS-based estimates. It is not a cadastral, legal, revenue, or government land survey instrument. Results depend on GPS reception, point placement, map/data coverage, and external data services. Do not use its output alone for land ownership, legal boundaries, loans, compensation, or other high-stakes decisions.

---

## 1. Project overview

The Smart GPS-Based Agricultural Land Surveying and Area Estimation System is designed to help a user capture the boundary of an agricultural plot using a portable ESP32 device and a GPS receiver. The captured coordinates are transferred to a Windows computer through USB serial communication. A Python application validates the coordinates, calculates the approximate land area and perimeter, stores the survey in a local SQLite database, displays the plot boundary, and can prepare a PDF report.

The project combines:

- **Embedded hardware:** ESP32, GPS receiver, OLED display, push buttons and buzzer.
- **Desktop software:** Python and Streamlit.
- **Geospatial processing:** GPS coordinate validation, WGS84 geodesic area calculation and map generation.
- **Local storage:** SQLite database.
- **Reporting and analysis:** PDF generation, terrain/climate/geographic information and preliminary crop screening, subject to available data and configured modules.

### Intended users

- Agricultural field survey operators.
- Farmers and agricultural service providers.
- Students and educational institutions.
- Demonstration and prototype users.
- Developers maintaining or extending the system.

---

## 2. How the system works

The workflow is divided into two parts.

### 2.1 Field data collection

1. Connect the ESP32 survey device to a computer using a USB data cable.
2. Power the device and allow the GPS receiver to acquire a valid satellite fix.
3. Start a new survey using the device's START button.
4. Walk to a plot boundary corner and press MARK to record a GPS point.
5. Repeat at each boundary corner, in boundary order.
6. Record between **3 and 10 boundary points**.
7. Press FINISH after recording the final point.
8. The ESP32 prepares a completed survey message and sends it to the computer through USB serial.

The device is intended for manual point capture. It does not automatically trace the boundary while the operator walks.

### 2.2 Desktop processing

1. The Streamlit application detects available serial ports.
2. The operator selects the ESP32 COM port and starts the import process.
3. The Python serial client waits for a completed survey message.
4. The incoming survey ID and GPS points are validated.
5. The application calculates area and perimeter from the ordered boundary points.
6. The completed survey and its points are saved in SQLite.
7. Only after a successful database save does the software send an acknowledgement to the ESP32.
8. Saved surveys can be reviewed and used to generate reports.

**Important:** Start the computer-side import/listening process before beginning or finishing the device survey, as instructed by the application. Keep the USB cable connected until the import completes.

---

## 3. System architecture

```text
                 FIELD DEVICE
        +---------------------------+
        |          ESP32            |
        |                           |
        |  GPS receiver (NEO-6M)     |
        |  OLED status display      |
        |  START / MARK / FINISH    |
        |  Buzzer feedback          |
        +-------------+-------------+
                      |
                 USB Serial
                 JSON Lines
                      |
                      v
              PYTHON APPLICATION
        +---------------------------+
        | Serial communication      |
        | Message validation        |
        | GPS point processing      |
        | Area / perimeter          |
        +-------------+-------------+
                      |
             +--------+--------+
             |                 |
             v                 v
        SQLite database    Geospatial modules
             |             Map / terrain /
             |             climate / water
             v                 |
        Survey history         v
                       PDF report generation
                              |
                              v
                         User download
```

### Main data flow

- ESP32 captures GPS points.
- Serial client receives the completed survey.
- Survey service converts the incoming message into the application's point format.
- Area calculator calculates area and perimeter.
- Database module stores survey metadata and GPS points.
- Report service retrieves saved survey data and coordinates the optional analysis modules.
- PDF generator assembles the final report.

---

## 4. Hardware requirements

The reference hardware design uses the following components. Confirm the exact board and breakout-board specifications before wiring.

| Component | Purpose |
|---|---|
| ESP32 DevKit V1 | Main microcontroller |
| NEO-6M GPS module | Receives latitude and longitude |
| SSD1306 128 × 64 OLED | Displays device and GPS status |
| START push button | Starts a survey |
| MARK push button | Records a boundary point |
| FINISH push button | Completes the survey |
| Buzzer | Provides audible feedback |
| USB data cable | Power, programming and serial data transfer |
| Breadboard / PCB and jumper wires | Electrical connections |
| Suitable power source | Powers the device |

### 4.1 Reference ESP32 pin mapping

| Device connection | ESP32 pin |
|---|---:|
| GPS TX | GPIO 16 (UART2 RX) |
| GPS RX | GPIO 17 (UART2 TX, optional) |
| OLED SDA | GPIO 21 |
| OLED SCL | GPIO 22 |
| START button | GPIO 25 |
| MARK button | GPIO 26 |
| FINISH button | GPIO 27 |
| Buzzer control | GPIO 18 |
| Common ground | GND |

Buttons in the reference design use the ESP32 internal pull-up arrangement and are connected between their GPIO input and GND.

**Electrical safety notes**

- Check the pin definitions in the supplied `.ino` firmware before connecting hardware. Firmware pin assignments are authoritative.
- Check the voltage requirements of the exact GPS and OLED breakout boards. Do not assume every module accepts 3.3 V or 5 V on every pin.
- Connect all module grounds to a common ground.
- Do not drive a buzzer directly from a GPIO if its current exceeds the ESP32 pin's safe output capability. Use a suitable transistor driver and protection components where required.
- Do not connect or disconnect wiring while the circuit is powered.
- Use a proper USB **data** cable. Some USB cables provide charging only and cannot transfer serial data.

### 4.2 GPS reception

GPS reception normally requires an open view of the sky. Buildings, roofs, trees, walls, weather and antenna placement can reduce reception quality.

Before recording plot points:

- Take the device outdoors.
- Keep the GPS antenna in a suitable orientation.
- Wait for a valid GPS fix.
- Check the displayed GPS status and satellite information.
- Do not record a boundary point when the device reports invalid GPS data.

An indoor test may correctly show zero satellites, invalid GPS status or no captured points. This is not by itself evidence of a faulty device.

---

## 5. Software requirements

The documented development environment for this project includes:

| Software | Purpose |
|---|---|
| Windows 10 / Windows 11 | Reference desktop operating system |
| Python 3.12.x | Application runtime |
| Visual Studio Code | Recommended code editor |
| Arduino IDE 2.x | ESP32 firmware compilation and upload |
| ESP32 board support package | Arduino IDE support for ESP32 |
| USB-to-UART driver | Allows Windows to detect the ESP32 serial interface |
| Git (optional) | Source-code version control |

The project has been developed using Python 3.12.10. Other Python versions may work, but the customer should use the tested version first.

### Internet requirements

The following operations can run locally:

- ESP32 USB serial communication.
- GPS point validation.
- Area and perimeter calculation.
- SQLite database operations.
- Local survey history.

Internet access is normally required for external online datasets and map tiles, such as satellite imagery, geographic feature lookup, elevation/terrain data and historical climate information. External services may impose rate limits, availability restrictions or usage terms.

If an online service is unavailable, its report section may be unavailable. The application should not replace missing real-world data with invented values.

---

## 6. Project folder structure

The following is the recommended clean structure. The actual folder names and optional files may vary slightly between project packages.

```text
Smart_GPS_Land_Survey/
│
├── app.py                         # Streamlit application entry point
├── config.py                      # Application configuration, if used
├── requirements.txt               # Python package dependencies
│
├── data/
│   └── surveys.db                 # SQLite database (created/used by app)
│
├── modules/
│   ├── __init__.py
│   ├── agriculture_analysis.py    # Agricultural suitability and crop screening
│   ├── area_calculator.py         # Area and perimeter calculations
│   ├── climate_analysis.py        # Historical climate data analysis
│   ├── data_processor.py          # GPS data extraction/normalization
│   ├── database.py                # SQLite database operations
│   ├── esp32_client.py            # ESP32 network client, if Wi-Fi fallback is used
│   ├── geographic_analysis.py     # Nearby mapped geographic/water features
│   ├── map_generator.py           # Interactive land-boundary map
│   ├── map_service.py             # Map-related service functions
│   ├── pdf_generator.py           # PDF report layout and generation
│   ├── report_generator.py        # Retain only if referenced by the current app
│   ├── report_service.py          # Coordinates report analysis and PDF generation
│   ├── satellite_export.py        # Satellite image export
│   ├── satellite_map.py            # Satellite map functions
│   ├── serial_client.py           # USB serial communication
│   ├── survey_service.py          # Survey import, calculation, save and ACK
│   ├── terrain_analysis.py        # Elevation and terrain analysis
│   └── water_analysis.py          # Water resource / irrigation assessment
│
├── tests/                          # Automated and manual test scripts
│   ├── __init__.py
│   └── test_*.py
│
├── firmware/
│   └── SmartLandSurvey_ESP32.ino  # ESP32 firmware source
│
├── maps/                           # Generated maps and image outputs
├── reports/                        # Generated PDF reports
├── backup_old_versions/            # Archived source backups (not required to run)
└── venv/                            # Local Python virtual environment (do not distribute)
```

**Folder notes**

- `data/` stores the SQLite database. Keep the database file when retaining customer survey records.
- `modules/` contains the Python application modules.
- `tests/` contains test scripts. These are useful for maintenance but are not required for normal customer operation.
- `firmware/` contains the Arduino/ESP32 source code.
- `maps/` and `reports/` are output folders. They can usually be recreated by the application.
- `backup_old_versions/` is an archive, not part of the runtime.
- `venv/` is machine-specific. Do not copy a development computer's virtual environment to another computer.

Do not remove a module just because its name appears unused. First check imports and run the application and tests. In particular, confirm whether `app.py` imports `report_generator.py` or `report_service.py` before archiving either one.

---

## 7. Downloading and extracting the project

The customer should receive the complete project source package from the supplier.

1. Download the supplied project ZIP file.
2. Open the Windows Downloads folder.
3. Right-click the ZIP file and select **Extract All**.
4. Choose a simple location, for example:

   ```text
   C:\Smart_GPS_Land_Survey
   ```

5. Confirm that the extracted folder contains `app.py`, `requirements.txt`, `modules/` and the firmware source.
6. Do not run the application from inside the ZIP file.
7. Avoid folder names containing unusual characters. A short path without special characters is recommended.

If the project is supplied through a repository instead of a ZIP, download/clone the approved release and use the release's README and version information.

---

## 8. Install Python

1. Install Python 3.12.x from the official Python website.
2. During Windows installation, enable **Add Python to PATH**.
3. Complete the installation.
4. Open PowerShell.
5. Verify Python:

   ```powershell
   python --version
   ```

Expected version:

```text
Python 3.12.x
```

If `python` is not recognized, reopen the terminal after installation or correct the Windows PATH configuration.

---

## 9. Open the project in Visual Studio Code

1. Install Visual Studio Code.
2. Start VS Code.
3. Select **File → Open Folder**.
4. Select the extracted `Smart_GPS_Land_Survey` folder.
5. Open **Terminal → New Terminal**.
6. Confirm that the terminal is located in the project root, the folder containing `app.py`.

Example:

```powershell
cd C:\Smart_GPS_Land_Survey
```

The commands in this guide should normally be run from the project root.

---

## 10. Create a Python virtual environment

A virtual environment isolates the project's Python packages from other Python applications on the computer.

In the VS Code PowerShell terminal, run:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this in the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\venv\Scripts\Activate.ps1
```

When activated, the terminal prompt normally displays `(venv)`.

### Update pip

```powershell
python -m pip install --upgrade pip
```

---

## 11. Install project dependencies

Confirm that `requirements.txt` is present in the project root.

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

The project dependency list may include packages for:

- Streamlit – browser-based application interface.
- PySerial – USB serial communication with ESP32.
- Pandas and NumPy – data processing.
- Folium and Streamlit-Folium – interactive maps.
- PyProj – geodesic and coordinate calculations.
- Shapely – geographic geometry operations.
- Requests – external data/API requests.
- ReportLab – PDF report generation.
- Matplotlib and Pillow – charts and image handling.

The exact installed packages and versions are defined by the supplied `requirements.txt`. Do not install arbitrary package versions if the project release includes a tested dependency file.

### Verify important packages

```powershell
python -c "import streamlit, serial, pyproj, shapely, reportlab; print('Core dependencies imported successfully')"
```

If an import fails, read the error and install or repair the corresponding package inside the activated virtual environment.

---

## 12. Configure the ESP32 development environment

This section is for compiling and uploading the device firmware. If the customer receives a pre-programmed ESP32 device, this step may only be needed for firmware updates or repairs.

### 12.1 Install Arduino IDE

1. Install Arduino IDE 2.x.
2. Open Arduino IDE.
3. Open **File → Preferences**.
4. Locate **Additional Boards Manager URLs**.
5. Add the official Espressif ESP32 board package URL from Espressif's Arduino-ESP32 installation instructions.
6. Open **Tools → Board → Boards Manager**.
7. Search for `esp32`.
8. Install the Espressif Systems ESP32 platform.

Use the official Espressif documentation for the current board package URL and installation instructions. Do not use an unverified third-party package.

### 12.2 Install required Arduino libraries

Open **Sketch → Include Library → Manage Libraries** and install the libraries required by the supplied firmware.

The reference hardware commonly uses libraries for:

- NEO-6M GPS parsing (for example, TinyGPSPlus).
- SSD1306 OLED display (for example, Adafruit SSD1306).
- Adafruit GFX graphics support, if required by the OLED library.

The exact `#include` statements in the supplied `.ino` file determine which libraries are required. Install compatible versions and resolve any missing-library messages shown by Arduino IDE.

### 12.3 Select the ESP32 board and port

1. Connect the ESP32 to the computer with a USB data cable.
2. Open **Tools → Board** and select the exact ESP32 board variant used by the hardware.
3. Open **Tools → Port** and select the COM port that appears when the ESP32 is connected.
4. If no port appears, check the USB cable, Device Manager and the USB-to-UART driver required by the board.

### 12.4 Compile and upload firmware

1. Open the supplied `SmartLandSurvey_ESP32.ino` file.
2. Confirm the firmware pin definitions match the physical wiring.
3. Select the correct ESP32 board and COM port.
4. Click **Verify** (compile).
5. Correct any missing library or compilation errors.
6. Click **Upload**.
7. Wait for the upload to complete.
8. Restart the ESP32 if required by the board.

Do not change the serial message format, survey ID handling or acknowledgement protocol unless the Python serial client is updated to match.

---

## 13. USB serial connection and communication protocol

The reference Python serial client uses:

| Setting | Reference value |
|---|---|
| Transport | USB serial |
| Baud rate | 115200 |
| Completed-survey prefix | `SURVEY_JSON:` |
| Acknowledgement format | `ACK:<survey_id>` followed by newline |
| Maximum boundary points | 10 |
| Minimum boundary points | 3 |

### 13.1 Completed survey message

The ESP32 sends one JSON object per line, preceded by the `SURVEY_JSON:` prefix. The message contains a survey type, unique survey ID, point count and ordered GPS points.

Illustrative message structure (not real survey coordinates):

```text
SURVEY_JSON:{"type":"survey_complete","survey_id":"DEVICE_GENERATED_ID","point_count":3,"points":[{"point":1,"latitude":0.0,"longitude":0.0,"hdop":1.2,"satellites":8},{"point":2,"latitude":0.0,"longitude":0.0,"hdop":1.3,"satellites":8},{"point":3,"latitude":0.0,"longitude":0.0,"hdop":1.1,"satellites":9}]}
```

The zero coordinates above are placeholders to explain the structure. They are **not valid field-survey data** and must never be imported or used in a customer report.

### 13.2 Acknowledgement and safe storage

The intended import sequence is:

1. Receive a valid completed survey message.
2. Validate the message and point sequence.
3. Calculate the land area and perimeter.
4. Save the survey to SQLite.
5. Send `ACK:<survey_id>` only after the database save succeeds.

This sequence helps prevent the ESP32 from clearing its stored survey before the computer has saved it.

### 13.3 COM port conflicts

Only one application can normally own the serial port at a time.

Before importing a survey:

- Close Arduino IDE Serial Monitor.
- Close Arduino IDE Serial Plotter.
- Close any other terminal or program using the ESP32 COM port.
- Keep the ESP32 connected.
- Select the correct COM port in the Streamlit application.

If Windows reports **Access is denied**, another program may already be using the port. Close that program and retry.

---

## 14. Start the Streamlit application

Make sure:

- The terminal is in the project root.
- The virtual environment is activated.
- Dependencies have been installed.
- The required source modules are present.

Run:

```powershell
python -m streamlit run app.py
```

Streamlit normally displays a local address similar to:

```text
http://localhost:8501
```

Open the displayed address in a web browser on the same computer.

To stop the application, return to the terminal and press:

```text
Ctrl + C
```

If port 8501 is already in use, stop the other Streamlit process or use another port:

```powershell
python -m streamlit run app.py --server.port 8502
```

---

## 15. Operating the application

The exact page names and controls depend on the supplied application release. The following describes the intended workflow.

### 15.1 Dashboard

The dashboard is the main overview page. Depending on the current release and saved survey data, it may show survey summaries, boundary maps, coordinates and calculated measurements.

A new installation may show no survey records until the first field survey has been imported.

### 15.2 New Survey / USB GPS Survey Import

1. Connect the ESP32 by USB.
2. Open the New Survey page.
3. Confirm that a COM port is listed.
4. Select the COM port corresponding to the ESP32.
5. Start the import/listening action in the application.
6. Operate the ESP32 outdoors and capture the boundary points.
7. Press FINISH on the device.
8. Wait for the application to receive, validate and save the survey.
9. Confirm that the application reports successful import and acknowledgement.

Do not disconnect the USB cable during transfer.

### 15.3 Survey History

Open Survey History to view previously saved survey records. The database stores survey metadata and associated GPS points.

### 15.4 Reports

Select a saved survey and use the report workflow provided by the installed application. If online analysis is enabled, the application may request external geographic, terrain, climate or satellite data.

Enter soil and water observations only when they are known and supported by field observations or test results. Do not guess soil pH, soil type, drainage or irrigation conditions.

Generate the PDF and review all sections before sharing it with a customer.

### 15.5 About Project

The About Project page, if included in the supplied release, provides a brief explanation of the system and its purpose.

---

## 16. Surveying procedure in the field

For reliable field operation, follow a consistent procedure.

### Before going to the plot

- Charge or prepare the device power source.
- Inspect the GPS antenna, OLED, buttons and buzzer.
- Confirm the USB cable and laptop are available.
- Confirm the laptop can detect the ESP32.
- Ensure the application and database are working.
- Make sure the plot can be walked safely and boundary corners can be identified.

### At the plot

1. Move to the first identifiable boundary corner.
2. Place the device in a stable position with a clear view of the sky.
3. Wait for a valid GPS fix.
4. Start the survey.
5. Press MARK to capture the first corner.
6. Move to the next boundary corner in order.
7. Wait for a stable fix and press MARK.
8. Repeat until all corners have been recorded.
9. Record at least 3 and no more than 10 points.
10. Return to the starting boundary area if appropriate, then press FINISH according to the device workflow.
11. Import the completed survey through the laptop application.

### Field accuracy recommendations

- Capture points at actual plot boundary corners, not at convenient nearby locations.
- Maintain the same boundary order while recording.
- Avoid recording while moving.
- Allow the GPS position to stabilize before marking a point.
- Avoid placing the GPS antenna close to buildings, vehicles or other obstructions.
- Re-survey if a point is clearly misplaced or GPS reception was poor.
- Keep a field notebook or independent record of the boundary for cross-checking.

The number of points is limited by the current firmware and software validation. Do not assume the device automatically records every bend between marked corners.

---

## 17. Area and perimeter calculation

The software uses the ordered latitude/longitude boundary points to construct a polygon. The area calculation uses the WGS84 geodetic model through the Python geospatial library.

The application reports area in:

- Square metres (m²)
- Hectares (ha)
- Acres

It also reports the boundary perimeter in metres.

### Important calculation limitations

- The calculation depends on correct point placement and point order.
- Too few points may oversimplify an irregular plot.
- Incorrectly ordered points can create a self-crossing polygon and invalid results.
- GPS errors directly affect the calculated area and perimeter.
- Dense vegetation, buildings and poor satellite geometry can reduce GPS quality.
- The result is an estimate and is not a substitute for a certified land survey.

---

## 18. Database and customer data

The application uses SQLite for local storage.

Default database location:

```text
data/surveys.db
```

The database module creates the database directory when needed and initializes the survey tables.

The main records include:

- Survey ID.
- Survey date.
- Number of boundary points.
- Calculated area and perimeter.
- Data source.
- Survey status.
- Individual point number.
- Latitude and longitude.
- GPS quality fields such as HDOP and satellite count, when provided.

### Data backup

Before updating the software or moving the application to another computer:

1. Stop the Streamlit application.
2. Copy `data/surveys.db` to a secure backup location.
3. Copy any customer-specific configuration and required survey files.
4. Verify the backup copy exists and is readable.

Do not delete the database when updating the Python source code.

### Customer privacy

Survey coordinates and reports may reveal sensitive property information. The operator/customer should:

- Restrict access to the computer and database.
- Store backups securely.
- Share PDF reports only with authorized recipients.
- Avoid publishing raw coordinates without permission.
- Follow applicable data protection and retention requirements.

---

## 19. PDF reports and analysis modules

The report workflow can combine locally saved survey data with optional external datasets and manual observations.

Depending on the installed modules and successful data retrieval, the report may include:

- Survey identification and summary.
- GPS boundary coordinates.
- Land area and perimeter.
- Satellite imagery and land boundary.
- Nearby mapped water bodies or geographic features.
- Terrain, elevation and contour information.
- Historical climate and rainfall information.
- Manually supplied soil information.
- Water resource and irrigation assessment.
- Preliminary agricultural suitability.
- Preliminary crop screening/recommendations.
- Methodology, data sources and limitations.

### Data quality rules

- Missing data must be shown as unavailable, not fabricated.
- Soil values must come from a valid test or verified observation.
- External map and climate datasets may be incomplete or temporarily unavailable.
- A mapped water body is not proof that water is currently present, accessible or legally available.
- A crop screening score is not a guaranteed yield or profitability forecast.
- Review the generated report before delivering it to a customer.

### Water-resource mapping

Where enabled in the supplied release, geographic mapping is intended to identify mapped water features such as rivers, streams, dams, reservoirs, lakes and ponds within the configured search radius. Results depend on OpenStreetMap coverage and the geographic-analysis implementation in that release.

If the configured search radius is 50 km, this means the software searches mapped data around the surveyed plot according to its implemented spatial filtering. It does not guarantee that every local water body is mapped.

---

## 20. Testing and verification

The project may include test scripts under `tests/`. Keep these scripts for development, maintenance and troubleshooting.

Run the syntax compilation check from the project root:

```powershell
python -m compileall modules tests
```

If there are additional test scripts in the root folder, run the relevant scripts from the project root.

For a pytest-based test suite, if pytest is included in the development dependencies, run:

```powershell
python -m pytest -v
```

Do not assume all files named `test_*.py` are pytest tests. Some may be standalone scripts. Check each script's instructions and dependencies before using pytest.

### Suggested final acceptance checks

| Test | Expected result |
|---|---|
| Python environment | Python version is displayed |
| Dependency installation | Requirements install without unresolved errors |
| Module compilation | No syntax errors |
| Database initialization | SQLite database and required tables are available |
| ESP32 USB detection | Correct COM port appears |
| GPS reception outdoors | Valid fix and satellite information are displayed |
| Button operation | START, MARK and FINISH respond correctly |
| Point capture | 3–10 ordered points are recorded |
| Serial import | Completed survey is received |
| Data validation | Invalid coordinates or point sequences are rejected |
| Area calculation | Area and perimeter are produced for a valid polygon |
| Database save | Survey appears in Survey History |
| Duplicate handling | Existing survey ID is not silently saved as a second survey |
| Map generation | Boundary is displayed in the correct location |
| PDF generation | A new report is generated and can be opened |
| Online analysis | Available sections show source data; failures are clearly reported |

A successful syntax check alone does not prove that the hardware, GPS reception, external APIs or complete field workflow work correctly. Perform an actual outdoor field test before commercial delivery.

---

## 21. Troubleshooting

### Problem: `python` is not recognized

**Possible cause:** Python is not installed or is not on PATH.

**Action:**

1. Install Python 3.12.x.
2. Enable Add Python to PATH.
3. Close and reopen PowerShell.
4. Run `python --version`.

### Problem: `No module named ...`

**Possible cause:** Dependencies were not installed in the active virtual environment.

**Action:**

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Problem: PowerShell blocks virtual environment activation

**Action:**

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

This changes the execution policy only for the current PowerShell process.

### Problem: No ESP32 COM port appears

**Possible causes:**

- USB cable is charge-only.
- USB driver is missing.
- ESP32 is not powered.
- USB port or cable is faulty.

**Action:**

1. Try a known USB data cable.
2. Try another USB port.
3. Check Windows Device Manager under Ports (COM & LPT).
4. Install the appropriate USB-to-UART driver for the board.
5. Reconnect the ESP32 and check the port list again.

### Problem: `PermissionError` or COM port access denied

**Possible cause:** Another application is using the serial port.

**Action:**

1. Close Arduino Serial Monitor and Serial Plotter.
2. Close other serial terminals.
3. Stop any other application connected to the ESP32.
4. Restart the Streamlit app and retry.

### Problem: GPS invalid / zero satellites indoors

**Possible cause:** GPS signals are weak or unavailable indoors.

**Action:**

1. Take the device outdoors.
2. Keep the antenna facing the sky.
3. Wait for a valid fix.
4. Do not mark points until the GPS status is valid.

### Problem: No completed survey received

**Possible causes:**

- Import listening was not started.
- Incorrect COM port selected.
- USB disconnected.
- Firmware and Python serial protocols do not match.
- Survey was not finished on the ESP32.

**Action:**

1. Check the USB connection and COM port.
2. Confirm the application is waiting for the survey.
3. Finish the survey using the device.
4. Verify the firmware uses the expected baud rate and message prefix.
5. Check the serial protocol in the installed `serial_client.py`.

### Problem: Duplicate survey ID

**Possible cause:** The same completed survey was imported previously.

**Action:** Check Survey History before retrying. Do not edit the database manually to bypass duplicate protection. Follow the device's supported new-survey procedure.

### Problem: Map tiles or satellite imagery do not load

**Possible causes:**

- Internet connection is unavailable.
- External map provider is unavailable.
- Provider rate limits or access policies apply.

**Action:** Check the internet connection and retry later. A missing online map should not be interpreted as a missing land boundary or missing water body.

### Problem: PDF report is incomplete

**Possible causes:**

- A required analysis module failed.
- An external data service was unavailable.
- Manual soil or water information was not supplied.
- The selected survey is missing or incomplete.

**Action:**

1. Confirm the selected survey exists in Survey History.
2. Review application warnings and errors.
3. Check internet access for online analysis.
4. Enter only verified manual observations.
5. Generate a new report and inspect it before sharing.

### Problem: Database or survey history is missing

**Possible causes:**

- Application is being run from a different working directory.
- The `data/` folder or database was moved.
- The database file was replaced.

**Action:**

1. Start the application from the project root.
2. Confirm the path is `data/surveys.db`.
3. Restore the correct database backup if required.
4. Do not create a replacement empty database until the original has been checked.

---

## 22. Updating or reinstalling the project

Before updating:

1. Stop Streamlit.
2. Back up `data/surveys.db`.
3. Back up the ESP32 firmware source.
4. Keep customer-generated reports and any required map outputs.
5. Replace only the approved application source files.
6. Review `requirements.txt` and install updated dependencies.
7. Run the compilation and acceptance checks.
8. Test with the hardware before returning the system to operation.

Do not overwrite customer data with a sample database or test coordinates.

---

## 23. Preparing a customer delivery package

A customer release should contain:

- Current Python source code.
- `modules/` folder with all required modules.
- `requirements.txt`.
- ESP32 `.ino` firmware source.
- This README.
- Hardware wiring diagram and pin mapping.
- User operating instructions.
- Test/acceptance checklist.
- Version number and release date.
- Supplier support/contact details.

Do not include:

- `venv/` (the customer should create their own environment).
- `__pycache__/`.
- Temporary debug output.
- Old or conflicting backup modules in the active source folder.
- Personal survey data from another customer.
- Real customer coordinates used during development unless authorized.

Keep a separate secure backup of the release source and its matching firmware.

### Suggested release layout

```text
Smart_GPS_Land_Survey_Customer_Release/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── modules/
├── firmware/
│   └── SmartLandSurvey_ESP32.ino
├── tests/
├── data/
│   └── .gitkeep
├── maps/
│   └── .gitkeep
└── reports/
    └── .gitkeep
```

The database can be created automatically on first run if the database module initializes it. If customer records already exist, deliver them only with explicit authorization and secure handling.

---

## 24. Limitations and responsible use

1. GPS measurements are subject to positioning error and environmental conditions.
2. The number and placement of boundary points affect area and perimeter accuracy.
3. The system is not a legally certified cadastral survey instrument.
4. External geographic datasets may be incomplete, outdated or unavailable.
5. Satellite imagery availability and resolution depend on the provider.
6. Terrain/elevation outputs depend on the digital elevation model and its resolution.
7. Historical climate data is not a real-time weather station measurement at the plot.
8. Soil analysis is not automated unless a separately validated soil sensor or laboratory dataset is integrated.
9. Crop recommendations are preliminary screening outputs and require local agronomic validation.
10. Water mapping does not establish current availability, quality, ownership or legal access.
11. The customer should validate important results through field checks and qualified local professionals.

---

## 25. Technical reference

| Item | Reference |
|---|---|
| Application framework | Streamlit |
| Programming language | Python |
| Embedded controller | ESP32 |
| GPS module | NEO-6M reference hardware |
| Display | SSD1306 128 × 64 OLED |
| Primary data transfer | USB serial |
| Serial baud rate | 115200 |
| Serial message prefix | `SURVEY_JSON:` |
| Serial acknowledgement | `ACK:<survey_id>` |
| Local database | SQLite |
| Geodesic model | WGS84 |
| Map generation | Folium / geographic Python libraries |
| PDF generation | ReportLab |
| Supported boundary points | 3–10 |

---

## 26. First-run quick checklist

For a beginner setting up a fresh computer:

- [ ] Download and extract the project ZIP.
- [ ] Install Python 3.12.x.
- [ ] Install Visual Studio Code.
- [ ] Open the project root folder in VS Code.
- [ ] Open a terminal in the project root.
- [ ] Create the virtual environment.
- [ ] Activate the virtual environment.
- [ ] Upgrade pip.
- [ ] Install `requirements.txt`.
- [ ] Compile the Python modules.
- [ ] Install Arduino IDE and ESP32 board support if firmware upload is needed.
- [ ] Install firmware libraries required by the `.ino` file.
- [ ] Compile and upload the ESP32 firmware.
- [ ] Connect the ESP32 by USB.
- [ ] Confirm its COM port appears.
- [ ] Start Streamlit using `python -m streamlit run app.py`.
- [ ] Open the local browser address.
- [ ] Test GPS reception outdoors.
- [ ] Capture a real plot boundary.
- [ ] Import the completed survey.
- [ ] Confirm it appears in Survey History.
- [ ] Generate and review a PDF report.
- [ ] Back up the database and release files.

---

## 27. Project support and release information

Complete this section before giving the package to a customer.

| Field | Details |
|---|---|
| Product / Project name | Smart GPS-Based Agricultural Land Surveying and Area Estimation System |
| Software version | [Enter release version] |
| Firmware version | [Enter firmware version] |
| Release date | [Enter date] |
| Supplier / Developer | [Enter business or developer name] |
| Support email | [Enter support email] |
| Support phone | [Enter support phone] |
| Warranty / support terms | [Enter agreed terms] |

**End of documentation.**
