
import json
from pathlib import Path
from urllib.parse import quote

from .http_client import fetch


CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    config = json.load(file)

BASE_URL = config["sources"]["api_base_url"].rstrip("/")
PAGE_SIZE = config["api"]["page_size"]


def fetch_products(limit=30):
    products = []
    skip = 0

    while True:
        response = fetch(
            f"{BASE_URL}/products",
            params={"limit": limit, "skip": skip}
        )

        data = response.json()
        batch = data.get("products", [])
        products.extend(batch)

        if not batch or len(products) >= data.get("total", 0):
            break

        skip += len(batch)

    return products


def search_products(keyword):
    response = fetch(
        f"{BASE_URL}/products/search",
        params={"q": keyword}
    )
    return response.json().get("products", [])


def get_categories():
    response = fetch(f"{BASE_URL}/products/category-list")
    return response.json()


def get_category(name):
    category = quote(name.strip(), safe="")
    response = fetch(f"{BASE_URL}/products/category/{category}")
    return response.json().get("products", [])
