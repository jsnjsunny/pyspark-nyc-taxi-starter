from __future__ import annotations

import pytest
from pyspark.sql import SparkSession

from tlc_practice.session import build_session


@pytest.fixture(scope="session")
def spark() -> SparkSession:
    session = build_session("tlc-practice-tests")
    yield session
    session.stop()
