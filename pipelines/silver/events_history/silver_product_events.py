# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_product_events", comment="Typed product events")
@dp.expect("valid_product_id", "product_id IS NOT NULL")
@dp.expect("valid_sku", "sku IS NOT NULL")
@dp.expect("valid_product_name", "product_name IS NOT NULL")
@dp.expect("valid_current_price", "current_price IS NOT NULL")
def silver_product_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(F.col("event_type").isin("PRODUCT_CREATED", "PRODUCT_UPDATED"))

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.product_id").alias("product_id"),
        F.get_json_object("payload_json", "$.sku").alias("sku"),
        F.get_json_object("payload_json", "$.product_name").alias("product_name"),
        F.get_json_object("payload_json", "$.current_price").cast("decimal(18,2)").alias("current_price"),
        F.get_json_object("payload_json", "$.status").alias("status"),
        F.to_timestamp(F.get_json_object("payload_json", "$.created_at")).alias("created_at"),
        F.to_timestamp(F.get_json_object("payload_json", "$.updated_at")).alias("updated_at"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
