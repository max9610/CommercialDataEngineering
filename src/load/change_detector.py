import pandas as pd

from src.database.connection import get_connection
from src.utils.hash_utils import generate_hash


def get_source_products():
    return pd.read_csv(
        "data/processed/products.csv",
        keep_default_na=False
    )


def get_target_products():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                ProductID,
                ProductName,
                Category,
                Brand,
                ListPrice,
                Stock,
                Rating
            FROM staging.Products
        """)

        columns = [
            column[0]
            for column in cursor.description
        ]

        records = [
            tuple(row)
            for row in cursor.fetchall()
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


def detect_changes(source, target):

    source = add_row_hash(source)
    target = add_row_hash(target)

    comparison = source.merge(
        target[["ProductID", "RowHash"]],
        on="ProductID",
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
        (comparison["_merge"] == "both") &
        (comparison["RowHash_source"] != comparison["RowHash_target"]),
        "Action"
    ] = "UPDATE"

    return comparison

if __name__ == "__main__":

    source = get_source_products()
    target = get_target_products()

    comparison = detect_changes(source, target)

    print("\nChange detection results:")
    print(comparison["Action"].value_counts())