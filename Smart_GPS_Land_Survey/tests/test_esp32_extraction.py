from modules.esp32_client import ESP32Client


def main():

    esp32 = ESP32Client()

    print("\nCHECKING ESP32 CONNECTION")

    status = esp32.get_status()

    print("Connection: SUCCESS")
    print("GPS Valid:", status["gps_valid"])
    print("Satellites:", status["satellites"])
    print("Survey Started:", status["survey_started"])
    print("Survey Finished:", status["survey_finished"])
    print("Capturing:", status["capturing"])
    print("Point Count:", status["point_count"])

    print("\nCHECKING SURVEY DATA")

    survey = esp32.get_survey()

    print("Recorded Points:", survey["point_count"])

    if not survey["survey_finished"]:
        print("\nNo completed survey available.")
        print("Start a survey at the agricultural field.")
        return

    points = esp32.validate_survey(survey)

    print("\nGPS DATA VALIDATED")

    for point in points:
        print(
            point["Point"],
            point["Latitude"],
            point["Longitude"]
        )

    print("\nEXTRACTION SUCCESSFUL")


if __name__ == "__main__":
    try:
        main()

    except Exception as error:
        print("\nEXTRACTION FAILED:", error)