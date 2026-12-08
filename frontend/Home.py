import logging
import requests
import streamlit as st

from api_client import fetch_records

st.set_page_config(
    page_title="Flight Delays Explorer",
    page_icon="✈️",
    layout="wide",
)

FEATURES = [
    {
        "icon": "🛫",
        "title": "Airline Comparison",
        "description": "Compare airlines by how often their flights arrive late and how often they're cancelled.",
        "page": "pages/1_Airline_Comparison.py",
    },
    {
        "icon": "🗺️",
        "title": "Route Explorer",
        "description": "Find the routes between major hubs with the most frequent delays and cancellations.",
        "page": "pages/2_Route_Explorer.py",
    },
    {
        "icon": "⏱️",
        "title": "Delay Analysis",
        "description": "Explore how long delays last and what causes them, from weather to late aircraft.",
        "page": "pages/3_Delay_Analysis.py",
    },
    {
        "icon": "⏱️",
        "title": "Departure Time Analysis",
        "description": "See how a flight's scheduled departure time relates to delays based on your specific flight time.",
        "page": "pages/4_Departure_Time_Analysis.py",
    },
    {
        "icon": "📍",
        "title": "Major Airport Map",
        "description": "See each of the eight hub airports on a map, sized by flight volume and colored by delay rate.",
        "page": "pages/5_Major_Airport_Map.py",
    },
]


def feature_card(feature):
    """Render one feature card with a link to its page."""
    with st.container(border=True):
        st.markdown(f"### {feature['icon']} {feature['title']}")
        st.write(feature["description"])
        st.page_link(feature["page"], label=f"Open {feature['title']} →", use_container_width=True)


# Header
st.title("✈️ Flight Delays Explorer")
st.markdown(
    "Explore on-time performance for 2025 flights between the eight busiest US airports: "
    "which airlines, routes, and times of day see the most delays, and why."
)

st.divider()

# Feature cards in a 2x2 grid
st.subheader("Explore the data")

for row_start in range(0, len(FEATURES), 2):
    columns = st.columns(2)
    for column, feature in zip(columns, FEATURES[row_start:row_start + 2]):
        with column:
            feature_card(feature)

st.divider()

# Dataset notes
with st.expander("About the data"):
    st.markdown(
        """
- **Coverage:** 314,627 flights in 2025, between Atlanta, Charlotte, Chicago O'Hare,
  Dallas/Fort Worth, Denver, Las Vegas, Los Angeles, and Phoenix (56 routes).
- **Late:** a flight counts as late if it arrived 15 or more minutes after schedule.
  Cancelled and diverted flights are excluded from delay averages and shown as their own rates.
- **Delay causes** are only reported for flights that arrived 15+ minutes late.
- **Limits:** these results describe routes between these eight hubs only, not US aviation as a whole.
- **Source:** U.S. Department of Transportation, Bureau of Transportation Statistics.
  Prepared as US Flight Delays Dataset (Version 1.0.0) by Analytics Engineering.
        """
    )