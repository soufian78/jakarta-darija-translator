import os
import sys

import requests

URL = os.getenv("TRANSLATOR_URL", "http://localhost:8080/api/translate")
USER = os.getenv("API_USER")
PASSWORD = os.getenv("API_PASSWORD")


def translate(text: str) -> str:
    r = requests.post(URL, json={"text": text}, auth=(USER, PASSWORD), timeout=90)
    if r.status_code != 200:
        try:
            msg = r.json().get("error", r.text)
        except ValueError:
            msg = r.text
        raise RuntimeError(f"HTTP {r.status_code}: {msg}")
    return r.json()["translation"]


def main():
    if not USER or not PASSWORD:
        sys.exit("Set API_USER and API_PASSWORD environment variables.")
    text = " ".join(sys.argv[1:]) or input("Text to translate: ")
    try:
        print(translate(text))
    except (requests.RequestException, RuntimeError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()