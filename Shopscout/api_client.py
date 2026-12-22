
from urllib.parse import urljoin
import requests 
import json
from pathlib import Path

BASE_URL = "https://dummyjson.com"
PRODUCTS_ENDPOINT = "/products"
SEARCH_ENDPOINT = "/products/search"
CATEGORY_ENDPOINT = "/products/category"
CATEGORY_LIST_ENDPOINT = "/products/category-list"

def search_products(query):
    if not isinstance(query, str):
        raise ValueError("Query must be a string")
    if not query.strip():
        raise ValueError("Query cannot be empty")
    response = requests.get(BASE_URL + SEARCH_ENDPOINT, params={"q": query.strip()}, timeout=10)
    if response.status_code != 200:
        raise RuntimeError(f"API error: {response.status_code}")
    content_type = response.headers.get("Content-Type", "")
    if "application/json" not in content_type:
        raise ValueError("Response is not in JSON format")
    data = response.json()
    if not isinstance(data.get("products"), list):
        raise ValueError("Invalid products data")
    if not isinstance(data.get("total"), int):
        raise ValueError("Invalid total value")
    return data

def get_products_by_category(category):
    if not isinstance(category, str):
        raise ValueError("Category must be a string")
    if not category.strip():
        raise ValueError("Category cannot be empty")
    url = BASE_URL + CATEGORY_ENDPOINT + f"/{category.strip()}"
    response = requests.get(url, timeout=10)
    if response.status_code != 200:
         raise RuntimeError(f"API error: {response.status_code}")
    content_type = response.headers.get("Content-Type", "")
    if "application/json" not in content_type:
        raise ValueError("Response is not in JSON format")
    data = _parse_json(response)
    if not isinstance(data.get("products"), list):  
        raise ValueError("Invalid products data")
    if not isinstance(data.get("total"), int):
        raise ValueError("Invalid total value")
    return data

def get_category_list():
    url = BASE_URL + CATEGORY_LIST_ENDPOINT
    response = requests.get(url, timeout=10)
    if response.status_code != 200:
        raise RuntimeError(f"API error: {response.status_code}")
    return response.json()

def _parse_json(response):
    content_type = response.headers.get("Content-Type", "")
    if "application/json" not in content_type:
        raise ValueError("Response is not in JSON format")
    return response.json()

def fetch_products(limit=30, BASE_URL=BASE_URL):
    skip = 0
    all_products = []
    while True:
        url = urljoin(BASE_URL.rstrip("/") + "/", "products")
        params = {"limit": limit, "skip": skip}
        response = requests.get(url, params=params, timeout=10)
        if response.status_code != 200:
            raise RuntimeError(f"API error: {response.status_code}")
        data = _parse_json(response)  
        products = data.get("products", [])
        if not isinstance(products, list):
            raise ValueError("Invalid products format")
        all_products.extend(products)
        total = data.get("total")
        if not isinstance(total, int):
            raise ValueError("Invalid total format")
        if not products:
            break
        skip += limit
        if skip >= total:
            break
    return all_products

def load_config():
    config_path = Path(__file__).parent.parent/"config.json"
    with open(config_path, encoding="utf-8") as file:
        return json.load(file)
config = load_config()
BASE_URL = config["sources"]["api_base_url"]