"""FastAPI backend for the Flight Delay Explorer"""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from fastapi import FastAPI, HTTPException, Query

from analysis.delay_analysis import get_delay_summary

from analysis.airline_comparison import calculate_airline_stats

from analysis.departure_time_analysis import median_delay_by_min

from analysis.route_analysis import (
    MIN_FLIGHTS, RouteQueryError, filter_flights, route_directions,
    route_matrix, route_stats, route_trend, worst_routes,
)

from analysis.airport_map import calculate_airport_flight_counts


app = FastAPI(title="Flight Delay Explorer API")

FEATURE_DATABASE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "flight-delays-v1.0.0.sqlite"
)

def query_feature_database(query):
    """Run a query against the SQLite database for Sean's features."""
    with closing(sqlite3.connect(FEATURE_DATABASE)) as connection:
        return pd.read_sql_query(query, connection)


@app.get("/")
def home():
    return {"message": "Welcome to the Flight Delay Explorer API"}


@app.get("/analysis/summary")
def get_summary():
    """Return average flight delays and flight counts."""

    df = query_feature_database("SELECT * FROM flights")
    summary = get_delay_summary(df)

    return summary


@app.get("/analysis/causes")
def get_causes():
    """Return the most common causes of flight delays."""

    df = query_feature_database("SELECT * FROM flights")
    summary = get_delay_summary(df)

    return [
        {"cause": cause, "delay_minutes": minutes}
        for cause, minutes in summary["delay_causes"].items()
    ]


@app.get("/analysis/durations")
def get_durations():
    """Return flight counts grouped by delay duration."""

    df = query_feature_database("SELECT * FROM flights")
    summary = get_delay_summary(df)

    return [
        {"duration": duration, "flight_count": count}
        for duration, count in summary["delay_durations"].items()
    ]


@app.get("/analysis/monthly")
def get_monthly():
    """Return average departure and arrival delays by month."""

    df = query_feature_database("SELECT * FROM flights")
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

    df = query_feature_database("""SELECT flight_id, airline_code, arrival_delay_minutes, cancelled FROM flights""")
    airline_stats = calculate_airline_stats(df)

    return (
        airline_stats
        .reset_index()
        .round(2)
        .to_dict(orient="records")
    )


# route analysis
ROUTE_QUERY = """
    SELECT flight_id, flight_date, airline_code, origin_airport,
           dest_airport, arrival_delay_minutes, cancelled, diverted
    FROM flights
"""

def load_route_flights(start_date, end_date, airlines):
    """Load route columns from SQLite and apply the shared route filters."""
    df = query_feature_database(ROUTE_QUERY)

    # Keep dates as "YYYY-MM-DD" text so date filters compare correctly
    df["flight_date"] = df["flight_date"].astype(str).str[:10]

    try:
        return filter_flights(df, start_date, end_date, airlines)
    except RouteQueryError as error:
        raise HTTPException(status_code=400, detail=str(error))


def run_route_query(function, *args, **kwargs):
    """Call a route analysis function, turning bad input into a 400."""
    try:
        return function(*args, **kwargs)
    except RouteQueryError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/analysis/routes")
def get_routes(start_date: str | None = None, end_date: str | None = None,
               airlines: str | None = None):
    """Return flight counts, late rate, cancellation rate and average delay
    for every route."""

    df = load_route_flights(start_date, end_date, airlines)
    return route_stats(df)


@app.get("/analysis/routes/matrix")
def get_route_matrix(metric: str = "late_rate",
                     start_date: str | None = None,
                     end_date: str | None = None,
                     airlines: str | None = None):
    """Return origin x destination cells for the route heatmap.

    metric: late_rate, cancellation_rate or avg_arrival_delay.
    """

    df = load_route_flights(start_date, end_date, airlines)
    return run_route_query(route_matrix, df, metric)


@app.get("/analysis/routes/worst")
def get_worst_routes(metric: str = "late_rate",
                     limit: int = Query(10, ge=1, le=56),
                     min_flights: int = Query(MIN_FLIGHTS, ge=0),
                     start_date: str | None = None,
                     end_date: str | None = None,
                     airlines: str | None = None):
    """Return the routes with the highest late rate, cancellation rate or
    average delay. Routes with fewer than min_flights flights are skipped."""

    df = load_route_flights(start_date, end_date, airlines)
    return run_route_query(worst_routes, df, metric, limit, min_flights)


@app.get("/analysis/routes/{origin}/{dest}/trend")
def get_route_trend(origin: str, dest: str,
                    start_date: str | None = None,
                    end_date: str | None = None,
                    airlines: str | None = None):
    """Return monthly metrics for one route, e.g. /analysis/routes/ATL/DEN/trend."""

    df = load_route_flights(start_date, end_date, airlines)
    trend = run_route_query(route_trend, df, origin, dest)

    if not trend:
        raise HTTPException(
            status_code=404,
            detail=f"No flights from {origin.upper()} to {dest.upper()} "
                   "match these filters",
        )

    return trend


@app.get("/analysis/routes/{origin}/{dest}/directions")
def get_route_directions(origin: str, dest: str,
                         start_date: str | None = None,
                         end_date: str | None = None,
                         airlines: str | None = None):
    """Compare both directions of a route, e.g. ATL -> DEN and DEN -> ATL."""

    df = load_route_flights(start_date, end_date, airlines)
    directions = run_route_query(route_directions, df, origin, dest)

    if not directions:
        raise HTTPException(
            status_code=404,
            detail=f"No flights between {origin.upper()} and {dest.upper()} "
                   "match these filters",
        )

    return directions

@app.get("/analysis/airports")
def get_airports():
    """Return flight counts by origin airport using SQLite."""
    df = query_feature_database("""
        SELECT origin_airport
        FROM flights
    """)

    airport_stats = calculate_airport_flight_counts(df)
    return airport_stats.to_dict(orient="records")

@app.get("/analysis/departure-time")
def get_departure_time():
    """Return the median departure delay at each scheduled departure time."""

    df = query_feature_database("""SELECT scheduled_departure, departure_delay_minutes, cancelled FROM flights""")
    departure_stats = median_delay_by_min(df)

    return departure_stats
