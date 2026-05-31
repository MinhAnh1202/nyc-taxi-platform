import duckdb
import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)


def run_clean(
    raw_path: str = "data/raw/trips_raw.parquet",
    output_path: str = "data/curated/silver/trips_clean.parquet",
):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    start = time.time()

    con.execute(f"""
        COPY (
            SELECT
                VendorID,
                tpep_pickup_datetime,
                tpep_dropoff_datetime,
                passenger_count,
                trip_distance,
                PULocationID,
                DOLocationID,
                payment_type,
                fare_amount,
                tip_amount,
                tolls_amount,
                total_amount,
                congestion_surcharge,
                airport_fee
            FROM read_parquet('{raw_path}')
            WHERE fare_amount > 0
              AND trip_distance > 0
              AND passenger_count > 0
              AND tpep_pickup_datetime IS NOT NULL
              AND tpep_dropoff_datetime IS NOT NULL
              AND tpep_dropoff_datetime > tpep_pickup_datetime
              AND PULocationID IS NOT NULL
              AND DOLocationID IS NOT NULL
        ) TO '{output_path}' (FORMAT PARQUET)
    """)

    count = con.execute(f"SELECT COUNT(*) FROM read_parquet('{output_path}')").fetchone()[0]
    duration = round(time.time() - start, 2)
    logger.info(f'{{"job":"clean","duration_sec":{duration},"records_output":{count}}}')


if __name__ == "__main__":
    logging.basicConfig(
        format='{"time":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
        level=logging.INFO,
    )
    run_clean()
