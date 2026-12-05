from __future__ import annotations

import json

from tlc_practice import catalog
from tlc_practice.datasets import file_sha256
from tlc_practice.paths import repo_root, sample_trips_path, zone_lookup_path


def test_recorded_hashes_match_the_documented_lengths():
    assert len(catalog.YELLOW_2024_01_SHA256) == 64
    assert len(catalog.ZONE_LOOKUP_SHA256) == 64
    assert catalog.SAMPLE_MODULUS == 247
    assert catalog.SAMPLE_ROWS == 11965
    assert catalog.SOURCE_ROWS == 2964624


def test_committed_files_match_the_manifest():
    manifest = json.loads(
        (repo_root() / "data" / "samples" / "SAMPLE_MANIFEST.json").read_text(encoding="utf-8")
    )
    sample = sample_trips_path()
    zones = zone_lookup_path()
    assert sample.exists()
    assert zones.exists()
    assert file_sha256(sample) == manifest["sample_sha256"]
    assert file_sha256(zones) == manifest["zone_lookup_sha256"]
    assert file_sha256(zones) == catalog.ZONE_LOOKUP_SHA256
    assert manifest["sample_rows"] == catalog.SAMPLE_ROWS
    assert manifest["sample_modulus"] == catalog.SAMPLE_MODULUS
