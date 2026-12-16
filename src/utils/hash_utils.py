import hashlib 
import json
from decimal import Decimal
import pandas as pd

def normalize_value(value):

    if pd.isna(value):
        return None

    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float, Decimal)):
        return format(
            Decimal(str(value)).normalize(),
            "f"
        )

    return value

def generate_hash(record):

    normalized = {
        key: normalize_value(value)
        for key, value in record.items()
    }

    serialized = json.dumps(
        normalized,
        sort_keys=True,
        ensure_ascii=False
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()

if __name__ == "__main__":

    original = {
        "ProductID": 1,
        "ListPrice": 100,
        "Stock": 50
    }

    unchanged = original.copy()

    modified = original.copy()
    modified["Stock"] = 49

    print("Original:", generate_hash(original))
    print("Unchanged:", generate_hash(unchanged))
    print("Modified:", generate_hash(modified))

    print(
        "Same record:",
        generate_hash(original) == generate_hash(unchanged)
    )

    print(
        "Modified record:",
        generate_hash(original) == generate_hash(modified)
    )
    
    print("\nNormalization test:")

    print(
        generate_hash({"Price": 100})
        == generate_hash({"Price": 100.0})
        == generate_hash({"Price": Decimal("100.00")})
    )