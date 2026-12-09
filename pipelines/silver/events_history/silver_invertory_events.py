# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_inventory_events", comment="Inventory events")
@dp.expect("valid_inventory_id", "inventory_id IS NOT NULL")
@dp.expect("valid_product_id", "product_id IS NOT NULL")
@dp.expect("valid_warehouse_id", "warehouse_id IS NOT NULL")
def silver_inventory_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(F.col("event_type").isin("INVENTORY_CREATED", "INVENTORY_UPDATED"))

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.inventory_id").alias("inventory_id"),
        F.get_json_object("payload_json", "$.product_id").alias("product_id"),
        F.get_json_object("payload_json", "$.warehouse_id").alias("warehouse_id"),
        F.coalesce(F.get_json_object("payload_json", "$.available_quantity").cast("int"), F.lit(0)).alias("available_quantity"),
        F.coalesce(F.get_json_object("payload_json", "$.reserved_quantity").cast("int"), F.lit(0)).alias("reserved_quantity"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
