import json
import logging

import pandas as pd

from config import DATA_DIR

log = logging.getLogger("w4.transform")


def to_silver(day):
    """Bronze JSON-lardan təmiz Parquet (silver) yaradır."""
    rows = []
    for f in sorted((DATA_DIR / "bronze" / day).glob("page_*.json")):
        rows += json.loads(f.read_text(encoding="utf-8"))["items"]

    df = pd.DataFrame(rows)
    n_in = len(df)

    df["ts"] = pd.to_datetime(df["ts"])
    df["temp_c"] = df["temp_c"].astype("float64")
    df["pm25"] = df["pm25"].astype("float64")
    df = df.drop_duplicates(["sensor", "ts"])

    out = DATA_DIR / "silver" / f"date={day}" / "readings.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)  # eyni yola yazır = overwrite

    log.info("SILVER day=%s rows_in=%d rows_out=%d dropped=%d",
             day, n_in, len(df), n_in - len(df))
    return out


def to_gold(silver_path):
    """Hər (sensor, gün) üçün aqreqat."""
    df = pd.read_parquet(silver_path)
    df["day"] = df["ts"].dt.strftime("%Y-%m-%d")
    gold = (
        df.groupby(["sensor", "day"])
        .agg(
            avg_temp=("temp_c", "mean"),
            max_pm25=("pm25", "max"),
            hours_pm25_gt35=("pm25", lambda s: int((s > 35).sum())),
        )
        .round(2)
        .reset_index()
    )
    log.info("GOLD rows=%d", len(gold))
    return gold


def validate(gold):
    assert not gold.empty, "gold boşdur"
    assert gold[["sensor", "day"]].duplicated().sum() == 0, "açar dublikatı var"