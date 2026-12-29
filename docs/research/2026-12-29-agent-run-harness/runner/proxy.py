"""The one way out of the Podman internal network. Two modes on two ports.

3128: forward proxy that admits only the host:port pairs in ALLOW (CONNECT, or plain HTTP).
8080: reverse proxy to UPSTREAM that replaces the caller's credential with SECRET, so the sandbox holds none.
"""

import http.client
import http.server
import os
import select
import socket
import threading
from urllib.parse import urlsplit

ALLOW = set(os.environ["ALLOW"].split(","))


class Forward(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_CONNECT(self):
        if self.path not in ALLOW:
            print("DENY", self.path, flush=True)
            self.send_error(403)
            return
        host, port = self.path.rsplit(":", 1)
        out = socket.create_connection((host, int(port)), 10)
        self.send_response(200)
        self.end_headers()
        pair = [self.connection, out]
        while True:
            for s in select.select(pair, [], [], 600)[0] or [None]:
                data = s.recv(65536) if s else b""
                if not data:
                    out.close()
                    self.close_connection = True
                    return
                pair[s is self.connection].sendall(data)

    def relay(self):
        url = urlsplit(self.path)
        where = f"{url.hostname}:{url.port or 80}"
        if where not in ALLOW:
            print("DENY", where, flush=True)
            self.send_error(403)
            return
        send(
            self,
            http.client.HTTPConnection(url.hostname, url.port or 80),
            url.path + ("?" + url.query if url.query else ""),
            dict(self.headers),
        )

    do_GET = do_POST = do_HEAD = relay


class Inject(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def relay(self):
        up = urlsplit(os.environ["UPSTREAM"])
        cls = http.client.HTTPSConnection if up.scheme == "https" else http.client.HTTPConnection
        headers = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "x-api-key", "authorization")}
        if self.headers.get("authorization"):
            headers["authorization"] = "Bearer " + os.environ["SECRET"]
        else:
            headers["x-api-key"] = os.environ["SECRET"]
        send(self, cls(up.netloc), up.path.rstrip("/") + self.path, headers)

    do_GET = do_POST = do_HEAD = relay


def send(handler, conn, path, headers):
    body = handler.rfile.read(int(handler.headers.get("content-length", 0)))
    conn.request(handler.command, path, body, headers)
    reply = conn.getresponse()
    handler.send_response(reply.status)
    for k, v in reply.getheaders():
        if k.lower() not in ("transfer-encoding", "connection", "content-length"):
            handler.send_header(k, v)
    handler.send_header("connection", "close")
    handler.end_headers()
    while chunk := reply.read1(65536):
        handler.wfile.write(chunk)
        handler.wfile.flush()
    handler.close_connection = True


for port, handler in ((3128, Forward), (8080, Inject)):
    threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", port), handler).serve_forever).start()
