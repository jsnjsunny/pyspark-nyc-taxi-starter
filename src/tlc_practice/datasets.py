"""Download the public TLC files, and read the practice sample."""

from __future__ import annotations

import hashlib
import json
import shutil
import urllib.request
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from tlc_practice import catalog
from tlc_practice.paths import cache_dir, sample_trips_path, zone_lookup_path

USER_AGENT = "tlc-spark-practice/0.1 (educational; local cache)"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(url: str, dest: Path, expected_sha256: str) -> Path:
    """Download one file into the cache, unless the same bytes are already there.

    If the hash does not match, the partial file is deleted and an error is raised.
    That usually means the publisher replaced the file. Do not ignore it.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and file_sha256(dest) == expected_sha256:
        print(f"Already cached, hash matches: {dest}")
        return dest

    temporary = dest.with_suffix(dest.suffix + ".partial")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    print(f"Downloading {url}")
    try:
        with urllib.request.urlopen(request, timeout=180) as response, temporary.open("wb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
    except Exception:
        if temporary.exists():
            temporary.unlink()
        raise

    actual = file_sha256(temporary)
    if actual != expected_sha256:
        temporary.unlink()
        raise RuntimeError(
            "Downloaded file hash does not match the hash recorded in this project.\n"
            f"Expected {expected_sha256}\n"
            f"Got      {actual}\n"
            "The TLC file may have been replaced. Read docs/DATASETS.md before continuing.\n"
            "下载文件的校验值和本项目记录的不一致。TLC 可能更换了文件。请先看 docs/DATASETS.md。"
        )
    temporary.replace(dest)
    print(f"Saved {dest}")
    return dest


def hash_key() -> F.Column:
    """Fingerprint used to pick the practice subset. See catalog.HASH_COLUMNS."""
    return F.xxhash64(*[F.col(name).cast("string") for name in catalog.HASH_COLUMNS])


def practice_subset(full_trips: DataFrame) -> DataFrame:
    """Rows whose fingerprint modulo 247 is 0. A fixed subset, not a survey sample."""
    return full_trips.filter(F.pmod(hash_key(), F.lit(catalog.SAMPLE_MODULUS)) == 0)


def read_trips(spark: SparkSession, path: Path | None = None) -> DataFrame:
    path = Path(path) if path else sample_trips_path()
    if not path.exists():
        raise FileNotFoundError(
            f"Trip file not found: {path}\n"
            "The practice sample should already be in data/samples/. "
            "From the project folder, run: python scripts/smoke_check.py\n"
            f"找不到行程文件：{path}\n"
            "练习样本应该已经在 data/samples/ 里。请在项目文件夹运行 python scripts/smoke_check.py。"
        )
    return spark.read.parquet(str(path))


def read_zones(spark: SparkSession, path: Path | None = None) -> DataFrame:
    path = Path(path) if path else zone_lookup_path()
    if not path.exists():
        raise FileNotFoundError(
            f"Zone lookup not found: {path}\n找不到区域对照表：{path}"
        )
    return spark.read.option("header", True).option("inferSchema", True).csv(str(path))


def cache_full_trips() -> Path:
    return download_file(
        catalog.YELLOW_2024_01_URL,
        cache_dir() / "yellow_tripdata_2024-01.parquet",
        catalog.YELLOW_2024_01_SHA256,
    )


def cache_zone_lookup() -> Path:
    return download_file(
        catalog.ZONE_LOOKUP_URL,
        cache_dir() / "taxi_zone_lookup.csv",
        catalog.ZONE_LOOKUP_SHA256,
    )


def copy_zone_lookup_into_samples(source: Path | None = None) -> Path:
    source = source or cache_zone_lookup()
    destination = zone_lookup_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists() or file_sha256(destination) != file_sha256(source):
        shutil.copyfile(source, destination)
        print(f"Copied zone lookup to {destination}")
    return destination


def write_practice_sample(spark: SparkSession, full_path: Path | None = None) -> Path:
    """Rebuild data/samples from the cached full month. This rewrites the parquet file."""
    full_path = full_path or cache_full_trips()
    full = spark.read.parquet(str(full_path))
    subset = practice_subset(full)
    row_count = subset.count()
    if row_count != catalog.SAMPLE_ROWS:
        raise RuntimeError(
            f"Subset has {row_count} rows, expected {catalog.SAMPLE_ROWS}. "
            "The source file or the Spark cast of timestamps may have changed. "
            "The committed sample was not overwritten."
        )

    destination = sample_trips_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = destination.parent / "_sample_build"
    if staging.exists():
        shutil.rmtree(staging)
    subset.coalesce(1).write.mode("overwrite").parquet(str(staging))
    part = next(staging.glob("part-*.parquet"))
    part.replace(destination)
    shutil.rmtree(staging)
    print(f"Wrote {destination} ({row_count} rows)")
    return destination


def write_manifest() -> Path:
    sample = sample_trips_path()
    zones = zone_lookup_path()
    manifest = {
        "built_on": "2026-12-05",
        "pyspark_version_used_to_write": "4.3.0",
        "source_url": catalog.YELLOW_2024_01_URL,
        "source_page": catalog.YELLOW_TRIP_PAGE,
        "source_bytes": catalog.YELLOW_2024_01_BYTES,
        "source_sha256": catalog.YELLOW_2024_01_SHA256,
        "source_rows": catalog.SOURCE_ROWS,
        "sample_file": "data/samples/yellow_tripdata_2024-01_sample.parquet",
        "sample_rows": catalog.SAMPLE_ROWS,
        "sample_bytes": sample.stat().st_size,
        "sample_sha256": file_sha256(sample),
        "sample_modulus": catalog.SAMPLE_MODULUS,
        "hash_columns": list(catalog.HASH_COLUMNS),
        "method_en": (
            "Keep a row from yellow_tripdata_2024-01.parquet when "
            "pmod(xxhash64(string casts of hash_columns), 247) = 0. "
            "This is a fixed subset for practice, not a statistical sample design."
        ),
        "method_zh": (
            "从 yellow_tripdata_2024-01.parquet 中保留指纹除以 247 余数为 0 的行。"
            "指纹是 xxhash64，输入是 hash_columns 里各列转成的字符串。"
            "这是固定的练习子集，不是为统计推断设计的抽样。"
        ),
        "zone_lookup_file": "data/samples/taxi_zone_lookup.csv",
        "zone_lookup_url": catalog.ZONE_LOOKUP_URL,
        "zone_lookup_bytes": zones.stat().st_size,
        "zone_lookup_sha256": file_sha256(zones),
        "zone_lookup_note": "Verbatim copy of the TLC taxi zone lookup table.",
    }
    path = sample.parent / "SAMPLE_MANIFEST.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {path}")
    return path
