import pandas as pd


def load_data(file_path):
    """
    Load the airline flight dataset from a CSV file.
    """
    df = pd.read_csv(file_path)

    return df


if __name__ == "__main__":
    df = load_data("flights.csv")

    print(df.head())
    print("Number of flights:", len(df))
    print("Columns:", df.columns.tolist())