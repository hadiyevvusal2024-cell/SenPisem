
import requests
import time

session = requests.Session()
session.headers.update({
    "User-Agent": "ShopScout/1.0",
    "Accept": "text/html,application/json"
})

TIMEOUT = (5, 15)

MAX_RETRIES = 3
BASE_RETRY_DELAY = 1

def fetch(url, method="GET", params=None, json=None, headers=None):
    for attempt in range(MAX_RETRIES + 1):
        try:
            response = session.request(
                method=method,
                url=url,
                params=params,
                json=json,
                headers=headers,
                timeout=TIMEOUT
            )

            response.raise_for_status()
            return response

        except requests.HTTPError:
            if response.status_code not in (429, 500, 502, 503, 504):
                raise

            if attempt == MAX_RETRIES:
                raise

            time.sleep(BASE_RETRY_DELAY * (2 ** attempt))

        except (requests.ConnectionError, requests.Timeout):
            if attempt == MAX_RETRIES:
                raise

            time.sleep(BASE_RETRY_DELAY * (2 ** attempt))

if __name__ == "__main__":
    try:
        response = fetch("https://httpbin.org/status/500")
        print(response.status_code)
    except requests.RequestException as error:
        print("Xəta:", error)