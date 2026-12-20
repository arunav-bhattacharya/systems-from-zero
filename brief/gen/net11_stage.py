"""The stage of lesson net-11: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net11.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: an airport baggage belt. The answers of the bank come to your payments app as bags on the belt.
2. The people: Ben, your payments app (the client, who waits at the end of the belt), and Nina, the bank (the server,
   who puts each answer on the belt). Each passenger, a colour of bag, is one request.
3. The stake: 10 payment checks of 300 ms each take 3.06 to 3.10 seconds on one HTTP/1.1 connection.
4. The search: one belt, from near: a bag has no tag with its passenger, so the answers go one after another.
5. The first fix: more belts (10 connections, 0.32 s, and each pays its own handshakes), then tags on the bags
   (HTTP/2 streams, 0.32 s on one connection). It fails when one bag jams: TCP holds each bag behind the hole, and
   all three HTTP/2 answers are late by 95 to 124 ms.
6. The turn: QUIC gives each passenger a belt of its own (each stream has its own order), so a lost packet holds up
   only its own stream, and TLS ends in the first packets.
7. The return: back at the belt between services in one data center, where loss is rare and one HTTP/2 connection
   is enough. In your code: which version does your client use, and did you measure it under loss?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the airport baggage belt, the analogy of
the lesson. The belt is one TCP connection, a bag is a segment, a passenger is an HTTP/2 stream, and QUIC gives each
passenger a belt. The stopwatch is the measured time. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The belt lies along U through the middle of the floor,
from Nina at its far end (back left) to Ben at its front end (front right); the two links follow the belt along
v = 0. The stopwatch stands on the centre line in front of the belt.
"""

NL, LB = "nl", "lb"   # Nina to the belt, the belt to Ben

ALL = ["belt", "nina", "ben", "watch"]
ONE = ["", "", "", "", "", "blue"]
TAGGED = ["", "green", "", "blue", "", "red"]   # the front bag is the last one: stream 3 (red), then 1 (blue), then 5 (green)

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric baggage hall. A long baggage belt runs through the middle of the floor. Nina, the bank, "
           "stands at its far end and puts the bags on it, and Ben, your payments app, waits at its front end. A "
           "stopwatch stands in front of the belt.",
    "legend": [["a request", "req"], ["an answer", "back"], ["a resent segment", "slow"]],
    "view": {"wide": [-350, -186, 700, 372], "phone": [-170, -236, 340, 492]},
    "slots": {
        "top": {"wide": [0, -166], "phone": [0, -216]},
        "left": {"wide": [-220, 110], "phone": [0, 182]},
        "right": {"wide": [220, -110], "phone": [0, 213]},
    },
    "things": {
        "belt": {"kind": "BaggageBelt", "at": [0, 0], "phone": [0, 0], "name": "The belt",
                 "opts": {"bags": ONE}},
        "nina": {"kind": "ServiceDesk", "at": [-10, 0], "phone": [-8, 2], "name": "Nina, the bank",
                 "opts": {"sign": "bank", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "Person", "at": [10, 0], "phone": [8, -2], "name": "Ben, your app",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "watch": {"kind": "Stopwatch", "at": [6, -6], "phone": [6, -6], "name": "Stopwatch",
                  "opts": {"value": 0.1}},
    },
    "links": {
        NL: ["nina", "belt", {"heads": "end"}],
        LB: ["belt", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: HTTP/1.1, one answer at a time
            "part": 0,
            "title": "On one HTTP/1.1 connection, ten 300 ms answers took 3.06 s",
            "chips": ["`GET /auth/1 HTTP/1.1`, in plain text", "10 in a row: 3.06 to 3.10 s",
                      "10 connections: each pays its handshakes"],
            "show": ALL,
            "beats": [
                {"say": "Ben, your payments app, waits at a baggage belt. Nina, the bank, puts each answer on it.",
                 "mark": ["ben"], "move": [[NL, "back", 0], [LB, "back", 800]],
                 "notes": [["top", "the belt: one connection", "sand"]]},
                {"say": "Ben asks for 10 checks, 300 ms each. In HTTP/1.1, no bag has a tag with its request.",
                 "voice": "Ben asks for ten checks, three hundred milliseconds each. In H T T P one point one, no bag has a tag with its request.",
                 "mark": ["belt"], "move": [[LB, "req", 0, "back"], [NL, "req", 700, "back"]],
                 "notes": [["left", "Content-Length: 24 ends the answer", "plain"]]},
                {"say": "So the answers come one at a time: 3.06 to 3.10 seconds.",
                 "voice": "So the answers come one at a time: just over three seconds.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.99}},
                 "notes": [["top", "10 in a row: 3.06 to 3.10 s", "danger"]]},
                {"say": "The first bag holds up each one behind it: head-of-line blocking.",
                 "mark": ["belt"], "set": {"watch": {"value": 0.99}}},
                {"say": "More belts help: 10 connections took 0.32 seconds, and each paid its handshakes. Can one belt carry them all?",
                 "voice": "More belts help: ten connections took a third of a second, and each paid its handshakes. Can one belt carry them all?",
                 "mark": ["watch"], "set": {"watch": {"value": 0.1}},
                 "notes": [["left", "10 connections: 0.32 to 0.33 s", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: HTTP/2, a tag on each bag
            "part": 1,
            "title": "A stream tag on each bag lets many answers share one belt",
            "chips": ["A 9-byte frame header with a stream id", "10 requests, 1 connection: 0.32 s",
                      "Every stream shares one TCP order"],
            "show": ALL,
            "set": {"belt": {"bags": TAGGED}, "watch": {"value": 0.1}},
            "beats": [
                {"say": "HTTP/2 puts a passenger tag on each bag. In the code, each passenger is a stream: 1, 3, 5.",
                 "voice": "H T T P two puts a passenger tag on each bag. In the code, each passenger is a stream: one, three, five.",
                 "mark": ["belt"],
                 "notes": [["top", "a colour: one stream, one request", "sand"]]},
                {"say": "Each frame starts with a 9-byte header: a length, a type, flags and the stream id.",
                 "voice": "Each frame starts with a nine-byte header: a length, a type, flags and the stream I D.",
                 "mark": ["belt"],
                 "notes": [["right", "length 3, type 1, flags 1, stream id 4", "plain"]]},
                {"say": "Ben sends three HEADERS frames at once. Nina puts each answer on the belt when it is ready: 3, 1, 5.",
                 "voice": "Ben sends three headers frames at once. Nina puts each answer on the belt when it is ready: three, one, five.",
                 "mark": ["nina"],
                 "move": [[LB, "req", 0, "back"], [NL, "req", 500, "back"], [NL, "back", 1300], [LB, "back", 2000]],
                 "notes": [["left", "answers in the order 3, 1, 5", "plain"]]},
                {"say": "Ten requests took 0.32 to 0.33 seconds on 1 connection.",
                 "voice": "Ten requests took about a third of a second on one connection.",
                 "mark": ["watch"],
                 "notes": [["top", "HTTP/2: 0.32 to 0.33 s, 1 connection", "mint"]]},
                {"say": "One belt, and no queue at the bank. Then one bag jams.",
                 "mark": ["belt"]},
            ],
        },
        {   # chapter 3, part 3: one lost segment, and every stream waits
            "part": 2,
            "title": "One jammed bag stops the belt, so all three answers come late",
            "chips": ["`tc netem` and one dropped segment", "HTTP/2: all three late by 95 to 124 ms",
                      "HTTP/1.1: one request 326 to 347 ms late"],
            "callout": ["warn", "Rule", "Measure your traffic under loss, not on a clean office network."],
            "show": ALL,
            "set": {"belt": {"bags": TAGGED, "jam": 5, "stop": True}, "watch": {"value": 0.1}},
            "beats": [
                {"say": "In the lab, one segment is lost. The bags behind it arrive whole.",
                 "mark": ["belt"],
                 "notes": [["top", "one answer segment dropped", "danger"]]},
                {"say": "TCP holds them back until the lost bag comes again. To TCP, they are later bytes of one stream.",
                 "voice": "T C P holds them back until the lost bag comes again. To T C P, they are later bytes of one stream.",
                 "mark": ["belt"], "move": [[NL, "slow", 0]],
                 "notes": [["right", "the kernel holds the bytes after the hole", "plain"]]},
                {"say": "So all three streams were late by the same 95 to 124 ms.",
                 "voice": "So all three streams were late by about one tenth of a second.",
                 "mark": ["ben"], "set": {"watch": {"value": 0.25}},
                 "notes": [["left", "HTTP/2: 3 of 3 late, 95 to 124 ms", "danger"]]},
                {"say": "With HTTP/1.1 on three belts, one request was 326 to 347 ms late.",
                 "voice": "With H T T P one point one on three belts, one request was a third of a second late.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.45}},
                 "notes": [["left", "HTTP/1.1: 1 of 3 late, 326 to 347 ms", "plain"]]},
                {"say": "So HTTP/2 kept head-of-line blocking in TCP. Can each passenger get a belt?",
                 "voice": "So H T T P two kept head-of-line blocking in T C P. Can each passenger get a belt?",
                 "mark": ["belt"]},
            ],
        },
        {   # chapter 4, part 4: QUIC, a belt for each stream; back to the first belt
            "part": 3,
            "title": "QUIC gives each stream its own belt, so a jam holds only one",
            "chips": ["HTTP/3 on QUIC, over UDP", "TLS done 0.8 to 1.6 ms after connect",
                      "JDK 25 has no HTTP/3 client"],
            "show": ALL,
            "set": {"belt": {"lanes": True, "rows": [["", "green"], ["", "", "", "blue"], ["", "", "", "", "", "red"]]}, "watch": {"value": 0.1}},
            "beats": [
                {"say": "QUIC gives each passenger a belt of its own. In the code, each stream keeps its own byte order.",
                 "voice": "Quick gives each passenger a belt of its own. In the code, each stream keeps its own byte order.",
                 "mark": ["belt"],
                 "notes": [["top", "QUIC: one order for each stream", "sand"]]},
                {"say": "Now a lost packet holds up only its own stream, and the others go on.",
                 "mark": ["belt"], "set": {"belt": {"lanes": True, "rows": [["", "green"], ["", "", "", "blue"], ["", "", "", "", "", "red"]], "jam": [1, 3]}},
                 "move": [[NL, "back", 0], [LB, "back", 700]],
                 "notes": [["right", "a loss holds up its own stream only", "mint"]]},
                {"say": "QUIC also carries TLS in its first packets: 0.8 to 1.6 ms, not 14 to 20 ms.",
                 "voice": "Quick also carries T L S in its first packets: about one millisecond, not fourteen to twenty.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.02}},
                 "notes": [["left", "TLS: 0.8 to 1.6 ms, not 14 to 20 ms", "mint"]]},
                {"say": "Ben learns of the new belts from an `alt-svc` header.",
                 "voice": "Ben learns of the new belts from an alt service header.",
                 "mark": ["ben"],
                 "notes": [["top", "alt-svc: h3=\":443\"; ma=86400", "plain"]]},
                {"say": "Back at the first belt, loss is rare between services, and one belt is enough. Which version does your client use?",
                 "mark": ["belt"], "set": {"belt": {"lanes": False, "bags": TAGGED}},
                 "notes": [["top", "between services: one HTTP/2 connection", "mint"]]},
            ],
        },
    ],
}
