import json
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd


DELHI_LAT = 28.6139
DELHI_LON = 77.2090


def get_weather_forecast(hours=6):
    """
    Fetch the next N hourly weather forecasts for Delhi
    using Open-Meteo.

    No API key is required.
    """

    params = {
        "latitude": DELHI_LAT,
        "longitude": DELHI_LON,
        "hourly": (
            "temperature_2m,"
            "apparent_temperature,"
            "relative_humidity_2m,"
            "precipitation,"
            "wind_speed_10m,"
            "weather_code"
        ),
        "forecast_days": 2,
        "timezone": "Asia/Kolkata",
    }

    url = (
        "https://api.open-meteo.com/v1/forecast?"
        + urlencode(params)
    )

    with urlopen(url, timeout=10) as response:
        data = json.loads(response.read().decode())

    hourly = data["hourly"]

    now = pd.Timestamp.now(tz="Asia/Kolkata").floor("h")

    rows = []

    for i, timestamp in enumerate(hourly["time"]):

        forecast_time = pd.Timestamp(timestamp).tz_localize(
            "Asia/Kolkata"
        )

        # Keep only current/future hours
        if forecast_time >= now:

            rows.append(
                {
                    "timestamp": timestamp,
                    "temperature": hourly["temperature_2m"][i],
                    "apparent_temperature": hourly[
                        "apparent_temperature"
                    ][i],
                    "humidity": hourly[
                        "relative_humidity_2m"
                    ][i],
                    "precipitation": hourly[
                        "precipitation"
                    ][i],
                    "wind_speed": hourly[
                        "wind_speed_10m"
                    ][i],
                    "weather_code": hourly[
                        "weather_code"
                    ][i],
                }
            )

        if len(rows) == hours:
            break

    return rows


if __name__ == "__main__":

    forecast = get_weather_forecast(6)

    print("\nBikeFlow AI — Next 6 Hours Delhi Weather")
    print("-----------------------------------------")

    for row in forecast:

        print(
            f"{row['timestamp']} | "
            f"{row['temperature']}°C | "
            f"{row['humidity']}% | "
            f"Rain {row['precipitation']} mm | "
            f"Wind {row['wind_speed']} km/h"
        )