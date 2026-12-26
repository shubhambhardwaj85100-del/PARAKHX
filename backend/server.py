import json, zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "code-intelligence"))
from analyzer import analyze_zip

PAGE = Path(__file__).parent.parent / "frontend" / "index.html"
LIMIT = 10_000_000


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html")
        else:
            self.send(404, b"{}")

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        # A custom content type stops other websites from posting here silently.
        if self.path != "/analyze" or self.headers.get("Content-Type") != "application/zip":
            return self.send(400, b'{"error":"Bad request"}')
        if not 0 < size <= LIMIT:
            return self.send(413, b'{"error":"ZIP must be under 10 MB"}')
        try:
            report = analyze_zip(self.rfile.read(size))
        except zipfile.BadZipFile:
            return self.send(400, b'{"error":"This is not a valid ZIP file"}')
        self.send(200, json.dumps(report).encode())


if __name__ == "__main__":
    import os
    from http.server import ThreadingHTTPServer
    Handler.timeout = 30
    port = int(os.environ.get("PORT", 8000))
    print(f"PARAKHX: port {port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
