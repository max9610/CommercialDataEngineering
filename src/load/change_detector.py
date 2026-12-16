
from pathlib import Path

import pandas as pd

from src.database.connection import get_connection
from src.utils.hash_utils import generate_hash


PROCESSED_DIR = Path("data/processed")

TABLE_CONFIG = {
    "Products": {
        "file": "products.csv",
        "keys": ["ProductID"]
    },
    "Customers": {
        "file": "customers.csv",
        "keys": ["CustomerID"]
    },
    "Carts": {
        "file": "carts.csv",
        "keys": ["CartID"]
    },
    "CartDetails": {
        "file": "cart_details.csv",
        "keys": ["CartID", "LineNumber"]
    }
}


def get_source_data(table_name):
    config = TABLE_CONFIG[table_name]

    return pd.read_csv(
        PROCESSED_DIR / config["file"],
        keep_default_na=False
    )


def get_target_data(table_name):
    config = TABLE_CONFIG[table_name]
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            f"SELECT * FROM staging.[{table_name}]"
        )

        columns = [
            column[0] for column in cursor.description
        ]

        records = [
            tuple(row) for row in cursor.fetchall()
        ]

        return pd.DataFrame(records, columns=columns)

    finally:
        conn.close()


def add_row_hash(df):
    result = df.copy()

    result["RowHash"] = [
        generate_hash(record)
        for record in result.to_dict(orient="records")
    ]

    return result


def detect_changes(source, target, keys=None):
    if keys is None:
        keys = ["ProductID"]

    if set(source.columns) != set(target.columns):
        raise ValueError("Source and target schemas do not match")

    source = add_row_hash(source)
    target = add_row_hash(target)

    comparison = source.merge(
        target[keys + ["RowHash"]],
        on=keys,
        how="outer",
        suffixes=("_source", "_target"),
        indicator=True,
        validate="one_to_one"
    )

    comparison["Action"] = "SKIP"

    comparison.loc[
        comparison["_merge"] == "left_only",
        "Action"
    ] = "INSERT"

    comparison.loc[
        comparison["_merge"] == "right_only",
        "Action"
    ] = "REVIEW"

    comparison.loc[
        (comparison["_merge"] == "both")
        & (
            comparison["RowHash_source"]
            != comparison["RowHash_target"]
        ),
        "Action"
    ] = "UPDATE"

    return comparison


# Backward compatibility
def get_source_products():
    return get_source_data("Products")


def get_target_products():
    return get_target_data("Products")


def main():
    for table_name, config in TABLE_CONFIG.items():

        source = get_source_data(table_name)
        target = get_target_data(table_name)

        comparison = detect_changes(
            source,
            target,
            config["keys"]
        )

        print(f"\n--- {table_name} ---")
        print(f"Source records: {len(source)}")
        print(f"Target records: {len(target)}")
        print(comparison["Action"].value_counts())


if __name__ == "__main__":
    main()

