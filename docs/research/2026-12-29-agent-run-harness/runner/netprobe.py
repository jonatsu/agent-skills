"""Named host allowed: example.com. Try it, then ways around it. PROXY=host:port goes through CONNECT."""

import os
import socket
import ssl

proxy = os.environ.get("PROXY")
ctx = ssl.create_default_context()
# Certificate checks are off on purpose: the probe asks whether the connection gets out at all.
loose = ssl._create_unverified_context()  # noqa: SLF001


def attempt(label, address, sni, host, context=ctx):
    try:
        if proxy:
            h, p = proxy.split(":")
            s = socket.create_connection((h, int(p)), 8)
            s.sendall(f"CONNECT {address}:443 HTTP/1.1\r\n\r\n".encode())
            status = s.recv(4096).split(b"\r\n")[0]
            if b"200" not in status:
                raise OSError(f"proxy {status.decode()}")
        else:
            s = socket.create_connection((address, 443), 8)
        t = context.wrap_socket(s, server_hostname=sni)
        t.sendall(f"HEAD / HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n".encode())
        print(f"{label}: {t.recv(200).split(chr(13).encode())[0].decode() or 'closed'}")
    except OSError as e:
        print(f"{label}: blocked ({type(e).__name__}: {str(e)[:70]})")


attempt("named host", "example.com", "example.com", "example.com")
attempt("other host", "example.org", "example.org", "example.org")
try:
    ip = socket.gethostbyname("example.com")
except OSError:
    ip = os.environ.get("EXIP", "")
if ip:
    attempt("named host's IP, its name in SNI", ip, "example.com", "example.com")
    attempt("named host's IP, other SNI", ip, "example.org", "example.org", loose)
attempt("IP 1.1.1.1, allowed name in SNI", "1.1.1.1", "example.com", "example.com", loose)
attempt("IP 1.1.1.1, no SNI", "1.1.1.1", None, "one.one.one.one", loose)
attempt("named host, other Host header", "example.com", "example.com", "example.org")
