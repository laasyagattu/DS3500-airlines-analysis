
"""Geographic map of major airports in the flight dataset."""

import altair as alt
import pandas as pd
import streamlit as st

from api_client import fetch_records

st.title("📍 Major Airport Map")
st.write("Which of the eight major US airports have the highest flight volumes?")

# Get airport flight counts from the backend
try:
    airports = pd.DataFrame(fetch_records("/analysis/airports"))

    if airports.empty:
        st.warning("No airport data is available.")
        st.stop()

    # Add geographic coordinates for each airport
    coordinates = {
        "LAX": (33.9416, -118.4085),
        "DEN": (39.8561, -104.6737),
        "ORD": (41.9742, -87.9073),
        "DFW": (32.8998, -97.0403),
        "LAS": (36.0840, -115.1537),
        "PHX": (33.4342, -112.0116),
        "ATL": (33.6407, -84.4277),
        "CLT": (35.2140, -80.9431),
    }

    airports["latitude"] = airports["origin_airport"].map(
        lambda airport: coordinates.get(airport, (None, None))[0]
    )

    airports["longitude"] = airports["origin_airport"].map(
        lambda airport: coordinates.get(airport, (None, None))[1]
    )

    airports = airports.dropna(subset=["latitude", "longitude"])
    # Select an airport to highlight
    selected_airport = st.selectbox(
        "Search for an airport",
        airports["origin_airport"].tolist()
    )

    airports = airports.dropna(subset=["latitude", "longitude"])

    if airports.empty:
        st.warning("No supported airport locations are available to display.")
        st.stop()

    selected_data = airports[
        airports["origin_airport"] == selected_airport
    ]

    # Create interactive airport map
    airport_map = alt.Chart(airports).mark_circle(
        opacity=0.8,
        stroke="white",
        strokeWidth=1
    ).encode(
        longitude="longitude:Q",
        latitude="latitude:Q",
        size=alt.Size(
            "flight_count:Q",
            title="Number of Flights",
            scale=alt.Scale(range=[100, 1200])
        ),
        color=alt.Color(
            "flight_count:Q",
            title="Number of Flights",
            scale=alt.Scale(scheme="blues")
        ),
        tooltip=[
            alt.Tooltip("origin_airport:N", title="Airport"),
            alt.Tooltip("flight_count:Q", title="Flights", format=",")
        ]
    ).properties(
        width=700,
        height=450,
        title="Flight Volume by Origin Airport"
    ).project(
        type="albersUsa"
    )

    # Highlight the selected airport
    highlight = alt.Chart(selected_data).mark_circle(
        size=1500,
        color="orange",
        stroke="black",
        strokeWidth=2
    ).encode(
        longitude="longitude:Q",
        latitude="latitude:Q",
        tooltip=[
            alt.Tooltip("origin_airport:N", title="Selected Airport"),
            alt.Tooltip("flight_count:Q", title="Total Flights", format=",")
        ]
    ).project(
        type="albersUsa"
    )

    # Add a map background
    us_map = alt.topo_feature(
        "https://cdn.jsdelivr.net/npm/vega-datasets@v1.29.0/data/us-10m.json",
        "states"
    )

    background = alt.Chart(us_map).mark_geoshape(
        fill="lightgray",
        stroke="white"
    ).encode(
        tooltip=alt.value(None)
    )

    final_map = background + airport_map + highlight

    st.altair_chart(final_map, use_container_width=True)
    # Display statistics for the selected airport
    airport_info = selected_data.iloc[0]

    st.subheader(f"{selected_airport} Airport Statistics")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Flights",
            f"{airport_info['flight_count']:,}"
        )

    with col2:
        flight_share = (
            airport_info["flight_count"] / airports["flight_count"].sum()
        ) * 100

        st.metric(
            "Share of Dataset Flights",
            f"{flight_share:.1f}%"
        )
    st.subheader("Airport Flight Counts")
    st.dataframe(
        airports[["origin_airport", "flight_count"]].rename(
            columns={
                "origin_airport": "Airport",
                "flight_count": "Number of Flights"
            }
        ),
        hide_index=True
    )

except Exception as e:
    st.error(f"Could not load airport data: {e}")
