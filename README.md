# SyncFlow Enterprise Data Pipeline

## Executive Summary

SyncFlow is a scalable, enterprise-grade Extract, Transform, Load (ETL) solution designed for the ingestion and processing of high-volume logistics and supply chain data. Architected for reliability and observability, SyncFlow leverages a modern data stack comprising Apache Spark, Apache Airflow, and Azure Data Lake Storage (ADLS) Gen2 to ensure data integrity and timely delivery of analytical insights.

## System Architecture

The SyncFlow architecture follows a multi-layered "Medallion" architecture pattern (Bronze/Silver/Gold) to promote ease of data management and quality assurance.

1.  **Ingestion Layer (Landing)**:
    -   Automated extraction of raw data from SQL Server operational databases.
    -   Data is staged in the `landing` container in CSV format for auditability.

2.  **Processing Layer (Raw & Enriched)**:
    -   **Raw (Bronze)**: Ingestion of data into Delta Lake format with schema enforcement.
    -   **Enriched (Silver)**: application of business rules, data standardization, type casting, and deduplication.
    -   Powered by Apache Spark for distributed computing capabilities.

3.  **Analytics Layer (Gold)**:
    -   Aggregation of enriched data into a dimensional Star Schema model.
    -   Generation of Fact (`Fato_Entregas`) and Dimension (`Dim_Cliente`, `Dim_Motorista`, etc.) tables optimized for Business Intelligence tools.

4.  **Orchestration & Observability**:
    -   **Apache Airflow**: Manages complex dependencies and schedules workflows via Directed Acyclic Graphs (DAGs).
    -   **Observability Dashboard**: A Next.js-based interface providing real-time visibility into pipeline execution status and health metrics.

## Technology Stack

### Core Infrastructure
-   **Compute Engine**: Apache Spark 3.3.0
-   **Orchestration**: Apache Airflow 2.x (via Astronomer Runtime)
-   **Storage**: Azure Data Lake Storage Gen2
-   **Infrastructure as Code**: Terraform

### Application Layer
-   **Backend Logic**: Python 3.9+ (PySpark, Pandas)
-   **Frontend Interface**: Next.js 14, React, TypeScript
-   **Styling**: Tailwind CSS

## Repository Structure

The code repository is organized into distinct functional modules:

-   `/astro`: Contains Airflow DAG definitions, Spark job scripts, and Python dependency requirements.
-   `/iac`: Terraform configuration files for provisioning Azure infrastructure resources.
-   `/ui`: Source code for the operational monitoring dashboard.
-   `/docs`: Technical documentation and architectural diagrams.

## Prerequisites

Before deploying SyncFlow, ensure the following requirements are met:

-   **Docker Desktop**: Required for running the Airflow local development environment.
-   **Node.js (LTS)**: Required for building and running the UI dashboard.
-   **Terraform CLI**: Required for infrastructure provisioning.
-   **Azure CLI**: Required for authenticating with Azure services.
-   **Astro CLI**: Required for managing the Airflow environment.

## Installation and Configuration

### 1. Infrastructure Provisioning

Initialize and apply the Terraform configuration to provision the necessary Azure resources (Resource Group, Storage Account, Containers).

```bash
cd iac
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

### 2. Pipeline Configuration

Navigate to the `astro` directory and start the local Airflow environment. Ensure Docker is running.

```bash
cd astro
astro dev start
```

Access the Airflow UI at `http://localhost:8080`.

### 3. Dashboard Deployment

Install dependencies and start the monitoring dashboard server.

```bash
cd ui
npm install
npm run build
npm run start
```

Access the dashboard at `http://localhost:3000`.

## Testing

### Unit Testing
Run the Python unit tests located in the `astro/tests` directory to validate transformation logic.

```bash
cd astro
pytest
```

### Integration Testing
Trigger the `SyncFlow_ETL` DAG from the Airflow UI to execute an end-to-end pipeline run. validation of output data should be performed against the `analytics` container in ADLS.

## Support

For technical support or feature requests, please contact the Data Engineering team.

## License

Copyright (c) 2024 SyncFlow. All rights reserved.
This project is licensed under the MIT License.
