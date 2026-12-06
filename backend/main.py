"""FastAPI backend for the Flight Delay Explorer"""

from fastapi import FastAPI

from analysis.delay_analysis import load_flights, get_delay_summary

from analysis.airline_comparison import calculate_airline_stats


app = FastAPI(title="Flight Delay Explorer API")


@app.get("/")
def home():
    return {"message": "Welcome to the Flight Delay Explorer API"}


@app.get("/analysis/summary")
def get_summary():
    """Return average flight delays and flight counts."""

    df = load_flights()
    summary = get_delay_summary(df)

    return summary


@app.get("/analysis/causes")
def get_causes():
    """Return the most common causes of flight delays."""

    df = load_flights()
    summary = get_delay_summary(df)

    return [
        {"cause": cause, "delay_minutes": minutes}
        for cause, minutes in summary["delay_causes"].items()
    ]


@app.get("/analysis/durations")
def get_durations():
    """Return flight counts grouped by delay duration."""

    df = load_flights()
    summary = get_delay_summary(df)

    return [
        {"duration": duration, "flight_count": count}
        for duration, count in summary["delay_durations"].items()
    ]


@app.get("/analysis/monthly")
def get_monthly():
    """Return average departure and arrival delays by month."""

    df = load_flights()
    summary = get_delay_summary(df)

    monthly = summary["monthly_delays"]

    return [
        {
            "month": month,
            "departure_delay": monthly["departure"][month],
            "arrival_delay": monthly["arrival"][month]
        }
        for month in monthly["departure"]
    ]

@app.get("/analysis/airlines")
def get_airlines():
    """Return airline delay and cancellation statistics."""

    df = load_flights()
    airline_stats = calculate_airline_stats(df)

    return (
        airline_stats
        .reset_index()
        .round(2)
        .to_dict(orient="records")
    )

@app.get("/analysis/airports")
def get_airports():
    """Return flight counts by origin airport."""

    df = load_flights()

    airport_stats = (
        df.groupby("origin_airport")
        .size()
        .reset_index(name="flight_count")
        .sort_values("flight_count", ascending=False)
    )

    return airport_stats.to_dict(orient="records")