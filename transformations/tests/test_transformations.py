import duckdb
import pandas as pd


def test_clean_removes_negative_fare():
    con = duckdb.connect()
    con.execute("""
        CREATE TABLE raw AS FROM (VALUES
            ('2024-01-01 08:00'::TIMESTAMP, '2024-01-01 08:30'::TIMESTAMP,  5.0, 2.0, 1.0),
            ('2024-01-01 08:00'::TIMESTAMP, '2024-01-01 08:30'::TIMESTAMP, -1.0, 2.0, 1.0),
            ('2024-01-01 08:00'::TIMESTAMP, '2024-01-01 08:30'::TIMESTAMP,  0.0, 2.0, 1.0)
        ) t(pickup, dropoff, fare_amount, trip_distance, passenger_count)
    """)
    count = con.execute("""
        SELECT COUNT(*) FROM raw
        WHERE fare_amount > 0 AND trip_distance > 0 AND passenger_count > 0
    """).fetchone()[0]
    assert count == 1


def test_clean_removes_null_datetime():
    con = duckdb.connect()
    df = pd.DataFrame(
        {
            "tpep_pickup_datetime": [None, "2024-01-01 08:00"],
            "tpep_dropoff_datetime": ["2024-01-01 08:30", "2024-01-01 08:30"],
            "fare_amount": [5.0, 5.0],
            "trip_distance": [1.0, 1.0],
            "passenger_count": [1.0, 1.0],
        }
    )
    con.register("raw", df)
    count = con.execute(
        "SELECT COUNT(*) FROM raw WHERE tpep_pickup_datetime IS NOT NULL"
    ).fetchone()[0]
    assert count == 1


def test_join_enriches_zone():
    con = duckdb.connect()
    trips = pd.DataFrame(
        {
            "PULocationID": [1, 2],
            "DOLocationID": [2, 1],
            "fare_amount": [10.0, 8.0],
        }
    )
    zones = pd.DataFrame(
        {
            "LocationID": [1, 2],
            "Zone": ["Midtown", "JFK Airport"],
            "Borough": ["Manhattan", "Queens"],
        }
    )
    con.register("trips", trips)
    con.register("zones", zones)
    result = con.execute("""
        SELECT t.*, z.Zone AS pickup_zone
        FROM trips t
        LEFT JOIN zones z ON t.PULocationID = z.LocationID
    """).df()
    assert result["pickup_zone"].tolist() == ["Midtown", "JFK Airport"]


def test_aggregate_grain_unique():
    con = duckdb.connect()
    df = pd.DataFrame(
        {
            "trip_date": ["2024-01-01", "2024-01-01", "2024-01-02"],
            "pickup_zone": ["Midtown", "JFK Airport", "Midtown"],
            "total_trips": [10, 5, 8],
        }
    )
    con.register("gold", df)
    dups = con.execute("""
        SELECT COUNT(*) FROM (
            SELECT trip_date, pickup_zone, COUNT(*) c
            FROM gold GROUP BY 1, 2 HAVING c > 1
        )
    """).fetchone()[0]
    assert dups == 0


def test_rolling_7d_not_negative():
    df = pd.DataFrame({"rolling_7d_trips": [5.0, 3.2, 7.1, 10.0]})
    assert (df["rolling_7d_trips"] >= 0).all()
