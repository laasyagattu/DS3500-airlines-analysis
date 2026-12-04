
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
    """Calculate total delay minutes for each cause."""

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

    # Ranked causes from highest to lowest
    results = dict(
        sorted(results.items(), key=lambda item: item[1], reverse=True)
    )

    return results


def analyze_delay_durations(df):
    """Group arrival delays into duration categories."""

    # Exclude cancelled/diverted flights
    completed_flights = df[
        (df["cancelled"] == 0) &
        (df["diverted"] == 0)
    ]

    # Keep flights that arrived late
    delayed_flights = completed_flights[
        completed_flights["arrival_delay_minutes"] > 0
    ].copy()

    # Group delays categories
    bins = [0, 15, 30, 60, 120, float("inf")]

    labels = [
        "1-15 minutes",
        "16-30 minutes",
        "31-60 minutes",
        "61-120 minutes",
        "Over 120 minutes"
    ]

    delayed_flights["delay_category"] = pd.cut(
        delayed_flights["arrival_delay_minutes"],
        bins=bins,
        labels=labels
    )

    # Count flights in each category
    delay_counts = delayed_flights["delay_category"].value_counts(
        sort=False
    )

    return {
        category: int(count)
        for category, count in delay_counts.items()
    }

def analyze_monthly_delays(df):
    """Calculate average departure and arrival delays by month."""

    # Exclude cancelled flights
    completed_flights = df[df["cancelled"] == 0].copy()

    # Convert flight date into a value
    completed_flights["flight_date"] = pd.to_datetime(
        completed_flights["flight_date"]
    )

    # Extract month
    completed_flights["month"] = (
        completed_flights["flight_date"].dt.month
    )

    # Calculate monthly departure delays
    monthly_departure = completed_flights.groupby("month")[
        "departure_delay_minutes"
    ].mean()

    # Excludes diverted flights from arrival
    arrival_flights = completed_flights[
        completed_flights["diverted"] == 0
    ]

    monthly_arrival = arrival_flights.groupby("month")[
        "arrival_delay_minutes"
    ].mean()

    return {
        "departure": monthly_departure.round(2).to_dict(),
        "arrival": monthly_arrival.round(2).to_dict()
    }

def get_delay_summary(df):
    """Combine all delay analysis results into one summary."""

    summary = {
        "average_delays": calculate_average_delays(df),
        "delay_causes": analyze_delay_causes(df),
        "delay_durations": analyze_delay_durations(df),
        "monthly_delays": analyze_monthly_delays(df)
    }

    return summary