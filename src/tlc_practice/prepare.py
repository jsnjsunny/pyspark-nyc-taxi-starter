"""Cleaning rules for the lessons.

These rules are practice choices. They are not TLC policy, and they are not
the only reasonable way to clean the file.

A check has to be true. A blank value is not true, unless the rule explicitly
allows blank (the passenger-count rule does).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from pyspark.sql import Column, DataFrame
from pyspark.sql import functions as F


def trip_minutes() -> Column:
    seconds = F.unix_timestamp("tpep_dropoff_datetime") - F.unix_timestamp(
        "tpep_pickup_datetime"
    )
    return seconds / F.lit(60.0)


@dataclass(frozen=True)
class Rule:
    name: str
    title_en: str
    title_zh: str
    why_en: str
    why_zh: str
    holds: Callable[[], Column]


def _date(value: str) -> Column:
    return F.lit(value).cast("date")


RULES: tuple[Rule, ...] = (
    Rule(
        name="january_pickup",
        title_en="Pickup in January 2024",
        title_zh="上车时间在 2024 年 1 月",
        why_en=(
            "The file is the January 2024 publication, but the full file also "
            "contains a few impossible dates (year 2002). We keep pickups whose "
            "calendar date is inside January 2024."
        ),
        why_zh=(
            "文件名是 2024 年 1 月，但完整文件里还有少量不可能的日期（例如 2002 年）。"
            "我们只保留上车日历日期落在 2024 年 1 月的行。"
        ),
        holds=lambda: (
            F.col("pickup_date").isNotNull()
            & (F.col("pickup_date") >= _date("2024-01-01"))
            & (F.col("pickup_date") <= _date("2024-01-31"))
        ),
    ),
    Rule(
        name="duration_ok",
        title_en="Duration 1 to 180 minutes",
        title_zh="时长在 1 到 180 分钟",
        why_en=(
            "A trip that ends before it starts, lasts under a minute, or lasts "
            "more than three hours will distort an average. We drop those."
        ),
        why_zh="下车早于上车、短于 1 分钟、或长于 3 小时的记录会把平均值拉歪。这些行去掉。",
        holds=lambda: (
            F.col("trip_minutes").isNotNull()
            & (F.col("trip_minutes") >= F.lit(1.0))
            & (F.col("trip_minutes") <= F.lit(180.0))
        ),
    ),
    Rule(
        name="distance_ok",
        title_en="Distance above 0 and at most 100 miles",
        title_zh="里程大于 0 且不超过 100 英里",
        why_en=(
            "Zero miles usually means the meter did not record a real trip. "
            "The 100-mile cap keeps one wild value from dominating."
        ),
        why_zh="0 英里通常表示计价器没有记下一次真实行程。100 英里的上限用来挡住个别离谱的大数。",
        holds=lambda: (
            F.col("trip_distance").isNotNull()
            & (F.col("trip_distance") > F.lit(0.0))
            & (F.col("trip_distance") <= F.lit(100.0))
        ),
    ),
    Rule(
        name="money_ok",
        title_en="Fares are not negative, fare at most $500",
        title_zh="金额不是负数，车费不超过 500 美元",
        why_en=(
            "Negative fares and totals are adjustments, not trips we want in an "
            "average. Tips also have to be zero or positive. The fare cap is $500."
        ),
        why_zh="负数车费和总额是调整记录，不适合放进平均值。小费也必须是 0 或正数。车费上限是 500 美元。",
        holds=lambda: (
            F.col("fare_amount").isNotNull()
            & (F.col("fare_amount") >= F.lit(0.0))
            & (F.col("fare_amount") <= F.lit(500.0))
            & F.col("total_amount").isNotNull()
            & (F.col("total_amount") >= F.lit(0.0))
            & F.col("tip_amount").isNotNull()
            & (F.col("tip_amount") >= F.lit(0.0))
        ),
    ),
    Rule(
        name="passengers_ok",
        title_en="Passenger count is blank, or 1 to 6",
        title_zh="乘客数为空，或在 1 到 6 之间",
        why_en=(
            "Blank can mean the vendor did not report a count. That is different "
            "from zero. Zero is not a plausible count here, and more than 6 is "
            "outside a normal yellow taxi."
        ),
        why_zh=(
            "空值可能只是厂商没填人数，它和 0 不是一回事。0 在这里不像一次真实载客，"
            "大于 6 也超出了普通黄色出租车的座位数。"
        ),
        holds=lambda: F.col("passenger_count").isNull()
        | (
            (F.col("passenger_count") >= F.lit(1))
            & (F.col("passenger_count") <= F.lit(6))
        ),
    ),
    Rule(
        name="locations_ok",
        title_en="Zone IDs are from 1 to 263",
        title_zh="上下车区域编号在 1 到 263",
        why_en=(
            "In the zone lookup, 264 means Unknown and 265 means outside the "
            "mapped zones. We drop those so borough names stay meaningful. "
            "Newark Airport is ID 1, and it stays."
        ),
        why_zh=(
            "在区域表里，264 是 Unknown（未知），265 是地图外。去掉它们，区名才有意义。"
            "纽瓦克机场是 1 号，会保留。"
        ),
        holds=lambda: (
            F.col("PULocationID").isNotNull()
            & F.col("DOLocationID").isNotNull()
            & F.col("PULocationID").between(1, 263)
            & F.col("DOLocationID").between(1, 263)
        ),
    ),
)


def with_rule_flags(df: DataFrame) -> DataFrame:
    """Add trip_minutes, pickup_date, and one true/false column per rule."""
    out = df.withColumn("trip_minutes", trip_minutes())
    out = out.withColumn("pickup_date", F.to_date("tpep_pickup_datetime"))
    for rule in RULES:
        out = out.withColumn(rule.name, F.coalesce(rule.holds(), F.lit(False)))
    return out


def prepare_trips(df: DataFrame) -> DataFrame:
    """Keep rows that pass every rule, and add columns the later lessons use."""
    flagged = with_rule_flags(df)
    keep = F.lit(True)
    for rule in RULES:
        keep = keep & F.col(rule.name)
    return (
        flagged.filter(keep)
        .withColumn("pickup_hour", F.hour("tpep_pickup_datetime"))
        .drop(*[rule.name for rule in RULES])
    )


def attach_zones(trips: DataFrame, zones: DataFrame) -> DataFrame:
    """Add pickup and dropoff names with two left joins.

    A left join keeps every trip. If an ID is missing from the lookup, the
    name columns are blank. The zone table is small (265 rows), so it is
    broadcast: Spark sends that small table out instead of shuffling the trips.
    """
    pickup = zones.select(
        F.col("LocationID").alias("PULocationID"),
        F.col("Borough").alias("pickup_borough"),
        F.col("Zone").alias("pickup_zone"),
        F.col("service_zone").alias("pickup_service_zone"),
    )
    dropoff = zones.select(
        F.col("LocationID").alias("DOLocationID"),
        F.col("Borough").alias("dropoff_borough"),
        F.col("Zone").alias("dropoff_zone"),
        F.col("service_zone").alias("dropoff_service_zone"),
    )
    return trips.join(F.broadcast(pickup), "PULocationID", "left").join(
        F.broadcast(dropoff), "DOLocationID", "left"
    )
