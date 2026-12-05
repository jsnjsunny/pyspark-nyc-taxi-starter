"""Download the public TLC files into data/cache.

The lessons do not need this. They use the small sample already in data/samples.
Run it when you want the full January 2024 yellow-taxi file locally.

Examples:
    python scripts/download_data.py
    python scripts/download_data.py --write-sample
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tlc_practice.datasets import (  # noqa: E402
    cache_full_trips,
    cache_zone_lookup,
    copy_zone_lookup_into_samples,
    write_manifest,
    write_practice_sample,
)
from tlc_practice.session import build_session  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write-sample",
        action="store_true",
        help="Rebuild data/samples/yellow_tripdata_2024-01_sample.parquet from the full file.",
    )
    args = parser.parse_args()

    cache_full_trips()
    zones = cache_zone_lookup()
    copy_zone_lookup_into_samples(zones)
    if args.write_sample:
        spark = build_session("rebuild-sample")
        try:
            write_practice_sample(spark)
            write_manifest()
        finally:
            spark.stop()
        print("Sample rebuilt. If you commit it, include SAMPLE_MANIFEST.json.")
        print("样本已重建。如果要提交，请连同 SAMPLE_MANIFEST.json 一起提交。")
    else:
        print("Full file and zone lookup are in data/cache/.")
        print("完整文件和区域表已在 data/cache/。课程默认仍使用 data/samples/ 里的小样本。")


if __name__ == "__main__":
    main()
