import duckdb
import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)


def run_aggregate(
    enriched_path: str = "data/curated/silver/trips_enriched.parquet",
    output_path: str = "data/curated/gold/daily_summary.parquet",
):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    start = time.time()

    con.execute(f"""
        COPY (
            SELECT
                DATE_TRUNC('day', tpep_pickup_datetime)   AS trip_date,
                pickup_borough,
                pickup_zone,
                COUNT(*)                                  AS total_trips,
                ROUND(AVG(fare_amount), 2)                AS avg_fare,
                ROUND(AVG(trip_distance), 2)              AS avg_distance,
                ROUND(SUM(total_amount), 2)               AS total_revenue,
                ROUND(AVG(tip_amount), 2)                 AS avg_tip,
                -- Windowed: 7-day rolling avg trips per zone
                ROUND(AVG(COUNT(*)) OVER (
                    PARTITION BY pickup_zone
                    ORDER BY DATE_TRUNC('day', tpep_pickup_datetime)
                    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
                ), 2)                                     AS rolling_7d_trips
            FROM read_parquet('{enriched_path}')
            GROUP BY 1, 2, 3
        ) TO '{output_path}' (FORMAT PARQUET)
    """)

    count = con.execute(f"SELECT COUNT(*) FROM read_parquet('{output_path}')").fetchone()[0]
    latest = con.execute(f"SELECT MAX(trip_date) FROM read_parquet('{output_path}')").fetchone()[0]
    duration = round(time.time() - start, 2)

    logger.info(
        f'{{"job":"aggregate","duration_sec":{duration},"records_output":{count},"latest_date":"{latest}"}}'
    )


if __name__ == "__main__":
    logging.basicConfig(
        format='{"time":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
        level=logging.INFO,
    )
    run_aggregate()
