import logging
import os
import requests
from pathlib import Path
import pandas as pd
import time

logging.basicConfig(
    format='{"time":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

RAW_PATH = Path(os.getenv("RAW_PATH", "data/raw"))
RAW_PATH.mkdir(parents=True, exist_ok=True)

SOURCES = {
    "trips_raw.parquet": "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet",
    "taxi_zone_lookup.csv": "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv",
}


def download_file(name: str, url: str) -> Path:
    dest = RAW_PATH / name

    # Idempotency: skip nếu đã tồn tại
    if dest.exists():
        logger.info(f'{{"msg":"Already exists, skipping","file":"{name}"}}')
        return dest

    logger.info(f'{{"msg":"Downloading","file":"{name}","url":"{url}"}}')
    start = time.time()

    with requests.get(url, stream=True) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

    duration = round(time.time() - start, 2)
    size_mb = round(dest.stat().st_size / 1024 / 1024, 1)
    logger.info(
        f'{{"msg":"Downloaded","file":"{name}","size_mb":{size_mb},"duration_sec":{duration}}}'
    )
    return dest


def validate_trips(path: Path):
    """Failure mode 1: schema violation. Failure mode 2: duplicate records."""
    df = pd.read_parquet(path)

    # Schema check
    required = [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "fare_amount",
        "PULocationID",
        "DOLocationID",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Schema violation — missing columns: {missing}")

    # Dedup
    before = len(df)
    df = df.drop_duplicates()
    dropped = before - len(df)
    if dropped > 0:
        logger.warning(f'{{"msg":"Dropped duplicates","count":{dropped}}}')

    logger.info(f'{{"msg":"Validation passed","records":{len(df)}}}')
    return df


def run_ingestion():
    for name, url in SOURCES.items():
        download_file(name, url)
    validate_trips(RAW_PATH / "trips_raw.parquet")


if __name__ == "__main__":
    run_ingestion()
