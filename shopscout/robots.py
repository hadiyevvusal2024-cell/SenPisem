
from urllib.robotparser import RobotFileParser
from urllib.parse import urlparse, urljoin

from .http_client import fetch, FetchError


def is_allowed(url, user_agent):
    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        return False

    robots_url = urljoin(
        f"{parsed_url.scheme}://{parsed_url.netloc}",
        "/robots.txt"
    )

    try:
        response = fetch(
            robots_url,
            headers={"User-Agent": user_agent}
        )

    except FetchError as error:
        original_error = error.__cause__
        failed_response = getattr(original_error, "response", None)

        if failed_response is not None and failed_response.status_code == 404:
            return True

        return False

    parser = RobotFileParser()
    parser.parse(response.text.splitlines())

    return parser.can_fetch(user_agent, url)


# Köhnə funksiya adını da saxlayırıq
def can_fetch(url, user_agent="ShopScout/1.0"):
    return is_allowed(url, user_agent)
