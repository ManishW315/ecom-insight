# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SOURCE_TABLE = "ecom_insight_dev.gold.gold_inventory_analytics"


@dp.materialized_view(name="gold_warehouse_analytics", comment="Warehouse-level inventory and stock availability analytics")
def gold_warehouse_analytics():

    inventory = spark.read.table(SOURCE_TABLE)

    result = inventory.groupBy("warehouse_id", "warehouse_name", "city", "state", "country").agg(
        F.countDistinct("inventory_id").alias("total_inventory_records"),
        F.countDistinct("product_id").alias("distinct_products"),
        F.sum("available_quantity").alias("available_quantity"),
        F.sum("reserved_quantity").alias("reserved_quantity"),
        F.sum("total_quantity").alias("total_quantity"),
        F.countDistinct(F.when(F.col("available_quantity") < 10, F.col("product_id"))).alias("low_stock_products"),
    )

    return result
