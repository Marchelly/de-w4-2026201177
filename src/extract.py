import json
import logging

from config import DATA_DIR, PER_PAGE
from retry import get_with_retry

log = logging.getLogger("w4.extract")


def fetch_pages(day):
    """Səhifələri bir-bir çəkir, bronze-a yazır, sətirləri generatorla qaytarır."""
    out_dir = DATA_DIR / "bronze" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    page = 1
    while True:
        body = get_with_retry({"date": day, "page": page, "per_page": PER_PAGE})
        if not body["items"]:  # cavab lüğətdir, siyahı yox
            break
        (out_dir / f"page_{page}.json").write_text(
            json.dumps(body, ensure_ascii=False), encoding="utf-8"
        )
        yield from body["items"]
        page += 1


def extract(day):
    n = sum(1 for _ in fetch_pages(day))
    log.info("EXTRACT day=%s rows=%d", day, n)
    return DATA_DIR / "bronze" / day

