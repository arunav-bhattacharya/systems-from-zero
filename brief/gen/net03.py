"""Lesson net-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net03.py

The running example: `client` (10.10.1.10) and `peer` (10.10.1.20) on `lan` of env/net.yml reach `server` (10.10.2.20) on
`wan` through `router` (10.10.1.2 and 10.10.2.2). Each number and each output comes from a run in Linux on the test Mac
(Apple M2 Max, Docker 29.5.3), or from a source that the text names. The runs are listed in brief/retrofit/net-03.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, sequence, figure

lab = "labs/net/src"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Split the 32 bits of an IP address at the prefix length. The bits before the split name the network, and the bits after it number the hosts in that network.

A router cannot keep one line for each of the 4.3 billion IPv4 addresses. So addresses are given out in blocks, and each address of a block starts with the same bits. One line in a routing table then covers the full block.

In `192.168.80.2/20`, the `/20` is the prefix length:

1. The first 20 bits are the network bits. They are the same for each address of the block.
2. The last 12 bits are the host bits. They number the hosts: 2 to the power 12 is 4,096 addresses.
3. The netmask has a 1 for each network bit: `255.255.240.0`. Address AND mask gives the network: `192.168.80.0`.
4. The broadcast address has each host bit at 1: `192.168.95.255`.

The edge of a /20 is inside the third byte. 80 is `0101 0000` in bits. The first four bits belong to the network, and the last four to the host. So `192.168.90.9` is in this network (90 is `0101 1010`), and `192.168.96.1` is not (96 is `0110 0000`).

On the test Mac, three starts of the lab box got three addresses from Docker: `172.26.0.2/16`, `192.168.80.2/20` and `192.168.96.2/20`. Python checked the second one:

```text
192.168.80.0/20 255.255.240.0 192.168.95.255 4096
True
False
```

The block and its prefix are written together as CIDR, for example `10.10.1.0/24`. One such block, used as one network, is a subnet. A /24 has 256 addresses. A /32 is one host. A /0 is each address, and it is the meaning of a default route.

Next action: start the lab box, and work out your own network by hand before you run Python."""


def addr_bits(wide):
    W = 700 if wide else 340
    s = Svg(W, 150 if wide else 160, "The address 192.168.80.2 with prefix 20: the bytes 192 and 168 and the first four bits 0101 of the "
                                     "third byte are 20 network bits. The last four bits 0000 of the third byte and the byte 2 are 12 host bits.")
    s.text(W / 2, 18, "192.168.80.2/20, the third byte in bits", "cap mute")
    if wide:
        cards = [("192", "lilac", 120), ("168", "lilac", 120), ("0101", "acc", 100), ("0000", "mint", 100), ("2", "mint", 120)]
        x, xs = 50, []
        for t, hue, w in cards:
            s.card(x, 34, w, 44, t, hue, "code" if len(t) == 4 else "lbl")
            xs.append((x, w))
            x += w + 10
        net_end = xs[2][0] + xs[2][1]
        s.line(50, 92, net_end, 92, "ln-b")
        s.text((50 + net_end) / 2, 114, "network: 20 bits", "lbl")
        s.line(xs[3][0], 92, xs[4][0] + xs[4][1], 92, "ln-b")
        s.text((xs[3][0] + xs[4][0] + xs[4][1]) / 2, 114, "host: 12 bits", "lbl")
        s.text(W / 2, 138, "mask 255.255.240.0", "cap sm mute")
        return s.svg()
    cards = [("192", "lilac", 56), ("168", "lilac", 56), ("0101", "acc", 56), ("0000", "mint", 56), ("2", "mint", 56)]
    x, xs = 12, []
    for t, hue, w in cards:
        s.card(x, 32, w, 40, t, hue, "code" if len(t) == 4 else "lbl")
        xs.append((x, w))
        x += w + 9
    net_end = xs[2][0] + xs[2][1]
    s.line(12, 84, net_end, 84, "ln-b")
    s.text((12 + net_end) / 2, 104, "network: 20 bits", "lbl")
    s.line(xs[3][0], 84, xs[4][0] + xs[4][1], 84, "ln-b")
    s.text((xs[3][0] + xs[4][0] + xs[4][1]) / 2, 128, "host: 12 bits", "lbl")
    s.text(W / 2, 150, "mask 255.255.240.0", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "A /20 puts the edge between network and host inside the third byte",
    "The address `192.168.80.2/20`: the bytes, with the third byte in bits.",
    addr_bits(True), addr_bits(False),
    "The address of the lab box in one run on the test Mac. Python's `ipaddress` gave the mask, the broadcast and 4,096 addresses.")

TRY0 = sh("in the lab box", r"""
ip -4 -br addr show eth0
python3 -c 'import ipaddress; n = ipaddress.ip_interface("192.168.80.2/20").network; print(n, n.netmask, n.broadcast_address, n.num_addresses)'
python3 -c 'import ipaddress; print(ipaddress.ip_address("192.168.90.9") in ipaddress.ip_network("192.168.80.0/20"))'
python3 -c 'import ipaddress; print(ipaddress.ip_address("192.168.96.1") in ipaddress.ip_network("192.168.80.0/20"))'
""")

# ------------------------------------------------------------------ part 2
S1 = """Compare the network of the destination with your own network. The same network: send the frame to the destination itself. A different network: send it to a router, and keep the destination in the IP header.

`client` is 10.10.1.10/24, so its network is 10.10.1.0/24. For each packet, the kernel ANDs the destination with the mask:

- 10.10.1.20 AND 255.255.255.0 is 10.10.1.0, the own network. `client` asks ARP for 10.10.1.20.
- 10.10.2.20 AND 255.255.255.0 is 10.10.2.0, another network. `client` asks ARP for the router, 10.10.1.2.

The IP header names the destination. The MAC names the next card on the link. The lesson on the link layer showed the ARP question; this rule chooses the IP address that it asks about.

A machine can have more than one way out, so the kernel keeps a routing table. On the test Mac, `client` printed three lines:

```text
default via 10.10.1.1 dev eth0
10.10.1.0/24 dev eth0 proto kernel scope link src 10.10.1.10
10.10.2.0/24 via 10.10.1.2 dev eth0
```

The second line comes from the address of the card: the own network, with no `via`. The third line sends `wan` through `router`. The first line, the default route, catches each other address and sends it to 10.10.1.1, the gateway of Docker.

`ip route get` asks the kernel which line it uses for one address. It gave `10.10.1.20 dev eth0` with no `via`, `10.10.2.20 via 10.10.1.2`, and `1.1.1.1 via 10.10.1.1`. An address can match two lines: 10.10.2.20 is in the /24 and in the default /0. The kernel takes the longest prefix. The lesson on routing builds that rule.

A wrong mask breaks this quietly. With /16 on `client`, 10.10.2.20 looks local, `client` asks ARP for it on `lan`, and nobody answers.

Next action: run the box, and predict the `via` of each address first."""


def route_panel(far):
    def draw(s, x, y):
        if far:
            s.card(x + 10, y, 300, 46, "to 10.10.2.20", "sky", sub="via 10.10.1.2: another network")
            s.card(x + 10, y + 56, 300, 40, "ARP for 10.10.1.2", "stone")
            s.card(x + 10, y + 106, 300, 46, "frame to the MAC of router", "acc", sub="IP header: 10.10.2.20")
        else:
            s.card(x + 10, y, 300, 46, "to 10.10.1.20", "sky", sub="no via: the own network")
            s.card(x + 10, y + 56, 300, 40, "ARP for 10.10.1.20", "stone")
            s.card(x + 10, y + 106, 300, 46, "frame to the MAC of peer", "lilac", sub="IP header: 10.10.1.20")
    return draw


L1 = ("Two versions of one send from client. To 10.10.1.20, the route has no via, client asks ARP for 10.10.1.20, and the frame "
      "goes to the MAC of peer. To 10.10.2.20, the route is via 10.10.1.2, client asks ARP for the router, and the frame goes to "
      "the MAC of router, with 10.10.2.20 still in the IP header.")
V1 = [("Same network", route_panel(False)), ("Another network", route_panel(True))]
FIG1 = figure(
    "For another network, the frame goes to the router and the IP header keeps the destination",
    "What `client` does for two destinations, from the route at the top to the frame at the bottom.",
    compare(L1, 152, *V1), compare(L1, 152, *V1, wide=False),
    "Routes from `ip route get` on `client` in `env/net.yml`, in Linux on the test Mac.")

TRY1 = sh("from the labs folder", r"""
docker compose -f env/net.yml up -d client peer router server
docker compose -f env/net.yml exec client ip route
docker compose -f env/net.yml exec client ip route get 10.10.1.20
docker compose -f env/net.yml exec client ip route get 10.10.2.20
docker compose -f env/net.yml exec client ip route get 1.1.1.1
""")

# ------------------------------------------------------------------ part 3 (the video "nat" sits here)
S2 = """The router writes its outside address as the source of each packet that leaves the private network. It keeps a table to rewrite each answer back. That is NAT, network address translation.

Why is it needed? RFC 1918 sets aside three blocks for private networks: `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16`. Anybody can use them inside a network, and routers of internet providers filter them out. Your Docker networks and your home network use them. A server can never answer 192.168.1.23 directly, because many networks use that address.

The lab shows it. `server` has no route back to `lan`. On the test Mac, `curl` from `client` failed with `curl: (28) Connection timed out after 3003 milliseconds`. Then one rule on `router` turned on NAT:

```text
iptables -t nat -A POSTROUTING -s 10.10.1.0/24 -d 10.10.2.0/24 -j MASQUERADE
```

After the rule, `client` and `peer` each got `hello from server`. The log of `server` showed two requests, both from 10.10.2.2: the router. It never saw a `lan` address.

The two requests came from the same port, 41000, on purpose. If the router rewrote only the address, the two connections looked the same outside, and an answer to port 41000 had two owners. So the router rewrites the port too. tcpdump on `router` showed each packet two times, on the way in and on the way out:

```text
eth0  In  IP 10.10.1.10.41000 > 10.10.2.20.8080: Flags [S]
eth2  Out IP 10.10.2.2.41000 > 10.10.2.20.8080: Flags [S]
eth0  In  IP 10.10.1.20.41000 > 10.10.2.20.8080: Flags [S]
eth2  Out IP 10.10.2.2.42405 > 10.10.2.20.8080: Flags [S]
```

`client` kept port 41000, and `peer` got 42405, a free port. The answers came back to 41000 and 42405, and the router rewrote them to the right inside address and port. This form, address and port together, is the NAT of nearly each home router and cloud NAT gateway. Linux calls it masquerade.

Next action: run the first `curl` of the box, and read the error."""

NAT_ROWS = [("call", 0, 2, ("10.10.1.10:41000", ".1.10:41000")), ("call", 2, 3, ("10.10.2.2:41000", ".2.2:41000")),
            ("call", 1, 2, ("10.10.1.20:41000", ".1.20:41000")), ("call*", 2, 3, ("10.10.2.2:42405", ".2.2:42405")),
            ("reply", 3, 2, ("to 10.10.2.2:42405", "to :42405")), ("reply", 2, 1, ("to 10.10.1.20:41000", "to :41000"))]
FIG2 = figure(
    "Two hosts on port 41000 leave the router as one address with two ports",
    "The SYNs of `client` and `peer`, and the answer to `peer`, from the top to the bottom. Each label is the source, or the destination of an answer.",
    sequence("Sequence with four parties: client sends from 10.10.1.10 port 41000, and the router sends it on from 10.10.2.2 port 41000. "
             "Peer sends from 10.10.1.20 port 41000, and the router sends it on from 10.10.2.2 port 42405. The server answers to port "
             "42405, and the router passes the answer to 10.10.1.20 port 41000.",
             [("client", "sky"), ("peer", "sky"), ("router", "stone"), ("server", "lilac")], NAT_ROWS),
    sequence("Sequence: client and peer send from port 41000. The router sends them on from 10.10.2.2 with ports 41000 and 42405, "
             "and passes the answer for 42405 back to peer.",
             [("client", "sky"), ("peer", "sky"), ("router", "stone"), ("server", "lilac")], NAT_ROWS, wide=False),
    "From tcpdump on `router` in `env/net.yml`, in Linux on the test Mac. The port 42405 was free; another run can pick another port.")

TRY2 = sh("from the labs folder", r"""
docker compose -f env/net.yml exec client curl -sS -m 3 http://10.10.2.20:8080/

docker compose -f env/net.yml exec router iptables -t nat -A POSTROUTING -s 10.10.1.0/24 -d 10.10.2.0/24 -j MASQUERADE

docker compose -f env/net.yml exec client curl -s --local-port 41000 http://10.10.2.20:8080/
docker compose -f env/net.yml exec peer curl -s --local-port 41000 http://10.10.2.20:8080/
docker compose -f env/net.yml logs server
docker compose -f env/net.yml exec router conntrack -L -p tcp --dport 8080
""")

# ------------------------------------------------------------------ part 4
S3 = """The router keeps one conntrack entry for each connection, with a timer. Nothing outside can start a connection in, and an entry that stays idle too long is gone, with no message to either end.

conntrack is the connection tracking table of Linux, and NAT keeps its translations there. One line holds the two directions and the seconds that are left:

```text
tcp 6 431997 ESTABLISHED src=10.10.1.10 dst=10.10.2.20 sport=38488 dport=8080 src=10.10.2.20 dst=10.10.2.2 sport=8080 dport=38488 [ASSURED]
```

The first `src`/`dst` group is the packet as `client` sent it. The second group is the answer that the router expects: to 10.10.2.2. When that answer comes, the router rewrites it to 10.10.1.10.

First cost: nothing gets in that nobody inside asked for. On the test Mac, `server` had no route to 10.10.1.10 (`RTNETLINK answers: Network is unreachable`). A new connection to 10.10.2.2 port 41000 ended at the router: `Connection refused`. To let a connection in, you add a port forward (DNAT) or put a load balancer with a public address in front.

Second cost: the table forgets. On `router`, `sysctl` printed these timeouts:

- an established TCP connection: 432000 seconds, 5 days;
- a closed TCP connection in TIME_WAIT: 120 seconds;
- a UDP flow: 30 seconds.

Each packet starts the timer again. A cloud NAT is less patient. The AWS docs say that a connection through a NAT gateway that is idle for 350 seconds or more times out. A later packet on it gets an RST, not a FIN. The fix that the docs give is traffic on the connection, or TCP keepalive below 350 seconds.

A backend engineer meets this as a pool connection that fails on its first use after a quiet night. The database never closed it. The NAT forgot it.

Next action: hold a connection open with the box, and read its seconds in conntrack."""


def ct_wide():
    s = Svg(700, 214, "Anatomy of one conntrack entry: protocol tcp 6, 431997 seconds left, state ESTABLISHED, the original "
                      "direction from 10.10.1.10 port 38488 to 10.10.2.20 port 8080, and the expected answer from 10.10.2.20 port "
                      "8080 to 10.10.2.2 port 38488.")
    s.text(350, 18, "one line of conntrack -L", "cap mute")
    s.card(10, 30, 220, 50, "tcp 6", "stone", sub="protocol")
    s.card(240, 30, 220, 50, "431997", "acc", sub="seconds left")
    s.card(470, 30, 220, 50, "ESTABLISHED", "stone", sub="state")
    s.card(10, 90, 680, 50, "10.10.1.10:38488 > 10.10.2.20:8080", "sky", sub="as client sent it")
    s.card(10, 150, 680, 50, "10.10.2.20:8080 > 10.10.2.2:38488", "lilac", sub="the answer that the router expects")
    return s.svg()


def ct_phone():
    s = Svg(340, 300, "Anatomy of one conntrack entry: tcp 6, 431997 seconds left, ESTABLISHED, the original direction and the "
                      "expected answer to 10.10.2.2.")
    s.text(170, 16, "one line of conntrack -L", "cap mute")
    rows = [("tcp 6", "protocol", "stone"), ("431997", "seconds left", "acc"), ("ESTABLISHED", "state", "stone"),
            ("10.10.1.10:38488 > .2.20:8080", "as client sent it", "sky"), ("10.10.2.20:8080 > .2.2:38488", "the expected answer", "lilac")]
    for i, (t, sub, hue) in enumerate(rows):
        s.card(10, 28 + i * 54, 320, 46, t, hue, sub=sub)
    return s.svg()


FIG3 = figure(
    "One conntrack entry holds both directions and a timer that each packet resets",
    "The entry of a connection that `client` held open, as `conntrack -L` printed it.",
    ct_wide(), ct_phone(),
    "From `router` in `env/net.yml`, in Linux on the test Mac, 3 seconds after the connection opened: 432000 minus 3.")

TRY3 = sh("from the labs folder", r"""
docker compose -f env/net.yml exec router sysctl net.netfilter.nf_conntrack_tcp_timeout_established net.netfilter.nf_conntrack_tcp_timeout_time_wait net.netfilter.nf_conntrack_udp_timeout
docker compose -f env/net.yml exec -d client bash -c 'exec 3<>/dev/tcp/10.10.2.20/8080; sleep 60'
docker compose -f env/net.yml exec router conntrack -L -p tcp --dport 8080 --state ESTABLISHED

docker compose -f env/net.yml exec server ip route get 10.10.1.10
docker compose -f env/net.yml exec server bash -c 'curl -sv -m 3 http://10.10.2.2:41000/ 2>&1 | grep failed'
""")

L = {
 "id": "net-03",
 "format": 2,
 "title": "IP addresses, subnets and NAT",
 "minutes": 0,
 "goal": "By the end, you can split an IP address into network and host bits, and find if a destination is on the link. You can also explain how NAT lets many hosts share one address, and why it forgets them.",
 "before": [
  {"id": "net-01", "idea": "The IP header names the far computer, and the frame names the next card on the link."},
  {"id": "net-02", "idea": "ARP finds the MAC of an IP address on the same link, and only there."}
 ],
 "warmup": {
  "q": "The lab box has the address `192.168.80.2/20`. Is `192.168.90.9` in its network?",
  "options": ["No: the third byte is different", "Yes: the first 20 bits are the same",
              "No: a /20 holds only 20 addresses", "Only if a router joins the two"],
  "answer": 1,
  "why": "A /20 compares the first 20 bits only. In the third byte, 80 is `0101 0000` and 90 is `0101 1010`. Their first four bits are the same. Python's `ipaddress` printed `True` on the test Mac. The network has 4,096 addresses."
 },
 "sections": [
  {"h": "Reading an IP address as a computer does: network bits and host bits", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 4632: Classless Inter-domain Routing (CIDR)", "url": "https://www.rfc-editor.org/rfc/rfc4632.html", "kind": "docs"}],
   "try": {"title": "Work out your network", "minutes": 4,
    "steps": ["Start the lab box: `docker compose -f env/labbox.yml run --rm box`. Run the first line.",
              "Write the network, the mask, the broadcast and the size of your address by hand.",
              "Put your address in the second line, and run the lines. Predict the last two first."],
    "code": TRY0,
    "expect": "On the test Mac, the box printed `192.168.80.2/20` in one run, and the lines printed:\n\n```text\n192.168.80.0/20 255.255.240.0 192.168.95.255 4096\nTrue\nFalse\n```\n\nDocker can give your box another address in each start: the test Mac also got `172.26.0.2/16` and `192.168.96.2/20`. Change the addresses of the lines to match."}},
  {"h": "Same subnet or not: when to send it yourself and when to hand it to a router", "body": S1, "figure": FIG1,
   "refs": [{"title": "ip-route(8) man page", "url": "https://man7.org/linux/man-pages/man8/ip-route.8.html", "kind": "docs"}],
   "try": {"title": "Ask the kernel which way", "minutes": 3,
    "steps": ["From the `labs` folder, start the network with the first line of the box.",
              "Print the routing table of `client`.",
              "For each `ip route get`, predict first: on the link, via 10.10.1.2, or via 10.10.1.1?"],
    "code": TRY1,
    "expect": "On the test Mac:\n\n```text\ndefault via 10.10.1.1 dev eth0\n10.10.1.0/24 dev eth0 proto kernel scope link src 10.10.1.10\n10.10.2.0/24 via 10.10.1.2 dev eth0\n10.10.1.20 dev eth0 src 10.10.1.10 uid 0\n    cache\n10.10.2.20 via 10.10.1.2 dev eth0 src 10.10.1.10 uid 0\n    cache\n1.1.1.1 via 10.10.1.1 dev eth0 src 10.10.1.10 uid 0\n    cache\n```"}},
  {"h": "Sharing one public address: private blocks and NAT", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 1918: Address Allocation for Private Internets", "url": "https://www.rfc-editor.org/rfc/rfc1918.html", "kind": "docs"}],
   "try": {"title": "Turn on NAT, and watch the rewrite", "minutes": 5,
    "steps": ["Run the first `curl`. Predict first: the router passes packets between `lan` and `wan`, so does it work?",
              "Add the NAT rule on `router`.",
              "Fetch the page from `client` and from `peer`, both from port 41000. Then read the log of `server` and the conntrack table."],
    "code": TRY2,
    "expect": "On the test Mac:\n\n```text\ncurl: (28) Connection timed out after 3003 milliseconds\nhello from server\nhello from server\nserver-1  | 10.10.2.2 - - [20/Dec/2026 03:15:17] \"GET / HTTP/1.1\" 200 -\nserver-1  | 10.10.2.2 - - [20/Dec/2026 03:15:17] \"GET / HTTP/1.1\" 200 -\ntcp      6 119 TIME_WAIT src=10.10.1.10 dst=10.10.2.20 sport=41000 dport=8080 src=10.10.2.20 dst=10.10.2.2 sport=8080 dport=41000 [ASSURED] mark=0 use=1\ntcp      6 114 SYN_SENT src=10.10.1.10 dst=10.10.2.20 sport=33218 dport=8080 [UNREPLIED] src=10.10.2.20 dst=10.10.1.10 sport=8080 dport=33218 mark=0 use=1\ntcp      6 119 TIME_WAIT src=10.10.1.20 dst=10.10.2.20 sport=41000 dport=8080 src=10.10.2.20 dst=10.10.2.2 sport=8080 dport=42405 [ASSURED] mark=0 use=1\n```\n\nThe log shows 10.10.2.2 two times. `peer` got the outside port 42405. The `SYN_SENT` line is the attempt from before the rule: it was never translated. Your ports can be different."}},
  {"h": "What the router remembers, and what happens when it forgets", "body": S3, "figure": FIG3,
   "refs": [{"title": "AWS: Troubleshoot NAT gateways (connection drops after 350 seconds)", "url": "https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html", "kind": "docs"}],
   "try": {"title": "Read the timer, then knock from outside", "minutes": 4,
    "steps": ["Print the three timeouts on `router`.",
              "Hold a connection open from `client` for 60 seconds, and read its entry.",
              "From `server`, try to reach `client`, and to connect to the router port 41000. Predict both first.",
              "Stop the network: `docker compose -f env/net.yml down`."],
    "code": TRY3,
    "expect": "On the test Mac:\n\n```text\nnet.netfilter.nf_conntrack_tcp_timeout_established = 432000\nnet.netfilter.nf_conntrack_tcp_timeout_time_wait = 120\nnet.netfilter.nf_conntrack_udp_timeout = 30\ntcp      6 431997 ESTABLISHED src=10.10.1.10 dst=10.10.2.20 sport=38488 dport=8080 src=10.10.2.20 dst=10.10.2.2 sport=8080 dport=38488 [ASSURED] mark=0 use=1\nRTNETLINK answers: Network is unreachable\n* connect to 10.10.2.2 port 41000 from 10.10.2.20 port 44348 failed: Connection refused\n```\n\nYour ports can be different."}}
 ],
 "analogy": "An office phone system gives each desk an extension, and each outgoing call shows the main number of the company. The switchboard keeps a list of the open calls, so a call back on an open line reaches the right desk. A stranger who calls the main number reaches no desk, unless somebody sets a direct line. The extension is the private address, the main number is the outside address, and the list is the conntrack table. The picture breaks at the end of a call. A phone call ends with a hang-up, but a NAT entry ends after an idle time, and nobody hears it.",
 "in_your_world": "Your services in a private subnet reach the internet through a NAT gateway. Each partner sees the address of the gateway, so that address goes on their allow list. A pool connection that fails with a reset after a quiet period can be a NAT that forgot it. Set TCP keepalive below the idle timeout. In Docker and Kubernetes, the containers have private addresses, and the host does NAT for them in the same way.",
 "mistake": "The usual mistake is a connection pool with idle connections that live longer than the NAT timeout. The first query after a quiet night gets an RST or hangs, because the NAT forgot the connection and neither end knows it. Set TCP keepalive, or the idle limit of the pool, below the timeout of the NAT: under 350 seconds for an AWS NAT gateway.",
 "worked": {
  "title": "Same subnet or not, by hand",
  "steps": [
   {"say": "Write the mask of the /20 of the lab box. 20 one-bits: two full bytes, and four bits of the third byte.", "lang": "text",
    "code": "/20 -> 11111111.11111111.11110000.00000000 = 255.255.240.0"},
   {"say": "AND each address with the mask. Only the third byte needs work: 80, 90 and 96 in bits, with the mask byte 1111 0000.", "lang": "text",
    "code": "80 = 0101 0000  AND 1111 0000 = 0101 0000 = 80\n90 = 0101 1010  AND 1111 0000 = 0101 0000 = 80\n96 = 0110 0000  AND 1111 0000 = 0110 0000 = 96"},
   {"say": "Compare the results. 192.168.90.9 gives the network 192.168.80.0, the own network: send to it directly. 192.168.96.1 gives 192.168.96.0: send to the router.", "lang": "text",
    "code": "192.168.90.9 -> 192.168.80.0   same network: ARP for 192.168.90.9\n192.168.96.1 -> 192.168.96.0   other network: ARP for the router"},
   {"say": "Check the size and the edges: 12 host bits give 4,096 addresses, from 192.168.80.0 to 192.168.95.255. Python printed the same values on the test Mac.", "lang": "text",
    "code": "network 192.168.80.0   broadcast 192.168.95.255   2^12 = 4096"}
  ]
 },
 "lab": {
  "title": "A CIDR calculator and a NAT table",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l03/Cidr.kt", f"{lab}/main/kotlin/sfz/net/l03/AddressKind.kt",
            f"{lab}/main/kotlin/sfz/net/l03/NatTable.kt", f"{lab}/main/kotlin/sfz/net/l03/Ipv4.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 17 tests failed. `Ipv4.kt` is complete: it turns dotted text into an `Int` and back.",
   "In `Cidr.kt`, write `maskOf`, `parse`, `broadcast`, `size` and `contains` with bit operations: `and`, `or`, `inv`, `shl`.",
   "In `AddressKind.kt`, write `of` with the `Cidr` blocks that the comment of each constant lists.",
   "In `NatTable.kt`, write `outbound`, `inbound` and `activeMappings`. Each one first drops the idle mappings.",
   "Run the tests until all 17 pass. The NAT tests replay the box: `client` and `peer` on port 41000 behind 10.10.2.2."
  ],
  "hints": [
   "`-1 shl (32 - prefix)` builds the mask, except for /0: Kotlin uses only the low 5 bits of a shift count. Return 0 for /0.",
   "`size` is a `Long`, because a /0 holds 4,294,967,296 addresses.",
   "In `inbound`, find the mapping by `packet.dstPort`, then check that the packet comes from the original destination of the mapping."
  ],
  "done_when": "All 17 tests in `CidrTest` and `NatTableTest` pass."
 },
 "drill": {
  "title": "Three subnets in your head",
  "minutes": 5,
  "prompt": "No calculator. For each block, give the mask, the first and last address and the size. Then say if the second address is inside. (a) `192.168.4.77/22` and `192.168.7.200`. (b) `10.0.0.9/30` and `10.0.0.12`. (c) `172.31.255.1/12` and `172.32.0.1`.",
  "answer": {"lang": "text",
             "src": "(a) mask 255.255.252.0, 1,024 addresses, 192.168.4.0 to 192.168.7.255\n    7 = 0000 0111 AND 1111 1100 = 4: inside\n(b) mask 255.255.255.252, 4 addresses, 10.0.0.8 to 10.0.0.11\n    12 is past the end: outside\n(c) mask 255.240.0.0, 1,048,576 addresses, 172.16.0.0 to 172.31.255.255\n    32 = 0010 0000 AND 1111 0000 = 32, not 16: outside (and 172.32.0.1 is not in RFC 1918)\n"}
 },
 "recap": [
  "The prefix length splits an IP address into network bits and host bits, and a /20 puts the split inside the third byte.",
  "A host sends to the destination itself on its own network, and to a router for another network, with the destination in the IP header.",
  "NAT rewrites the source address and, if needed, the port of each outgoing packet, and rewrites each answer back.",
  "The conntrack table lets in only answers, and it forgets an idle connection with no message to either end."
 ],
 "quiz": [
  {"q": "A host is `10.0.5.9/23`. Is `10.0.4.200` on its own network?",
   "options": ["No, because the third byte is different", "Yes, because a /23 covers 10.0.4.0 to 10.0.5.255",
               "No, because a /23 covers only 10.0.5.0 to 10.0.5.255", "Yes, because each 10.x address is private"],
   "answer": 1,
   "why": "A /23 leaves 9 host bits: 512 addresses. 5 is `0000 0101` and 4 is `0000 0100`, and the mask byte is `1111 1110`. The two give 4, so the network is 10.0.4.0/23."},
  {"q": "`client` sends a packet to 10.10.2.20 through `router`. Which addresses are in the frame that leaves `client`?",
   "options": ["The IP and the MAC of the router", "The IP and the MAC of the server",
               "The IP of the server and the MAC of the router", "The IP of the router and the MAC of the server"],
   "answer": 2,
   "why": "The IP header names the destination from end to end. The frame names the next card on the link. So `client` asks ARP for 10.10.1.2, and puts the MAC of the router in the frame.",
   "from": "net-02"},
  {"q": "Two hosts behind one NAT connect to the same server from the same port 41000. What does the router do?",
   "options": ["It refuses the second connection", "It sends both with port 41000, and the server sorts them",
               "It queues the second until the first closes", "It gives the second connection another outside port"],
   "answer": 3,
   "why": "With the same outside address and port, an answer to port 41000 had two owners. So the router picks a free port for the second connection. On the test Mac, `peer` got 42405."},
  {"q": "A service in a private subnet keeps database connections in a pool through an AWS NAT gateway. After a quiet night, the first query gets a reset. Why?",
   "options": ["The connection was idle for 350 seconds or more, and the gateway forgot it", "The database closed the pool at midnight",
               "The private address of the service changed in the night", "TCP closes each connection after 5 days"],
   "answer": 0,
   "why": "The AWS docs say that an idle connection through a NAT gateway times out after 350 seconds, and a later packet gets an RST. Keepalive below 350 seconds keeps the entry."},
  {"q": "A partner runs a server on the internet and wants to connect to your service behind a home-style NAT. What must you add?",
   "options": ["Nothing: the NAT table lets it in", "A rule that forwards a port of the router to your service",
               "A second private address on your service", "A longer UDP timeout on the router"],
   "answer": 1,
   "why": "NAT translates only answers to connections from inside. A new connection from outside matches no entry: on the test Mac, it got `Connection refused` at the router. A port forward (DNAT) or a load balancer lets it in."}
 ],
 "terms": [
  {"term": "Prefix length", "plain": "The number after the slash: how many of the 32 bits name the network."},
  {"term": "Netmask", "plain": "The prefix length as an address, with a 1 for each network bit: /20 is 255.255.240.0."},
  {"term": "Subnet", "plain": "One block of addresses with the same network bits, used as one network."},
  {"term": "Default route", "plain": "The route for 0.0.0.0/0: it matches each address that no other route matches."},
  {"term": "Private address", "plain": "An address from the three blocks of RFC 1918, which anybody can use inside a network."},
  {"term": "NAT", "plain": "A router rewrites the addresses and ports of packets and keeps a table to rewrite the answers back."},
  {"term": "conntrack", "plain": "The connection tracking table of Linux, where NAT keeps each translation with a timer."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the partner sees the same IP address for all your pods, and why the partner cannot call a pod directly. Explain.",
  "answer": "The pods have private addresses, and traffic to the internet leaves through a NAT. The NAT rewrites the source of each packet to its own public address, and gives each connection its own outside port, so the partner sees one address. The NAT keeps a table of the connections from inside, and it translates only answers to them. A new connection from the partner matches no entry, so it ends at the NAT. To let it in, you need a port forward or a load balancer with a public address."
 },
 "deeper": {
  "minutes": 4,
  "body": "Read the `SYN_SENT` line of the conntrack box again. That connection started before the NAT rule. The router tracked it, but its answer direction still points to 10.10.1.10, which `server` cannot reach: the rule acts only on new connections. So after you add or change a NAT rule, test with a new connection.\n\nThe outside port of `peer`, 42405, was a free port that the kernel chose. Another run can choose another port, so do not write a port forward or an allow list for an outside port of masquerade."
 },
 "sources": [
  {"title": "RFC 1918: Address Allocation for Private Internets", "url": "https://www.rfc-editor.org/rfc/rfc1918.html"},
  {"title": "RFC 4632: Classless Inter-domain Routing (CIDR)", "url": "https://www.rfc-editor.org/rfc/rfc4632.html"},
  {"title": "AWS: Troubleshoot NAT gateways", "url": "https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html"},
  {"title": "ip-route(8) man page", "url": "https://man7.org/linux/man-pages/man8/ip-route.8.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/net03_stage.py), added by another agent
from net03_stage import STAGE
L["stage"] = STAGE

VIDEO_MIN = 4.6
words = sum(len(re.sub(r"```.*?```", "", s["body"], flags=re.S).split()) for s in L["sections"])
t = words / 130 + sum(s["try"]["minutes"] for s in L["sections"]) + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + 1 \
    + L["drill"]["minutes"] + VIDEO_MIN
L["minutes"] = int(5 * round(t / 5))
out = ROOT / "content/lessons/net-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, words, "words", round(t, 1), "min ->", L["minutes"])
