from pyspark.sql import SparkSession
import os
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SyncFlowConfig:
    def __init__(self):
        load_dotenv()
        self.account_name = os.getenv("ADLS_ACCOUNT_NAME")
        self.landing_container = os.getenv("ADLS_FILE_SYSTEM_NAME")
        self.raw_container = os.getenv("ADLS_RAW_CONTAINER_NAME", "raw")
        self.enriched_container = os.getenv("ADLS_ENRICHED_CONTAINER_NAME", "enriched")
        self.analytics_container = os.getenv("ADLS_ANALYTICS_CONTAINER_NAME", "analytics")
        self.sas_token = os.getenv("ADLS_SAS_TOKEN", "").replace('"', '')

    def get_adls_path(self, container, path=""):
        return f"abfss://{container}@{self.account_name}.dfs.core.windows.net/{path}"

def get_spark_session(app_name="SyncFlow"):
    """
    Creates or retrieves a SparkSession with Delta Lake support and Azure connectivity.
    """
    logger.info(f"Initializing Spark Session: {app_name}")
    
    builder = SparkSession.builder \
        .appName(app_name) \
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
        .config("spark.jars.packages", "io.delta:delta-core_2.12:2.3.0,org.apache.hadoop:hadoop-azure:3.3.6,org.apache.hadoop:hadoop-common:3.3.6,com.microsoft.azure:azure-storage:8.6.6") \
        .config("spark.sql.warehouse.dir", "/tmp/spark-warehouse") \
        .config("spark.driver.memory", "2g") \
        .config("spark.executor.memory", "2g") \
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
        .config("spark.sql.adaptive.enabled", "true")
        
    spark = builder.getOrCreate()
    
    # Configure SAS tokens for all containers
    config = SyncFlowConfig()
    containers = [config.landing_container, config.raw_container, config.enriched_container, config.analytics_container]
    
    if config.account_name and config.sas_token:
        for container in containers:
            if container:
                spark.conf.set(
                    f"fs.azure.sas.{container}.{config.account_name}.blob.core.windows.net",
                    config.sas_token
                )
                # Also set for dfs endpoint just in case
                spark.conf.set(
                    f"fs.azure.sas.{container}.{config.account_name}.dfs.core.windows.net",
                    config.sas_token
                )

    return spark
