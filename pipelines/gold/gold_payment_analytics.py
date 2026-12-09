# ruff: noqa: F821

from pyspark import pipelines as dp
from pyspark.sql import functions as F
from pyspark.sql.window import Window

PAYMENT_EVENTS_TABLE = "ecom_insight_dev.silver.silver_payment_events"


@dp.materialized_view(name="gold_payment_analytics", comment="Payment performance based on the latest state of each payment")
def gold_payment_analytics():

    payment_window = Window.partitionBy("payment_id").orderBy(F.col("event_time").desc(), F.col("event_id").desc())

    latest_payments = (
        spark.read.table(PAYMENT_EVENTS_TABLE)
        .withColumn("row_num", F.row_number().over(payment_window))
        .filter(F.col("row_num") == 1)
        .drop("row_num")
    )

    result = (
        latest_payments.groupBy("payment_method", "payment_status")
        .agg(
            F.countDistinct("payment_id").alias("payment_attempts"),
            F.sum(F.when(F.col("payment_status") == "SUCCESS", 1).otherwise(0)).alias("successful_payments"),
            F.sum(F.when(F.col("payment_status") == "FAILED", 1).otherwise(0)).alias("failed_payments"),
            F.sum(F.when(F.col("payment_status") == "INITIATED", 1).otherwise(0)).alias("initiated_payments"),
            F.sum(F.when(F.col("payment_status") == "SUCCESS", F.col("amount")).otherwise(F.lit(0).cast("decimal(18,2)"))).alias(
                "successful_payment_amount"
            ),
            F.sum(F.when(F.col("payment_status") == "FAILED", F.col("amount")).otherwise(F.lit(0).cast("decimal(18,2)"))).alias(
                "failed_payment_amount"
            ),
        )
        .withColumn(
            "payment_success_rate",
            F.when(F.col("payment_attempts") > 0, F.round(F.col("successful_payments") / F.col("payment_attempts") * 100, 2)).otherwise(F.lit(0)),
        )
    )

    return result
