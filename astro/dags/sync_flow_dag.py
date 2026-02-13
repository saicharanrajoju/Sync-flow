from airflow.decorators import dag, task
from datetime import datetime
import sys
import logging

# Add include to path
sys.path.append('/usr/local/airflow/include')

from sync_flow.common import get_spark_session
from sync_flow.landing import LandingLayer
from sync_flow.raw import RawLayer
from sync_flow.enriched import EnrichedLayer
from sync_flow.analytics import AnalyticsLayer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dag(
    dag_id="SyncFlow_ETL",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["syncflow", "etl", "azure", "spark"],
    description="SyncFlow Pipeline: SQL -> Landing -> Raw -> Enriched -> Analytics"
)
def sync_flow_pipeline():

    @task()
    def landing_task():
        try:
            LandingLayer().process()
        except Exception as e:
            logger.error(f"Landing failed: {e}")
            raise

    @task()
    def raw_task():
        spark = get_spark_session("SyncFlow_Raw")
        try:
            RawLayer(spark).process()
        except Exception as e:
            logger.error(f"Raw failed: {e}")
            raise

    @task()
    def enriched_task():
        spark = get_spark_session("SyncFlow_Enriched")
        try:
            EnrichedLayer(spark).process()
        except Exception as e:
            logger.error(f"Enriched failed: {e}")
            raise

    @task()
    def analytics_task():
        spark = get_spark_session("SyncFlow_Analytics")
        try:
            AnalyticsLayer(spark).process()
        except Exception as e:
            logger.error(f"Analytics failed: {e}")
            raise
    
    @task(trigger_rule="all_done")
    def cleanup_task():
        spark = get_spark_session("SyncFlow_Cleanup")
        spark.stop()

    landing = landing_task()
    raw = raw_task()
    enriched = enriched_task()
    analytics = analytics_task()
    cleanup = cleanup_task()

    landing >> raw >> enriched >> analytics >> cleanup

dag = sync_flow_pipeline()