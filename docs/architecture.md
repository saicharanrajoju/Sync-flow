# System Architecture

SyncFlow implements a layered data platform architecture designed to optimize for data quality, lineage, and query performance.

## Data Stratification

The pipeline organizes data into three distinct logical layers, each serving a specific purpose in the data lifecycle.

### 1. Raw Layer (Ingestion)

*   **Source**: SQL Server (Operational Database)
*   **Format**: Delta Lake
*   **Description**: This layer contains the raw, immutable data ingested directly from the source systems.
*   **Metadata**: System-generated columns such as `processing_date` and `source_file` are appended for auditability.

### 2. Enriched Layer (Transformation)

*   **Source**: Raw Layer
*   **Format**: Delta Lake
*   **Description**: This layer represents the "Single Source of Truth". Data is cleaned, standardized, and validated against quality rules.
*   **Operations**:
    *   Standardization of column naming conventions.
    *   Data typing and casting.
    *   Null value handling and deduplication.

### 3. Analytics Layer (Serving)

*   **Source**: Enriched Layer
*   **Format**: Delta Lake
*   **Description**: This layer is optimized for analytical queries and reporting. It follows dimensional modeling principles (Star Schema).
*   **Models**:
    *   **Fact Tables**: `Fact_Deliveries`
    *   **Dimension Tables**: `Dim_Customer`, `Dim_Vehicle`, `Dim_Driver`

## Technology Stack

*   **Compute**: Apache Spark 3.x
*   **Storage**: Azure Data Lake Storage Gen2
*   **Orchestration**: Apache Airflow 2.x
*   **Infrastructure**: Terraform