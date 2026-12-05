from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from tlc_practice import catalog
from tlc_practice.datasets import hash_key, read_trips, read_zones


def test_spark_can_count_a_tiny_range(spark: SparkSession):
    assert spark.range(10).count() == 10


def test_sample_is_the_documented_subset(spark: SparkSession):
    trips = read_trips(spark)
    assert trips.count() == catalog.SAMPLE_ROWS
    assert "Airport_fee" in trips.columns
    assert "cbd_congestion_fee" not in trips.columns
    bad = trips.filter(F.pmod(hash_key(), F.lit(catalog.SAMPLE_MODULUS)) != 0).count()
    assert bad == 0


def test_zone_lookup_names_match_the_tlc_file(spark: SparkSession):
    zones = read_zones(spark)
    alphabet = zones.filter(F.col("LocationID") == 4).collect()[0]
    unknown = zones.filter(F.col("LocationID") == 264).collect()[0]
    outside = zones.filter(F.col("LocationID") == 265).collect()[0]
    assert alphabet["Borough"] == "Manhattan"
    assert alphabet["Zone"] == "Alphabet City"
    assert unknown["Borough"] == "Unknown"
    assert outside["Zone"] == "Outside of NYC"
    assert zones.count() == 265
