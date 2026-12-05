"""Prove that Java, Spark, and the practice sample work on this computer.

Run from the project folder:

    python scripts/smoke_check.py
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pyspark.sql import functions as F  # noqa: E402

from tlc_practice import __version__  # noqa: E402
from tlc_practice.datasets import read_trips, read_zones  # noqa: E402
from tlc_practice.prepare import attach_zones, prepare_trips  # noqa: E402
from tlc_practice.session import build_session  # noqa: E402


def main() -> None:
    print(f"tlc-spark-practice {__version__}")
    print(f"Python {sys.version.split()[0]}")
    if shutil.which("java") is None:
        print("Java was not found on PATH.")
        print("Install a JDK 17 or 21, then run `java -version`.")
        print("没有在 PATH 里找到 Java。请安装 JDK 17 或 21，然后运行 java -version。")
        sys.exit(1)

    spark = build_session("smoke-check")
    try:
        tiny = spark.range(10).count()
        if tiny != 10:
            raise RuntimeError(f"Expected range count 10, got {tiny}")
        trips = read_trips(spark)
        zones = read_zones(spark)
        kept = prepare_trips(trips)
        named = attach_zones(kept, zones)
        summary = named.agg(
            F.count("*").alias("trips"),
            F.countDistinct("pickup_borough").alias("boroughs"),
        ).collect()[0]
        print(f"Spark {spark.version}")
        print(f"Sample rows: {trips.count()}")
        print(f"Rows after the practice filters: {summary['trips']}")
        print(f"Pickup boroughs in those rows: {summary['boroughs']}")
    except Exception as exc:
        text = str(exc)
        if "JAVA" in text.upper() or "Java" in text:
            print("Hint: Spark needs a JDK 17 or 21. Check `java -version` and JAVA_HOME.")
            print("提示：Spark 需要 JDK 17 或 21。请检查 java -version 和 JAVA_HOME。")
        raise
    finally:
        spark.stop()

    print("Smoke check passed. / 冒烟检查通过。")


if __name__ == "__main__":
    main()
