import sqlite3
import math

from pathlib import Path
from datetime import datetime, timezone


DATABASE_PATH = Path("data/surveys.db")


def get_connection():

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS surveys (
                survey_id TEXT PRIMARY KEY,
                survey_date TEXT NOT NULL,
                total_points INTEGER NOT NULL,
                area_sq_m REAL NOT NULL,
                area_hectares REAL NOT NULL,
                area_acres REAL NOT NULL,
                perimeter_m REAL NOT NULL,
                data_source TEXT NOT NULL,
                survey_status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS survey_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                survey_id TEXT NOT NULL,
                point_number INTEGER NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                hdop REAL,
                satellites INTEGER,
                FOREIGN KEY (survey_id)
                    REFERENCES surveys(survey_id)
                    ON DELETE CASCADE,
                UNIQUE (survey_id, point_number)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_survey_date
            ON surveys(survey_date)
        """)


def validate_points(points):

    if hasattr(points, "to_dict"):
        points = points.to_dict(orient="records")

    if not 3 <= len(points) <= 10:
        raise ValueError("Survey must contain 3 to 10 points.")

    validated = []

    for index, point in enumerate(points, start=1):

        latitude = float(point["Latitude"])
        longitude = float(point["Longitude"])

        if not math.isfinite(latitude):
            raise ValueError("Invalid latitude.")

        if not math.isfinite(longitude):
            raise ValueError("Invalid longitude.")

        if not -90 <= latitude <= 90:
            raise ValueError("Latitude out of range.")

        if not -180 <= longitude <= 180:
            raise ValueError("Longitude out of range.")

        if int(point["Point"]) != index:
            raise ValueError("Incorrect point sequence.")

        hdop = point.get("HDOP")
        satellites = point.get("Satellites")

        validated.append({
            "Point": index,
            "Latitude": latitude,
            "Longitude": longitude,
            "HDOP": float(hdop) if hdop is not None else None,
            "Satellites": int(satellites)
            if satellites is not None else None
        })

    return validated


def save_completed_survey(
    points,
    results,
    survey_id=None,
    data_source="ESP32 USB Serial"
):

    points = validate_points(points)

    required = [
        "area_sq_m",
        "area_hectares",
        "area_acres",
        "perimeter_m"
    ]

    for key in required:

        value = float(results[key])

        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"Invalid result: {key}")

    if not survey_id:
        raise ValueError("Survey ID is required.")

    survey_date = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:

        existing = connection.execute(
            "SELECT survey_id FROM surveys WHERE survey_id = ?",
            (survey_id,)
        ).fetchone()

        if existing:

            existing_points = connection.execute("""
                SELECT point_number, latitude, longitude
                FROM survey_points
                WHERE survey_id = ?
                ORDER BY point_number
            """, (survey_id,)).fetchall()

            same_points = (
                len(existing_points) == len(points)
                and all(
                    row["point_number"] == point["Point"]
                    and abs(row["latitude"] - point["Latitude"]) < 1e-8
                    and abs(row["longitude"] - point["Longitude"]) < 1e-8
                    for row, point in zip(existing_points, points)
                )
            )

            if not same_points:
                raise ValueError(
                    "Survey ID already exists with different coordinates."
                )

            return survey_id

        connection.execute("""
            INSERT INTO surveys (
                survey_id,
                survey_date,
                total_points,
                area_sq_m,
                area_hectares,
                area_acres,
                perimeter_m,
                data_source,
                survey_status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            survey_id,
            survey_date,
            len(points),
            float(results["area_sq_m"]),
            float(results["area_hectares"]),
            float(results["area_acres"]),
            float(results["perimeter_m"]),
            data_source,
            "Completed",
            survey_date
        ))

        connection.executemany("""
            INSERT INTO survey_points (
                survey_id,
                point_number,
                latitude,
                longitude,
                hdop,
                satellites
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (
                survey_id,
                point["Point"],
                point["Latitude"],
                point["Longitude"],
                point["HDOP"],
                point["Satellites"]
            )
            for point in points
        ])

    return survey_id


def get_all_surveys():

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT *
            FROM surveys
            ORDER BY survey_date DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_survey_details(survey_id):

    with get_connection() as connection:

        survey = connection.execute("""
            SELECT *
            FROM surveys
            WHERE survey_id = ?
        """, (survey_id,)).fetchone()

        if survey is None:
            return None

        points = connection.execute("""
            SELECT
                point_number AS Point,
                latitude AS Latitude,
                longitude AS Longitude,
                hdop AS HDOP,
                satellites AS Satellites
            FROM survey_points
            WHERE survey_id = ?
            ORDER BY point_number
        """, (survey_id,)).fetchall()

        return {
            "survey": dict(survey),
            "points": [dict(point) for point in points]
        }