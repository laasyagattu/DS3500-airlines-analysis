"""Departure time analysis page."""

import logging

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

from api_client import fetch_records

logger = logging.getLogger(__name__)

LINE_COLOR = "#C8552B"
FILL_COLOR = "rgba(200, 85, 43, 0.25)"
FLIGHT_COLOR = "#FFD166"

st.title("🕒 Departure Time")
st.write("What time of day should you fly to avoid delays?")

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
    points["scheduled_time"] = pd.to_datetime(points["minute_of_day"], unit="m")

    st.subheader("Median departure delay by scheduled time")
    st.caption(
        "Each point is one scheduled departure time. Below the dashed line, flights "
        "usually left early; above it, they left late. Times with fewer than 15 "
        "flights are hidden. Hover over the line for the number of flights."
    )

    col1, col2 = st.columns(2)
    with col1:
        choice = st.selectbox(
            "What time is your flight?",
            options=["Whole day"] + points["time"].tolist()
        )

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=points["scheduled_time"],
        y=points["median_delay"],
        mode="lines",
        line=dict(width=2.5, color=LINE_COLOR),
        fill="tozeroy",
        fillcolor=FILL_COLOR,
        customdata=points[["time", "flights"]],
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Median delay: %{y} min<br>"
            "Flights: %{customdata[1]}<extra></extra>"
        ),
        name="Median delay"
    ))

    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.6)

    if choice == "Whole day":
        fig.update_xaxes(tickformat="%-I %p", dtick=2 * 60 * 60 * 1000)
    else:
        my_flight = points[points["time"] == choice].iloc[0]
        my_time = my_flight["scheduled_time"]
        start = my_time - pd.Timedelta(hours=1)
        end = my_time + pd.Timedelta(hours=1)

        fig.add_vline(x=my_time, line_dash="dot", line_color=FLIGHT_COLOR)
        fig.add_trace(go.Scatter(
            x=[my_time],
            y=[my_flight["median_delay"]],
            mode="markers",
            marker=dict(size=18, color=FLIGHT_COLOR, symbol="star"),
            hovertemplate=f"<b>Your flight: {choice}</b><br>Median delay: %{{y}} min<extra></extra>",
            name="Your flight"
        ))

        fig.update_xaxes(range=[start, end], tickformat="%-I:%M %p", dtick=15 * 60 * 1000)

        visible = points[points["scheduled_time"].between(start, end)]
        fig.update_yaxes(range=[visible["median_delay"].min() - 2, visible["median_delay"].max() + 2])

    fig.update_layout(
        xaxis_title="Scheduled departure time",
        yaxis_title="Median departure delay (min)",
        showlegend=False,
        height=450,
        margin=dict(t=20, l=10, r=10, b=10)
    )
    fig.update_xaxes(showgrid=False)

    st.plotly_chart(fig, use_container_width=True)

    logger.info(f"Displayed departure times: choice={choice}")