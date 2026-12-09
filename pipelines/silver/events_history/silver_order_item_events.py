# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_order_item_events", comment="Order Item details events")
@dp.expect("valid_order_item_id", "order_item_id IS NOT NULL")
@dp.expect("valid_order_id", "order_id IS NOT NULL")
@dp.expect("valid_product_id", "product_id IS NOT NULL")
def silver_order_item_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(F.col("event_type").isin("ORDER_ITEM_CREATED"))

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.order_item_id").alias("order_item_id"),
        F.get_json_object("payload_json", "$.order_id").alias("order_id"),
        F.get_json_object("payload_json", "$.product_id").alias("product_id"),
        F.get_json_object("payload_json", "$.quantity").cast("int").alias("quantity"),
        F.get_json_object("payload_json", "$.unit_price").cast("decimal(18,2)").alias("unit_price"),
        F.get_json_object("payload_json", "$.line_amount").cast("decimal(18,2)").alias("line_amount"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
