"""Route Explorer: which routes have frequent delays and cancellations"""

from datetime import date

import altair as alt
import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records


st.set_page_config(page_title="Route Explorer", layout="wide")

METRICS = {
    "late_rate": "Late arrival rate (%)",
    "cancellation_rate": "Cancellation rate (%)",
    "avg_arrival_delay": "Average arrival delay (min)",
}

FIRST_DAY, LAST_DAY = date(2025, 1, 1), date(2025, 12, 31)


@st.cache_data(ttl=600, show_spinner=False)
def get(endpoint, params=None):
    """Fetch from the API. Returns (data, error message)."""
    try:
        return fetch_records(endpoint, params), None
    except requests.HTTPError as error:
        try:
            detail = error.response.json().get("detail", str(error))
        except ValueError:
            detail = str(error)
        return None, f"The API rejected the request: {detail}"
    except requests.ConnectionError:
        return None, ("Can't reach the API. Start it with "
                      "`uvicorn backend.main:app --reload` from the repo root.")


def show_error(error):
    st.error(error)
    st.stop()


# Header 

st.title("Route Explorer")
st.write(
    "Which routes between the eight busiest US airports have the most "
    "delays and cancellations?"
)

# Sidebar filters 

with st.sidebar:
    st.header("Filters")

    dates = st.date_input(
        "Date range", value=(FIRST_DAY, LAST_DAY),
        min_value=FIRST_DAY, max_value=LAST_DAY,
    )

    airline_data, _ = get("/analysis/airlines")
    airline_codes = sorted(row["airline_code"] for row in airline_data or [])
    airlines = st.multiselect("Airlines (all if empty)", airline_codes)

    metric = st.radio("Metric", list(METRICS), format_func=METRICS.get)

# The date picker returns one date while the user is still choosing
if len(dates) != 2:
    st.info("Pick an end date to update the charts.")
    st.stop()

filters = {
    "start_date": dates[0].isoformat(),
    "end_date": dates[1].isoformat(),
}
if airlines:
    filters["airlines"] = ",".join(airlines)

metric_label = METRICS[metric]

# Heatmap 

st.subheader(f"{metric_label} by route")
st.caption("Rows are where flights leave from, columns are where they land. "
           "Hover over a cell for the number of flights.")

with st.spinner("Loading routes..."):
    matrix, error = get("/analysis/routes/matrix", {**filters, "metric": metric})
if error:
    show_error(error)

cells = pd.DataFrame(matrix["cells"])

if cells.empty:
    st.warning("No flights match these filters.")
    st.stop()

base = alt.Chart(cells).encode(
    x=alt.X("dest_airport:N", title="Destination", sort=matrix["airports"],
            axis=alt.Axis(orient="top", labelAngle=0)),
    y=alt.Y("origin_airport:N", title="Origin", sort=matrix["airports"]),
)

heatmap = base.mark_rect().encode(
    color=alt.Color("value:Q", title=metric_label,
                    scale=alt.Scale(scheme="orangered")),
    tooltip=[
        alt.Tooltip("origin_airport:N", title="From"),
        alt.Tooltip("dest_airport:N", title="To"),
        alt.Tooltip("value:Q", title=metric_label, format=".2f"),
        alt.Tooltip("total_flights:Q", title="Flights", format=","),
    ],
)

labels = base.mark_text(fontSize=11).encode(
    text=alt.Text("value:Q", format=".1f"),
    color=alt.condition(
        alt.datum.value > cells["value"].quantile(0.7),
        alt.value("white"), alt.value("black"),
    ),
)

st.altair_chart((heatmap + labels).properties(height=420),
                width="stretch")

# Worst routes

st.subheader("Worst routes")

col_limit, col_min = st.columns(2)
limit = col_limit.slider("How many routes", 5, 25, 10)
min_flights = col_min.number_input(
    "Only routes with at least this many flights", min_value=0,
    value=500, step=100,
    help="Hides routes with too few flights for a fair comparison.",
)

worst, error = get("/analysis/routes/worst", {
    **filters, "metric": metric, "limit": limit, "min_flights": min_flights,
})
if error:
    show_error(error)

if not worst:
    st.warning("No routes have that many flights with these filters. "
               "Try lowering the minimum.")
else:
    worst_df = pd.DataFrame(worst)
    worst_df["route"] = worst_df["origin_airport"] + " → " + worst_df["dest_airport"]

    bars = alt.Chart(worst_df).mark_bar(color="#d9480f").encode(
        x=alt.X(f"{metric}:Q", title=metric_label),
        y=alt.Y("route:N", title=None, sort="-x"),
        tooltip=[
            alt.Tooltip("route:N", title="Route"),
            alt.Tooltip(f"{metric}:Q", title=metric_label, format=".2f"),
            alt.Tooltip("total_flights:Q", title="Flights", format=","),
        ],
    )
    st.altair_chart(bars.properties(height=28 * len(worst_df) + 40),
                    width="stretch")

    st.dataframe(
        worst_df[["rank", "route", "total_flights", "late_rate",
                  "cancellation_rate", "avg_arrival_delay"]],
        hide_index=True, width="stretch",
        column_config={
            "rank": "Rank",
            "route": "Route",
            "total_flights": st.column_config.NumberColumn("Flights", format="%d"),
            "late_rate": st.column_config.NumberColumn("Late %", format="%.2f"),
            "cancellation_rate": st.column_config.NumberColumn(
                "Cancelled %", format="%.2f"),
            "avg_arrival_delay": st.column_config.NumberColumn(
                "Avg delay (min)", format="%.2f"),
        },
    )

# One route in detail

st.subheader("Look at one route")

airports = matrix["airports"]
col_origin, col_dest = st.columns(2)
origin = col_origin.selectbox("From", airports, index=0)
dest_choices = [code for code in airports if code != origin]
dest = col_dest.selectbox("To", dest_choices, index=0)

directions, error = get(f"/analysis/routes/{origin}/{dest}/directions", filters)
if error:
    st.warning(error)
else:
    st.markdown("**Both directions compared**")
    columns = st.columns(len(directions))
    for column, row in zip(columns, directions):
        value = row[metric]
        column.metric(
            f"{row['origin_airport']} → {row['dest_airport']}",
            "n/a" if value is None else f"{value:.2f}",
            help=f"{metric_label}, {row['total_flights']:,} flights",
        )
        column.caption(f"{row['total_flights']:,} flights · "
                       f"{row['cancellation_rate']:.2f}% cancelled")

trend, error = get(f"/analysis/routes/{origin}/{dest}/trend", filters)
if error:
    st.warning(error)
else:
    trend_df = pd.DataFrame(trend)
    line = alt.Chart(trend_df).mark_line(point=True, color="#d9480f").encode(
        x=alt.X("month:O", title="Month"),
        y=alt.Y(f"{metric}:Q", title=metric_label),
        tooltip=[
            alt.Tooltip("month:O", title="Month"),
            alt.Tooltip(f"{metric}:Q", title=metric_label, format=".2f"),
            alt.Tooltip("total_flights:Q", title="Flights", format=","),
        ],
    )
    st.markdown(f"**{metric_label} by month, {origin} → {dest}**")
    st.altair_chart(line.properties(height=300), width="stretch")

# Notes

with st.expander("How these numbers are calculated"):
    st.markdown(
        "- A flight is **late** if it arrived 15 or more minutes after schedule.\n"
        "- **Late rate** counts only flights that arrived; cancelled and "
        "diverted flights have no arrival time.\n"
        "- **Cancellation rate** is cancelled flights out of all scheduled flights.\n"
        "- **Average delay** includes early arrivals as negative minutes, so "
        "read it next to the cancellation rate.\n"
        "- The data only covers flights between ATL, CLT, DEN, DFW, LAS, LAX, "
        "ORD and PHX in 2025, so it doesn't describe these airports' other routes."
    )
