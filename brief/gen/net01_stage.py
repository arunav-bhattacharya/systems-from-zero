"""The stage of lesson net-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: Anna's desk at the lab box. She sends one letter, the GET of curl, to example.com by courier.
2. The people: Anna sends (the lab box), Ben works at the depot on the way (the router), and Nina answers at the far
   office (the server).
3. The stake: the answer takes 44.8 ms, and Anna wants to blame Nina, the server.
4. The search: one letter from near: its four addresses, its three wrappers, and the new label at Ben's depot.
5. The first fix: blame Nina, and make her faster. It fails: Nina's part is only 12.9 ms of 44.8.
6. The turn: the three waits (address, two handshakes) come before Nina works, so Anna pays for them one time and
   sends the next letter on the same trip. The limit: on the wire the letter goes in 11 packets, and a write that
   returns is only a copy with the courier.
7. The return: the next slow page, Anna measures first. In your code: does your service reuse its connections, and
   does it wait for an answer before it calls a payment done?

The picture is the analogy of the lesson (brief/retrofit/net-01.md): a courier with nested envelopes and a label for
the next depot, the same picture as the video. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Ben and the stopwatch are on the centre line, Anna and
Nina are a mirror pair with links along u = -4 and v = 4, a tally stands behind each desk, and the box is on the
centre line at the front.
"""

A_B, B_N = "ab", "bn"     # Anna to Ben's depot, Ben's depot to Nina

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. Anna sits at a desk on the left, and Nina sits at a desk on the right. Ben stands at "
           "a depot between them, with a stopwatch behind him. A paper tally stands behind each desk, and one box "
           "with a label stands at the front.",
    "legend": [["a packet with data", "req"], ["a packet with no data", "ping"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 430]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 162]},
        "right": {"wide": [218, -72], "phone": [0, 193]},
    },
    "things": {
        "watch": {"kind": "Stopwatch", "at": [-8, 8], "phone": [-12, 12],
                  "opts": {"value": 0}},
        "ben": {"kind": "Person", "at": [-4, 4], "phone": [-9, 9], "name": "Ben, depot",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none"}},
        "anna": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-8, 0], "name": "Anna, lab box",
                 "opts": {"sign": "curl", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "nina": {"kind": "ServiceDesk", "at": [7, 4], "phone": [0, 8], "name": "Nina, server",
                 "opts": {"sign": "server", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "sent": {"kind": "Tally", "at": [-6, -11], "phone": [-1, -7], "name": "Anna's bytes",
                 "opts": {"total": "74", "marks": 2}},
        "got": {"kind": "Tally", "at": [11, 6], "phone": [7, 1], "name": "Nina's bytes",
                "opts": {"total": "0", "marks": 0}},
        "box": {"kind": "Parcel", "at": [5, -5], "phone": [0, 0], "name": "One box",
                "opts": {"label": "depot", "tone": "sand"}},
    },
    "links": {
        A_B: ["anna", "ben", {"heads": "both"}],
        B_N: ["ben", "nina", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: four addresses on one letter
            "part": 0,
            "title": "One letter carries four addresses, and each one has its reach",
            "chips": ["`ip`, `ss` and `ip neigh` in the lab box", "A name, a port, an IP and a MAC",
                      "The MAC names the gateway, not the server"],
            "show": ["watch", "ben", "anna", "nina", "sent", "got", "box"],
            "beats": [
                {"say": "Anna runs curl in the lab box. The answer from `example.com` takes 44.8 ms, and she blames the server.",
                 "voice": "Anna runs curl in the lab box. The answer from example dot com takes forty-four point eight milliseconds, and she blames the server.",
                 "mark": ["nina"],
                 "notes": [["top", "one request: curl to example.com", "sand"]]},
                {"say": "First she looks at one letter from near. It carries four addresses.",
                 "mark": ["box"],
                 "notes": [["top", "a name, a port, an IP, a MAC", "plain"]]},
                {"say": "The name is for people. Port 80 names one program, and the IP names one computer.",
                 "voice": "The name is for people. Port eighty names one program, and the IP names one computer.",
                 "mark": ["nina"],
                 "notes": [["right", "port 80 at 172.66.147.243", "plain"]]},
                {"say": "The label names only the next depot. In the code, it is the MAC of the gateway.",
                 "mark": ["ben"], "move": [[A_B, "ping", 0]],
                 "notes": [["left", "label: the MAC of 172.26.0.1", "sand"]]},
                {"say": "So one box points to Ben and to Nina. How do four addresses fit on one letter?",
                 "mark": ["box"]},
            ],
        },
        {   # chapter 2, part 2: three wrappers, from the inside out
            "part": 1,
            "title": "Three wrappers turn the 74 bytes of curl into a frame of 140",
            "chips": ["The TCP, IP and Ethernet headers", "74, then 106, 126 and 140 bytes",
                      "A new TTL needs a new checksum"],
            "show": ["watch", "ben", "anna", "nina", "sent", "got", "box"],
            "set": {"sent": {"total": "74"}},
            "beats": [
                {"say": "Anna writes the letter: 74 bytes. The courier wraps it from the inside out.",
                 "voice": "Anna writes the letter: seventy-four bytes. The courier wraps it from the inside out.",
                 "mark": ["sent"],
                 "notes": [["left", "the letter: 74 bytes of HTTP", "plain"]]},
                {"say": "An envelope with the ports makes 106 bytes. In the code, it is the TCP header.",
                 "voice": "An envelope with the ports makes one hundred and six bytes. In the code, it is the TCP header.",
                 "mark": ["sent"], "set": {"sent": {"total": "106"}},
                 "notes": [["left", "TCP adds 32 bytes: 106", "plain"]]},
                {"say": "The box with the IP addresses makes 126. The label with the MACs makes 140.",
                 "voice": "The box with the IP addresses makes one hundred twenty-six. The label with the MACs makes one hundred forty.",
                 "mark": ["box"], "set": {"sent": {"total": "140"}},
                 "notes": [["left", "IP adds 20, Ethernet adds 14: 140", "plain"]]},
                {"say": "Nina unwraps it and never guesses. Type `0x0800`, protocol 6 and port 80 each name the next wrapper.",
                 "voice": "Nina unwraps it and never guesses. The type, the protocol and the port each name the next wrapper.",
                 "mark": ["nina"], "move": [[A_B, "req", 0], [B_N, "req", 1400]],
                 "notes": [["right", "0x0800, then 6, then port 80", "mint"]]},
                {"say": "One field changes on the way: the TTL. What does Ben do with it?",
                 "voice": "One field changes on the way: the time to live. What does Ben do with it?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 3, part 3: the depot changes the outer label only
            "part": 2,
            "title": "Ben puts a new label on the box and leaves the inside sealed",
            "chips": ["tcpdump on `client` and on `server`", "A new MAC pair, and TTL 64 becomes 63",
                      "No route back, so curl exits with 28"],
            "show": ["watch", "ben", "anna", "nina", "sent", "got", "box"],
            "set": {"sent": {"total": "140"}, "box": {"label": "depot"}},
            "beats": [
                {"say": "Anna catches the same box on both sides of the depot, and compares the two copies.",
                 "mark": ["box"], "move": [[A_B, "ping", 0], [B_N, "ping", 1500]]},
                {"say": "Ben takes off the old label and puts on a new one, for Nina.",
                 "mark": ["ben"], "set": {"box": {"label": "Nina"}},
                 "notes": [["left", "before: client to router", "plain"], ["right", "after: router to server", "plain"]]},
                {"say": "Ben lowers the TTL from 64 to 63. He reads nothing else.",
                 "voice": "Ben lowers the time to live from sixty-four to sixty-three. He reads nothing else.",
                 "mark": ["ben"],
                 "notes": [["top", "TTL 64, then 63, and a new checksum", "plain"]]},
                {"say": "The IP addresses, the ports and the sequence number stay the same. In the code, a router changes only the outer header.",
                 "mark": ["box"],
                 "notes": [["top", "IP and TCP go through unchanged", "mint"]]},
                {"say": "Nina has no route back, so curl stops with exit code 28. So where does the time go?",
                 "voice": "Nina has no route back, so curl stops with exit code twenty-eight. So where does the time go?",
                 "mark": ["nina"]},
            ],
        },
        {   # chapter 4, part 4: the three waits come before Nina works
            "part": 3,
            "title": "Three waits take 31.9 ms of 44.8 before the request leaves",
            "chips": ["`curl -w` prints the time of each step", "DNS, TCP connect and TLS, then the request",
                      "Each new connection pays the three waits"],
            "callout": ["insight", "Rule", "Measure before you blame the server."],
            "show": ["watch", "ben", "anna", "nina", "sent", "got", "box"],
            "set": {"box": {"label": "depot"}, "watch": {"value": 0}},
            "beats": [
                {"say": "Anna starts the stopwatch. She expects Nina to use most of the 44.8 ms.",
                 "voice": "Anna starts the stopwatch. She expects Nina to use most of the forty-four point eight milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .1}}},
                {"say": "First Anna asks DNS for the address. Then she shakes hands with Nina two times: TCP, then TLS.",
                 "mark": ["anna"], "set": {"watch": {"value": .7}},
                 "move": [[A_B, "ping", 0], [B_N, "ping", 700], [B_N, "ping", 1900, "back"], [A_B, "ping", 2600, "back"]],
                 "notes": [["left", "DNS, then TCP, then TLS", "plain"]]},
                {"say": "TLS is done at 31.9 ms. The rest, with the work of Nina, is 12.9 ms.",
                 "voice": "T L S is done at thirty-one point nine milliseconds. The rest, with the work of Nina, is twelve point nine.",
                 "mark": ["watch"], "set": {"watch": {"value": 1}},
                 "notes": [["top", "the server part: 12.9 ms of 44.8", "danger"]]},
                {"say": "So Anna sends two letters on one trip. In the code, a connection pool does the same.",
                 "mark": ["anna"], "move": [[A_B, "req", 0], [B_N, "req", 900]],
                 "notes": [["top", "the second request: 12.2 to 15.0 ms", "mint"]]},
                {"say": "The second letter pays no waits. But does the letter travel in one piece?",
                 "mark": ["box"]},
            ],
        },
        {   # chapter 5, part 5: packets on the wire, one stream in the code; back to the first scene
            "part": 4,
            "title": "The letter travels as 11 packets, and only 2 of them carry data",
            "chips": ["`write()` and `read()` on a socket", "11 packets, and MSS 1460",
                      "`write()` returns before the bytes arrive"],
            "show": ["watch", "ben", "anna", "nina", "sent", "got", "box"],
            "set": {"box": {"label": "depot"}, "watch": {"value": 0}, "sent": {"total": "74"}},
            "beats": [
                {"say": "On the wire, one small request takes 11 packets. Three open the trip, and four close it.",
                 "voice": "On the wire, one small request takes eleven packets. Three open the trip, and four close it.",
                 "mark": ["box"],
                 "move": [[A_B, "ping", 0], [B_N, "ping", 600], [B_N, "ping", 1400, "back"], [A_B, "ping", 2000, "back"]]},
                {"say": "Only 2 carry data: 74 bytes of request, and 936 bytes of answer.",
                 "voice": "Only two carry data: seventy-four bytes of request, and nine hundred thirty-six bytes of answer.",
                 "mark": ["sent"], "set": {"got": {"total": "936"}},
                 "move": [[A_B, "req", 0], [B_N, "req", 600], [B_N, "req", 1600, "back"], [A_B, "req", 2200, "back"]],
                 "notes": [["top", "11 packets, 2 with data", "plain"]]},
                {"say": "A packet carries at most 1460 bytes of data. Nina gets one stream of bytes.",
                 "voice": "A packet carries at most one thousand four hundred sixty bytes of data. Nina gets one stream of bytes.",
                 "mark": ["nina"],
                 "notes": [["right", "MSS 1460 = 1500 - 20 - 20", "plain"]]},
                {"say": "When `write()` returns, the courier only has a copy. Only an answer from Nina tells Anna that it arrived.",
                 "voice": "When write returns, the courier only has a copy. Only an answer from Nina tells Anna that it arrived.",
                 "mark": ["anna"],
                 "notes": [["left", "write() returns: a copy, not an arrival", "danger"]]},
                {"say": "On the next slow page, Anna measures before she blames Nina. Does your service reuse its connections?",
                 "mark": ["anna"],
                 "notes": [["top", "does your code reuse its connections?", "mint"]]},
            ],
        },
    ],
}
