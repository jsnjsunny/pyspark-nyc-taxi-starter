"""Start a small local Spark session for the lessons."""

from __future__ import annotations

import os
from pathlib import Path

from pyspark.sql import SparkSession

# Do this before the JVM starts. It stops a noisy "hostname is loopback" warning.
os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")

_LOG4J = Path(__file__).with_name("log4j2.properties")


def build_session(app_name: str = "tlc-spark-practice") -> SparkSession:
    """Start Spark on this computer.

    local[2] means two threads on this machine. There is no cluster.
    The Spark web UI is off so a beginner is not asked to open another port.
    """
    spark = (
        SparkSession.builder.appName(app_name)
        .master("local[2]")
        .config("spark.driver.memory", "1g")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.log.level", "ERROR")
        .config(
            "spark.driver.extraJavaOptions",
            f"-Dlog4j2.configurationFile={_LOG4J}",
        )
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark
