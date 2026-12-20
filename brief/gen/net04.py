"""Lesson net-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net04.py

The running example: `client` (10.10.1.10) on `lan` of env/net.yml sends to `ledger` (10.10.4.40) on `dc`, through
`router` (10.10.1.2, 10.10.3.2) and `router2` (10.10.3.3, 10.10.4.3) over the link `tunnel` (MTU 1400). Each number and
each output comes from a run in Linux on the test Mac (Apple M2 Max, Docker 29.5.3), or from a source that the text names.
The runs are listed in brief/retrofit/net-04.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import compare, sequence, figure

lab = "labs/net/src"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1 (the video "routing" sits here)
S0 = """Of all the lines of the routing table that contain the destination, the router uses the line with the longest prefix. The order of the lines does not matter.

Each router decides alone, from the destination address only. It does not know the full path, and it forgets the packet after it sends it on. That step is called forwarding, and the machine it hands the packet to is the next hop.

The lab gives `client` one more line: each address in 10.10.0.0/16 goes to `router`. On the test Mac, the table of `client` was then:

```text
default via 10.10.1.1 dev eth0
10.10.0.0/16 via 10.10.1.2 dev eth0
10.10.1.0/24 dev eth0 proto kernel scope link src 10.10.1.10
10.10.2.0/24 via 10.10.1.2 dev eth0
```

The address of `peer`, 10.10.1.20, is in three of these lines: the /0, the /16 and the /24. If the first line that fits won, the packet went to the gateway of Docker. The kernel took the /24, and `ip route get 10.10.1.20` printed `dev eth0` with no `via`.

10.10.4.40 is in the /0 and the /16, so the /16 won with `via 10.10.1.2`. And 1.1.1.1 is only in the /0, so it went `via 10.10.1.1`.

RFC 4632 states the rule: forwarding on the internet is on a longest-match basis. The longest prefix describes the destination with the most bits, so it is the most exact line.

Then `router` gets the packet for 10.10.4.40. On the test Mac, its table had no line for `dc` yet: `ip route get 10.10.4.40` on `router` printed `via 10.10.1.1`. Its default route sent `ledger` traffic to Docker, the wrong way. The traceroute part adds the missing line.

Next action: add the /16 on `client`, and predict the line that wins for each address before you run `ip route get`."""


def table_panel(longest):
    rows = [("default via 10.10.1.1", "/0"), ("10.10.0.0/16 via 10.10.1.2", "/16"),
            ("10.10.1.0/24 dev eth0", "/24"), ("10.10.2.0/24 via 10.10.1.2", "/24, no fit")]

    def draw(s, x, y):
        for i, (t, sub) in enumerate(rows):
            if longest:
                hue = "acc" if i == 2 else "stone"
                sub2 = "longest fit: used" if i == 2 else sub
            else:
                hue = "peach" if i == 0 else "stone"
                sub2 = "first fit: not used" if i == 0 else sub
            s.card(x + 10, y + i * 52, 300, 44, t, hue, sub=sub2)
    return draw


L0 = ("Two readings of the routing table of client for the destination 10.10.1.20. Read from the top, the first line that fits "
      "is the default route via 10.10.1.1, and Linux does not use it. With the longest prefix, 10.10.1.0/24 on eth0 wins, which "
      "is what ip route get printed.")
V0 = [("First fit from the top", table_panel(False)), ("Longest prefix (Linux)", table_panel(True))]
FIG0 = figure(
    "For 10.10.1.20, the /24 wins over the /16 and the default, wherever it sits in the table",
    "The table of `client`, read two ways for the destination 10.10.1.20.",
    compare(L0, 200, *V0), compare(L0, 200, *V0, wide=False),
    "Table and result from `ip route` and `ip route get` on `client` in `env/net.yml`, in Linux on the test Mac.")

TRY0 = sh("from the labs folder", r"""
docker compose -f env/net.yml up -d client peer router server router2 ledger
docker compose -f env/net.yml exec client ip route add 10.10.0.0/16 via 10.10.1.2
docker compose -f env/net.yml exec client ip route
docker compose -f env/net.yml exec client ip route get 10.10.1.20
docker compose -f env/net.yml exec client ip route get 10.10.4.40
docker compose -f env/net.yml exec client ip route get 1.1.1.1
docker compose -f env/net.yml exec router ip route get 10.10.4.40
""")

# ------------------------------------------------------------------ part 2
S1 = """Each router lowers the TTL of a packet by one, and drops the packet when the TTL runs out. So a packet in a routing loop dies after at most 255 hops, and the router sends an ICMP Time Exceeded to the source.

A loop happens when two routers each think the other is the way. The lab makes one on purpose: `router` sends 10.10.9.0/24 to `router2`, and `router2` sends it back. Nothing in either table says stop.

TTL is short for time to live. RFC 791 makes it an 8-bit field of the IP header, so 255 is its maximum. Each router must lower it by at least one, and a datagram with TTL zero is destroyed. Linux starts it at 64.

A drop with no message leaves the sender with no clue. So the router reports the drop with ICMP, the error and test messages of IP. ICMP rides inside an IP packet, with protocol number 1 in the IP header.

On the test Mac, `ping -t 5` on `client` sent one packet with TTL 5.

tcpdump on `router2` saw it cross the tunnel four times, with TTL 4, 3, 2 and 1, and the same IP id. `router` then got it with TTL 1, dropped it, and `client` printed:

```text
From 10.10.1.2 icmp_seq=1 Time to live exceeded
```

With the normal TTL of 64, the packet crossed the tunnel 63 times in 0.13 ms. Then the answer came from `router2`: `From 10.10.3.3 icmp_seq=1 Time to live exceeded`. A loop with steady traffic fills the link with such copies until somebody fixes the tables.

The source of the error tells you where the packet died. That fact is the base of the tool in the next part.

Next action: build the loop with the box, and predict the address that each ping prints."""

LOOP_ROWS = [("call", 0, 1, ("TTL 5", "TTL 5")), ("call", 1, 2, ("TTL 4", "TTL 4")), ("call", 2, 1, ("TTL 3", "TTL 3")),
             ("call", 1, 2, ("TTL 2", "TTL 2")), ("call", 2, 1, ("TTL 1", "TTL 1")),
             ("reply*", 1, 0, ("Time Exceeded from 10.10.1.2", "Time Exceeded"))]
FIG1 = figure(
    "The TTL drops by one at each router, so a looping packet dies and the sender hears where",
    "One ping with TTL 5 for 10.10.9.9, from the top to the bottom.",
    sequence("Sequence: client sends a ping with TTL 5 to router. Router sends it to router2 with TTL 4, router2 sends it back "
             "with TTL 3, router sends TTL 2, router2 sends TTL 1. Router cannot send it on, and sends Time Exceeded from "
             "10.10.1.2 to client.", [("client", "sky"), ("router", "stone"), ("router2", "stone")], LOOP_ROWS),
    sequence("Sequence: the ping goes between router and router2 with TTL 4, 3, 2 and 1. Router sends Time Exceeded to client.",
             [("client", "sky"), ("router", "stone"), ("router2", "stone")], LOOP_ROWS, wide=False),
    "From tcpdump on `router2` and the output of `ping` on `client`, in `env/net.yml`, in Linux on the test Mac.")

TRY1 = sh("from the labs folder", r"""
docker compose -f env/net.yml exec router ip route add 10.10.9.0/24 via 10.10.3.3
docker compose -f env/net.yml exec router2 ip route add 10.10.9.0/24 via 10.10.3.2
docker compose -f env/net.yml exec client ping -c 1 -t 5 10.10.9.9
docker compose -f env/net.yml exec client ping -c 1 10.10.9.9
docker compose -f env/net.yml exec router ip route del 10.10.9.0/24
docker compose -f env/net.yml exec router2 ip route del 10.10.9.0/24
""")

# ------------------------------------------------------------------ part 3
S2 = """Send probes with TTL 1, 2, 3 and up. Each router that drops one answers from its own address, and the destination answers Port Unreachable. That list of answers is the path, and the tool is traceroute.

The man page of Linux traceroute gives the defaults. Each probe is a UDP datagram to a port that nothing uses, from 33434 up, one more for each probe. It sends 3 probes for each hop, up to 30 hops. When a probe gets no answer in time, it prints `*`. The trace stops when the destination answers port unreachable.

On the test Mac, the first trace from `client` to `ledger` showed the bug of the first part:

```text
 1  10.10.1.2  0.238 ms  0.187 ms  0.178 ms
 2  10.10.1.1  0.168 ms  0.123 ms  0.110 ms
 3  * * *
```

Hop 2 is the gateway of Docker: `router` used its default route. After `ip route add 10.10.4.0/24 via 10.10.3.3` on `router`, the trace reached `ledger` in three hops: 10.10.1.2, 10.10.3.3 and 10.10.4.40.

A line of stars does not prove a dead router. The trace to `server` showed stars from hop 2 on, but the probes got there. `server` had no route back to `lan`, so its answers never left. After a route back on `server`, hop 2 was 10.10.2.20. In the same trace, hop 1 answered one probe of three. A router can also drop or limit ICMP and still forward your traffic.

So read the last hop that answers, and the line after it. Stars in the middle, with answers after them, mean that a router forwards but does not answer.

Next action: trace to `ledger` before and after the missing route, and find the hop where the path goes wrong."""

TR_ROWS = [("call", 0, 1, ("UDP to :33434, TTL 1", "TTL 1")), ("reply", 1, 0, ("Time Exceeded from 10.10.1.2", "from .1.2")),
           ("call", 0, 2, ("UDP to :33435, TTL 2", "TTL 2")), ("reply", 2, 0, ("Time Exceeded from 10.10.3.3", "from .3.3")),
           ("call", 0, 3, ("UDP to :33436, TTL 3", "TTL 3")), ("reply*", 3, 0, ("Port Unreachable from 10.10.4.40", "Port Unreachable"))]
FIG2 = figure(
    "Each probe dies one router further, and the destination answers Port Unreachable",
    "One probe for each TTL from `client` to `ledger`, after the route on `router`. traceroute sends three of each.",
    sequence("Sequence: client sends a UDP probe with TTL 1, and router answers Time Exceeded from 10.10.1.2. The probe with TTL 2 "
             "reaches router2, which answers from 10.10.3.3. The probe with TTL 3 reaches ledger, which answers Port Unreachable "
             "from 10.10.4.40.", [("client", "sky"), ("router", "stone"), ("router2", "stone"), ("ledger", "lilac")], TR_ROWS),
    sequence("Sequence: probes with TTL 1, 2 and 3 die at router, router2 and ledger. Ledger answers Port Unreachable.",
             [("client", "sky"), ("router", "stone"), ("router2", "stone"), ("ledger", "lilac")], TR_ROWS, wide=False),
    "Hops from `traceroute -n` on `client` in `env/net.yml`, in Linux on the test Mac. The ports are the defaults of the man page.")

TRY2 = sh("from the labs folder", r"""
docker compose -f env/net.yml exec client traceroute -n -w 1 -m 5 10.10.4.40
docker compose -f env/net.yml exec router ip route add 10.10.4.0/24 via 10.10.3.3
docker compose -f env/net.yml exec client traceroute -n 10.10.4.40
docker compose -f env/net.yml exec client traceroute -n -w 1 -m 5 10.10.2.20
docker compose -f env/net.yml exec server ip route add 10.10.1.0/24 via 10.10.2.2
docker compose -f env/net.yml exec client traceroute -n 10.10.2.20
""")

# ------------------------------------------------------------------ part 4
S3 = """When small requests work and a large download hangs, look for an ICMP Fragmentation Needed that a firewall drops. Without it, the sender never learns that a link on the path carries smaller packets.

Each link has an MTU, the largest packet that it carries. Ethernet carries 1,500 bytes. In the lab, `tunnel` carries 1,400, as a VPN link does when it adds its own header. A host knows the MTU of its own link only.

RFC 1191 describes path MTU discovery. The host sets the DF bit (do not fragment) on each packet. A router that cannot forward a packet without cutting it drops it, and sends back Fragmentation Needed with the MTU of the next link. The host then sends smaller packets.

On the test Mac, `router2` dropped the Fragmentation Needed messages that it made. A small page passed: `hello from ledger`. A file of 300,000 bytes did not:

```text
curl: (28) Operation timed out after 5011 milliseconds with 0 out of 300000 bytes received
```

The full packets of `ledger` were too big for `tunnel`, and no message told it. After the drop rule went, the same download got `300000 bytes`. `ledger` kept what it learned: `ip route get 10.10.1.10` printed `cache expires 599sec mtu 1400`.

You can find the MTU of a path from your side. `ping -M do -s 1472` sends 1,500 bytes with the DF bit: `From 10.10.1.2 icmp_seq=1 Frag needed and DF set (mtu = 1400)`. With `-s 1372`, 1,400 bytes passed. `tracepath` printed `Resume: pmtu 1400 hops 3 back 3`.

The kernel keeps a learned MTU for `net.ipv4.route.mtu_expires` seconds: 600 on the test Mac. The ip-sysctl docs of the kernel define it, and RFC 1191 suggests about 10 minutes.

Next action: block the message on `router2`, and watch the large download hang."""


def pmtu_panel(blocked):
    def draw(s, x, y):
        s.card(x + 10, y, 300, 46, "1,500-byte packet from ledger", "lilac", sub="DF bit set")
        if blocked:
            s.card(x + 10, y + 56, 300, 46, "router2: too big for tunnel", "stone", sub="message dropped by a rule")
            s.card(x + 10, y + 112, 300, 46, "curl: (28) timed out", "acc", sub="0 of 300000 bytes")
        else:
            s.card(x + 10, y + 56, 300, 46, "router2: Fragmentation Needed", "stone", sub="mtu 1400, back to ledger")
            s.card(x + 10, y + 112, 300, 46, "300000 bytes", "mint", sub="ledger sends 1,400-byte packets")
    return draw


L3 = ("Two versions of one download from ledger. When router2 can send Fragmentation Needed with MTU 1400, ledger sends smaller "
      "packets and all 300000 bytes arrive. When a rule drops that message, ledger never learns, and curl times out with 0 of "
      "300000 bytes.")
V3 = [("ICMP passes", pmtu_panel(False)), ("ICMP dropped on router2", pmtu_panel(True))]
FIG3 = figure(
    "With the ICMP message dropped, the large download hangs at 0 bytes",
    "The same download of 300,000 bytes, with and without the Fragmentation Needed message.",
    compare(L3, 158, *V3), compare(L3, 158, *V3, wide=False),
    "From `curl` on `client` and an `iptables` rule on `router2` in `env/net.yml`, in Linux on the test Mac.")

TRY3 = sh("from the labs folder", r"""
docker compose -f env/net.yml exec router2 iptables -A OUTPUT -p icmp --icmp-type fragmentation-needed -j DROP
docker compose -f env/net.yml exec client curl -sS -m 5 http://10.10.4.40:8080/
docker compose -f env/net.yml exec client curl -sS -m 5 -o /dev/null http://10.10.4.40:8080/settlement.csv
docker compose -f env/net.yml exec router2 iptables -D OUTPUT -p icmp --icmp-type fragmentation-needed -j DROP
docker compose -f env/net.yml exec client curl -sS -m 5 -o /dev/null -w '%{size_download} bytes\n' http://10.10.4.40:8080/settlement.csv
docker compose -f env/net.yml exec ledger ip route get 10.10.1.10
docker compose -f env/net.yml exec client ping -M do -s 1472 -c 2 10.10.4.40
docker compose -f env/net.yml exec client ping -M do -s 1372 -c 1 10.10.4.40
docker compose -f env/net.yml exec client tracepath -n 10.10.4.40
docker compose -f env/net.yml exec client sysctl net.ipv4.route.mtu_expires
""")

L = {
 "id": "net-04",
 "format": 2,
 "title": "Routing, ICMP and traceroute",
 "minutes": 0,
 "goal": "By the end, you can predict the route that a router uses for a packet, and read a traceroute with its stars. You can also find why large packets vanish while small ones arrive.",
 "before": [
  {"id": "net-03", "idea": "A host sends to a router for each address outside its own network, and the default route catches the rest."},
  {"id": "net-01", "idea": "Each router writes a new frame, and leaves the IP header nearly as it was."}
 ],
 "warmup": {
  "q": "A traceroute shows `* * *` on line 4, and lines 5 to 9 show machines further along. What does line 4 tell you?",
  "options": ["The machine on hop 4 drops your traffic", "The path is broken at hop 4",
              "The machine on hop 4 forwards your traffic but sends no answer to the probe", "The machine on hop 4 delays your traffic"],
  "answer": 2,
  "why": "The probes for hops 5 to 9 crossed hop 4, so it forwards. It only sent no answer in time. A router can drop or limit ICMP, and an answer can lack a route back."
 },
 "sections": [
  {"h": "How a router picks the next step: the most specific route wins", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 4632, section 5.1: longest match", "url": "https://www.rfc-editor.org/rfc/rfc4632.html", "kind": "docs"}],
   "try": {"title": "Watch the longest prefix win", "minutes": 4,
    "steps": ["From the `labs` folder, start the network with the first line of the box.",
              "Add the /16 on `client`, and print its table.",
              "Predict the line that wins for each address. Then run the four `ip route get` lines."],
    "code": TRY0,
    "expect": "On the test Mac:\n\n```text\ndefault via 10.10.1.1 dev eth0\n10.10.0.0/16 via 10.10.1.2 dev eth0\n10.10.1.0/24 dev eth0 proto kernel scope link src 10.10.1.10\n10.10.2.0/24 via 10.10.1.2 dev eth0\n10.10.1.20 dev eth0 src 10.10.1.10 uid 0\n10.10.4.40 via 10.10.1.2 dev eth0 src 10.10.1.10 uid 0\n1.1.1.1 via 10.10.1.1 dev eth0 src 10.10.1.10 uid 0\n10.10.4.40 via 10.10.1.1 dev eth0 src 10.10.1.2 uid 0\n```\n\nEach `ip route get` line also prints `cache` under it. The last line is `router`: it has no route to `dc` yet."}},
  {"h": "A packet that circles forever, and the counter that stops it", "body": S1, "figure": FIG1,
   "refs": [{"title": "RFC 791: Internet Protocol (Time to Live)", "url": "https://www.rfc-editor.org/rfc/rfc791.html", "kind": "docs"}],
   "try": {"title": "Build a loop and let the TTL end it", "minutes": 3,
    "steps": ["Add the two routes that point at each other.",
              "Send one ping with TTL 5, then one with the normal TTL. Predict the address that each one prints.",
              "Delete the two routes."],
    "code": TRY1,
    "expect": "On the test Mac, the pings printed:\n\n```text\nFrom 10.10.1.2 icmp_seq=1 Time to live exceeded\nFrom 10.10.3.3 icmp_seq=1 Time to live exceeded\n```\n\n`router` gets the even TTLs and `router2` the odd ones, so the packet with TTL 64 reached 1 on `router2`."}},
  {"h": "Traceroute: draw the path by letting packets die on purpose", "body": S2, "figure": FIG2,
   "refs": [{"title": "traceroute(8) man page", "url": "https://man7.org/linux/man-pages/man8/traceroute.8.html", "kind": "docs"}],
   "try": {"title": "Find the hop that goes wrong", "minutes": 5,
    "steps": ["Trace to `ledger`, and find the hop where the path leaves.",
              "Add the route on `router`, and trace again.",
              "Trace to `server`, add the route back on `server`, and trace again."],
    "code": TRY2,
    "expect": "On the test Mac:\n\n```text\n 1  10.10.1.2  0.238 ms  0.187 ms  0.178 ms\n 2  10.10.1.1  0.168 ms  0.123 ms  0.110 ms\n 3  * * *\n 4  * * *\n 5  * * *\n\n 1  10.10.1.2  0.510 ms  0.447 ms  0.426 ms\n 2  10.10.3.3  0.408 ms  0.369 ms  0.344 ms\n 3  10.10.4.40  0.321 ms  0.263 ms  0.235 ms\n\n 1  10.10.1.2  0.044 ms * *\n 2  * * *\n ...\n 5  * * *\n\n 1  10.10.1.2  0.247 ms * *\n 2  10.10.2.20  0.187 ms  0.150 ms  0.135 ms\n```\n\nThe header line of each trace is left out here. Your times are different."}},
  {"h": "Big packets that vanish: link sizes and path MTU discovery", "body": S3, "figure": FIG3,
   "refs": [{"title": "RFC 1191: Path MTU Discovery", "url": "https://www.rfc-editor.org/rfc/rfc1191.html", "kind": "docs"}],
   "try": {"title": "Make a download hang, then fix it", "minutes": 5,
    "steps": ["Drop the Fragmentation Needed messages of `router2`. Fetch the small page, then the large file.",
              "Delete the rule, and fetch the large file again. Read what `ledger` learned.",
              "Find the MTU of the path with `ping` and `tracepath`.",
              "Stop the network: `docker compose -f env/net.yml down`."],
    "code": TRY3,
    "expect": "On the test Mac:\n\n```text\nhello from ledger\ncurl: (28) Operation timed out after 5011 milliseconds with 0 out of 300000 bytes received\n300000 bytes\n10.10.1.10 via 10.10.4.3 dev eth0 src 10.10.4.40 uid 0\n    cache expires 599sec mtu 1400\nFrom 10.10.1.2 icmp_seq=1 Frag needed and DF set (mtu = 1400)\nping: local error: message too long, mtu=1400\n1380 bytes from 10.10.4.40: icmp_seq=1 ttl=62 time=0.070 ms\n 1?: [LOCALHOST]                      pmtu 1500\n 1:  10.10.1.2                                             0.043ms\n 1:  10.10.1.2                                             0.011ms\n 2:  10.10.1.2                                             0.024ms pmtu 1400\n 2:  10.10.3.3                                             0.021ms\n 3:  10.10.4.40                                            0.025ms reached\n     Resume: pmtu 1400 hops 3 back 3\nnet.ipv4.route.mtu_expires = 600\n```\n\nThe summary lines of `ping` are left out here."}}
 ],
 "analogy": "Picture the courier of the lesson on layers again, now between depots. A depot clerk reads only the destination on the box, and picks the next depot from a list. This street goes on the local van, this city goes to the city depot, and the rest goes to the national hub. The most exact line wins, and no clerk knows the full route. The picture breaks at the counter. A courier box carries no TTL, so a box in a loop between two depots circles until a person sees it.",
 "in_your_world": "When a service cannot reach a dependency, `ip route get <address>` tells you the line that the kernel uses, and `traceroute -n` shows where the path leaves. Over a VPN or a cloud peering link, a download that hangs while health checks pass often means dropped Fragmentation Needed messages. A security group or firewall that blocks each ICMP message breaks path MTU discovery.",
 "mistake": "The usual mistake is to read a line of stars in a traceroute as the failure. Stars with answers after them mean that a router forwards but does not answer probes. The useful line is the last hop that answers, and the stars after it to the end of the trace.",
 "worked": {
  "title": "Longest prefix match by hand",
  "steps": [
   {"say": "Write the table of `client` with the prefix length of each line. The default is 0.0.0.0/0: no fixed bits, so each address fits it.", "lang": "text",
    "code": "0.0.0.0/0       via 10.10.1.1\n10.10.0.0/16    via 10.10.1.2\n10.10.1.0/24    dev eth0 (no via)\n10.10.2.0/24    via 10.10.1.2"},
   {"say": "For 10.10.1.20, check each line. Three fit. The longest is /24, so the packet goes on the link, with no router.", "lang": "text",
    "code": "/0   fits\n/16  10.10 = 10.10       fits\n/24  10.10.1 = 10.10.1   fits   <- longest\n/24  10.10.2 vs 10.10.1  no"},
   {"say": "For 10.10.4.40, the two /24 lines do not fit. The /16 is longer than the /0, so the packet goes to `router`.", "lang": "text",
    "code": "/0   fits\n/16  fits   <- longest\n/24  10.10.1 vs 10.10.4  no\n/24  10.10.2 vs 10.10.4  no"},
   {"say": "For 1.1.1.1, only the default fits. Compare with the kernel: on the test Mac, `ip route get` gave the same three answers.", "lang": "text",
    "code": "10.10.1.20 -> dev eth0\n10.10.4.40 -> via 10.10.1.2\n1.1.1.1    -> via 10.10.1.1"}
  ]
 },
 "lab": {
  "title": "A router, a routing table and traceroute",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l04/RoutingTable.kt", f"{lab}/main/kotlin/sfz/net/l04/Router.kt",
            f"{lab}/main/kotlin/sfz/net/l04/Traceroute.kt", f"{lab}/main/kotlin/sfz/net/l04/IcmpReport.kt",
            f"{lab}/main/kotlin/sfz/net/l04/Network.kt", f"{lab}/main/kotlin/sfz/net/l04/Packet.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 28 tests failed. `Ip.kt`, `Packet.kt` and `Network.kt` are complete.",
   "In `RoutingTable.kt`, write `lookup`: keep the routes that contain the destination, and return the longest prefix.",
   "In `Router.kt`, write `Node.handle`. Its comment lists the six checks in order: deliver, drop, TTL, route, MTU, forward.",
   "In `Traceroute.kt`, write `traceroute`: one probe for each TTL, matched by the port in the quoted header.",
   "In `IcmpReport.kt`, write `parse`: walk the offsets of four real frames from the lab network. Run until all 28 tests pass."
  ],
  "hints": [
   "`routes.filter { dst in it.prefix }.maxByOrNull { it.prefix.length }` is all of `lookup`.",
   "Check `owns(packet.dst)` before the TTL: a packet for the router itself is delivered even with TTL 1. Check the TTL before the route.",
   "The outer IP header is `(frame[14].toInt() and 0x0f) * 4` bytes long. Read ports and the MTU with `getShort(offset).toInt() and 0xffff`."
  ],
  "done_when": "All 28 tests in `RoutingTableTest`, `RouterTest`, `TracerouteTest` and `IcmpReportTest` pass."
 },
 "drill": {
  "title": "Read three traces",
  "minutes": 5,
  "prompt": "For each trace, say where the problem is, or say that there is none. (a) Hops 1 to 3 answer, hops 4 to 30 are stars. (b) Hop 3 is stars, hops 4 to 7 answer, hop 7 is the destination. (c) Hop 2 is the gateway of your office, when the destination is in your own data centre.",
  "answer": {"lang": "text",
             "src": "(a) The path leaves after hop 3: hop 4 drops, or the answers have no route back.\n    Look at hop 3 and the next router.\n(b) No problem: hop 3 forwards but does not answer probes.\n(c) A route is missing on hop 1: it used its default route, as router did in the lab.\n"}
 },
 "recap": [
  "A router uses the line with the longest prefix that contains the destination, and the order of the lines does not matter.",
  "Each router lowers the TTL by one, so a packet in a loop dies, and the router reports Time Exceeded to the source.",
  "traceroute sends probes with growing TTLs and lists the address of each router that answers.",
  "Stars mean no answer in time, not a dead router, when hops after them answer.",
  "Path MTU discovery needs ICMP Fragmentation Needed, and a firewall that drops it makes large transfers hang."
 ],
 "quiz": [
  {"q": "A table has `10.0.0.0/8 via A`, `10.1.0.0/16 via B` and `10.1.2.0/24 via C`, in that order. Where does 10.1.9.9 go?",
   "options": ["To A, the first line that fits", "To C, the longest prefix", "To B, the longest prefix that fits", "Nowhere, because no line matches it exactly"],
   "answer": 2,
   "why": "10.1.9.9 is in the /8 and the /16, but not in 10.1.2.0/24. Of the two lines that fit, the /16 is longer."},
  {"q": "`ping` prints `From 10.10.3.3 icmp_seq=1 Time to live exceeded`. What does 10.10.3.3 tell you?",
   "options": ["It is the destination of the ping", "It is the router where the packet died", "It is the first router on the path", "It is the router that has no route"],
   "answer": 1,
   "why": "The router that drops a packet with TTL 1 sends Time Exceeded from its own address. In the lab loop, the packet with TTL 64 died on `router2`."},
  {"q": "Your host has 10.10.1.10/24 and the route `10.10.2.0/24 via 10.10.1.2`. Which MAC address is on a frame for 10.10.2.20?",
   "options": ["The MAC of 10.10.2.20", "The MAC of 10.10.1.2", "A broadcast MAC", "No MAC, because the router fills it in"],
   "answer": 1,
   "why": "The IP header keeps 10.10.2.20, and the frame goes to the next hop on the link: the router 10.10.1.2.",
   "from": "net-03"},
  {"q": "Over a new VPN link, health checks pass but a large export hangs with 0 bytes. What do you check first?",
   "options": ["The DNS name of the export server", "The TTL of the export packets", "The order of the routing table",
               "A firewall that drops ICMP Fragmentation Needed on the path"],
   "answer": 3,
   "why": "Small packets fit the link and pass. Full-size packets need a Fragmentation Needed message to come back. In the lab, a rule that dropped it gave 0 of 300000 bytes."},
  {"q": "How does traceroute know that a probe reached the destination?",
   "options": ["The destination answers Port Unreachable, because nothing uses the probe port", "The TTL of the answer is 64",
               "The destination answers Time Exceeded", "The probe gets no answer"],
   "answer": 0,
   "why": "The probes go to unused UDP ports from 33434. The man page says that the trace stops at port unreachable."}
 ],
 "terms": [
  {"term": "Next hop", "plain": "The machine on the link that a router hands a packet to."},
  {"term": "Longest prefix match", "plain": "Of the routes that contain the destination, the one with the most fixed bits wins."},
  {"term": "TTL", "plain": "A counter in the IP header that each router lowers by one; at the end, the packet is dropped."},
  {"term": "ICMP", "plain": "The error and test messages of IP, such as Time Exceeded and Fragmentation Needed."},
  {"term": "traceroute", "plain": "A tool that sends probes with growing TTLs and lists the routers that answer."},
  {"term": "MTU", "plain": "The largest packet that a link carries: 1,500 bytes on Ethernet."},
  {"term": "Path MTU discovery", "plain": "A host finds the smallest MTU on the path from Fragmentation Needed messages."}
 ],
 "explain_back": {
  "prompt": "A teammate says: traceroute shows stars at hop 5, so the network team must fix that router. Hops 6 to 9 answer. Explain what the trace shows.",
  "answer": "Each probe for hops 6 to 9 crossed hop 5, so hop 5 forwards traffic. The stars mean only that hop 5 sent no answer to its own probes in time: it can drop or limit ICMP. The last hop that answers is the destination or near it, so this trace shows no break. A break looks like answers that stop, with stars to the end."
 },
 "deeper": {
  "minutes": 4,
  "body": "Hop 1 of the trace to `server` answered one probe of three, with no loss of traffic. By default, traceroute sends 16 probes at the same time. Its man page warns that too many can cause losses from ICMP rate limits. A trace with `-N 1` sends one probe at a time.\n\nThe kernel keeps a learned MTU for 600 seconds, then tries full-size packets again. That is how a host finds out that a path got a bigger MTU, as RFC 1191 suggests."
 },
 "sources": [
  {"title": "RFC 791: Internet Protocol", "url": "https://www.rfc-editor.org/rfc/rfc791.html"},
  {"title": "RFC 1191: Path MTU Discovery", "url": "https://www.rfc-editor.org/rfc/rfc1191.html"},
  {"title": "RFC 4632: Classless Inter-domain Routing (CIDR)", "url": "https://www.rfc-editor.org/rfc/rfc4632.html"},
  {"title": "traceroute(8) man page", "url": "https://man7.org/linux/man-pages/man8/traceroute.8.html"},
  {"title": "Linux kernel: IP sysctl", "url": "https://www.kernel.org/doc/html/latest/networking/ip-sysctl.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/net04_stage.py), added by another agent
from net04_stage import STAGE
L["stage"] = STAGE

VIDEO_MIN = 4.8
words = sum(len(re.sub(r"```.*?```", "", s["body"], flags=re.S).split()) for s in L["sections"])
t = words / 130 + sum(s["try"]["minutes"] for s in L["sections"]) + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + 1 \
    + L["drill"]["minutes"] + VIDEO_MIN
L["minutes"] = int(5 * round(t / 5))
out = ROOT / "content/lessons/net-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, words, "words", round(t, 1), "min ->", L["minutes"])
