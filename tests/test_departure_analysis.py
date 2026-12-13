
import pandas as pd
import pytest

from analysis.departure_time_analysis import format_time, clean_flights, median_delay_by_min


@pytest.fixture
def sample_flights():
    return pd.DataFrame({
        "scheduled_departure": ["00:00", "12:00", "05:45", "17:45"],
        "departure_delay_minutes": [0, 36, None, 4],
        "cancelled": [0, 0, 1, 0]
    })


def test_format_time():
    assert format_time(0) == "12:00 AM"
    assert format_time(720) == "12:00 PM"
    assert format_time(345) == "5:45 AM"
    assert format_time(1065) == "5:45 PM"


def test_clean_flights(sample_flights):
    result = clean_flights(sample_flights)

    assert len(result) == 3
    assert (result["cancelled"] == 0).all()
    assert list(result["minute_of_day"]) == [0, 720, 1065]


#min flights needed is 15 
def test_hides_times_less_than_min(sample_flights):
    result = median_delay_by_min(sample_flights)

    assert result == []