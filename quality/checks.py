import duckdb
import logging

logger = logging.getLogger(__name__)

def run_quality_checks(
    path: str = "data/curated/gold/daily_summary.parquet",
):
    con = duckdb.connect()
    df = con.execute(f"SELECT * FROM read_parquet('{path}')").df()

    checks = {
        "not_null_trip_date":     df["trip_date"].notna().all(),
        "not_null_pickup_zone":   df["pickup_zone"].notna().sum() / len(df) > 0.8,
        "avg_fare_positive":      (df["avg_fare"] > 0).all(),
        "unique_grain":           not df.duplicated(["trip_date", "pickup_zone"]).any(),
        "row_count_threshold":    len(df) > 100,
    }

    failed = [k for k, v in checks.items() if not v]

    for name, passed in checks.items():
        logger.info(f'{{"check":"{name}","passed":{str(passed).lower()}}}')

    if failed:
        raise ValueError(f"Quality checks FAILED: {failed}")

    logger.info('{"msg":"All quality checks passed"}')

if __name__ == "__main__":
    logging.basicConfig(
        format='{"time":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
        level=logging.INFO,
    )
    run_quality_checks()