import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")


def profile_data(endpoint):

    file_path = RAW_DIR / f"{endpoint}.json"

    with file_path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    df = pd.DataFrame(records)

    print(f"\n{'=' * 50}")
    print(f"DATASET: {endpoint.upper()}")
    print(f"{'=' * 50}")

    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Duplicate IDs: {df['id'].duplicated().sum()}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isna().sum())


if __name__ == "__main__":

    for endpoint in ["products", "users", "carts"]:
        profile_data(endpoint)