import streamlit as st
import duckdb
from pathlib import Path

st.set_page_config(page_title="NYC Taxi Analytics", layout="wide")
st.title("🚕 NYC Taxi Analytics — January 2024")

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data/curated/gold/daily_summary.parquet"
if not GOLD.exists():
    st.error("Missing data: data/curated/gold/daily_summary.parquet")
    st.info("Run the pipeline first: python run_pipeline.py")
    st.stop()
con = duckdb.connect()

# ── Business Q1: Trip volume theo thời gian (time series bắt buộc) ──
st.subheader("📈 Daily Trip Volume")
df_ts = con.execute(f"""
    SELECT trip_date, SUM(total_trips) AS trips
    FROM read_parquet('{GOLD.as_posix()}')
    GROUP BY trip_date
    ORDER BY trip_date
""").df()
st.line_chart(df_ts.set_index("trip_date"))

# ── Business Q2: Top zones — drill-down theo borough ──
st.subheader("📍 Top Pickup Zones")
boroughs = ["All"] + con.execute(f"""
    SELECT DISTINCT pickup_borough
    FROM read_parquet('{GOLD.as_posix()}')
    WHERE pickup_borough IS NOT NULL
    ORDER BY 1
""").df()["pickup_borough"].tolist()

selected = st.selectbox("Filter by Borough", boroughs)

query = f"""
    SELECT pickup_zone, SUM(total_trips) AS trips
    FROM read_parquet('{GOLD.as_posix()}')
"""
if selected != "All":
    query += f" WHERE pickup_borough = '{selected}'"
query += " GROUP BY pickup_zone ORDER BY trips DESC LIMIT 10"

st.bar_chart(con.execute(query).df().set_index("pickup_zone"))

# ── Business Q3: Revenue & fare summary ──
st.subheader("💰 Revenue by Zone")
st.dataframe(
    con.execute(f"""
        SELECT
            pickup_zone,
            pickup_borough,
            SUM(total_trips)    AS total_trips,
            SUM(total_revenue)  AS total_revenue,
            AVG(avg_fare)       AS avg_fare,
            AVG(avg_tip)        AS avg_tip
        FROM read_parquet('{GOLD.as_posix()}')
        GROUP BY pickup_zone, pickup_borough
        ORDER BY total_revenue DESC
        LIMIT 20
    """).df(),
    use_container_width=True,
)
