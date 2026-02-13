import logging
import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, upper, trim, to_date, to_timestamp, lit, current_timestamp, regexp_replace, when, lower
from pyspark.sql.types import DoubleType
from azure.storage.blob import BlobServiceClient
from .common import SyncFlowConfig

logger = logging.getLogger(__name__)

class EnrichedLayer:
    def __init__(self, spark: SparkSession):
        self.spark = spark
        self.config = SyncFlowConfig()
        self.blob_service_client = BlobServiceClient(
            account_url=f"https://{self.config.account_name}.blob.core.windows.net",
            credential=self.config.sas_token
        )
        self.raw_client = self.blob_service_client.get_container_client(self.config.raw_container)
        self.enriched_client = self.blob_service_client.get_container_client(self.config.enriched_container)

        self.COLUMN_MAPPING = {
            'CD_': 'CODIGO_', 'TP_': 'TIPO_', 'VL_': 'VALOR_', 'DT_': 'DATA_',
            'HR_': 'HORA_', 'NM_': 'NOME_', 'DS_': 'DESCRICAO_', 'NR_': 'NUMERO_',
            'ID_': 'IDENTIFICADOR_', 'QT_': 'QUANTIDADE_', 'PC_': 'PRECO_',
            'ST_': 'STATUS_', 'END_': 'ENDERECO_', 'KM_': 'QUILOMETROS_',
            'CPF_': 'DOCUMENTO_CPF_', 'CNPJ_': 'DOCUMENTO_CNPJ_', 'CEP_': 'CODIGO_POSTAL_'
        }

    def ensure_enriched_container(self):
        try:
            if not self.enriched_client.exists():
                self.enriched_client.create_container()
        except Exception:
            pass

    def process(self):
        logger.info("Starting Enriched Layer processing")
        self.ensure_enriched_container()

        # List tables (folders) in Raw
        blobs = list(self.raw_client.list_blobs())
        tables = set()
        for blob in blobs:
            if '/' in blob.name:
                tables.add(blob.name.split('/')[0])
        
        logger.info(f"Found tables: {tables}")

        for table in tables:
            try:
                self._process_table(table)
            except Exception as e:
                logger.error(f"Error processing {table}: {e}")

    def _process_table(self, table_name):
        logger.info(f"Processing table: {table_name}")
        source_path = self.config.get_adls_path(self.config.raw_container, table_name)
        
        df = self.spark.read.format("delta").load(source_path)
        
        # 1. Standardize Names
        df = self._standardize_columns(df, table_name)
        
        # 2. Quality Checks
        df = self._apply_quality(df)
        
        # 3. Business Rules
        df = self._apply_business_rules(df, table_name)
        
        dest_path = self.config.get_adls_path(self.config.enriched_container, table_name)
        df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(dest_path)
        logger.info(f"Saved {table_name} to Enriched")

    def _standardize_columns(self, df, table_name):
        for old_col in df.columns:
            new_col = old_col.upper()
            for k, v in self.COLUMN_MAPPING.items():
                new_col = new_col.replace(k, v)
            if old_col != new_col:
                df = df.withColumnRenamed(old_col, new_col)
        
        return df.withColumn("_ENRICHED_INGESTION_TIMESTAMP", current_timestamp()) \
                 .withColumn("_SOURCE_TABLE", lit(table_name))

    def _apply_quality(self, df):
        df = df.dropDuplicates()
        # Convert strings to upper
        for col_name, dtype in df.dtypes:
            if dtype == "string":
                df = df.withColumn(col_name, upper(col(col_name)))
                df = df.withColumn(col_name, trim(col(col_name)))
            
            # Simple soft casting for dates/timestamps based on name hints
            if "DATA_" in col_name or "DT_" in col_name:
                # Try cast, if fail it becomes null
                df = df.withColumn(col_name, to_date(col(col_name)))
                
        return df

    def _apply_business_rules(self, df, table_name):
        # Simplified business rules based on original code
        base_name = table_name.lower()
        
        if "clientes" in base_name:
            if "CPF_CNPJ" in df.columns:
                df = df.withColumn("CPF_CNPJ", regexp_replace(col("CPF_CNPJ"), "[^0-9]", ""))
        
        if "veiculos" in base_name:
            if "PLACA" in df.columns:
                df = df.withColumn("PLACA", regexp_replace(col("PLACA"), "[ -]", ""))
                
        # Casting numeric columns
        for c in ["VALOR_FRETE", "PESO_CARGA_KG", "CUSTO_MANUTENCAO", "LITROS", "VALOR_TOTAL", "VALOR_MULTA"]:
            if c in df.columns:
                df = df.withColumn(c, col(c).cast(DoubleType()))

        return df
