"""Client for requesting data from the Flight Delay API."""

import requests


API_URL = "http://127.0.0.1:8000"


def fetch_records(endpoint, params=None):
    """Fetch records from the Flight Delay API."""

    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params
    )

    response.raise_for_status()

    return response.json()