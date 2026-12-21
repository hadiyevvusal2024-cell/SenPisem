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

cache = {}

DEFAULT_TTL = 300

def set_cache(key, value, ttl=DEFAULT_TTL):
    cache[key] = {
        "value": value,
        "expires_at": time.time() + ttl
    }

def get_cache(key):
    item = cache.get(key)

    if item is None:
        return None

    if time.time() > item["expires_at"]:
        del cache[key]
        return None

    return item["value"]

def clear_cache():
    cache.clear()