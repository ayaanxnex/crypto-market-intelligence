import json
import requests

from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pipeline.config import settings


COINGECKO_URL = "https://api.coingecko.com/api/v3"

ALLOWED_DAYS = {1, 7, 30, 90, 365}


def get_history(coin_id, days):

    if not coin_id or len(coin_id) > 100:
        raise ValueError("Invalid coin ID")

    if days not in ALLOWED_DAYS:
        raise ValueError("Invalid number of days")

    headers = {
        "accept": "application/json"
    }

    api_key = settings.coingecko_api_key

    if api_key:
        headers["x-cg-demo-api-key"] = api_key

    response = requests.get(
        f"{COINGECKO_URL}/coins/{coin_id}/market_chart",
        params={
            "vs_currency": "usd",
            "days": days
        },
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    return {
        "coin_id": coin_id,
        "days": days,
        "prices": data.get("prices", [])
    }


class handler(BaseHTTPRequestHandler):

    def do_GET(self):

        try:
            params = parse_qs(
                urlparse(self.path).query
            )

            coin_id = params.get("id", [""])[0]
            days_value = params.get("days", ["1"])[0]

            try:
                days = int(days_value)
            except ValueError:
                raise ValueError("Days must be a number")

            result = get_history(coin_id, days)

            body = json.dumps(result).encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        except ValueError as e:
            body = json.dumps({
                "error": str(e)
            }).encode("utf-8")

            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        except requests.RequestException:
            body = json.dumps({
                "error": "CoinGecko historical data is temporarily unavailable"
            }).encode("utf-8")

            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        except Exception:
            body = json.dumps({
                "error": "Internal server error"
            }).encode("utf-8")

            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
