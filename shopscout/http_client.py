import requests

session = requests.Session()
session.headers.update({
    "User-Agent": "ShopScout/1.0",
    "Accept": "text/html,application/json"
})

TIMEOUT = (5, 15)