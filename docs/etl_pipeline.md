# ETL Pipeline Specification

The data pipeline architecture executes a sequence of transformations to promote data through increasing levels of quality and structure.

## 1. Landing Phase (Extraction)

Data is extracted from the source SQL Server system and staged in the Data Lake.

*   **Extraction Logic**: Incremental load via `pandas` and `SQLAlchemy`.
*   **Destination**: `landing` container (Azure Data Lake Storage).
*   **Format**: CSV (Comma Separated Values).

## 2. Raw Phase (Ingestion)

In this phase, raw data is ingested into the analytical storage format with minimal modification.

*   **Processing Engine**: Apache Spark.
*   **Transformation Logic**: `astro/include/sync_flow/raw.py`.
*   **Destination**: `raw` container.
*   **Format**: Delta Lake.
*   **Schema Enforcement**: Schema inference with evolution enabled.

## 3. Enriched Phase (Transformation)

Data in this phase undergoes cleaning, standardization, and business rule application.

*   **Processing Engine**: Apache Spark.
*   **Transformation Logic**: `astro/include/sync_flow/enriched.py`.
*   **Destination**: `enriched` container.
*   **Key Operations**:
    *   Deduplication based on primary keys.
    *   Standardization of string formats (uppercase, trim).
    *   Data type validation and casting.

## 4. Analytics Phase (Aggregation)

The final phase models data for business intelligence consumption.

*   **Processing Engine**: Apache Spark.
*   **Transformation Logic**: `astro/include/sync_flow/analytics.py`.
*   **Destination**: `analytics` container.
*   **Data Model**: Star Schema (Fact and Dimension tables).
