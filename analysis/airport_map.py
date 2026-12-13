def calculate_airport_flight_counts(df):
    """
    Calculate the total number of flights departing from each airport.
    """
    airport_stats = (
        df.groupby("origin_airport")
        .size()
        .reset_index(name="flight_count")
        .sort_values("flight_count", ascending=False)
    )

    return airport_stats