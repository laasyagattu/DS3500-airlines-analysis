
"""Delay analysis for the 2025 US Flight Delays dataset."""
import pandas as pd

def calculate_average_delays(df):
    """Calculate average departure and arrival delays."""

    # Exclude cancelled flights
    completed_flights = df[df["cancelled"] == 0]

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
        "average_departure_delay": float(round(average_departure, 2)),
        "average_arrival_delay": float(round(average_arrival, 2)),
        "departure_flights": int(len(completed_flights)),
        "arrival_flights": int(len(arrival_flights))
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

    return dict(
        sorted(results.items(), key=lambda item: item[1], reverse=True)
    )


def analyze_delay_durations(df):
    """Group arrival delays into duration categories."""

    completed_flights = df[
        (df["cancelled"] == 0) &
        (df["diverted"] == 0)
    ]

    delayed_flights = completed_flights[
        completed_flights["arrival_delay_minutes"] > 0
    ].copy()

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

    delay_counts = delayed_flights["delay_category"].value_counts(
        sort=False
    )

    return {
        category: int(count)
        for category, count in delay_counts.items()
    }


def analyze_monthly_delays(df):
    """Calculate average departure and arrival delays by month."""

    completed_flights = df[df["cancelled"] == 0].copy()

    completed_flights["flight_date"] = pd.to_datetime(
        completed_flights["flight_date"]
    )

    completed_flights["month"] = (
        completed_flights["flight_date"].dt.month
    )

    monthly_departure = completed_flights.groupby("month")[
        "departure_delay_minutes"
    ].mean()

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

    return {
        "average_delays": calculate_average_delays(df),
        "delay_causes": analyze_delay_causes(df),
        "delay_durations": analyze_delay_durations(df),
        "monthly_delays": analyze_monthly_delays(df)
    }
