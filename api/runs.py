
from http.server import BaseHTTPRequestHandler
import json


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        data = {
            "runs": [],
            "persistent_history": False,
            "message": (
                "Persistent run history is disabled. "
                "Local CSV pipeline runs are available "
                "in data/crypto_market_cleaned.csv."
            )
        }

        body = json.dumps(data).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
