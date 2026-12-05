from http.server import BaseHTTPRequestHandler
import json

from pipeline.config import settings


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        data = {
            "status": "healthy",
            "service": "BlackCoin API",
            "database": "disabled",
            "coingecko_api_key_configured": bool(
                settings.coingecko_api_key
            ),
            "volatility_threshold": settings.volatility_threshold
        }

        body = json.dumps(data).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
