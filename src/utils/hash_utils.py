
import hashlib
import json

from decimal import Decimal, ROUND_HALF_UP

import pandas as pd


DECIMAL_SCALES = {
    "ListPrice": 2,
    "Rating": 2,
    "GrossTotal": 2,
    "NetTotal": 2,
    "UnitPrice": 2,
    "GrossSales": 2,
    "DiscountPercentage": 2,
    "NetSales": 2
}


def normalize_value(value, column=None):

    if pd.isna(value):
        return None

    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float, Decimal)):

        number = Decimal(str(value))

        if column in DECIMAL_SCALES:

            scale = DECIMAL_SCALES[column]
            precision = Decimal("1").scaleb(-scale)

            number = number.quantize(
                precision,
                rounding=ROUND_HALF_UP
            )

        return format(number.normalize(), "f")

    return value


def generate_hash(record):

    normalized = {
        key: normalize_value(value, key)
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

    modified = original.copy()
    modified["Stock"] = 49

    print(
        "Identical records:",
        generate_hash(original)
        == generate_hash(original.copy())
    )

    print(
        "Modified records detected:",
        generate_hash(original)
        != generate_hash(modified)
    )

    print(
        "Numeric normalization:",
        normalize_value(100)
        == normalize_value(100.0)
        == normalize_value(Decimal("100.00"))
    )

    print(
        "Decimal precision:",
        normalize_value(99.94999999999999, "GrossSales")
        == normalize_value(Decimal("99.95"), "GrossSales")
    )

    print(
        "Real decimal change detected:",
        generate_hash({"GrossSales": 99.95})
        != generate_hash({"GrossSales": 99.96})
    )
