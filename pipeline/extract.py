
import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

URL = "https://api.coingecko.com/api/v3/coins/markets"


def extract_markets(per_page=50):

    headers = {
        "User-Agent": "BlackCoin-P4AI/1.0"
    }

    api_key = os.getenv("COINGECKO_API_KEY")

    if api_key:
        headers["x-cg-demo-api-key"] = api_key

    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": min(50, max(1, per_page)),
        "page": 1,
        "sparkline": "true",
        "price_change_percentage": "1h,24h,7d",
    }

    response = requests.get(
        URL,
        params=params,
        headers=headers,
        timeout=(5, 20),
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, list):
        raise ValueError("Unexpected CoinGecko API response")

    if not data:
        raise ValueError("CoinGecko returned an empty dataset")

    print(f"API Status Code: {response.status_code}")
    print(f"Records Extracted: {len(data)}")

    return data
