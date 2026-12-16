from src.database.connection import get_connection
from src.load.change_detector import (
    get_source_products,
    get_target_products,
    detect_changes
)


def apply_changes(cursor, comparison):

    columns = [
        "ProductName", "Category", "Brand",
        "ListPrice", "Stock", "Rating", "ProductID"
    ]

    inserts = comparison.loc[
        comparison["Action"] == "INSERT", columns
    ]

    updates = comparison.loc[
        comparison["Action"] == "UPDATE", columns
    ]

    if not inserts.empty:
        cursor.executemany("""
            INSERT INTO staging.Products (
                ProductName, Category, Brand,
                ListPrice, Stock, Rating, ProductID
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, list(inserts.itertuples(index=False, name=None)))

    if not updates.empty:
        cursor.executemany("""
            UPDATE staging.Products
            SET ProductName = ?,
                Category = ?,
                Brand = ?,
                ListPrice = ?,
                Stock = ?,
                Rating = ?
            WHERE ProductID = ?
        """, list(updates.itertuples(index=False, name=None)))

    print("Inserted:", len(inserts))
    print("Updated:", len(updates))
    print("Skipped:", (comparison["Action"] == "SKIP").sum())
    print("Review:", (comparison["Action"] == "REVIEW").sum())


def load_incremental():

    source = get_source_products()
    target = get_target_products()

    comparison = detect_changes(source, target)

    conn = get_connection()

    try:
        cursor = conn.cursor()
        apply_changes(cursor, comparison)

        conn.commit()
        print("Incremental load completed")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    load_incremental()