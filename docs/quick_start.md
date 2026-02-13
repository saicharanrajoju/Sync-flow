# Quick Start Guide

This guide details the steps required to deploy and execute the SyncFlow data pipeline in a local development environment.

## Prerequisites

Ensure the following tools are installed and configured:

*   **Python**: Version 3.10 or higher.
*   **Docker Desktop**: For containerized orchestration.
*   **Azure CLI**: For authenticating with Azure services.
*   **Node.js**: Version 18+ (Required for the UI).

## 1. Infrastructure Deployment

Provision the necessary Azure resources using Terraform.

1.  Navigate to the infrastructure directory:
    ```bash
    cd iac
    ```
2.  Initialize Terraform:
    ```bash
    terraform init
    ```
3.  Apply the configuration:
    ```bash
    terraform apply
    ```
    *Review the execution plan and confirm the apply action.*

## 2. Environment Configuration

Create a `.env` file in the `astro/` directory. Populate it with the connection details from the Terraform output.

```bash
ADLS_ACCOUNT_NAME=<your_storage_account_name>
ADLS_SAS_TOKEN=<your_sas_token>
SQL_CONNECTION_STRING=<your_sql_connection_string>
```

## 3. Pipeline Initialization

Start the Airflow orchestration environment.

1.  Navigate to the airflow directory:
    ```bash
    cd astro
    ```
2.  Start the local development server:
    ```bash
    astro dev start
    ```
3.  Access the Airflow UI at `http://localhost:8080`.

## 4. Dashboard Launch

Start the monitoring dashboard.

1.  Navigate to the UI directory:
    ```bash
    cd ui
    ```
2.  Install dependencies:
    ```bash
    npm install
    ```
3.  Start the development server:
    ```bash
    npm run dev
    ```
4.  Access the dashboard at `http://localhost:3000`.