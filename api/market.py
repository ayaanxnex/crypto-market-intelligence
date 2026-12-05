
from http.server import BaseHTTPRequestHandler
import json
import logging

from api._shared import refresh

logger = logging.getLogger(__name__)


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        try:
            result = refresh()
            body = json.dumps(
                result["snapshot"],
                default=str
            ).encode("utf-8")
            code = 200

        except Exception:
            logger.exception("Market API failed")
            body = json.dumps({
                "error": "Could not fetch or process market data"
            }).encode("utf-8")
            code = 502

        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
