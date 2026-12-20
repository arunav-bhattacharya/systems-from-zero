"""Lesson net-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net06.py

The running example: the till sends each card authorisation `AUTH 4242 100.00` as one UDP datagram to a payment
log on port 9000, in the lab box (env/labbox.yml, Linux 6.12 linuxkit in Docker on the test Mac, Apple M2 Max).
Each number and each output in the text comes from a run in the lab box, from the lab tests, or from a source that
the text names. The runs are listed in brief/retrofit/net-06.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

lab = "labs/net/src"
read = lambda p: (ROOT / p).read_text()


def sh(title, src):
    """The shell commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


BOX = "docker compose -f env/labbox.yml run --rm box"
RFC = "https://www.rfc-editor.org/rfc/"

# ------------------------------------------------------------------ part 1
S0 = """UDP adds 8 bytes to an IP packet: two ports, a length and a checksum. It adds nothing else, so the program must handle loss, order and duplicates itself.

The example of this lesson is a till that sends each card authorisation, `AUTH 4242 100.00`, to a payment log on port 9000. The box sends one datagram, a UDP message, from `nc` to a `socat` echo server in the lab box.

The capture showed the 8-byte UDP header as `db43 2328 0018 fe2b`. It has four fields of 16 bits:

1. Source port: `db43`, 56131. The kernel picked it, because `nc` did not bind a port.
2. Destination port: `2328`, 9000.
3. Length: `0018`, 24 bytes, the 8 bytes of header and the 16 bytes of data.
4. Checksum: computed over the header, the data and a pseudo header with the two IP addresses (RFC 768).

The IP header in front of it has protocol 17, which means UDP. The data comes directly after the 8 bytes, with no length of its own. The UDP length gives the end of the message.

Now count what is missing. No handshake: the first packet already has data. No acknowledgment: the sender never learns if the datagram arrived. No retry, no order, no check for duplicates, and no way for the receiver to slow the sender.

The largest UDP datagram over IPv4 is 65,507 bytes: 65,535 for the IP packet, less 20 for the IP header and 8 for UDP. A datagram larger than the path MTU goes as IP fragments, and the loss of one fragment loses the full datagram.

Why choose so little? A DNS lookup is one question and one answer, so a handshake first adds a round trip. A voice call has no use for a word that arrives late. QUIC, the transport of HTTP/3, builds its own rules on UDP.

The kernel of the receiver answers one case. If no socket listens on the port, it sends ICMP Port Unreachable. In the box, `nc` sent to port 9001, the ICMP error came back in 33 microseconds, and `nc` still exited with code 0.

Next action: start the lab box, and run the box below."""

def hdr(wide):
    W = 700 if wide else 340
    s = Svg(W, 186 if wide else 300,
            "The 8-byte UDP header of the captured datagram: source port db43 is 56131, destination port 2328 is 9000, "
            "length 0018 is 24 bytes, and checksum fe2b. Then the 16 bytes of data, AUTH 4242 100.00.")
    fields = [("db43", "source port", "56131, ephemeral", "stone"),
              ("2328", "destination port", "9000", "acc"),
              ("0018", "length", "24 = 8 + 16 bytes", "stone"),
              ("fe2b", "checksum", "header, data, IPs", "stone")]
    if wide:
        s.text(350, 16, "UDP header: 4 fields of 16 bits, then the data", "cap mute")
        for i, (h, a, b, hue) in enumerate(fields):
            x = 20 + i * 168
            s.card(x, 28, 156, 40, h, hue, "code")
            s.text(x + 78, 92, a, "lbl")
            s.text(x + 78, 112, b, "cap sm mute")
        s.card(200, 134, 300, 40, "AUTH 4242 100.00", "peach", "code")
        return s.svg()
    s.text(170, 16, "UDP header, then the data", "cap mute")
    for i, (h, a, b, hue) in enumerate(fields):
        y = 28 + i * 56
        s.card(14, y, 96, 40, h, hue, "code")
        s.text(122, y + 17, a, "lbl", "start")
        s.text(122, y + 35, b, "cap sm mute", "start")
    s.card(20, 252, 300, 40, "AUTH 4242 100.00", "peach", "code")
    return s.svg()

FIG0 = figure(
    "Four numbers of 16 bits go in front of the data, and nothing else",
    "The UDP header of the datagram from `nc` to port 9000, as tcpdump printed it in hex, and its data.",
    hdr(True), hdr(False),
    "Captured on the loopback card of the lab box on the test Mac. Your source port and checksum are different.")

TRY0 = sh("in the lab box", r"""
socat UDP-RECVFROM:9000,fork SYSTEM:cat &
ss -uanp
tcpdump -i lo -nn --immediate-mode -w /tmp/udp.pcap 'udp or icmp' 2>/dev/null &
echo -n 'AUTH 4242 100.00' | nc -u -w1 127.0.0.1 9000; echo
echo -n 'AUTH 4242 100.00' | nc -u -w1 127.0.0.1 9001; echo "nc exit code: $?"
sleep 1; kill %2; wait %2
tcpdump -r /tmp/udp.pcap -nn -XX
""")

# ------------------------------------------------------------------ part 2
S1 = """Ask the kernel for a socket, bind it to a port, and send and receive whole datagrams. A UDP socket keeps the boundaries: three sends give three receives.

A program cannot put bytes on the wire itself. The network card belongs to the kernel, so the program uses system calls, the sockets API:

1. `socket()` makes a socket and returns its number.
2. `bind()` gives it an address and a port, such as `127.0.0.1:9000`. A socket that sends with no bind gets an ephemeral port at its first send. In the lab box, Linux picks from 32768 to 60999.
3. `sendto(bytes, address)` gives the kernel one datagram for one destination.
4. `recvfrom()` waits for one datagram, and returns its bytes and the address of the sender.

UDP has no `listen()` and no `accept()`. One socket talks to any number of peers, and each datagram says who sent it.

The kernel keeps a receive queue for each bound socket. Each receive takes out the oldest datagram, whole. `Boundaries.java` sent `AUTH 1`, `AUTH 22` and `AUTH 333` and waited 100 ms before the first receive. The three receives gave 6, 7 and 8 bytes. A TCP connection with the same three writes gave one read of 21 bytes, with no mark between the messages.

The price is that a datagram cannot be split across receives. In the demo, a datagram of 20 bytes went into a buffer of 9 bytes. The receive gave `AUTH 4242`, and the other 11 bytes were gone. So receive into a buffer of 65,535 bytes, unless your protocol sets a smaller limit.

In Kotlin, `DatagramChannel` from NIO does the same in four lines. The lab builds an echo server with it.

A UDP socket can also call `connect()`. No packet goes out. The kernel only records one peer. After that, `send()` needs no address, and datagrams from other addresses are filtered out. The kernel can also report ICMP errors from that peer to the socket.

Next action: read `Boundaries.java`, and predict the byte count of the TCP read."""

def bnd(udp):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 110, 32, "AUTH 1", "peach", "code")
        s.card(x + 10, y + 46, 110, 32, "AUTH 22", "peach", "code")
        s.card(x + 10, y + 88, 110, 32, "AUTH 333", "peach", "code")
        if udp:
            for k, n in enumerate(("6 bytes", "7 bytes", "8 bytes")):
                s.line(x + 124, y + 20 + 42 * k, x + 188, y + 20 + 42 * k, "ln", True)
                s.card(x + 196, y + 4 + 42 * k, 120, 32, n, "lilac")
        else:
            for k in range(3):
                s.line(x + 124, y + 20 + 42 * k, x + 188, y + 62, "ln", True)
            s.card(x + 196, y + 38, 120, 48, "21 bytes", "acc", sub="one read")
    return draw

L1 = ("Two versions of three messages. Over UDP, AUTH 1, AUTH 22 and AUTH 333 come out as three receives of 6, 7 and 8 "
      "bytes. Over TCP, the same three writes come out as one read of 21 bytes.")
FIG1 = figure(
    "UDP gives back three messages, and TCP gives back one run of 21 bytes",
    "Three sends on the left of each panel. On the right, what the receiver read.",
    compare(L1, 124, ("UDP: 3 receives", bnd(True)), ("TCP: 1 read", bnd(False))),
    compare(L1, 124, ("UDP: 3 receives", bnd(True)), ("TCP: 1 read", bnd(False)), wide=False),
    "`Boundaries.java` in the lab box on the test Mac, three runs with the same output.")

TRY1 = {"lang": "bash", "title": "in the lab box", "src": "java /labs/net/src/demo/java/sfz/net/l06/demo/Boundaries.java\n",
        "file": f"{lab}/demo/java/sfz/net/l06/demo/Boundaries.java"}

# ------------------------------------------------------------------ part 3
S2 = """A UDP `send()` returns when the kernel copied your bytes into its memory. Nothing tells the sender if the datagram arrives. A datagram can die in three places, and in each place nobody tells the sender.

1. On the way. A router queue overflows in a burst, or a damaged packet fails its checksum. The router or the card drops it.
2. At a full receive queue. If the program reads too slowly, the queue fills, and the kernel drops each new datagram for that socket.
3. At a closed port. The kernel of the receiver sends ICMP Port Unreachable, but a socket with no `connect()` never hears about it.

`Silence.java` shows places 2 and 3 in the lab box:

- Part 1 sent to a closed port from an unconnected socket. `send()` returned normally, and the receive timed out after about 1,000 ms.
- Part 2 sent from a connected `DatagramChannel`. Its read threw `PortUnreachableException`.
- Part 3 asked for a 16 KB queue and sent 2,000 datagrams of 200 bytes before the first read. Only 37 arrived, in three runs. `nstat` counted 1,963 in `UdpRcvbufErrors`.

Why only 37? Linux doubles a requested `SO_RCVBUF`, so the socket got 32,768 bytes. The queue also counts the memory of the kernel for each datagram, not only its 200 bytes. So 37 datagrams fill the queue.

A garbage collection pause in the receiving program does the same in production. The till sends a burst, each `send()` succeeds, and the payment log loses what does not fit in its queue.

UDP also does not promise order or one copy. On one local link, both faults are rare, so bugs that depend on them stay hidden until the program meets a real network.

So decide, for each message type, what occurs if it is lost. One frame of a video can be lost. An authorisation cannot.

Next action: predict the count of part 3, and then run `Silence.java`."""

def fig2(wide):
    return flow("Flow of one datagram in four stages: send returns when the kernel copied it; the network can drop it; "
                "the kernel of the receiver answers a closed port with ICMP; a full receive queue drops it, 1,963 of "
                "2,000 in the demo, and the program reads the 37 that fit.",
                [("send() returns", ("bytes copied", "the kernel copied the bytes"), "sky"),
                 ("the network", ("a router drops it", "a router can drop it"), "stone"),
                 ("closed port", ("socket not told", "ICMP; an unconnected socket is not told"), "stone"),
                 ("full queue", ("1,963 dropped", "1,963 of 2,000 dropped; 37 read"), "acc")], wide=wide)

FIG2 = figure(
    "A datagram can die at three stages after send() returns, and the sender hears nothing",
    "The stages of one datagram, from the sender to the receiving program.",
    fig2(True), fig2(False),
    "Counts from part 3 of `Silence.java` and `nstat` in the lab box on the test Mac, three runs. On a Mac, the queue size is different.")

TRY2 = {"lang": "bash", "title": "in a fresh lab box",
        "src": "java /labs/net/src/demo/java/sfz/net/l06/demo/Silence.java\nnstat -az UdpRcvbufErrors UdpInDatagrams UdpNoPorts\n",
        "file": f"{lab}/demo/java/sfz/net/l06/demo/Silence.java"}

# ------------------------------------------------------------------ part 4
S3 = """To make UDP reliable, number each message, wait for an ACK, send again after a timeout, and drop duplicates at the receiver. The lab builds this protocol, stop and wait, on real UDP sockets.

Build it one problem at a time:

1. The receiver answers each message with an ACK, a short "got it".
2. The sender waits for the ACK up to a timeout. A lost message and a lost ACK look the same to the sender: silence. So after the timeout, it sends the message again, a retransmission.
3. If the ACK was lost, the receiver now gets the message two times. So each message carries a sequence number: 0, 1, 2.
4. The receiver delivers each number one time, and it sends the ACK again for each copy. A copy means that the sender still waits.

A payment service does the same with an idempotency key: a retry carries the same key, and the payment occurs one time.

The lab tests check each rule. With the first ACK lost, `send("CAPTURE 4242")` returns 2 attempts, the receiver counts 1 duplicate, and the log gets `CAPTURE 4242` one time. A relay that drops each third datagram one way and each fourth the other way still delivers 40 messages, each one time and in order.

Stop and wait has one message in flight. Each message costs one round trip or more. With a round trip of 70 ms, that is at most 1 / 0.070, about 14 messages a second, for any link speed. The fix is a window: many numbered messages in flight, and ACKs that say which arrived. TCP works that way, as the lesson on TCP performance shows.

Next action: trace the lost ACK on paper with the box, and then compare with the figure."""

def fig3(wide):
    return sequence(
        "Sequence of two parties. The till sends DATA 0 CAPTURE 4242, and the log delivers it and sends ACK 0, which is "
        "lost. After the timeout, the till sends DATA 0 again. The log sees a duplicate, does not deliver it, and sends "
        "ACK 0 again. Then the till sends DATA 1.",
        [(("Till: sender", "Till"), "sky"), (("Payment log: receiver", "Log"), "lilac")],
        [("call", 0, 1, ("DATA 0  CAPTURE 4242", "DATA 0")),
         ("note", 1, ("deliver seq 0", "deliver 0"), "mint"),
         ("reply", 1, 0, ("ACK 0  (lost)", "ACK 0, lost")),
         ("note", 0, ("timeout: send again", "timeout"), "stone"),
         ("call", 0, 1, ("DATA 0 again", "DATA 0 again")),
         ("note", 1, ("duplicate: do not deliver", "duplicate"), "acc"),
         ("reply", 1, 0, "ACK 0"),
         ("call", 0, 1, ("DATA 1  REFUND 4242", "DATA 1"))], wide=wide)

FIG3 = figure(
    "A lost ACK makes a duplicate, and the sequence number stops it",
    "The messages of the lab test with the first ACK lost, from the top to the bottom.",
    fig3(True), fig3(False),
    "The test `a lost ACK makes the receiver see a duplicate` asserts 2 attempts and 1 duplicate. It passed with the reference answer on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """Choose the timeout with care, and count the retries, because the time of the last try hides the loss. A protocol on UDP keeps its own timer, and DNS is the example that each service uses.

A DNS client puts a 16-bit ID in its question, sends it over UDP, and asks again after a timeout. The same question two times does no harm, so DNS needs no check for duplicates.

The box makes the lab box lose half of its outgoing packets with `tc netem loss 50%`, and runs six lookups with `dig +tries=4 +timeout=1`. On the test Mac:

- Five lookups got an answer after 0 or 1 lost questions.
- One lookup lost all four questions and failed.
- netem counted 10 dropped packets and 7 sent.
- Each lookup with a lost question still printed a query time of 9 to 15 ms.

dig reports the time of the try that worked. A chart of lookup times from that number shows no loss, while the user waited 1 second more for each lost question.

The timeout is the hard part:

1. Too short, and you send again a message that was only slow. That adds duplicates and load to a network that is already full.
2. Too long, and each loss costs a long pause.

TCP measures the round trip of its own connection and computes its timeout from it. RFC 6298 starts at 1 second before the first measurement, rounds a smaller value up to 1 second, and doubles the timeout after each expiry. The doubling is backoff: a sender in a full network sends less, not more.

QUIC (RFC 9000) builds all of this on UDP: packet numbers, ACKs, loss detection, congestion control and encryption. So "UDP is faster than TCP" is true only for the parts that you leave out. When you need each message, you pay for reliability on UDP or on TCP.

Next action: run the box, and count the `timed out` lines of each lookup."""

def fig4(wide):
    return sequence(
        "Sequence of two parties. dig sends the question to 1.1.1.1, and netem drops it. dig waits 1 second, prints timed "
        "out, and sends the question again. 1.1.1.1 answers, and dig prints a query time of 9 milliseconds.",
        [("dig", "sky"), ("1.1.1.1", "stone")],
        [("call", 0, 1, ("question  (dropped)", "question, dropped")),
         ("note", 0, ("wait 1 s: timed out", "wait 1 s"), "stone"),
         ("call", 0, 1, ("the same question again", "again")),
         ("reply", 1, 0, ("answer: 2 A records", "answer")),
         ("note", 0, ("Query time: 9 msec", "Query time: 9 msec"), "acc")], wide=wide)

FIG4 = figure(
    "dig lost 1 second to a dropped question and reported 9 ms",
    "One lookup of the box, with half of the outgoing packets dropped, from the top to the bottom.",
    fig4(True), fig4(False),
    "The third lookup of the run on the test Mac. netem dropped the first question as it left the lab box.")

TRY4 = sh("in a fresh lab box", r"""
tc qdisc add dev eth0 root netem loss 50%
for i in 1 2 3 4 5 6; do
  dig +tries=4 +timeout=1 @1.1.1.1 example.com A +noall +answer +stats | grep -E 'communications error|Query time|^example'
  echo ---
done
tc -s qdisc show dev eth0 | head -2
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "net-06",
 "format": 2,
 "title": "UDP and the sockets API",
 "minutes": 0,
 "goal": "By the end, you can read a UDP header, send and receive datagrams through the sockets API, and say where a datagram can disappear. You can also build sequence numbers, ACKs and retries on top of UDP.",
 "before": [
  {"id": "net-01", "idea": "TCP gives a stream of bytes with no message boundaries, and a port names one program on a computer."},
  {"id": "net-04", "idea": "ICMP is the error channel of IP: a router or a host sends a short report back to the source."}
 ],
 "warmup": {
  "q": "The till sends `AUTH 4242 100.00` with `nc -u` to port 9001, where nothing listens. What is the exit code of `nc`?",
  "options": ["1, because the kernel reported the closed port", "0, because the datagram left the socket",
              "It waits until a timeout, then exits with 1", "It exits at once with a connection error"],
  "answer": 1,
  "why": "UDP has no acknowledgment. The kernel of the receiver sent ICMP Port Unreachable 33 microseconds later, but `nc` used a socket that did not hear it. In the lab box on the test Mac, `nc` printed exit code 0. A successful send means only that your kernel took the bytes."
 },
 "sections": [
  {"h": "UDP puts a port number on a packet, and nothing else", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 768: User Datagram Protocol", "url": RFC + "rfc768.html", "kind": "docs"}],
   "try": {"title": "Send one datagram and find its header", "minutes": 4,
    "steps": [f"From the `labs` folder, start the lab box: `{BOX}`.",
              "Run the box. It starts a UDP echo server on port 9000 and captures two datagrams.",
              "In the hex of the first datagram, find the 8 bytes after `7f00 0001` at offset `0x20`.",
              "Read the exit code of the second `nc`. Predict it before you look."],
    "code": TRY0,
    "expect": "From one run on the test Mac (the hex of the reply and of the ICMP packet trimmed):\n\n```text\nState  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess\nUNCONN 0      0            0.0.0.0:9000       0.0.0.0:*    users:((\"socat\",pid=7,fd=5))\nAUTH 4242 100.00\nnc exit code: 0\n03:17:40.044472 IP 127.0.0.1.56131 > 127.0.0.1.9000: UDP, length 16\n\t0x0000:  0000 0000 0000 0000 0000 0000 0800 4500  ..............E.\n\t0x0010:  002c e29f 4000 4011 5a1f 7f00 0001 7f00  .,..@.@.Z.......\n\t0x0020:  0001 db43 2328 0018 fe2b 4155 5448 2034  ...C#(...+AUTH.4\n\t0x0030:  3234 3220 3130 302e 3030                 242.100.00\n03:17:40.046400 IP 127.0.0.1.9000 > 127.0.0.1.56131: UDP, length 16\n03:17:41.061972 IP 127.0.0.1.58259 > 127.0.0.1.9001: UDP, length 16\n03:17:41.062005 IP 127.0.0.1 > 127.0.0.1: ICMP 127.0.0.1 udp port 9001 unreachable, length 52\n```\n\nThe UDP header is `db43 2328 0018 fe2b`. Byte 23, the IP protocol, is `11`: 17, UDP. The ICMP error came back, and `nc` still printed exit code 0. Your ports and times are different."}},
  {"h": "A socket is a mailbox the kernel keeps for one port", "body": S1, "figure": FIG1,
   "refs": [{"title": "JDK 25: DatagramChannel", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/channels/DatagramChannel.html", "kind": "docs"}],
   "try": {"title": "Count receives: UDP against TCP", "minutes": 3,
    "steps": ["In the lab box, read `Boundaries.java`. The box has JDK 25, which runs one Java file with no build.",
              "Predict the number of UDP receives for three sends, and the bytes of the one TCP read.",
              "Run it with the line of the box."],
    "code": TRY1,
    "expect": "Three runs on the test Mac, each with this output:\n\n```text\nUDP receive 1: 6 bytes \"AUTH 1\"\nUDP receive 2: 7 bytes \"AUTH 22\"\nUDP receive 3: 8 bytes \"AUTH 333\"\nTCP read 1:    21 bytes \"AUTH 1AUTH 22AUTH 333\"\nUDP into a 9-byte buffer: \"AUTH 4242\" (sent 20 bytes; the other 11 are gone)\n```\n\nThe three datagrams waited in the queue before the first receive, and each receive still gave one. TCP gave the three writes as one run of 21 bytes."}},
  {"h": "Three places a message can vanish, and nobody tells you", "body": S2, "figure": FIG2,
   "refs": [{"title": "Linux man page socket(7): SO_RCVBUF", "url": "https://man7.org/linux/man-pages/man7/socket.7.html", "kind": "docs"}],
   "try": {"title": "Lose datagrams without a word", "minutes": 4,
    "steps": [f"Start a fresh lab box with `{BOX}`, so the kernel counters belong to this run only.",
              "Read `Silence.java`. Predict how many of the 2,000 datagrams of part 3 arrive.",
              "Run it, and then read the counters with `nstat`."],
    "code": TRY2,
    "expect": "Three runs on the test Mac, each with these counts (the closed port and the times change):\n\n```text\n1. send() to closed port 35265 returned normally\n   receive(): Receive timed out after 1004 ms\n2. connected write() sent 9 bytes\n   read(): PortUnreachableException, the ICMP error reached us\n3. sent 2000 datagrams, received 37, lost 1963 without a word\n#kernel\nUdpInDatagrams                  41                 0.0\nUdpNoPorts                      2                  0.0\nUdpRcvbufErrors                 1963               0.0\n```\n\n`UdpNoPorts` counts the two datagrams of parts 1 and 2 that found no socket. Only the connected channel heard the ICMP error. `UdpRcvbufErrors` counts the 1,963 datagrams that the kernel dropped."}},
  {"h": "Making UDP reliable: number, wait, send again, drop duplicates", "body": S3, "figure": FIG3,
   "try": {"title": "Trace a lost DATA on paper", "minutes": 3,
    "steps": ["The relay of the lab drops the first DATA datagram of `send(\"AUTH 4242\")`. The timeout is 200 ms.",
              "Write each datagram, from the first DATA to the end.",
              "Write the return value of `send`, the retransmission count, and what the log delivered."],
    "expect": "DATA 0 is lost. The sender waits 200 ms, counts one retransmission, and sends DATA 0 again. The receiver delivers `AUTH 4242` and sends ACK 0, so `send` returns 2. The test `a lost DATA datagram is sent again after the timeout` asserts these values and a wait of 150 ms or more. It passed with the reference answer on the test Mac."}},
  {"h": "Timeouts and retries: how DNS copes with loss", "body": S4, "figure": FIG4,
   "refs": [{"title": "RFC 6298: Computing TCP's Retransmission Timer", "url": RFC + "rfc6298.html", "kind": "docs"},
            {"title": "RFC 9000: QUIC", "url": RFC + "rfc9000.html", "kind": "docs"}],
   "try": {"title": "Watch DNS ask again over a lossy link", "minutes": 4,
    "steps": [f"Start a fresh lab box with `{BOX}`. It needs internet access to reach `1.1.1.1`.",
              "Predict how many of the six lookups fail. Then run the box.",
              "Exit the box. The loss rule goes away with it."],
    "code": TRY4,
    "expect": "From one run on the test Mac (the last three lookups trimmed):\n\n```text\nexample.com.\t\t30\tIN\tA\t172.66.147.243\nexample.com.\t\t30\tIN\tA\t104.20.23.154\n;; Query time: 9 msec\n---\n;; communications error to 1.1.1.1#53: timed out\n;; communications error to 1.1.1.1#53: timed out\n;; communications error to 1.1.1.1#53: timed out\n;; communications error to 1.1.1.1#53: timed out\n---\n;; communications error to 1.1.1.1#53: timed out\nexample.com.\t\t30\tIN\tA\t172.66.147.243\nexample.com.\t\t30\tIN\tA\t104.20.23.154\n;; Query time: 9 msec\n---\nqdisc netem 8001: root refcnt 13 limit 1000 loss 50%\n Sent 554 bytes 7 pkt (dropped 10, overlimits 0 requeues 0)\n```\n\nThe second lookup lost all four questions. The third lost one question, waited 1 second, and still reported 9 ms. The loss is random, so your counts are different."}}
 ],
 "analogy": "UDP is a postcard. You write it, put it in the box and walk away: no receipt, and two cards can arrive in the wrong order. The mailbox at the door keeps each card whole, and when it is full, the postman throws the new cards away. To make it reliable, you number each card and ask for a reply card, and you send a card again when no reply comes. The picture breaks at the closed door. There, the post office sends a note back, and only a sender who waits at one address reads it.",
 "in_your_world": "You meet UDP in DNS lookups, in metrics agents such as StatsD, in syslog over UDP, and in QUIC under HTTP/3. When metrics go missing in a burst, read `UdpRcvbufErrors` with `nstat` on the receiving host before you blame the network. When a service sends over UDP and must not lose a message, it needs sequence numbers, ACKs and an idempotency key, or it needs TCP.",
 "mistake": "The usual mistake is to treat a successful UDP `send()` as a delivery. The call returns when your kernel copied the bytes, also when the port is closed or the receive queue is full. Log the count of sends and compare it with the count that the receiver handled, and read `UdpRcvbufErrors` on the receiver. If each message matters, add ACKs and retries, or use TCP.",
 "worked": {
  "title": "Read a UDP datagram by hand",
  "steps": [
   {"say": "The first datagram of the box is 58 bytes. The Ethernet header takes 14 bytes, and the IPv4 header starts at byte 14 with `45`. Byte 23, the protocol, is `11`: 17, UDP.", "lang": "text",
    "code": "0x0000:  0000 0000 0000 0000 0000 0000 0800 4500\n0x0010:  002c e29f 4000 4011 5a1f 7f00 0001 7f00\n0x0020:  0001 ...\n\n00 2c       total length 44 = 20 bytes of IP + 24 bytes of UDP\n11          protocol 17: UDP\n7f00 0001   source and destination 127.0.0.1"},
   {"say": "UDP starts at 14 + 20 = 34. Its header is four numbers of 16 bits.", "lang": "text",
    "code": "0x0020:  0001 db43 2328 0018 fe2b ...\n\ndb 43   source port 56131, picked by the kernel\n23 28   destination port 9000\n00 18   length 24 = 8 + 16\nfe 2b   checksum"},
   {"say": "The data starts at 34 + 8 = 42 and runs to the end. It has no length of its own: the UDP length gives the end.", "lang": "text",
    "code": "0x0020:                      4155 5448 2034   AUTH 4\n0x0030:  3234 3220 3130 302e 3030             242 100.00\n\n16 bytes: AUTH 4242 100.00"},
   {"say": "The reply from `socat` has the two ports in the other order and the same data. Nothing in either header numbers the datagram or acknowledges it.", "lang": "text",
    "code": "reply:  2328 db43 0018 fe2b   9000 -> 56131, length 24"}
  ]
 },
 "lab": {
  "title": "A UDP echo server, and a reliability layer that survives loss",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l06/UdpEcho.kt", f"{lab}/main/kotlin/sfz/net/l06/Reliable.kt", f"{lab}/main/kotlin/sfz/net/l06/Frame.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 tests failed. They use real UDP sockets on 127.0.0.1, and no Docker.",
   "In `UdpEcho.kt`, write `UdpEchoServer.serve` and `udpRequest`. Run the tests: the 6 tests of `UdpEchoTest` pass.",
   "In `Reliable.kt`, write `ReliableReceiver.handle`: deliver the expected sequence number one time, count older ones as duplicates, and ACK both.",
   "Write `ReliableSender.send`: send DATA, wait for the matching ACK, send again after a timeout, and stop after `maxAttempts`.",
   "Read `LossyLink.kt` in the tests: a relay that drops chosen datagrams. Run the tests until all 13 pass."
  ],
  "hints": [
   "`channel.receive(buffer)` throws `AsynchronousCloseException` when `close()` runs on another thread. It is a `ClosedChannelException`, so one `catch` ends the loop.",
   "In `udpRequest`, return `packet.data.copyOf(packet.length)`, because the buffer is larger than the datagram.",
   "In `send`, keep reading after a frame that is not `ACK seq`: a late ACK of an older message can arrive."
  ],
  "done_when": "All 13 tests in `UdpEchoTest` and `ReliableTest` pass."
 },
 "drill": {
  "title": "Write the stop-and-wait sender from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the body of `send(message)` for a stop-and-wait sender over a `DatagramSocket`. It frames, sends and waits for the matching ACK. It sends again after a timeout, and stops after a fixed number of attempts. Then compare with the reference answer of the lab.",
  "answer": {"lang": "kotlin", "src": "fun send(message: ByteArray): Int {\n    val seq = nextSeq\n    val data = Frame(Frame.Kind.DATA, seq, message).encode()\n    for (attempt in 1..maxAttempts) {\n        if (attempt > 1) retransmissions++\n        socket.send(DatagramPacket(data, data.size, peer))\n        socket.soTimeout = timeout.toMillis().toInt()\n        try {\n            while (true) {                                  // skip a late ACK of an older message\n                val p = DatagramPacket(ByteArray(65_535), 65_535)\n                socket.receive(p)\n                val f = Frame.decode(p.data, p.length) ?: continue\n                if (f.kind == Frame.Kind.ACK && f.seq == seq) {\n                    nextSeq = seq + 1\n                    return attempt\n                }\n            }\n        } catch (e: SocketTimeoutException) {\n            // no ACK in time: send again\n        }\n    }\n    throw DeliveryFailedException(\"no ACK for seq $seq\")\n}\n\n// This short form gives each receive the full timeout. The reference answer keeps one deadline for each attempt.\n"}
 },
 "recap": [
  "UDP adds an 8-byte header with two ports, a length and a checksum, and nothing for loss, order or duplicates.",
  "A UDP socket gets whole datagrams from its receive queue: three sends give three receives, and a buffer that is too small cuts a datagram.",
  "A datagram can die on the way, at a full receive queue or at a closed port, and `send()` succeeded in each case.",
  "Sequence numbers, ACKs, a timeout and a duplicate check make UDP reliable, and stop and wait sends one message for each round trip.",
  "The timeout decides the cost of each loss, and a retry hides it: dig reported 9 ms after a lost second."
 ],
 "quiz": [
  {"q": "The till sends one 1,000-byte datagram for each payment to a log program. During a burst, the log program stops for 300 ms for a garbage collection. What happens to the datagrams of the pause?",
   "options": ["They wait in the network until the log program reads again",
               "The kernel keeps what fits in the receive queue, drops the rest, and tells nobody",
               "The kernel tells the sender to slow down, and `send()` blocks",
               "All of them arrive later, out of order"],
   "answer": 1,
   "why": "The network holds no packets for a slow program, and UDP has no flow control. The receiving kernel keeps what fits in the queue and counts the rest in `UdpRcvbufErrors`. In the lab box, 37 of 2,000 datagrams fit a 32 KB queue. Each `send()` succeeded."},
  {"q": "A program sends three datagrams of 100, 200 and 300 bytes to a server that reads with a 1,000-byte buffer. What can the receives return?",
   "options": ["One receive of 600 bytes, when all three are in the queue", "Any split of the 600 bytes, by the MTU",
               "Receives of 100, 200 and 300 bytes, one for each datagram that arrives", "Three receives of 1,000 bytes, filled with zeros"],
   "answer": 2,
   "why": "UDP keeps message boundaries: each receive gives one whole datagram. A datagram can be lost or come in another order, but two are never merged. One read of all the bytes is the stream of TCP, which `Boundaries.java` showed as one read of 21 bytes.",
   "from": "net-01"},
  {"q": "A `DatagramChannel` is connected to a port where nothing listens. It writes one datagram, then reads. What occurs?",
   "options": ["The write throws, because no socket listens", "The read waits forever, because UDP has no errors",
               "The read throws `PortUnreachableException`", "The write and the read succeed with 0 bytes"],
   "answer": 2,
   "why": "The kernel of the receiver sends ICMP Port Unreachable. A connected socket has one peer, so the kernel can report the error to it, and the JVM turns it into `PortUnreachableException`. Part 2 of `Silence.java` showed it. An unconnected socket in part 1 got only a timeout."},
  {"q": "A stop-and-wait sender gets an ACK with sequence number 4 while it waits for ACK 5. What does it do?",
   "options": ["It ignores the ACK and keeps waiting for ACK 5", "It sends message 5 again at once",
               "It treats it as the ACK of message 5", "It throws, because the receiver is broken"],
   "answer": 0,
   "why": "ACK 4 is a late copy for the message before: the receiver sends an ACK for each copy of a DATA frame. Only ACK 5 confirms message 5. The lab test `an ACK for a different sequence number does not count` checks this."},
  {"q": "A dashboard shows DNS lookup times from the `Query time` line of dig, and the values stay near 10 ms. Users still report slow pages. What can hide the delay?",
   "options": ["dig reports the time in seconds, not ms", "The resolver cached each answer",
               "Each lost question costs one timeout, and dig reports only the try that worked", "UDP has no delay"],
   "answer": 2,
   "why": "In the lossy box on the test Mac, a lookup with one lost question waited 1 second and printed `Query time: 9 msec`. Count the retries, or measure the full time of the lookup from the caller."}
 ],
 "terms": [
  {"term": "UDP", "plain": "A transport that adds ports, a length and a checksum to an IP packet, and nothing else."},
  {"term": "Datagram", "plain": "One UDP message: one send, one IP packet when it fits, one receive."},
  {"term": "Socket", "plain": "An endpoint that the kernel keeps for a program, with an address, a port and a receive queue."},
  {"term": "Ephemeral port", "plain": "A free port that the kernel gives a socket at its first send, when the program did not bind one."},
  {"term": "Receive queue (SO_RCVBUF)", "plain": "The memory where datagrams wait for a receive; a full queue drops new datagrams."},
  {"term": "ACK", "plain": "A short reply that says that a numbered message arrived."},
  {"term": "Retransmission timeout", "plain": "The time that a sender waits for an ACK before it sends the message again."},
  {"term": "Stop and wait", "plain": "A protocol with one message in flight: send, wait for its ACK, then send the next."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to send payment events from the till to the log over UDP, \"because it is faster\". Explain what the till knows after `send()`, where an event can be lost, and what the design needs.",
  "answer": "After `send()`, the till knows only that its own kernel copied the bytes. The event can be lost on the way, in a full receive queue of the log during a burst or a pause, or at a closed port, and the till hears nothing in each case. A payment event needs a sequence number, an ACK, a retry after a timeout and a duplicate check with an idempotency key. That is most of TCP, so TCP or a message broker is the simpler choice."
 },
 "deeper": {
  "minutes": 6,
  "body": "One UDP socket serves all clients of a server, so one thread that reads it can become the limit. On Linux, `SO_REUSEPORT` lets several sockets bind the same port, and the kernel spreads the datagrams across them. Source: the man page socket(7).\n\nRFC 8085 gives the IETF guidelines for programs that use UDP. Keep datagrams under the path MTU, and control the rate of what you send.\n\nThe lesson on TCP connections shows the handshake and the states that UDP leaves out. The lesson on DNS shows the full question and answer."
 },
 "sources": [
  {"title": "RFC 768: User Datagram Protocol", "url": RFC + "rfc768.html"},
  {"title": "RFC 6298: Computing TCP's Retransmission Timer", "url": RFC + "rfc6298.html"},
  {"title": "RFC 8085: UDP Usage Guidelines", "url": RFC + "rfc8085.html"},
  {"title": "Linux man page socket(7)", "url": "https://man7.org/linux/man-pages/man7/socket.7.html"}
 ]
}


def minutes(L, video=0):
    """130 words a minute for the parts, the try boxes, 3 a lab step, 1 a question, the drill, the video."""
    words = sum(len(re.sub(r"```.*?```", "", s["body"], flags=re.S).split()) for s in L["sections"])
    t = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) \
        + len(L["quiz"]) + 1 + L["drill"]["minutes"] + video
    return words, t


words, t = minutes(L)
L["minutes"] = int(5 * round(t / 5))
# the stage: the lesson in steps, at the top of the page (brief/gen/net06_stage.py)
from net06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/net-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, words, "words", round(t, 1), "min ->", L["minutes"])
