import sqlite3

from config import DB_PATH

with sqlite3.connect(DB_PATH) as con:
    n = con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0]
    print("COUNT(*) =", n)
    for row in con.execute("SELECT sensor, day, loaded_at FROM gold_daily ORDER BY sensor"):
        print(row)