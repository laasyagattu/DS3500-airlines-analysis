import pandas as pd
from fastapi.testclient import TestClient

import backend.main as main


def test_airport_endpoint_returns_flight_counts(monkeypatch):
    sample_flights = pd.DataFrame({
        "origin_airport": ["LAX", "DEN", "ORD"],
        "flight_count": [3, 2, 1]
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
        {"origin_airport": "LAX", "flight_count": 3},
        {"origin_airport": "DEN", "flight_count": 2},
        {"origin_airport": "ORD", "flight_count": 1}
    ]