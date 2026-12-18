import os
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

API_URL = os.getenv("API_URL", "http://localhost:8000/v1/readings")
MAX_TRIES = int(os.getenv("MAX_TRIES", 6))
BASE_DELAY = float(os.getenv("BASE_DELAY", 1))
TIMEOUT = 10
PER_PAGE = 20

DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
DB_PATH = DATA_DIR / "gold.db"
LOG_FILE = Path(os.getenv("LOG_FILE", ROOT / "logs" / "pipeline.log"))


def setup_logging():
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger()
    if root.handlers:  # təkrar əlavə olunmasın
        return
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )

    API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/v1/readings")

    API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/v1/readings")