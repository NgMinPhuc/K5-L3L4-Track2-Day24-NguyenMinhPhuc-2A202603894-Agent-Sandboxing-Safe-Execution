"""Secrets broker tối giản (phần 2).

Script trong sandbox chỉ giữ một session id; broker duyệt từng action rồi mới gắn credential thật.
Credential thật chỉ tồn tại trong process broker, không bao giờ vào sandbox.

Chạy:  LOGIX_API_TOKEN=... UPSTREAM=https://api.logix.local python3 broker.py
"""
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

UPSTREAM = os.environ.get("UPSTREAM", "https://api.logix.local")
REAL_TOKEN = os.environ["LOGIX_API_TOKEN"]          # chỉ có trong process broker

# Quyền theo phiên: mỗi session chỉ được gọi đúng các action đã khai báo (mặc định từ chối).
SESSIONS = {
    "sess-4821": {"GET /v1/shipments", "POST /v1/shipments/notes"},
}


class Broker(BaseHTTPRequestHandler):
    def _forward(self):
        perms = SESSIONS.get(self.headers.get("X-Session", ""), set())
        action = f"{self.command} {self.path.split('?')[0]}"
        if action not in perms:
            self.log_message("DENY %s", action)
            return self.send_error(403, "action not allowed")

        body = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
        req = urllib.request.Request(UPSTREAM + self.path, data=body or None, method=self.command)
        req.add_header("Authorization", f"Bearer {REAL_TOKEN}")   # gắn token thật ở đây
        req.add_header("Content-Type", self.headers.get("Content-Type", "application/json"))
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                status, data = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, data = e.code, e.read()
        except urllib.error.URLError as e:
            status, data = 502, f"upstream error: {e.reason}".encode()

        self.log_message("ALLOW %s -> %s", action, status)
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _forward   # mọi method đều qua cùng một cửa duyệt


if __name__ == "__main__":
    port = int(os.environ.get("BROKER_PORT", "8700"))
    print(f"broker on 127.0.0.1:{port} -> {UPSTREAM}")
    HTTPServer(("127.0.0.1", port), Broker).serve_forever()
