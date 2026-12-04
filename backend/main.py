"""FastAPI backend for the Flight Delay Explorer"""
from fastapi import FastAPI

from analysis.delay_analysis import (
    load_flights,
    calculate_average_delays,
    analyze_delay_causes,
    analyze_delay_durations,
    analyze_monthly_delays
)

app = FastAPI(title="Flight Delay Explorer API")


@app.get("/")
def home():
    return {"message": "Welcome to the Flight Delay Explorer API"}


@app.get("/analysis/summary")
def get_summary():
    """Return average flight delays and flight counts."""

    df = load_flights()
    summary = calculate_average_delays(df)

    return summary


@app.get("/analysis/causes")
def get_causes():
    """Return the most common causes of flight delays."""

    df = load_flights()
    causes = analyze_delay_causes(df)

    return [
        {"cause": cause, "delay_minutes": minutes}
        for cause, minutes in causes.items()
    ]


@app.get("/analysis/durations")
def get_durations():
    """Return flight counts grouped by delay duration."""

    df = load_flights()
    durations = analyze_delay_durations(df)

    return [
        {"duration": duration, "flight_count": count}
        for duration, count in durations.items()
    ]

@app.get("/analysis/monthly")
def get_monthly():
    """Return average departure and arrival delays by month."""

    df = load_flights()
    monthly = analyze_monthly_delays(df)

    return [
        {
            "month": month,
            "departure_delay": monthly["departure"][month],
            "arrival_delay": monthly["arrival"][month]
        }
        for month in monthly["departure"]
    ]