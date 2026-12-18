import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow.sdk import dag, task  # Airflow 3.x

# src/ qovluğunu tap: dags/ ilə eyni səviyyədədir
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))


@dag(
    dag_id="week4_2026201177",
    schedule="@daily",
    start_date=datetime(2026, 11, 1),
    catchup=False,
    default_args={"retries": 3, "retry_delay": timedelta(seconds=30)},
    tags=["week4"],
)
def week4_2026201177():
    @task
    def extract_task(ds=None) -> str:
        from config import setup_logging
        setup_logging()
        from extract import extract
        return str(extract(ds))

    @task
    def transform_task(bronze_dir: str, ds=None) -> str:
        from config import setup_logging
        setup_logging()
        from transform import to_silver
        return str(to_silver(ds))

    @task
    def load_task(silver_path: str):
        from config import setup_logging
        setup_logging()
        from transform import to_gold, validate
        from load import load
        gold = to_gold(silver_path)
        validate(gold)
        load(gold)

    load_task(transform_task(extract_task()))


week4_2026201177()