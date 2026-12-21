import time
import json
import hashlib
import base64
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config.json"
CACHE_DIR = BASE_DIR / "cache"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    CONFIG = json.load(file)

TTL_SECONDS = CONFIG["cache"]["ttl_minutes"] * 60

CACHE_DIR.mkdir(exist_ok=True)


def _get_cache_path(url):
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return CACHE_DIR / f"{key}.json"


def get(url):
    cache_path = _get_cache_path(url)

    if not cache_path.exists():
        return None

    try:
        with open(cache_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if time.time() > data["expires_at"]:
            cache_path.unlink()
            return None

        response = requests.Response()
        response.status_code = data["status_code"]
        response.headers = data["headers"]
        response.url = data["url"]
        response.encoding = data["encoding"]
        response.reason = data["reason"]
        response._content = base64.b64decode(data["content"])

        return response

    except (OSError, ValueError, KeyError):
        cache_path.unlink(missing_ok=True)
        return None
def set(url, response):
    cache_path = _get_cache_path(url)

    data = {
        "expires_at": time.time() + TTL_SECONDS,
        "status_code": response.status_code,
        "headers": dict(response.headers),
        "url": response.url,
        "encoding": response.encoding,
        "reason": response.reason,
        "content": base64.b64encode(response.content).decode("ascii")
    }

    temporary_path = cache_path.with_suffix(".tmp")

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(data, file)

    temporary_path.replace(cache_path)