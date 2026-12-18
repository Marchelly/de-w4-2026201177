import logging
import random
import time

import requests

from config import API_URL, MAX_TRIES, BASE_DELAY, TIMEOUT

log = logging.getLogger("w4.retry")

RETRYABLE = {429, 500, 502, 503, 504}


def get_with_retry(params, max_tries=MAX_TRIES, base=BASE_DELAY):
    for attempt in range(1, max_tries + 1):
        backoff = base * 2 ** (attempt - 1)  # 1, 2, 4, 8, ...
        try:
            r = requests.get(API_URL, params=params, timeout=TIMEOUT)
        except (requests.ConnectionError, requests.Timeout):
            status, wait = "ERR", backoff
        else:
            status = r.status_code
            log.info("HTTP page=%s attempt=%d status=%s",
                     params.get("page"), attempt, status)
            if status == 200:
                return r.json()
            if status not in RETRYABLE:  # 400/404/401: təkrar kömək etməz
                r.raise_for_status()
            wait = float(r.headers.get("Retry-After", backoff))

        wait += random.uniform(0, 1)  # jitter
        log.warning("RETRY page=%s attempt=%d status=%s wait=%.2f",
                    params.get("page"), attempt, status, wait)
        time.sleep(wait)

    raise RuntimeError(f"{max_tries} cəhddən sonra uğursuz: {params}")

