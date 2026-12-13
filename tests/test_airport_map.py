import pandas as pd
from fastapi.testclient import TestClient

import backend.main as main
from analysis.airport_map import calculate_airport_flight_counts


def test_calculates_airport_flight_counts():
    df = pd.DataFrame({
        "origin_airport": ["LAX", "LAX", "JFK", "ORD", "JFK", "LAX"]
    })

    result = calculate_airport_flight_counts(df)

    assert result.iloc[0]["origin_airport"] == "LAX"
    assert result.iloc[0]["flight_count"] == 3
    assert result.iloc[1]["origin_airport"] == "JFK"
    assert result.iloc[1]["flight_count"] == 2
    assert result.iloc[2]["origin_airport"] == "ORD"
    assert result.iloc[2]["flight_count"] == 1


def test_airport_endpoint_returns_flight_counts(monkeypatch):
    sample_flights = pd.DataFrame({
        "origin_airport": ["LAX", "LAX", "DEN", "ORD"]
    })

    monkeypatch.setattr(
        main,
        "query_feature_database",
        lambda query: sample_flights
    )

    client = TestClient(main.app)
    response = client.get("/analysis/airports")

    assert response.status_code == 200
    assert response.json() == [
        {"origin_airport": "LAX", "flight_count": 2},
        {"origin_airport": "DEN", "flight_count": 1},
        {"origin_airport": "ORD", "flight_count": 1}
    ]