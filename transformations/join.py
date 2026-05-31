import duckdb
import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)


def run_join(
    trips_path: str = "data/curated/silver/trips_clean.parquet",
    zones_path: str = "data/raw/taxi_zone_lookup.csv",
    output_path: str = "data/curated/silver/trips_enriched.parquet",
):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    start = time.time()

    con.execute(f"""
        COPY (
            SELECT
                t.*,
                pu.Zone    AS pickup_zone,
                pu.Borough AS pickup_borough,
                dr.Zone    AS dropoff_zone,
                dr.Borough AS dropoff_borough
            FROM read_parquet('{trips_path}') t
            LEFT JOIN read_csv_auto('{zones_path}') pu
                ON t.PULocationID = pu.LocationID
            LEFT JOIN read_csv_auto('{zones_path}') dr
                ON t.DOLocationID = dr.LocationID
        ) TO '{output_path}' (FORMAT PARQUET)
    """)

    count = con.execute(f"SELECT COUNT(*) FROM read_parquet('{output_path}')").fetchone()[0]
    logger.info(
        f'{{"job":"join","duration_sec":{round(time.time()-start,2)},"records_output":{count}}}'
    )


if __name__ == "__main__":
    logging.basicConfig(
        format='{"time":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
        level=logging.INFO,
    )
    run_join()
