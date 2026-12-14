# Technical Incident Log

## INC-001 - Duplicate Cart-Product Combinations

- Date: 2026-12-14
- Stage: Data Transformation
- Status: Resolved
- Severity: Medium

### Incident
Data quality validation detected 12 duplicate
CartID-ProductID combinations affecting 24 rows.

### Root Cause
The source API allows repeated products within
the same cart. The original composite key was
not aligned with the actual data granularity.

### Resolution
Introduced LineNumber using groupby().cumcount().
Redefined the composite key as CartID + LineNumber.

### Validation
- 800 detail records preserved.
- Zero records deleted.
- 208 carts reconciled.
- 16 of 16 data quality checks passed.

### Lessons Learned
- Investigate duplicates before removing records.
- Validate source data before modifying it.
- Define primary keys according to data granularity.
- LineNumber depends on the source product order.