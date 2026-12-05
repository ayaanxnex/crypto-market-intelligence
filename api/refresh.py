
import json
import hmac
import logging

from http.server import BaseHTTPRequestHandler

from api._shared import refresh
from pipeline.config import settings

logger = logging.getLogger(__name__)


class handler(BaseHTTPRequestHandler):

    def do_POST(self):
        expected_token = settings.refresh_token
        supplied_token = self.headers.get("X-Refresh-Token", "")

        if not expected_token:
            self.send_json(503, {
                "error": "Refresh authentication is not configured"
            })
            return

        if not hmac.compare_digest(supplied_token, expected_token):
            self.send_json(401, {
                "error": "Incorrect refresh password"
            })
            return

        try:
            result = refresh()
            self.send_json(200, result)

        except Exception:
            logger.exception("Pipeline refresh failed")
            self.send_json(502, {
                "error": "Pipeline refresh failed. Check server logs."
            })

    def send_json(self, status_code, data):
        body = json.dumps(data, default=str).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
