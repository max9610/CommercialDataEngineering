import pandas as pd

from src.load.change_detector import (
    get_source_products,
    get_target_products,
    detect_changes
)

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

# Simulate a missing product
source = source.drop(index=1)

# Detect changes
comparison = detect_changes(source, target)

print("\nChange detection results:")
print(comparison["Action"].value_counts())

print("\nDetected changes:")
print(
    comparison.loc[
        comparison["Action"] != "SKIP",
        ["ProductID", "Action"]
    ]
)