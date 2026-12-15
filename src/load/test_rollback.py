from src.database.connection import get_connection
from src.load.sql_loader import clear_staging_tables, load_table


def test_rollback():
    conn = get_connection()

    try:
        cursor = conn.cursor()
        cursor.fast_executemany = True

        clear_staging_tables(cursor)

        load_table(cursor, "Products", "products.csv")

        raise RuntimeError("Simulated pipeline failure")

    except RuntimeError as error:
        conn.rollback()
        print(f"Error: {error}")
        print("Rollback executed successfully")

    finally:
        conn.close()


if __name__ == "__main__":
    test_rollback()
    