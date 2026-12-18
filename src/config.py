import os
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/v1/readings")
MAX_TRIES = int(os.getenv("MAX_TRIES", 6))
BASE_DELAY = float(os.getenv("BASE_DELAY", 1))
TIMEOUT = 10
PER_PAGE = 20

DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
DB_PATH = DATA_DIR / "gold.db"
LOG_FILE = Path(os.getenv("LOG_FILE", ROOT / "logs" / "pipeline.log"))

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"


def setup_logging():
    """Fayla yazan handler əlavə edir (Airflow daxilində də işləyir)."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    formatter = logging.Formatter(LOG_FORMAT)

    has_file = any(isinstance(h, logging.FileHandler) for h in root.handlers)
    if not has_file:
        fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
        fh.setFormatter(formatter)
        root.addHandler(fh)

    has_console = any(type(h) is logging.StreamHandler for h in root.handlers)
    if not has_console and not any(
        not isinstance(h, logging.FileHandler) for h in root.handlers
    ):
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        root.addHandler(ch)