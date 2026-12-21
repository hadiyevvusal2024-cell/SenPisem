import time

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