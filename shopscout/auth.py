
import getpass
import json
from pathlib import Path
from .api_client import BASE_URL
from .http_client import fetch


CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    config = json.load(file)

BASE_URL = config["sources"]["api_base_url"]

access_token = None
refresh_token = None


def login(username, password):
    global access_token, refresh_token

    response = fetch(
        f"{BASE_URL}/auth/login",
        method="POST",
        json={
            "username": username,
            "password": password
        }
    )

    data = response.json()
    access_token = data.get("accessToken")
    refresh_token = data.get("refreshToken")

    return data


def get_profile():
    if not access_token:
        raise ValueError("Please login first")

    response = fetch(
        f"{BASE_URL}/auth/me",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    return response.json()


def refresh_access_token():
    global access_token, refresh_token

    if not refresh_token:
        raise ValueError("Refresh token not found")

    response = fetch(
        f"{BASE_URL}/auth/refresh",
        method="POST",
        json={"refreshToken": refresh_token}
    )

    data = response.json()
    access_token = data.get("accessToken")
    refresh_token = data.get("refreshToken", refresh_token)

    return data


def login_from_terminal():
    username = input("Username: ")
    password = getpass.getpass("Password: ")

    return login(username, password)


def logout():
    global access_token, refresh_token
    access_token = None
    refresh_token = None
def authorized_request(url, **kwargs):
    global access_token

    if not access_token:
        raise ValueError("Please login first")

    headers = kwargs.pop("headers", {})
    headers["Authorization"] = f"Bearer {access_token}"

    response = fetch(url, headers=headers, **kwargs)

    if response.status_code == 401:
        refresh_access_token()

        headers["Authorization"] = f"Bearer {access_token}"
        response = fetch(url, headers=headers, **kwargs)

        if response.status_code == 401:
            logout()
            raise ValueError("Authentication failed. Please login again.")

    return response

def authorized_request(url, **kwargs):
    global access_token

    if not access_token:
        raise ValueError("User is not logged in.")

    headers = kwargs.pop("headers", {})
    headers["Authorization"] = f"Bearer {access_token}"

    response = fetch(url, headers=headers, **kwargs)

    if response.status_code == 401:
        refresh_access_token()

        headers["Authorization"] = f"Bearer {access_token}"
        response = fetch(url, headers=headers, **kwargs)

        if response.status_code == 401:
            logout()
            raise ValueError("Authentication failed. Please log in again.")

    return response

