from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
)

from tlc_practice.prepare import RULES, attach_zones, prepare_trips

SCHEMA = StructType(
    [
        StructField("pickup", StringType()),
        StructField("dropoff", StringType()),
        StructField("passenger_count", LongType()),
        StructField("trip_distance", DoubleType()),
        StructField("fare_amount", DoubleType()),
        StructField("tip_amount", DoubleType()),
        StructField("total_amount", DoubleType()),
        StructField("PULocationID", IntegerType()),
        StructField("DOLocationID", IntegerType()),
    ]
)


def trips(spark: SparkSession, rows: list[tuple]):
    raw = spark.createDataFrame(rows, schema=SCHEMA)
    return raw.withColumn(
        "tpep_pickup_datetime", F.col("pickup").cast("timestamp_ntz")
    ).withColumn("tpep_dropoff_datetime", F.col("dropoff").cast("timestamp_ntz"))


GOOD = ("2024-01-15 08:00:00", "2024-01-15 08:20:00", 1, 2.5, 14.0, 2.0, 18.0, 4, 13)


def test_rule_names_are_unique_and_bilingual():
    names = [rule.name for rule in RULES]
    assert len(names) == len(set(names))
    for rule in RULES:
        assert rule.title_en
        assert rule.title_zh
        assert rule.why_en
        assert rule.why_zh


def test_a_normal_trip_is_kept_and_the_hour_is_the_clock(spark: SparkSession):
    kept = prepare_trips(trips(spark, [GOOD])).collect()
    assert len(kept) == 1
    assert kept[0]["pickup_hour"] == 8
    assert abs(kept[0]["trip_minutes"] - 20.0) < 0.01


def test_practice_rules_drop_bad_rows_and_keep_a_blank_passenger_count(spark: SparkSession):
    rows = [
        GOOD,
        ("2024-01-15 09:00:00", "2024-01-15 09:10:00", 1, 1.0, -3.0, 0.0, -1.0, 4, 13),
        ("2024-01-15 09:00:00", "2024-01-15 09:10:00", 0, 1.0, 10.0, 0.0, 12.0, 4, 13),
        ("2024-01-15 09:00:00", "2024-01-15 09:10:00", None, 1.0, 10.0, 0.0, 12.0, 4, 13),
        ("2024-01-15 09:00:00", "2024-01-15 09:10:00", 1, 1.0, 10.0, 0.0, 12.0, 264, 13),
        ("2002-12-31 23:00:00", "2002-12-31 23:20:00", 1, 1.0, 10.0, 0.0, 12.0, 4, 13),
        ("2024-01-15 09:00:00", "2024-01-15 09:10:00", 1, 0.0, 10.0, 0.0, 12.0, 4, 13),
        ("2024-01-15 09:00:00", "2024-01-15 13:30:00", 1, 1.0, 10.0, 0.0, 12.0, 4, 13),
    ]
    kept = prepare_trips(trips(spark, rows))
    assert kept.count() == 2
    hours = sorted(row["pickup_hour"] for row in kept.collect())
    assert hours == [8, 9]


def test_left_join_keeps_a_zone_id_missing_from_the_lookup(spark: SparkSession):
    raw = trips(
        spark,
        [
            GOOD,
            # 48 passes the 1–263 location rule, but it is absent from this tiny lookup.
            ("2024-01-15 10:00:00", "2024-01-15 10:15:00", 1, 1.2, 9.0, 0.0, 11.0, 48, 4),
        ],
    )
    zones = spark.createDataFrame(
        [(4, "Manhattan", "Alphabet City", "Yellow Zone"), (13, "Manhattan", "Battery Park City", "Yellow Zone")],
        ["LocationID", "Borough", "Zone", "service_zone"],
    )
    joined = attach_zones(prepare_trips(raw), zones)
    assert joined.count() == 2
    known = joined.filter(F.col("PULocationID") == 4).collect()[0]
    missing = joined.filter(F.col("PULocationID") == 48).collect()[0]
    assert known["pickup_zone"] == "Alphabet City"
    assert known["pickup_borough"] == "Manhattan"
    assert missing["pickup_zone"] is None
