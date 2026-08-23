from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.feature_engineering import (
    build_time_features,
    get_model_features,
)
from src.weather import get_weather_forecast


ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data" / "raw" / "hour.csv"
MODEL_PATH = ROOT / "models" / "bike_demand_model.joblib"


def weather_code_to_condition(code):
    """
    Convert Open-Meteo weather codes into the
    four weather categories used by the UCI dataset.
    """

    if code == 0:
        return 1

    if code in [1, 2, 3, 45, 48]:
        return 2

    if code in [
        51, 53, 55,
        56, 57,
        61, 63, 65,
        66, 67,
        71, 73, 75,
        77,
        80, 81, 82,
        85, 86,
    ]:
        return 3

    if code in [95, 96, 99]:
        return 4

    return 2


def prepare_historical_data():
    df = pd.read_csv(DATA_PATH)

    df = build_time_features(df)

    features = get_model_features()

    df = df.dropna(
        subset=features + ["cnt"]
    ).copy()

    return df


def convert_weather_to_model_scale(weather):
    """
    Convert real Delhi weather into the normalized
    scale expected by the trained model.
    """

    temperature = float(
        weather["temperature"]
    )

    apparent_temperature = float(
        weather["apparent_temperature"]
    )

    humidity = float(
        weather["humidity"]
    )

    wind_speed = float(
        weather["wind_speed"]
    )

    temp_normalized = np.clip(
        temperature / 41.0,
        0,
        1,
    )

    atemp_normalized = np.clip(
        apparent_temperature / 50.0,
        0,
        1,
    )

    humidity_normalized = np.clip(
        humidity / 100.0,
        0,
        1,
    )

    wind_normalized = np.clip(
        wind_speed / 67.0,
        0,
        1,
    )

    weathersit = weather_code_to_condition(
        weather["weather_code"]
    )

    return {
        "temp": temp_normalized,
        "atemp": atemp_normalized,
        "hum": humidity_normalized,
        "windspeed": wind_normalized,
        "weathersit": weathersit,
    }


def forecast_next_hours(hours=6):
    """
    Forecast bike demand for the next N hours using:

    - trained Gradient Boosting model
    - historical demand patterns
    - real Delhi hourly weather
    """

    model = joblib.load(
        MODEL_PATH
    )

    features = get_model_features()

    historical = prepare_historical_data()

    demand_history = list(
        historical["cnt"]
        .tail(24)
        .astype(float)
    )

    weather_forecast = (
        get_weather_forecast(hours)
    )

    predictions = []

    for weather in weather_forecast[:hours]:

        future_timestamp = pd.Timestamp(
            weather["timestamp"]
        )

        weather_features = (
            convert_weather_to_model_scale(
                weather
            )
        )

        hour = future_timestamp.hour

        day_of_week = (
            future_timestamp.dayofweek
        )

        month = future_timestamp.month

        is_weekend = int(
            day_of_week >= 5
        )

        hour_sin = np.sin(
            2 * np.pi * hour / 24
        )

        hour_cos = np.cos(
            2 * np.pi * hour / 24
        )

        dow_sin = np.sin(
            2 * np.pi * day_of_week / 7
        )

        dow_cos = np.cos(
            2 * np.pi * day_of_week / 7
        )

        lag_1h = demand_history[-1]

        lag_2h = demand_history[-2]

        lag_24h = demand_history[-24]

        rolling_mean_3h = np.mean(
            demand_history[-3:]
        )

        rolling_mean_24h = np.mean(
            demand_history[-24:]
        )

        temp = weather_features["temp"]

        hum = weather_features["hum"]

        row = {
            "season": historical[
                "season"
            ].iloc[-1],

            "mnth": month,

            "hr": hour,

            "holiday": 0,

            "weekday": day_of_week,

            "workingday": int(
                day_of_week < 5
            ),

            "weathersit": weather_features[
                "weathersit"
            ],

            "temp": temp,

            "atemp": weather_features[
                "atemp"
            ],

            "hum": hum,

            "windspeed": weather_features[
                "windspeed"
            ],

            "hour_sin": hour_sin,

            "hour_cos": hour_cos,

            "dow_sin": dow_sin,

            "dow_cos": dow_cos,

            "is_weekend": is_weekend,

            "temp_humidity": temp * hum,

            "bad_weather": int(
                weather_features[
                    "weathersit"
                ] >= 3
            ),

            "lag_1h": lag_1h,

            "lag_2h": lag_2h,

            "lag_24h": lag_24h,

            "rolling_mean_3h": rolling_mean_3h,

            "rolling_mean_24h": rolling_mean_24h,
        }

        X = pd.DataFrame(
            [row]
        )[features]

        prediction = float(
            model.predict(X)[0]
        )

        prediction = max(
            0,
            prediction
        )

        predictions.append(
            {
                "timestamp":
                    future_timestamp.strftime(
                        "%Y-%m-%d %H:%M"
                    ),

                "temperature_c":
                    round(
                        weather[
                            "temperature"
                        ],
                        1,
                    ),

                "humidity_pct":
                    round(
                        weather[
                            "humidity"
                        ],
                        1,
                    ),

                "rain_mm":
                    round(
                        weather[
                            "precipitation"
                        ],
                        2,
                    ),

                "wind_kmh":
                    round(
                        weather[
                            "wind_speed"
                        ],
                        1,
                    ),

                "predicted_demand":
                    round(
                        prediction
                    ),
            }
        )

        demand_history.append(
            prediction
        )

        if len(demand_history) > 24:
            demand_history.pop(0)

    return pd.DataFrame(
        predictions
    )


if __name__ == "__main__":

    result = forecast_next_hours(6)

    print(
        "\nBikeFlow AI — Delhi Demand Forecast"
    )

    print(
        "==================================="
    )

    if result.empty:

        print(
            "No future forecast hours available."
        )

    else:

        print(
            result.to_string(
                index=False
            )
        )