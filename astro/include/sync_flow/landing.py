import os
import logging
import pandas as pd
from sqlalchemy import create_engine
from azure.storage.filedatalake import DataLakeServiceClient
from urllib.parse import quote_plus
from datetime import datetime
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

class LandingLayer:
    def __init__(self):
        load_dotenv()
        self.account_name = os.getenv("ADLS_ACCOUNT_NAME")
        self.file_system_name = os.getenv("ADLS_FILE_SYSTEM_NAME")
        self.sas_token = os.getenv("ADLS_SAS_TOKEN")
        self.server = os.getenv("SQL_SERVER")
        self.database = os.getenv("SQL_DATABASE")
        self.schema = os.getenv("SQL_SCHEMA")
        self.username = os.getenv("SQL_USERNAME")
        self.password = quote_plus(os.getenv("SQL_PASSWORD"))

    def process(self):
        logger.info("Starting Landing Zone processing")
        
        # Connect to SQL Server
        conn_str = f"mssql+pyodbc://{self.username}:{self.password}@{self.server}/{self.database}?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes&Connection_Timeout=60"
        engine = create_engine(conn_str)
        
        # Connect to ADLS
        service_client = DataLakeServiceClient(
            account_url=f"https://{self.account_name}.dfs.core.windows.net",
            credential=self.sas_token
        )
        fs_client = service_client.get_file_system_client(self.file_system_name)
        dir_client = fs_client.get_directory_client("/")

        # Get tables
        query = f"SELECT table_name FROM INFORMATION_SCHEMA.TABLES WHERE table_schema = '{self.schema}'"
        tables = pd.read_sql(query, engine)
        logger.info(f"Found {len(tables)} tables")

        for _, row in tables.iterrows():
            table = row["table_name"]
            self._extract_table(engine, dir_client, table)

    def _extract_table(self, engine, dir_client, table):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"{table}_{timestamp}.csv"
        
        logger.info(f"Extracting {table} to {file_name}")
        df = pd.read_sql(f"SELECT * FROM {self.schema}.{table}", engine)
        
        file_client = dir_client.get_file_client(file_name)
        file_client.upload_data(df.to_csv(index=False).encode(), overwrite=True)
