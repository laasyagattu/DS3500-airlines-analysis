"""Route explorer: which routes have frequent delays and cancellations."""

from datetime import date

import pandas as pd


LATE_THRESHOLD_MINUTES = 15

# Routes with fewer flights than this are left out of the worst-routes ranking
MIN_FLIGHTS = 500

# Metrics a user can rank or color routes by
METRICS = {
    "late_rate": "Late arrival rate (%)",
    "cancellation_rate": "Cancellation rate (%)",
    "avg_arrival_delay": "Average arrival delay (minutes)",
}

ROUTE_COLUMNS = ["origin_airport", "dest_airport"]


class RouteQueryError(ValueError):
    """Raised for invalid filters or parameters. Safe to show the user."""


# Validation

def parse_date(value, name):
    """Parse a YYYY-MM-DD string, or return None if no value was given."""
    if value in (None, ""):
        return None

    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise RouteQueryError(
            f"{name} must be a date in YYYY-MM-DD format, got {value!r}"
        ) from None


def parse_codes(codes, allowed, kind):
    """Turn "aa, dl" or ["AA", "DL"] into a sorted tuple of valid codes."""
    if not codes:
        return ()

    if isinstance(codes, str):
        codes = codes.split(",")

    cleaned = {str(code).strip().upper() for code in codes if str(code).strip()}

    unknown = sorted(cleaned - set(allowed))
    if unknown:
        raise RouteQueryError(f"Unknown {kind}: {', '.join(unknown)}")

    return tuple(sorted(cleaned))


def check_metric(metric):
    """Make sure the metric is one we know how to compute."""
    if metric not in METRICS:
        raise RouteQueryError(
            f"metric must be one of: {', '.join(METRICS)}"
        )

    return metric


def check_airport(df, code):
    """Return an uppercase airport code, or raise if it isn't in the data."""
    code = str(code).strip().upper()
    airports = set(df["origin_airport"]) | set(df["dest_airport"])

    if code not in airports:
        raise RouteQueryError(f"Unknown airport: {code}")

    return code


# Filtering

def filter_flights(df, start_date=None, end_date=None, airlines=None):
    """Keep flights in the date range and (optionally) for some airlines.

    Dates are inclusive YYYY-MM-DD strings. airlines can be a list or a
    comma-separated string. Raises RouteQueryError for bad input.
    """
    start = parse_date(start_date, "start_date")
    end = parse_date(end_date, "end_date")

    if start and end and end < start:
        raise RouteQueryError("end_date must be on or after start_date")

    airlines = parse_codes(airlines, df["airline_code"].unique(), "airline")

    # flight_date is YYYY-MM-DD text, so string comparison works
    mask = pd.Series(True, index=df.index)
    if start:
        mask &= df["flight_date"] >= start.isoformat()
    if end:
        mask &= df["flight_date"] <= end.isoformat()
    if airlines:
        mask &= df["airline_code"].isin(airlines)

    return df[mask]


# Metrics

def calculate_metrics(df, group_columns):
    """Count flights and compute late rate, cancellation rate, avg delay.

    Returns a DataFrame with one row per group.
    """
    flights = df.copy()

    # Missing arrival delay = cancelled or diverted, so it never "arrived"
    flights["arrived"] = flights["arrival_delay_minutes"].notna()
    flights["late"] = (
        flights["arrival_delay_minutes"] >= LATE_THRESHOLD_MINUTES
    )

    stats = flights.groupby(group_columns).agg(
        total_flights=("flight_id", "count"),
        cancelled_flights=("cancelled", "sum"),
        diverted_flights=("diverted", "sum"),
        arrived_flights=("arrived", "sum"),
        late_flights=("late", "sum"),
        avg_arrival_delay=("arrival_delay_minutes", "mean"),
    )

    arrived = stats["arrived_flights"].where(stats["arrived_flights"] > 0)

    stats["late_rate"] = stats["late_flights"] / arrived * 100
    stats["cancellation_rate"] = (
        stats["cancelled_flights"] / stats["total_flights"] * 100
    )

    return stats.reset_index()


def to_records(stats):
    """Turn a stats DataFrame into JSON-friendly dicts (no NaN or numpy)."""
    stats = stats.copy()

    for column in ("late_rate", "cancellation_rate", "avg_arrival_delay"):
        if column in stats:
            stats[column] = stats[column].round(2)

    stats = stats.astype(object).where(stats.notna(), None)

    return [
        {key: (value.item() if hasattr(value, "item") else value)
         for key, value in row.items()}
        for row in stats.to_dict(orient="records")
    ]


# Route explorer analyses

def route_stats(df):
    """Metrics for every route, ordered by origin then destination."""
    stats = calculate_metrics(df, ROUTE_COLUMNS)

    return to_records(stats.sort_values(ROUTE_COLUMNS))


def route_matrix(df, metric="late_rate"):
    """Data for the origin x destination heatmap.

    Returns the list of airports (for the grid's rows and columns) and one
    cell per route. Routes with no flights simply have no cell, including
    the diagonal (an airport to itself).
    """
    check_metric(metric)

    airports = sorted(set(df["origin_airport"]) | set(df["dest_airport"]))
    stats = calculate_metrics(df, ROUTE_COLUMNS) if len(df) else pd.DataFrame()

    cells = []
    for row in to_records(stats):
        cells.append({
            "origin_airport": row["origin_airport"],
            "dest_airport": row["dest_airport"],
            "value": row[metric],
            "total_flights": row["total_flights"],
        })

    return {
        "metric": metric,
        "metric_label": METRICS[metric],
        "airports": airports,
        "cells": cells,
    }


def worst_routes(df, metric="late_rate", limit=10, min_flights=MIN_FLIGHTS):
    """The routes with the highest value of the metric.

    Routes with fewer than min_flights flights are left out so a handful of
    bad days on a tiny route doesn't top the list.
    """
    check_metric(metric)

    if not 1 <= limit <= 56:
        raise RouteQueryError("limit must be between 1 and 56")
    if min_flights < 0:
        raise RouteQueryError("min_flights can't be negative")

    if df.empty:
        return []

    stats = calculate_metrics(df, ROUTE_COLUMNS)
    stats = stats[stats["total_flights"] >= min_flights]
    stats = stats.dropna(subset=[metric])

    # Ties: the route with more flights ranks first
    stats = stats.sort_values([metric, "total_flights"],
                              ascending=[False, False]).head(limit)

    records = to_records(stats)
    for rank, record in enumerate(records, start=1):
        record["rank"] = rank

    return records


def route_directions(df, airport_a, airport_b):
    """Compare both directions of a route, e.g. ATL -> DEN and DEN -> ATL."""
    airport_a = check_airport(df, airport_a)
    airport_b = check_airport(df, airport_b)

    if airport_a == airport_b:
        raise RouteQueryError("Pick two different airports")

    both_ways = df[
        ((df["origin_airport"] == airport_a) & (df["dest_airport"] == airport_b))
        | ((df["origin_airport"] == airport_b) & (df["dest_airport"] == airport_a))
    ]

    if both_ways.empty:
        return []

    stats = calculate_metrics(both_ways, ROUTE_COLUMNS)

    # Put airport_a -> airport_b first
    stats["order"] = (stats["origin_airport"] != airport_a).astype(int)

    return to_records(stats.sort_values("order").drop(columns="order"))


def route_trend(df, origin, dest):
    """Monthly metrics for one route, for the drill-down line chart."""
    origin = check_airport(df, origin)
    dest = check_airport(df, dest)

    if origin == dest:
        raise RouteQueryError("Pick two different airports")

    route = df[(df["origin_airport"] == origin) & (df["dest_airport"] == dest)]

    if route.empty:
        return []

    route = route.assign(month=route["flight_date"].str[:7])   # "2025-06"
    stats = calculate_metrics(route, ["month"]).sort_values("month")

    return to_records(stats)
