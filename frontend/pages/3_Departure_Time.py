"""Departure time analysis page."""

import logging

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records

logger = logging.getLogger(__name__)


def time_label(minute_of_day):
    """Turn minutes after midnight into standard time, e.g. 385 -> 6:25 AM."""

    hour, minute = minute_of_day // 60 % 24, minute_of_day % 60

    if hour < 12:
        period = "AM"
    else:
        period = "PM"

    return f"{hour % 12 or 12}:{minute:02d} {period}"


st.title("Departure Time Analysis")
st.write(
    "See how a flight's scheduled departure time relates to delays. "
    "Choose your flight time to zoom in."
)

try:
    records = fetch_records("/analysis/departure-time")
except requests.RequestException as error:
    logger.warning(f"Cannot retrieve departure time data: {error}")
    st.error("Cannot load departure time data. Check that the API is running.")
    st.stop()

if not records:
    st.info("No departure time data is available.")
else:
    points = pd.DataFrame(records)

    choice = st.selectbox(
        "What time is your flight?",
        options=["Whole day"] + points["time"].tolist()
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(points["minute_of_day"], points["median_delay"])
    ax.axhline(0, color="gray", linestyle="--")

    # Whole day: labels every 2 hours. Your flight: zoom to 1 hour either side, labels every 15 minutes
    if choice == "Whole day":
        start, end, step = 0, 1440, 120
    else:
        my_flight = points[points["time"] == choice].iloc[0]
        my_minute = int(my_flight["minute_of_day"])

        start = max(my_minute - 60, 0)
        end = min(my_minute + 60, 1440)
        step = 15

        ax.axvline(my_minute, color="red", linestyle=":")
        ax.scatter(my_minute, my_flight["median_delay"], color="red", s=100, zorder=3, label="Your flight")
        ax.legend()

        visible = points[points["minute_of_day"].between(start, end)]
        ax.set_ylim(visible["median_delay"].min() - 2, visible["median_delay"].max() + 2)

    first_tick = (start + step - 1) // step * step
    ticks = list(range(first_tick, end + 1, step))

    ax.set_xlim(start, end)
    ax.set_xticks(ticks)
    ax.set_xticklabels([time_label(tick) for tick in ticks])

    ax.set_title("Median Departure Delay by Scheduled Departure Time")
    ax.set_xlabel("Scheduled Departure Time")
    ax.set_ylabel("Median Departure Delay (Minutes)")
    ax.tick_params(axis="x", rotation=30)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    logger.info(f"Displayed departure times: choice={choice}")