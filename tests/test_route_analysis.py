import math
import sqlite3
from contextlib import closing

import pandas as pd
import pytest
from fastapi.testclient import TestClient

import backend.main as main
from analysis.route_analysis import route_stats, route_trend, worst_routes


@pytest.fixture
def sample_flights():
    # ATL -> DEN: 20, 5, cancelled, diverted, 30 minutes late
    # DEN -> ATL: 15, 14 minutes late
    # ATL -> LAX: 10 minutes early
    return pd.DataFrame({
        "flight_id": ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8"],
        "flight_date": ["2025-01-05", "2025-01-06", "2025-01-07", "2025-02-03",
                        "2025-02-05", "2025-01-08", "2025-01-09", "2025-02-10"],
        "airline_code": ["AA", "AA", "AA", "AA", "AA", "DL", "DL", "AA"],
        "origin_airport": ["ATL", "ATL", "ATL", "ATL", "ATL", "DEN", "DEN", "ATL"],
        "dest_airport": ["DEN", "DEN", "DEN", "DEN", "DEN", "ATL", "ATL", "LAX"],
        "arrival_delay_minutes": [20, 5, math.nan, math.nan, 30, 15, 14, -10],
        "cancelled": [0, 0, 1, 0, 0, 0, 0, 0],
        "diverted": [0, 0, 0, 1, 0, 0, 0, 0],
    })


def by_route(rows):
    return {(row["origin_airport"], row["dest_airport"]): row for row in rows}


def test_calculates_route_counts_and_rates(sample_flights):
    routes = by_route(route_stats(sample_flights))

    atl_den = routes[("ATL", "DEN")]
    assert atl_den["total_flights"] == 5
    assert atl_den["late_rate"] == 66.67          # 2 late / 3 arrived
    assert atl_den["cancellation_rate"] == 20.0   # 1 cancelled / 5
    assert atl_den["avg_arrival_delay"] == 18.33  # (20 + 5 + 30) / 3

    # A flight exactly 15 minutes late counts as late
    assert routes[("DEN", "ATL")]["late_rate"] == 50.0


def test_ranks_worst_routes_and_hides_small_routes(sample_flights):
    worst = worst_routes(sample_flights, "late_rate", limit=10, min_flights=2)

    assert [(row["origin_airport"], row["dest_airport"]) for row in worst] == [
        ("ATL", "DEN"), ("DEN", "ATL")]           # ATL -> LAX has 1 flight
    assert [row["rank"] for row in worst] == [1, 2]


def test_calculates_monthly_trend_for_one_route(sample_flights):
    trend = route_trend(sample_flights, "ATL", "DEN")

    assert [row["month"] for row in trend] == ["2025-01", "2025-02"]
    assert trend[0]["total_flights"] == 3
    assert trend[1]["late_rate"] == 100.0         # 1 late / 1 arrived


def test_route_endpoint_reads_from_sqlite(sample_flights, tmp_path, monkeypatch):
    database = tmp_path / "test.sqlite"
    with closing(sqlite3.connect(database)) as connection:
        sample_flights.to_sql("flights", connection, index=False)

    monkeypatch.setattr(main, "FEATURE_DATABASE", database)
    client = TestClient(main.app)

    response = client.get("/analysis/routes", params={
        "start_date": "2025-01-01", "end_date": "2025-01-31"})

    assert response.status_code == 200
    routes = by_route(response.json())
    assert routes[("ATL", "DEN")]["total_flights"] == 3   # January only


def test_route_endpoints_reject_bad_input(sample_flights, monkeypatch):
    monkeypatch.setattr(main, "query_feature_database",
                        lambda query: sample_flights.copy())
    client = TestClient(main.app)

    assert client.get("/analysis/routes", params={"airlines": "ZZ"}).status_code == 400
    assert client.get("/analysis/routes/matrix", params={"metric": "speed"}).status_code == 400
    assert client.get("/analysis/routes/ATL/XYZ/trend").status_code == 400
