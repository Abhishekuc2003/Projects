/*
==========================================================
 SMART GPS-BASED AGRICULTURAL LAND SURVEY SYSTEM
==========================================================

Hardware:
ESP32 DevKit V1
NEO-6M GPS
SSD1306 128x64 OLED (I2C)
3 Push Buttons
Buzzer

Features:
- Manual GPS Point Capture
- GPS Coordinate Averaging
- Maximum 10 Points
- ESP32 WiFi Access Point
- HTTP REST API
- OLED GPS Status and Coordinates
- Buzzer Feedback
==========================================================
*/

#include <WiFi.h>
#include <WebServer.h>
#include <HardwareSerial.h>
#include <TinyGPSPlus.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// ==========================================================
// PIN CONFIGURATION
// ==========================================================

#define GPS_RX_PIN 16
#define GPS_TX_PIN 17

#define START_BUTTON_PIN 25
#define MARK_BUTTON_PIN  26
#define FINISH_BUTTON_PIN 27

#define BUZZER_PIN 18

#define OLED_SDA 21
#define OLED_SCL 22

// ==========================================================
// OLED CONFIGURATION
// ==========================================================

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1

Adafruit_SSD1306 display(
  SCREEN_WIDTH,
  SCREEN_HEIGHT,
  &Wire,
  OLED_RESET
);

// ==========================================================
// GPS CONFIGURATION
// ==========================================================

HardwareSerial GPSSerial(2);
TinyGPSPlus gps;

#define GPS_BAUD 9600

// ==========================================================
// WIFI CONFIGURATION
// ==========================================================

const char* AP_SSID = "LandSurvey_ESP32";
const char* AP_PASSWORD = "Survey1234";

WebServer server(80);

// ==========================================================
// SURVEY CONFIGURATION
// ==========================================================

#define MAX_POINTS 10
#define MIN_POINTS 3

#define GPS_SAMPLE_INTERVAL 1000
#define CAPTURE_DURATION 5000

#define MIN_VALID_SAMPLES 3
#define MAX_CAPTURE_SAMPLES 5

#define MAX_HDOP_ALLOWED 5.0

// ==========================================================
// STRUCTURE FOR SURVEY POINT
// ==========================================================

struct SurveyPoint {

  int pointNumber;

  double latitude;
  double longitude;

  double averageHDOP;

  int satellites;

  unsigned long timestamp;
};

// ==========================================================
// GLOBAL VARIABLES
// ==========================================================

SurveyPoint surveyPoints[MAX_POINTS];

int pointCount = 0;

bool surveyStarted = false;
bool surveyFinished = false;

bool capturingPoint = false;
// USB SERIAL TRANSFER
String currentSurveyId = "";
bool serialTransferSent = false;
bool serialAcknowledged = false;
unsigned long lastSerialSendTime = 0;
const unsigned long SERIAL_RETRY_INTERVAL = 2000;
String serialInputBuffer = "";

unsigned long captureStartTime = 0;
unsigned long lastSampleTime = 0;

unsigned long lastGPSUpdateTime = 0;

// GPS sampling variables

double latitudeSum = 0;
double longitudeSum = 0;
double hdopSum = 0;

int sampleCount = 0;
int hdopSampleCount = 0;

String generateSurveyId() {
  char id[25];

  snprintf(
    id,
    sizeof(id),
    "SURVEY-%08lX",
    (unsigned long)esp_random()
  );

  return String(id);
}

// ==========================================================
// BUTTON VARIABLES
// ==========================================================

bool lastStartState = HIGH;
bool lastMarkState = HIGH;
bool lastFinishState = HIGH;

unsigned long lastStartDebounce = 0;
unsigned long lastMarkDebounce = 0;
unsigned long lastFinishDebounce = 0;

#define DEBOUNCE_TIME 50

// ==========================================================
// OLED STATE
// ==========================================================

String displayMessage = "";

unsigned long lastOLEDUpdate = 0;

#define OLED_UPDATE_INTERVAL 500

// ==========================================================
// BUZZER
// ==========================================================

void beepOnce() {

  digitalWrite(BUZZER_PIN, HIGH);
  delay(100);
  digitalWrite(BUZZER_PIN, LOW);
}

void beepTwice() {

  beepOnce();
  delay(120);
  beepOnce();
}

// ==========================================================
// GPS STATUS
// ==========================================================

bool gpsValid() {

  return gps.location.isValid() &&
         gps.location.age() < 2000;
}

// ==========================================================
// OLED FUNCTIONS
// ==========================================================

void updateOLED() {

  display.clearDisplay();

  display.setTextColor(SSD1306_WHITE);

  display.setTextSize(1);

  display.setCursor(0, 0);

  display.println("SMART LAND SURVEY");

  display.drawLine(0, 10, 128, 10, SSD1306_WHITE);

  // --------------------------------------------------------
  // GPS STATUS
  // --------------------------------------------------------

  display.setCursor(0, 14);

  if (gpsValid()) {

    display.println("GPS: FIX OK");

  } else {

    display.println("GPS: SEARCHING");
  }

  // --------------------------------------------------------
  // SATELLITES
  // --------------------------------------------------------

  display.setCursor(0, 24);

  display.print("Satellites: ");

  if (gps.satellites.isValid()) {

    display.println(gps.satellites.value());

  } else {

    display.println("--");
  }

  // --------------------------------------------------------
  // COORDINATES
  // --------------------------------------------------------

  display.setCursor(0, 34);

  if (gpsValid()) {

    display.print("LAT:");

    display.println(gps.location.lat(), 6);

    display.setCursor(0, 44);

    display.print("LON:");

    display.println(gps.location.lng(), 6);

  } else {

    display.println("Waiting GPS data...");
  }

  // --------------------------------------------------------
  // SURVEY STATUS
  // --------------------------------------------------------

  display.setCursor(0, 55);

  if (capturingPoint) {

    display.print("CAPTURING POINT...");

  } else if (surveyFinished) {

    display.print("FINISHED: ");

    display.print(pointCount);

    display.print(" POINTS");

  } else if (surveyStarted) {

    display.print("SURVEY: ");

    display.print(pointCount);

    display.print("/");

    display.print(MAX_POINTS);

  } else {

    display.print("READY | P:");

    display.print(pointCount);
  }

  display.display();
}

// ==========================================================
// OLED MESSAGE SCREEN
// ==========================================================

void showMessage(String line1, String line2) {

  display.clearDisplay();

  display.setTextColor(SSD1306_WHITE);

  display.setTextSize(1);

  display.setCursor(0, 10);

  display.println(line1);

  display.setCursor(0, 30);

  display.println(line2);

  display.display();
}

// ==========================================================
// START SURVEY
// ==========================================================

bool startSurvey() {

  if (surveyStarted || surveyFinished) {
    return false;
  }

  pointCount = 0;

  currentSurveyId = generateSurveyId();
  serialTransferSent = false;
  serialAcknowledged = false;

  surveyStarted = true;
  surveyFinished = false;
  capturingPoint = false;

  showMessage("SURVEY STARTED", "Mark boundary points");

  Serial.println("Survey started");

  return true;
}

// ==========================================================
// START GPS POINT CAPTURE
// ==========================================================

void startCapture() {

  if (!surveyStarted || surveyFinished) {

    Serial.println("Start survey first");

    return;
  }

  if (capturingPoint) {

    Serial.println("Capture already running");

    return;
  }

  if (pointCount >= MAX_POINTS) {

    Serial.println("Maximum points reached");

    showMessage("MAX POINTS", "10 points reached");

    return;
  }

  capturingPoint = true;

  captureStartTime = millis();

  lastSampleTime = 0;

  latitudeSum = 0;

  longitudeSum = 0;

  hdopSum = 0;

  sampleCount = 0;

  hdopSampleCount = 0;

  // One beep when MARK capture begins
  beepOnce();

  showMessage("CAPTURING GPS", "Keep device steady");

  Serial.println("GPS point capture started");
}

// ==========================================================
// GPS SAMPLE
// ==========================================================

void sampleGPS() {

  if (!capturingPoint) {

    return;
  }

  if (millis() - lastSampleTime < GPS_SAMPLE_INTERVAL) {

    return;
  }

  lastSampleTime = millis();

  if (!gps.location.isValid()) {

    Serial.println("GPS location invalid");

    return;
  }

  if (gps.location.age() > 2000) {

    Serial.println("GPS data too old");

    return;
  }

  double currentHDOP = 999;

  if (gps.hdop.isValid()) {

    currentHDOP = gps.hdop.hdop();
  }

  if (currentHDOP > MAX_HDOP_ALLOWED) {

    Serial.println("GPS accuracy too poor");

    return;
  }

  latitudeSum += gps.location.lat();

  longitudeSum += gps.location.lng();

  sampleCount++;

  if (gps.hdop.isValid()) {

    hdopSum += currentHDOP;

    hdopSampleCount++;
  }

  Serial.print("GPS sample: ");

  Serial.println(sampleCount);
}

// ==========================================================
// FINISH GPS CAPTURE
// ==========================================================

void finishCapture() {

  capturingPoint = false;

  if (sampleCount < MIN_VALID_SAMPLES) {

    Serial.println("Capture failed: insufficient GPS samples");

    showMessage("CAPTURE FAILED", "GPS signal too weak");

    return;
  }

  SurveyPoint point;

  point.pointNumber = pointCount + 1;

  point.latitude = latitudeSum / sampleCount;

  point.longitude = longitudeSum / sampleCount;

  if (hdopSampleCount > 0) {

    point.averageHDOP = hdopSum / hdopSampleCount;

  } else {

    point.averageHDOP = -1;
  }

  point.satellites = gps.satellites.isValid()
                     ? gps.satellites.value()
                     : 0;

  point.timestamp = millis();

  surveyPoints[pointCount] = point;

  pointCount++;

  Serial.println("==========================");

  Serial.println("POINT CAPTURED");

  Serial.print("Point Number: ");

  Serial.println(point.pointNumber);

  Serial.print("Latitude: ");

  Serial.println(point.latitude, 6);

  Serial.print("Longitude: ");

  Serial.println(point.longitude, 6);

  Serial.println("==========================");

  showMessage("POINT CAPTURED", "Point: " + String(point.pointNumber));

  delay(1000);

  updateOLED();
}

// ==========================================================
// FINISH SURVEY
// ==========================================================

bool finishSurvey() {

  if (!surveyStarted) {
    return false;
  }

  if (capturingPoint) {
    return false;
  }

  if (pointCount < MIN_POINTS) {

    Serial.println("Cannot finish: minimum 3 points required");

    showMessage("MIN 3 POINTS", "Mark more points");

    return false;
  }

  surveyFinished = true;
  surveyStarted = false;

  Serial.println("Survey finished");

  Serial.print("Total points: ");
  Serial.println(pointCount);

  showMessage("SURVEY FINISHED", "Sending USB data");

  sendSurveyOverSerial();

  return true;
}

// ==========================================================
// RESET SURVEY
// ==========================================================

void resetSurvey() {

  if (surveyFinished && !serialAcknowledged) {

  showMessage("DATA NOT SAVED", "Connect USB software");

  return;
  }

  pointCount = 0;

  surveyStarted = false;

  surveyFinished = false;

  capturingPoint = false;

  Serial.println("Survey reset");

  showMessage("SURVEY RESET", "Ready");
}

// ==========================================================
// USB SERIAL JSON TRANSMISSION
// ==========================================================
void sendSurveyOverSerial() {

  if (!surveyFinished || serialAcknowledged) {
    return;
  }

  if (
    serialTransferSent &&
    millis() - lastSerialSendTime < SERIAL_RETRY_INTERVAL
  ) {
    return;
  }

  String json = "{";

  json += "\"type\":\"survey_complete\",";
  json += "\"survey_id\":\"" + currentSurveyId + "\",";
  json += "\"point_count\":" + String(pointCount) + ",";
  json += "\"points\":[";

  for (int i = 0; i < pointCount; i++) {

    if (i > 0) json += ",";

    json += "{";
    json += "\"point\":" + String(surveyPoints[i].pointNumber) + ",";
    json += "\"latitude\":" + String(surveyPoints[i].latitude, 8) + ",";
    json += "\"longitude\":" + String(surveyPoints[i].longitude, 8) + ",";
    json += "\"hdop\":" + String(surveyPoints[i].averageHDOP, 2) + ",";
    json += "\"satellites\":" + String(surveyPoints[i].satellites);
    json += "}";
  }

  json += "]}";

  Serial.print("SURVEY_JSON:");
  Serial.println(json);

  serialTransferSent = true;
  lastSerialSendTime = millis();
}

// ==========================================================
// USB SERIAL ACKNOWLEDGEMENT
// ==========================================================

void handleSerialAcknowledgement() {

  while (Serial.available()) {

    char incoming = Serial.read();

    if (incoming == '\n') {

      serialInputBuffer.trim();

      String expectedACK = "ACK:" + currentSurveyId;

      if (
        surveyFinished &&
        serialTransferSent &&
        !serialAcknowledged &&
        serialInputBuffer == expectedACK
      ) {

        serialAcknowledged = true;

        beepTwice();

        showMessage("DATA RECEIVED", "Saved to software");

        Serial.println("TRANSFER_ACKNOWLEDGED");
      }

      serialInputBuffer = "";
    }

    else if (incoming != '\r') {

      if (serialInputBuffer.length() < 100) {
        serialInputBuffer += incoming;
      }
      else {
        serialInputBuffer = "";
      }
    }
  }
}



// ==========================================================
// JSON RESPONSE
// ==========================================================


void sendJSONResponse(int code,bool success,String message) {

  String json = "{";

  json += "\"success\":";
  json += success ? "true" : "false";

  json += ",\"message\":\"";
  json += message;
  json += "\"}";

  server.send(code, "application/json", json);
}

// ==========================================================
// API: STATUS
// ==========================================================

void handleStatus() {

  String json = "{";

  json += "\"gps_valid\":";

  json += gpsValid() ? "true" : "false";

  json += ",\"satellites\":";

  json += gps.satellites.isValid()
          ? String(gps.satellites.value())
          : "0";

  json += ",\"latitude\":";

  json += gps.location.isValid()
          ? String(gps.location.lat(), 6)
          : "null";

  json += ",\"longitude\":";

  json += gps.location.isValid()
          ? String(gps.location.lng(), 6)
          : "null";

  json += ",\"survey_started\":";

  json += surveyStarted ? "true" : "false";

  json += ",\"survey_finished\":";

  json += surveyFinished ? "true" : "false";

  json += ",\"capturing\":";

  json += capturingPoint ? "true" : "false";

  json += ",\"point_count\":";

  json += String(pointCount);

  json += "}";

  server.send(200, "application/json", json);
}

// ==========================================================
// API: SURVEY DATA
// ==========================================================

void handleSurveyData() {

  String json = "{";

  json += "\"survey_started\":";

  json += surveyStarted ? "true" : "false";

  json += ",\"survey_finished\":";

  json += surveyFinished ? "true" : "false";

  json += ",\"point_count\":";

  json += String(pointCount);

  json += ",\"points\":[";

  for (int i = 0; i < pointCount; i++) {

    if (i > 0) {

      json += ",";
    }

    json += "{";

    json += "\"point\":";

    json += String(surveyPoints[i].pointNumber);

    json += ",\"latitude\":";

    json += String(surveyPoints[i].latitude, 6);

    json += ",\"longitude\":";

    json += String(surveyPoints[i].longitude, 6);

    json += ",\"hdop\":";

    if (surveyPoints[i].averageHDOP >= 0) {

      json += String(surveyPoints[i].averageHDOP, 2);

    } else {

      json += "null";
    }

    json += ",\"satellites\":";

    json += String(surveyPoints[i].satellites);

    json += "}";
  }

  json += "]}";

  server.send(200, "application/json", json);
}

// ==========================================================
// API: HANDLERS
// ==========================================================


void handleStartRequest() {

  bool success = startSurvey();

  if (success) {
    sendJSONResponse(200, true, "Survey started");
  } else {
    sendJSONResponse(409, false, "Survey already active");
  }
}


void handleMarkRequest() {

  if (!surveyStarted || surveyFinished) {
    sendJSONResponse(409, false, "Start survey first");
    return;
  }

  if (capturingPoint) {
    sendJSONResponse(409, false, "Capture already running");
    return;
  }

  if (pointCount >= MAX_POINTS) {
    sendJSONResponse(409, false, "Maximum 10 points reached");
    return;
  }

  startCapture();

  if (capturingPoint) {
    sendJSONResponse(200, true, "Point capture started");
  } else {
    sendJSONResponse(409, false, "Unable to start capture");
  }
}


void handleFinishRequest() {

  bool success = finishSurvey();

  if (success) {
    sendJSONResponse(200, true, "Survey finished");
  } else {
    sendJSONResponse(
      409,
      false,
      "Cannot finish: capture active or minimum 3 points required"
    );
  }
}


void handleResetRequest() {

  resetSurvey();

  sendJSONResponse(200, true, "Survey reset");
}
// ==========================================================
// API: SOFTWARE ACKNOWLEDGEMENT
// ==========================================================

void handleReceivedAcknowledgement() {

  if (!surveyFinished || pointCount < MIN_POINTS) {

    sendJSONResponse(
      409,
      false,
      "No valid completed survey available"
    );

    return;
  }

  server.send(
    200,
    "application/json",
    "{\"success\":true,\"message\":\"Acknowledged\"}"
  );

  beepTwice();

  showMessage("DATA RECEIVED", "Software confirmed");

  Serial.println("Software reception acknowledged");
}

// ==========================================================
// WEB PAGE
// ==========================================================

void handleRoot() {

  String html = R"rawliteral(
<!DOCTYPE html>
<html>
<head>
<title>Smart Land Survey ESP32</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {
  font-family: Arial;
  text-align: center;
  background: #f3f4f6;
  padding: 20px;
}
.card {
  background: white;
  padding: 20px;
  margin: 10px auto;
  max-width: 400px;
  border-radius: 12px;
}
button {
  width: 100%;
  padding: 15px;
  margin: 8px;
  font-size: 16px;
}
</style>
</head>

<body>

<h2>Smart Land Survey</h2>

<div class="card">

<button onclick="request('/api/start')">START SURVEY</button>

<button onclick="request('/api/mark')">MARK POINT</button>

<button onclick="request('/api/finish')">FINISH SURVEY</button>

<button onclick="request('/api/reset')">RESET SURVEY</button>

</div>

<div class="card">

<h3>Status</h3>

<pre id="status">Loading...</pre>

</div>

<script>

async function request(url) {

  await fetch(url, {method: 'POST'});

  refresh();
}

async function refresh() {

  const response = await fetch('/api/status');

  const data = await response.json();

  document.getElementById('status').textContent =
    JSON.stringify(data, null, 2);
}

setInterval(refresh, 2000);

refresh();

</script>

</body>
</html>
)rawliteral";

  server.send(200, "text/html", html);
}

// ==========================================================
// BUTTON HANDLING
// ==========================================================

void handleButtons() {

  // --------------------------------------------------------
  // START BUTTON
  // --------------------------------------------------------

  bool startState = digitalRead(START_BUTTON_PIN);

  if (startState == LOW &&
      lastStartState == HIGH &&
      millis() - lastStartDebounce > DEBOUNCE_TIME) {

    lastStartDebounce = millis();

    startSurvey();
  }

  lastStartState = startState;

  // --------------------------------------------------------
  // MARK BUTTON
  // --------------------------------------------------------

  bool markState = digitalRead(MARK_BUTTON_PIN);

  if (markState == LOW &&
      lastMarkState == HIGH &&
      millis() - lastMarkDebounce > DEBOUNCE_TIME) {

    lastMarkDebounce = millis();

    startCapture();
  }

  lastMarkState = markState;

  // --------------------------------------------------------
  // FINISH BUTTON
  // --------------------------------------------------------

  bool finishState = digitalRead(FINISH_BUTTON_PIN);

  if (finishState == LOW &&
      lastFinishState == HIGH &&
      millis() - lastFinishDebounce > DEBOUNCE_TIME) {

    lastFinishDebounce = millis();

    finishSurvey();
  }

  lastFinishState = finishState;
}

// ==========================================================
// SETUP
// ==========================================================

void setup() {

  Serial.begin(115200);

  // --------------------------------------------------------
  // BUTTONS
  // --------------------------------------------------------

  pinMode(START_BUTTON_PIN, INPUT_PULLUP);

  pinMode(MARK_BUTTON_PIN, INPUT_PULLUP);

  pinMode(FINISH_BUTTON_PIN, INPUT_PULLUP);

  // --------------------------------------------------------
  // BUZZER
  // --------------------------------------------------------

  pinMode(BUZZER_PIN, OUTPUT);

  digitalWrite(BUZZER_PIN, LOW);

  // --------------------------------------------------------
  // GPS
  // --------------------------------------------------------

  GPSSerial.begin(
    GPS_BAUD,
    SERIAL_8N1,
    GPS_RX_PIN,
    GPS_TX_PIN
  );

  // --------------------------------------------------------
  // OLED
  // --------------------------------------------------------

  Wire.begin(OLED_SDA, OLED_SCL);

  if (!display.begin(
        SSD1306_SWITCHCAPVCC,
        0x3C
      )) {

    Serial.println("OLED initialization failed");

  } else {

    display.clearDisplay();

    display.setTextColor(SSD1306_WHITE);

    display.setTextSize(1);

    display.setCursor(0, 20);

    display.println("SMART LAND SURVEY");

    display.setCursor(0, 40);

    display.println("Initializing...");

    display.display();
  }

  // --------------------------------------------------------
  // WIFI ACCESS POINT
  // --------------------------------------------------------

  WiFi.mode(WIFI_AP);

  WiFi.softAP(AP_SSID, AP_PASSWORD);

  IPAddress IP = WiFi.softAPIP();

  Serial.println();

  Serial.println("==============================");

  Serial.println("SMART LAND SURVEY SYSTEM");

  Serial.print("WiFi SSID: ");

  Serial.println(AP_SSID);

  Serial.print("IP Address: ");

  Serial.println(IP);

  Serial.println("==============================");

  // --------------------------------------------------------
  // WEB SERVER ROUTES
  // --------------------------------------------------------

  server.on("/", HTTP_GET, handleRoot);

  server.on("/api/status", HTTP_GET, handleStatus);

  server.on("/api/survey", HTTP_GET, handleSurveyData);

  server.on("/api/start", HTTP_POST, handleStartRequest);

  server.on("/api/mark", HTTP_POST, handleMarkRequest);

  server.on("/api/finish", HTTP_POST, handleFinishRequest);

  server.on("/api/reset", HTTP_POST, handleResetRequest);

  server.on("/api/received", HTTP_POST, handleReceivedAcknowledgement);

  server.begin();

  Serial.println("Web server started");

  showMessage("SYSTEM READY", "Waiting for GPS");

}

// ==========================================================
// MAIN LOOP
// ==========================================================

void loop() {

  // USB SERIAL ACKNOWLEDGEMENT
  handleSerialAcknowledgement();
 
if (surveyFinished && !serialAcknowledged) {
    sendSurveyOverSerial();
}

  // --------------------------------------------------------
  // READ GPS CONTINUOUSLY
  // --------------------------------------------------------

  while (GPSSerial.available()) {

    gps.encode(GPSSerial.read());

    if (gps.location.isUpdated()) {

      lastGPSUpdateTime = millis();
    }
  }

  // --------------------------------------------------------
  // WEB SERVER
  // --------------------------------------------------------

  server.handleClient();

  // --------------------------------------------------------
  // BUTTONS
  // --------------------------------------------------------

  handleButtons();

  // --------------------------------------------------------
  // GPS CAPTURE
  // --------------------------------------------------------

  if (capturingPoint) {

    sampleGPS();

    if (millis() - captureStartTime >= CAPTURE_DURATION) {

      finishCapture();
    }
  }

  // --------------------------------------------------------
  // OLED UPDATE
  // --------------------------------------------------------

  if (millis() - lastOLEDUpdate >= OLED_UPDATE_INTERVAL) {

    lastOLEDUpdate = millis();

    if (!capturingPoint &&
        displayMessage == "") {

      updateOLED();
    }
  }
}