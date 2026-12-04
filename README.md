## Repository Structure

```
flight-delays-app/
├── README.md
├── .gitignore
│
├── backend/
│   ├── requirements.txt
│   ├── data/
│   │   ├── raw/                    # Source CSVs (not committed)
│   │   ├── sample/                 # Small sample CSVs for quick setup
│   │   └── flights.db              # Built by load script (not committed)
│   │
│   ├── core/                       # Shared foundation
│   │   ├── config.py               # DB path, cache TTL, thresholds
│   │   ├── cleaning.py             # Data cleaning functions (MP1)
│   │   ├── validation.py           # Input validation (MP1)
│   │   ├── database.py             # Connection, schema, indexes (MP3)
│   │   ├── queries.py              # Shared SQL helpers (MP3)
│   │   ├── metrics.py              # Late rate and cancellation rate definitions
│   │   └── cache.py                # Cache keys, TTL, invalidation
│   │
│   ├── api/                        # FastAPI server (MP2)
│   │   ├── main.py                 # App setup, routers, logging, error handling
│   │   ├── schemas.py              # Pydantic request/response models
│   │   ├── dependencies.py         # Shared filter parsing
│   │   └── routers/
│   │       ├── airlines.py         # Airline comparison
│   │       ├── routes.py           # Route explorer
│   │       ├── departure_time.py   # Departure time analysis
│   │       ├── delays.py           # Delay analysis
│   │       └── admin.py            # Data loading and cache invalidation
│   │
│   ├── scripts/
│   │   └── load_data.py            # Cleans raw CSVs and builds flights.db
│   │
│   └── tests/
│       ├── conftest.py             # Test fixture database
│       ├── test_cleaning.py
│       ├── test_validation.py
│       ├── test_cache.py
│       ├── test_airlines.py
│       ├── test_routes.py
│       ├── test_departure_time.py
│       └── test_delays.py
│
└── frontend/
    ├── requirements.txt
    ├── Home.py                     # Landing page with summary KPIs
    ├── api_client.py               # All HTTP requests to the backend
    ├── config.py                   # API base URL
    ├── components/
    │   ├── filters.py              # Shared sidebar filters
    │   └── errors.py               # API error display
    ├── pages/
    │   ├── 1_Airline_Comparison.py
    │   ├── 2_Route_Explorer.py
    │   ├── 3_Departure_Time.py
    │   └── 4_Delay_Analysis.py
    └── tests/
        └── test_api_client.py
```

## Getting Started

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m scripts.load_data
uvicorn api.main:app --reload
```

The API runs at `http://localhost:8000`. Interactive docs are at `http://localhost:8000/docs`.

### Frontend

In a separate terminal:

```bash
cd frontend
pip install -r requirements.txt
streamlit run Home.py
```

### Running Tests

```bash
cd backend
pytest
```

## Team

| Feature | Owner |
| --- | --- |
| Airline Comparison | Sean |
| Route Explorer | Laasya |
| Departure Time Analysis | Elesa |
| Delay Analysis | Dan |

## Data Source

U.S. Department of Transportation, Bureau of Transportation Statistics. Reporting Carrier On-Time Performance (1987–present), 2025 flights. Prepared as US Flight Delays Dataset (Version 1.0.0) by Analytics Engineering.