import pandas as pd


def build_time_features(df):
    """
    Build leakage-safe temporal and weather features
    for hourly bike-demand forecasting.
    """

    data = df.copy()

    # Convert date + hour into a proper timestamp
    data["timestamp"] = pd.to_datetime(data["dteday"]) + pd.to_timedelta(
        data["hr"], unit="h"
    )

    # Calendar features
    data["hour"] = data["timestamp"].dt.hour
    data["day_of_week"] = data["timestamp"].dt.dayofweek
    data["month"] = data["timestamp"].dt.month
    data["day_of_month"] = data["timestamp"].dt.day

    # Weekend indicator
    data["is_weekend"] = (data["day_of_week"] >= 5).astype(int)

    # Cyclic encoding for hour
    data["hour_sin"] = __import__("numpy").sin(
        2 * __import__("numpy").pi * data["hour"] / 24
    )
    data["hour_cos"] = __import__("numpy").cos(
        2 * __import__("numpy").pi * data["hour"] / 24
    )

    # Cyclic encoding for day of week
    data["dow_sin"] = __import__("numpy").sin(
        2 * __import__("numpy").pi * data["day_of_week"] / 7
    )
    data["dow_cos"] = __import__("numpy").cos(
        2 * __import__("numpy").pi * data["day_of_week"] / 7
    )

    # Weather interaction features
    data["temp_humidity"] = data["temp"] * data["hum"]
    data["bad_weather"] = (data["weathersit"] >= 3).astype(int)

    # Sort chronologically before creating lag features
    data = data.sort_values("timestamp").reset_index(drop=True)

    # Lag demand features
    # These use only previously observed demand values.
    data["lag_1h"] = data["cnt"].shift(1)
    data["lag_2h"] = data["cnt"].shift(2)
    data["lag_24h"] = data["cnt"].shift(24)

    # Rolling demand features using only past observations
    data["rolling_mean_3h"] = data["cnt"].shift(1).rolling(3).mean()
    data["rolling_mean_24h"] = data["cnt"].shift(1).rolling(24).mean()

    return data


def get_model_features():
    """Return the columns used by the forecasting model."""

    return [
        "season",
        "mnth",
        "hr",
        "holiday",
        "weekday",
        "workingday",
        "weathersit",
        "temp",
        "atemp",
        "hum",
        "windspeed",
        "hour_sin",
        "hour_cos",
        "dow_sin",
        "dow_cos",
        "is_weekend",
        "temp_humidity",
        "bad_weather",
        "lag_1h",
        "lag_2h",
        "lag_24h",
        "rolling_mean_3h",
        "rolling_mean_24h",
    ]