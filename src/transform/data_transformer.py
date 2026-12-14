import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")


def read_raw_data(endpoint):

    file_path = RAW_DIR / f"{endpoint}.json"

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def transform_products():

    records = read_raw_data("products")

    df = pd.DataFrame(records)

    # Select relevant business columns
    df = df[
        [
            "id",
            "title",
            "category",
            "brand",
            "price",
            "stock",
            "rating"
        ]
    ].copy()

    # Rename columns
    df = df.rename(columns={
        "id": "ProductID",
        "title": "ProductName",
        "category": "Category",
        "brand": "Brand",
        "price": "ListPrice",
        "stock": "Stock",
        "rating": "Rating"
    })

    # Handle missing brands
    df["Brand"] = df["Brand"].fillna("Unknown")

    # Standardize text fields
    for column in ["ProductName", "Category", "Brand"]:
        df[column] = df[column].str.strip()

    return df

def transform_customers():

    records = read_raw_data("users")

    # Flatten nested JSON structures
    df = pd.json_normalize(records)

    # Select relevant business columns
    df = df[
        [
            "id",
            "firstName",
            "lastName",
            "age",
            "gender",
            "address.city",
            "address.state",
            "address.country"
        ]
    ].copy()

    # Create full customer name
    df["CustomerName"] = (
        df["firstName"] + " " + df["lastName"]
    ).str.strip()

    # Remove redundant columns
    df = df.drop(columns=["firstName", "lastName"])

    # Standardize column names
    df = df.rename(columns={
        "id": "CustomerID",
        "age": "Age",
        "gender": "Gender",
        "address.city": "City",
        "address.state": "State",
        "address.country": "Country"
    })

    # Reorder columns
    df = df[
        [
            "CustomerID",
            "CustomerName",
            "Age",
            "Gender",
            "City",
            "State",
            "Country"
        ]
    ]

    return df

def transform_carts():

    records = read_raw_data("carts")

    df = pd.DataFrame(records)

    df = df.drop(columns=["products"])

    df = df.rename(columns={
        "id": "CartID",
        "userId": "CustomerID",
        "total": "GrossTotal",
        "discountedTotal": "NetTotal",
        "totalProducts": "TotalProducts",
        "totalQuantity": "TotalQuantity"
    })

    return df

def transform_cart_details():

    records = read_raw_data("carts")

    df = pd.DataFrame(records)

    # Select cart ID and nested products
    df = df[["id", "products"]].copy()

    # Generate one row per product
    df = df.explode("products", ignore_index=True)

    # Flatten nested product attributes
    details = pd.json_normalize(df["products"])

    # Preserve the parent cart ID
    details["CartID"] = df["id"]

    # Select relevant columns
    details = details[
        [
            "CartID",
            "id",
            "quantity",
            "price",
            "total",
            "discountPercentage",
            "discountedTotal"
        ]
    ].copy()

    details = details.rename(columns={
        "id": "ProductID",
        "quantity": "Quantity",
        "price": "UnitPrice",
        "total": "GrossSales",
        "discountPercentage": "DiscountPercentage",
        "discountedTotal": "NetSales"
    })

    # Generate a sequential line number within each cart
    details.insert(
         1,
         "LineNumber",
          details.groupby("CartID").cumcount() + 1
    )

    return details

def save_processed_data(df, filename):

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    file_path = PROCESSED_DIR / f"{filename}.csv"

    df.to_csv(file_path, index=False, encoding="utf-8")

    print(f"Saved: {file_path}")


if __name__ == "__main__":

    datasets = {
        "products": transform_products(),
        "customers": transform_customers(),
        "carts": transform_carts(),
        "cart_details": transform_cart_details()
    }

    for name, df in datasets.items():

        print(f"\nDataset: {name.upper()}")
        print(df.head())
        print("Rows:", len(df))
        print("Columns:", len(df.columns))
        print("Missing values:", df.isna().sum().sum())

        save_processed_data(df, name)