# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_customer_address_events", comment="Customer address details events")
@dp.expect("valid_customer_address_id", "address_id IS NOT NULL")
@dp.expect("valid_customer_id", "customer_id IS NOT NULL")
@dp.expect("valid_address_line1", "address_line1 IS NOT NULL")
@dp.expect("valid_postal_code", "postal_code IS NOT NULL")
def silver_customer_address_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(F.col("event_type").isin("CUSTOMER_ADDRESS_CREATED", "CUSTOMER_ADDRESS_UPDATED"))

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.address_id").alias("address_id"),
        F.get_json_object("payload_json", "$.customer_id").alias("customer_id"),
        F.get_json_object("payload_json", "$.address_type").alias("address_type"),
        F.get_json_object("payload_json", "$.address_line1").alias("address_line1"),
        F.get_json_object("payload_json", "$.address_line2").alias("address_line2"),
        F.get_json_object("payload_json", "$.city").alias("city"),
        F.get_json_object("payload_json", "$.state").alias("state"),
        F.get_json_object("payload_json", "$.postal_code").alias("postal_code"),
        F.get_json_object("payload_json", "$.country").alias("country"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
