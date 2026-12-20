#!/usr/bin/env python3
"""The story video of net-11, "HTTP/1.1, HTTP/2 and HTTP/3 over QUIC": writes content/story/net-11.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/net11_stage.py): the same baggage belt, the
same people and the same objects, and it plays alone.

The plan:
- The place: the baggage belt of an airport. The answers of the bank come to your payments app as bags on one belt.
- The people: Ben, your payments app (the client, at the front end of the belt), and Nina, the bank (the server, who puts each answer on the belt). Each colour of bag is one request (an HTTP/2 stream).
- The stake: ten card checks of 300 ms each take 3.06 to 3.10 s on one HTTP/1.1 connection, and one lost segment later makes every answer on one HTTP/2 connection late.
- Steps 1 to 4 (part 1): the belt and the people; a request is plain text and Content-Length ends the answer (curl -v); ten in a row took 3.06 to 3.10 s, head-of-line blocking; ten connections took 0.32 to 0.33 s, and each pays its handshakes.
- Steps 5 to 8 (part 2): a stream tag on each bag and the 9-byte frame header (Http2Codec.decode); one WINDOW_UPDATE header by hand, frame types, 16,384 bytes, HPACK 36 then 12 bytes; a sequence diagram of the capture (three HEADERS frames out before any answer, answers 3, 1, 5); ten requests on one connection in 0.32 to 0.33 s, ALPN h2.
- Steps 9 to 12 (part 3): tc netem and iptables drop one answer segment; a sequence diagram of duplicate ACKs and the resend, with HolModel.tcp; all three HTTP/2 requests late by 95 to 124 ms; on HTTP/1.1 one request 326 to 347 ms late, because no duplicate ACK came and the retransmission timer decided.
- Steps 13 to 16 (part 4): QUIC gives each stream its own belt (HolModel.quic); the model test: TCP 76, 76, 76 ms against QUIC 28, 76, 30 ms; TLS inside the first QUIC packets (0.8 to 1.6 ms against 14 to 20 ms) and connection IDs; Alt-Svc, no HTTP/3 in curl 8.5.0 or JDK 25, JEP 517 in JDK 26.
- Step 17: how to do it on your own computer: the lab box, H2Server, curl, the 13 tests, Http2Frames.kt and HolModel.kt.
- Step 18: the return.
- The first fix that fails: more belts (ten HTTP/1.1 connections). It is fast, but each connection pays its own TCP and TLS handshakes; and tags on the bags (HTTP/2) fail when one bag jams, because TCP keeps one order for all.
- The turn: QUIC gives each stream its own byte order, so a lost packet holds up only its own stream.
- The real thing: curl -v and its timings, the 9-byte frame header in Http2Frames.kt, the tshark capture, the tc netem and iptables box, HolModel.tcp and HolModel.quic with their test, the alt-svc header, in code panels.
- The cost or the limit: HTTP/2 makes each loss hit each request in flight; HTTP/1.1 limits a loss to one request but it waits longer; QUIC under loss was not measured in the lesson (the model follows RFC 9000); JDK 25 has no HTTP/3 client.
- The return: back at the belt, between services in one data center loss is rare and one HTTP/2 connection is enough. In your code, look for the HTTP version of each client, and measure it under loss with tc netem.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from net11_stage import STAGE, NL, LB, ALL, ONE, TAGGED   # noqa: E402
from flat import seq                                       # noqa: E402

LAB = ROOT / "labs/net/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-net-09")
LESSON = json.loads((ROOT / "content/lessons/net-11.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "frames": (LAB / "solution/kotlin/sfz/net/l11/Http2Frames.kt").read_text(),
    "hol": (LAB / "solution/kotlin/sfz/net/l11/HolModel.kt").read_text(),
    "holtest": (LAB / "test/kotlin/sfz/net/l11/HolModelTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "drill": LESSON["drill"]["answer"]["src"],
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "note": (ROOT / "brief/retrofit/net-11.md").read_text(),
    "task": "cd labs",
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in ("h2", "hol1", "hol2", "hol3"):
        p = RUN / f"{f}.txt"
        if p.exists():
            SRC["run_" + f] = p.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


START = {"belt": {"bags": ONE}, "watch": {"value": 0.1}}
JAM = {"belt": {"bags": TAGGED, "jam": 5, "stop": True}, "watch": {"value": 0.1}}
ROWS = [["", "green"], ["", "", "", "blue"], ["", "", "", "", "", "red"]]
LANES = {"belt": {"lanes": True, "rows": ROWS}, "watch": {"value": 0.1}}
LANES_JAM = {"belt": {"lanes": True, "rows": ROWS, "jam": [2, 5]}, "watch": {"value": 0.1}}
REQ = [[LB, "req", 0, "back"], [NL, "req", 700, "back"]]
ANS = [[NL, "back", 0], [LB, "back", 800]]

SEQ_H2 = seq(["Ben, curl", "Nina, H2Server"], [
    {"from": "Ben, curl", "to": "Nina, H2Server", "label": "Magic, SETTINGS[0]"},
    {"from": "Ben, curl", "to": "Nina, H2Server", "label": "HEADERS[1]: GET /auth/1"},
    {"from": "Ben, curl", "to": "Nina, H2Server", "label": "HEADERS[3]: GET /auth/2"},
    {"from": "Ben, curl", "to": "Nina, H2Server", "label": "HEADERS[5]: GET /auth/3"},
    {"from": "Nina, H2Server", "to": "Ben, curl", "label": "SETTINGS[0]", "kind": "reply"},
    {"from": "Nina, H2Server", "to": "Ben, curl", "label": "HEADERS[3], DATA[3]", "kind": "reply"},
    {"from": "Nina, H2Server", "to": "Ben, curl", "label": "HEADERS[1], DATA[1]", "kind": "reply"},
    {"from": "Nina, H2Server", "to": "Ben, curl", "label": "HEADERS[5], DATA[5]", "kind": "reply"},
], label="HTTP/2 on one connection: three HEADERS frames leave before any answer, and the answers come in the order 3, 1, 5")

K, A = "Ben's kernel", "Ben's app"
SEQ_TCP = seq(["Nina, bank", K, A], [
    {"from": "Nina, bank", "to": K, "label": "segment 1: lost"},
    {"from": "Nina, bank", "to": K, "label": "segment 2"},
    {"from": "Nina, bank", "to": K, "label": "segment 3"},
    {"from": K, "to": "Nina, bank", "label": "duplicate ACK", "kind": "reply"},
    {"from": K, "to": "Nina, bank", "label": "duplicate ACK", "kind": "reply"},
    {"from": "Nina, bank", "to": K, "label": "segment 1 again"},
    {"from": K, "to": A, "label": "streams 1, 3 and 5"},
], label="TCP: the kernel keeps segments 2 and 3 after the hole, asks again with duplicate ACKs, and gives all three answers after the resend")

STORY = {
    "slug": "net-11", "lesson": "net-11", "section": 0,
    "title": "One belt, many bags: HTTP/1.1, HTTP/2 and HTTP/3 over QUIC",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": STAGE["things"],
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: HTTP/1.1, one answer at a time
        {"part": 0, "title": "Ten card checks wait at one baggage belt",
         "chips": ["One belt: one TCP connection", "A bag: a segment of bytes", "Each check takes 300 ms"],
         "show": ALL, "set": START,
         "beats": [
             {"say": "It is a busy morning for your payments app. Ben, your app, waits at the end of a baggage belt.",
              "mark": ["ben"], "notes": [["top", "Ben: your payments app", "sand"]]},
             {"say": "Nina, the bank, stands at the far end. She puts each answer on the belt as a bag.",
              "mark": ["nina"], "move": ANS, "notes": [["top", "Nina: the bank", "sand"]]},
             {"say": "In the code, the belt is one TCP connection, and a bag is a segment of bytes.",
              "voice": "In the code, the belt is one T C P connection, and a bag is a segment of bytes.",
              "mark": ["belt"], "notes": [["top", "the belt: one connection", "sand"]]},
             {"say": "Ben needs ten card checks, and the bank takes 300 ms for each check.",
              "voice": "Ben needs ten card checks, and the bank takes three hundred milliseconds for each check.",
              "mark": ["watch"], "notes": [["right", "10 checks, 300 ms each", "plain"]]},
             {"say": "Make a guess: on one belt, how long do ten checks take?",
              "mark": ["watch"]},
         ]},
        {"part": 0, "title": "A plain text request ends at a known length",
         "chips": ["A request line, headers, an empty line", "`Content-Length: 24` ends the answer",
                   "No label names the request"],
         "show": ALL, "set": START,
         "code": {"title": "Output of curl -v", "lines": cut("box1 run_h2",
             "> GET /auth/1 HTTP/1.1",
             "> Host: 127.0.0.1:8080",
             "< HTTP/1.1 200 OK",
             "< Content-Length: 24",
             "hello from connection 1",
             "* Re-using existing connection ...",
             "> GET /auth/2 HTTP/1.1")},
         "beats": [
             {"say": "Ben sends each request as plain text: a request line, header lines, and an empty line.",
              "mark": ["ben"], "line": [0, 1], "move": REQ},
             {"say": "The answer has the same shape, with a status line on top: `HTTP/1.1 200 OK`.",
              "voice": "The answer has the same shape, with a status line: H T T P one point one, two hundred, OK.",
              "mark": ["nina"], "line": [2], "move": ANS},
             {"say": "TCP has no marks between messages. So Ben finds the end of the answer from `Content-Length: 24`.",
              "voice": "T C P has no marks between messages. So Ben finds the end of the answer from the content length, twenty-four bytes.",
              "mark": ["ben"], "line": [3, 4], "notes": [["left", "the body: 24 bytes", "plain"]]},
             {"say": "The end is known, so the same belt carries the second request. curl reports that it reuses the connection.",
              "voice": "The end is known, so the same belt carries the second request. Curl reports that it reuses the connection.",
              "mark": ["belt"], "line": [5, 6], "move": REQ},
             {"say": "But no bag carries a label with its request. So the answers must come back in the order of the requests.",
              "mark": ["belt"], "notes": [["top", "no label on the bag", "danger"]]},
         ]},
        {"part": 0, "title": "Ten answers in a row took three seconds",
         "chips": ["Ten requests, one connection", "3.06 to 3.10 s", "Head-of-line blocking"],
         "show": ALL, "set": START,
         "code": {"title": "Output in the lab box", "lines": cut("box1 run_h2",
             "TIMEFORMAT='took %R s'",
             "time curl -s $(urls)",
             "took 3.101 s",
             "new connections: 1")},
         "beats": [
             {"say": "Ben sends the first check. While the bank works for 300 ms, nothing else moves on the belt.",
              "voice": "Ben sends the first check. While the bank works for three hundred milliseconds, nothing else moves on the belt.",
              "mark": ["belt"], "line": [1], "move": REQ},
             {"say": "Then the next check, and the next. Ten checks in a row took 3.06 to 3.10 seconds.",
              "voice": "Then the next check, and the next. Ten checks in a row took three point zero six to three point one seconds.",
              "mark": ["watch"], "line": [2], "set": {"watch": {"value": 0.99}},
              "notes": [["top", "3.06 to 3.10 s", "danger"]]},
             {"say": "That is ten times 300 ms, on one connection.",
              "voice": "That is ten times three hundred milliseconds, on one connection.",
              "mark": ["watch"], "line": [3], "set": {"watch": {"value": 0.99}}},
             {"say": "The first bag in the line holds up each bag behind it. This is head-of-line blocking.",
              "mark": ["belt"], "set": {"watch": {"value": 0.99}}, "notes": [["top", "head-of-line blocking", "danger"]]},
         ]},
        {"part": 0, "title": "More belts are fast, but each costs handshakes",
         "chips": ["`--parallel --http1.1`", "0.32 to 0.33 s, 10 connections", "Each pays TCP and TLS handshakes"],
         "show": ALL, "set": dict(START, watch={"value": 0.99}),
         "code": {"title": "Output in the lab box", "lines": cut("box1 run_h2",
             "time curl -s --parallel ...",
             "  --parallel-max 10 --http1.1 $(urls)",
             "took 0.326 s",
             "new connections: 10")},
         "beats": [
             {"say": "The only HTTP/1.1 fix is more belts. Ben opens ten connections and sends the ten checks in parallel.",
              "voice": "The only H T T P one point one fix is more belts. Ben opens ten connections and sends the ten checks in parallel.",
              "mark": ["ben"], "line": [0, 1], "move": REQ},
             {"say": "They took 0.32 to 0.33 seconds: one wait of 300 ms.",
              "voice": "They took zero point three two to zero point three three seconds: one wait of three hundred milliseconds.",
              "mark": ["watch"], "line": [2], "set": {"watch": {"value": 0.1}}},
             {"say": "But the bank counted ten new connections. Each one pays its own TCP and TLS handshakes.",
              "voice": "But the bank counted ten new connections. Each one pays its own T C P and T L S handshakes.",
              "mark": ["nina"], "line": [3], "set": {"watch": {"value": 0.1}},
              "notes": [["left", "10 connections, 10 handshakes", "danger"]]},
             {"say": "Each new connection also starts with a small congestion window. Can one belt carry all ten checks?",
              "mark": ["belt"], "set": {"watch": {"value": 0.1}}},
         ]},
        # ================= part 2: HTTP/2, a tag on each bag
        {"part": 1, "title": "A stream tag on each bag names its request",
         "chips": ["HTTP/2: streams 1, 3, 5", "A 9-byte frame header", "Answers in any order"],
         "show": ALL, "set": {"belt": {"bags": TAGGED}, "watch": {"value": 0.1}},
         "code": {"title": "Http2Frames.kt", "lines": cut("frames",
             "val length = (u8(bytes, at) shl 16) or ...",
             "val type = u8(bytes, at + 3)",
             "val flags = u8(bytes, at + 4)",
             "val stream = (u32(bytes, at + 5)",
             "  and 0x7FFF_FFFFL).toInt()",
             "val start = at + 9")},
         "beats": [
             {"say": "HTTP/2 puts a tag on each bag. In the code, each passenger is a stream, with a number: 1, 3, 5.",
              "voice": "H T T P two puts a tag on each bag. In the code, each passenger is a stream, with a number: one, three, five.",
              "mark": ["belt"], "notes": [["top", "a colour: one stream", "sand"]]},
             {"say": "HTTP/2 cuts each message into frames, and each frame carries the number of its stream.",
              "voice": "H T T P two cuts each message into frames, and each frame carries the number of its stream.",
              "mark": ["belt"]},
             {"say": "Each frame starts with a 9-byte header: a length of three bytes, a type and flags.",
              "voice": "Each frame starts with a nine-byte header: a length of three bytes, a type and flags.",
              "mark": ["belt"], "line": [0, 1, 2]},
             {"say": "The last four bytes hold the stream id. The receiver puts the frames of each stream back together.",
              "voice": "The last four bytes hold the stream I D. The receiver puts the frames of each stream back together.",
              "mark": ["ben"], "line": [3, 4, 5]},
             {"say": "So a slow answer no longer blocks the others. Nina sends each answer when it is ready.",
              "mark": ["nina"], "move": ANS, "notes": [["left", "each answer when ready", "mint"]]},
         ]},
        {"part": 1, "title": "Nine bytes give the type and the stream",
         "chips": ["A 9-byte header, read by hand", "Type 8: more room for stream 3", "A frame holds 16,384 bytes at most"],
         "show": ALL, "set": {"belt": {"bags": TAGGED}, "watch": {"value": 0.1}},
         "code": {"title": "One frame header, by hand", "lines": cut("drill",
             "00 00 04      length 4",
             "08            type 8: WINDOW_UPDATE",
             "00            no flags",
             "00 00 00 03   stream 3")},
         "beats": [
             {"say": "Make a guess: what do these nine bytes say?",
              "mark": ["belt"]},
             {"say": "The first three bytes give the length: four. Type 8 is a window update, for flow control.",
              "voice": "The first three bytes give the length: four. Type eight is a window update, for flow control.",
              "mark": ["belt"], "line": [0, 1]},
             {"say": "No flags, and stream 3. So the receiver gives stream 3 more room.",
              "voice": "No flags, and stream three. So the receiver gives stream three more room.",
              "mark": ["ben"], "line": [2, 3]},
             {"say": "HEADERS frames carry the headers, and DATA frames carry the body. By default, a frame carries at most 16,384 bytes.",
              "voice": "Headers frames carry the headers, and data frames carry the body. By default, a frame carries at most sixteen thousand three hundred eighty-four bytes.",
              "mark": ["belt"], "notes": [["top", "at most 16,384 bytes", "plain"]]},
             {"say": "HPACK compresses the headers. On the test Mac, the first request had 36 bytes of headers, and the next two had 12.",
              "voice": "H pack compresses the headers. On the test Mac, the first request had thirty-six bytes of headers, and the next two had twelve.",
              "mark": ["ben"], "notes": [["left", "headers: 36, 12, 12 bytes", "plain"]]},
         ]},
        {"part": 1, "title": "Three requests leave before any answer comes back",
         "chips": ["`HEADERS[1]`, `[3]`, `[5]` in a capture", "Answers in the order 3, 1, 5", "All streams share one TCP order"],
         "flat": {"svg": SEQ_H2},
         "code": {"title": "tshark of the capture", "lines": cut("worked",
             "6    HEADERS[1]: GET /auth/1",
             "8    HEADERS[3]: GET /auth/2",
             "10   HEADERS[5]: GET /auth/3",
             "18   HEADERS[3]: 200 OK",
             "21   HEADERS[1]: 200 OK",
             "24   HEADERS[5]: 200 OK")},
         "beats": [
             {"say": "Here is a capture of three requests on one connection, from top to bottom. First come the preface and the settings of curl.",
              "voice": "Here is a capture of three requests on one connection, from top to bottom. First come the preface and the settings of curl.",
              "n": 1, "hi": ["m0"]},
             {"say": "Ben sends three HEADERS frames, on streams 1, 3 and 5. All three leave before any answer comes back.",
              "voice": "Ben sends three headers frames, on streams one, three and five. All three leave before any answer comes back.",
              "n": 4, "hi": ["m1", "m2", "m3"], "line": [0, 1, 2]},
             {"say": "Nina sends her settings. Then the answer of stream 3 comes first: a HEADERS frame and a DATA frame.",
              "voice": "Nina sends her settings. Then the answer of stream three comes first: a headers frame and a data frame.",
              "n": 6, "hi": ["m4", "m5"], "line": [3]},
             {"say": "Then stream 1, then stream 5. The answers came in the order that they were ready.",
              "voice": "Then stream one, then stream five. The answers came in the order that they were ready.",
              "n": 8, "hi": ["m6", "m7"], "line": [4, 5]},
             {"say": "Each answer carries the number of its stream, so Ben matches it to its request.",
              "n": 8, "hi": ["m5", "m6", "m7"], "line": [3, 4, 5]},
         ]},
        {"part": 1, "title": "Ten requests on one belt took 0.32 seconds",
         "chips": ["`--http2-prior-knowledge`", "0.32 to 0.33 s, 1 connection", "All streams share one TCP order"],
         "show": ALL, "set": {"belt": {"bags": TAGGED}, "watch": {"value": 0.99}},
         "code": {"title": "Output in the lab box", "lines": cut("box2 run_h2",
             "time curl -s --parallel ...",
             "  --parallel-max 10 ...",
             "  --http2-prior-knowledge $(urls)",
             "took 0.328 s",
             "new connections: 1")},
         "beats": [
             {"say": "Now Ben sends the ten checks over HTTP/2, on one belt. Make a guess: how long, and how many connections?",
              "voice": "Now Ben sends the ten checks over H T T P two, on one belt. Make a guess: how long, and how many connections?",
              "mark": ["ben"], "line": [0, 1, 2], "move": REQ},
             {"say": "They took 0.32 to 0.33 seconds, on one connection. That is the speed of ten belts, with one handshake.",
              "voice": "They took zero point three two to zero point three three seconds, on one connection. That is the speed of ten belts, with one handshake.",
              "mark": ["watch"], "line": [3, 4], "set": {"watch": {"value": 0.1}}, "move": ANS,
              "notes": [["top", "one connection: 0.32 s", "mint"]]},
             {"say": "Over TLS, Ben offers `h2` in the ALPN field of his hello. The bank chooses.",
              "voice": "Over T L S, Ben offers H two in the A L P N field of his hello. The bank chooses.",
              "mark": ["ben"], "set": {"watch": {"value": 0.1}}},
             {"say": "In the lab, with no TLS, curl starts HTTP/2 at once with prior knowledge.",
              "voice": "In the lab, with no T L S, curl starts H T T P two at once with prior knowledge.",
              "mark": ["ben"], "line": [2], "set": {"watch": {"value": 0.1}}},
             {"say": "But all ten streams still ride one TCP belt. What happens when one bag jams?",
              "voice": "But all ten streams still ride one T C P belt. What happens when one bag jams?",
              "mark": ["belt"], "set": {"watch": {"value": 0.1}}},
         ]},
        # ================= part 3: one lost segment, and every stream waits
        {"part": 2, "title": "One lost segment stops the whole belt",
         "chips": ["`tc netem` and `iptables`", "One answer segment dropped", "TCP keeps the bytes after the hole"],
         "show": ALL, "set": {"belt": {"bags": TAGGED}, "watch": {"value": 0.1}},
         "code": {"title": "in the lab box", "lines": cut("box3",
             "tc qdisc add dev lo root netem delay 50ms",
             "...H2Server.java 8080 300 1000",
             "lose1() { iptables -A INPUT -p tcp ...",
             "  ... -j DROP; }")},
         "beats": [
             {"say": "In the lab, the belt gets a slow road: 50 ms of delay each way, with `tc netem`.",
              "voice": "In the lab, the belt gets a slow road: fifty milliseconds of delay each way, with T C netem.",
              "mark": ["belt"], "line": [0]},
             {"say": "The bank waits 300 ms, and answers each request with 1,000 bytes.",
              "voice": "The bank waits three hundred milliseconds, and answers each request with one thousand bytes.",
              "mark": ["nina"], "line": [1], "move": ANS},
             {"say": "Then iptables drops one answer segment, one time. The other bags arrive whole.",
              "voice": "Then I P tables drops one answer segment, one time. The other bags arrive whole.",
              "mark": ["belt"], "line": [2, 3], "set": JAM, "notes": [["top", "one segment dropped", "danger"]]},
             {"say": "TCP promises one ordered stream of bytes. So the kernel of Ben keeps the bags after the hole, and gives his app nothing.",
              "voice": "T C P promises one ordered stream of bytes. So the kernel of Ben keeps the bags after the hole, and gives his app nothing.",
              "mark": ["belt"], "set": JAM, "move": [[NL, "slow", 0]],
              "notes": [["right", "bytes held after the hole", "danger"]]},
         ]},
        {"part": 2, "title": "Duplicate ACKs bring the lost segment back",
         "chips": ["`HolModel.tcp`: the latest arrival", "Duplicate ACKs ask again", "One hole holds all three answers"],
         "flat": {"svg": SEQ_TCP},
         "code": {"title": "HolModel.kt, the TCP model", "lines": cut("hol",
             "var inOrder = 0L",
             "for ((i, p) in packets.withIndex()) {",
             "  inOrder = maxOf(inOrder,",
             "    arrival(i, lost, t))",
             "  done[p.stream] = inOrder",
             "}")},
         "beats": [
             {"say": "Here is the order on the wire. Segment 1 carries the first answer, and it is lost.",
              "voice": "Here is the order on the wire. Segment one carries the first answer, and it is lost.",
              "n": 1, "hi": ["m0"]},
             {"say": "Segments 2 and 3 arrive whole. The kernel of Ben keeps them.",
              "voice": "Segments two and three arrive whole. The kernel of Ben keeps them.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "For each segment after the hole, the kernel sends a duplicate ACK: I still need the bytes of segment 1.",
              "voice": "For each segment after the hole, the kernel sends a duplicate ack: I still need the bytes of segment one.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Nina sends segment 1 again. The hole fills, and the kernel gives all three answers to the app at once.",
              "voice": "Nina sends segment one again. The hole fills, and the kernel gives all three answers to the app at once.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "The lab code keeps the latest arrival so far. Nothing passes the hole, so each stream finishes at that time.",
              "n": 7, "hi": ["m6"], "line": [0, 1, 2, 3, 4]},
         ]},
        {"part": 2, "title": "All three HTTP/2 answers came late together",
         "chips": ["`--http2-prior-knowledge`, one loss", "All three late by 95 to 124 ms", "RFC 9113: not addressed"],
         "show": ALL, "set": JAM,
         "code": {"title": "Output in the lab box", "lines": cut("box3 run_hol3",
             "--http2-prior-knowledge, nothing lost",
             "  http://127.0.0.1:8080/a  0.517231 s",
             "--http2-prior-knowledge, one segment lost",
             "  http://127.0.0.1:8080/a  0.640814 s",
             "  http://127.0.0.1:8080/b  0.640702 s",
             "  http://127.0.0.1:8080/c  0.640711 s")},
         "beats": [
             {"say": "Make a guess: over HTTP/2, which of the three requests are late?",
              "voice": "Make a guess: over H T T P two, which of the three requests are late?",
              "mark": ["ben"]},
             {"say": "With nothing lost, each request took about 0.52 seconds. That is two round trips and 300 ms of work.",
              "voice": "With nothing lost, each request took about zero point five two seconds. That is two round trips and three hundred milliseconds of work.",
              "mark": ["watch"], "line": [0, 1], "set": {"watch": {"value": 0.25}}},
             {"say": "With one segment lost, all three were late by the same amount. That was 95 to 124 ms, in three runs.",
              "voice": "With one segment lost, all three were late by the same amount. That was ninety-five to one hundred twenty-four milliseconds, in three runs.",
              "mark": ["ben"], "line": [2, 3, 4, 5], "set": {"watch": {"value": 0.4}},
              "notes": [["left", "3 of 3 late", "danger"]]},
             {"say": "HTTP/2 removed head-of-line blocking from HTTP, and kept it in TCP. RFC 9113 says so in its introduction.",
              "voice": "H T T P two removed head-of-line blocking from H T T P, and kept it in T C P. R F C nine thousand one hundred thirteen says so in its introduction.",
              "mark": ["belt"], "set": {"watch": {"value": 0.4}}},
         ]},
        {"part": 2, "title": "On three belts, the loss hit one request",
         "chips": ["`--http1.1`, three connections", "One request 326 to 347 ms late", "No duplicate ACK: a timer"],
         "show": ALL, "set": {"belt": {"bags": ONE, "jam": 5, "stop": True}, "watch": {"value": 0.1}},
         "code": {"title": "Output in the lab box", "lines": cut("box3 run_hol3",
             "--http1.1, one segment lost",
             "  http://127.0.0.1:8080/b  0.528338 s",
             "  http://127.0.0.1:8080/c  0.528340 s",
             "  http://127.0.0.1:8080/a  0.882368 s")},
         "beats": [
             {"say": "Now the same loss with HTTP/1.1, on three belts. Two requests were on time.",
              "voice": "Now the same loss with H T T P one point one, on three belts. Two requests were on time.",
              "mark": ["watch"], "line": [0, 1, 2]},
             {"say": "One request was 326 to 347 ms late. Why so late?",
              "voice": "One request was three hundred twenty-six to three hundred forty-seven milliseconds late. Why so late?",
              "mark": ["watch"], "line": [3], "set": {"watch": {"value": 0.6}},
              "notes": [["left", "1 of 3 late", "danger"]]},
             {"say": "Its answer was the only segment on its belt. No later segment came, so no duplicate ACK came.",
              "voice": "Its answer was the only segment on its belt. No later segment came, so no duplicate ack came.",
              "mark": ["belt"], "set": {"watch": {"value": 0.6}}},
             {"say": "So Nina waited for her retransmission timer. On HTTP/2, the other streams made the duplicate ACKs, and the resend came sooner.",
              "voice": "So Nina waited for her retransmission timer. On H T T P two, the other streams made the duplicate acks, and the resend came sooner.",
              "mark": ["nina"], "set": {"watch": {"value": 0.6}}, "move": [[NL, "slow", 0]],
              "notes": [["right", "the timer decides", "plain"]]},
             {"say": "So a loss on HTTP/2 hits each request in flight. On HTTP/1.1, it hits one request, for longer.",
              "voice": "So a loss on H T T P two hits each request in flight. On H T T P one point one, it hits one request, for longer.",
              "mark": ["watch"], "set": {"watch": {"value": 0.6}}, "notes": [["top", "measure under loss", "mint"]]},
         ]},
        # ================= part 4: QUIC, a belt for each stream
        {"part": 3, "title": "QUIC gives each stream a belt of its own",
         "chips": ["HTTP/3 on QUIC, over UDP", "Each stream has its own order", "A loss holds only its stream"],
         "show": ALL, "set": LANES,
         "code": {"title": "HolModel.kt, the QUIC model", "lines": cut("hol",
             "val perStream = HashMap<Int, Long>()",
             "for ((i, p) in packets.withIndex()) {",
             "  val at = maxOf(perStream[p.stream] ?: 0L,",
             "    arrival(i, lost, t))",
             "  perStream[p.stream] = at")},
         "beats": [
             {"say": "HTTP/3 runs on QUIC, a transport over UDP. QUIC gives each passenger a belt of its own.",
              "voice": "H T T P three runs on Quick, a transport over U D P. Quick gives each passenger a belt of its own.",
              "mark": ["belt"], "notes": [["top", "QUIC: one belt each", "sand"]]},
             {"say": "In the code, each stream keeps its own byte order, by its stream id and offset.",
              "voice": "In the code, each stream keeps its own byte order, by its stream I D and offset.",
              "mark": ["belt"], "line": [0]},
             {"say": "QUIC does in a library what TCP does in the kernel: packet numbers, acknowledgements, resends and congestion control.",
              "voice": "Quick does in a library what T C P does in the kernel: packet numbers, acknowledgements, resends and congestion control.",
              "mark": ["belt"]},
             {"say": "Now one packet is lost. It holds up only the stream whose data it carried, and the others go on.",
              "mark": ["belt"], "line": [1, 2, 3, 4], "set": LANES_JAM, "move": ANS,
              "notes": [["right", "only its stream waits", "mint"]]},
         ]},
        {"part": 3, "title": "The same loss holds back one stream, not three",
         "chips": ["`HolModel.tcp` and `HolModel.quic`", "QUIC: 28, 76, 30 ms", "TCP: 76, 76, 76 ms"],
         "show": ALL, "set": LANES_JAM,
         "code": {"title": "HolModelTest.kt", "lines": cut("holtest",
             "Timing(sendGapMs = 1, oneWayMs = 25,",
             "  resendAfterMs = 50)",
             "HolModel.tcp(packets, setOf(1), t)",
             "  mapOf(1 to 76L, 3 to 76L, 5 to 76L)",
             "HolModel.quic(packets, setOf(1), t)",
             "  mapOf(1 to 28L, 3 to 76L, 5 to 30L)")},
         "beats": [
             {"say": "The lab test sends one packet each millisecond, 25 ms one way, and resends a lost packet after 50 ms.",
              "voice": "The lab test sends one packet each millisecond, twenty-five milliseconds one way, and resends a lost packet after fifty.",
              "mark": ["belt"], "line": [0, 1]},
             {"say": "The second packet, of stream 3, is lost. Over TCP, all three streams finish at 76 ms.",
              "voice": "The second packet, of stream three, is lost. Over T C P, all three streams finish at seventy-six milliseconds.",
              "mark": ["belt"], "line": [2, 3], "notes": [["left", "TCP: 76, 76, 76", "danger"]]},
             {"say": "Over QUIC, only stream 3 waits until 76 ms. Streams 1 and 5 finish at 28 and 30 ms.",
              "voice": "Over Quick, only stream three waits until seventy-six milliseconds. Streams one and five finish at twenty-eight and thirty.",
              "mark": ["belt"], "line": [4, 5], "notes": [["right", "QUIC: 28, 76, 30", "mint"]]},
             {"say": "The lesson did not measure QUIC under loss. This model follows the rule of RFC 9000.",
              "voice": "The lesson did not measure Quick under loss. This model follows the rule of R F C nine thousand.",
              "mark": ["belt"]},
         ]},
        {"part": 3, "title": "QUIC finishes TLS in its first packets",
         "chips": ["TLS 1.3 inside QUIC", "QUIC: TLS done after 0.8 to 1.6 ms", "TCP: TLS done after 14 to 20 ms"],
         "show": ALL, "set": dict(LANES, watch={"value": 0.3}),
         "beats": [
             {"say": "QUIC also carries TLS 1.3 inside its first packets. The transport handshake and the TLS handshake share one round trip.",
              "voice": "Quick also carries T L S one point three inside its first packets. The transport handshake and the T L S handshake share one round trip.",
              "mark": ["watch"]},
             {"say": "On the test Mac, Homebrew curl fetched one site three times with each version, over the internet.",
              "mark": ["ben"]},
             {"say": "Over TCP, TLS ended 14 to 20 ms after the connect. Over QUIC, it ended 0.8 to 1.6 ms after.",
              "voice": "Over T C P, T L S ended fourteen to twenty milliseconds after the connect. Over Quick, it ended zero point eight to one point six milliseconds after.",
              "mark": ["watch"], "set": {"watch": {"value": 0.02}}, "notes": [["left", "TLS: 0.8 to 1.6 ms", "mint"]]},
             {"say": "QUIC names a connection by connection IDs, not by two addresses and two ports. So a phone can move from Wi-Fi to a mobile network and keep the connection.",
              "voice": "Quick names a connection by connection I Ds, not by two addresses and two ports. So a phone can move from Wi-Fi to a mobile network and keep the connection.",
              "mark": ["ben"], "set": {"watch": {"value": 0.02}}, "notes": [["top", "connection IDs, not addresses", "plain"]]},
         ]},
        {"part": 3, "title": "Ben learns of HTTP/3 from one header",
         "chips": ["`alt-svc: h3=\":443\"; ma=86400`", "No HTTP/3 in curl 8.5.0", "No HTTP/3 client in JDK 25"],
         "show": ALL, "set": LANES,
         "code": {"title": "in the lab box", "lines": cut("box4",
             "curl --http3 https://cloudflare-quic.com/",
             "curl: option --http3: the installed ...",
             "curl -sI https://cloudflare-quic.com/",
             "HTTP/2 200",
             "alt-svc: h3=\":443\"; ma=86400")},
         "beats": [
             {"say": "How does Ben know that the bank speaks HTTP/3? An earlier answer carries an `Alt-Svc` header.",
              "voice": "How does Ben know that the bank speaks H T T P three? An earlier answer carries an alt service header.",
              "mark": ["ben"], "line": [2, 3, 4], "move": ANS},
             {"say": "`h3=\":443\"` is HTTP/3 on UDP port 443. Ben can keep that offer for 86,400 seconds.",
              "voice": "The H three part means H T T P three on U D P port four hundred forty-three. Ben can keep that offer for eighty-six thousand four hundred seconds.",
              "mark": ["ben"], "line": [4], "notes": [["top", "h3 on UDP port 443", "plain"]]},
             {"say": "The curl of the lab box has no HTTP/3. The HttpClient of JDK 25 has none either.",
              "voice": "The curl of the lab box has no H T T P three. The client of J D K twenty-five has none either.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "JEP 517 adds HTTP/3 to the HttpClient in JDK 26, as `HttpClient.Version.HTTP_3`.",
              "voice": "Jep five hundred seventeen adds H T T P three to the client in J D K twenty-six.",
              "mark": ["ben"], "notes": [["left", "JDK 26: HTTP_3", "mint"]]},
         ]},
        # ================= how to do it, and the return
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["`Http2Frames.kt` and `HolModel.kt`", "13 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 run_h2 note",
             "cd labs",
             "docker compose -f env/labbox.yml run --rm box",
             "java /labs/net/src/demo/java/sfz/net/l11/demo/H2Server.java",
             "curl -s --parallel --http2-prior-knowledge ...",
             "took 0.328 s",
             "new connections: 1",
             "./gradlew :net:test --tests 'sfz.net.l11.*'",
             "13 tests completed, 13 failed",
             "labs/net/src/main/kotlin/sfz/net/l11/Http2Frames.kt",
             "labs/net/src/main/kotlin/sfz/net/l11/HolModel.kt",
             "./gradlew :net:test --tests 'sfz.net.l11.*'")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, open the lab box with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, open the lab box with Docker.",
              "line": [0, 1]},
             {"say": "Start the small server of the lesson, and send ten checks over HTTP/2 with curl.",
              "voice": "Start the small server of the lesson, and send ten checks over H T T P two with curl.",
              "line": [2, 3, 4, 5]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 13 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all thirteen tests failed at first.",
              "line": [6, 7]},
             {"say": "In `Http2Frames.kt`, write `decode` and `header`. In `HolModel.kt`, write `arrival`, `tcp` and `quic`.",
              "voice": "In the frames file, write decode and header. In the model file, write arrival, T C P and Quick.",
              "line": [8, 9]},
             {"say": "Run the tests again, until all 13 tests pass.",
              "voice": "Run the tests again, until all thirteen tests pass.",
              "line": [10]},
         ]},
        {"part": 3, "title": "Back at the belt, measure under loss",
         "chips": ["`tc netem` and one lost segment", "Between services: one HTTP/2 connection", "A clean office network hides it"],
         "show": ALL, "set": {"belt": {"bags": TAGGED}, "watch": {"value": 0.1}},
         "code": {"title": "Your test under loss", "lines": cut("box3",
             "tc qdisc add dev lo root netem delay 50ms",
             "lose1() { iptables -A INPUT -p tcp ...",
             "for v in --http2-prior-knowledge --http1.1",
             "  ... fetch $v")},
         "beats": [
             {"say": "Back at the belt, Ben and Nina work between services in one data center. There loss is rare, and a round trip is short.",
              "mark": ["belt"], "move": ANS},
             {"say": "So one HTTP/2 connection is a good default there. A pool of HTTP/1.1 connections is enough too.",
              "voice": "So one H T T P two connection is a good default there. A pool of H T T P one point one connections is enough too.",
              "mark": ["belt"], "notes": [["top", "one HTTP/2 connection", "mint"]]},
             {"say": "HTTP/3 helps most between phones and the servers nearest to them.",
              "voice": "H T T P three helps most between phones and the servers nearest to them.",
              "mark": ["ben"]},
             {"say": "The usual mistake is a test on a clean office network. With no loss, the lab showed no real difference.",
              "mark": ["watch"], "notes": [["left", "a clean network hides it", "danger"]]},
             {"say": "In your code, look for the HTTP version of each client. Then add delay and one loss with `tc netem`, and count the late requests.",
              "voice": "In your code, look for the H T T P version of each client. Then add delay and one loss with T C netem, and count the late requests.",
              "mark": ["ben"], "line": [0, 1, 2, 3], "notes": [["top", "count the late requests", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "blocking"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
            if bt.get("line") and not (st.get("code") or (st.get("flat") or {}).get("code")):
                bad.append(f"step {s + 1} beat {b + 1}: line with no code")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/net-11.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
