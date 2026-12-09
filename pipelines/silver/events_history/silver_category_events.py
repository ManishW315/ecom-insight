# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SILVER_EVENTS = "ecom_insight_dev.silver.silver_events"


@dp.table(name="silver_category_events", comment="Typed category events")
@dp.expect("valid_category_id", "category_id IS NOT NULL")
@dp.expect("valid_category_name", "category_name IS NOT NULL")
def silver_category_events():

    events_df = spark.readStream.table(SILVER_EVENTS).filter(F.col("event_type").isin("CATEGORY_CREATED", "CATEGORY_UPDATED"))

    return events_df.select(
        "event_id",
        "event_type",
        "event_time",
        "event_version",
        "producer",
        F.get_json_object("payload_json", "$.category_id").alias("category_id"),
        F.get_json_object("payload_json", "$.category_name").alias("category_name"),
        F.get_json_object("payload_json", "$.description").alias("description"),
        "kafka_timestamp",
        "ingestion_timestamp",
    )
