import logging
import time

import steamspypi

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3
RETRY_DELAY_IN_SECONDS = 5


def download_with_retries(data_request):
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return steamspypi.download(data_request)
        except Exception:
            if attempt == MAX_ATTEMPTS:
                raise
            delay = RETRY_DELAY_IN_SECONDS * attempt
            logger.warning(
                "SteamSpy request failed (attempt %d/%d). Retrying in %d s.",
                attempt,
                MAX_ATTEMPTS,
                delay,
            )
            time.sleep(delay)


def download_top100(request="top100in2weeks"):
    return download_with_retries({"request": request})


def download_appdetails(appid):
    return download_with_retries({"request": "appdetails", "appid": appid})


def download_genre(genre):
    return download_with_retries({"request": "genre", "genre": genre})


def download_tag(tag):
    return download_with_retries({"request": "tag", "tag": tag})
