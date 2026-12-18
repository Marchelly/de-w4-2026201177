# Week 4 Data Engineering Report

## 1. Project information

- Student ID: 2026201177
- City: Ganja
- DAG ID: week4_2026201177
- Sensors: S90-1, S90-2, S90-3, S90-4
- Processing period: 2026-11-01 to 2026-11-07

## 2. Pipeline architecture

The pipeline consists of three data layers:

- Bronze: Raw API responses stored as JSON pages.
- Silver: Transformed readings stored as partitioned Parquet files.
- Gold: Daily sensor aggregates stored in SQLite.

Apache Airflow orchestrates the extraction, transformation and loading tasks.

## 3. API and retry statistics

Statistics collected from logs/pipeline.log:

| Metric | Result |
|---|---:|
| HTTP responses logged | 202 |
| HTTP 200 responses | 152 |
| HTTP 429 responses | 13 |
| HTTP 503 responses | 37 |
| Total retry events | 51 |
| Retries after 429 | 14 |
| Retries after 503 | 37 |
| Maximum wait time | 8.29 seconds |
| Average retry wait | 2.19 seconds |
| Maximum attempt number | 4 |

The retry mechanism handles HTTP 429 and 503 responses.
The implementation includes backoff, jitter and Retry-After handling.

Note: These statistics represent the accumulated pipeline log,
not exclusively the seven-day backfill execution.

## 4. Gold layer results

- Gold table: gold_daily
- Total records: 32
- Sensors: 4
- Records for 2026-11-01 through 2026-11-07: 28
- Records for 2026-12-18: 4
- Primary key: (sensor, day)
- Loading strategy: SQLite UPSERT

Highest recorded daily maximum PM2.5:

- Sensor: S90-2
- Date: 2026-11-07
- Value: 64.3

## 5. Backfill verification

Airflow backfill was executed for:

- Start date: 2026-11-01
- End date: 2026-11-07
- Reprocess behavior: completed

All seven backfill DAG runs completed successfully.

## 6. Idempotency

The SQLite loading process uses:

ON CONFLICT (sensor, day) DO UPDATE

This updates existing records instead of inserting duplicate
records for the same sensor and date.

The database primary key is (sensor, day).

## 7. Conclusion

The data engineering pipeline successfully processes API data
through Bronze, Silver and Gold layers.

Airflow orchestration, retry handling, historical backfill
and idempotent SQLite loading have been implemented and verified.
