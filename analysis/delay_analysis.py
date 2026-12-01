
"""Delay analysis for the 2025 US Flight Delays dataset."""
from pathlib import Path

import pandas as pd

# Find the dataset
DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "flight-delays-v1.0.0-source-csv"
    / "flights.csv"
)

def load_flights():
    """Load the flight dataset."""
    return pd.read_csv(DATA_PATH)

def calculate_average_delays(df):
    """Calculate average departure and arrival delays."""

    # Exclude cancelled flights
    completed_flights = df[df["cancelled"] == 0]

    # Calculate average departure delay
    average_departure = completed_flights[
        "departure_delay_minutes"
    ].mean()

    # Exclude diverted flights for arrival delay
    arrival_flights = completed_flights[
        completed_flights["diverted"] == 0
    ]

    average_arrival = arrival_flights[
        "arrival_delay_minutes"
    ].mean()

    return {
        "average_departure_delay": round(average_departure, 2),
        "average_arrival_delay": round(average_arrival, 2),
        "departure_flights": completed_flights[
            "departure_delay_minutes"
        ].count(),
        "arrival_flights": arrival_flights[
            "arrival_delay_minutes"
        ].count()
    }
