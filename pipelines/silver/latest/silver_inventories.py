# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SOURCE_TABLE = "silver_inventory_events"


dp.create_streaming_table(name="silver_inventories", comment="Latest current state of each inventory")


dp.create_auto_cdc_flow(
    target="silver_inventories",
    source=SOURCE_TABLE,
    keys=["inventory_id", "product_id", "warehouse_id"],
    sequence_by=F.col("event_time"),
    stored_as_scd_type=1,
)
