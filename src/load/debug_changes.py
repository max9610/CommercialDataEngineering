from src.load.change_detector import (
    get_source_data,
    get_target_data,
    detect_changes
)
from src.utils.hash_utils import normalize_value

source = get_source_data("CartDetails")
target = get_target_data("CartDetails")

keys = ["CartID", "LineNumber"]

comparison = detect_changes(source, target, keys)

changed = comparison.loc[
    comparison["Action"] == "UPDATE", keys
]

details = changed.merge(
    source, on=keys
).merge(
    target,
    on=keys,
    suffixes=("_source", "_target")
)

columns = [col for col in source.columns if col not in keys]

for column in columns:
    source_values = details[f"{column}_source"]
    target_values = details[f"{column}_target"]

    mask = (
        source_values.map(normalize_value)
        != target_values.map(normalize_value)
    )

    if mask.any():
        print(f"\nColumn: {column}")
        print(f"Differences: {mask.sum()}")

        print(
            details.loc[
                mask,
                keys + [
                    f"{column}_source",
                    f"{column}_target"
                ]
            ].head(10).to_string(index=False)
        )

print("\n--- Precision analysis ---")

for _, row in details.head(5).iterrows():
    print("Source:", repr(row["GrossSales_source"]))
    print("Target:", repr(row["GrossSales_target"]))
    print("Normalized source:", normalize_value(row["GrossSales_source"]))
    print("Normalized target:", normalize_value(row["GrossSales_target"]))
    print("-" * 40)