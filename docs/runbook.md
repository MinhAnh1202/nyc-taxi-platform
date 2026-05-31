# Runbook

## Failure Mode 1: Download thất bại (403/timeout)
**Triệu chứng:** Task `ingest` fail với HTTPError  
**Recovery:** File đã tồn tại sẽ được skip tự động (idempotent).
Nếu file corrupt: `rm data/raw/trips_raw.parquet` rồi chạy lại.

## Failure Mode 2: Schema thay đổi từ TLC
**Triệu chứng:** KeyError hoặc quality check `not_null_trip_date` fail  
**Recovery:** Kiểm tra columns mới tại nyc.gov/tlc, cập nhật `clean.py`.

## Failure Mode 3: DuckDB lỗi đọc Parquet
**Triệu chứng:** `ArrowInvalid` hoặc `Invalid Input Error`  
**Recovery:** File bị corrupt. Xóa và re-ingest:
`rm data/raw/trips_raw.parquet && python ingestion/ingest.py`