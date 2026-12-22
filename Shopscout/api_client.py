
import json
from pathlib import Path
from urllib.parse import quote

from .http_client import fetch


CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    config = json.load(file)

BASE_URL = config["sources"]["api_base_url"]
PAGE_SIZE = config["api"]["page_size"]


def fetch_products():
    products = []
    skip = 0

    while True:
        response = fetch(
            f"{BASE_URL}/products",
            params={"limit": PAGE_SIZE, "skip": skip}
        )

        data = response.json()
        batch = data.get("products", [])

        products.extend(batch)

        if not batch or len(products) >= data["total"]:
            break

        skip += PAGE_SIZE

    return products


def search_products(query):
    response = fetch(
        f"{BASE_URL}/products/search",
        params={"q": query}
    )
    return response.json()


def get_categories():
    response = fetch(f"{BASE_URL}/products/category-list")
    return response.json()


def get_products_by_category(category):
    category = quote(category.strip(), safe="")

    response = fetch(
        f"{BASE_URL}/products/category/{category}"
    )
    return response.json()
def get_categories():
    response = fetch(f"{BASE_URL}/products/category-list")
    return response.json()