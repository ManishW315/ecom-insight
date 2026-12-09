# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F

ORDERS_TABLE = "ecom_insight_dev.silver.silver_orders"
CUSTOMERS_TABLE = "ecom_insight_dev.silver.silver_customers"


@dp.materialized_view(name="gold_customer_analytics", comment="Customer-level purchasing and lifetime value analytics")
def gold_customer_analytics():

    orders = spark.read.table(ORDERS_TABLE)

    customer_metrics = orders.groupBy("customer_id").agg(
        F.countDistinct("order_id").alias("total_orders"),
        F.countDistinct(F.when(F.col("order_status") == "DELIVERED", F.col("order_id"))).alias("delivered_orders"),
        F.sum(F.when(F.col("order_status") == "DELIVERED", F.col("total_amount")).otherwise(F.lit(0).cast("decimal(18,2)"))).alias("lifetime_spend"),
        F.max("order_time").alias("last_order_date"),
    )

    customer_metrics = customer_metrics.withColumn(
        "average_order_value", F.when(F.col("delivered_orders") > 0, F.col("lifetime_spend") / F.col("delivered_orders"))
    )

    customers = (
        spark.read.table(CUSTOMERS_TABLE).select("customer_id", "first_name", "last_name", "status").withColumnRenamed("status", "customer_status")
    )

    result = customer_metrics.join(customers, on="customer_id", how="left").select(
        "customer_id",
        "first_name",
        "last_name",
        "customer_status",
        "total_orders",
        "delivered_orders",
        "lifetime_spend",
        "average_order_value",
        "last_order_date",
    )

    return result
