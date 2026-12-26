from modules.serial_client import (
    open_serial_connection,
    receive_completed_survey,
    send_acknowledgement
)

from modules.area_calculator import calculate_land_area

from modules.database import (
    initialize_database,
    save_completed_survey
)


def import_completed_survey(port):

    connection = open_serial_connection(port)

    try:

        # 1. Receive completed survey
        survey = receive_completed_survey(
            connection,
            timeout=300
        )

        # 2. Convert ESP32 JSON into database format
        points = []

        for point in survey["points"]:

            points.append({
                "Point": int(point["point"]),
                "Latitude": float(point["latitude"]),
                "Longitude": float(point["longitude"]),
                "HDOP": float(point["hdop"]),
                "Satellites": int(point["satellites"])
            })

        # 3. Calculate area and perimeter
        results = calculate_land_area(points)

        # 4. Initialize database
        initialize_database()

        # 5. Save using ESP32's unique survey ID
        survey_id = save_completed_survey(
            points=points,
            results=results,
            survey_id=survey["survey_id"],
            data_source="ESP32 USB Serial"
        )

        # 6. Send ACK only after successful database save
        send_acknowledgement(
            connection,
            survey_id
        )

        return {
            "survey_id": survey_id,
            "points": points,
            "results": results,
            "acknowledged": True
        }

    finally:
        connection.close()