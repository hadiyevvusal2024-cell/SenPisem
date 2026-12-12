
import requests 
BASE_URL = "https://dummyjson.com"
PRODUCTS_ENDPOINT = "/products"
SEARCH_ENDPOINT = "/products/search"
CATEGORY_ENDPOINT = "/products/category"
CATEGORY_LIST_ENDPOINT = "/products/category-list"

def get_products(limit=30, skip=0):
    if not 10 <= limit <= 100:
        raise ValueError("Limit must be between 10 and 100")
    if skip < 0:
        raise ValueError("Skip cannot be negative")
    url = BASE_URL + PRODUCTS_ENDPOINT + f"?limit={limit}&skip={skip}&select=title,price,description,category,thumbnail"
    response = requests.get(url)
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "")
    if "application/json" in content_type:
        raise ValueError("Response is not in JSON format")
    data = response.json()
    if not isinstance(data.get("products"), list):
        raise ValueError("Invalid products data")
    if not isinstance(data.get("total"), int):
        raise ValueError("Invalid total value")
    return data

def search_products(query):
    if not isinstance(query, str):
        raise ValueError("Query must be a string")
    if not query.strip():
        raise ValueError("Query cannot be empty")
    url = BASE_URL + SEARCH_ENDPOINT + f"?q={query}"
    response = requests.get(url)
    response.raise_for_status()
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
    url = BASE_URL + CATEGORY_ENDPOINT + f"/{category}"
    response = requests.get(url)
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "")
    if "application/json" not in content_type:
        raise ValueError("Response is not in JSON format")
    data = response.json()
    if not isinstance(data.get("products"), list):  
        raise ValueError("Invalid products data")
    if not isinstance(data.get("total"), int):
        raise ValueError("Invalid total value")
    return data

def get_category_list():
    url = BASE_URL + CATEGORY_LIST_ENDPOINT
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

