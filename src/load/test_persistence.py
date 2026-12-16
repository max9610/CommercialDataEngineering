
from src.database.connection import get_connection

from src.load.change_detector import (
    get_source_data,
    get_target_data,
    detect_changes
)

from src.load.incremental_loader import apply_changes


def save_changes(source):

    target = get_target_data("Products")

    comparison = detect_changes(
        source,
        target,
        ["ProductID"]
    )

    conn = get_connection()

    try:
        cursor = conn.cursor()

        summary = apply_changes(
            cursor,
            comparison,
            "Products",
            source
        )

        conn.commit()

        return summary

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def run_test():

    original = get_source_data("Products")

    target = get_target_data("Products")

    baseline = detect_changes(
        original,
        target,
        ["ProductID"]
    )

    assert (baseline["Action"] == "SKIP").all()

    modified = original.copy()

    product_id = int(modified.loc[0, "ProductID"])

    original_stock = int(modified.loc[0, "Stock"])

    modified.loc[0, "Stock"] += 10

    try:

        print("\n--- Test 1: Persistence ---")

        summary = save_changes(modified)

        assert summary["Updated"] == 1
        assert summary["Inserted"] == 0

        actual = get_target_data("Products")

        actual_stock = actual.loc[
            actual["ProductID"] == product_id,
            "Stock"
        ].iloc[0]

        assert actual_stock == original_stock + 10

        print("Persistence: PASS")

        print("\n--- Test 2: Idempotency ---")

        summary = save_changes(modified)

        assert summary["Updated"] == 0
        assert summary["Inserted"] == 0
        assert summary["Skipped"] == len(modified)
        assert summary["Review"] == 0

        print("Idempotency: PASS")

    finally:

        print("\n--- Restoring original data ---")

        save_changes(original)

        actual = get_target_data("Products")

        comparison = detect_changes(
            original,
            actual,
            ["ProductID"]
        )

        assert (comparison["Action"] == "SKIP").all()

        print("Data restoration: PASS")

    print("\nAll persistence tests passed")


if __name__ == "__main__":
    run_test()
