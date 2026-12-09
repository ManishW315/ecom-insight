# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SOURCE_TABLE = "silver_customer_address_events"


dp.create_streaming_table(name="silver_customer_addresses", comment="Latest current state of each customer address")


dp.create_auto_cdc_flow(
    target="silver_customer_addresses", source=SOURCE_TABLE, keys=["address_id"], sequence_by=F.col("event_time"), stored_as_scd_type=1
)
