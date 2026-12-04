import pandas as pd
import matplotlib.pyplot as plt


def load_data(file_path):
    """
    Load the airline flight dataset from a CSV file.
    """
    df = pd.read_csv(file_path)

    return df

def calculate_airline_stats(df):
    """
    Calculate delay and cancellation statistics for each airline.
    """
    df["delayed"] = df["arrival_delay_minutes"] > 15

    airline_stats = df.groupby("airline_code").agg(
        total_flights=("flight_id", "count"),
        cancelled_flights=("cancelled", "sum"),
        delayed_flights=("delayed", "sum"),
        completed_flights=("arrival_delay_minutes", "count")
    )

    airline_stats["cancellation_rate"] = (
        airline_stats["cancelled_flights"] / airline_stats["total_flights"] * 100
    )

    airline_stats["delay_rate"] = (
        airline_stats["delayed_flights"] / airline_stats["completed_flights"] * 100
    )

    return airline_stats

if __name__ == "__main__":
    df = load_data("flights.csv")

    # Calculate airline statistics
    airline_stats = calculate_airline_stats(df)

    print(airline_stats.sort_values("delay_rate", ascending=False).round(2).to_string())

    # Plot airline delay rates
    airline_stats = airline_stats.sort_values("delay_rate")

    plt.bar(airline_stats.index, airline_stats["delay_rate"])

    plt.title("Flight Delay Rate by Airline")
    plt.xlabel("Airline")
    plt.ylabel("Delayed Flights (%)")

    plt.tight_layout()
    plt.show()

    # Plot airline cancellation rates
    airline_stats = airline_stats.sort_values("cancellation_rate")

    plt.bar(airline_stats.index, airline_stats["cancellation_rate"])

    plt.title("Flight Cancellation Rate by Airline")
    plt.xlabel("Airline")
    plt.ylabel("Cancelled Flights (%)")

    plt.tight_layout()
    plt.show()