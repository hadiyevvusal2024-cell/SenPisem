import requests
from urllib.robotparser import RobotFileParser
from urllib.parse import urlparse, urljoin

def can_fetch(url, user_agent="ShopScout/1.0"):
    parsed_url = urlparse(url)

    robots_url = urljoin(
        f"{parsed_url.scheme}://{parsed_url.netloc}",
        "/robots.txt"
    )

    try:
        response = requests.get(robots_url, timeout=(5, 15))

        if response.status_code == 404:
            return True

        response.raise_for_status()

    except requests.RequestException:
        return False

    parser = RobotFileParser()
    parser.parse(response.text.splitlines())

    return parser.can_fetch(user_agent, url)