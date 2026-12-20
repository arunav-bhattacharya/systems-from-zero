"""Lesson net-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net01.py

The running example: one `curl http://example.com/` (and `https://`) from the lab box, a Linux container
in Docker on the test Mac (Apple M2 Max), plus one request from `client` to `server` through `router` in
env/net.yml for the router hop. Each number and each output in the text comes from a run on the test Mac,
or from a source that the text names. The runs are listed in brief/retrofit/net-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/net/src"
read = lambda p: (ROOT / p).read_text()


def sh(title, src):
    """The shell commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


BOX = "docker compose -f env/labbox.yml run --rm box"
NET = "docker compose -f env/net.yml"

# ------------------------------------------------------------------ part 1
S0 = """Run five commands in the lab box, and you see the four addresses of one TCP connection. Each address answers a different question, so each layer of the network has its own kind.

On the test Mac, the lab box is a Linux container in Docker. It opened a TCP connection to `example.com` on port 80 and held it open. Then `ip`, `ss` and `ip neigh` showed this:

| Layer | Question | Protocol | Address pair in the run |
|---|---|---|---|
| Application | Which name? | HTTP, DNS | `example.com` |
| Transport | Which program, in which order? | TCP | port 41610 to port 80 |
| Internet | Which computer, across links? | IP | `172.26.0.2` to `172.66.147.243` |
| Link | Which card on this link? | Ethernet | `9a:ea:0c:5c:4b:aa` to `46:05:1f:a5:5e:28` |

Why four addresses? Each one has a different reach.

- A MAC address names a network card. It works only on one link: the cards that can send to each other directly.
- An IP address names a computer across many links. Routers read it and pass the packet on, link by link.
- A port names one program on that computer. The kernel picked port 41610 for this one connection. curl did not choose it.
- A name is for people. DNS turns `example.com` into an IP address before any packet can leave.

Two rows surprise most engineers. The destination MAC is not the MAC of `example.com`. It is the MAC of `172.26.0.1`, the default gateway of the box: the router that gets each packet for another network. And the destination IP is the far server, many links away. So the two addresses of one packet point to two different machines.

Engineers also name the layers by the numbers of the older OSI model. L2 is the link, L3 is IP, L4 is TCP, L7 is the application. An L4 load balancer sees addresses and ports only. An L7 load balancer reads the HTTP request.

Next action: start the lab box, and run the first command of the box below."""

TRY0 = sh("in the lab box", r"""
getent ahostsv4 example.com | head -1   # the name and its IP address
ip -br -4 addr show eth0                # your IP address
ip -br link show eth0                   # your MAC address
ip route show default                   # the default gateway
exec 3<>/dev/tcp/example.com/80         # open a TCP connection and hold it
ss -tn state established                # your port and the port of the server
ip neigh show dev eth0                  # the MAC of the gateway
""")

# ------------------------------------------------------------------ part 2 (the video "net-encapsulation" sits here)
S1 = """Each layer puts its header in front of the bytes of the layer above. The 74 bytes of curl leave the card as one frame of 140 bytes. That wrapping is encapsulation.

curl writes its request to a socket, the handle of the kernel for one connection. These are the 74 bytes:

```text
GET / HTTP/1.1
Host: example.com
User-Agent: curl/8.5.0
Accept: */*
```

Then the kernel adds three headers, from the inside out:

1. TCP adds 32 bytes: the two ports, the sequence and acknowledgment numbers, the flags and 12 bytes of options. 74 bytes become 106.
2. IP adds 20 bytes: the two IP addresses, the TTL, the protocol number and a checksum. 106 bytes become 126.
3. Ethernet adds 14 bytes: the two MAC addresses and the EtherType. 126 bytes become 140.

tcpdump in the lab box captured this frame on the test Mac. Its first line says `length 140`, and the text `GET` starts at byte 66, after 14 + 20 + 32 bytes of headers.

How does the receiver unwrap it? Each header has one field that names the thing inside it. The receiver follows these fields, and it never guesses:

- The EtherType is `0x0800`: an IPv4 packet follows.
- The IP protocol field is `6`: a TCP segment follows. A `17` is UDP.
- The TCP destination port is `80`: the web server gets the bytes.

Each unit has a name. HTTP sends a message, TCP a segment, IP a packet, and Ethernet a frame, which is all 140 bytes.

One field changes the IP header at each router: the TTL, time to live. Each router lowers it by one and drops the packet at zero, so a packet in a loop dies. A change of the TTL changes the checksum too. The lab test `a router that lowers the TTL must write a new checksum` checks it.

Next action: run the capture of the box, and find `4500` in the first line of hex."""


def frame_wide():
    s = Svg(700, 150, "Anatomy of the 140-byte frame: an Ethernet header of 14 bytes with EtherType 0x0800, an IPv4 header of "
                      "20 bytes with protocol 6, a TCP header of 32 bytes with destination port 80, and the 74 bytes of HTTP that curl wrote.")
    s.text(350, 18, "one frame, 140 bytes, as tcpdump captured it", "cap mute")
    x = 10
    for t, sub, hue, w, a in [("Ethernet", "14 bytes", "stone", 125, "type 0x0800"), ("IPv4", "20 bytes", "lilac", 125, "protocol 6"),
                              ("TCP", "32 bytes", "mint", 150, "port 80"), ("HTTP GET", "74 bytes of curl", "acc", 250, "the request")]:
        s.card(x, 32, w, 54, t, hue, sub=sub)
        s.text(x + w / 2, 112, a, "lbl")
        s.text(x + w / 2, 132, "names the inside" if a != "the request" else "what the server reads", "cap sm mute")
        x += w + 10
    return s.svg()


def frame_phone():
    s = Svg(340, 270, "Anatomy of the 140-byte frame: Ethernet 14 bytes with type 0x0800, IPv4 20 bytes with protocol 6, "
                      "TCP 32 bytes with port 80, and the 74 bytes of HTTP.")
    s.text(170, 16, "one frame, 140 bytes", "cap mute")
    for i, (t, sub, hue, a) in enumerate([("Ethernet", "14 bytes", "stone", "type 0x0800"), ("IPv4", "20 bytes", "lilac", "protocol 6"),
                                          ("TCP", "32 bytes", "mint", "port 80"), ("HTTP GET", "74 bytes", "acc", "the request")]):
        y = 28 + i * 60
        s.card(40, y, 150, 50, t, hue, sub=sub)
        s.text(206, y + 30, a, "lbl", "start")
    return s.svg()


FIG1 = figure(
    "Three headers wrap the 74 bytes of curl into a frame of 140 bytes",
    "The frame of the `GET`, from the first byte on the wire to the last. Under each header: the field that names the thing inside it.",
    frame_wide(), frame_phone(),
    "Captured with tcpdump in the lab box on the test Mac: `length 140`, and `GET` at byte 66. The TCP header has 12 bytes of timestamp options.")

TRY1 = sh("in the lab box", r"""
tcpdump -i eth0 -nn --immediate-mode -w /tmp/get.pcap 'tcp port 80' &
sleep 1; curl -s -o /dev/null http://example.com/; sleep 1
kill %1; wait   # stop tcpdump, and let it write the file

# the first packet with data (the PSH flag): the GET
tcpdump -r /tmp/get.pcap -nn -e -XX 'tcp[tcpflags] & tcp-push != 0' -c 1
""")

EXPECT1 = """On the test Mac:

```text
9a:ea:0c:5c:4b:aa > 46:05:1f:a5:5e:28, ethertype IPv4 (0x0800), length 140: 172.26.0.2.41614 > 172.66.147.243.80: Flags [P.], ... length 74: HTTP: GET / HTTP/1.1
	0x0000:  4605 1fa5 5e28 9aea 0c5c 4baa 0800 4500  F...^(...\\K...E.
	0x0010:  007e 68f6 4000 4006 e531 ac1a 0002 ac42  .~h.@.@..1.....B
	0x0020:  93f3 a28e 0050 d34a d167 9fcb c081 8018  .....P.J.g......
	0x0030:  01f6 ecc2 0000 0101 080a 52f8 7f2c 2b0d  ..........R..,+.
	0x0040:  dbc1 4745 5420 2f20 4854 5450 2f31 2e31  ..GET./.HTTP/1.1
```

Bytes 12 and 13 are `0800`. Byte 23 is `06`. `4745 5420` is `GET ` at byte 66 (`0x42`). Your MACs, IP addresses and ports can be different."""

# ------------------------------------------------------------------ part 3
S2 = """A router takes off the Ethernet header, lowers the TTL by one, and puts on a new Ethernet header for the next link. The IP addresses and the ports go through unchanged.

The lab network `env/net.yml` shows it. `client` (10.10.1.10) is on the link `lan`. `server` (10.10.2.20) is on the link `wan`. `router` has a card on each link. On the test Mac, tcpdump ran on `client` and on `server` in Linux. It caught the same SYN on the two sides of the router:

```text
client: de:71:06:bf:a2:30 > 4a:27:75:3e:b4:b2, ... ttl 64, id 13698 ... 10.10.1.10.41754 > 10.10.2.20.8080: Flags [S], seq 861588519
server: da:e6:6c:e1:4d:93 > 52:fa:28:dc:5c:ab, ... ttl 63, id 13698 ... 10.10.1.10.41754 > 10.10.2.20.8080: Flags [S], seq 861588519
```

Read the two lines field by field:

- The MAC pair is new. On `lan`, the frame went from the card of `client` to the `lan` card of `router`. On `wan`, it went from the `wan` card of `router` to the card of `server`.
- The TTL went from 64 to 63. The router lowered it, and it wrote a new IP checksum.
- The IP addresses, the ports, the IP id 13698 and the TCP sequence number are the same.

So the router read two things: the destination IP address, to choose the next link, and the TTL. It did not read the TCP header or the HTTP request. That is why each layer can change alone. HTTP does not know if it crossed a cable, Wi-Fi or a mobile network.

The curl in this run timed out with exit code 28. The SYN reached `server`, but `server` has no route back to `lan`, so its answer went nowhere. The lesson on IP addresses, subnets and NAT fixes that with one rule on the router.

A path through the internet has many routers. Each one writes a new outer header and lowers the TTL. The IP header goes from end to end, unless a box on the way changes addresses on purpose, as NAT does.

Next action: start `client`, `router` and `server`, and run the two captures of the box."""


def hop_panel(after):
    def draw(s, x, y):
        if after:
            s.card(x + 10, y, 300, 46, "router > server", "acc", sub="da:e6:6c:e1:4d:93 > 52:fa:28:dc:5c:ab")
        else:
            s.card(x + 10, y, 300, 46, "client > router", "stone", sub="de:71:06:bf:a2:30 > 4a:27:75:3e:b4:b2")
        s.card(x + 10, y + 56, 300, 46, "10.10.1.10 > 10.10.2.20", "lilac", sub="TTL 63" if after else "TTL 64")
        s.card(x + 10, y + 112, 300, 46, "port 41754 > 8080", "mint", sub="SYN, seq 861588519")
    return draw


L2 = ("Two versions of one SYN. On lan, the Ethernet header goes from client to router, the IP header has TTL 64, and "
      "the TCP header goes from port 41754 to 8080. On wan, the Ethernet header goes from router to server, the TTL is 63, "
      "and the IP addresses, ports and sequence number are the same.")
V2 = [("On lan, at client", hop_panel(False)), ("On wan, at server", hop_panel(True))]
FIG2 = figure(
    "The router writes a new Ethernet header and leaves IP and TCP as they were",
    "One SYN, captured on the two sides of `router`. Top card: Ethernet. Middle: IP. Bottom: TCP.",
    compare(L2, 160, *V2), compare(L2, 160, *V2, wide=False),
    "tcpdump on `client` and on `server` in `env/net.yml`, in Linux on the test Mac. The IP id 13698 was the same in the two captures.")

TRY2 = sh("three terminals, from the labs folder", r"""
docker compose -f env/net.yml up -d client router server

# terminal 1: listen on server
docker compose -f env/net.yml exec server tcpdump -i eth0 -nn -e -v -c 1 'tcp port 8080'
# terminal 2: listen on client
docker compose -f env/net.yml exec client tcpdump -i eth0 -nn -e -v -c 1 'tcp port 8080'
# terminal 3: send one request from client to server
docker compose -f env/net.yml exec client bash -c 'curl -s -m 3 http://10.10.2.20:8080/; echo exit $?'
""")

EXPECT2 = """Each tcpdump prints one SYN. On the test Mac:

```text
de:71:06:bf:a2:30 > 4a:27:75:3e:b4:b2, ethertype IPv4 (0x0800), length 74: (tos 0x0, ttl 64, id 13698, ...)
    10.10.1.10.41754 > 10.10.2.20.8080: Flags [S], ... seq 861588519 ...

da:e6:6c:e1:4d:93 > 52:fa:28:dc:5c:ab, ethertype IPv4 (0x0800), length 74: (tos 0x0, ttl 63, id 13698, ...)
    10.10.1.10.41754 > 10.10.2.20.8080: Flags [S], ... seq 861588519 ...
```

Terminal 3 prints `exit 28`: curl timed out, because `server` has no route back. Your MACs and port can be different. Stop the network with `docker compose -f env/net.yml down`."""
H2 = "A router changes the outer envelope and nothing inside it"
T2 = "Catch one packet on the two sides of a router"
STEPS2 = ["From the `labs` folder, start `client`, `router` and `server` with the first line of the box.",
          "Start the two captures in terminals 1 and 2. Each waits for one packet.",
          "Send the request from terminal 3. Then compare the MACs, the TTL and the ports of the two captures."]
R2 = "A router writes a new Ethernet header and lowers the TTL by one, and the IP addresses and ports go through unchanged."
REFS2 = [{"title": "RFC 791: Internet Protocol (time to live)", "url": "https://www.rfc-editor.org/rfc/rfc791.html", "kind": "docs"}]

# ------------------------------------------------------------------ part 4
S3 = """Before the request leaves, curl waits for three things: the name, the TCP handshake and the TLS handshake. On the test Mac, these waits took about 70% of the time of one HTTPS request.

1. DNS. The kernel cannot write an IP header without an IP address. So curl asks a resolver for the address of `example.com`.
2. TCP connect. The client sends a SYN, the server answers with a SYN-ACK, and the client sends an ACK. That costs one round trip: the time for a message to go and for its answer to come back.
3. TLS. For HTTPS, the two sides agree on keys, and the client checks the certificate of the server. With TLS 1.3, that is one more round trip, plus the time to compute.

Then the request leaves, and the first byte of the answer comes back one round trip later, plus the work of the server.

`curl -w` prints the time of each step. Each number counts from the start, so each one includes the steps before it. Three runs from the lab box on the test Mac:

```text
dns 0.004278  connect 0.015308  tls 0.038315  first byte 0.052291  total 0.052323
dns 0.003227  connect 0.013966  tls 0.031915  first byte 0.044815  total 0.044835
dns 0.002789  connect 0.013538  tls 0.030003  first byte 0.043075  total 0.043092
```

In the second run, TLS was done at 31.9 ms of 44.8 ms. The last step, the request, the work of the server and the way back, took 12.9 ms. So when a page is slow, measure before you blame the server.

The fix is to pay for the setup one time. With two URLs in one command, curl uses one connection for the two requests. In three runs, the first request took 44.6, 43.0 and 48.0 ms. The second took 13.2, 12.2 and 15.0 ms, with DNS, connect and TLS at 0. A connection pool in your service does the same: only the first request on each connection pays for the three waits.

The times change with your network, with the load of the computer and with the distance to the server. The lessons on TCP, DNS and TLS open each wait.

Next action: run the box, and predict which numbers are 0 on the last line."""

FIG3 = figure(
    "The server part is 12.9 ms of 44.8; the three waits take the rest",
    "The time of each step of one HTTPS request from the lab box, in milliseconds (the second of three runs).",
    bars([("DNS", 3.2, "3.2 ms", "stone"), ("TCP connect", 10.7, "10.7 ms", "stone"),
          ("TLS", 17.9, "17.9 ms", "stone"), ("Request, first byte", 12.9, "12.9 ms", "sky")], 18,
         "Bar chart: DNS 3.2 ms, TCP connect 10.7 ms, TLS 17.9 ms, request to first byte 12.9 ms. The first three steps take 31.9 of 44.8 ms.", 3),
    bars([("DNS", 3.2, "3.2 ms", "stone"), ("TCP connect", 10.7, "10.7 ms", "stone"),
          ("TLS", 17.9, "17.9 ms", "stone"), ("Request, first byte", 12.9, "12.9 ms", "sky")], 18,
         "Bar chart: DNS 3.2 ms, TCP connect 10.7 ms, TLS 17.9 ms, request to first byte 12.9 ms.", 3, wide=False),
    "From `curl -w` in the lab box on the test Mac. Each step is the difference of two numbers of the run. The other two runs had the same shape.")

TRY3 = sh("in the lab box", r"""
F='dns %{time_namelookup}  connect %{time_connect}  tls %{time_appconnect}  first byte %{time_starttransfer}  total %{time_total}\n'
curl -s -o /dev/null -w "$F" https://example.com/
curl -s -o /dev/null -w "$F" https://example.com/

# two URLs in one curl: the second request uses the first connection
curl -s -o /dev/null -o /dev/null -w "$F" https://example.com/ https://example.com/
""")

# ------------------------------------------------------------------ part 5
S4 = """Your code sees one stream of bytes. On the wire, TCP sends packets, numbers each byte, and sends again what is lost. The 74 bytes of the `GET` took 11 packets on the test Mac, and only 2 of them carried data.

The capture of one `curl http://example.com/` showed this order:

1. Three packets open the connection: SYN, SYN-ACK, ACK.
2. The request goes out, 74 bytes, and the server acknowledges it.
3. The answer comes back, 936 bytes, and the box acknowledges it.
4. Four packets close the connection: each side sends a FIN, and each side acknowledges the FIN of the other.

Why packets at all? Each link has a limit on the size of one frame. The `eth0` of the lab box has an MTU of 1500: at most 1,500 bytes after the Ethernet header. RFC 9293 says that the MSS, the largest segment, is the MTU minus the fixed IP and TCP headers: 1500 - 20 - 20 = 1460. The SYN of the box said `mss 1460`. With the 12 bytes of timestamps in each TCP header, a full packet carries 1,448 bytes of data.

The other side said `mss 65495`. That is no Ethernet number. The box reaches the internet through Docker Desktop on the Mac, so the far end of this connection is not a plain Ethernet card.

RFC 9293 calls TCP a byte-stream service. The edges of the segments that one side sends have no tie to the edges that the other side receives. So one `read()` can return a part of a message, or the end of one message and the start of the next. Each protocol on TCP marks the end of its messages. HTTP does it with `Content-Length` or with chunks.

One more rule for your code. When `write()` returns, the kernel only has a copy of your bytes. It does not know if they arrived. If you send a payment, only an answer from the other program tells you that the payment arrived.

Next action: read the capture again with the box, and label each line."""

SEQ_ROWS = [("call", 0, 1, "SYN, mss 1460"), ("reply", 1, 0, "SYN-ACK, mss 65495"), ("call", 0, 1, "ACK"),
            ("call*", 0, 1, ("GET, 74 bytes", "GET, 74 B")), ("reply", 1, 0, "ACK 75"),
            ("reply", 1, 0, ("200 OK, 936 bytes", "200 OK, 936 B")), ("call", 0, 1, "ACK 937"),
            ("note", 0, ("4 packets: FIN, ACK, FIN, ACK", "close: 4 packets"), "stone")]
FIG4 = figure(
    "One small request takes 11 packets, and only 2 carry data",
    "The packets of one `curl http://example.com/`, from the top to the bottom.",
    sequence("Sequence between the lab box and example.com: SYN with mss 1460, SYN-ACK with mss 65495, ACK, then the GET of "
             "74 bytes, an ACK, the answer of 936 bytes, an ACK, and four packets that close the connection.",
             [("Lab box", "sky"), ("example.com", "lilac")], SEQ_ROWS),
    sequence("Sequence: SYN, SYN-ACK, ACK, the GET of 74 bytes, an ACK, the answer of 936 bytes, an ACK, and four packets of close.",
             [("Lab box", "sky"), ("example.com", "lilac")], SEQ_ROWS, wide=False),
    "Captured with tcpdump in the lab box on the test Mac: 11 packets. The `[P.]` lines are the two with data.")

TRY4 = sh("in the lab box", r"""
tcpdump -r /tmp/get.pcap -nn
""")

EXPECT4 = """Eleven lines. On the test Mac (the options are cut here):

```text
IP 172.26.0.2.41614 > 172.66.147.243.80: Flags [S], seq 3544895846, win 64240, options [mss 1460,...], length 0
IP 172.66.147.243.80 > 172.26.0.2.41614: Flags [S.], seq 2680930432, ack 3544895847, win 65408, options [mss 65495,...], length 0
IP 172.26.0.2.41614 > 172.66.147.243.80: Flags [.], ack 1, ..., length 0
IP 172.26.0.2.41614 > 172.66.147.243.80: Flags [P.], seq 1:75, ack 1, ..., length 74: HTTP: GET / HTTP/1.1
IP 172.66.147.243.80 > 172.26.0.2.41614: Flags [.], ack 75, ..., length 0
IP 172.66.147.243.80 > 172.26.0.2.41614: Flags [P.], seq 1:937, ack 75, ..., length 936: HTTP: HTTP/1.1 200 OK
IP 172.26.0.2.41614 > 172.66.147.243.80: Flags [.], ack 937, ..., length 0
... [F.], [.], [F.], [.]
```

The two `mss` values are different: 1460 and 65495."""

L = {
 "id": "net-01",
 "format": 2,
 "title": "What happens when you curl a URL",
 "minutes": 0,
 "goal": "By the end, you can name the four layers of one web request and the address of each. You can also find each header in a captured frame, and measure the waits before a request leaves.",
 "before": [
  {"id": "found-05", "idea": "Shared-nothing machines do their work alone, and they talk only through messages over the network."},
  {"id": "found-02", "idea": "A request time is the sum of its parts, so you measure each part before you blame one."}
 ],
 "warmup": {
  "q": "From the lab box, `curl https://example.com/` takes about 45 ms. How much of that time passes before the request leaves the box?",
  "options": ["Almost none, because the request leaves at once", "About 70%",
              "About 25%, the time of the name lookup", "All of it, because the server answers at once"],
  "answer": 1,
  "why": "On the test Mac, the three waits ended at 38.3 of 52.3 ms, 31.9 of 44.8 ms and 30.0 of 43.1 ms. That is 70% to 73%."
 },
 "sections": [
  {"h": "Four layers, four kinds of address", "body": S0,
   "no_figure": "The four layers have the same four properties (question, protocol, address pair), so the part gives them as a table.",
   "refs": [{"title": "ip(8) and ss(8): iproute2 man pages", "url": "https://man7.org/linux/man-pages/man8/ss.8.html", "kind": "docs"}],
   "try": {"title": "Find the four addresses", "minutes": 4,
    "steps": [f"From the `labs` folder, start the lab box: `{BOX}`.",
              "Run the commands of the box one at a time. The comment of each line names the address that it prints.",
              "Match each line to a row of the table: the name, the two IP addresses, the two ports and the gateway MAC."],
    "code": TRY0,
    "expect": "On the test Mac:\n\n```text\n172.66.147.243  STREAM example.com\neth0@if71        UP             172.26.0.2/16\neth0@if71        UP             9a:ea:0c:5c:4b:aa <BROADCAST,MULTICAST,UP,LOWER_UP>\ndefault via 172.26.0.1 dev eth0\nRecv-Q Send-Q Local Address:Port    Peer Address:Port\n0      0         172.26.0.2:41610 172.66.147.243:80\n172.26.0.1 lladdr 46:05:1f:a5:5e:28 REACHABLE\n```\n\nThe MAC of the gateway is in the last line. Your addresses and your port can be different."}},
  {"h": "Envelopes inside envelopes: how the layers wrap one request", "body": S1, "figure": FIG1,
   "refs": [{"title": "RFC 791: Internet Protocol (the IPv4 header)", "url": "https://www.rfc-editor.org/rfc/rfc791.html", "kind": "docs"},
            {"title": "tcpdump(1) man page", "url": "https://www.tcpdump.org/manpages/tcpdump.1.html", "kind": "docs"}],
   "try": {"title": "Find the headers in a real frame", "minutes": 5,
    "steps": ["In the lab box, run the capture of the box. tcpdump writes each packet on port 80 to a file during the curl.",
              "The last command prints the `GET` frame in hex, 16 bytes in each line. Find byte 14 (`45`), byte 34 and `GET`.",
              "Check two fields: bytes 12 and 13 are `0800`, and byte 23 is `06`."],
    "code": TRY1, "expect": EXPECT1}},
  {"h": "@@H2@@", "body": S2, "figure": FIG2,
   "try": {"title": "@@T2@@", "minutes": 5, "steps": [], "code": TRY2, "expect": EXPECT2}},
  {"h": "Three waits before the request leaves: the name, the connection and the encryption", "body": S3, "figure": FIG3,
   "refs": [{"title": "curl man page: --write-out", "url": "https://curl.se/docs/manpage.html", "kind": "docs"}],
   "try": {"title": "Time your own request", "minutes": 3,
    "steps": ["In the lab box, run the first three lines of the box. `-w` prints the times in the format `F`.",
              "For each step, subtract the number before it. That is the time of the step.",
              "Predict which numbers are 0 on the second line of the last command. Then run it."],
    "code": TRY3,
    "expect": "On the test Mac, one HTTPS request took 43 to 52 ms in three runs. The last command printed two lines:\n\n```text\ndns 0.003493  connect 0.012312  tls 0.030483  first byte 0.044640  total 0.044672\ndns 0.000007  connect 0.000000  tls 0.000000  first byte 0.013248  total 0.013265\n```\n\nOn the second line, DNS, connect and TLS are 0: the second request used the open connection. Your times can be different."}},
  {"h": "Cut into packets on the wire, one stream of bytes in your code", "body": S4, "figure": FIG4,
   "refs": [{"title": "RFC 9293: Transmission Control Protocol", "url": "https://www.rfc-editor.org/rfc/rfc9293.html", "kind": "docs"}],
   "try": {"title": "Count the packets of one curl", "minutes": 3,
    "steps": ["In the same lab box, read the capture of the second box again with the command below.",
              "Label each line: open, request, answer, acknowledgment or close. `[S]` is SYN, `[P.]` carries data, `[F.]` is FIN.",
              "Find the `mss` value of the first two lines. Predict before you look: are they the same?"],
    "code": TRY4, "expect": EXPECT4}}
 ],
 "analogy": "A courier ships your letter, the HTTP request, in an envelope with a flat number: the port. The envelope goes in a box with the street address. On the box, the courier puts a label with only the next depot: the MAC address. At each depot, a worker puts a new label on the box for the next van, and reads only the street address. The picture breaks for big data. A courier does not cut a letter into numbered strips and send a lost strip again, and TCP does.",
 "in_your_world": "Your HTTP client keeps a connection pool, so only the first call on each connection pays for DNS, TCP and TLS. A load balancer at L4 routes by IP address and port, and one at L7 reads the HTTP path and headers. When a call is slow, `curl -w` with the same URL shows which wait is long. In a service mesh, the sidecar adds one more TCP connection, and so one more handshake, to each call that does not reuse a connection.",
 "mistake": "The usual mistake is a new connection for each call to another service, for example a new HTTP client in each request handler. On the test Mac, a new HTTPS connection cost 43 to 52 ms, and a request on an open connection cost 12 to 15 ms. Make one client for the service, and let its pool keep the connections open.",
 "compare": {
  "title": "The same request, as curl shows it and as the wire carries it",
  "a": {"label": "curl -v", "lang": "text", "title": "what curl wrote",
        "src": "> GET / HTTP/1.1\n> Host: example.com\n> User-Agent: curl/8.5.0\n> Accept: */*\n>\n"},
  "b": {"label": "tcpdump -XX", "lang": "text", "title": "what left the network card",
        "src": "0x0000:  4605 1fa5 5e28 9aea 0c5c 4baa 0800 4500  F...^(...\\K...E.\n0x0010:  007e 68f6 4000 4006 e531 ac1a 0002 ac42  .~h.@.@..1.....B\n0x0020:  93f3 a28e 0050 d34a d167 9fcb c081 8018  .....P.J.g......\n0x0030:  01f6 ecc2 0000 0101 080a 52f8 7f2c 2b0d  ..........R..,+.\n0x0040:  dbc1 4745 5420 2f20 4854 5450 2f31 2e31  ..GET./.HTTP/1.1\n0x0050:  0d0a 486f 7374 3a20 6578 616d 706c 652e  ..Host:.example.\n0x0060:  636f 6d0d 0a55 7365 722d 4167 656e 743a  com..User-Agent:\n0x0070:  2063 7572 6c2f 382e 352e 300d 0a41 6363  .curl/8.5.0..Acc\n0x0080:  6570 743a 202a 2f2a 0d0a 0d0a            ept:.*/*....\n"},
  "note": "The two show the same 74 bytes of HTTP. On the wire, the text starts at byte 66. curl never sees the bytes before it: 14 of Ethernet, 20 of IP, 32 of TCP."
 },
 "worked": {
  "title": "Read a frame by hand",
  "steps": [
   {"say": "Take the 140-byte `GET` frame of the capture. Bytes 0 to 13 are the Ethernet header: the destination MAC, the source MAC and the EtherType.", "lang": "text",
    "code": "46 05 1f a5 5e 28   destination MAC 46:05:1f:a5:5e:28 (the gateway)\n9a ea 0c 5c 4b aa   source MAC 9a:ea:0c:5c:4b:aa (the lab box)\n08 00               EtherType 0x0800: an IPv4 packet follows"},
   {"say": "IP starts at byte 14. The first byte, `45`, holds two numbers: version 4, and a header of 5 words of 4 bytes, so 20 bytes.", "lang": "text",
    "code": "45           version 4, header 5 x 4 = 20 bytes\n00 7e        total length 126 = 20 IP + 32 TCP + 74 data\n40 00        flags: Don't Fragment\n40           TTL 64\n06           protocol 6: TCP follows\ne5 31        header checksum\nac 1a 00 02  source 172.26.0.2\nac 42 93 f3  destination 172.66.147.243"},
   {"say": "TCP starts at byte 14 + 20 = 34. The ports come first, then the sequence and acknowledgment numbers. The left digit of byte 46 is the header length in words: 8, so 32 bytes.", "lang": "text",
    "code": "a2 8e        source port 41614\n00 50        destination port 80\nd3 4a d1 67  sequence number 3544895847\n9f cb c0 81  acknowledgment number 2680930433\n80           header 8 x 4 = 32 bytes\n18           flags PSH + ACK"},
   {"say": "The data of curl starts at 14 + 20 + 32 = 66, which is `0x42`. `47 45 54 20` is `GET` and a space. The lab asks you to write this walk as code.", "lang": "text",
    "code": "0x0040:  dbc1 4745 5420 2f20 4854 5450 2f31 2e31  ..GET./.HTTP/1.1\n              ^ byte 0x42 = 66: 'G'"}
  ]
 },
 "lab": {
  "title": "Peel a captured frame layer by layer",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l01/Decapsulate.kt", f"{lab}/main/kotlin/sfz/net/l01/Layers.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 12 tests failed. The frame of the tests is in `src/test/resources/sfz/net/l01/http-get.txt`.",
   "Read `Layers.kt`. It has one class for each layer, and the comment of each field names its bytes.",
   "In `Decapsulate.kt`, write `parseEthernet`, `parseIpv4` and `parseTcp`. Read the numbers with a `ByteBuffer`, and widen each one.",
   "Write `ipv4Checksum`. The test compares it with `cae1`, the checksum in the frame of the lab.",
   "Write `decapsulate`: check the EtherType and the protocol before you parse the next layer. Run the tests until all 12 pass."
  ],
  "hints": [
   "`ByteBuffer.wrap(bytes).getShort(12).toInt() and 0xffff` reads bytes 12 and 13 as a number that is never negative.",
   "Read a sequence number with `getInt(4).toLong() and 0xffffffffL`: it is larger than the largest `Int`.",
   "Cut the IP payload at the total length, not at the end of the array. One test adds the zero bytes that Ethernet puts after a short packet."
  ],
  "done_when": "All 12 tests in `DecapsulateTest` pass."
 },
 "drill": {
  "title": "Draw the frame from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write the layers of the `GET` frame from the outside in. For each, give its header size, the field that names the inside, and its pair of addresses. Then add the sizes.",
  "answer": {"lang": "text",
             "src": "Ethernet  14 bytes   EtherType 0x0800 = IPv4   MACs   box > gateway\nIPv4      20 bytes   protocol 6 = TCP          IPs    172.26.0.2 > 172.66.147.243\nTCP       32 bytes   port 80 = web server      ports  41614 > 80\nHTTP      74 bytes                             name   Host: example.com\ntotal    140 bytes, as tcpdump printed it\n"}
 },
 "recap": [
  "Each layer has its own address: a MAC on one link, an IP address across links, a port for one program, a name for people.",
  "Each layer puts a header in front, so the 74 bytes of curl leave as a frame of 140 bytes. Each header names the thing inside it.",
  "@@R2@@",
  "DNS, the TCP handshake and TLS took about 70% of one HTTPS request on the test Mac, and a reused connection skips all three.",
  "TCP cuts the data into packets and gives your code one stream of bytes with no message edges."
 ],
 "quiz": [
  {"q": "For a slow page, `curl -w` prints `dns 0.004  connect 0.030  tls 0.058  first byte 0.250`. How long did the request, the server work and the way back take?",
   "options": ["250 ms", "26 ms", "192 ms", "58 ms"],
   "answer": 2,
   "why": "Each number counts from the start. TLS was done at 58 ms, and the first byte came at 250 ms. So the last step took 192 ms, and 250 ms also counts the three waits."},
  {"q": "A packet goes from your laptop through three routers to a web server, and no box on the way changes addresses. What is the same when it arrives?",
   "options": ["The destination MAC address", "The destination IP address and port", "The source MAC address", "The TTL"],
   "answer": 1,
   "why": "Each router writes a new Ethernet header for the next link, so the two MACs change at each hop. Each router also lowers the TTL by one. The IP addresses and the ports go from end to end."},
  {"q": "A team says that its load balancer works at L4. What can it use to choose a server?",
   "options": ["The client IP address and port, and the destination port", "The path of the HTTP request, such as `/checkout`",
               "A header of the HTTP request with the user id", "The body of the request"],
   "answer": 0,
   "why": "L4 is the transport layer. An L4 load balancer sees IP addresses and ports, and passes the TCP connection on. The path, the headers and the body are at L7."},
  {"q": "A kernel gets a frame with EtherType `0x0800`, IP protocol `17` and destination port `53`. Where do the bytes go?",
   "options": ["To a program that waits for TCP on port 53", "To the web server, which gets each packet",
               "To the kernel, which reads the payload to find the protocol", "To the program that gets UDP on port 53, often a DNS server"],
   "answer": 3,
   "why": "Each header names the thing inside it: `0x0800` is IPv4, 17 is UDP, and port 53 picks the program. The kernel follows the fields and never reads the payload to guess."},
  {"q": "Your service writes a payment request of 4,000 bytes to a TCP socket, and `write()` returns. What do you know now?",
   "options": ["The other service got the payment", "The kernel has a copy of the bytes, and nothing more",
               "The bytes left in one packet", "The other service did one read of 4,000 bytes"],
   "answer": 1,
   "why": "`write()` copies the bytes into the kernel. TCP cuts them into packets of at most 1,448 bytes of data here, and the other side can read them in any number of parts. Only an answer from the other program says that the payment arrived."}
 ],
 "terms": [
  {"term": "MAC address", "plain": "The six-byte address of a network card. It works only on one link."},
  {"term": "IP address", "plain": "The address of a computer. It stays the same from end to end, across many links."},
  {"term": "Port", "plain": "A number that picks one program on a computer, such as 80 for a web server."},
  {"term": "Default gateway", "plain": "The router that gets each packet for another network."},
  {"term": "Encapsulation", "plain": "Each layer puts its header in front of the bytes of the layer above."},
  {"term": "MTU", "plain": "The largest payload of one frame on a link: 1,500 bytes on the Ethernet of the lab box."},
  {"term": "Round trip", "plain": "The time for a message to reach the other end and for its answer to come back."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why a call to the payments API takes 50 ms when the API says that it answers in 10 ms. Explain where the time goes, and what to change.",
  "answer": "Before the request leaves, the client waits for DNS, the TCP handshake and the TLS handshake, and each costs at least one round trip. On the test Mac, those three took about 70% of one HTTPS request. The API time is only the last part. If the client keeps a connection pool, later calls skip the three waits: 12 to 15 ms in place of 43 to 52 ms in the runs of this lesson."
 },
 "deeper": {
  "minutes": 6,
  "body": "Why tcpdump says that your TCP checksum is wrong: in the lab box, `ethtool -k eth0` printed `tx-checksumming: on`. The kernel leaves the TCP checksum for the card to finish, and tcpdump copies the packet before that. The IP checksum in the capture, `e531`, is complete: the lab computes the same value.\n\nThe same command printed `tcp-segmentation-offload: on`. So, in a large download, tcpdump on the sending side can show segments larger than the MTU. The card cuts them into frames below the place where tcpdump watches.\n\nOSI had seven layers. Layers 5 and 6 have no protocol of their own in the internet stack. QUIC, under HTTP/3, does the work of TCP and TLS in one protocol on UDP. Use the layer numbers as names, not as rules."
 },
 "sources": [
  {"title": "RFC 791: Internet Protocol", "url": "https://www.rfc-editor.org/rfc/rfc791.html"},
  {"title": "RFC 9293: Transmission Control Protocol", "url": "https://www.rfc-editor.org/rfc/rfc9293.html"},
  {"title": "tcpdump(1) man page", "url": "https://www.tcpdump.org/manpages/tcpdump.1.html"},
  {"title": "curl man page", "url": "https://curl.se/docs/manpage.html"}
 ]
}

L["sections"][2] = {"h": H2, "body": S2, "figure": FIG2, "refs": REFS2,
                    "try": {"title": T2, "minutes": 5, "steps": STEPS2, "code": TRY2, "expect": EXPECT2}}
L["recap"][2] = R2


def minutes(L):
    """130 words a minute for the parts, the try boxes, 3 a lab step, 1 a question, the drill, the video."""
    import re
    words = sum(len(re.sub(r"```.*?```", "", s["body"], flags=re.S).split()) for s in L["sections"])
    t = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) \
        + len(L["quiz"]) + 1 + L["drill"]["minutes"] + VIDEO_MIN
    return words, t


# the stage: the lesson in steps, at the top of the page (brief/gen/net01_stage.py), added by another agent
from net01_stage import STAGE
L["stage"] = STAGE

VIDEO_MIN = 4.5
words, t = minutes(L)
L["minutes"] = int(5 * round(t / 5))
out = ROOT / "content/lessons/net-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, words, "words", round(t, 1), "min ->", L["minutes"])
