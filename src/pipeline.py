import logging
import sys

from config import setup_logging
from extract import extract
from transform import to_silver, to_gold, validate
from load import load

log = logging.getLogger("w4.pipeline")


def run(day):
    log.info("PIPELINE START day=%s", day)
    extract(day)
    gold = to_gold(to_silver(day))
    validate(gold)
    load(gold)
    log.info("PIPELINE OK day=%s", day)


if __name__ == "__main__":
    setup_logging()
    run(sys.argv[1])