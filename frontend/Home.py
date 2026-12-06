import logging
import requests
import streamlit as st

from api_client import fetch_records

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Flight Delay Explorer",
    page_icon="✈️",
    layout="wide",
)

st.title("Flight Delay and Cancellation Explorer")
st.write(
    "Explore flight data to find airlines, routes, and departure "
    "times with the best chance of avoiding delays and cancellations."
)

st.header("Project Overview")

st.markdown("""
Use the navigation pages to explore four areas of flight performance:

- **Airline Comparison:** Compare delay and cancellation performance.
- **Route Explorer:** Investigate delays across different routes.
- **Departure Time:** Explore how departure times affect delays.
- **Delay Analysis:** Examine delay durations and common causes.
""")

st.divider()

st.header("Flight Data Summary")

try:
    records = fetch_records("/analysis/summary")
except requests.RequestException as error:
    logger.warning(f"Cannot retrieve flight summary: {error}")
    st.error("Cannot load flight data. Check that the API is running.")
    st.stop()

if not records:
    st.info("No flight summary data is currently available.")
else:
    st.write("The following summary comes from our Flight Delay API.")
    st.json(records)
    logger.info("Displayed flight summary.")

st.info(
    "Select an analysis page from the sidebar to explore the project."
)
