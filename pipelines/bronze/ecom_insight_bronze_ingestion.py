# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql.functions import col, current_timestamp

# Confluent Cloud configuration
BOOTSTRAP_SERVERS = "lkc-w70dz15.ap-south-1.aws.public.confluent.cloud:9092"
KAFKA_TOPIC = "ecom.events"


@dp.table(name="kafka_events", comment="Raw e-commerce events ingested from Confluent Cloud Kafka")
def kafka_events():

    # Retrieve Confluent credentials from Databricks Secrets
    api_key = dbutils.secrets.get(scope="ecom-insight", key="confluent-api-key")

    api_secret = dbutils.secrets.get(scope="ecom-insight", key="confluent-api-secret")

    # Kafka authentication configuration
    kafka_options = {
        "kafka.bootstrap.servers": BOOTSTRAP_SERVERS,
        "subscribe": KAFKA_TOPIC,
        "startingOffsets": "earliest",
        "maxOffsetsPerTrigger": "1000",
        "kafka.security.protocol": "SASL_SSL",
        "kafka.sasl.mechanism": "PLAIN",
        "kafka.sasl.jaas.config": (
            f'kafkashaded.org.apache.kafka.common.security.plain.PlainLoginModule required username="{api_key}" password="{api_secret}";'
        ),
    }

    # Read events from Kafka
    raw_events = spark.readStream.format("kafka").options(**kafka_options).load()

    # Preserve raw payload and Kafka metadata
    bronze_events = raw_events.select(
        col("key").cast("string").alias("message_key"),
        col("value").cast("string").alias("event_json"),
        col("topic"),
        col("partition"),
        col("offset"),
        col("timestamp").alias("kafka_timestamp"),
        current_timestamp().alias("ingestion_timestamp"),
    )

    return bronze_events
