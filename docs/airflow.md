# Orchestration

SyncFlow utilizes Apache Airflow for the scheduling, orchestration, and monitoring of data pipeline workflows.

## DAG Configuration

### `SyncFlow_ETL`

This is the primary Directed Acyclic Graph (DAG) responsible for the end-to-end execution of the data pipeline.

*   **Schedule**: Configurable (Default: Manual Trigger).
*   **Workflow Steps**:
    1.  **Extraction**: `landing_task` - Extracts data from the source system.
    2.  **Ingestion**: `raw_task` - Ingests data into the Raw layer.
    3.  **Transformation**: `enriched_task` - Promotes data to the Enriched layer.
    4.  **Aggregation**: `analytics_task` - Modeling data for the Analytics layer.
    5.  **Teardown**: `cleanup_task` - Terminates the Spark session to release resources.

## Monitoring and Observability

*   **Airflow UI**: Provides detailed logs, task duration metrics, and retry status for each DAG run.
*   **SyncFlow Dashboard**: Offers a high-level executive view of the pipeline's health and current stage status.
