"""The only way out of a boxed run. It runs in its own container, outside the agent's reach.

Port 3128 forwards to the host:port pairs named in ALLOW, and to nothing else. With SECRET set, port 8080 takes
model requests, puts SECRET in place of the caller's credential, and sends them to UPSTREAM, so that the agent never
holds the token.
"""

from __future__ import annotations

import http.client
import http.server
import os
import select
import socket
import threading
from urllib.parse import urlsplit

FORWARD_PORT, INJECT_PORT = 3128, 8080
# The token also opens account endpoints, such as ones that create keys, so only model requests are passed on.
MODEL_PATHS = ("/v1/messages", "/v1/messages/count_tokens", "/v1/models")
NOT_PASSED_ON = ("host", "connection", "proxy-connection", "proxy-authorization", "content-length", "transfer-encoding")
IDLE_SECONDS = 600


def _relay(handler: http.server.BaseHTTPRequestHandler, url: str, headers: dict[str, str]) -> None:
    """Send the request on to `url` and stream the reply back."""
    parts = urlsplit(url)
    kind = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    body = handler.rfile.read(int(handler.headers.get("content-length", 0)))
    target = parts.path + (f"?{parts.query}" if parts.query else "")
    connection = kind(parts.netloc, timeout=IDLE_SECONDS)
    try:
        connection.request(handler.command, target or "/", body, headers)
        reply = connection.getresponse()
        handler.send_response(reply.status)
        for name, value in reply.getheaders():
            if name.lower() not in NOT_PASSED_ON:
                handler.send_header(name, value)
        handler.send_header("connection", "close")
        handler.end_headers()
        while chunk := reply.read1(65536):
            handler.wfile.write(chunk)
            handler.wfile.flush()
    except (OSError, http.client.HTTPException) as error:
        print(f"failed to reach {parts.netloc}: {error}", flush=True)
        handler.send_error(502)
    finally:
        connection.close()
        handler.close_connection = True


def _passed_on(handler: http.server.BaseHTTPRequestHandler, *also_dropped: str) -> dict[str, str]:
    dropped = (*NOT_PASSED_ON, *also_dropped)
    return {name: value for name, value in handler.headers.items() if name.lower() not in dropped}


class Quiet(http.server.BaseHTTPRequestHandler):
    def log_message(self, *arguments: object) -> None:
        pass


class Forward(Quiet):
    def _allowed(self, where: str) -> bool:
        if where in os.environ["ALLOW"].split(","):
            return True
        print(f"refused {where}", flush=True)
        self.send_error(403)
        return False

    def do_CONNECT(self) -> None:
        if not self._allowed(self.path):
            return
        host, port = self.path.rsplit(":", 1)
        with socket.create_connection((host, int(port)), 30) as outside:
            self.send_response(200)
            self.end_headers()
            other = {self.connection: outside, outside: self.connection}
            self.close_connection = True
            while ready := select.select(list(other), [], [], IDLE_SECONDS)[0]:
                for side in ready:
                    data = side.recv(65536)
                    if not data:
                        return
                    other[side].sendall(data)

    def do_GET(self) -> None:
        url = urlsplit(self.path)
        if self._allowed(f"{url.hostname}:{url.port or 80}"):
            _relay(self, self.path, _passed_on(self))

    do_HEAD = do_POST = do_GET


class Inject(Quiet):
    def do_GET(self) -> None:
        if urlsplit(self.path).path not in MODEL_PATHS:
            print(f"refused the path {urlsplit(self.path).path}", flush=True)
            self.send_error(404)
            return
        headers = _passed_on(self, "authorization", "x-api-key")
        headers["authorization"] = f"Bearer {os.environ['SECRET']}"
        _relay(self, os.environ["UPSTREAM"].rstrip("/") + self.path, headers)

    do_HEAD = do_POST = do_GET


def main() -> None:
    servers = [http.server.ThreadingHTTPServer(("0.0.0.0", FORWARD_PORT), Forward)]
    if os.environ.get("SECRET"):
        servers.append(http.server.ThreadingHTTPServer(("0.0.0.0", INJECT_PORT), Inject))
    for server in servers[1:]:
        threading.Thread(target=server.serve_forever, daemon=True).start()
    print("ready", flush=True)
    servers[0].serve_forever()


if __name__ == "__main__":
    main()
