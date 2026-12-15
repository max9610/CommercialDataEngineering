import hashlib 
import json

def generate_hash(record):
    serialized=json.dumps(
        record,
        sort_keys=True,
        ensure_ascii=False
    )
    return hashlib.sha256(
        serialized.encode('utf-8')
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