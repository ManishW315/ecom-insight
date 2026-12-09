# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_order_events", comment="Typed order lifecycle events")
@dp.expect("valid_order_id", "order_id IS NOT NULL")
@dp.expect("valid_customer_id", "customer_id IS NOT NULL")
@dp.expect("valid_order_status", "order_status IS NOT NULL")
def silver_order_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(F.col("event_type").isin("ORDER_CREATED", "ORDER_UPDATED"))

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.order_id").alias("order_id"),
        F.get_json_object("payload_json", "$.customer_id").alias("customer_id"),
        F.to_timestamp(F.get_json_object("payload_json", "$.order_time")).alias("order_time"),
        F.get_json_object("payload_json", "$.order_status").alias("order_status"),
        F.get_json_object("payload_json", "$.total_amount").cast("decimal(18,2)").alias("total_amount"),
        F.get_json_object("payload_json", "$.currency").alias("currency"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
