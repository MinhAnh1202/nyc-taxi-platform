# Data Dictionary — daily_summary (Gold layer)

**Grain:** 1 row = 1 ngày × 1 pickup_zone  
**Primary key:** (trip_date, pickup_zone)

| Column | Type | Meaning | Source |
|---|---|---|---|
| trip_date | DATE | Ngày bắt đầu chuyến đi | tpep_pickup_datetime |
| pickup_borough | STRING | Quận đón khách | taxi_zone_lookup.csv |
| pickup_zone | STRING | Zone đón khách | taxi_zone_lookup.csv |
| total_trips | INT | Số chuyến trong ngày | COUNT(*) |
| avg_fare | FLOAT | Giá vé trung bình (USD) | AVG(fare_amount) |
| avg_distance | FLOAT | Quãng đường TB (miles) | AVG(trip_distance) |
| total_revenue | FLOAT | Tổng doanh thu (USD) | SUM(total_amount) |
| avg_tip | FLOAT | Tip trung bình (USD) | AVG(tip_amount) |
| rolling_7d_trips | FLOAT | Rolling 7-day avg trips per zone | Window function |