from modules.esp32_client import ESP32Client


try:

    print("\nConnecting to ESP32...")

    esp32 = ESP32Client()

    # Check device status
    status = esp32.get_status()

    print("\nESP32 CONNECTION SUCCESSFUL")

    print("GPS Valid:", status["gps_valid"])
    print("Satellites:", status["satellites"])
    print("Survey Started:", status["survey_started"])
    print("Survey Finished:", status["survey_finished"])
    print("Point Count:", status["point_count"])

    # Read survey data without acknowledging it
    survey = esp32.get_survey()

    print("\nSURVEY INFORMATION")
    print("Recorded Points:", survey["point_count"])

    for point in survey["points"]:

        print(
            point["point"],
            point["latitude"],
            point["longitude"]
        )

    print("\nESP32 COMMUNICATION TEST PASSED")

except Exception as error:

    print("\nESP32 COMMUNICATION FAILED")
    print(error)