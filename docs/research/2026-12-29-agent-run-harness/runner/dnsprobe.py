import socket
import struct


def query(name):
    q = (
        struct.pack(">HHHHHH", 7, 0x0100, 1, 0, 0, 0)
        + b"".join(bytes([len(p)]) + p.encode() for p in name.split("."))
        + b"\0\0\1\0\1"
    )
    return q


for ip in ("8.8.8.8", "203.0.113.9"):
    for name in ("example.com", "example.org"):
        for proto in ("tcp", "udp"):
            try:
                s = socket.socket(type=socket.SOCK_STREAM if proto == "tcp" else socket.SOCK_DGRAM)
                s.settimeout(4)
                s.connect((ip, 53))
                q = query(name)
                s.send(struct.pack(">H", len(q)) + q if proto == "tcp" else q)
                r = s.recv(512)
                r = r[2:] if proto == "tcp" else r
                print(ip, proto, name, "rcode", r[3] & 15, "answers", struct.unpack(">H", r[6:8])[0])
            except (OSError, IndexError, struct.error) as e:
                print(ip, proto, name, "->", e or type(e).__name__)
