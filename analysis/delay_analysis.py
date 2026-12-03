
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

def analyze_delay_causes(df):
    """Calculate total delay minutes for each major cause."""

    # Only include flights that arrived at least 15 minutes late
    delayed_flights = df[df["arrival_delay_minutes"] >= 15]

    delay_columns = {
        "Carrier": "carrier_delay_minutes",
        "Weather": "weather_delay_minutes",
        "National Air System": "nas_delay_minutes",
        "Security": "security_delay_minutes",
        "Late Aircraft": "late_aircraft_delay_minutes"
    }

    results = {}

    for cause, column in delay_columns.items():
        total_minutes = delayed_flights[column].fillna(0).sum()
        results[cause] = int(total_minutes)

    # Rank causes from highest to lowest
    results = dict(
        sorted(results.items(), key=lambda item: item[1], reverse=True)
    )

    return results
