import pandas as pd
import pytest

from analysis.airline_comparison import calculate_airline_stats


@pytest.fixture
def sample_flights():
    return pd.DataFrame({
        "flight_id": [1, 2, 3, 4, 5],
        "airline_code": ["AA", "AA", "AA", "DL", "DL"],
        "arrival_delay_minutes": [20, 15, None, 30, 0],
        "cancelled": [0, 0, 1, 0, 0]
    })


def test_calculates_airline_flight_counts_and_rates(sample_flights):
    result = calculate_airline_stats(sample_flights)

    assert result.loc["AA", "total_flights"] == 3
    assert result.loc["AA", "cancelled_flights"] == 1
    assert result.loc["AA", "delayed_flights"] == 1
    assert result.loc["AA", "completed_flights"] == 2
    assert result.loc["AA", "cancellation_rate"] == pytest.approx(100 / 3)
    assert result.loc["AA", "delay_rate"] == pytest.approx(50.0)


def test_delay_threshold_is_greater_than_15_minutes():
    flights = pd.DataFrame({
        "flight_id": [1, 2],
        "airline_code": ["AA", "AA"],
        "arrival_delay_minutes": [15, 16],
        "cancelled": [0, 0]
    })

    result = calculate_airline_stats(flights)

    assert result.loc["AA", "delayed_flights"] == 1
    assert result.loc["AA", "delay_rate"] == pytest.approx(50.0)


def test_does_not_modify_original_dataframe(sample_flights):
    original = sample_flights.copy(deep=True)

    calculate_airline_stats(sample_flights)

    pd.testing.assert_frame_equal(sample_flights, original)


def test_handles_empty_dataframe():
    empty = pd.DataFrame(columns=[
        "flight_id", "airline_code", "arrival_delay_minutes", "cancelled"
    ])

    result = calculate_airline_stats(empty)

    assert result.empty
    assert "delay_rate" in result.columns
    assert "cancellation_rate" in result.columns
