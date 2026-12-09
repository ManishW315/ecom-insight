# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_warehouse_events", comment="Warehouse details events")
@dp.expect("valid_warehouse_id", "warehouse_id IS NOT NULL")
@dp.expect("valid_warehouse_name", "warehouse_name IS NOT NULL")
def silver_warehouse_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(F.col("event_type").isin("WAREHOUSE_CREATED"))

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.warehouse_id").alias("warehouse_id"),
        F.get_json_object("payload_json", "$.warehouse_name").alias("warehouse_name"),
        F.get_json_object("payload_json", "$.city").alias("city"),
        F.get_json_object("payload_json", "$.state").alias("state"),
        F.get_json_object("payload_json", "$.country").alias("country"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
