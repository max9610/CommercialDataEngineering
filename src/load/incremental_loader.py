
from src.database.connection import get_connection

from src.load.change_detector import (
    TABLE_CONFIG,
    get_source_data,
    get_target_data,
    detect_changes
)


def apply_changes(
    cursor,
    comparison,
    table_name="Products",
    source=None
):
    keys = TABLE_CONFIG[table_name]["keys"]

    if source is None:
        source = comparison.drop(
            columns=[
                "RowHash_source",
                "RowHash_target",
                "_merge",
                "Action"
            ]
        )

    columns = list(source.columns)

    update_columns = [
        column for column in columns
        if column not in keys
    ]

    insert_keys = comparison.loc[
        comparison["Action"] == "INSERT", keys
    ]

    update_keys = comparison.loc[
        comparison["Action"] == "UPDATE", keys
    ]

    inserts = source.merge(
        insert_keys,
        on=keys,
        validate="one_to_one"
    )

    updates = source.merge(
        update_keys,
        on=keys,
        validate="one_to_one"
    )

    if not inserts.empty:

        column_names = ", ".join(
            f"[{column}]" for column in columns
        )

        placeholders = ", ".join(
            ["?"] * len(columns)
        )

        query = f"""
            INSERT INTO staging.[{table_name}]
            ({column_names})
            VALUES ({placeholders})
        """

        records = list(
            inserts[columns].itertuples(
                index=False,
                name=None
            )
        )

        cursor.executemany(query, records)

    if not updates.empty:

        set_clause = ", ".join(
            f"[{column}] = ?"
            for column in update_columns
        )

        where_clause = " AND ".join(
            f"[{key}] = ?"
            for key in keys
        )

        query = f"""
            UPDATE staging.[{table_name}]
            SET {set_clause}
            WHERE {where_clause}
        """

        records = list(
            updates[update_columns + keys].itertuples(
                index=False,
                name=None
            )
        )

        cursor.executemany(query, records)

    summary = {
        "Inserted": len(inserts),
        "Updated": len(updates),
        "Skipped": int(
            (comparison["Action"] == "SKIP").sum()
        ),
        "Review": int(
            (comparison["Action"] == "REVIEW").sum()
        )
    }

    print(f"\n--- {table_name} ---")

    for action, count in summary.items():
        print(f"{action}: {count}")

    return summary


def load_incremental():

    conn = get_connection()

    totals = {
        "Inserted": 0,
        "Updated": 0,
        "Skipped": 0,
        "Review": 0
    }

    try:
        cursor = conn.cursor()

        for table_name, config in TABLE_CONFIG.items():

            source = get_source_data(table_name)
            target = get_target_data(table_name)

            comparison = detect_changes(
                source,
                target,
                config["keys"]
            )

            summary = apply_changes(
                cursor,
                comparison,
                table_name,
                source
            )

            for action, count in summary.items():
                totals[action] += count

        conn.commit()

        print("\n--- Pipeline summary ---")

        for action, count in totals.items():
            print(f"{action}: {count}")

        print("\nIncremental load completed")

    except Exception:

        conn.rollback()

        print("\nLoad failed. Transaction rolled back.")

        raise

    finally:
        conn.close()


if __name__ == "__main__":
    load_incremental()
