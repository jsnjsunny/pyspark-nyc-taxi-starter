"""Where the public files come from, and how the practice subset is chosen.

The numbers below were recorded on 2026-12-05 by downloading the files linked
from the TLC trip-record page and hashing the bytes.
"""

from __future__ import annotations

YELLOW_TRIP_PAGE = "https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page"
YELLOW_DICTIONARY_PDF = (
    "https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf"
)
NYC_TERMS_OF_USE = "https://www.nyc.gov/home/terms-of-use.page"
AWS_OPEN_DATA_REGISTRY = "https://registry.opendata.aws/nyc-tlc-trip-records-pds/"

# The TLC page links here. In the page HTML the href has a trailing space;
# the file URL itself does not.
YELLOW_2024_01_URL = (
    "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"
)
YELLOW_2024_01_SHA256 = (
    "c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510"
)
YELLOW_2024_01_BYTES = 49_961_641
SOURCE_ROWS = 2_964_624

ZONE_LOOKUP_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"
ZONE_LOOKUP_SHA256 = (
    "1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed"
)
ZONE_LOOKUP_BYTES = 12_331

# Practice subset: keep a row when this fingerprint modulo 247 is 0.
# xxhash64 is Spark's hash. Casting each column to string makes the input explicit.
# Built with PySpark 4.3.0. Another Spark version could cast timestamps differently.
HASH_COLUMNS = (
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "PULocationID",
    "DOLocationID",
    "fare_amount",
    "trip_distance",
    "total_amount",
    "VendorID",
)
SAMPLE_MODULUS = 247
SAMPLE_ROWS = 11_965

# Borough values we always want on a chart, even when the count is zero.
# "EWR" is Newark Airport. TLC stores it in the Borough column.
CITY_BOROUGHS = (
    "Bronx",
    "Brooklyn",
    "EWR",
    "Manhattan",
    "Queens",
    "Staten Island",
)
