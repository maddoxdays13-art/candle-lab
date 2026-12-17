"""Tiny stdlib HTTP server: dashboard + JSON API. Binds to localhost only."""
import json
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

WEB = os.path.join(os.path.dirname(__file__), "web")


def make_handler(town):
    busy = threading.Lock()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _json(self, obj, code=200):
            b = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            u = urlparse(self.path)
            if u.path == "/api/state":
                after = int(parse_qs(u.query).get("after", ["0"])[0])
                return self._json(town.state(after))
            if u.path in ("/", "/index.html"):
                b = open(os.path.join(WEB, "index.html"), "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                return self.wfile.write(b)
            self.send_error(404)

        def do_POST(self):
            m = re.fullmatch(r"/api/posts/(\d+)/(approve|reject)", self.path)
            if m:
                pid, act = int(m.group(1)), m.group(2)
                ok = town.pub.approve(pid) if act == "approve" else town.pub.reject(pid)
                if ok and act == "approve":
                    town.pub.publish_due()
                return self._json({"ok": ok})
            if self.path == "/api/tick":
                if not busy.acquire(blocking=False):
                    return self._json({"ok": False, "error": "tick already running"}, 409)
                def run():
                    try:
                        town.tick()
                    finally:
                        busy.release()
                threading.Thread(target=run, daemon=True).start()
                return self._json({"ok": True})
            self.send_error(404)

    return H


def serve(town, port=8765):
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(town))
    print(f"townrunsitself dashboard: http://127.0.0.1:{port}  (llm={town.llm.name}, approval={'on' if town.cfg.require_approval else 'OFF'})")
    srv.serve_forever()
