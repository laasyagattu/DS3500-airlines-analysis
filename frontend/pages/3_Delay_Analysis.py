
import logging
import random

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

st.title("⏱️ Delay Analysis")
st.write(
    "Explore average flight delays, common causes, "
    "delay durations, and monthly trends."
)

# Average delay summary
st.header("Average Flight Delays")

try:
    summary = fetch_records("/analysis/summary")
except requests.RequestException as error:
    logger.warning(f"Cannot retrieve delay summary: {error}")
    st.error("Cannot load delay summary. Check that the API is running.")
    st.stop()

average_delays = summary.get("average_delays", summary)

st.write(
    "Average departure delay:",
    average_delays.get("average_departure_delay"),
    "minutes"
)

st.write(
    "Average arrival delay:",
    average_delays.get("average_arrival_delay"),
    "minutes"
)

# Delay causes
st.divider()
st.header("Common Causes of Flight Delays")

try:
    cause_records = fetch_records("/analysis/causes")
except requests.RequestException as error:
    logger.warning(f"Cannot retrieve delay causes: {error}")
    st.error("Cannot load delay cause data.")
    st.stop()

if not cause_records:
    st.info("No delay cause data is available.")
else:
    cause_df = pd.DataFrame(cause_records)

    selected_causes = st.multiselect(
        "Choose delay causes to display",
        options=cause_df["cause"].tolist(),
        default=cause_df["cause"].tolist()
    )

    filtered_causes = cause_df[
        cause_df["cause"].isin(selected_causes)
    ]

    if filtered_causes.empty:
        st.info("Select at least one delay cause.")
    else:
        st.dataframe(filtered_causes, hide_index=True)

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.bar(
            filtered_causes["cause"],
            filtered_causes["delay_minutes"]
        )

        ax.set_title("Total Delay Minutes by Cause")
        ax.set_xlabel("Delay Cause")
        ax.set_ylabel("Total Delay Minutes")
        ax.tick_params(axis="x", rotation=30)

        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        logger.info(
            f"Displayed delay causes: causes={len(filtered_causes)}"
        )

# Delay durations
st.divider()
st.header("Flight Delay Durations")

try:
    duration_records = fetch_records("/analysis/durations")
except requests.RequestException as error:
    logger.warning(f"Cannot retrieve delay durations: {error}")
    st.error("Cannot load delay duration data.")
    st.stop()

if not duration_records:
    st.info("No delay duration data is available.")
else:
    duration_df = pd.DataFrame(duration_records)

    selected_durations = st.multiselect(
        "Choose delay durations to display",
        options=duration_df["duration"].tolist(),
        default=duration_df["duration"].tolist()
    )

    filtered_durations = duration_df[
        duration_df["duration"].isin(selected_durations)
    ]

    if filtered_durations.empty:
        st.info("Select at least one delay duration.")
    else:
        st.dataframe(filtered_durations, hide_index=True)

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.bar(
            filtered_durations["duration"],
            filtered_durations["flight_count"]
        )

        ax.set_title("Number of Flights by Delay Duration")
        ax.set_xlabel("Delay Duration")
        ax.set_ylabel("Number of Flights")
        ax.tick_params(axis="x", rotation=20)

        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        logger.info(
            f"Displayed delay durations: categories={len(filtered_durations)}"
        )

# Monthly delay trends
st.divider()
st.header("Monthly Average Delay Trends")

try:
    monthly_records = fetch_records("/analysis/monthly")
except requests.RequestException as error:
    logger.warning(f"Cannot retrieve monthly delays: {error}")
    st.error("Cannot load monthly delay data.")
    st.stop()

if not monthly_records:
    st.info("No monthly delay data is available.")
else:
    monthly_df = pd.DataFrame(monthly_records)

    month_names = [
        "January", "February", "March", "April",
        "May", "June", "July", "August",
        "September", "October", "November", "December"
    ]

    monthly_df["month_name"] = monthly_df["month"].apply(
        lambda month: month_names[month - 1]
    )

    if "selected_months" not in st.session_state:
        st.session_state["selected_months"] = month_names.copy()

    if st.button("Choose 4 Random Months"):
        st.session_state["selected_months"] = sorted(
            random.sample(month_names, 4),
            key=month_names.index
        )

    selected_months = st.multiselect(
        "Choose months to display",
        options=month_names,
        key="selected_months"
    )

    filtered_months = monthly_df[
        monthly_df["month_name"].isin(selected_months)
    ].sort_values("month")

    if filtered_months.empty:
        st.info("Select at least one month to display the trends.")
    else:
        st.dataframe(filtered_months, hide_index=True)

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.plot(
            filtered_months["month_name"],
            filtered_months["departure_delay"],
            marker="o",
            label="Departure Delay"
        )

        ax.plot(
            filtered_months["month_name"],
            filtered_months["arrival_delay"],
            marker="o",
            label="Arrival Delay"
        )

        ax.set_title("Average Departure and Arrival Delays by Month")
        ax.set_xlabel("Month")
        ax.set_ylabel("Average Delay (Minutes)")
        ax.legend()
        ax.tick_params(axis="x", rotation=30)

        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        logger.info(
            f"Displayed monthly trends: months={len(filtered_months)}"
        )
