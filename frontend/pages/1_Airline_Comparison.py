
"""Compare airline delay and cancellation rates."""

import altair as alt
import pandas as pd
import streamlit as st

from api_client import fetch_records

st.title("🛫 Airline Comparison")

st.write(
    "Compare arrival delay rates and cancellation rates "
    "across airlines."
)

try:
    airlines = pd.DataFrame(fetch_records("/analysis/airlines"))
    min_flights = st.number_input(
        "Minimum number of flights",
        min_value=0,
        max_value=200000,
        value=0,
        step=1000
    )

    airlines = airlines[airlines["total_flights"] >= min_flights]

    # Arrival delay rate chart
    delay_data = airlines.sort_values(
        "delay_rate", ascending=False
    )

    st.subheader("Arrival Delay Rate by Airline")

    delay_chart = alt.Chart(delay_data).mark_bar().encode(
        x=alt.X("airline_code:N", title="Airline"),
        y=alt.Y("delay_rate:Q", title="Delay Rate (%)"),
        color=alt.Color("delay_rate:Q", title="Delay Rate (%)"),
        tooltip=[
            "airline_code",
            "delay_rate",
            "delayed_flights",
            "total_flights"
        ]
    ).properties(height=350)

    st.altair_chart(delay_chart, use_container_width=True)

    # Cancellation rate chart
    cancellation_data = airlines.sort_values(
        "cancellation_rate", ascending=False
    )

    st.subheader("Cancellation Rate by Airline")

    cancellation_chart = alt.Chart(
        cancellation_data
    ).mark_bar().encode(
        x=alt.X("airline_code:N", title="Airline"),
        y=alt.Y(
            "cancellation_rate:Q",
            title="Cancellation Rate (%)"
        ),
        color=alt.Color(
            "cancellation_rate:Q",
            title="Cancellation Rate (%)"
        ),
        tooltip=[
            "airline_code",
            "cancellation_rate",
            "cancelled_flights",
            "total_flights"
        ]
    ).properties(height=350)

    st.altair_chart(
        cancellation_chart,
        use_container_width=True
    )

    st.subheader("Airline Statistics")
    st.dataframe(airlines, hide_index=True)

except Exception as e:
    st.error(f"Could not load airline data: {e}")
