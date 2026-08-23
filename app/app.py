import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Allow imports from the project root
ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.forecast import forecast_next_hours
from src.optimization import recommend_fleet


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="BikeFlow AI",
    page_icon="🚲",
    layout="wide",
)


# ---------------------------------------------------------
# Premium metallic black UI styling
# ---------------------------------------------------------

st.markdown(
    """
    <style>

    /* =========================================
       METALLIC BLACK PREMIUM THEME
       ========================================= */

    .stApp {
        background:
            radial-gradient(
                circle at 15% 0%,
                rgba(255,255,255,0.055),
                transparent 25%
            ),
            radial-gradient(
                circle at 90% 15%,
                rgba(130,145,160,0.055),
                transparent 28%
            ),
            linear-gradient(
                135deg,
                #08090b 0%,
                #111315 38%,
                #17191c 68%,
                #0b0c0e 100%
            );
        color: #f1f3f5;
    }

    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 2rem;
        max-width: 1450px;
    }

    /* =========================================
       TYPOGRAPHY
       ========================================= */

    h1 {
        font-size: 38px !important;
        font-weight: 760 !important;
        letter-spacing: -1.2px !important;
        color: #f5f6f7 !important;
        margin-bottom: 4px !important;
    }

    h2 {
        font-size: 19px !important;
        font-weight: 500 !important;
        color: #c4c8cc !important;
        margin-top: 0 !important;
    }

    h3 {
        font-size: 22px !important;
        font-weight: 650 !important;
        color: #f0f2f4 !important;
        margin-top: 30px !important;
        margin-bottom: 15px !important;
        letter-spacing: -0.3px !important;
    }

    .stCaption {
        color: #858b92 !important;
        font-size: 13px !important;
    }

    /* =========================================
       METALLIC KPI CARDS
       ========================================= */

    div[data-testid="metric-container"] {
        background:
            linear-gradient(
                145deg,
                rgba(43,46,49,0.96),
                rgba(20,22,24,0.98)
            );

        border: 1px solid rgba(210,215,220,0.13);
        border-radius: 17px;
        padding: 20px 22px;
        min-height: 125px;

        box-shadow:
            inset 0 1px 0 rgba(255,255,255,0.075),
            inset 0 -1px 0 rgba(0,0,0,0.7),
            0 14px 35px rgba(0,0,0,0.42);

        transition: all 0.2s ease;
    }

    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);

        border-color:
            rgba(220,225,230,0.25);

        box-shadow:
            inset 0 1px 0 rgba(255,255,255,0.09),
            0 18px 40px rgba(0,0,0,0.52);
    }

    div[data-testid="stMetricLabel"] {
        font-size: 12px !important;
        font-weight: 600 !important;
        color: #92979d !important;
        margin-bottom: 8px !important;
    }

    div[data-testid="stMetricValue"] {
        font-size: 29px !important;
        font-weight: 720 !important;
        color: #f3f5f6 !important;
        letter-spacing: -0.8px !important;
    }

    /* =========================================
       SIDEBAR
       ========================================= */

    section[data-testid="stSidebar"] {
        background:
            linear-gradient(
                160deg,
                #08090a 0%,
                #111315 55%,
                #0a0b0d 100%
            );

        border-right:
            1px solid rgba(220,225,230,0.10);
    }

    section[data-testid="stSidebar"] h2 {
        font-size: 20px !important;
        color: #f0f2f4 !important;
        font-weight: 700 !important;
    }

    section[data-testid="stSidebar"] label {
        font-size: 13px !important;
        color: #b5bac0 !important;
    }

    /* =========================================
       BUTTONS
       ========================================= */

    .stButton > button {
        min-height: 43px;

        border-radius: 10px;

        border:
            1px solid rgba(220,225,230,0.18);

        background:
            linear-gradient(
                145deg,
                #3a3d40,
                #1b1d20
            );

        color: #f3f4f5;

        font-weight: 650;

        box-shadow:
            inset 0 1px 0 rgba(255,255,255,0.10),
            inset 0 -1px 0 rgba(0,0,0,0.65),
            0 8px 20px rgba(0,0,0,0.38);

        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background:
            linear-gradient(
                145deg,
                #4a4d50,
                #24272a
            );

        border-color:
            rgba(235,238,240,0.30);

        transform: translateY(-1px);

        box-shadow:
            inset 0 1px 0 rgba(255,255,255,0.13),
            0 12px 26px rgba(0,0,0,0.48);
    }

    /* =========================================
       INPUTS
       ========================================= */

    div[data-baseweb="input"] {
        background: #17191b !important;
        border-radius: 9px !important;
        border-color: #3a3d40 !important;
    }

    div[data-baseweb="input"] input {
        color: #f2f3f4 !important;
    }

    div[data-baseweb="select"] > div {
        background: #17191b !important;
        border-color: #3a3d40 !important;
        border-radius: 9px !important;
        color: #f2f3f4 !important;
    }

    /* =========================================
       SLIDER
       ========================================= */

    div[data-testid="stSlider"] {
        padding-top: 5px;
        padding-bottom: 8px;
    }

    /* =========================================
       CHART PANEL
       ========================================= */

    div[data-testid="stVegaLiteChart"],
    div[data-testid="stArrowVegaLiteChart"] {
        background:
            linear-gradient(
                145deg,
                rgba(34,37,40,0.98),
                rgba(16,18,20,0.98)
            );

        border-radius: 18px;

        border:
            1px solid rgba(220,225,230,0.11);

        padding: 10px;

        box-shadow:
            inset 0 1px 0 rgba(255,255,255,0.055),
            0 15px 38px rgba(0,0,0,0.40);
    }

    /* =========================================
       DATAFRAME
       ========================================= */

    div[data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;

        border:
            1px solid rgba(220,225,230,0.12);

        box-shadow:
            0 14px 35px rgba(0,0,0,0.38);
    }

    /* =========================================
       INFO / AI INSIGHT
       ========================================= */

    div[data-testid="stAlert"] {
        border-radius: 15px;

        border:
            1px solid rgba(210,215,220,0.14);

        background:
            linear-gradient(
                145deg,
                rgba(47,50,53,0.94),
                rgba(24,26,28,0.96)
            );

        color: #dfe2e5;

        box-shadow:
            inset 0 1px 0 rgba(255,255,255,0.055),
            0 12px 30px rgba(0,0,0,0.36);
    }

    /* =========================================
       DIVIDER
       ========================================= */

    hr {
        border-color:
            rgba(210,215,220,0.12) !important;

        margin-top: 30px !important;
        margin-bottom: 18px !important;
    }

    /* =========================================
       SPACING
       ========================================= */

    [data-testid="stVerticalBlock"] {
        gap: 0.65rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Header
# ---------------------------------------------------------

st.title("🚲 BikeFlow AI")

st.subheader(
    "AI-Powered Bike Demand Forecasting & Fleet Optimization"
)

st.caption(
    "Delhi mobility intelligence powered by machine learning "
    "and real-time weather forecasts."
)


# ---------------------------------------------------------
# Sidebar controls
# ---------------------------------------------------------

st.sidebar.header("Fleet Controls")

available_fleet = st.sidebar.number_input(
    "Available Bikes",
    min_value=1,
    max_value=10000,
    value=70,
    step=1,
)

safety_buffer_percent = st.sidebar.slider(
    "Safety Buffer",
    min_value=0,
    max_value=30,
    value=8,
    step=1,
)

forecast_hours = st.sidebar.slider(
    "Forecast Horizon",
    min_value=1,
    max_value=24,
    value=6,
    step=1,
)

refresh = st.sidebar.button(
    "🔄 Refresh Forecast",
    use_container_width=True,
)


# ---------------------------------------------------------
# Load forecast
# ---------------------------------------------------------

@st.cache_data(ttl=900)
def load_forecast(hours):
    return forecast_next_hours(hours)


try:

    forecast = load_forecast(forecast_hours)

except Exception as e:

    st.error(
        "Unable to generate the forecast."
    )

    st.exception(e)

    st.stop()


if forecast.empty:

    st.warning(
        "No future forecast data is currently available."
    )

    st.stop()


# ---------------------------------------------------------
# Fleet optimization
# ---------------------------------------------------------

recommendations = []

for _, row in forecast.iterrows():

    result = recommend_fleet(
        predicted_demand=float(
            row["predicted_demand"]
        ),
        safety_buffer=(
            safety_buffer_percent / 100
        ),
        available_fleet=available_fleet,
    )

    recommendations.append(result)


optimization_df = pd.DataFrame(
    recommendations
)


# ---------------------------------------------------------
# Current / next hour summary
# ---------------------------------------------------------

current = forecast.iloc[0]
current_opt = optimization_df.iloc[0]


st.markdown("### 📍 Delhi Mobility Intelligence")


m1, m2, m3, m4 = st.columns(4)


m1.metric(
    "Next Hour Demand",
    f"{int(current['predicted_demand'])} bikes",
)


m2.metric(
    "Recommended Fleet",
    f"{int(current_opt['recommended_fleet'])} bikes",
)


m3.metric(
    "Temperature",
    f"{current['temperature_c']:.1f}°C",
)


m4.metric(
    "Rainfall",
    f"{current['rain_mm']:.1f} mm",
)


# ---------------------------------------------------------
# Weather information
# ---------------------------------------------------------

st.markdown("### 🌦️ Current Forecast Conditions")


w1, w2, w3, w4 = st.columns(4)


w1.metric(
    "Humidity",
    f"{current['humidity_pct']:.0f}%",
)


w2.metric(
    "Wind",
    f"{current['wind_kmh']:.1f} km/h",
)


w3.metric(
    "Available Fleet",
    f"{available_fleet} bikes",
)


w4.metric(
    "Safety Buffer",
    f"{safety_buffer_percent}%",
)


# ---------------------------------------------------------
# Demand forecast chart
# ---------------------------------------------------------

st.markdown("### 📈 Demand Forecast")


chart_df = forecast.copy()

chart_df["timestamp"] = pd.to_datetime(
    chart_df["timestamp"]
)

chart_df = chart_df.set_index(
    "timestamp"
)

st.line_chart(
    chart_df["predicted_demand"],
    height=350,
)


# ---------------------------------------------------------
# Operational plan
# ---------------------------------------------------------

st.markdown("### 🚲 Fleet Deployment Plan")


display_df = forecast[
    [
        "timestamp",
        "temperature_c",
        "humidity_pct",
        "rain_mm",
        "wind_kmh",
        "predicted_demand",
    ]
].copy()


display_df["recommended_fleet"] = (
    optimization_df["recommended_fleet"]
)

display_df["buffer_bikes"] = (
    optimization_df["buffer_bikes"]
)

display_df["fleet_status"] = (
    optimization_df["fleet_status"]
)

display_df.columns = [
    "Time",
    "Temp (°C)",
    "Humidity (%)",
    "Rain (mm)",
    "Wind (km/h)",
    "Predicted Demand",
    "Recommended Fleet",
    "Buffer Bikes",
    "Fleet Status",
]


st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
)


# ---------------------------------------------------------
# Operational insight
# ---------------------------------------------------------

peak_row = forecast.loc[
    forecast["predicted_demand"].idxmax()
]

lowest_row = forecast.loc[
    forecast["predicted_demand"].idxmin()
]


st.markdown("### 🧠 AI Operational Insight")


st.info(
    f"**Peak expected demand:** "
    f"{int(peak_row['predicted_demand'])} bikes at "
    f"{peak_row['timestamp']}.\n\n"
    f"**Lowest expected demand:** "
    f"{int(lowest_row['predicted_demand'])} bikes at "
    f"{lowest_row['timestamp']}."
)


# ---------------------------------------------------------
# Footer
# ---------------------------------------------------------

st.divider()

st.caption(
    "BikeFlow AI • ML demand forecasting • "
    "Real-time weather integration • Fleet optimization"
)