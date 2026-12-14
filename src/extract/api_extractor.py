import requests
import json
from pathlib import Path

BASE_URL = "https://dummyjson.com"


def extract_data(endpoint, limit=30):

    all_records = []
    skip = 0

    while True:

        response = requests.get(
            f"{BASE_URL}/{endpoint}",
            params={"limit": limit, "skip": skip},
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        records = data[endpoint]
        total = data["total"]

        all_records.extend(records)

        print(
            f"{endpoint} | Skip: {skip} | "
            f"Retrieved: {len(records)} | "
            f"Accumulated: {len(all_records)}/{total}"
        )

        if len(all_records) >= total:
            break

        if not records:
            raise RuntimeError("Incomplete API extraction")

        skip += len(records)

    if len(all_records) != total:
        raise ValueError("Record count mismatch")

    if len({record["id"] for record in all_records}) != total:
        raise ValueError("Duplicate or missing IDs")

    return all_records

def save_raw_data(records, endpoint):

    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = output_dir / f"{endpoint}.json"

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Saved: {file_path}")


if __name__ == "__main__":

    endpoints = ["products", "users", "carts"]

    for endpoint in endpoints:

        records = extract_data(endpoint)

        save_raw_data(records, endpoint)

        print(f"Total {endpoint}: {len(records)}\n")

    print("All extractions completed successfully")
    