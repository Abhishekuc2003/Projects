# Environment Setup Guide
## Smart GPS-Based Agricultural Land Surveying and Area Estimation System

This guide explains how a new user can prepare a Windows computer, install the required software, open the project in Visual Studio Code, install Python dependencies, compile the ESP32 firmware, run the Streamlit application, and manually generate a PDF report from the VS Code PowerShell terminal.

**Audience:** Beginners and first-time users  
**Reference OS:** Windows 10 / Windows 11  
**Reference Python:** Python 3.12.x (the project was developed with Python 3.12.10)

---

# 1. Before you begin

## 1.1 What you need

| Requirement | Why it is needed |
|---|---|
| Windows computer | Runs the Python application |
| Internet connection | Downloads software and Python packages; online analysis also needs internet |
| Project ZIP/package | Contains the source code |
| Python 3.12.x | Runs the application |
| Visual Studio Code | Opens and manages the project |
| Arduino IDE 2.x | Compiles and uploads ESP32 firmware |
| ESP32 board | Captures GPS boundary points |
| USB data cable | Connects the ESP32 to the computer |
| GPS module and other hardware | Captures and displays field data |

If the ESP32 has already been programmed by the supplier, Arduino IDE is not required for ordinary daily operation. It is required when compiling, uploading or updating the firmware.

## 1.2 Important project folders

After extracting the project, the root folder should contain at least:

```text
Smart_GPS_Land_Survey/
│
├── app.py
├── requirements.txt
├── config.py                 # if included in the supplied release
├── modules/
├── data/
├── tests/                    # if included
├── firmware/                 # or the supplied .ino file location
├── maps/
└── reports/
```

**Important:** Run all commands in this guide from the project root—the folder containing `app.py` and `requirements.txt`. Do not run them from inside `modules`, `data`, or `tests`.

---

# 2. Download and extract the project

1. Download the project ZIP/package supplied by the developer.
2. Open Windows File Explorer and go to **Downloads**.
3. Right-click the ZIP file.
4. Select **Extract All**.
5. Choose a simple destination, for example:

   ```text
   C:\Smart_GPS_Land_Survey
   ```

6. Click **Extract**.
7. Open the extracted folder and check that `app.py`, `requirements.txt` and the `modules` folder are present.

Do not run the project from inside the ZIP file.

---

# 3. Install Python

1. Download Python 3.12.x from the official Python downloads page:

   https://www.python.org/downloads/

2. Run the installer.
3. On the first installation screen, select **Add Python to PATH**.
4. Select **Install Now**.
5. Wait for installation to finish.
6. Close any old PowerShell windows and open a new one.

## 3.1 Verify Python installation

Open PowerShell and run:

```powershell
python --version
```

Expected output will be similar to:

```text
Python 3.12.10
```

The exact patch number may differ.

Also verify pip:

```powershell
python -m pip --version
```

If Windows says that `python` is not recognized, reinstall Python and ensure **Add Python to PATH** is selected. Then reopen PowerShell.

---

# 4. Install Visual Studio Code

1. Download Visual Studio Code from:

   https://code.visualstudio.com/

2. Run the installer.
3. Complete the installation using the recommended options.
4. Start Visual Studio Code.

## 4.1 Recommended VS Code extension

1. Click the **Extensions** icon on the left.
2. Search for **Python**.
3. Install the Microsoft Python extension.
4. Optionally install the Microsoft Pylance extension if it is not installed automatically.

These extensions provide Python interpreter selection, code completion and editor support.

---

# 5. Open the project in VS Code

1. Open Visual Studio Code.
2. Select **File → Open Folder**.
3. Browse to:

   ```text
   C:\Smart_GPS_Land_Survey
   ```

4. Select the project folder and click **Select Folder**.
5. If VS Code asks whether you trust the authors of the files, confirm only if you trust the supplied project source.
6. In the Explorer panel, verify that `app.py` and `requirements.txt` are visible.

## 5.1 Open the VS Code terminal

From the top menu, select:

**Terminal → New Terminal**

A PowerShell terminal should open at the bottom of VS Code.

Check the current folder:

```powershell
Get-Location
```

The path should end with:

```text
Smart_GPS_Land_Survey
```

If it does not, change directory. Example:

```powershell
cd C:\Smart_GPS_Land_Survey
```

Check that the required files are present:

```powershell
dir
```

You should see `app.py`, `requirements.txt` and `modules`.

---

# 6. Create the Python virtual environment

A virtual environment keeps this project's Python libraries separate from other applications on the computer.

In the VS Code PowerShell terminal, run:

```powershell
python -m venv venv
```

This creates a folder named `venv` inside the project directory.

## 6.1 Activate the virtual environment

Run:

```powershell
.\venv\Scripts\Activate.ps1
```

After activation, the terminal prompt normally begins with:

```text
(venv)
```

### If PowerShell blocks activation

Run the following command in the current PowerShell terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then run activation again:

```powershell
.\venv\Scripts\Activate.ps1
```

This temporary policy change applies only to the current PowerShell process.

## 6.2 Upgrade pip

With the virtual environment active, run:

```powershell
python -m pip install --upgrade pip
```

---

# 7. Select the correct Python interpreter in VS Code

1. Press `Ctrl + Shift + P`.
2. Search for **Python: Select Interpreter**.
3. Select the interpreter inside the project virtual environment.
4. It should point to a path similar to:

   ```text
   .\venv\Scripts\python.exe
   ```

5. Open a new VS Code terminal if necessary.
6. Activate the environment again if the prompt does not show `(venv)`.

Verify the Python executable:

```powershell
python -c "import sys; print(sys.executable)"
```

The displayed path should point to the project's `venv` folder.

---

# 8. Install the project dependencies

Make sure the terminal is in the project root and the virtual environment is active.

Run:

```powershell
python -m pip install -r requirements.txt
```

Wait for installation to complete. This may take several minutes depending on internet speed.

The supplied `requirements.txt` is the authoritative list of project dependencies. It may include packages for:

- Streamlit – application interface.
- PySerial – USB serial communication.
- Pandas and NumPy – data handling.
- Folium and Streamlit-Folium – maps.
- PyProj and Shapely – geospatial calculations and geometry.
- Requests – online data requests.
- ReportLab – PDF generation.
- Matplotlib and Pillow – charts and images.

Do not install a separate set of arbitrary versions unless the developer's release instructions require them.

## 8.1 Verify important dependencies

Run:

```powershell
python -c "import streamlit, serial, pyproj, shapely, reportlab; print('Core dependencies installed successfully')"
```

Expected output:

```text
Core dependencies installed successfully
```

If an import error appears, check that the virtual environment is active and repeat the requirements installation.

---

# 9. Check the project source code

From the project root, compile the application modules:

```powershell
python -m compileall app.py modules
```

If the project includes a `tests` folder, compile it as well:

```powershell
python -m compileall app.py modules tests
```

A successful compile check should finish without Python syntax errors.

**Note:** Compilation checks syntax only. It does not test GPS reception, serial communication, online services, map accuracy or PDF content.

---

# 10. Prepare the data and output folders

The application uses a local SQLite database. The standard database location is:

```text
data\surveys.db
```

The database module is expected to initialize the database and create the required tables when the application or survey service calls its initialization function.

If the release package does not contain the `data` folder, create it:

```powershell
New-Item -ItemType Directory -Force -Path data
```

Create the output folders if they are not already present:

```powershell
New-Item -ItemType Directory -Force -Path maps
New-Item -ItemType Directory -Force -Path reports
```

These commands do not delete existing files.

**Do not replace an existing customer database with an empty database.** If the supplied package includes an existing `data\surveys.db`, preserve it and back it up before making changes.

---

# 11. Install Arduino IDE and ESP32 support

This section is needed if the ESP32 must be programmed or reprogrammed. If the device is already programmed and tested, proceed to the USB connection section.

## 11.1 Install Arduino IDE

1. Download Arduino IDE 2.x from:

   https://www.arduino.cc/en/software

2. Install and open Arduino IDE.
3. Connect the ESP32 using a USB data cable.

## 11.2 Install ESP32 board support

1. Open **File → Preferences**.
2. Find **Additional Boards Manager URLs**.
3. Add the official Espressif Arduino-ESP32 board package URL from Espressif's installation instructions:

   https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html

4. Click OK.
5. Open **Tools → Board → Boards Manager**.
6. Search for `esp32`.
7. Install **esp32 by Espressif Systems**.

## 11.3 Install firmware libraries

Open **Sketch → Include Library → Manage Libraries**.

Read the `#include` lines at the top of the supplied `.ino` firmware and install the corresponding libraries. The reference hardware may require libraries for:

- NEO-6M GPS parsing, such as TinyGPSPlus.
- SSD1306 OLED display, such as Adafruit SSD1306.
- Adafruit GFX, if required by the display library.

The actual firmware file determines the required libraries. If Arduino IDE reports a missing header, search Library Manager for that library and install a compatible version.

---

# 12. Compile and upload the ESP32 firmware

1. Locate the `.ino` file supplied with the project.
2. Open it in Arduino IDE.
3. Check that the pin definitions match the actual wiring.
4. Connect the ESP32 using a USB data cable.
5. Select the correct board under **Tools → Board**.
6. Select the ESP32 COM port under **Tools → Port**.
7. Click **Verify** to compile the firmware.
8. Resolve any missing-library or compile errors.
9. Click **Upload**.
10. Wait until Arduino IDE reports that the upload has completed.

Do not change the firmware serial protocol unless the Python serial client is changed to match it.

Reference serial settings used by the Python client:

| Setting | Value |
|---|---|
| Baud rate | `115200` |
| Completed survey prefix | `SURVEY_JSON:` |
| Acknowledgement | `ACK:<survey_id>` followed by newline |

---

# 13. Connect and check the ESP32 COM port

1. Connect the ESP32 to the computer.
2. Open VS Code PowerShell.
3. Ensure the virtual environment is active.
4. Run:

```powershell
python -c "from modules.serial_client import get_available_ports; print(get_available_ports())"
```

Example output:

```text
[{'device': 'COM5', 'description': 'USB-to-UART Bridge (COM5)'}]
```

The COM number may be different on another computer.

If no port appears:

- Try another USB data cable.
- Try another USB port.
- Check Windows Device Manager → Ports (COM & LPT).
- Install the correct USB-to-UART driver for the ESP32 board.
- Reconnect the ESP32.

**Close Arduino IDE Serial Monitor and Serial Plotter before using the Streamlit application.** They can prevent Python from opening the same COM port.

---

# 14. Run the application from VS Code PowerShell

Confirm that:

- The terminal is in the project root.
- The virtual environment is active.
- Dependencies are installed.
- `app.py` is present.

Run:

```powershell
python -m streamlit run app.py
```

Streamlit will display a local address, usually:

```text
http://localhost:8501
```

Open the address in a web browser.

To stop the application, return to the VS Code terminal and press:

```text
Ctrl + C
```

## 14.1 If port 8501 is already in use

Stop the other Streamlit process or start the application on another port:

```powershell
python -m streamlit run app.py --server.port 8502
```

---

# 15. First-time survey import procedure

1. Take the ESP32 device outdoors.
2. Keep the GPS antenna in a suitable position with a clear view of the sky.
3. Wait for a valid GPS fix.
4. Connect the ESP32 to the laptop using USB.
5. Start the Streamlit application.
6. Open the New Survey / USB GPS Survey Import page.
7. Select the ESP32 COM port.
8. Click the application's import/listening button before completing the survey.
9. Use the device START button to begin.
10. Move to each actual plot boundary corner and press MARK when the GPS fix is valid.
11. Capture between 3 and 10 boundary points in order.
12. Press FINISH.
13. Wait for the application to receive and save the completed survey.
14. Confirm the success message and check Survey History.

Do not use invented, terrace or demonstration coordinates as a real customer survey. Use actual GPS points captured at the agricultural plot.

Indoor testing may show invalid GPS status or zero satellites. This is expected when the GPS receiver cannot obtain a satellite fix.

---

# 16. Manually generate a PDF report from VS Code PowerShell

The project provides a report service that generates a PDF from a **survey already saved in the SQLite database**.

This is a manual command-line method. It does not require clicking the Reports page in Streamlit, but it does require:

- A completed survey saved in `data\surveys.db`.
- The virtual environment activated.
- Project dependencies installed.
- The report modules present.
- Internet access if online analysis is requested.

## 16.1 Step A — List saved surveys and find the Survey ID

In VS Code PowerShell, run:

```powershell
python -c "from modules.database import initialize_database, get_all_surveys; initialize_database(); print(get_all_surveys())"
```

The command displays the saved surveys.

Find the `survey_id` for the survey whose report you want to generate.

If the list is empty, import a real completed ESP32 field survey first. A PDF cannot be generated from a survey ID that does not exist in the database.

## 16.2 Step B — Generate the PDF using the interactive PowerShell command

Copy the complete block below into the VS Code PowerShell terminal. Replace nothing in the code; the command will ask for the Survey ID.

```powershell
@'
from modules.report_service import generate_complete_survey_report

survey_id = input("Enter the saved Survey ID: ").strip()

if not survey_id:
    raise SystemExit("Survey ID cannot be empty.")

result = generate_complete_survey_report(
    survey_id=survey_id,
    include_online_analysis=True
)

print("\nPDF report generated successfully.")
print("Survey ID:", result["survey_id"])
print("PDF location:", result["pdf_path"])

status = result.get("analysis_status", {})
errors = status.get("errors", [])

if errors:
    print("\nSome optional analysis steps were unavailable:")
    for error in errors:
        print("-", error)
    print("\nReview the PDF for sections marked unavailable.")
else:
    print("Optional analysis steps completed without reported errors.")
'@ | python
```

When prompted:

```text
Enter the saved Survey ID:
```

Paste the exact ID displayed by Step A and press Enter.

The report service saves the PDF under:

```text
reports\<SURVEY_ID>_complete_report.pdf
```

For example, if the saved survey ID is `SURVEY-ABC123`, the expected output filename is:

```text
reports\SURVEY-ABC123_complete_report.pdf
```

The command prints the actual full PDF path when it finishes.

## 16.3 Step C — Open the generated reports folder

Run:

```powershell
explorer .\reports
```

Double-click the generated PDF to open it.

## 16.4 Optional — Generate a report without online analysis

If internet access is unavailable, or you want a report using only the saved survey and locally available/manual information, use:

```powershell
@'
from modules.report_service import generate_complete_survey_report

survey_id = input("Enter the saved Survey ID: ").strip()

if not survey_id:
    raise SystemExit("Survey ID cannot be empty.")

result = generate_complete_survey_report(
    survey_id=survey_id,
    include_online_analysis=False
)

print("\nPDF report generated.")
print("PDF location:", result["pdf_path"])
print("Online analysis was disabled.")
'@ | python
```

Online geographic, terrain, climate and satellite sections will not be populated by this run. The PDF should identify unavailable information rather than inventing values.

## 16.5 Important notes about manual PDF generation

- The survey must already exist in SQLite.
- Use the exact saved survey ID.
- Do not use sample or placeholder coordinates for a customer report.
- Online data services can fail or return incomplete information.
- The report service records optional analysis errors in its returned status.
- Review the PDF before sharing it with a customer.
- If a report with the same survey ID already exists, a later generation may replace that output file. Copy the previous PDF elsewhere if it must be retained.

---

# 17. Common VS Code PowerShell commands

Run these from the project root.

| Task | Command |
|---|---|
| Show current folder | `Get-Location` |
| List files | `dir` |
| Change to project folder | `cd C:\Smart_GPS_Land_Survey` |
| Create virtual environment | `python -m venv venv` |
| Activate virtual environment | `.\venv\Scripts\Activate.ps1` |
| Upgrade pip | `python -m pip install --upgrade pip` |
| Install dependencies | `python -m pip install -r requirements.txt` |
| Check Python version | `python --version` |
| Check Python executable | `python -c "import sys; print(sys.executable)"` |
| Compile app and modules | `python -m compileall app.py modules` |
| Compile tests too | `python -m compileall app.py modules tests` |
| Check serial ports | `python -c "from modules.serial_client import get_available_ports; print(get_available_ports())"` |
| Initialize/list surveys | `python -c "from modules.database import initialize_database, get_all_surveys; initialize_database(); print(get_all_surveys())"` |
| Run Streamlit | `python -m streamlit run app.py` |
| Run Streamlit on port 8502 | `python -m streamlit run app.py --server.port 8502` |
| Open reports folder | `explorer .\reports` |
| Stop Streamlit | `Ctrl + C` |

---

# 18. Common problems and solutions

## 18.1 `python` is not recognized

Python may not be installed or may not be added to PATH.

- Install Python 3.12.x.
- Select **Add Python to PATH** during installation.
- Reopen PowerShell.
- Run `python --version`.

## 18.2 Virtual environment activation is blocked

Run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 18.3 `No module named ...`

Activate the project virtual environment and install dependencies:

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 18.4 Wrong Python interpreter selected

In VS Code:

1. Press `Ctrl + Shift + P`.
2. Select **Python: Select Interpreter**.
3. Select `.\venv\Scripts\python.exe`.
4. Open a new terminal.
5. Activate the environment if necessary.

## 18.5 COM port access denied

Close Arduino Serial Monitor, Serial Plotter and other serial applications. Then retry the import.

## 18.6 ESP32 not detected

Try a USB data cable, a different USB port and the appropriate USB-to-UART driver. Check Device Manager.

## 18.7 GPS shows invalid status indoors

Take the device outdoors and wait for a valid satellite fix. Do not capture real plot points until the fix is valid.

## 18.8 PDF generation says survey not found

List the database surveys again:

```powershell
python -c "from modules.database import get_all_surveys; print(get_all_surveys())"
```

Copy the exact `survey_id`. If there are no saved surveys, import a completed field survey before generating the PDF.

## 18.9 Online analysis is unavailable

Check the internet connection and retry. External services may be temporarily unavailable or rate-limited. The report can still be generated with unavailable sections clearly identified.

---

# 19. Recommended first-time setup sequence

For a new computer, use this order:

```powershell
# 1. Move into the project root
cd C:\Smart_GPS_Land_Survey

# 2. Create the virtual environment
python -m venv venv

# 3. Activate it
.\venv\Scripts\Activate.ps1

# 4. Upgrade pip
python -m pip install --upgrade pip

# 5. Install all project dependencies
python -m pip install -r requirements.txt

# 6. Compile application modules
python -m compileall app.py modules

# 7. Check that the ESP32 serial port can be detected
python -c "from modules.serial_client import get_available_ports; print(get_available_ports())"

# 8. Start the application
python -m streamlit run app.py
```

After the first real survey is imported, use the PDF-generation procedure in Section 16.

---

# 20. Customer handover checklist

Before handing over the system, the supplier/operator should confirm:

- [ ] Project ZIP extracts correctly.
- [ ] Python installs and version is verified.
- [ ] VS Code opens the project root.
- [ ] Virtual environment is created and activated.
- [ ] Dependencies install from `requirements.txt`.
- [ ] Python compilation check succeeds.
- [ ] ESP32 firmware compiles.
- [ ] ESP32 firmware uploads successfully.
- [ ] Hardware wiring matches the firmware pin mapping.
- [ ] Windows detects the ESP32 COM port.
- [ ] GPS obtains a valid outdoor fix.
- [ ] START, MARK and FINISH buttons work.
- [ ] Buzzer and OLED work.
- [ ] A real field survey with 3–10 points imports successfully.
- [ ] Survey is saved in SQLite.
- [ ] Survey History displays the saved survey.
- [ ] Area and perimeter values are produced.
- [ ] Map generation is checked.
- [ ] PDF report is generated from the saved survey ID.
- [ ] PDF opens and its contents are reviewed.
- [ ] Database backup is made.
- [ ] Customer receives this guide and the project support details.

A syntax check is not a substitute for an actual field test. Complete the hardware and GPS acceptance tests before commercial deployment.

---

# 21. Official software download references

Use official sources for software installers and documentation:

| Software | Official source |
|---|---|
| Python | https://www.python.org/downloads/ |
| Visual Studio Code | https://code.visualstudio.com/ |
| Arduino IDE | https://www.arduino.cc/en/software |
| Espressif Arduino-ESP32 installation | https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html |
| Streamlit documentation | https://docs.streamlit.io/ |
| PySerial documentation | https://pyserial.readthedocs.io/ |

---

# 22. Release and support information

Complete these fields before distributing the guide to a customer.

| Field | Details |
|---|---|
| Project name | Smart GPS-Based Agricultural Land Surveying and Area Estimation System |
| Software release | [Enter version] |
| Firmware release | [Enter version] |
| Release date | [Enter date] |
| Supplier / developer | [Enter name or company] |
| Support email | [Enter email] |
| Support phone | [Enter phone] |

**End of Environment Setup Guide.**
