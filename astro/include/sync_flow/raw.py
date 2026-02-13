import os
import logging
from azure.storage.blob import BlobServiceClient
from pyspark.sql import SparkSession
from pyspark.sql.functions import lit, current_date, current_timestamp
from .common import SyncFlowConfig

logger = logging.getLogger(__name__)

class RawLayer:
    def __init__(self, spark: SparkSession):
        self.spark = spark
        self.config = SyncFlowConfig()
        self.blob_service_client = BlobServiceClient(
            account_url=f"https://{self.config.account_name}.blob.core.windows.net",
            credential=self.config.sas_token
        )
        self.landing_client = self.blob_service_client.get_container_client(self.config.landing_container)
        self.raw_client = self.blob_service_client.get_container_client(self.config.raw_container)

    def ensure_raw_container(self):
        try:
            if not self.raw_client.exists():
                self.raw_client.create_container()
                logger.info(f"Created raw container: {self.config.raw_container}")
        except Exception as e:
            logger.warning(f"Could not create raw container: {e}")

    def process(self):
        logger.info("Starting Raw Layer processing")
        self.ensure_raw_container()

        # List CSV files
        blobs = self.landing_client.list_blobs()
        csv_blobs = [b for b in blobs if b.name.endswith('.csv')]
        logger.info(f"Found {len(csv_blobs)} CSV files in landing.")

        for blob in csv_blobs:
            try:
                self._process_file(blob.name)
            except Exception as e:
                logger.error(f"Failed to process file {blob.name}: {e}")

    def _process_file(self, blob_name):
        logger.info(f"Processing file: {blob_name}")
        
        source_path = self.config.get_adls_path(self.config.landing_container, blob_name)
        
        file_name = os.path.basename(blob_name)
        table_name = os.path.splitext(file_name)[0]

        # Read CSV
        df = self.spark.read.option("header", "true").option("inferSchema", "true").csv(source_path)

        # Add metadata
        df = df.withColumn("processing_date", current_date()) \
               .withColumn("processing_timestamp", current_timestamp()) \
               .withColumn("source_file_name", lit(file_name))

        # Write to Delta
        dest_path = self.config.get_adls_path(self.config.raw_container, table_name)
        df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(dest_path)
        logger.info(f"Written {table_name} to {dest_path}")
