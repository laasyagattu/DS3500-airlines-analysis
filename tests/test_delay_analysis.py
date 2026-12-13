
import pandas as pd

from analysis.delay_analysis import (
    calculate_average_delays,
    analyze_delay_causes,
    analyze_delay_durations,
    analyze_monthly_delays,
    get_delay_summary,
)

def sample_flights():
    return pd.DataFrame([
        {
            "flight_date": "2025-01-01",
            "cancelled": 0,
            "diverted": 0,
            "departure_delay_minutes": 10,
            "arrival_delay_minutes": 5,
            "carrier_delay_minutes": 0,
            "weather_delay_minutes": 0,
            "nas_delay_minutes": 0,
            "security_delay_minutes": 0,
            "late_aircraft_delay_minutes": 0,
        },
        {
            "flight_date": "2025-01-15",
            "cancelled": 0,
            "diverted": 0,
            "departure_delay_minutes": 20,
            "arrival_delay_minutes": 20,
            "carrier_delay_minutes": 5,
            "weather_delay_minutes": 2,
            "nas_delay_minutes": 3,
            "security_delay_minutes": 0,
            "late_aircraft_delay_minutes": 10,
        },
        {
            "flight_date": "2025-02-01",
            "cancelled": 0,
            "diverted": 1,
            "departure_delay_minutes": 30,
            "arrival_delay_minutes": 40,
            "carrier_delay_minutes": 1,
            "weather_delay_minutes": 3,
            "nas_delay_minutes": 4,
            "security_delay_minutes": 0,
            "late_aircraft_delay_minutes": 5,
        },
        {
            "flight_date": "2025-02-15",
            "cancelled": 1,
            "diverted": 0,
            "departure_delay_minutes": 100,
            "arrival_delay_minutes": 100,
            "carrier_delay_minutes": 0,
            "weather_delay_minutes": 0,
            "nas_delay_minutes": 0,
            "security_delay_minutes": 0,
            "late_aircraft_delay_minutes": 0,
        },
        {
            "flight_date": "2025-03-01",
            "cancelled": 0,
            "diverted": 0,
            "departure_delay_minutes": -5,
            "arrival_delay_minutes": -2,
            "carrier_delay_minutes": 0,
            "weather_delay_minutes": 0,
            "nas_delay_minutes": 0,
            "security_delay_minutes": 0,
            "late_aircraft_delay_minutes": 0,
        },
        {
            "flight_date": "2025-02-20",
            "cancelled": 0,
            "diverted": 0,
            "departure_delay_minutes": 0,
            "arrival_delay_minutes": 15,
            "carrier_delay_minutes": 4,
            "weather_delay_minutes": 0,
            "nas_delay_minutes": 1,
            "security_delay_minutes": 2,
            "late_aircraft_delay_minutes": 3,
        },
    ])

def test_calculate_average_delays():
    df = sample_flights()

    result = calculate_average_delays(df)

    assert result["average_departure_delay"] == 11.0
    assert result["average_arrival_delay"] == 9.5
    assert result["departure_flights"] == 5
    assert result["arrival_flights"] == 4


def test_analyze_delay_causes():
    df = sample_flights()

    result = analyze_delay_causes(df)

    assert result == {
        "Late Aircraft": 18,
        "Carrier": 10,
        "National Air System": 8,
        "Weather": 5,
        "Security": 2,
    }


def test_analyze_delay_durations():
    df = sample_flights()

    result = analyze_delay_durations(df)

    assert result == {
        "1-15 minutes": 2,
        "16-30 minutes": 1,
        "31-60 minutes": 0,
        "61-120 minutes": 0,
        "Over 120 minutes": 0,
    }


def test_analyze_monthly_delays():
    df = sample_flights()

    result = analyze_monthly_delays(df)

    assert result["departure"] == {
        1: 15.0,
        2: 15.0,
        3: -5.0,
    }

    assert result["arrival"] == {
        1: 12.5,
        2: 15.0,
        3: -2.0,
    }


def test_get_delay_summary():
    df = sample_flights()

    result = get_delay_summary(df)

    assert "average_delays" in result
    assert "delay_causes" in result
    assert "delay_durations" in result
    assert "monthly_delays" in result

