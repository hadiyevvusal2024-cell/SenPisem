import requests
import time
import json
from pathlib import Path
from urllib.parse import urlparse, urlencode

from . import cache


CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    CONFIG = json.load(file)

HTTP_CONFIG = CONFIG["http"]

TIMEOUT = (
    HTTP_CONFIG["connect_timeout"],
    HTTP_CONFIG["read_timeout"]
)

MAX_RETRIES = HTTP_CONFIG["max_retries"]
BASE_RETRY_DELAY = HTTP_CONFIG["base_retry_delay"]
DELAY_SECONDS = HTTP_CONFIG["delay_seconds"]
MAX_RETRY_AFTER = HTTP_CONFIG["max_retry_after"]


class FetchError(Exception):
    pass


session = requests.Session()
session.headers.update({
    "User-Agent": CONFIG["user_agent"],
    "Accept": "text/html,application/json"
})


def fetch(url, method="GET", params=None, json=None, headers=None, use_cache=True):
    method = method.upper()

    cache_url = url

    if params and method == "GET":
        cache_url = f"{url}?{urlencode(params)}"

    if urlparse(url).path.rstrip("/") != "/robots.txt":
        from .robots import is_allowed

        if not is_allowed(url, CONFIG["user_agent"]):
            raise FetchError(f"robots.txt bu URL-ə icazə vermir: {url}")

    if use_cache and method == "GET":
        cached_response = cache.get(cache_url)

        if cached_response is not None:
            return cached_response

    for attempt in range(MAX_RETRIES + 1):
        try:
            time.sleep(DELAY_SECONDS)

            response = session.request(
                method=method,
                url=url,
                params=params,
                json=json,
                headers=headers,
                timeout=TIMEOUT
            )

            response.raise_for_status()

            if use_cache and method == "GET":
                cache.set(cache_url, response)

            return response

        except requests.HTTPError as error:
            if response.status_code not in (429, 500, 502, 503, 504):
                raise FetchError(
                    f"HTTP xətası: {response.status_code}"
                ) from error

            if attempt == MAX_RETRIES:
                raise FetchError(
                    f"HTTP sorğusu {MAX_RETRIES} cəhddən sonra uğursuz oldu."
                ) from error

            retry_after = response.headers.get("Retry-After")

            if response.status_code == 429 and retry_after:
                try:
                    wait_time = min(
                        float(retry_after),
                        MAX_RETRY_AFTER
                    )
                except ValueError:
                    wait_time = BASE_RETRY_DELAY * (2 ** attempt)
            else:
                wait_time = BASE_RETRY_DELAY * (2 ** attempt)

            time.sleep(wait_time)

        except (requests.ConnectionError, requests.Timeout) as error:
            if attempt == MAX_RETRIES:
                raise FetchError(
                    f"Bağlantı xətası: {error}"
                ) from error

            time.sleep(BASE_RETRY_DELAY * (2 ** attempt))

        except requests.RequestException as error:
            raise FetchError(
                f"Sorğu xətası: {error}"
            ) from error