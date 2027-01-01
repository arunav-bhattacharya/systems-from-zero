#!/usr/bin/env python3
"""A long way for lesson net-01: the router holds each packet from the lan for some milliseconds, and then it sends it on.
  python3 /labs/env/net/way.py 500       one round trip from the client needs 500 ms more
env/net/cityline.sh starts it, and tells the kernel of the router not to forward the same packets too. It works also where
the kernel has no netem. The packet gets a TTL that is one lower, as from each router."""
import collections, socket, struct, subprocess, sys, threading, time

DELAY = int(sys.argv[1]) / 1000
LAN = next(l.split("@")[0] for l in subprocess.check_output(["ip", "-br", "-4", "addr"], text=True).splitlines() if "10.10.1.2/" in l)


def checksum(b):
    b += b"\0" * (len(b) % 2); s = sum(struct.unpack(f"!{len(b) // 2}H", b))
    while s >> 16: s = (s & 0xFFFF) + (s >> 16)
    return ~s & 0xFFFF


def ready(p):
    """The packet for the next cable: TTL less one, and the checksum of TCP or UDP new (the card of a container leaves it empty)."""
    head = (p[0] & 15) * 4; size = struct.unpack("!H", p[2:4])[0]; body = bytearray(p[head:size]); at = {6: 16, 17: 6}.get(p[9])
    if at:
        body[at:at + 2] = b"\0\0"
        body[at:at + 2] = struct.pack("!H", checksum(p[12:20] + bytes([0, p[9]]) + struct.pack("!H", len(body)) + bytes(body)) or 0xFFFF)
    return p[:8] + bytes([p[8] - 1]) + p[9:10] + b"\0\0" + p[12:head] + bytes(body)


way, more = collections.deque(), threading.Condition()
out = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_RAW)
wire = socket.socket(socket.AF_PACKET, socket.SOCK_DGRAM, socket.htons(0x0800)); wire.bind((LAN, 0x0800))


def send():
    while True:
        with more:
            while not way: more.wait()
            due, packet = way.popleft()
        time.sleep(max(0, due - time.monotonic()))
        out.sendto(ready(packet), (socket.inet_ntoa(packet[16:20]), 0))


threading.Thread(target=send, daemon=True).start()
while True:
    packet, source = wire.recvfrom(65535)
    if source[2] == 0 and packet[16:19] == bytes([10, 10, 2]):      # came in from the lan, and goes to the wan
        with more: way.append((time.monotonic() + DELAY, packet)); more.notify()
