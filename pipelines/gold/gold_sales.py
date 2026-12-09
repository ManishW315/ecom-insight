# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

SOURCE_TABLE = "ecom_insight_dev.silver.silver_orders"


@dp.materialized_view(name="gold_sales", comment="Daily sales performance aggregated by order date and currency")
def gold_sales():

    orders_df = spark.read.table(SOURCE_TABLE).filter(F.col("order_time").isNotNull())

    sales_df = orders_df.groupBy(F.to_date("order_time").alias("order_date"), F.col("currency")).agg(
        F.countDistinct("order_id").alias("total_orders"),
        F.sum(F.when(F.col("order_status") == "DELIVERED", 1).otherwise(0)).alias("delivered_orders"),
        F.sum(F.when(F.col("order_status") == "PAYMENT_FAILED", 1).otherwise(0)).alias("payment_failed_orders"),
        F.sum(F.when(F.col("order_status") == "DELIVERED", F.col("total_amount")).otherwise(F.lit(0).cast("decimal(18,2)"))).alias(
            "delivered_revenue"
        ),
        F.round(F.avg(F.when(F.col("order_status") == "DELIVERED", F.col("total_amount"))), 2).alias("average_delivered_order_value"),
    )

    return sales_df
