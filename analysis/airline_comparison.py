import pandas as pd


def load_data(file_path):
    """
    Load the airline flight dataset from a CSV file.
    """
    df = pd.read_csv(file_path)

    return df