# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F
from pyspark.sql.window import Window

INVENTORY_TABLE = "ecom_insight_dev.silver.silver_inventories"
PRODUCTS_TABLE = "ecom_insight_dev.silver.silver_products"
WAREHOUSE_EVENTS_TABLE = "ecom_insight_dev.silver.silver_warehouse_events"


@dp.materialized_view(name="gold_inventory_analytics", comment="Current inventory availability by product and warehouse")
def gold_inventory_analytics():

    inventory = spark.read.table(INVENTORY_TABLE)

    products = spark.read.table(PRODUCTS_TABLE).select("product_id", "sku", "product_name", F.col("status").alias("product_status"))

    warehouse_window = Window.partitionBy("warehouse_id").orderBy(F.col("event_time").desc(), F.col("event_id").desc())

    warehouses = (
        spark.read.table(WAREHOUSE_EVENTS_TABLE)
        .withColumn("row_num", F.row_number().over(warehouse_window))
        .filter(F.col("row_num") == 1)
        .select("warehouse_id", "warehouse_name", "city", "state", "country")
    )

    result = (
        inventory.join(products, on="product_id", how="left")
        .join(warehouses, on="warehouse_id", how="left")
        .withColumn("total_quantity", F.col("available_quantity") + F.col("reserved_quantity"))
        .select(
            "inventory_id",
            "product_id",
            "sku",
            "product_name",
            "product_status",
            "warehouse_id",
            "warehouse_name",
            "city",
            "state",
            "country",
            "available_quantity",
            "reserved_quantity",
            "total_quantity",
            F.col("event_time").alias("inventory_updated_at"),
        )
    )

    return result
