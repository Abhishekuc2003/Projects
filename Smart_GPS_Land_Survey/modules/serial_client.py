import json
import time
import serial
import serial.tools.list_ports


BAUD_RATE = 115200
MESSAGE_PREFIX = "SURVEY_JSON:"


def get_available_ports():

    return [
        {
            "device": port.device,
            "description": port.description
        }
        for port in serial.tools.list_ports.comports()
    ]


def open_serial_connection(port):

    connection = serial.Serial(
        port=port,
        baudrate=BAUD_RATE,
        timeout=1,
        write_timeout=5
    )

    # Allow ESP32 startup/reset to complete.
    time.sleep(2)

    return connection


def receive_completed_survey(connection, timeout=300):

    start_time = time.time()

    while time.time() - start_time < timeout:

        line = connection.readline().decode(
            "utf-8",
            errors="ignore"
        ).strip()

        if not line.startswith(MESSAGE_PREFIX):
            continue

        try:

            survey = json.loads(
                line[len(MESSAGE_PREFIX):]
            )

            validate_survey_message(survey)

            return survey

        except (json.JSONDecodeError, ValueError, TypeError, KeyError):
            continue

    raise TimeoutError(
        "No valid completed survey received."
    )


def validate_survey_message(survey):

    if survey.get("type") != "survey_complete":
        raise ValueError("Invalid message type.")

    if not survey.get("survey_id"):
        raise ValueError("Survey ID missing.")

    points = survey.get("points", [])

    if not 3 <= len(points) <= 10:
        raise ValueError("Invalid GPS point count.")

    if survey.get("point_count") != len(points):
        raise ValueError("Point count mismatch.")

    for index, point in enumerate(points, start=1):

        if int(point["point"]) != index:
            raise ValueError("Incorrect point sequence.")

        latitude = float(point["latitude"])
        longitude = float(point["longitude"])

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude.")

        hdop = float(point["hdop"])

        if hdop < -1:
            raise ValueError("Invalid HDOP.")


def send_acknowledgement(connection, survey_id):

    message = f"ACK:{survey_id}\n"

    connection.write(message.encode("utf-8"))
    connection.flush()