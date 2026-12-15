from pathlib import Path

import pandas as pd

from src.database.connection import get_connection

PROCESSED_DIR = Path("data/processed")

TABLES = {
    "Products": "products.csv",
    "Customers": "customers.csv",
    "Carts": "carts.csv",
    "CartDetails": "cart_details.csv"
}

def load_table(cursor, table_name, file_name):

    df = pd.read_csv(PROCESSED_DIR / file_name)

    columns = ", ".join(f"[{col}]" for col in df.columns)
    placeholders = ", ".join(["?"] * len(df.columns))

    query = (
        f"INSERT INTO staging.[{table_name}] "
        f"({columns}) VALUES ({placeholders})"
    )

    records = list(
        df.itertuples(index=False, name=None)
    )

    cursor.executemany(query, records)

    print(f"{table_name}: {len(records)} records inserted")

    return len(records)

def clear_staging_tables(cursor):

    for table_name in reversed(TABLES):

        cursor.execute(
            f"DELETE FROM staging.[{table_name}]"
        )

        print(f"{table_name}: previous data cleared")


def load_data():

    conn = get_connection()

    try:
        cursor = conn.cursor()
        cursor.fast_executemany = True

        clear_staging_tables(cursor)

        total_records = 0

        for table_name, file_name in TABLES.items():

            total_records += load_table(
                cursor,
                table_name,
                file_name
            )

        conn.commit()

        print("\nLoad completed successfully")
        print(f"Total records loaded: {total_records}")

    except Exception:
        conn.rollback()
        print("\nLoad failed. Transaction rolled back.")
        raise

    finally:
        conn.close()

if __name__ == "__main__":
    load_data()