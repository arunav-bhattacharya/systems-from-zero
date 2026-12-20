"""Lesson net-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net07.py

The running example: a card reader sends `AUTH 4242 100.00` over TCP to an echo server on port 9000, and a payments
program opens a new connection for each payment to the bank. Each number and each output in the text comes from a run
in the lab box (env/labbox.yml, Linux 6.12 linuxkit in Docker on the test Mac, Apple M2 Max), from the lab tests, or
from a source that the text names. The runs are listed in brief/retrofit/net-07.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/net/src"
read = lambda p: (ROOT / p).read_text()


def sh(title, src):
    """The shell commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


BOX = "docker compose -f env/labbox.yml run --rm box"
RFC = "https://www.rfc-editor.org/rfc/"
SYSCTL = "https://docs.kernel.org/networking/ip-sysctl.html"

# ------------------------------------------------------------------ part 1 (the video "tcp-handshake" sits here)
S0 = """Before the first byte of data, the two kernels swap three segments: SYN, SYN-ACK and ACK. Each side gives its initial sequence number, and each side confirms the number of the other.

The example of this lesson is a card reader that sends `AUTH 4242 100.00` over TCP to an echo server on port 9000. The box records the full connection in the lab box. One TCP packet is a segment.

TCP numbers each byte, not each message. An ACK number means "I have each byte before this number". So both sides must agree where the numbers start.

Why not start at 0? A segment of an old connection can wait in a router queue and arrive late. If a new connection between the same two ports also starts at 0, the old bytes fit into it, and one payment counts two times.

So each side picks its own initial sequence number (ISN). RFC 9293 suggests a clock that ticks each 4 microseconds, plus a keyed hash of the addresses, the ports and a secret. An outsider cannot guess it, so an outsider cannot put bytes into the connection.

The handshake of the box, on the test Mac:

1. SYN: the client says "my bytes start after 4230148852".
2. SYN-ACK: the server says "the next byte that I expect from you is 4230148853, and my bytes start after 3745111724".
3. ACK: the client says "the next byte that I expect from you is 3745111725".

A SYN uses one sequence number, so the ACK is the ISN plus 1. The 17 bytes of `AUTH 4242 100.00` then used 4230148853 to 4230148869, and the server answered `ack 4230148870`.

The connection is these numbers, kept in the two kernels. No wire belongs to it.

The cost is one round trip before the first byte of data. On the loopback card of the lab box, the SYN-ACK came 40 microseconds after the SYN. To a bank with a round trip of 70 ms, each new connection waits 70 ms first.

Next action: start the lab box, and run the box below."""

def fig0(wide):
    return sequence(
        "Sequence of two parties. The card reader sends SYN with seq 4230148852. The echo server sends SYN-ACK with seq "
        "3745111724 and ack 4230148853. The reader sends ACK 3745111725, and both sides are ESTABLISHED. Then the reader "
        "sends 17 bytes, and the server sends ACK 4230148870.",
        [(("Card reader: client", "Reader"), "sky"), (("Echo server, port 9000", "Server"), "mint")],
        [("call", 0, 1, ("SYN  seq 4230148852", "SYN 4230148852")),
         ("reply", 1, 0, ("SYN-ACK  seq 3745111724  ack 4230148853", "SYN-ACK, ack …853")),
         ("call*", 0, 1, ("ACK  3745111725", "ACK …725")),
         ("note", 0, "ESTABLISHED", "stone"),
         ("call", 0, 1, ("17 bytes  AUTH 4242 100.00", "17 bytes")),
         ("reply", 1, 0, ("ACK  4230148870", "ACK …870"))], wide=wide)

FIG0 = figure(
    "Three segments swap two sequence numbers before the first byte of data",
    "The first five segments of the capture of the box, from the top to the bottom.",
    fig0(True), fig0(False),
    "Captured on the loopback card of the lab box on the test Mac. Each run picks new numbers.")

TRY0 = sh("in the lab box", r"""
socat TCP-LISTEN:9000,fork,reuseaddr SYSTEM:cat &
tcpdump -i lo -nn -S --immediate-mode -w /tmp/tcp.pcap 'tcp port 9000' 2>/dev/null &
sleep 1
echo 'AUTH 4242 100.00' | nc -N 127.0.0.1 9000
ss -tan '( sport = :9000 or dport = :9000 )'
sleep 1; kill %2; wait %2
tcpdump -r /tmp/tcp.pcap -nn -S
""")

# ------------------------------------------------------------------ part 2
S1 = """The kernel of the server finishes each handshake alone, and puts the new connection in the accept queue. The program gets it later with `accept()`. So `connect()` on the client can return before the server program knows about the connection.

A server program makes its socket with three calls:

1. `socket()` makes a socket.
2. `bind()` claims a port, such as 9000.
3. `listen()` tells the kernel to answer SYNs for that port.

`accept()` then takes one finished connection off the queue and gives the program a new socket for it. So a server has one listening socket for each port, and one connected socket for each client.

The kernel tells the connections apart by four numbers: the address and port of the client, and the address and port of the server. This 4-tuple names the connection. Two connections can share three of the numbers, never all four.

`States.java` shows the queue. On the test Mac, after step 2, `connect()` returned, and `ss` showed the listening socket with `Recv-Q 1`: one connection waited for `accept()`. Two ESTAB sockets already existed, one for each end. After `accept()`, in step 3, `Recv-Q` was 0 again.

The number that a program gives to `listen()`, the backlog, limits the queue. `ss` showed `Send-Q 50`, the default of a Java `ServerSocket`. Linux caps the backlog at `net.core.somaxconn`, which was 4096 in the lab box. If a program stops calling `accept()` and the queue fills, the kernel stops answering new SYNs, and clients see slow connects with no clear error. Not measured; the source is the Linux docs of `somaxconn` and `listen(2)`.

A client calls `connect()`. Its kernel picks an ephemeral port, sends the SYN, and the socket goes to SYN-SENT. `connect()` returns when the SYN-ACK arrives and the kernel sends the last ACK.

Next action: run `States.java`, and read `Recv-Q` of the LISTEN line after step 2."""

def fig1(wide):
    return sequence(
        "Sequence of three parties. The client sends SYN to the server kernel, which answers SYN-ACK, and the client "
        "sends ACK. connect returns on the client. The connection waits in the accept queue, Recv-Q 1. Later the server "
        "program calls accept and gets a new socket.",
        [(("Client program", "Client"), "sky"), (("Server kernel", "Kernel"), "stone"), (("Server program", "Server"), "mint")],
        [("call", 0, 1, "SYN"),
         ("reply", 1, 0, "SYN-ACK"),
         ("call", 0, 1, "ACK"),
         ("note", 0, ("connect() returns", "connected"), "stone"),
         ("note", 1, ("accept queue: Recv-Q 1", "queue: 1"), "acc"),
         ("call", 2, 1, ("accept()", "accept()")),
         ("reply", 1, 2, ("a new socket", "socket"))], wide=wide)

FIG1 = figure(
    "connect() returns before the server program calls accept()",
    "One connection of `States.java`, from the top to the bottom. The program of the server is not in the handshake.",
    fig1(True), fig1(False),
    "Steps 2 and 3 of `States.java` in the lab box on the test Mac: `Recv-Q 1` on the LISTEN line, then 0.")

TRY1 = {"lang": "bash", "title": "in the lab box", "src": "java /labs/net/src/demo/java/sfz/net/l07/demo/States.java\n",
        "file": f"{lab}/demo/java/sfz/net/l07/demo/States.java"}

# ------------------------------------------------------------------ part 3
S2 = """Read the time and the error of a failed connect: each kind of failure points to a different place. Refused comes at once, a timeout comes at the end of your timeout, and no route comes after about 3 seconds.

`Connect.java` connects four times with a 5-second timeout. In the lab box on the test Mac, three runs gave:

1. Port 9000, where the echo server listens: connected in 0 to 1 ms.
2. Port 9001, where nothing listens: `ConnectException: Connection refused` in 0 ms. The kernel answered the SYN with an RST, a reset. The machine is up and the network works: the program is not on that port.
3. Port 9002, where a firewall rule drops each packet: `SocketTimeoutException: Connect timed out` after 5,006 to 5,011 ms. No answer came, so the kernel sent the SYN again at gaps of about 1 second. A dead machine, a firewall and a wrong route all look the same from the client.
4. An address on the own link of the box where no machine is: `NoRouteToHostException` after 3,065 to 3,098 ms. Before it sent a SYN, the kernel asked three times with ARP who has the address, and nobody answered.

With no timeout of its own, a connect to the dropped port failed after 134.9 seconds in three runs. The SYNs left at gaps of 1 second at first, then of 2, 4, 8 and 16 seconds. The Linux docs give about 131 seconds for the default `tcp_syn_retries` of 6.

So a timeout tells you only that nothing answered. A refused connect tells you that the machine answered. Set a connect timeout in each client, and log the kind of the error.

Next action: predict the time of each of the four connects, and then run the box."""

FIG2 = figure(
    "A refused connect fails at once, and a dropped SYN waits for the full timeout",
    "Time until `Connect.java` returned, in milliseconds, with a connect timeout of 5,000 ms.",
    bars([("connected, port 9000", 1, "1 ms", "mint"),
          ("refused, port 9001", 1, "0 ms", "stone"),
          ("no route, unused address", 3098, "3,098 ms", "stone"),
          ("timed out, port 9002", 5011, "5,011 ms", "stone")], 5011,
         "Bars: connected 1 ms, refused 0 ms, no route 3,098 ms, timed out 5,011 ms.", 3),
    bars([("connected", 1, "1 ms", "mint"),
          ("refused", 1, "0 ms", "stone"),
          ("no route", 3098, "3,098 ms", "stone"),
          ("timed out", 5011, "5,011 ms", "stone")], 5011,
         "Bars: connected 1 ms, refused 0 ms, no route 3,098 ms, timed out 5,011 ms.", 3, wide=False),
    "The slowest of three runs in the lab box on the test Mac. The bars of 0 and 1 ms are drawn at the smallest width.")

TRY2 = sh("in the lab box", r"""
socat TCP-LISTEN:9000,fork,reuseaddr SYSTEM:cat &
iptables -A INPUT -i lo -p tcp --dport 9002 -j DROP
NOBODY=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1 | cut -d. -f1-3).99
java /labs/net/src/demo/java/sfz/net/l07/demo/Connect.java 127.0.0.1:9000 127.0.0.1:9001 127.0.0.1:9002 $NOBODY:9000
""")

# ------------------------------------------------------------------ part 4
S3 = """Each side ends its own direction with a FIN, so a clean close takes two FINs and two ACKs. A socket that stays in CLOSE-WAIT is a program that did not call `close()`.

When a program calls `close()`, its kernel sends a FIN: "I have nothing more to send". The other kernel ACKs it, and the next `read()` of the other program returns -1, end of stream. The other direction stays open. In the capture of the box above, the server echoed its 17 bytes after the FIN of the client. Then it sent its own FIN.

The side that closes first is the active closer. Its states:

1. FIN-WAIT-1: it sent its FIN and waits for the ACK.
2. FIN-WAIT-2: its FIN has its ACK, and it waits for the FIN of the other side. It can still receive data.
3. TIME-WAIT: the other FIN arrived and has its ACK. The kernel keeps a record for a time, as the part below explains.

The other side is the passive closer. In CLOSE-WAIT, the FIN arrived, and the kernel waits for its own program to call `close()`. In LAST-ACK, its FIN went out, and it waits for the ACK. RFC 9293 names eleven states in all: these six, CLOSED, LISTEN, SYN-SENT, SYN-RECEIVED, ESTABLISHED, and CLOSING for two FINs at the same time.

CLOSE-WAIT is always the fault of the program. The kernel did its part. The socket waits for a `close()` that does not come, and it holds a file descriptor. Usual causes: a response that the program did not read to the end, an error path with no close, a pool with a dead connection.

The box makes the leak. A Python server accepts three connections and never closes them. After the three clients closed, `ss` showed three sockets in CLOSE-WAIT with 8 unread bytes each, and the three clients in FIN-WAIT-2. A CLOSE-WAIT count that only grows is a leak: find the missing `close()`.

An RST ends a connection with no close at all. The other side then gets "Connection reset by peer", and data that was not sent is lost.

Next action: run the box, and count the CLOSE-WAIT lines."""

def fig3(wide):
    return sequence(
        "Sequence of two parties. The client sends FIN and goes to FIN-WAIT. The server kernel ACKs it, and the server "
        "socket is in CLOSE-WAIT until the server program calls close. Then the server sends FIN, the client sends the "
        "last ACK and goes to TIME-WAIT.",
        [(("Client: active closer", "Client"), "sky"), (("Server: passive closer", "Server"), "mint")],
        [("call", 0, 1, "FIN"),
         ("reply", 1, 0, "ACK"),
         ("note", 0, "FIN-WAIT-2", "stone"),
         ("note", 1, ("CLOSE-WAIT: waits for close()", "CLOSE-WAIT"), "acc"),
         ("reply", 1, 0, ("FIN, after close()", "FIN")),
         ("call", 0, 1, "ACK"),
         ("note", 0, ("TIME-WAIT, 60 s", "TIME-WAIT"), "butter")], wide=wide)

FIG3 = figure(
    "The server stays in CLOSE-WAIT until its program calls close()",
    "The four segments of a clean close and the state of each side, from the top to the bottom.",
    fig3(True), fig3(False),
    "Steps 4 and 5 of `States.java` in the lab box on the test Mac showed FIN-WAIT-2 and CLOSE-WAIT, then TIME-WAIT.")

TRY3 = sh("in the lab box", r"""
python3 -c 'import socket,time; s=socket.create_server(("127.0.0.1",9100)); c=[s.accept()[0] for _ in range(3)]; time.sleep(30)' &
sleep 1
for i in 1 2 3; do echo "AUTH $i" | nc -N -w1 127.0.0.1 9100; done
ss -tan state close-wait
ss -tan state fin-wait-2
kill %1
""")

# ------------------------------------------------------------------ part 5
S4 = """Reuse connections: each new connection costs one round trip to open and holds a local port for 60 seconds after its close. A client that opens a connection for each request runs out of ports.

The side that closes first keeps the 4-tuple in TIME-WAIT. RFC 9293 asks for two times the maximum segment lifetime, with an MSL of 2 minutes. Linux waits 60 seconds: `ss -o` showed `timer:(timewait,59sec,0)` right after the close. The wait has two jobs:

1. The last ACK can be lost. Then the other side sends its FIN again, and the closer in TIME-WAIT ACKs it again. The lab test checks this.
2. An old segment can still be on the way. The wait keeps the 4-tuple out of use until it is gone.

A TIME-WAIT record holds no buffers and no program, only the 4-tuple. On a server that costs nothing. On a client it is a limit: each connection to one server address and port needs its own local port. Linux gives ephemeral ports from 32768 to 60999, so 28,232 ports. Each port waits 60 seconds after use, so one client can open about 28,232 / 60 = 470 new connections a second to one destination.

The box shows it with 10 ports. Connections 1 to 10 used the 10 ports. Connections 11 and 12 failed with `Cannot assign requested address`, and no packet left the box. After 70 seconds the count of TIME-WAIT records was 0. Then one connection carried 12 messages and left 1 record.

The fix is a connection pool, or HTTP keep-alive: many requests over one connection. Two settings look like fixes and are not:

- `tcp_tw_reuse` lets a new outgoing connection take a port in TIME-WAIT when TCP timestamps make it safe. Its default, 2, allows it only for loopback traffic (Linux docs).
- `SO_LINGER` with 0 ends each connection with an RST. That skips TIME-WAIT, loses data that was not sent, and gives errors on the other side.

Next action: start the privileged lab box, and run the box below."""

def ports(pool):
    def draw(s, x, y):
        s.card(x + 90, y + 4, 140, 40, "12 payments", "peach")
        if pool:
            s.line(x + 160, y + 48, x + 160, y + 78, "ln", True)
            s.card(x + 4, y + 86, 312, 46, "1 connection", "mint", sub="1 in TIME-WAIT")
        else:
            s.line(x + 130, y + 48, x + 90, y + 78, "ln", True)
            s.line(x + 190, y + 48, x + 230, y + 78, "ln", True)
            s.card(x + 4, y + 86, 150, 46, "10 connections", "stone", sub="10 in TIME-WAIT")
            s.card(x + 166, y + 86, 150, 46, "2 connections", "acc", sub="no free port")
    return draw

L4 = ("Two versions of 12 payments with 10 ephemeral ports. With a new connection for each payment, 10 connections hold "
      "the 10 ports in TIME-WAIT, and 2 fail with no free port. With one reused connection, the 12 payments use 1 port "
      "and leave 1 TIME-WAIT record.")
FIG4 = figure(
    "A new connection for each payment runs out of ports, and one reused connection does not",
    "Twelve messages to `127.0.0.1:9000` with only 10 ephemeral ports.",
    compare(L4, 136, ("A connection for each payment", ports(False)), ("One reused connection", ports(True))),
    compare(L4, 136, ("A connection for each payment", ports(False)), ("One reused connection", ports(True)), wide=False),
    "The box in the privileged lab box on the test Mac, with `ip_local_port_range` 40000 to 40009 and `tcp_tw_reuse` 0.")

TRY4 = sh("in the privileged lab box", r"""
sysctl -w net.ipv4.ip_local_port_range="40000 40009" net.ipv4.tcp_tw_reuse=0
socat TCP-LISTEN:9000,fork,reuseaddr SYSTEM:cat &
sleep 1
for i in $(seq 1 12); do echo "AUTH $i" | nc -N 127.0.0.1 9000 > /dev/null || echo "connection $i failed"; done
echo "AUTH 13" | nc -v -N 127.0.0.1 9000
ss -tano state time-wait | head -3
ss -Htan state time-wait | wc -l
sleep 70
ss -Htan state time-wait | wc -l
for i in $(seq 1 12); do echo "AUTH $i"; done | nc -N 127.0.0.1 9000 | wc -l
ss -Htan state time-wait | wc -l
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "net-07",
 "format": 2,
 "title": "TCP connections: handshake, states and TIME_WAIT",
 "minutes": 0,
 "goal": "By the end, you can follow one TCP connection from its SYN to its last ACK, and name the state of each side. You can also tell a refused connect from a timeout, and explain why a closed connection holds a port for 60 seconds.",
 "before": [
  {"id": "net-06", "idea": "Sequence numbers, ACKs and a retry after a timeout make a lossy channel reliable."},
  {"id": "net-02", "idea": "Before it sends to an address on its own link, a machine asks with ARP which card has that address."}
 ],
 "warmup": {
  "q": "A client has 10 ephemeral ports. It sends 12 messages to one server, each on a new connection that the client closes first. What occurs?",
  "options": ["All 12 succeed, because each port is free again after its close", "Messages 11 and 12 fail with \"Cannot assign requested address\"",
              "Messages 11 and 12 wait until a port is free, and then succeed", "The server refuses messages 11 and 12"],
  "answer": 1,
  "why": "The side that closes first keeps each connection in TIME-WAIT, and Linux keeps it for 60 seconds. In the privileged lab box on the test Mac, connections 11 and 12 failed at once with `Cannot assign requested address`, and no packet left the box."
 },
 "sections": [
  {"h": "How a connection opens: three messages and two random numbers", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 9293: Transmission Control Protocol", "url": RFC + "rfc9293.html", "kind": "docs"}],
   "try": {"title": "Record one whole connection", "minutes": 4,
    "steps": [f"From the `labs` folder, start the lab box: `{BOX}`.",
              "Run the box. `nc -N` sends one line and then closes its sending side.",
              "Predict which side is left in TIME-WAIT. Then read the `ss` line.",
              "Find each ACK that is the seq of the other side plus 1, and each that is plus 17."],
    "code": TRY0,
    "expect": "From one run on the test Mac (the times and the TCP options trimmed):\n\n```text\nAUTH 4242 100.00\nState     Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess\nLISTEN    0      5            0.0.0.0:9000       0.0.0.0:*\nTIME-WAIT 0      0          127.0.0.1:58790    127.0.0.1:9000\n127.0.0.1.58790 > 127.0.0.1.9000: Flags [S], seq 4230148852, win 65495, length 0\n127.0.0.1.9000 > 127.0.0.1.58790: Flags [S.], seq 3745111724, ack 4230148853, win 65483, length 0\n127.0.0.1.58790 > 127.0.0.1.9000: Flags [.], ack 3745111725, win 512, length 0\n127.0.0.1.58790 > 127.0.0.1.9000: Flags [P.], seq 4230148853:4230148870, ack 3745111725, win 512, length 17\n127.0.0.1.9000 > 127.0.0.1.58790: Flags [.], ack 4230148870, win 512, length 0\n127.0.0.1.58790 > 127.0.0.1.9000: Flags [F.], seq 4230148870, ack 3745111725, win 512, length 0\n127.0.0.1.9000 > 127.0.0.1.58790: Flags [P.], seq 3745111725:3745111742, ack 4230148871, win 512, length 17\n127.0.0.1.58790 > 127.0.0.1.9000: Flags [.], ack 3745111742, win 512, length 0\n127.0.0.1.9000 > 127.0.0.1.58790: Flags [F.], seq 3745111742, ack 4230148871, win 512, length 0\n127.0.0.1.58790 > 127.0.0.1.9000: Flags [.], ack 3745111743, win 512, length 0\n```\n\nTen segments: the handshake, the 17 bytes and their ACK, and the FIN of the client. Then the echo, its ACK, the FIN of the server and the last ACK. The client closed first, so the client is in TIME-WAIT. Your numbers and ports are different."}},
  {"h": "Who answers the call: listen, accept, and the accept queue", "body": S1, "figure": FIG1,
   "refs": [{"title": "Linux docs: ip-sysctl (somaxconn)", "url": SYSCTL, "kind": "docs"},
            {"title": "Linux man page listen(2)", "url": "https://man7.org/linux/man-pages/man2/listen.2.html", "kind": "docs"}],
   "try": {"title": "Watch the states with ss", "minutes": 3,
    "steps": ["In the lab box, read `States.java`. It stops after each step and lists the sockets of the port with `ss`.",
              "Predict: after step 2, has the server program got the connection?",
              "Run it, and read steps 1 to 3."],
    "code": TRY1,
    "expect": "From one run on the test Mac (steps 4 and 5 are in the part on closing):\n\n```text\n1. server called listen()\n   State  Recv-Q Send-Q      Local Address:Port  Peer Address:Port\n   LISTEN 0      50     [::ffff:127.0.0.1]:43823            *:*\n\n2. client connect() returned; the server has not called accept() yet\n   State  Recv-Q Send-Q      Local Address:Port        Peer Address:Port\n   LISTEN 1      50     [::ffff:127.0.0.1]:43823                  *:*\n   ESTAB  0      0      [::ffff:127.0.0.1]:43823 [::ffff:127.0.0.1]:58284\n   ESTAB  0      0      [::ffff:127.0.0.1]:58284 [::ffff:127.0.0.1]:43823\n\n3. server accept() returned a second socket for this one connection\n   LISTEN 0      50     [::ffff:127.0.0.1]:43823                  *:*\n```\n\nIn step 2, the two ends are ESTAB before `accept()`. On the LISTEN line, `Recv-Q` is the queue and `Send-Q` the backlog. Three runs gave the same states. Your ports are different."}},
  {"h": "Three ways a connect fails, and what each one tells you", "body": S2, "figure": FIG2,
   "refs": [{"title": "Linux docs: ip-sysctl (tcp_syn_retries)", "url": SYSCTL, "kind": "docs"}],
   "try": {"title": "Refused, timed out, no route", "minutes": 4,
    "steps": ["In the lab box, start the echo server, and drop each packet to port 9002 with the `iptables` line.",
              "Put an unused address of the link of the box in `NOBODY`: the third line.",
              "Predict the result and the time of each of the four connects. Then run `Connect.java`."],
    "code": TRY2,
    "expect": "From one run on the test Mac:\n\n```text\n127.0.0.1:9000        0 ms  connected from local port 59868\n127.0.0.1:9001        0 ms  ConnectException: Connection refused (connect failed)\n127.0.0.1:9002     5006 ms  SocketTimeoutException: Connect timed out\n192.168.48.99:9000  3098 ms  NoRouteToHostException: No route to host (connect failed)\n```\n\nA capture of the same run showed the RST `[R.]` for port 9001 at once. It showed five SYNs to port 9002 at gaps of about 1 second, and three ARP questions for `192.168.48.99`. Your address and times are different."}},
  {"h": "Closing a connection, one direction at a time", "body": S3, "figure": FIG3,
   "try": {"title": "Make a CLOSE-WAIT leak", "minutes": 3,
    "steps": ["In the lab box, start the Python server of the first line. It accepts three connections and never closes them.",
              "Send three messages with `nc`, which closes after 1 second.",
              "Predict which side is in CLOSE-WAIT. Then read the two `ss` lists."],
    "code": TRY3,
    "expect": "From one run on the test Mac:\n\n```text\nRecv-Q Send-Q Local Address:Port Peer Address:Port Process\n8      0          127.0.0.1:9100    127.0.0.1:42262\n8      0          127.0.0.1:9100    127.0.0.1:42238\n8      0          127.0.0.1:9100    127.0.0.1:42252\nRecv-Q Send-Q Local Address:Port  Peer Address:PortProcess\n0      0          127.0.0.1:42238    127.0.0.1:9100\n0      0          127.0.0.1:42262    127.0.0.1:9100\n0      0          127.0.0.1:42252    127.0.0.1:9100\n```\n\nThe three server sockets are in CLOSE-WAIT. Each has 8 in `Recv-Q`: the 7 unread bytes of `AUTH n` and its newline, and the FIN. The three clients wait in FIN-WAIT-2. They stay until the server program closes or exits."}},
  {"h": "TIME-WAIT: why a closed connection still holds a port", "body": S4, "figure": FIG4,
   "refs": [{"title": "Linux docs: ip-sysctl (tcp_tw_reuse, ip_local_port_range)", "url": SYSCTL, "kind": "docs"}],
   "try": {"title": "Run out of ports on purpose", "minutes": 4,
    "steps": ["Start the privileged lab box: `docker compose -f env/labbox.yml run --rm box-priv`. Only it can change kernel settings.",
              "Run the box. The first line gives the box 10 ephemeral ports. The settings go away when the box stops.",
              "Predict which connection fails first. The box then waits 70 seconds and reuses one connection."],
    "code": TRY4,
    "expect": "From one run on the test Mac:\n\n```text\nnet.ipv4.ip_local_port_range = 40000 40009\nnet.ipv4.tcp_tw_reuse = 0\nconnection 11 failed\nconnection 12 failed\nnc: connect to 127.0.0.1 port 9000 (tcp) failed: Cannot assign requested address\nRecv-Q Send-Q Local Address:Port  Peer Address:PortProcess\n0      0          127.0.0.1:40008    127.0.0.1:9000 timer:(timewait,59sec,0)\n0      0          127.0.0.1:40004    127.0.0.1:9000 timer:(timewait,59sec,0)\n10\n0\n12\n1\n```\n\nTen connections used the ten ports, and each port stayed in TIME-WAIT with a 60-second timer. Connections 11 and 12 failed with no packet sent. After the wait, one connection carried all 12 messages."}}
 ],
 "analogy": "A connection is a phone call on a bad line. You ask if the other person hears you, and the answer is yes, together with the same question back, so the start takes three lines. At the end, one person says that they are done and keeps listening until the other says the same. Then the first person stays near the phone for a minute, in case the other did not hear the last goodbye. The picture breaks with late words: on a phone, a word never arrives a minute late, and a packet can.",
 "in_your_world": "You meet these states with `ss -tan` on a service host. Many TIME-WAIT records to one database or bank mean a new connection for each request: use a pool. A CLOSE-WAIT count that grows means your program does not close. A connect timeout in your HTTP client means silence on the path. \"Connection refused\" means no listener on the port.",
 "mistake": "The usual mistake is to fix many TIME-WAIT records with a kernel setting: `tcp_tw_reuse`, a larger port range, or `SO_LINGER` with 0. The cause is a new connection for each request. Keep connections open in a pool, or use HTTP keep-alive, and the count falls to a few records.",
 "worked": {
  "title": "Compute the seq and ack of each segment, by hand",
  "steps": [
   {"say": "The client ISN is 4230148852, and the server ISN is 3745111724. A SYN uses one number, so each first ACK is the other ISN plus 1.", "lang": "text",
    "code": "[S]   seq 4230148852\n[S.]  seq 3745111724  ack 4230148852 + 1 = 4230148853\n[.]                   ack 3745111724 + 1 = 3745111725"},
   {"say": "The client sends 17 bytes from 4230148853. The server ACKs the next byte that it expects.", "lang": "text",
    "code": "[P.]  seq 4230148853:4230148870  length 17\n[.]   ack 4230148853 + 17 = 4230148870"},
   {"say": "The FIN of the client uses one number at 4230148870. The echo of the server ACKs it with 4230148871.", "lang": "text",
    "code": "[F.]  seq 4230148870\n[P.]  seq 3745111725:3745111742  ack 4230148870 + 1 = 4230148871"},
   {"say": "The client ACKs the 17 echo bytes, the server sends its FIN, and the last ACK is that FIN plus 1. These are the numbers of the capture.", "lang": "text",
    "code": "[.]   ack 3745111742\n[F.]  seq 3745111742\n[.]   ack 3745111742 + 1 = 3745111743"}
  ]
 },
 "lab": {
  "title": "A TCP state machine that replays a real connection",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l07/TcpHeader.kt", f"{lab}/main/kotlin/sfz/net/l07/TcpEndpoint.kt",
            f"{lab}/main/kotlin/sfz/net/l07/Segment.kt", f"{lab}/main/kotlin/sfz/net/l07/TcpState.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 14 tests failed. `Segment.kt` and `TcpState.kt` are given.",
   "In `TcpHeader.kt`, write `parse`, with the loop over the options that finds the MSS. The 5 tests of `TcpHeaderTest` read ten captured frames.",
   "In `TcpEndpoint.kt`, write `connect`, `send` and `close`. Each returns one segment and moves `sndNxt` on.",
   "Write `receive` one state at a time, in the order of its KDoc. Then write `tick`, which ends TIME-WAIT after 60 seconds.",
   "Run the tests until all 14 pass. `TcpEndpointTest` replays a connection that was recorded between two machines of `env/net.yml`."
  ],
  "hints": [
   "`ByteBuffer.wrap(frame).getInt(at).toLong() and 0xFFFF_FFFFL` reads a 32-bit number that is never negative. The recorded SYN-ACK has seq 4042781690, which is larger than `Int.MAX_VALUE`.",
   "The options loop: kind 0 ends it, kind 1 is one byte, any other kind has a length byte; kind 2 holds the MSS.",
   "Use `seqPlus` and `sequenceLength` for each number: a SYN and a FIN each use one sequence number."
  ],
  "done_when": "All 14 tests in `TcpHeaderTest` and `TcpEndpointTest` pass."
 },
 "drill": {
  "title": "Name each state from memory",
  "minutes": 4,
  "prompt": "Close the lesson. A client connects, sends 17 bytes and closes first, and the server echoes and then closes. Write the state of each side after each of the ten segments of the capture. Then compare with the answer.",
  "answer": {"lang": "text", "src": "segment                 client          server\n                        CLOSED          LISTEN\n1  [S]   client>server  SYN-SENT        SYN-RECEIVED\n2  [S.]  server>client  ESTABLISHED     SYN-RECEIVED\n3  [.]   client>server  ESTABLISHED     ESTABLISHED\n4  [P.]  17 bytes       ESTABLISHED     ESTABLISHED\n5  [.]   ack            ESTABLISHED     ESTABLISHED\n6  [F.]  client FIN     FIN-WAIT-1      CLOSE-WAIT\n7  [P.]  echo + ack     FIN-WAIT-2      CLOSE-WAIT\n8  [.]   ack            FIN-WAIT-2      CLOSE-WAIT\n9  [F.]  server FIN     TIME-WAIT       LAST-ACK\n10 [.]   last ack       TIME-WAIT       CLOSED\n\n(each state is the state after the segment arrives at that side)\n"}
 },
 "recap": [
  "A connection opens with SYN, SYN-ACK and ACK, which swap two random initial sequence numbers before the first byte of data.",
  "The kernel of the server finishes the handshake alone and queues the connection, and `accept()` takes it off the queue later.",
  "Refused comes at once from an RST, a timeout means silence on the path, and no route means that ARP got no answer.",
  "Each side closes its own direction with a FIN, and a growing CLOSE-WAIT count is a program that does not call `close()`.",
  "The side that closes first holds its port in TIME-WAIT for 60 seconds on Linux, so reuse connections."
 ],
 "quiz": [
  {"q": "A program connects to `10.20.0.15:5432`, and the connect fails after exactly the 3-second timeout of the program. Which explanation fits?",
   "options": ["Nothing listens on port 5432 of that machine", "A firewall drops the SYN, or the machine is off",
               "The accept queue of the database is empty", "The database sent an RST because it is busy"],
   "answer": 1,
   "why": "Only silence lasts until the timeout. With no listener, the kernel answers with an RST at once. The connect fails with \"Connection refused\" in about one round trip: 0 ms in the lab box. A dropped SYN gave `SocketTimeoutException` after 5,006 to 5,011 ms with a 5-second timeout."},
  {"q": "`ss -tan` on a payments host shows 2,400 connections in CLOSE-WAIT to a fraud-check service, and the count grows each hour. What occurs?",
   "options": ["The payments program closed first and waits out TIME-WAIT", "The network loses the last ACK of each close",
               "The fraud-check service closed, and the payments program never calls `close()`", "The fraud-check kernel did not ACK the FINs"],
   "answer": 2,
   "why": "CLOSE-WAIT means that the FIN of the other side arrived and has its ACK, and the kernel waits for its own program to close. It never ends alone, so a growing count is a leak in the payments program. TIME-WAIT belongs to the side that closed first, and it ends after 60 seconds."},
  {"q": "A SYN of a client has `seq 1000`, and the SYN-ACK has `seq 5000`. After the handshake, the client sends 300 bytes in one segment. What are its seq and ack?",
   "options": ["seq 1000, ack 5000", "seq 1001, ack 5001", "seq 1301, ack 5001", "seq 1001, ack 5000"],
   "answer": 1,
   "why": "Each SYN used one sequence number. So the first data byte of the client is 1001, and the next byte that it expects is 5001. The server then ACKs 1301, which is the seq of the next segment."},
  {"q": "A nightly job sends 1,000,000 records to one API. It opens a new connection for each record, and closes each one first. After some seconds, connects fail with `Cannot assign requested address`. What is the fix?",
   "options": ["Set `tcp_tw_reuse` to 1 on the API server", "Send each record twice",
               "Reuse a few connections from a pool", "Make the connect timeout longer"],
   "answer": 2,
   "why": "Each closed connection holds a local port in TIME-WAIT for 60 seconds. With 28,232 ephemeral ports, that is about 470 new connections a second to one destination. A pool removes the cause. `tcp_tw_reuse` acts on the side that opens connections, not on the server."},
  {"q": "In the lesson on UDP, a stop-and-wait sender numbered each message from 0. How does TCP number its data?",
   "options": ["Each segment from 0, as stop and wait does", "Each byte, from a random ISN for each direction",
               "Each byte, from 0 for each connection", "Each segment, from a number that the server gives"],
   "answer": 1,
   "why": "TCP numbers bytes, not messages, and each side starts at its own random initial sequence number. That keeps a late segment of an old connection out of a new one. In the capture, the 17 bytes used the numbers 4230148853 to 4230148869.",
   "from": "net-06"}
 ],
 "terms": [
  {"term": "Segment", "plain": "One TCP packet: a header with ports, numbers and flags, and data or none."},
  {"term": "Three-way handshake", "plain": "SYN, SYN-ACK, ACK: the three segments that open a connection and swap the two ISNs."},
  {"term": "Initial sequence number (ISN)", "plain": "The random number after which the bytes of one direction are counted."},
  {"term": "Accept queue", "plain": "The finished connections that wait for the server program to call `accept()`."},
  {"term": "4-tuple", "plain": "The two addresses and two ports that name one connection."},
  {"term": "RST", "plain": "A reset: the segment that says \"no such connection here\"."},
  {"term": "CLOSE-WAIT", "plain": "The FIN of the other side arrived, and the socket waits for its own program to close."},
  {"term": "TIME-WAIT", "plain": "The side that closed first keeps the 4-tuple for a time, 60 seconds on Linux."}
 ],
 "explain_back": {
  "prompt": "A teammate sees 9,000 TIME-WAIT records to the bank on a payments host and wants to set `tcp_tw_reuse`. Explain what the records are, what they cost, and what you suggest.",
  "answer": "Each record is a connection that our program closed first. Linux keeps its 4-tuple for 60 seconds, so a late FIN or segment cannot confuse a new connection. 9,000 records in 60 seconds is about 150 new connections a second. Each one holds one of the 28,232 local ports toward the bank, so at about 470 a second the program runs out. The fix is a connection pool or keep-alive, so a few connections carry all the payments. The setting only hides the cause."
 },
 "deeper": {
  "minutes": 6,
  "body": "RFC 9293 is the current TCP standard. It has the full state diagram, the ISN generator and the rules for each segment in each state.\n\nThe server keeps a half-open connection in SYN-RECEIVED until the last ACK. A flood of SYNs with false source addresses fills that queue. Linux answers with SYN cookies: the ISN of the server encodes the connection, so the server keeps no state until the ACK comes. Source: the Linux docs of `tcp_syncookies`.\n\nThe lesson on TCP performance follows the same connection after the handshake: windows, congestion control and Nagle."
 },
 "sources": [
  {"title": "RFC 9293: Transmission Control Protocol", "url": RFC + "rfc9293.html"},
  {"title": "Linux docs: ip-sysctl", "url": SYSCTL},
  {"title": "Linux man page listen(2)", "url": "https://man7.org/linux/man-pages/man2/listen.2.html"}
 ]
}


def minutes(L, video=0):
    """130 words a minute for the parts, the try boxes, 3 a lab step, 1 a question, the drill, the video."""
    words = sum(len(re.sub(r"```.*?```", "", s["body"], flags=re.S).split()) for s in L["sections"])
    t = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) \
        + len(L["quiz"]) + 1 + L["drill"]["minutes"] + video
    return words, t


VIDEO_MIN = 5.1   # tcp-handshake.mp4, 306 s
words, t = minutes(L, VIDEO_MIN)
L["minutes"] = int(5 * round(t / 5))
# the stage: the lesson in steps, at the top of the page (brief/gen/net07_stage.py)
from net07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/net-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, words, "words", round(t, 1), "min ->", L["minutes"])
