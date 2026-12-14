from pathlib import Path

import pandas as pd

from datetime import datetime

PROCESSED_DIR = Path("data/processed")


def validate_data():

    products = pd.read_csv(PROCESSED_DIR / "products.csv")
    customers = pd.read_csv(PROCESSED_DIR / "customers.csv")
    carts = pd.read_csv(PROCESSED_DIR / "carts.csv")
    details = pd.read_csv(PROCESSED_DIR / "cart_details.csv")

        # Aggregate transaction details by cart
    reconciliation = details.groupby("CartID").agg(
        CalculatedGross=("GrossSales", "sum"),
        CalculatedNet=("NetSales", "sum"),
        CalculatedQuantity=("Quantity", "sum"),
        CalculatedLines=("ProductID", "size")
    ).reset_index()

    # Compare header values against detail values
    reconciliation = carts.merge(
        reconciliation,
        on="CartID",
        how="left",
        validate="one_to_one"
    )

    # Calculate financial differences
    reconciliation["GrossDifference"] = (
        reconciliation["GrossTotal"]
        - reconciliation["CalculatedGross"]
    ).round(2)

    reconciliation["NetDifference"] = (
        reconciliation["NetTotal"]
        - reconciliation["CalculatedNet"]
    ).round(2)

    checks = {
        # Primary key validation
        "Duplicate Product IDs":
            products["ProductID"].duplicated().sum(),

        "Duplicate Customer IDs":
            customers["CustomerID"].duplicated().sum(),

        "Duplicate Cart IDs":
            carts["CartID"].duplicated().sum(),

        "Duplicate Cart-Line combinations":
    details.duplicated(
        subset=["CartID", "LineNumber"]
    ).sum(),

        # Referential integrity
        "Orphan Customers":
            (~carts["CustomerID"].isin(
                customers["CustomerID"]
            )).sum(),

        "Orphan Products":
            (~details["ProductID"].isin(
                products["ProductID"]
            )).sum(),

        "Orphan Cart Details":
            (~details["CartID"].isin(
                carts["CartID"]
            )).sum(),

        # Business rules
        "Invalid Quantities":
            (details["Quantity"] <= 0).sum(),

        "Negative Prices":
            (details["UnitPrice"] < 0).sum(),

        "Invalid Discounts":
            (~details["DiscountPercentage"].between(
                0, 100
            )).sum(),

        "Net Sales greater than Gross Sales":
            (details["NetSales"] > details["GrossSales"]).sum(),
                    # Financial reconciliation
        "Carts without details":
            reconciliation["CalculatedLines"].isna().sum(),

        "Gross Total mismatch":
            (reconciliation["GrossDifference"] != 0).sum(),

        "Net Total mismatch":
            (reconciliation["NetDifference"] != 0).sum(),

        "Quantity mismatch":
            (reconciliation["TotalQuantity"]
             != reconciliation["CalculatedQuantity"]).sum(),

        "Product Line Count mismatch":
            (reconciliation["TotalProducts"]
             != reconciliation["CalculatedLines"]).sum()
    }

    print("\nDATA QUALITY REPORT")
    print("=" * 55)

    for check, errors in checks.items():

        status = "PASS" if errors == 0 else "FAIL"

        print(f"{status} | {check}: {errors}")

    failed_checks = sum(
        errors > 0 for errors in checks.values()
    )

    print("\nTotal checks:", len(checks))
    print("Failed checks:", failed_checks)

        # Create a persistent data quality report
    report = pd.DataFrame([
        {
            "ExecutionTime": datetime.now().isoformat(
                timespec="seconds"
            ),
            "CheckName": check,
            "ErrorCount": int(errors),
            "Status": "PASS" if errors == 0 else "FAIL"
        }
        for check, errors in checks.items()
    ])

    # Create report directory
    report_dir = Path("reports")
    report_dir.mkdir(parents=True, exist_ok=True)

    # Export validation results
    report.to_csv(
        report_dir / "data_quality_report.csv",
        index=False
    )

    print("\nData quality report saved")

    if failed_checks:
        raise ValueError("Data quality validation failed")

    print("All validations passed successfully")


if __name__ == "__main__":
    validate_data()