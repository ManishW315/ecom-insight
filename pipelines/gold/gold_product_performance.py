# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

ORDERS_TABLE = "ecom_insight_dev.silver.silver_orders"
ORDER_ITEMS_TABLE = "ecom_insight_dev.silver.silver_order_item_events"
PRODUCTS_TABLE = "ecom_insight_dev.silver.silver_products"


@dp.materialized_view(name="gold_product_performance", comment="Product-level sales performance for delivered orders")
def gold_product_performance():

    delivered_orders = spark.read.table(ORDERS_TABLE).filter(F.col("order_status") == "DELIVERED").select("order_id").distinct()

    order_items = spark.read.table(ORDER_ITEMS_TABLE)

    product_sales = (
        order_items.join(delivered_orders, on="order_id", how="inner")
        .groupBy("product_id")
        .agg(
            F.sum("quantity").alias("total_units_sold"),
            F.sum("line_amount").alias("total_revenue"),
            F.countDistinct("order_id").alias("number_of_orders"),
            F.avg("unit_price").alias("average_selling_price"),
        )
    )

    products = spark.read.table(PRODUCTS_TABLE).select("product_id", "sku", "product_name", "current_price", F.col("status").alias("product_status"))

    result = product_sales.join(products, on="product_id", how="left").select(
        "product_id",
        "sku",
        "product_name",
        "product_status",
        "current_price",
        "total_units_sold",
        "total_revenue",
        "number_of_orders",
        "average_selling_price",
    )

    return result
