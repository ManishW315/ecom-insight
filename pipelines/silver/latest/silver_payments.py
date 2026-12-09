# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SOURCE_TABLE = "silver_payment_events"


dp.create_streaming_table(name="silver_payments", comment="Latest current state of each payment")


dp.create_auto_cdc_flow(target="silver_payments", source=SOURCE_TABLE, keys=["payment_id"], sequence_by=F.col("event_time"), stored_as_scd_type=1)
