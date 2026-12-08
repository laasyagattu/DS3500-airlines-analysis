
"""Geographic map of major airports in the flight dataset."""

import altair as alt
import pandas as pd
import streamlit as st

from api_client import fetch_records

st.title("📍 Major Airport Map")
st.write("Explore the eight origin airports in our flight dataset. Larger circles represent more flights.")

# Get airport flight counts from the backend
try:
    airports = pd.DataFrame(fetch_records("/analysis/airports"))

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
        lambda airport: coordinates[airport][0]
    )
    airports["longitude"] = airports["origin_airport"].map(
        lambda airport: coordinates[airport][1]
    )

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
    ).project(
        type="albersUsa"
    ).properties(
        width=700,
        height=450
    ).project(
        type="albersUsa"
    ).properties(
        width=700,
        height=450
    )

    final_map = background + airport_map

    st.altair_chart(final_map, use_container_width=True)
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
