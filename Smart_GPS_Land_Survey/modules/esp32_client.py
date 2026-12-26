import requests
import math


class ESP32APIError(Exception):
    pass


class ESP32Client:

    def __init__(self, base_url="http://192.168.4.1"):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.timeout = 5

    def _request(self, method, endpoint):

        try:
            response = self.session.request(
                method,
                f"{self.base_url}{endpoint}",
                timeout=self.timeout
            )

            try:
                data = response.json()
            except ValueError:
                raise ESP32APIError("Invalid JSON received from ESP32.")

            if not response.ok or data.get("success") is False:
                raise ESP32APIError(
                    data.get("message", f"HTTP error {response.status_code}")
                )

            return data

        except requests.exceptions.Timeout:
            raise ESP32APIError("ESP32 connection timed out.")

        except requests.exceptions.ConnectionError:
            raise ESP32APIError("Cannot connect to ESP32. Check Wi-Fi.")

    # DEVICE STATUS

    def get_status(self):
        return self._request("GET", "/api/status")

    # SURVEY DATA

    def get_survey(self):
        return self._request("GET", "/api/survey")

    # SURVEY CONTROLS

    def start_survey(self):
        return self._request("POST", "/api/start")

    def mark_point(self):
        return self._request("POST", "/api/mark")

    def finish_survey(self):
        return self._request("POST", "/api/finish")

    def reset_survey(self):
        return self._request("POST", "/api/reset")

    # DATA ACKNOWLEDGEMENT

    def acknowledge_receipt(self):
        return self._request("POST", "/api/received")

    # GPS VALIDATION

    def validate_survey(self, survey):

        if not survey.get("survey_finished"):
            raise ValueError("ESP32 survey is not finished.")

        points = survey.get("points", [])

        if not 3 <= len(points) <= 10:
            raise ValueError("Survey must contain 3 to 10 points.")

        if survey.get("point_count") != len(points):
            raise ValueError("GPS point count mismatch.")

        validated = []

        for index, point in enumerate(points, start=1):

            latitude = float(point["latitude"])
            longitude = float(point["longitude"])

            if not math.isfinite(latitude):
                raise ValueError("Invalid latitude.")

            if not math.isfinite(longitude):
                raise ValueError("Invalid longitude.")

            if not -90 <= latitude <= 90:
                raise ValueError("Latitude out of range.")

            if not -180 <= longitude <= 180:
                raise ValueError("Longitude out of range.")

            if int(point["point"]) != index:
                raise ValueError("Incorrect GPS point sequence.")

            validated.append({
                "Point": index,
                "Latitude": latitude,
                "Longitude": longitude,
                "HDOP": point.get("hdop"),
                "Satellites": point.get("satellites")
            })

        return validated