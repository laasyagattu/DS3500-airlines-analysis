import pandas as pd

def calculate_airline_stats(df):
    """
    Calculate delay and cancellation statistics for each airline.
    """
    df = df.copy()
    df["delayed"] = df["arrival_delay_minutes"] > 15

    airline_stats = df.groupby("airline_code").agg(
        total_flights=("flight_id", "count"),
        cancelled_flights=("cancelled", "sum"),
        delayed_flights=("delayed", "sum"),
        completed_flights=("arrival_delay_minutes", "count")
    )

    airline_stats["cancellation_rate"] = (
        airline_stats["cancelled_flights"] / airline_stats["total_flights"] * 100
    )

    airline_stats["delay_rate"] = (
        airline_stats["delayed_flights"] / airline_stats["completed_flights"] * 100
    )

    return airline_stats