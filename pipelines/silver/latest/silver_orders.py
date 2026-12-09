# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SOURCE_TABLE = "silver_order_events"


dp.create_streaming_table(name="silver_orders", comment="Latest current state of each order")


dp.create_auto_cdc_flow(target="silver_orders", source=SOURCE_TABLE, keys=["order_id"], sequence_by=F.col("event_time"), stored_as_scd_type=1)
