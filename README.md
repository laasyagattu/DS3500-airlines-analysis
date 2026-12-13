# Flight Delays Explorer

A Streamlit app for exploring delays and cancellations on 2025 US flights between the eight busiest airports (ATL, CLT, DEN, DFW, LAS, LAX, ORD, PHX): 314,627 flights on 56 routes.

The Streamlit frontend sends HTTP requests to a FastAPI backend. The backend queries a SQLite database, runs each feature's analysis, and returns JSON for the frontend to chart.

| Feature | What it does | Owner |
| --- | --- | --- |
| Airline Comparison | Compares airlines by late-arrival and cancellation rates | Sean |
| Major Airport Map | Maps the eight airports, sized by number of flights | Sean |
| Route Explorer | Finds the routes with the most delays and cancellations | Laasya |
| Delay Analysis | Shows average delays, delay causes, delay lengths and monthly trends | Dan |
| Departure Time Analysis | Shows the typical departure delay at each time of day | Elesa |

## Repository Structure

```
DS3500-airlines-analysis/
├── README.md
├── .gitignore
│
├── data/                                  # Not committed
│   └── flight-delays-v1.0.0.sqlite        # SQLite database (download separately)
│
├── analysis/                              # Analysis logic for each feature
│   ├── __init__.py
│   ├── airline_comparison.py              # Airline delay and cancellation rates
│   ├── route_analysis.py                  # Route stats, heatmap, worst routes, monthly trends
│   ├── delay_analysis.py                  # Average delays, causes, durations, monthly delays
│   └── departure_time_analysis.py         # Median delay by scheduled departure time
│
├── backend/
│   ├── __init__.py
│   ├── main.py                            # FastAPI app: SQLite queries and all endpoints
│   └── requirements.txt
│
├── frontend/
│   ├── __init__.py
│   ├── .streamlit/
│   │   └── config.toml                    # App theme
│   ├── Home.py                            # Landing page with links to each feature
│   ├── api_client.py                      # Sends requests to the API and caches responses
│   └── pages/
│       ├── 1_Airline_Comparison.py
│       ├── 2_Route_Explorer.py
│       ├── 3_Delay_Analysis.py
│       ├── 4_Departure_Time_Analysis.py
│       └── 5_Major_Airport_Map.py
│
└── tests/
    ├── test_airline_comparison.py
    ├── test_airport_map.py
    ├── test_route_analysis.py
    ├── test_delay_analysis.py
    └── test_departure_analysis.py
```

## Getting Started

### SQLite Database Setup

The Airline Comparison, Major Airport Map, Route Explorer, Delay Analysis and Departure Time Analysis features use a SQLite database.

1. Download the `flight-delays-v1.0.0.sqlite` database.
2. Place the file in the project's `data/` directory.
3. Make sure the filename is exactly `flight-delays-v1.0.0.sqlite`.

The SQLite database is not committed to the repository, so each user must download it separately.

**Download source:** https://www.analyticsengineering.com/datasets/flight-delays

Select the SQLite database download (`flight-delays-v1.0.0.sqlite`).

### Backend

From the repository root:

```bash
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

The API runs at `http://localhost:8000`. Interactive docs are at `http://localhost:8000/docs`.

### Frontend

In a separate terminal:

```bash
cd frontend
streamlit run Home.py
```

### Caching

The Streamlit frontend uses `st.cache_data` in `frontend/api_client.py` to cache API responses for 5 minutes (300 seconds). Cached responses are reused when the same endpoint and query parameters are requested again, reducing repeated HTTP requests to the FastAPI backend. Requests with different endpoints or parameters receive separate cache entries. The time-to-live (TTL) ensures cached data expires and can be refreshed.

### Running Tests

```bash
python -m pytest -v
```
### Sean's Feature Tests

The following tests cover the Airline Comparison and Major Airport Map features:

**Airline Comparison (`tests/test_airline_comparison.py`)**
- `test_calculates_airline_flight_counts_and_rates`: Checks airline flight counts, delay rates, and cancellation rates.
- `test_delay_threshold_is_greater_than_15_minutes`: Verifies that flights delayed by more than 15 minutes are counted as delayed.
- `test_does_not_modify_original_dataframe`: Checks that the calculation doesn't change the original dataset.
- `test_handles_empty_dataframe`: Checks that the function handles an empty dataset.

**Major Airport Map (`tests/test_airport_map.py`)**
- `test_airport_endpoint_returns_flight_counts`: Checks that the airport API endpoint returns flight counts in the expected format.

Run these tests from the project root with:

```bash
python -m pytest tests/test_airline_comparison.py tests/test_airport_map.py -v
```

### Dan's Feature Tests

The following tests cover the Delay Analysis feature:

**Delay Analysis (`tests/test_delay_analysis.py`)**

- `test_calculate_average_delays`: Tests the calculation of average departure and arrival delays.
- `test_analyze_delay_causes`: Checks the analysis of the most common causes of flight delays.
- `test_analyze_delay_durations`: Verifies that flights are grouped into the correct delay duration categories.
- `test_analyze_monthly_delays`: Tests the calculation of average departure and arrival delays by month.
- `test_get_delay_summary`: Checks that the overall delay summary returns the expected results.

Run these tests from the project root with:

```bash
python -m pytest tests/test_delay_analysis.py -v
```

### Elesa's Feature Tests 
- Departure Time Analysis is a line chart where users can interact by choosing their flight time and see how many minutes it is usually delayed. This helps flyers be more informed when making travel plans. 
The following tests cover the Departure Time Analysis feature:

**Departure Time Analysis (`tests/test_departure_analysis.py`)**

- `test_format_time`: Checks that minutes since midnight convert to 12-hour time, including 12:00 AM, 12:00 PM, 5:45 AM, and 5:45 PM.
- `test_clean_flights`: Checks that cancelled flights and missing delays are removed. 
- `test_hides_times_less_than_min`: Checks that departure times with fewer than 15 flights are hidden from the chart.

Run these tests from the project root with:

```bash
python -m pytest tests/test_departure_analysis.py -v
```

### Laasya's Feature Tests

- Route Explorer lets users find which routes between the eight airports have the most late arrivals and cancellations, using a heatmap of every route, a ranking of the worst routes, and a monthly trend for one route. A flight counts as late if it arrives 15 or more minutes late.

The following tests cover the Route Explorer feature:

**Route Explorer (`tests/test_route_analysis.py`)**

- `test_calculates_route_counts_and_rates`: Checks flight counts, late rate, cancellation rate and average delay for a route, and that a flight exactly 15 minutes late counts as late.
- `test_ranks_worst_routes_and_hides_small_routes`: Checks the worst-routes ranking and that routes with too few flights are left out.
- `test_calculates_monthly_trend_for_one_route`: Checks the monthly trend for a single route.
- `test_route_endpoint_reads_from_sqlite`: Checks that the route endpoint queries a SQLite database and applies the date filter.
- `test_route_endpoints_reject_bad_input`: Checks that unknown airlines, metrics and airports return a 400 error.

Run these tests from the project root with:

```bash
python -m pytest tests/test_route_analysis.py -v
```

## Team

| Feature | Owner |
| --- | --- |
| Airline Comparison | Sean |
| Major Airport Map | Sean |
| Route Explorer | Laasya |
| Departure Time Analysis | Elesa |
| Delay Analysis | Dan |

## Data Source

U.S. Department of Transportation, Bureau of Transportation Statistics. Reporting Carrier On-Time Performance (1987–present), 2025 flights. Prepared as US Flight Delays Dataset (Version 1.0.0) by Analytics Engineering.