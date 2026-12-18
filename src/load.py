import logging
import sqlite3
from datetime import datetime

from config import DB_PATH

log = logging.getLogger("w4.load")

DDL = """
CREATE TABLE IF NOT EXISTS gold_daily (
    sensor TEXT NOT NULL,
    day TEXT NOT NULL,
    avg_temp REAL,
    max_pm25 REAL,
    hours_pm25_gt35 INTEGER,
    loaded_at TEXT,
    PRIMARY KEY (sensor, day)
)
"""

UPSERT = """
INSERT INTO gold_daily
    (sensor, day, avg_temp, max_pm25, hours_pm25_gt35, loaded_at)
VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT (sensor, day) DO UPDATE SET
    avg_temp = excluded.avg_temp,
    max_pm25 = excluded.max_pm25,
    hours_pm25_gt35 = excluded.hours_pm25_gt35,
    loaded_at = excluded.loaded_at
"""


def load(gold):
    now = datetime.now().isoformat(timespec="seconds")
    rows = [
        (r.sensor, r.day, float(r.avg_temp), float(r.max_pm25),
         int(r.hours_pm25_gt35), now)
        for r in gold.itertuples()
    ]
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH, timeout=30) as con:
        con.execute(DDL)
        con.executemany(UPSERT, rows)
        total = con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0]
    log.info("LOAD upserted=%d table_count=%d", len(rows), total)