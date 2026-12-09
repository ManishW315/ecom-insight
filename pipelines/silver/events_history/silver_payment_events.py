# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_payment_events", comment="Payment details events")
@dp.expect("valid_payment_id", "payment_id IS NOT NULL")
@dp.expect("valid_order_id", "order_id IS NOT NULL")
@dp.expect("valid_payment_method", "payment_method IS NOT NULL")
@dp.expect("valid_payment_status", "payment_status IS NOT NULL")
def silver_payment_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(
        F.col("event_type").isin(
            "PAYMENT_INITIATED",
            "PAYMENT_SUCCESS",
            "PAYMENT_FAILED",
            "PAYMENT_REFUNDED",
        )
    )

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.payment_id").alias("payment_id"),
        F.get_json_object("payload_json", "$.order_id").alias("order_id"),
        F.get_json_object("payload_json", "$.payment_method").alias("payment_method"),
        F.get_json_object("payload_json", "$.amount").cast("decimal(18,2)").alias("amount"),
        F.get_json_object("payload_json", "$.payment_status").alias("payment_status"),
        F.to_timestamp(F.get_json_object("payload_json", "$.payment_time")).alias("payment_time"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
