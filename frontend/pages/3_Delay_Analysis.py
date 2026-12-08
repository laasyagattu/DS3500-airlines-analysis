
import logging
import pandas as pd
import requests
import streamlit as st
import matplotlib.pyplot as plt
from api_client import fetch_records

#Logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)

logger = logging.getLogger(__name__)


#Title
st.title("⏱️ Delay Analysis")

st.write(
    "Which airline, route, and departure time give me "
    "the best chance of avoiding flight delays and cancellations?"
)

# 1. Average Flight Delays
st.header("Average Flight Delays")

try:
    summary = fetch_records("/analysis/summary")

except requests.RequestException as error:
    logger.warning(f"Cannot retrieve delay summary: {error}")
    st.error("Cannot load delay summary. Check that the API is running.")
    st.stop()


average_delays = summary.get("average_delays", summary)

departure_avg = average_delays.get("average_departure_delay", 0) or 0
arrival_avg = average_delays.get("average_arrival_delay", 0) or 0

departure_count = average_delays.get("departure_flights", 0) or 0
arrival_count = average_delays.get("arrival_flights", 0) or 0


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Average Departure Delay",
    f"{float(departure_avg):.2f} min"
)

col2.metric(
    "Average Arrival Delay",
    f"{float(arrival_avg):.2f} min"
)

col3.metric(
    "Departure Flights",
    f"{int(departure_count):,}"
)

col4.metric(
    "Arrival Flights",
    f"{int(arrival_count):,}"
)

st.caption(
    "Cancelled flights are excluded from departure averages. "
    "Diverted flights are excluded from arrival averages."
)

# 2. Common Causes of Flight Delays
st.divider()

st.header("Common Causes of Flight Delays")

st.write(
    "Choose which delay causes you want to compare."
)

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

    cause_df["delay_minutes"] = pd.to_numeric(
        cause_df["delay_minutes"],
        errors="coerce"
    )

    cause_df = cause_df.dropna(
        subset=["cause", "delay_minutes"]
    )

    cause_df = cause_df.sort_values(
        "delay_minutes",
        ascending=False
    )

    selected_causes = st.multiselect(
        "Select delay causes",
        options=cause_df["cause"].tolist(),
        default=[]
    )

    filtered_causes = cause_df[
        cause_df["cause"].isin(selected_causes)
    ]

    if filtered_causes.empty:
        st.info("Select one or more delay causes to view the comparison.")

    else:
        chart_causes = filtered_causes.sort_values(
            "delay_minutes",
            ascending=False
        )

        st.bar_chart(
            chart_causes,
            x="cause",
            y="delay_minutes"
        )

        logger.info(
            f"Displayed delay causes: {len(filtered_causes)}"
        )

# 3. Flight Delay Durations
st.divider()

st.header("Flight Delay Durations")

st.write(
    "Explore how many flights experienced different lengths of arrival delays."
)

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

    duration_df["flight_count"] = pd.to_numeric(
        duration_df["flight_count"],
        errors="coerce"
    )

    duration_df = duration_df.dropna(
        subset=["duration", "flight_count"]
    )

    duration_order = [
        "1-15 minutes",
        "16-30 minutes",
        "31-60 minutes",
        "61-120 minutes",
        "Over 120 minutes"
    ]

    duration_df["duration"] = pd.Categorical(
        duration_df["duration"],
        categories=duration_order,
        ordered=True
    )

    duration_df = duration_df.dropna(
        subset=["duration"]
    )

    duration_df = duration_df.sort_values("duration")

    selected_durations = st.multiselect(
        "Choose delay durations to display",
        options=duration_order,
        default=[]
    )

    display_type = st.radio(
        "Choose how to compare delays",
        ["Number of Flights", "Percentage of Flights"],
        horizontal=True
    )

    filtered_durations = duration_df[
        duration_df["duration"].isin(selected_durations)
    ].copy()

    if filtered_durations.empty:
        st.info("Select at least one delay duration.")

    else:
        if display_type == "Percentage of Flights":
            total_flights = duration_df["flight_count"].sum()

            if total_flights > 0:
                filtered_durations["percentage"] = (
                    filtered_durations["flight_count"]
                    / total_flights * 100
                )
            else:
                filtered_durations["percentage"] = 0

            chart_durations = filtered_durations[
                ["duration", "percentage"]
            ]

            st.bar_chart(
                chart_durations,
                x="duration",
                y="percentage"
            )

        else:
            chart_durations = filtered_durations[
                ["duration", "flight_count"]
            ]

            st.bar_chart(
                chart_durations,
                x="duration",
                y="flight_count"
            )

        logger.info(
            f"Displayed delay durations: {len(filtered_durations)}"
        )

# 4. Monthly Average Delay Trends
st.divider()

st.header("Monthly Average Delay Trends")

st.write(
    "Compare average departure and arrival delays across different months or seasons."
)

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
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December"
    ]

    monthly_df["month"] = pd.to_numeric(
        monthly_df["month"],
        errors="coerce"
    )

    monthly_df = monthly_df.dropna(subset=["month"])

    monthly_df["month"] = monthly_df["month"].astype(int)

    monthly_df["month_name"] = monthly_df["month"].apply(
        lambda month: month_names[month - 1]
        if 1 <= month <= 12 else None
    )

    monthly_df = monthly_df.dropna(subset=["month_name"])

    monthly_df["departure_delay"] = pd.to_numeric(
        monthly_df["departure_delay"],
        errors="coerce"
    )

    monthly_df["arrival_delay"] = pd.to_numeric(
        monthly_df["arrival_delay"],
        errors="coerce"
    )

    monthly_df = monthly_df.sort_values("month")

    monthly_df["season"] = monthly_df["month"].apply(
        lambda month:
        "Winter" if month in [12, 1, 2] else
        "Spring" if month in [3, 4, 5] else
        "Summer" if month in [6, 7, 8] else
        "Fall"
    )

    time_period = st.selectbox(
        "Choose a time period",
        ["Months", "Seasons"]
    )

    if time_period == "Months":
        available_periods = month_names

        selected_periods = st.multiselect(
            "Choose months to display",
            options=available_periods,
            default=[]
        )

        chart_df = monthly_df[
            monthly_df["month_name"].isin(selected_periods)
        ].copy()

        chart_df["period"] = chart_df["month_name"]

        chart_df = chart_df.sort_values("month")

    else:
        season_order = [
            "Winter",
            "Spring",
            "Summer",
            "Fall"
        ]

        available_periods = season_order

        selected_periods = st.multiselect(
            "Choose seasons to display",
            options=available_periods,
            default=[]
        )

        chart_df = monthly_df[
            monthly_df["season"].isin(selected_periods)
        ].copy()

        chart_df = chart_df.groupby("season", observed=True)[
            ["departure_delay", "arrival_delay"]
        ].mean().reset_index()

        chart_df["period"] = pd.Categorical(
            chart_df["season"],
            categories=season_order,
            ordered=True
        )

        chart_df = chart_df.sort_values("period")

    trend_type = st.radio(
        "Choose which delays to compare",
        ["Both", "Departure Delays", "Arrival Delays"],
        horizontal=True
    )

    if chart_df.empty:
        st.info("Select at least one month or season to view the trends.")

    else:
        fig, ax = plt.subplots(figsize=(10, 5))

        if trend_type in ["Both", "Departure Delays"]:
            ax.plot(
                chart_df["period"],
                chart_df["departure_delay"],
                marker="o",
                label="Departure Delays"
            )

        if trend_type in ["Both", "Arrival Delays"]:
            ax.plot(
                chart_df["period"],
                chart_df["arrival_delay"],
                marker="o",
                label="Arrival Delays"
            )

        ax.set_xlabel("Month / Season")
        ax.set_ylabel("Average Delay (Minutes)")
        ax.set_ylim(0, 25)

        ax.set_title("Average Flight Delays")
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.xticks(rotation=30)
        plt.tight_layout()

        st.pyplot(fig)

        plt.close(fig)

        logger.info(
            f"Displayed delay trends: period={time_period}, "
            f"selections={len(selected_periods)}"
        )
