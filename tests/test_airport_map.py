import pandas as pd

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