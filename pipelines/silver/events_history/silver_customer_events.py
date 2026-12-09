# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_customer_events", comment="Customer details events")
@dp.expect("valid_customer_id", "customer_id IS NOT NULL")
@dp.expect("valid_customer_first_name", "first_name IS NOT NULL")
@dp.expect("valid_customer_last_name", "last_name IS NOT NULL")
@dp.expect("valid_phone", "phone IS NOT NULL")
def silver_customer_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(F.col("event_type").isin("CUSTOMER_CREATED", "CUSTOMER_UPDATED"))

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.customer_id").alias("customer_id"),
        F.get_json_object("payload_json", "$.first_name").alias("first_name"),
        F.get_json_object("payload_json", "$.last_name").alias("last_name"),
        F.get_json_object("payload_json", "$.email").alias("email"),
        F.get_json_object("payload_json", "$.phone").alias("phone"),
        F.get_json_object("payload_json", "$.status").alias("status"),
        F.to_timestamp(F.get_json_object("payload_json", "$.created_at")).alias("created_at"),
        F.to_timestamp(F.get_json_object("payload_json", "$.updated_at")).alias("updated_at"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
