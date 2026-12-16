import pandas as pd

from src.database.connection import get_connection
from src.load.change_detector import (
    get_source_products,
    get_target_products,
    detect_changes
)
from src.load.incremental_loader import apply_changes


source = get_source_products()
target = get_target_products()

# Simulate an updated product
source.loc[0, "Stock"] += 10

# Simulate a new product
new_product = source.iloc[[0]].copy()
new_product["ProductID"] = source["ProductID"].max() + 1
new_product["ProductName"] = "Test Product"

source = pd.concat(
    [source, new_product],
    ignore_index=True
)

comparison = detect_changes(source, target)

conn = get_connection()

try:
    cursor = conn.cursor()

    apply_changes(cursor, comparison)

    cursor.execute("""
        SELECT ProductID, ProductName, Stock
        FROM staging.Products
        WHERE ProductID IN (1, 195)
    """)

    print("\nSQL records after upsert:")

    for row in cursor.fetchall():
        print(row)

finally:
    conn.rollback()
    conn.close()
    print("\nTest changes rolled back")
    