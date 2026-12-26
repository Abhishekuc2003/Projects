import requests
import statistics

from shapely.geometry import Polygon


API_URL = "https://archive-api.open-meteo.com/v1/archive"

START_DATE = "1991-01-01"
END_DATE = "2020-12-31"


def get_location(points):

    coordinates = [
        (float(p["Longitude"]), float(p["Latitude"]))
        for p in points
    ]

    if len(coordinates) < 3 or len(coordinates) > 10:
        raise ValueError("Survey must contain 3 to 10 GPS points.")

    polygon = Polygon(coordinates)

    if not polygon.is_valid or polygon.is_empty:
        raise ValueError("Invalid agricultural boundary.")

    centroid = polygon.centroid

    return centroid.y, centroid.x


def fetch_climate_data(latitude, longitude):

    parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": (
            "temperature_2m_mean,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum,"
            "relative_humidity_2m_mean,"
            "wind_speed_10m_max,"
            "et0_fao_evapotranspiration"
        ),
        "timezone": "auto"
    }

    response = requests.get(
        API_URL,
        params=parameters,
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    if "daily" not in data:
        raise RuntimeError("Climate data unavailable.")

    return data


def calculate_climate_statistics(data):

    daily = data["daily"]

    dates = daily["time"]

    rainfall = daily["precipitation_sum"]
    temperature = daily["temperature_2m_mean"]
    maximum_temp = daily["temperature_2m_max"]
    minimum_temp = daily["temperature_2m_min"]
    humidity = daily["relative_humidity_2m_mean"]
    wind = daily["wind_speed_10m_max"]
    evapotranspiration = daily["et0_fao_evapotranspiration"]

    if not dates:
        raise ValueError("No historical climate records found.")

    def valid_values(values):
        return [
            float(value)
            for value in values
            if value is not None
        ]

    rain_values = valid_values(rainfall)
    temp_values = valid_values(temperature)
    max_values = valid_values(maximum_temp)
    min_values = valid_values(minimum_temp)
    humidity_values = valid_values(humidity)
    wind_values = valid_values(wind)
    et0_values = valid_values(evapotranspiration)

    if not rain_values or not temp_values:
        raise ValueError("Insufficient climate information.")

    # Annual rainfall
    annual_rainfall = {}

    # Monthly rainfall
    monthly_rainfall = {
        month: [] for month in range(1, 13)
    }

    for date, rain in zip(dates, rainfall):

        if rain is None:
            continue

        year = int(date[:4])
        month = int(date[5:7])

        annual_rainfall.setdefault(year, 0)

        annual_rainfall[year] += float(rain)

        monthly_rainfall[month].append(float(rain))

    annual_values = list(annual_rainfall.values())

    average_annual_rainfall = statistics.mean(
        annual_values
    )

    monthly_average = {
        month: (
            round(
                statistics.mean(values) * 30.4375,
                2
            )
            if values else None
        )
        for month, values in monthly_rainfall.items()
    }

    # The monthly figures above represent mean daily rainfall
    # multiplied by average days per month, not true monthly
    # accumulated rainfall. Calculate actual monthly totals.

    monthly_totals = {
        month: [] for month in range(1, 13)
    }

    monthly_by_year = {}

    for date, rain in zip(dates, rainfall):

        if rain is None:
            continue

        year = int(date[:4])
        month = int(date[5:7])

        monthly_by_year.setdefault(
            (year, month), 0
        )

        monthly_by_year[(year, month)] += float(rain)

    for (year, month), total in monthly_by_year.items():
        monthly_totals[month].append(total)

    monthly_average = {
        month: (
            round(statistics.mean(values), 2)
            if values else None
        )
        for month, values in monthly_totals.items()
    }

    result = {
        "location": {
            "latitude": round(
                float(data["latitude"]), 6
            ),
            "longitude": round(
                float(data["longitude"]), 6
            )
        },

        "historical_period": (
            f"{START_DATE} to {END_DATE}"
        ),

        "average_annual_rainfall_mm": round(
            average_annual_rainfall, 2
        ),

        "highest_annual_rainfall_mm": round(
            max(annual_values), 2
        ),

        "lowest_annual_rainfall_mm": round(
            min(annual_values), 2
        ),

        "average_temperature_c": round(
            statistics.mean(temp_values), 2
        ),

        "average_maximum_temperature_c": round(
            statistics.mean(max_values), 2
        ),

        "average_minimum_temperature_c": round(
            statistics.mean(min_values), 2
        ),

        "average_humidity_percent": (
            round(statistics.mean(humidity_values), 2)
            if humidity_values else None
        ),

        "average_maximum_wind_speed_kmh": (
            round(statistics.mean(wind_values), 2)
            if wind_values else None
        ),

        "average_reference_et0_mm_day": (
            round(statistics.mean(et0_values), 2)
            if et0_values else None
        ),

        "monthly_average_rainfall_mm": monthly_average,

        "annual_rainfall_history_mm": {
            str(year): round(total, 2)
            for year, total in annual_rainfall.items()
        },

        "data_source": "Open-Meteo Historical Weather API",

        "data_type": "Historical model-based reanalysis",

        "data_resolution": data.get("daily_units", {}),

        "records_available": len(dates)
    }

    return result


def analyze_climate(points):

    latitude, longitude = get_location(points)

    data = fetch_climate_data(
        latitude,
        longitude
    )

    return calculate_climate_statistics(data)