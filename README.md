# Commercial Data Engineering — Automated ETL Pipeline

## Project Overview

An end-to-end Data Engineering project designed to extract commercial data from a REST API, transform and validate datasets, and load information into Microsoft SQL Server through an automated incremental ETL pipeline.

The project demonstrates practical Data Engineering concepts, including data quality, relational modeling, change detection, transactional loading, orchestration, monitoring, automation, and failure recovery.

## Key Features

- REST API extraction with pagination.
- Data profiling and transformation using pandas.
- Relational database modeling with primary and foreign keys.
- 16 automated data quality checks.
- Full refresh and incremental loading strategies.
- SHA-256 row-level change detection.
- Generic loading functions supporting simple and composite keys.
- Parameterized SQL statements.
- Transaction management with commit and rollback.
- ETL orchestration with fail-fast behavior.
- Persistent logging with execution identifiers and log rotation.
- Scheduled execution through Windows Task Scheduler.
- Integration, persistence, idempotency, and failure recovery testing.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development and orchestration |
| pandas | Data profiling and transformation |
| Requests | REST API integration |
| Microsoft SQL Server | Relational data storage |
| pyodbc | Python-to-SQL Server connectivity |
| python-dotenv | Environment configuration |
| hashlib | SHA-256 change detection |
| logging | Execution monitoring |
| Windows Task Scheduler | Local automation |
| Git | Version control |

## Solution Architecture

    DummyJSON REST API
            |
            v
    API Extraction
            |
            v
    Raw JSON Files
            |
            v
    Data Transformation
            |
            v
    Processed CSV Files
            |
            v
    Data Quality Validation
            |
            v
    SHA-256 Change Detection
            |
            v
    Transactional Incremental Loading
            |
            v
    SQL Server — Staging Schema

The entire workflow is coordinated by `run_pipeline.py`.

Persistent logging captures execution results, processing times, warnings, errors, and unique run identifiers across all pipeline stages.

## Data Source

The project uses DummyJSON, a public REST API providing synthetic commercial data.

Source: https://dummyjson.com/

The pipeline consumes three endpoints:

- Products
- Users
- Carts

The datasets represent simulated commercial activity and shopping carts rather than confirmed sales transactions.

## Data Model

| Table | Records | Primary Key | Granularity |
|---|---:|---|---|
| Products | 194 | ProductID | One row per product |
| Customers | 208 | CustomerID | One row per customer |
| Carts | 208 | CartID | One row per shopping cart |
| CartDetails | 800 | CartID, LineNumber | One row per cart line |
| **Total** | **1,410** | | |

Record counts reflect the validated project snapshot.

### Entity Relationships

    Customers (1) -------- (N) Carts
                                  |
                                 (1)
                                  |
                                 (N)
                             CartDetails
                                 (N)
                                  |
                                 (1)
                              Products

Foreign key constraints enforce referential integrity between related entities.

## ETL Process

### 1. Extraction

Retrieves data from the REST API using pagination and stores the original responses as JSON datasets.

### 2. Transformation

Processes nested JSON structures into relational datasets using pandas.

Transformation activities include:

- Column selection and renaming.
- Missing value handling.
- Nested data extraction.
- Data type management.
- Business field standardization.
- Cart header and detail separation.
- Composite key generation.

### 3. Data Quality

The pipeline implements 16 automated validation checks covering data integrity, uniqueness, missing values, relationships, and reconciliation.

Validation results are exported to a CSV report.

If a validation fails, the pipeline stops before loading data into SQL Server.

### 4. Incremental Loading

The pipeline performs full source extraction followed by incremental database loading.

Each source and target record is normalized and converted into a SHA-256 hash.

Records are classified into four categories:

| Action | Description |
|---|---|
| INSERT | New source record not found in the target |
| UPDATE | Existing record with modified values |
| SKIP | Existing record with identical values |
| REVIEW | Target record missing from the source |

Records classified as REVIEW are not automatically deleted.

The loading process supports multiple tables through reusable, configuration-driven functions.

### 5. Transaction Management

Database modifications are executed within a transaction.

- Successful operations are committed.
- Failed operations trigger a rollback.
- Foreign key dependencies determine the loading order.
- Parameterized SQL statements are used for data modifications.

## Monitoring and Logging

The pipeline implements persistent execution monitoring using Python's standard logging library.

Logging features include:

- Unique execution identifiers.
- Execution timestamps.
- INFO, WARNING, and ERROR messages.
- Stage-level execution times.
- Inserted, updated, skipped, and review record counts.
- Error messages and exit codes.
- Automatic log rotation.

The active log file is stored at `logs/pipeline.log`.

Log rotation is configured with a 5 MiB file size threshold and three backup files.

## Automation

The pipeline was configured using Windows Task Scheduler to execute daily at 11:00 AM during testing.

The scheduled task invokes the Python interpreter from the project's virtual environment and executes `run_pipeline.py`.

The configuration prevents overlapping instances of the same scheduled task.

Successful on-demand execution through Windows Task Scheduler was validated with a return code of `0x0`.

The automatic time-based trigger was successfully validated on December 17, 2026. The pipeline started at 11:00:03 AM and completed at 11:00:27 AM, with a total execution time of 23.97 seconds, 1,410 unchanged records, and a successful Task Scheduler return code of 0x0.

## Testing and Validation

| Test | Validated Behavior |
|---|---|
| Data Quality | Automated validation and reconciliation |
| Full Refresh | Repeatable database loading |
| Change Detection | Identification of new and modified records |
| Incremental Loading | Correct insert and update operations |
| Generic Loader | Multiple tables and composite keys |
| Transaction Rollback | Recovery from failed database operations |
| Persistence | Committed changes remain available |
| Idempotency | Unchanged records are not rewritten |
| Fault Injection | Controlled execution failure |
| Failure Recovery | Successful execution after a simulated failure |
| Task Scheduler | Successful on-demand execution |
| Scheduled Trigger | Successful automatic execution at 11:00 AM |

### Validated Execution Results

| Metric | Result |
|---|---:|
| Source and target records compared | 1,410 |
| Inserted records | 0 |
| Updated records | 0 |
| Skipped records | 1,410 |
| Records requiring review | 0 |
| Successful pipeline exit code | 0 |

A successful unchanged-data execution completed in 20.08 seconds.

An on-demand execution through Windows Task Scheduler completed in 48.88 seconds.

Execution times are local observations rather than controlled performance benchmarks.

## Troubleshooting and Root Cause Analysis

### Incident 1 — Duplicate Product Identifiers Within Carts

**Problem:** Multiple cart lines contained the same product identifier, preventing CartID and ProductID from functioning as a unique composite key.

**Root cause:** The source data allowed repeated products within individual shopping carts.

**Resolution:** Introduced LineNumber and established CartID and LineNumber as the composite primary key.

**Result:** Preserved all 800 cart lines while maintaining uniqueness and reconciliation.

### Incident 2 — Floating-Point Precision

**Problem:** The incremental loading process incorrectly identified 74 records as modified.

**Root cause:** Differences between Python floating-point representations and SQL Server DECIMAL precision generated inconsistent row hashes.

**Resolution:** Implemented schema-aware decimal normalization before SHA-256 hash generation.

**Result:** Eliminated the false-positive updates in the validated dataset and achieved 1,410 unchanged records.

## Failure Handling and Recovery

A controlled fault injection test replaced the Data Quality module with a nonexistent module during execution.

The pipeline successfully:

- Detected the execution failure.
- Recorded the error in the persistent log.
- Returned exit code 1.
- Cancelled incremental database loading.
- Preserved validated database counts and reconciliation totals.

A subsequent normal execution completed successfully without requiring changes to the production pipeline configuration.

## Repository Structure

    CommercialDataEngineering/
    |
    |-- config/
    |-- data/
    |   |-- raw/
    |   |-- processed/
    |   |-- rejected/
    |
    |-- docs/
    |   |-- incident_log.md
    |
    |-- logs/
    |-- reports/
    |
    |-- sql/
    |   |-- 01_create_database.sql
    |   |-- 02_create_staging_tables.sql
    |   |-- 03_validate_staging.sql
    |
    |-- src/
    |   |-- database/
    |   |   |-- connection.py
    |   |-- extract/
    |   |   |-- api_extractor.py
    |   |   |-- data_profiler.py
    |   |-- transform/
    |   |   |-- data_transformer.py
    |   |   |-- data_validator.py
    |   |-- load/
    |   |   |-- sql_loader.py
    |   |   |-- change_detector.py
    |   |   |-- debug_changes.py
    |   |   |-- incremental_loader.py
    |   |   |-- test_change_detector.py
    |   |   |-- test_generic_loader.py
    |   |   |-- test_incremental_loader.py
    |   |   |-- test_persistence.py
    |   |   |-- test_rollback.py
    |   |-- utils/
    |       |-- hash_utils.py
    |       |-- logger.py
    |
    |-- run_pipeline.py
    |-- test_pipeline_failure.py
    |-- requirements.txt
    |-- README.md
    |-- .gitignore

## Installation and Execution

### Prerequisites

- Python
- Microsoft SQL Server
- Microsoft ODBC Driver 18 for SQL Server
- Git
- Internet access

### Environment Setup

From the project root, execute the following PowerShell commands:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt

### Database Setup

Execute the following SQL scripts in order using SQL Server Management Studio:

    sql/01_create_database.sql
    sql/02_create_staging_tables.sql

The default database connection uses localhost, Windows Authentication, and the CommercialDataEngineering database.

Optional local environment variables:

    DB_SERVER=localhost
    DB_NAME=CommercialDataEngineering
    DB_DRIVER=ODBC Driver 18 for SQL Server

### Run the ETL Pipeline

    python run_pipeline.py

### Review Execution Logs

    Get-Content logs/pipeline.log -Tail 25

### Validate Database Results

Execute:

    sql/03_validate_staging.sql

### Run the Failure Recovery Test

    python test_pipeline_failure.py

Run the normal pipeline again to validate recovery:

    python run_pipeline.py

Database-modifying tests should only be executed against a dedicated development database.

## Limitations and Future Improvements

- The data source contains synthetic commercial data.
- Extraction retrieves complete source snapshots.
- Incremental loading is based on row-level hashing rather than CDC.
- Missing source records require review instead of automatic deletion.
- Automation depends on local machine availability.
- Logging is file-based rather than centralized.
- The current implementation is designed for a single-writer environment.
- Captured subprocess output is logged after each stage finishes.
- Cloud orchestration, centralized monitoring, and distributed processing are potential future enhancements.

## Author

Kevin Israel Villeda García

Data Analyst | Business Intelligence | Data Engineering

LinkedIn: https://www.linkedin.com/in/kevin-villeda-bi

## Project Purpose

This project was developed as a technical portfolio initiative to demonstrate practical Data Engineering capabilities through a reproducible, end-to-end ETL solution.