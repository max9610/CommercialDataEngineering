
import pandas as pd

from src.database.connection import get_connection

from src.load.change_detector import (
    TABLE_CONFIG,
    get_source_data,
    get_target_data,
    detect_changes
)

from src.load.incremental_loader import apply_changes


def create_test_data():

    sources = {
        table: get_source_data(table)
        for table in TABLE_CONFIG
    }

    products = sources["Products"]
    customers = sources["Customers"]
    carts = sources["Carts"]
    details = sources["CartDetails"]

    # Products
    products.loc[0, "Stock"] += 10

    new_product = products.iloc[[0]].copy()
    product_id = int(products["ProductID"].max()) + 1

    new_product["ProductID"] = product_id
    new_product["ProductName"] = "Integration Test Product"

    # Customers
    customers.loc[0, "City"] = "Test City"

    new_customer = customers.iloc[[0]].copy()
    customer_id = int(customers["CustomerID"].max()) + 1

    new_customer["CustomerID"] = customer_id
    new_customer["CustomerName"] = "Integration Test Customer"

    # Carts
    carts.loc[0, "CustomerID"] = customer_id

    new_cart = carts.iloc[[0]].copy()
    cart_id = int(carts["CartID"].max()) + 1

    new_cart["CartID"] = cart_id
    new_cart["CustomerID"] = customer_id

    # CartDetails
    details.loc[0, "ProductID"] = product_id

    new_detail = details.iloc[[0]].copy()
    new_detail["CartID"] = cart_id
    new_detail["LineNumber"] = 1
    new_detail["ProductID"] = product_id

    # Reconcile new cart with its detail
    new_cart["GrossTotal"] = new_detail["GrossSales"].iloc[0]
    new_cart["NetTotal"] = new_detail["NetSales"].iloc[0]
    new_cart["TotalProducts"] = 1
    new_cart["TotalQuantity"] = new_detail["Quantity"].iloc[0]

    sources["Products"] = pd.concat(
        [products, new_product], ignore_index=True
    )

    sources["Customers"] = pd.concat(
        [customers, new_customer], ignore_index=True
    )

    sources["Carts"] = pd.concat(
        [carts, new_cart], ignore_index=True
    )

    sources["CartDetails"] = pd.concat(
        [details, new_detail], ignore_index=True
    )

    return sources


def run_test():

    sources = create_test_data()

    targets = {
        table: get_target_data(table)
        for table in TABLE_CONFIG
    }

    conn = get_connection()

    try:
        cursor = conn.cursor()

        for table, config in TABLE_CONFIG.items():

            source = sources[table]
            target = targets[table]

            comparison = detect_changes(
                source,
                target,
                config["keys"]
            )

            summary = apply_changes(
                cursor,
                comparison,
                table,
                source
            )

            assert summary["Inserted"] == 1
            assert summary["Updated"] == 1
            assert summary["Review"] == 0

        print("\n--- SQL validation ---")

        for table, config in TABLE_CONFIG.items():

            cursor.execute(
                f"SELECT * FROM staging.[{table}]"
            )

            columns = [
                col[0] for col in cursor.description
            ]

            records = [
                tuple(row) for row in cursor.fetchall()
            ]

            actual = pd.DataFrame(
                records,
                columns=columns
            )

            comparison = detect_changes(
                sources[table],
                actual,
                config["keys"]
            )

            assert (comparison["Action"] == "SKIP").all()

            print(f"{table}: PASS ({len(actual)} records)")

        print("\nAll integration tests passed")

    finally:
        conn.rollback()
        conn.close()

        print("\nTest changes rolled back")


if __name__ == "__main__":
    run_test()

