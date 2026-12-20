"""Lesson net-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net11.py

The running example: the payments app asks a slow bank for several answers at once. In the lab the bank is
`H2Server.java` (labs/net/src/demo/java/sfz/net/l11/demo), which answers each request after 300 ms. Each number and
each output comes from a run on the test Mac (Apple M2 Max, lab box: Ubuntu 24.04, curl 8.5.0, tshark 4.2.2, OpenJDK
25.0.5.1; and Homebrew curl 8.23.0 on macOS for HTTP/3) or from a source that the text names. The runs are listed in
brief/retrofit/net-11.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/net/src"
RFC = "https://www.rfc-editor.org/rfc/"
BOX = "docker compose -f env/labbox.yml run --rm box"
DEMO = f"{lab}/demo/java/sfz/net/l11/demo/H2Server.java"


def bash(title, src, file=None):
    c = {"lang": "bash", "title": title, "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


# ------------------------------------------------------------------ part 1
S0 = """One HTTP/1.1 connection carries one request at a time. On the test Mac, 10 requests to a bank that takes 300 ms each took 3.06 to 3.10 seconds on one connection.

A request is plain text: a request line, header lines, an empty line, then the body. curl sent this to `H2Server.java` in the box below:

```http
GET /auth/1 HTTP/1.1
Host: 127.0.0.1:8080
User-Agent: curl/8.5.0
Accept: */*
```

The answer has the same shape, with a status line on top: `HTTP/1.1 200 OK`. RFC 9110 gives the meaning of methods, status codes and headers one time for all versions. Only the form on the wire changes: RFC 9112 for HTTP/1.1, RFC 9113 for HTTP/2, RFC 9114 for HTTP/3.

TCP gives a stream of bytes with no marks between messages. So the client finds the end of an answer from `Content-Length: 24`: the body ends 24 bytes after the empty line. Because the end is known, one connection can carry a second request. curl printed `Re-using existing connection` for the second request of the box.

But an answer has no label that names its request. So the answers come back in the order of the requests, and a client sends the next request only after the full answer. While the bank works 300 ms on one payment, nothing else moves on that connection. That is head-of-line blocking: the first in the line holds up each one behind it.

The only HTTP/1.1 fix is more connections. On the test Mac, the same 10 requests in parallel took 0.32 to 0.33 seconds, but curl opened 10 connections. Each extra connection pays its own TCP and TLS handshakes and its own small start of the congestion window. The figure also shows the HTTP/2 result of the next part: one connection, the same 0.32 seconds.

Next action: run the box, and write the time that you expect for 10 requests in a row."""

ROWS0 = [("HTTP/1.1, 1 connection", 3066, "3.07 s", "sky"), ("HTTP/1.1, 10 connections", 318, "0.32 s", "sky"),
         ("HTTP/2, 1 connection", 326, "0.33 s", "mint")]
L0 = ("Bar chart of seconds for 10 requests of 300 ms each: HTTP/1.1 on one connection 3.07, HTTP/1.1 on ten "
      "connections 0.32, HTTP/2 on one connection 0.33.")
FIG0 = figure(
    "Ten 300 ms requests on one HTTP/1.1 connection take ten times as long",
    "Seconds for 10 requests to `H2Server.java`, each answered after 300 ms. The run in the middle of three.",
    bars(ROWS0, 3300, L0, 0), bars(ROWS0, 3300, L0, 0, wide=False),
    "Three runs in the lab box on the test Mac: 3.06 to 3.10 s, 0.32 to 0.33 s, 0.32 to 0.33 s. Times change with the load of the computer.")

TRY0 = bash("in the lab box", """
java /labs/net/src/demo/java/sfz/net/l11/demo/H2Server.java > /tmp/h2.log &
until grep -q listening /tmp/h2.log 2>/dev/null; do sleep 0.2; done
curl -sv http://127.0.0.1:8080/auth/1 http://127.0.0.1:8080/auth/2 2>&1 | grep -E '^[<>] |^\\* (Re-using|Connected)|hello'
urls() { for i in $(seq 1 10); do echo "-o /dev/null http://127.0.0.1:8080/auth/$i"; done; }
conns() { grep -c ' from ' /tmp/h2.log; }
TIMEFORMAT='took %R s'
b=$(conns); time curl -s $(urls); echo "new connections: $(( $(conns) - b ))"
b=$(conns); time curl -s --parallel --parallel-max 10 --http1.1 $(urls); echo "new connections: $(( $(conns) - b ))"
""", DEMO)

# ------------------------------------------------------------------ part 2
S1 = """HTTP/2 gives each request a number, its stream, and cuts each message into frames that carry that number. So many requests share one connection, and the answers come back in any order.

Each frame starts with the same 9-byte header. It holds a length (3 bytes), a type (1), flags (1) and a stream id (4 bytes). The client numbers its streams 1, 3, 5. The receiver puts the frames of each stream back together. A slow answer no longer blocks the others, because the server sends each answer when it is ready.

The frame types that do the work:

1. HEADERS (type 1) carries the headers, and DATA (type 0) carries the body. The flag END_STREAM (0x1) marks the last frame of a stream.
2. SETTINGS (type 4) carries the limits of each side.
3. WINDOW_UPDATE (type 8) is flow control for each stream and for the connection. RFC 9113 starts each window at 65,535 bytes.
4. RST_STREAM cancels one stream, and GOAWAY closes the connection.

A frame carries at most 16,384 bytes unless the receiver allows more (RFC 9113). So a large body becomes many DATA frames, and a small answer can go between them.

Headers are compressed with HPACK (RFC 7541). Its static table numbers 61 common headers, so `:method: GET` is one byte. Its dynamic table keeps the headers already sent on this connection. On the test Mac, the first HEADERS frame of curl had 36 bytes of headers, and the next two had 12 bytes each.

In the box below, 10 parallel requests over HTTP/2 took 0.32 to 0.33 seconds on 1 connection, in three runs. In the capture, the three HEADERS frames left before any answer came back. The answers came back in the order 3, 1, 5: the order in which they were ready.

Over TLS, the client offers `h2` in the ALPN field of its ClientHello, and the server chooses. With no TLS, as in the box, curl starts HTTP/2 at once with `--http2-prior-knowledge`.

Next action: run the box, and find the stream number of each answer in the capture."""


def frame_wide():
    s = Svg(700, 150, "The 9-byte header of an HTTP/2 frame: length 3 bytes, type 1 byte, flags 1 byte, stream id 4 bytes. "
                      "The first HEADERS frame of the capture: length 36, type 1 HEADERS, flags END_STREAM and "
                      "END_HEADERS, stream 1.")
    s.text(350, 18, "the first HEADERS frame of the capture", "cap mute")
    x = 30
    for t, hue, w, a, b in [("00 00 24", "stone", 150, "length", "36 bytes follow"), ("01", "stone", 90, "type", "HEADERS"),
                            ("05", "stone", 90, "flags", "0x1 + 0x4"),
                            ("00 00 00 01", "acc", 170, "stream id", "stream 1"),
                            ("82 86 41 ...", "lilac", 140, "payload", "HPACK headers")]:
        s.card(x, 30, w - 8, 44, t, hue, "code")
        s.text(x + (w - 8) / 2, 98, a, "lbl")
        s.text(x + (w - 8) / 2, 118, b, "cap sm mute")
        x += w
    return s.svg()


def frame_phone():
    s = Svg(340, 300, "The 9-byte header of an HTTP/2 frame: length, type, flags and stream id, then the payload.")
    s.text(170, 16, "the first HEADERS frame", "cap mute")
    for i, (t, hue, a, b) in enumerate([("00 00 24", "stone", "length", "36 bytes follow"), ("01", "stone", "type", "HEADERS"),
                                        ("05", "stone", "flags", "0x1 + 0x4"),
                                        ("00 00 00 01", "acc", "stream id", "stream 1"),
                                        ("82 86 41 ...", "lilac", "payload", "HPACK headers")]):
        y = 28 + i * 54
        s.card(50, y, 130, 42, t, hue, "code")
        s.text(194, y + 18, a, "lbl", "start")
        s.text(194, y + 35, b, "cap sm mute", "start")
    return s.svg()


FIG1 = figure(
    "Each frame names its stream, so frames of many requests can share one connection",
    "The 9-byte frame header and the start of its payload, from the first request of the capture.",
    frame_wide(), frame_phone(),
    "The bytes are from the capture of the box below on the test Mac. The layout is from RFC 9113, section 4.1.")

TRY1 = bash("in the lab box", """
ss -ltn | grep -q ':8080 ' || { java /labs/net/src/demo/java/sfz/net/l11/demo/H2Server.java > /tmp/h2.log & }
until ss -ltn | grep -q ':8080 '; do sleep 0.2; done
urls() { for i in $(seq 1 10); do echo "-o /dev/null http://127.0.0.1:8080/auth/$i"; done; }
conns() { grep -c ' from ' /tmp/h2.log; }
TIMEFORMAT='took %R s'
b=$(conns); time curl -s --parallel --parallel-max 10 --http2-prior-knowledge $(urls); echo "new connections: $(( $(conns) - b ))"
tcpdump -i lo -nn --immediate-mode -w /tmp/h2.pcap 'tcp port 8080' 2>/dev/null &
sleep 1
curl -s --parallel --http2-prior-knowledge http://127.0.0.1:8080/auth/1 http://127.0.0.1:8080/auth/2 http://127.0.0.1:8080/auth/3
sleep 1; kill %%
tshark -r /tmp/h2.pcap -d tcp.port==8080,http2 -Y http2 -T fields -e frame.number -e tcp.srcport -e frame.len -e _ws.col.Info 2>/dev/null
""", DEMO)

# ------------------------------------------------------------------ part 3 (the video "http-versions" sits here)
S2 = """HTTP/2 removed head-of-line blocking from HTTP, and kept it in TCP. One lost segment makes each request on the connection wait, also a request whose own bytes arrived.

TCP promises one ordered stream of bytes. When a segment goes missing, the receiver keeps the segments after the hole, and asks again with duplicate ACKs. It gives the program nothing past the hole until the resent segment fills it.

Put three HTTP/2 streams on one connection. The server sends the answer of one stream, then the second, then the third. The first segment is lost. The other two answers arrive whole, and the kernel of the receiver holds them anyway. To TCP they are later bytes of the same stream. RFC 9113 says it in its introduction: TCP head-of-line blocking is not addressed by HTTP/2.

The box below makes the loss on purpose, in Linux on the test Mac. Loopback gets 50 ms of delay each way with `tc netem`. The server answers with 1,000 bytes after 300 ms, and iptables drops one answer segment one time. Three runs gave this:

1. HTTP/2, nothing lost: each request took 0.51 to 0.53 seconds.
2. HTTP/2, one segment lost: all three requests were late by the same amount, 95 to 124 ms.
3. HTTP/1.1 on three connections, one segment lost: one request was 326 to 347 ms late, and the other two were on time.

Why was the lone HTTP/1.1 request so late? Its answer was the only segment on its connection. No later segment came to trigger duplicate ACKs, so the sender waited for its retransmission timer. On HTTP/2, the segments of the other streams made the duplicate ACKs, and the resend came sooner.

So which version is better under loss? HTTP/2 makes each loss hit each request in flight. HTTP/1.1 limits a loss to one request, but that request can wait longer, and each connection pays its own handshakes. Measure your own traffic under loss, not on a clean office network. Inside one data center, a round trip is short and a loss costs little, so one HTTP/2 connection is a good default between services.

Next action: run the box, and guess which requests are late before you read it."""

ROWS2 = [("HTTP/2, request a", 124, "+124 ms", "sky"), ("HTTP/2, request b", 124, "+124 ms", "sky"),
         ("HTTP/2, request c", 124, "+124 ms", "sky"), ("HTTP/1.1, request a", 347, "+347 ms", "peach"),
         ("HTTP/1.1, request b", 0, "on time", "peach"), ("HTTP/1.1, request c", 0, "on time", "peach")]
L2 = ("Bar chart of the delay of each request after one lost segment: over HTTP/2, requests a, b and c are each 124 ms "
      "late. Over HTTP/1.1 with three connections, request a is 347 ms late, and b and c are on time.")
FIG2 = figure(
    "One lost segment made all three HTTP/2 requests late, and one HTTP/1.1 request",
    "The delay of each request after one lost segment, against the same run with no loss. One run of three.",
    bars(ROWS2, 380, L2, 2), bars(ROWS2, 380, L2, 2, wide=False),
    "Run 3 of the box below, in Linux on the test Mac with 50 ms each way. In three runs: HTTP/2 +95 to +124 ms, HTTP/1.1 +326 to +347 ms.")

TRY2 = bash("in the lab box", """
ip link set lo mtu 1500
tc qdisc add dev lo root netem delay 50ms
java /labs/net/src/demo/java/sfz/net/l11/demo/H2Server.java 8080 300 1000 > /tmp/h2.log &
until grep -q listening /tmp/h2.log 2>/dev/null; do sleep 0.2; done
fetch() { curl -s --parallel "$@" -w '  %{url_effective}  %{time_total} s\\n' \\
  -o /dev/null http://127.0.0.1:8080/a -o /dev/null http://127.0.0.1:8080/b -o /dev/null http://127.0.0.1:8080/c; }
lose1() { iptables -A INPUT -p tcp --sport 8080 -m string --string 'hello from' --algo bm -m statistic --mode nth --every 1000 --packet 0 -j DROP; }
fetch --http2-prior-knowledge > /dev/null
for v in --http2-prior-knowledge --http1.1; do
  echo "$v, nothing lost"; fetch $v
  echo "$v, one segment lost"; lose1; fetch $v; iptables -F INPUT
done
""", DEMO)

# ------------------------------------------------------------------ part 4
S3 = """HTTP/3 runs on QUIC, a transport over UDP in which each stream has its own byte order. A lost packet holds up only the streams whose data it carried.

QUIC (RFC 9000) does in a library what TCP does in the kernel: packet numbers, acknowledgements, resends, and congestion control (RFC 9002). The lesson on UDP built the first three by hand. The difference is the streams. RFC 9000 makes each stream an ordered byte stream of its own, placed in order by its stream id and offset. So the answer of stream 3 goes to the program while stream 1 waits for its resend. HTTP/3 (RFC 9114) is HTTP on those streams, with headers compressed by QPACK.

QUIC also carries TLS 1.3 inside its first packets (RFC 9001). So the transport handshake and the TLS handshake share one round trip. Homebrew curl 8.23.0 on the test Mac fetched `cloudflare-quic.com` three times with each version:

1. HTTP/1.1 and HTTP/2 over TCP: TLS ended 14 to 20 ms after the TCP connect.
2. HTTP/3 over QUIC: TLS ended 0.8 to 1.6 ms after the QUIC connect.

These times are over the internet, so yours depend on your network.

QUIC names a connection by connection IDs in each packet, not by the two addresses and two ports. RFC 9000 uses this for connection migration: a phone that moves from Wi-Fi to a mobile network can keep the connection. QUIC also encrypts most of its header, so a box on the path reads less of it.

A client learns that a server speaks HTTP/3 from an `Alt-Svc` header on an earlier answer. On the test Mac, the HTTP/2 answer of `cloudflare-quic.com` had `alt-svc: h3=":443"; ma=86400`. The curl 8.5.0 of the lab box has no HTTP/3, and the JDK 25 HttpClient has none either. JEP 517 adds HTTP/3 to the HttpClient in JDK 26, with `HttpClient.Version.HTTP_3`.

Between services in one data center, loss is rare and a pooled connection lives long. There HTTP/2, or a pool of HTTP/1.1 connections, is enough. HTTP/3 helps most between phones and the servers nearest to them.

Next action: run the box, and read the `alt-svc` line of the answer."""


def lanes(quic):
    def draw(s, x, y):
        if quic:
            s.card(x + 6, y + 4, 150, 34, "pkt 1: stream 1", "stone")
            s.card(x + 176, y + 4, 138, 34, "lost: waits", "stone")
            s.card(x + 6, y + 50, 150, 34, "pkt 2: stream 3", "lilac")
            s.card(x + 176, y + 50, 138, 34, "to the program", "mint")
            s.line(x + 158, y + 67, x + 172, y + 67, "ln", True)
            s.card(x + 6, y + 96, 150, 34, "pkt 3: stream 5", "lilac")
            s.card(x + 176, y + 96, 138, 34, "to the program", "acc")
            s.line(x + 158, y + 113, x + 172, y + 113, "ln", True)
            s.text(x + 160, y + 152, "a byte order for each stream", "cap mute")
        else:
            s.card(x + 6, y + 4, 150, 34, "seg 1: stream 1", "stone")
            s.card(x + 176, y + 4, 138, 34, "lost: hole", "stone")
            s.card(x + 6, y + 50, 150, 34, "seg 2: stream 3", "lilac")
            s.card(x + 176, y + 50, 138, 34, "held by TCP", "stone")
            s.line(x + 158, y + 67, x + 172, y + 67, "ln", True)
            s.card(x + 6, y + 96, 150, 34, "seg 3: stream 5", "lilac")
            s.card(x + 176, y + 96, 138, 34, "held by TCP", "stone")
            s.line(x + 158, y + 113, x + 172, y + 113, "ln", True)
            s.text(x + 160, y + 152, "one byte order for all", "cap mute")
    return draw


L3 = ("Two versions of one loss. Over TCP with HTTP/2, segment 1 is lost, and TCP holds segments 2 and 3 of streams 3 "
      "and 5. Over QUIC with HTTP/3, packet 1 is lost, and packets 2 and 3 go to the program; only stream 1 waits.")
V3 = [("HTTP/2 over TCP", lanes(False)), ("HTTP/3 over QUIC", lanes(True))]
FIG3 = figure(
    "Over QUIC, a lost packet holds up only its own stream",
    "The same three answers and the same lost first packet, in two transports.",
    compare(L3, 162, *V3), compare(L3, 162, *V3, wide=False),
    "The TCP side is the lab run of part 3. The QUIC side follows RFC 9000, section 2.2; it was not run in the lab.")

TRY3 = bash("in the lab box", """
curl --http3 https://cloudflare-quic.com/ 2>&1 | head -1
curl -sI https://cloudflare-quic.com/ | grep -i -E '^(HTTP|alt-svc)'
""")

E0 = """From one run:

```text
* Connected to 127.0.0.1 (127.0.0.1) port 8080
> GET /auth/1 HTTP/1.1
> Host: 127.0.0.1:8080
> User-Agent: curl/8.5.0
> Accept: */*
>
< HTTP/1.1 200 OK
< Content-Type: text/plain
< Content-Length: 24
<
hello from connection 1
* Re-using existing connection with host 127.0.0.1
> GET /auth/2 HTTP/1.1
...
hello from connection 1
took 3.101 s
new connections: 1
took 0.326 s
new connections: 10
```

The second request used the same connection, after the first answer. Ten requests in a row took ten times 300 ms. In parallel they took one 300 ms, with 10 connections. In two more runs: 3.063 and 3.066 s, then 0.318 and 0.316 s."""

E1 = """From one run (bash prints the time before the capture):

```text
took 0.328 s
new connections: 1
hello from stream 3
hello from stream 1
hello from stream 5
4	38174	130	Magic, SETTINGS[0], WINDOW_UPDATE[0]
6	38174	111	HEADERS[1]: GET /auth/1
8	38174	87	HEADERS[3]: GET /auth/2
10	38174	87	HEADERS[5]: GET /auth/3
12	8080	81	SETTINGS[0]
14	8080	75	SETTINGS[0]
16	38174	75	SETTINGS[0]
18	8080	94	HEADERS[3]: 200 OK
19	8080	95	DATA[3] (text/plain)
21	8080	94	HEADERS[1]: 200 OK
22	8080	95	DATA[1] (text/plain)
24	8080	94	HEADERS[5]: 200 OK
25	8080	95	DATA[5] (text/plain)
```

Ten requests used one connection. The three HEADERS frames left before any answer. The first is 111 bytes on the wire and the next two are 87, because HPACK already knew their headers. The answers came back in the order that they were ready. Your order can be different."""

E2 = """From run 3 of three:

```text
--http2-prior-knowledge, nothing lost
  http://127.0.0.1:8080/a  0.517231 s
  http://127.0.0.1:8080/b  0.517198 s
  http://127.0.0.1:8080/c  0.517205 s
--http2-prior-knowledge, one segment lost
  http://127.0.0.1:8080/a  0.640814 s
  http://127.0.0.1:8080/b  0.640702 s
  http://127.0.0.1:8080/c  0.640711 s
--http1.1, nothing lost
  http://127.0.0.1:8080/a  0.535390 s
  http://127.0.0.1:8080/b  0.535304 s
  http://127.0.0.1:8080/c  0.535292 s
--http1.1, one segment lost
  http://127.0.0.1:8080/b  0.528338 s
  http://127.0.0.1:8080/c  0.528340 s
  http://127.0.0.1:8080/a  0.882368 s
```

With no loss, each request takes about 0.52 s: two round trips of 100 ms plus 300 ms of the server. Over HTTP/2, one lost segment made all three requests late by the same amount. Over HTTP/1.1, the loss hit one connection and one request. In the other two runs, the late HTTP/1.1 request was `c`. This ran in Linux on the test Mac."""

E3 = """From one run:

```text
curl: option --http3: the installed libcurl version doesn't support this
HTTP/2 200
alt-svc: h3=":443"; ma=86400
```

The curl of Ubuntu 24.04 has no HTTP/3. Its HTTP/2 answer still has the offer: `h3=":443"` is HTTP/3 on UDP port 443, and `ma=86400` lets the client keep that for 86,400 seconds."""

L = {
 "id": "net-11",
 "format": 2,
 "title": "HTTP/1.1, HTTP/2 and HTTP/3 over QUIC",
 "minutes": 55,
 "goal": "By the end, you can say why one HTTP/1.1 connection carries one request at a time, and read the frames of HTTP/2. You can measure what one lost segment does to each version. You can also say when HTTP/3 over QUIC helps.",
 "before": [
  {"id": "net-08", "idea": "TCP resends a lost segment fast after duplicate ACKs, or after a timer when no later segment arrives."},
  {"id": "net-10", "idea": "The ClientHello carries ALPN, so the TLS handshake also picks the HTTP version."}
 ],
 "warmup": {
  "q": "The payments app sends 10 requests to a bank that answers each one after 300 ms. All 10 go over one HTTP/1.1 connection. About when does the last answer arrive?",
  "options": ["After about 0.3 s, because the open connection lets the requests overlap", "After about 3 s",
              "After about 0.03 s, because the connection is already open", "It depends only on the speed of the network"],
  "answer": 1,
  "why": "On the test Mac, the 10 requests took 3.06 to 3.10 seconds on one connection. An answer has no label that names its request, so the client sends the next request after the full answer. An open connection saves the handshake, not the wait."
 },
 "sections": [
  {"h": "HTTP/1.1: plain text, and one request at a time on each connection", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 9112: HTTP/1.1", "url": RFC + "rfc9112.html", "kind": "docs"},
            {"title": "RFC 9110: HTTP Semantics", "url": RFC + "rfc9110.html", "kind": "docs"}],
   "try": {"title": "Time ten requests on HTTP/1.1", "minutes": 4,
    "steps": [f"From the `labs` folder, open the lab box: `{BOX}`.",
              "Run the first three lines. They start `H2Server.java` and send two requests with `-v`.",
              "Run the rest. Guess both times and both connection counts first."],
    "code": TRY0, "expect": E0}},
  {"h": "HTTP/2: numbered streams let many requests share one connection", "body": S1, "figure": FIG1,
   "refs": [{"title": "RFC 9113: HTTP/2", "url": RFC + "rfc9113.html", "kind": "docs"},
            {"title": "RFC 7541: HPACK", "url": RFC + "rfc7541.html", "kind": "docs"}],
   "try": {"title": "Send ten requests over HTTP/2, and capture three", "minutes": 4,
    "steps": ["In the same lab box, run the box. The first line starts the server only if port 8080 is free.",
              "Guess the time and the number of connections for 10 parallel requests over HTTP/2.",
              "Read the capture. Find the three HEADERS frames and the order of the answers."],
    "code": TRY1, "expect": E1}},
  {"h": "One lost packet makes every HTTP/2 request wait", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 9113: HTTP/2, section 1", "url": RFC + "rfc9113.html", "kind": "docs"}],
   "try": {"title": "Drop one segment and time three requests", "minutes": 5,
    "steps": [f"Open a new lab box: `{BOX}`. It has the NET_ADMIN right that `tc` and `iptables` need.",
              "Run the first four lines: 50 ms each way on loopback, and a server that answers 1,000 bytes.",
              "Run the rest. Guess which requests are late over HTTP/2 and over HTTP/1.1."],
    "code": TRY2, "expect": E2}},
  {"h": "HTTP/3: QUIC gives every stream its own order, on top of UDP", "body": S3, "figure": FIG3,
   "refs": [{"title": "RFC 9000: QUIC", "url": RFC + "rfc9000.html", "kind": "docs"},
            {"title": "RFC 9114: HTTP/3", "url": RFC + "rfc9114.html", "kind": "docs"},
            {"title": "JEP 517: HTTP/3 for the HTTP Client API", "url": "https://openjdk.org/jeps/517", "kind": "docs"}],
   "try": {"title": "Ask for HTTP/3, and read the offer", "minutes": 3,
    "steps": ["In the lab box, run the first line. It asks the curl of the box for HTTP/3.",
              "Run the second line, and read the `alt-svc` header of the HTTP/2 answer.",
              "On a Mac with Homebrew curl, run `/opt/homebrew/opt/curl/bin/curl --http3-only -sI https://cloudflare-quic.com/`."],
    "code": TRY3, "expect": E3}}
 ],
 "analogy": "Think of the baggage belt at an airport. The bags of many passengers ride one belt in one line. If one bag jams at the start, the belt stops, and your bag waits behind it, also when it is already off the plane. The belt is one TCP connection, a bag is a segment, and each passenger is an HTTP/2 stream. QUIC gives each passenger a belt of its own.\n\nThe picture breaks in one place. A jammed bag on a belt stays a jam. TCP resends the lost segment, and then the belt runs again at once with each bag that waited.",
 "in_your_world": "You meet this in each service that calls another over HTTP. A gRPC client uses one HTTP/2 connection with many streams, so a lossy link slows each call on it at once. A Java `HttpClient` speaks HTTP/2 when the server offers `h2` in ALPN. On a phone network, measure your p99 under loss before you move all calls to one connection.",
 "mistake": "The usual mistake is to test the HTTP version on a clean office network and to conclude that HTTP/2 is always faster. With no loss, the lab showed no difference worth naming. With one lost segment, each HTTP/2 request on the connection waited. The fix: test under loss with `tc netem`, and count the requests that a single loss delays.",
 "compare": {
  "title": "The same request in HTTP/1.1 and in HTTP/2",
  "a": {"label": "HTTP/1.1", "lang": "text", "title": "text, as curl -v printed it",
        "src": "GET /auth/1 HTTP/1.1\nHost: 127.0.0.1:8080\nUser-Agent: curl/8.5.0\nAccept: */*\n(empty line: the end of the request)\n\nthe next request waits for the full answer"},
  "b": {"label": "HTTP/2", "lang": "text", "title": "one HEADERS frame, from the capture",
        "src": "00 00 24       length 36\n01             type 1: HEADERS\n05             flags: END_STREAM + END_HEADERS\n00 00 00 01    stream 1\n82 86 41 ...   :method GET, :scheme http, :authority ...\n\nthe next request goes on stream 3 at once"},
  "note": "The meaning is the same: RFC 9110 defines it for each version. HTTP/1.1 marks the end with an empty line, so a connection is read in order. HTTP/2 gives each frame a length and a stream number, so frames of many requests can share the connection. In the capture, the next two HEADERS frames had 12 bytes of headers each, because HPACK knew their headers."
 },
 "worked": {
  "title": "Read the HTTP/2 frames of the capture",
  "steps": [
   {"say": "Take the first data of the client. It starts with the 24-byte preface that tshark calls Magic, then a SETTINGS frame.", "lang": "text",
    "code": "4   38174   130   Magic, SETTINGS[0], WINDOW_UPDATE[0]\n\nstream 0 = the connection itself: SETTINGS and WINDOW_UPDATE are for the full connection"},
   {"say": "Read the three requests. Each HEADERS frame has its own odd stream number, and the three go out before any answer.", "lang": "text",
    "code": "6    HEADERS[1]: GET /auth/1    36 bytes of headers\n8    HEADERS[3]: GET /auth/2    12 bytes (HPACK dynamic table)\n10   HEADERS[5]: GET /auth/3    12 bytes"},
   {"say": "Read the answers. Each one is a HEADERS frame and a DATA frame with the stream number of its request, in the order that the server finished.", "lang": "text",
    "code": "18   HEADERS[3]: 200 OK\n19   DATA[3]\n21   HEADERS[1]: 200 OK\n22   DATA[1]\n24   HEADERS[5]: 200 OK\n25   DATA[5]"}
  ]
 },
 "lab": {
  "title": "An HTTP/2 frame decoder and a head-of-line blocking model",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l11/Http2Frames.kt", f"{lab}/main/kotlin/sfz/net/l11/HolModel.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l11.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 failed.",
   "In `Http2Frames.kt`, write `decode`: skip the preface, then read 9-byte headers and payloads until the bytes end.",
   "Write `header`: the same layout, written in place of read.",
   "In `HolModel.kt`, write `arrival`, then `tcp` and `quic`.",
   "Run the tests until all 13 pass."
  ],
  "hints": [
   "The length is 24 bits: `(u8(at) shl 16) or (u8(at + 1) shl 8) or u8(at + 2)`. Mask the stream id with `0x7FFF_FFFF`.",
   "Check that the full payload is there before you slice it: `require(start + length <= bytes.size)`.",
   "In the model, TCP delivers a packet at the running maximum of all arrivals so far. QUIC keeps that maximum for each stream."
  ],
  "done_when": "All 13 tests in `Http2CodecTest` and `HolModelTest` pass."
 },
 "drill": {
  "title": "Decode one HTTP/2 frame header by hand",
  "minutes": 5,
  "prompt": "Close the lesson. Decode the 9 bytes `00 00 04 08 00 00 00 00 03`: the length, the type, the flags and the stream id. Say what the frame does. Then compare with the answer.",
  "answer": {"lang": "text", "src": "00 00 04      length 4: a 4-byte payload follows\n08            type 8: WINDOW_UPDATE\n00            no flags\n00 00 00 03   stream 3\n\nThe receiver gives stream 3 more room: the 4-byte payload is the increment of its flow-control window.\n"}
 },
 "recap": [
  "One HTTP/1.1 connection carries one request at a time, so 10 requests of 300 ms took 3 seconds on one connection.",
  "HTTP/2 cuts each message into frames with a stream number, so many requests share one connection.",
  "One lost TCP segment made each HTTP/2 request on the connection late, and only one HTTP/1.1 request.",
  "QUIC gives each stream its own byte order and puts TLS in its first packets, and HTTP/3 runs on it."
 ],
 "quiz": [
  {"q": "A phone app sends 6 requests over one HTTP/2 connection, and one TCP segment is lost. Which requests can wait?",
   "options": ["Only the request whose data was in the lost segment", "Each request with data after the hole",
               "None, because HTTP/2 resends the frame on another stream", "All 6, because the connection closes"],
   "answer": 1,
   "why": "TCP gives the program nothing past a hole. In the lab, all three HTTP/2 requests were late by the same amount after one loss. A request whose data came before the hole is not late. \"Only the request whose data was lost\" describes HTTP/3 over QUIC."},
  {"q": "In the capture, the first HEADERS frame has 36 bytes of headers, and the next two have 12 each. Why?",
   "options": ["HPACK keeps the headers sent before on the connection, and refers to them", "curl left out the headers that it sent before",
               "The later frames use gzip", "The server asked for fewer headers"],
   "answer": 0,
   "why": "Each request still sends each header. The dynamic table of HPACK keeps the headers of the first request, so the next requests send short references. That table belongs to one connection, so the decoder must see each frame in order."},
  {"q": "A phone with an open HTTP/3 connection moves from Wi-Fi to the mobile network and gets a new IP address. What can occur?",
   "options": ["The connection breaks, as a TCP connection does", "The connection continues only behind the same NAT",
               "The connection can continue, because QUIC names it by connection IDs", "A new TLS handshake runs on the same connection"],
   "answer": 2,
   "why": "A TCP connection is its two addresses and two ports, so a new address means a new connection. RFC 9000 names a QUIC connection by connection IDs in each packet, and uses them for connection migration."},
  {"q": "Ten requests of 300 ms run in parallel over HTTP/1.1 and take 0.32 s. What did that cost?",
   "options": ["Nothing, because HTTP/1.1 can overlap requests on one connection", "Ten connections, each with its own handshakes",
               "A second server", "One connection with ten streams"],
   "answer": 1,
   "why": "The box counted 10 new connections. HTTP/1.1 has no stream numbers, so parallel requests need parallel connections. HTTP/2 got the same 0.32 s on one connection."},
  {"q": "In the box with one lost segment, the lone HTTP/1.1 request was about 330 ms late, and the HTTP/2 requests about 120 ms. Why the difference?",
   "options": ["HTTP/1.1 sends larger segments", "On HTTP/1.1 no later segment came to trigger a fast resend, so the sender waited for its timer",
               "HTTP/2 resends lost frames itself", "The HTTP/1.1 server was slower"],
   "answer": 1,
   "why": "A fast resend needs duplicate ACKs, and those need later segments. The lone answer was the only segment on its connection, so the retransmission timer had to fire. On HTTP/2, the segments of the other streams made the duplicate ACKs.",
   "from": "net-08"}
 ],
 "terms": [
  {"term": "Head-of-line blocking", "plain": "The first item in a line holds up each item behind it."},
  {"term": "Stream (HTTP/2)", "plain": "One request and its answer, with a number on each of its frames."},
  {"term": "Frame", "plain": "A piece of an HTTP/2 message with a 9-byte header: length, type, flags, stream id."},
  {"term": "HPACK", "plain": "The header compression of HTTP/2, with a static table and a table for each connection."},
  {"term": "QUIC", "plain": "A transport over UDP with its own streams, each in its own byte order, and TLS 1.3 inside."},
  {"term": "Alt-Svc", "plain": "A header that tells the client that the server also speaks HTTP/3, and where."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to move all mobile traffic to one HTTP/2 connection, \"because HTTP/2 is always faster\". Explain what the lab showed, and what you suggest.",
  "answer": "HTTP/2 lets many requests share one connection, and with no loss it matched ten HTTP/1.1 connections on one. But TCP gives one byte order for all streams. In the lab, one lost segment made each of the three HTTP/2 requests late by about 120 ms. On HTTP/1.1, only one request was late, but by about 330 ms, because it had to wait for a timer. A phone network loses packets, so I suggest that we measure under loss with tc netem. HTTP/3 over QUIC removes the shared byte order, where the client supports it."
 },
 "deeper": {
  "minutes": 10,
  "body": "Flow control in two places. HTTP/2 has a window for each stream and one for the connection, both 65,535 bytes at the start (RFC 9113). TCP has its own receive window under it. A slow reader on one stream can fill its stream window, and the other streams go on.\n\nQPACK. HPACK needs its header blocks in order, which TCP gives. QUIC streams arrive in any order, so QPACK sends its table updates on a separate stream. Source: RFC 9204.\n\nThe lesson \"Production networking: load balancers, timeouts, retries and pools\" starts from here. With each HTTP version, a program must open, reuse and close its connections."
 },
 "sources": [
  {"title": "RFC 9110: HTTP Semantics", "url": RFC + "rfc9110.html"},
  {"title": "RFC 9113: HTTP/2", "url": RFC + "rfc9113.html"},
  {"title": "RFC 9000: QUIC", "url": RFC + "rfc9000.html"},
  {"title": "RFC 9114: HTTP/3", "url": RFC + "rfc9114.html"},
  {"title": "JEP 517: HTTP/3 for the HTTP Client API", "url": "https://openjdk.org/jeps/517"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/net11_stage.py)
from net11_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/net-11.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
