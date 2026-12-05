import time

import requests

from pipeline.config import settings

URL = "https://api.coingecko.com/api/v3/coins/markets"
MAX_RETRIES = 3


def extract_markets(per_page=50):
    """Call CoinGecko /coins/markets and return a list of raw dicts.

    Status codes handled:
      200 -> OK, parse JSON
      429 -> rate limited: wait (Retry-After header) and retry
      5xx -> server error: retry with back-off
      other 4xx (401/403/404) -> fail immediately (our request is wrong)
    """
    headers = {"User-Agent": "BlackCoin-P4AI/1.0"}

    # API key comes from .env via pydantic-settings, never from the code
    if settings.coingecko_api_key:
        headers["x-cg-demo-api-key"] = settings.coingecko_api_key

    params = {
        "vs_currency": "usd",              # prices in US dollars
        "order": "market_cap_desc",        # biggest coins first
        "per_page": min(50, max(1, per_page)),  # how many coins
        "page": 1,                         # first page
        "sparkline": "true",               # include 7-day price list
        "price_change_percentage": "1h,24h,7d",
    }

    response = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(
                URL, params=params, headers=headers, timeout=(5, 20)
            )
        except (requests.ConnectionError, requests.Timeout) as exc:
            print(f"Network error (attempt {attempt}): {exc}")
            if attempt == MAX_RETRIES:
                raise
            time.sleep(2 * attempt)
            continue

        print("API Status Code:", response.status_code)

        if response.status_code == 429 or response.status_code >= 500:
            if attempt == MAX_RETRIES:
                break
            wait = int(response.headers.get("Retry-After", 2 * attempt))
            print(f"Retrying in {wait}s (status {response.status_code})")
            time.sleep(min(wait, 10))
            continue
        break

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, list):
        raise ValueError("Unexpected CoinGecko API response")
    if not data:
        raise ValueError("CoinGecko returned an empty dataset")

    print("Records Extracted:", len(data))
    return data
