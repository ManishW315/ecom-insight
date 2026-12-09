# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SOURCE_TABLE = "silver_customer_events"


dp.create_streaming_table(name="silver_customers", comment="Latest current state of each customer")


dp.create_auto_cdc_flow(target="silver_customers", source=SOURCE_TABLE, keys=["customer_id"], sequence_by=F.col("event_time"), stored_as_scd_type=1)
