"""A very small client for Redis, so that the lab needs no library."""
import socket


class Redis:
    def __init__(self, host="redis", limit=None):
        self.s = socket.create_connection((host, 6379), timeout=limit); self.f = self.s.makefile("rb")

    def read(self):
        line = self.f.readline()
        if not line: raise OSError("the connection to Redis broke")
        kind, rest = line[:1], line[1:-2]
        if kind == b"-": raise RuntimeError(rest.decode())
        if kind == b":": return int(rest)
        if kind == b"$": return None if rest == b"-1" else self.f.read(int(rest) + 2)[:-2].decode()
        if kind == b"*": return [self.read() for _ in range(int(rest))]
        return rest.decode()

    def run(self, *words):
        b = [str(w).encode() for w in words]
        self.s.sendall(b"*%d\r\n" % len(b) + b"".join(b"$%d\r\n%s\r\n" % (len(w), w) for w in b))
        return self.read()
