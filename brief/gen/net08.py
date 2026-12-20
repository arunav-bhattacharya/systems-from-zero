"""Lesson net-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net08.py

The running example: a nightly job copies a file to a bank across a long path, and a payments client sends small
requests over one connection. Each number and each output in the text comes from a run in the lab box
(env/labbox.yml, Linux 6.12 linuxkit in Docker on the test Mac, Apple M2 Max), from the lab tests, from arithmetic in
the text, or from a source that the text names. The runs are listed in brief/retrofit/net-08.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, flow, figure

lab = "labs/net/src"
RFC = "https://www.rfc-editor.org/rfc/"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


PRIV = "docker compose -f env/labbox.yml run --rm box-priv"

# ------------------------------------------------------------------ part 1
S0 = """One connection can move at most one window of bytes per round trip. So the speed limit is the window divided by the round-trip time, and the speed of the line does not change it.

In the lesson on UDP, the stop-and-wait sender sent one message and waited for its ACK. Across a round trip of 70 ms, that is 1 / 0.070 = 14 messages a second.

TCP lets the sender have up to one window of bytes that have no ACK yet. Each ACK moves the window on along the byte stream, and more bytes can go. This is the sliding window.

```text
throughput <= window / round-trip time
```

The arithmetic for a nightly copy to a bank 70 ms away:

1. A 64 KB window: 64 KB every 70 ms, which is 0.94 MB a second, on a line of 1 Gbit/s (125 MB a second).
2. To fill that line, the window must be the bandwidth times the round trip: 125 MB × 0.070 = 8.75 MB. This is the bandwidth-delay product.
3. Inside one building, at a round trip of 0.5 ms, the same line needs 62 KB.

The window field of the TCP header has 16 bits, so it can say 65,535 bytes at most. The window scale option of RFC 7323 multiplies it. In the box below, both SYNs carried `wscale 7`, so each window in that connection counts 2 to the 7 = 128 times. The `win 512` of the third segment means 512 × 128 = 65,536 bytes.

The receive window can never be larger than the receive buffer of the socket. `Window.java` sets that buffer with `SO_RCVBUF` across a round trip of about 62 ms in the lab box. A 16 KB buffer moved 0.35 MB a second, about 22 KB for each round trip. A 64 KB buffer moved about 1.33 MB a second. Linux doubles the size that you ask for and keeps part for its own records (man page socket(7)).

A buffer of 1 MB moved only 2.5 to 3.2 MB a second. Linux caps a size that you set at `net.core.rmem_max`: 212,992 bytes in the box. With no size set, the kernel grows the buffer itself, up to the 6 MB of `tcp_rmem`. That gave 2.1 to 19.3 MB a second in three runs: the fastest result, and the one that changed most.

Next action: start the privileged lab box, and predict the first two speeds before you run the box."""

FIG0 = figure(
    "Speed follows the window, and a size set by hand caps it",
    "Throughput of `Window.java` across a round trip of about 62 ms, in MB a second, for each receive buffer.",
    bars([("16 KB set by hand", 0.35, "0.35 MB/s", "stone"),
          ("64 KB set by hand", 1.33, "1.33 MB/s", "stone"),
          ("1 MB set, capped at 208 KB", 3.17, "3.17 MB/s", "stone"),
          ("no size set: the kernel grows it", 11.08, "11.08 MB/s", "mint")], 11.08,
         "Bars: 16 KB 0.35, 64 KB 1.33, 1 MB capped 3.17, kernel-sized 11.08 MB a second.", 2),
    bars([("16 KB", 0.35, "0.35 MB/s", "stone"),
          ("64 KB", 1.33, "1.33 MB/s", "stone"),
          ("1 MB, capped", 3.17, "3.17 MB/s", "stone"),
          ("kernel-sized", 11.08, "11.08 MB/s", "mint")], 11.08,
         "Bars: 16 KB 0.35, 64 KB 1.33, 1 MB capped 3.17, kernel-sized 11.08 MB a second.", 2, wide=False),
    "The middle value of three runs in the lab box on the test Mac. The kernel-sized run gave 2.08, 11.08 and 19.32.")

TRY0 = {"lang": "bash", "title": "in the privileged lab box", "src": """ip link set lo mtu 1500
tc qdisc add dev lo root netem delay 25ms
ping -c 3 -q 127.0.0.1 | tail -1
java /labs/net/src/demo/java/sfz/net/l08/demo/Window.java 16 64 1024 0
sysctl net.core.rmem_max net.ipv4.tcp_rmem
""", "file": f"{lab}/demo/java/sfz/net/l08/demo/Window.java"}

# ------------------------------------------------------------------ part 2
S1 = """A receiver that stops reading stops the sender. Its buffer fills, its window goes to 0, and then the `write()` of the sending program blocks. This chain is flow control.

Each ACK carries the window: the free space in the receive buffer. Bytes wait in that buffer until the program calls `read()`. So the window tells the sender how fast the receiving program reads.

A program stops reading for many reasons: a garbage collection pause, a slow database call, or a thread that does other work. Then the chain goes like this:

1. The receive buffer fills, and each ACK gives a smaller window.
2. At last the receiver sends `win 0`, and the sender stops sending.
3. Bytes pile up in the send buffer of the sender.
4. When that buffer is full too, `write()` blocks.

The kernel of the slow side holds back the program of the fast side, with no code of yours. This is the simplest kind of backpressure.

The sender must find out when the window opens again. The window update of the receiver can be lost, so the sender has a persist timer. It sends a small probe from time to time, and the answer carries the current window (RFC 9293).

Two columns of `ss -tn` show where the bytes wait. Recv-Q is bytes that arrived and the program did not read. Send-Q is bytes that the program wrote and the other side did not ACK.

In the box, the reader was paused for 3 seconds. Its socket held 1,471,867 unread bytes. The sending socket held 2,771,589 bytes, all of them `notsent`, because the window was 0. `rwnd_limited:2965ms(89.6%)` is the diagnosis of the kernel: the receive window held the sender back for 89.6% of the life of the connection. That is 4.2 MB that the sender wrote "with success", and nobody read.

A successful `write()` means that your kernel has the bytes. It says nothing about the reader. Flow control protects the receiver, and it knows nothing of the network between.

Next action: run the box, and read Recv-Q and Send-Q."""

FIG1 = figure(
    "A paused reader fills two buffers, and then the writer blocks",
    "The path of the bytes in the box, from the sending program at the left to the paused reader at the right.",
    flow("Flow of four stages. The sending program writes into its send buffer, which holds 2.77 MB not sent. The "
         "receiver sent window 0. The receive buffer holds 1.47 MB unread. The reader program is paused.",
         [("nc writes", "write() blocks", "sky"), ("Send buffer", "2.77 MB held", "stone"),
          ("win 0", "buffer full", "acc"), ("Paused reader", "1.47 MB unread", "mint")]),
    flow("Flow of four stages. The sending program writes into its send buffer, which holds 2.77 MB not sent. The "
         "receiver sent window 0. The receive buffer holds 1.47 MB unread. The reader program is paused.",
         [("nc writes", "write() blocks", "sky"), ("Send buffer", "2.77 MB held", "stone"),
          ("win 0", "buffer full", "acc"), ("Paused reader", "1.47 MB unread", "mint")], wide=False),
    "`ss -tn` in the lab box on the test Mac, 3 seconds after `kill -STOP` of the reader.")

TRY1 = sh("in the lab box", """
nc -d -l 127.0.0.1 9000 > /dev/null &
reader=$!
sleep 0.5
nc 127.0.0.1 9000 < /dev/zero &
sleep 0.3; kill -STOP $reader; echo "reader paused"
sleep 3
ss -tn "( sport = :9000 or dport = :9000 )"
ss -tin dport = :9000 | grep -oE "rwnd_limited:[^ ]+|notsent:[0-9]+"
kill -CONT $reader; echo "reader resumed"
sleep 0.5
ss -tn "( sport = :9000 or dport = :9000 )"
kill %2
""")

# ------------------------------------------------------------------ part 3 (the video "tcp-congestion" sits here)
S2 = """The sender keeps a second window, the congestion window (cwnd): its own guess of how much the path can carry. It finds the guess by trying, and it takes each loss as the sign that it went too far.

Somewhere on the path is the slowest link, the bottleneck. A router queue sits in front of it. When packets come faster than the link carries them, the queue fills, and the router drops each packet that does not fit.

A sender that answers loss by sending again at the same speed fills the queue more. In October 1986, the speed from LBL to UC Berkeley, two sites 400 yards apart, fell from 32 kbit/s to 40 bit/s. Van Jacobson describes this congestion collapse in his 1988 paper, which gave TCP congestion control.

The sender never has more in flight than the smaller of cwnd and the receive window. The rules of RFC 5681:

1. Slow start: a new connection starts at 10 segments (RFC 6928), and each ACK adds one. So the window doubles each round trip.
2. Congestion avoidance: above the threshold ssthresh, the window grows by one segment each round trip.
3. Three duplicate ACKs say that one segment is missing. The sender sends it again at once, which is fast retransmit, and halves the window.
4. A retransmission timeout with no ACK at all drops the window to 1 segment, and slow start begins again.

This plain version is Reno. Linux runs CUBIC: `cubic` was the default in the lab box, with `reno` the only other choice. RFC 9438 says that CUBIC is the default in Linux, Windows and Apple systems. After a loss, CUBIC cuts the window to 0.7, not 0.5. Then it grows along a cubic curve of the time since the loss, flat near the old window and steeper past it.

The box made a bottleneck: 20 Mbit/s, a queue of 100 packets and a round trip of 50 ms. The window went from 10 to 186 in 750 ms. At a loss, CUBIC set ssthresh to 137, which is 0.7 of 196. Then the window climbed again and went flat at 196.

Loss costs much speed. Across the same 50 ms with no bottleneck, 10 MB took 1.1 to 2.1 seconds. With 1% of the data segments dropped, it took 20.8 to 24.2 seconds, in three runs of each.

Next action: run the box, and find the sample where ssthresh changes to 137."""

FIG2 = figure(
    "CUBIC grew the window to 186, cut it to 137 at a loss, and went flat at 196",
    "The congestion window of one connection in segments, read with `ss -ti` at six moments of the box.",
    bars([("0 ms, start", 10, "10", "stone"),
          ("250 ms, slow start", 77, "77", "stone"),
          ("500 ms", 169, "169", "stone"),
          ("750 ms", 186, "186", "stone"),
          ("1,000 ms, after a loss", 137, "137", "stone"),
          ("6,000 ms, flat", 196, "196", "mint")], 196,
         "Bars of the congestion window: 10 at 0 ms, 77 at 250 ms, 169 at 500 ms, 186 at 750 ms, 137 at 1,000 ms after "
         "a loss, and 196 at 6,000 ms.", 4),
    bars([("0 ms", 10, "10", "stone"),
          ("250 ms", 77, "77", "stone"),
          ("500 ms", 169, "169", "stone"),
          ("750 ms", 186, "186", "stone"),
          ("1,000 ms, after a loss", 137, "137", "stone"),
          ("6,000 ms, flat", 196, "196", "mint")], 196,
         "Bars of the congestion window: 10 at 0 ms, 77 at 250 ms, 169 at 500 ms, 186 at 750 ms, 137 at 1,000 ms after "
         "a loss, and 196 at 6,000 ms.", 4, wide=False),
    "One run in the privileged lab box on the test Mac: netem on the loopback card, 25 ms each way, 20 Mbit/s, 100 packets.")

TRY2 = sh("in the privileged lab box", """
ip link set lo mtu 1500
nc -d -l -k 127.0.0.1 9100 > /dev/null &
ip tcp_metrics flush all
tc qdisc add dev lo root netem delay 25ms rate 20mbit limit 100
sleep 0.5
head -c 15000000 /dev/zero | nc -N 127.0.0.1 9100 &
for i in $(seq 0 24); do printf "%5d ms " $((i*250)); ss -tin dst 127.0.0.1:9100 | grep -oE " (cwnd|ssthresh):[0-9]+" | tr -d "\\n"; echo; sleep 0.25; done
wait %2
tc -s qdisc show dev lo | head -2
""")

# ------------------------------------------------------------------ part 4
S3 = """A request sent as two small writes, then a read, waits about 40 ms on Linux. Write each request with one `write()`, or set `TCP_NODELAY`.

Two rules, each good alone, meet here:

- Nagle's rule (RFC 896): while sent data has no ACK, hold new small data. Send it all when the ACK comes. Full segments still go at once. A burst of small writes then costs one packet for each round trip.
- The delayed ACK (RFC 1122): the receiver waits a little before it ACKs, so that the ACK can go with the answer. The delay must be less than 0.5 seconds.

Now take a client that writes a 12-byte header, then a 100-byte body, then reads the reply:

1. The header goes at once: no data was in flight.
2. The body is small, and the header has no ACK yet. Nagle holds the body.
3. The server has half a request and nothing to send. It delays its ACK.
4. The delayed-ACK timer fires. The ACK comes back, Nagle sends the body, and the server answers.

Each side waits for the other. `Nagle.java` sends 50 such requests on `127.0.0.1`, where a round trip takes some microseconds. In the lab box, three runs gave a middle value of 42.86 to 42.96 ms for each request with Nagle on. With `TCP_NODELAY`, it was 0.02 to 0.05 ms.

The client log says 43 ms, and a server log shows an answer in microseconds. Both are right: the body waited in the kernel of the client.

Both fixes go in the client:

1. Write each message with one `write()`. Build it in one buffer, or use a `BufferedOutputStream` and flush one time.
2. Turn Nagle off: `socket.setTcpNoDelay(true)`, or `StandardSocketOptions.TCP_NODELAY` on a channel. A plain `java.net.Socket` has Nagle on: `Nagle.java` uses the default for its first run.

Next action: run `Nagle.java`, and compare the two middle values."""

def fig3(wide):
    return sequence(
        "Sequence of two parties. The client sends the 12-byte header. Nagle holds the 100-byte body in the client "
        "kernel. The server delays its ACK for about 40 ms. Then it sends the ACK, the client sends the body, and the "
        "server replies.",
        [(("Client: write, write, read", "Client"), "sky"), (("Server", "Server"), "mint")],
        [("call", 0, 1, ("12-byte header", "header")),
         ("note", 0, ("Nagle holds the body", "body held"), "stone"),
         ("note", 1, ("ACK delayed: about 40 ms", "ACK waits 40 ms"), "acc"),
         ("reply", 1, 0, "ACK"),
         ("call", 0, 1, ("100-byte body", "body")),
         ("reply", 1, 0, ("2-byte reply", "reply"))], wide=wide)

FIG3 = figure(
    "The body waits about 40 ms in the client for a delayed ACK",
    "One request of `Nagle.java` with Nagle on, from the top to the bottom.",
    fig3(True), fig3(False),
    "Three runs in the lab box on the test Mac: a middle value of 42.86 to 42.96 ms, and 0.02 to 0.05 ms with `TCP_NODELAY`.")

TRY3 = {"lang": "bash", "title": "in the lab box", "src": "java /labs/net/src/demo/java/sfz/net/l08/demo/Nagle.java\n",
        "file": f"{lab}/demo/java/sfz/net/l08/demo/Nagle.java"}

# ------------------------------------------------------------------ the record
L = {
 "id": "net-08",
 "format": 2,
 "title": "TCP performance: windows, congestion control and Nagle",
 "minutes": 0,
 "goal": "By the end, you can compute the speed limit of one TCP connection from its window and its round trip. You can tell the limit of the receiver from the limit of the network. You can also find and fix the 40 ms wait that small writes cause.",
 "before": [
  {"id": "net-07", "idea": "TCP numbers each byte, and an ACK names the next byte that the receiver expects."},
  {"id": "net-06", "idea": "A stop-and-wait sender sends one message for each round trip, and sends again after a timeout."}
 ],
 "warmup": {
  "q": "A nightly copy to a bank 70 ms away uses one TCP connection with a 64 KB window, on a line of 1 Gbit/s. About how fast can it go?",
  "options": ["About 125 MB a second, the speed of the line", "About 0.94 MB a second",
              "About 64 MB a second", "About 14 MB a second"],
  "answer": 1,
  "why": "One connection moves at most one window for each round trip: 64 KB / 0.070 s is about 0.94 MB a second. The line speed does not change it. In the lab box, a 16 KB buffer moved 0.35 MB a second across 62 ms."
 },
 "sections": [
  {"h": "The speed limit of one connection: one window per round trip", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 7323: TCP Extensions for High Performance", "url": RFC + "rfc7323.html", "kind": "docs"}],
   "try": {"title": "Throughput follows the window", "minutes": 4,
    "steps": [f"From the `labs` folder, start the privileged lab box: `{PRIV}`.",
              "The first two lines give the loopback card a packet size of 1,500 bytes and 25 ms of delay each way.",
              "Predict the speeds of 16 KB and 64 KB from window / round trip. Then run the box."],
    "code": TRY0,
    "expect": "From one run on the test Mac:\n\n```text\nrtt min/avg/max/mdev = 57.243/62.761/66.469/3.978 ms\nreceive buffer 16 KB:     0.79 MB in 2.2 s =   0.35 MB/s\nreceive buffer 64 KB:     3.21 MB in 2.4 s =   1.33 MB/s\nreceive buffer 1024 KB:   7.73 MB in 2.4 s =   3.17 MB/s\nreceive buffer auto:     39.45 MB in 2.0 s =  19.32 MB/s\nnet.core.rmem_max = 212992\nnet.ipv4.tcp_rmem = 4096\t131072\t6291456\n```\n\nThe round trip is about 62 ms, not 50: the lab box adds about 10 ms. The three sizes set by hand gave the same speeds in three runs. The kernel-sized run changed most: 19.32, 2.08 and 11.08 MB a second. Your speeds are different."}},
  {"h": "Flow control: the receiver says how much room it has", "body": S1, "figure": FIG1,
   "refs": [{"title": "RFC 9293: Transmission Control Protocol", "url": RFC + "rfc9293.html", "kind": "docs"}],
   "try": {"title": "Pause the reader", "minutes": 3,
    "steps": ["In the lab box, the first lines start a reader that throws the bytes away, and a writer that sends zeros with no end.",
              "`kill -STOP` freezes the reader, as a long pause freezes a Java program. Its socket stays open.",
              "Predict Recv-Q and Send-Q 3 seconds later. Then run the box."],
    "code": TRY1,
    "expect": "From one run on the test Mac:\n\n```text\nreader paused\nState Recv-Q  Send-Q  Local Address:Port  Peer Address:Port Process\nESTAB 0       2771589     127.0.0.1:58444    127.0.0.1:9000\nESTAB 1471867 0           127.0.0.1:9000     127.0.0.1:58444\nrwnd_limited:2965ms(89.6%)\nnotsent:2771589\nreader resumed\nState Recv-Q Send-Q Local Address:Port  Peer Address:Port Process\nESTAB 0      32821      127.0.0.1:58444    127.0.0.1:9000\nESTAB 65483  0          127.0.0.1:9000     127.0.0.1:58444\n```\n\nThe socket on port 9000 holds 1.47 MB unread, and the sending socket holds 2.77 MB, none of it sent. Half a second after the reader resumed, both queues were small again, and the bytes moved. Your numbers are different."}},
  {"h": "Congestion control: the sender guesses what the road can take", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 5681: TCP Congestion Control", "url": RFC + "rfc5681.html", "kind": "docs"},
            {"title": "RFC 9438: CUBIC for Fast and Long-Distance Networks", "url": RFC + "rfc9438.html", "kind": "docs"},
            {"title": "Jacobson: Congestion Avoidance and Control (1988)", "url": "https://ee.lbl.gov/papers/congavoid.pdf", "kind": "read"}],
   "try": {"title": "Watch the congestion window of the kernel", "minutes": 4,
    "steps": ["In the privileged lab box, the `tc` line makes a bottleneck: 25 ms each way, 20 Mbit/s and a queue of 100 packets.",
              "`ip tcp_metrics flush all` makes Linux forget what it learned about this path before.",
              "The box sends 15 MB and reads `cwnd` and `ssthresh` each 250 ms. Predict the first loss, and run it."],
    "code": TRY2,
    "expect": "From one run on the test Mac (some rows trimmed):\n\n```text\n    0 ms  cwnd:10\n  250 ms  cwnd:77\n  500 ms  cwnd:169 ssthresh:163\n  750 ms  cwnd:186 ssthresh:163\n 1000 ms  cwnd:137 ssthresh:137\n 2000 ms  cwnd:165 ssthresh:137\n 3000 ms  cwnd:183 ssthresh:137\n 4000 ms  cwnd:192 ssthresh:137\n 5000 ms  cwnd:196 ssthresh:137\n 6000 ms  cwnd:196 ssthresh:137\nqdisc netem 8008: root refcnt 2 limit 100 delay 25ms rate 20Mbit\n Sent 15947446 bytes 14355 pkt (dropped 2, overlimits 0 requeues 0)\n```\n\nThe window started at 10 and passed 160 in half a second. ssthresh 163 came before the drops. RFC 9438 asks CUBIC to end slow start early with HyStart++, when the round trip grows. Then netem dropped 2 packets, ssthresh went to 137, and the window went flat at 196. Your numbers are different."}},
  {"h": "Small messages: Nagle's rule meets the delayed ACK", "body": S3, "figure": FIG3,
   "refs": [{"title": "RFC 896: Congestion Control in IP/TCP Internetworks", "url": RFC + "rfc896.html", "kind": "docs"},
            {"title": "RFC 1122: Requirements for Internet Hosts, section 4.2.3.2", "url": RFC + "rfc1122.html", "kind": "docs"}],
   "try": {"title": "Measure the 40 ms wait", "minutes": 3,
    "steps": ["In the lab box, read `Nagle.java`. Each of 50 requests is a 12-byte header, a 100-byte body and a 2-byte reply.",
              "It runs once with Nagle on, the Java default, and once with `TCP_NODELAY`.",
              "Predict the middle time for each request in both runs. Then run it."],
    "code": TRY3,
    "expect": "From one run on the test Mac:\n\n```text\nTCP_NODELAY false median  42.86 ms   slowest  51.30 ms   all 50 took  2123 ms\nTCP_NODELAY true  median   0.02 ms   slowest   0.11 ms   all 50 took     1 ms\n```\n\nWith Nagle on, 50 requests took 2.1 seconds on a path with a round trip of microseconds. Three runs gave 42.86, 42.87 and 42.96 ms with Nagle on. Your times are a little different."}}
 ],
 "analogy": "A warehouse sends parcels by van to a shop far away. It keeps several vans on the road, and each signed note from the shop frees a place for one more: the window. The note also says how much shelf space the shop has left: flow control. A narrow bridge with a small car park limits the road, and the warehouse finds that limit only when vans are turned away: congestion control. The picture breaks at the bridge: a real driver sees the queue, and a sender sees only the lost parcels.",
 "in_your_world": "A slow copy between two regions on a fast line is often one connection with a small window. Check the round trip and the buffer sizes before you buy a bigger line. A large Recv-Q in `ss` on your service means that your program reads slowly. A client that waits 40 ms on each small request writes it in pieces with Nagle on.",
 "mistake": "The usual mistake is to set `SO_RCVBUF` or `SO_SNDBUF` by hand to make a transfer faster. On Linux that turns off the automatic growth of the buffer, and the size is capped at `rmem_max`. In the lab box, 1 MB set by hand gave 3.17 MB a second, and no size gave 2.08 to 19.32 MB a second.",
 "worked": {
  "title": "The speed limit of a nightly copy, by hand",
  "steps": [
   {"say": "The window is 64 KB, and the round trip is 70 ms. One window goes each round trip.", "lang": "text",
    "code": "65,536 bytes / 0.070 s = 936,229 bytes a second, about 0.94 MB/s"},
   {"say": "The line carries 1 Gbit/s. Divide by 8 for bytes.", "lang": "text",
    "code": "1,000,000,000 / 8 = 125,000,000 bytes a second = 125 MB/s"},
   {"say": "To fill the line, the window must hold one round trip of bytes: the bandwidth-delay product.", "lang": "text",
    "code": "125 MB/s × 0.070 s = 8.75 MB in flight"},
   {"say": "The window field holds 65,535 at most. Find the window scale that can say 8.75 MB.", "lang": "text",
    "code": "wscale 7: 8,750,000 / 128 = 68,360, more than 65,535\nwscale 8: 8,750,000 / 256 = 34,180, which fits"}
  ]
 },
 "lab": {
  "title": "A congestion window simulator and a Nagle model",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l08/Reno.kt", f"{lab}/main/kotlin/sfz/net/l08/Sawtooth.kt",
            f"{lab}/main/kotlin/sfz/net/l08/NagleSender.kt", f"{lab}/main/kotlin/sfz/net/l08/WriteWriteRead.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 15 tests failed. `WriteWriteRead.kt` is given.",
   "In `Reno.kt`, write `onAck`, `onTripleDuplicateAck` and `onTimeout`. The first five tests of `RenoTest` check them.",
   "In `Sawtooth.kt`, write `sawtooth`, the four rules as a loop over round trips. Then write `cubicWindow` from its KDoc.",
   "In `NagleSender.kt`, write `write` and `onAck`, with Nagle's rule in one place.",
   "Run the tests until all 15 pass, with the 40 ms wait on `127.0.0.1` in `NagleTest`."
  ],
  "hints": [
   "Slow start is `cwnd += 1` for each ACK. The doubling comes from `cwnd` ACKs in each round trip.",
   "In congestion avoidance, count ACKs in the field `acked`, and add one segment when the count reaches `cwnd`. The tests expect whole numbers.",
   "Give `NagleSender` one private `flush()` for `write` and `onAck`. With `noDelay` or nothing in flight, it sends all; else only full `mss` pieces."
  ],
  "done_when": "All 15 tests in `RenoTest` and `NagleTest` pass."
 },
 "drill": {
  "title": "Reno by hand",
  "minutes": 4,
  "prompt": "Close the lesson. A Reno sender starts at 10 segments on a path that holds 100. Write the window at the start of each of the first 8 round trips. Then write what occurs after a timeout. Compare with the answer.",
  "answer": {"lang": "text", "src": "round   cwnd   why\n1       10     start (RFC 6928)\n2       20     slow start: doubles\n3       40\n4       80\n5       160    more than 100: the queue drops 60, three duplicate ACKs\n6       80     halved, ssthresh 80\n7       81     +1 each round trip\n8       82\n\nafter a timeout: cwnd 1, ssthresh half of the window, then slow start again\n"}
 },
 "recap": [
  "One connection moves at most one window for each round trip, so a long path needs a large window.",
  "The receiver gives its free buffer space in each ACK, and a paused reader stops the writer with a window of 0.",
  "The sender guesses the capacity of the path with a congestion window that grows until a loss, and Linux uses CUBIC.",
  "Nagle's rule and the delayed ACK together make write-write-read wait about 40 ms: write once, or set `TCP_NODELAY`."
 ],
 "quiz": [
  {"q": "A service in one region copies backups to a store 80 ms away at 0.8 MB a second, on a line of 10 Gbit/s. The program sets `SO_RCVBUF` to 64 KB. What is the first fix?",
   "options": ["Buy a faster line", "Remove the buffer setting and let the kernel size it",
               "Set `TCP_NODELAY` on both sides", "Turn off congestion control"],
   "answer": 1,
   "why": "64 KB / 0.080 s is about 0.8 MB a second: the window is the limit, not the line. On Linux, a size set by hand also stops the automatic growth. In the lab box, a 64 KB buffer gave 1.33 MB a second across 62 ms."},
  {"q": "`ss -tn` on an order service shows Recv-Q 4,000,000 on its connection from the gateway. Where is the slow part?",
   "options": ["The order service reads slowly", "The network between the two drops packets",
               "The gateway reads slowly", "The congestion window of the gateway is too small"],
   "answer": 0,
   "why": "Recv-Q is bytes that arrived in this kernel, and the program did not read. The fault is in this program, for example a long pause. A large Send-Q points to the other side or to the network."},
  {"q": "A Reno sender has a congestion window of 90 segments when three duplicate ACKs arrive. What is the window next?",
   "options": ["1 segment", "90 segments", "45 segments", "63 segments"],
   "answer": 2,
   "why": "Reno halves the window on three duplicate ACKs, then adds one segment each round trip. CUBIC cuts to 0.7, which gives 63. A timeout drops the window to 1."},
  {"q": "A Java client sends each request as a 12-byte header and a body, in two `write()` calls on a plain `Socket`. Each request takes about 43 ms on Linux, and the server logs 1 ms. What is the cause?",
   "options": ["The server is slow to read", "The round trip of the network is 43 ms",
               "Nagle holds the body until the delayed ACK of the server", "The congestion window starts small"],
   "answer": 2,
   "why": "The header goes at once, and Nagle holds the small body until an ACK comes. The server delays its ACK, hoping to send it with an answer. In the lab box, the middle value was about 43 ms on a round trip of microseconds, and 0.02 to 0.05 ms with `TCP_NODELAY`."},
  {"q": "In the capture of the lesson on TCP connections, an ACK showed `win 512`, and both SYNs carried `wscale 7`. What window does the ACK give?",
   "options": ["512 bytes", "65,536 bytes", "512 segments", "3,584 bytes"],
   "answer": 1,
   "why": "With window scaling, the 16-bit field is multiplied by 2 to the power of the scale: 512 × 128 = 65,536 bytes. The scale counts only when both SYNs carry the option (RFC 7323).",
   "from": "net-07"}
 ],
 "terms": [
  {"term": "Sliding window", "plain": "The bytes that the sender can have in flight with no ACK yet; each ACK moves it on."},
  {"term": "Bandwidth-delay product", "plain": "The bandwidth of a path times its round trip: the window that fills the path."},
  {"term": "Receive window", "plain": "The free space in the receive buffer, given in each ACK."},
  {"term": "Flow control", "plain": "A slow receiver slows the sender down with its receive window."},
  {"term": "Congestion window (cwnd)", "plain": "The guess of the sender of how much the path can carry."},
  {"term": "Slow start", "plain": "The start of a connection, where the congestion window doubles each round trip."},
  {"term": "Nagle's rule", "plain": "Hold small data while sent data has no ACK, then send it together."},
  {"term": "Delayed ACK", "plain": "The receiver waits a little before it ACKs, to send the ACK with data."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why a backup to another region moves at 1 MB a second on a 10 Gbit/s line. Explain the limit, and what to check first.",
  "answer": "One TCP connection moves at most one window each round trip. At 1 MB a second across 70 ms, the window is about 70 KB, far below the 8.75 MB that 1 Gbit/s needs at that distance. So check the round trip, and check whether the program sets a socket buffer by hand, which caps the window and stops its growth. If the window is large, look for loss: 1% loss made a transfer ten times slower in the lab box."
 },
 "deeper": {
  "minutes": 6,
  "body": "RFC 5681 has the full rules of Reno, and RFC 9438 has CUBIC, its curve and its constants: C is 0.4 and beta is 0.7. The lab function `cubicWindow` uses them.\n\nTCP gives bytes to the program only in order. So one lost segment holds back all the bytes after it, also bytes of other requests on the same connection. This is head-of-line blocking. The lesson on HTTP/1.1, HTTP/2 and HTTP/3 over QUIC shows how QUIC avoids it."
 },
 "sources": [
  {"title": "RFC 5681: TCP Congestion Control", "url": RFC + "rfc5681.html"},
  {"title": "RFC 9438: CUBIC for Fast and Long-Distance Networks", "url": RFC + "rfc9438.html"},
  {"title": "RFC 7323: TCP Extensions for High Performance", "url": RFC + "rfc7323.html"},
  {"title": "Jacobson: Congestion Avoidance and Control (1988)", "url": "https://ee.lbl.gov/papers/congavoid.pdf"},
  {"title": "RFC 896 and RFC 1122: Nagle's rule and the delayed ACK", "url": RFC + "rfc896.html"}
 ]
}


def minutes(L, video=0):
    words = sum(len(re.sub(r"```.*?```", "", s["body"], flags=re.S).split()) for s in L["sections"])
    t = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) \
        + len(L["quiz"]) + 1 + L["drill"]["minutes"] + video
    return words, t


VIDEO_MIN = 4.7   # tcp-congestion.mp4, 280 s
words, t = minutes(L, VIDEO_MIN)
L["minutes"] = int(5 * round(t / 5))
# the stage: the lesson in steps, at the top of the page (brief/gen/net08_stage.py)
from net08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/net-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, words, "words", round(t, 1), "min ->", L["minutes"])
