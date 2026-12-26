#!/usr/bin/env python3
"""SpriteDesk HTTP server (stdlib only — zero install on the Sprite)."""
import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

import agent
import memory

STATIC = os.path.join(os.path.dirname(__file__), "..", "static")


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(STATIC, "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif self.path == "/api/log":
            self._send(200, json.dumps(memory.recent_log()))
        elif self.path == "/api/health":
            self._send(200, json.dumps({"ok": True, "agent": "spritedesk"}))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        if self.path != "/api/chat":
            return self._send(404, json.dumps({"error": "not found"}))
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length) or b"{}")
        result = agent.handle(payload.get("text", ""))
        self._send(200, json.dumps(result))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    args = ap.parse_args()
    print(f"SpriteDesk on :{args.port}")
    HTTPServer(("0.0.0.0", args.port), Handler).serve_forever()
