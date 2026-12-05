"""Folders and files the lessons read."""

from __future__ import annotations

import os
from pathlib import Path


def repo_root() -> Path:
    """Return the repository root (the folder that contains src/ and data/)."""
    return Path(__file__).resolve().parents[2]


def sample_trips_path() -> Path:
    override = os.environ.get("TLC_TRIPS_PATH")
    if override:
        return Path(override)
    return repo_root() / "data" / "samples" / "yellow_tripdata_2024-01_sample.parquet"


def zone_lookup_path() -> Path:
    override = os.environ.get("TLC_ZONES_PATH")
    if override:
        return Path(override)
    return repo_root() / "data" / "samples" / "taxi_zone_lookup.csv"


def cache_dir() -> Path:
    return repo_root() / "data" / "cache"


def output_dir() -> Path:
    path = repo_root() / "data" / "output"
    path.mkdir(parents=True, exist_ok=True)
    return path
