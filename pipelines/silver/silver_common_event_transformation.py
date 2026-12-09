# ruff: noqa: F821

import pyspark.sql.functions as F
from pyspark import pipelines as dp
from pyspark.sql.functions import (
    col,
    get_json_object,
    to_timestamp,
)

BRONZE_TABLE = "ecom_insight_dev.bronze.kafka_events"


@dp.table(
    name="silver_events",
    comment="Parsed and validated e-commerce event envelopes",
)
@dp.expect("valid_event_id", "event_id IS NOT NULL")
@dp.expect("valid_event_type", "event_type IS NOT NULL")
@dp.expect("valid_entity_id", "entity_id IS NOT NULL")
def silver_events():

    bronze_df = spark.readStream.table(BRONZE_TABLE)

    parsed_df = bronze_df.select(
        get_json_object(col("event_json"), "$.event_id").alias("event_id"),
        get_json_object(col("event_json"), "$.event_type").alias("event_type"),
        to_timestamp(get_json_object(col("event_json"), "$.event_time")).alias("event_time"),
        get_json_object(col("event_json"), "$.event_version").cast("int").alias("event_version"),
        get_json_object(col("event_json"), "$.schema_version").alias("schema_version"),
        get_json_object(col("event_json"), "$.producer").alias("producer"),
        get_json_object(col("event_json"), "$.entity_id").alias("entity_id"),
        get_json_object(col("event_json"), "$.payload").alias("payload_json"),
        col("topic"),
        col("partition"),
        col("offset"),
        col("kafka_timestamp"),
        col("ingestion_timestamp"),
    )

    classified_df = parsed_df.withColumn(
        "entity_type",
        # Entity names containing underscores need explicit handling.
        F.when(
            col("event_type").startswith("CUSTOMER_ADDRESS_"),
            "CUSTOMER_ADDRESS",
        )
        .when(
            col("event_type").startswith("PRODUCT_CATEGORY_"),
            "PRODUCT_CATEGORY",
        )
        .when(
            col("event_type").startswith("ORDER_ITEM_"),
            "ORDER_ITEM",
        )
        .when(
            col("event_type").startswith("SHIPMENT_ITEM_"),
            "SHIPMENT_ITEM",
        )
        .otherwise(
            # First token for single-word entity names.
            F.split(col("event_type"), "_").getItem(0)
        ),
    )

    return classified_df
