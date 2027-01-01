"""A very small client for PostgreSQL, so that the lab needs no library. A value ($1) never becomes a part of the command."""
import socket, struct


class Db:
    def __init__(self, name="sfz", host="db"):
        self.s = socket.create_connection((host, 5432)); self.f = self.s.makefile("rb")
        body = struct.pack("!i", 196608) + b"user\0sfz\0database\0" + name.encode() + b"\0\0"
        self.s.sendall(struct.pack("!i", len(body) + 4) + body); self.read()

    def read(self):
        rows, count, error = [], 0, None
        while True:
            if len(head := self.f.read(5)) < 5: raise RuntimeError("the connection to the database broke")
            kind, size = struct.unpack("!ci", head); body = self.f.read(size - 4)
            if kind == b"D":
                row, at = [], 2
                for _ in range(struct.unpack("!h", body[:2])[0]):
                    n = struct.unpack("!i", body[at:at + 4])[0]; at += 4
                    row.append(None if n < 0 else body[at:at + n].decode()); at += max(n, 0)
                rows.append(row)
            elif kind == b"C": last = body[:-1].split()[-1]; count = int(last) if last.isdigit() else 0
            elif kind == b"E": error = next(x[1:].decode() for x in body.split(b"\0") if x[:1] == b"M")
            elif kind == b"Z":
                if error: raise RuntimeError(error)
                self.count = count
                return rows

    def run(self, sql, *values):
        part = lambda kind, body: kind + struct.pack("!i", len(body) + 4) + body
        args = b"".join(struct.pack("!i", -1) if v is None else struct.pack("!i", len(str(v).encode())) + str(v).encode() for v in values)
        self.s.sendall(part(b"P", b"\0" + sql.encode() + b"\0\0\0") + part(b"B", b"\0\0\0\0" + struct.pack("!h", len(values)) + args + b"\0\0")
                       + part(b"E", b"\0\0\0\0\0") + part(b"S", b""))
        return self.read()
