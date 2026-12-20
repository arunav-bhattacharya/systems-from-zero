"""The stage of lesson net-08: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: each night, Anna's warehouse copies a file by van to Ben's shop at the bank, 70 ms away, on a road of
   1 Gbit/s.
2. The people: Anna (the sender, the warehouse) and Ben (the receiver, the shop with its shelf).
3. The stake: the copy is slow on a fast road: a 64 KB window moves 0.94 MB a second.
4. The search: the vans on the road, from near: how many may drive at one time, what Ben's notes say, what the bridge
   does, and why one small parcel waits.
5. The first fix: a bigger buffer, set by hand. Linux caps it at 212,992 bytes, and the copy moves only 2.5 to 3.2 MB
   a second.
6. The turn: let the kernel grow the window (up to 19.3 MB a second). Ben's notes stop Anna when his shelf is full,
   Anna's guess finds the bridge by its losses, and a request goes in one box (or with TCP_NODELAY).
7. The return: the next night, the copy runs with no size set, and each payment goes in one box. In your code: which
   client writes a request in pieces?

The picture is the analogy of the lesson (its key `analogy`): a warehouse sends parcels by van to a shop far away.
Each signed note from the shop frees a place for one more van (the window), and says how much shelf space is left
(flow control). A narrow bridge with a small car park limits the road (congestion control). Each number of the stage
is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The bridge is on the centre line at the back, the
warehouse and the shop are a mirror pair on the two roads to it (u = -4 and v = 4). Ben stands in front of his shop,
and his note timer mirrors Anna's gauge.
"""

W_B, B_S = "wb", "bs"     # warehouse to bridge, bridge to shop

SHOW = ["wh", "bridge", "shop", "ben"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric road. Anna's warehouse is on the left, a narrow bridge is at the back, and Ben's shop with "
           "its shelf is on the right. Ben stands in front of his shelf.",
    "legend": [["a van of parcels: a segment", "heavy"], ["a signed note: an ACK", "back"],
               ["a small parcel", "msg"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -236, 340, 386]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -214]},
        "left": {"wide": [-218, -86], "phone": [0, -188]},
        "right": {"wide": [218, -86], "phone": [0, -162]},
    },
    "things": {
        "bridge": {"kind": "Bridge", "at": [-4, 4], "phone": [-6, 6], "name": "Narrow bridge", "tag": "over"},
        "wh": {"kind": "BoxHall", "at": [-4, -9], "phone": [-6, -1], "name": "Anna's warehouse",
               "opts": {"boxes": 8}},
        "shop": {"kind": "ShopShelf", "at": [9, 4], "phone": [2, 6], "name": "Ben's shelf",
                 "opts": {"goods": False}},
        "ben": {"kind": "Person", "at": [9, 0], "phone": [3, 2], "name": "Ben",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
    },
    "links": {
        W_B: ["wh", "bridge", {"heads": "both"}],
        B_S: ["bridge", "shop", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: one window per round trip
            "part": 0,
            "title": "One window of vans per round trip leaves a fast road empty",
            "chips": ["`throughput <= window / round-trip time`", "64 KB at 70 ms: 0.94 MB a second",
                      "A size set by hand caps the window"],
            "show": SHOW,
            "beats": [
                {"say": "Each night, Anna's warehouse copies a file to Ben's shop, 70 ms away. The road carries 1 Gbit/s.",
                 "voice": "Each night, Anna's warehouse copies a file to Ben's shop, seventy milliseconds away. The road carries one gigabit a second.",
                 "mark": ["wh"],
                 "notes": [["top", "the nightly copy: 70 ms away", "plain"]]},
                {"say": "Each signed note frees a place for a van. In the code, that is the sliding window.",
                 "mark": ["bridge"],
                 "move": [[W_B, "heavy", 0], [B_S, "heavy", 900], [B_S, "back", 2000, "back"], [W_B, "back", 2900, "back"]],
                 "notes": [["top", "window / round trip = the speed limit", "sand"]]},
                {"say": "A 64 KB window moves 0.94 MB a second, and a full road needs 8.75 MB.",
                 "voice": "A sixty-four kilobyte window moves under one megabyte a second, and a full road needs almost nine.",
                 "mark": ["shop"],
                 "notes": [["top", "64 KB / 70 ms = 0.94 MB a second", "danger"]]},
                {"say": "So Anna sets 1 MB by hand. Linux caps it at 212,992 bytes, and the copy gets 2.5 to 3.2 MB a second.",
                 "voice": "So Anna sets one megabyte by hand. Linux caps it, and the copy gets about three.",
                 "mark": ["wh"],
                 "notes": [["left", "capped at rmem_max: 212,992 bytes", "danger"]]},
                {"say": "With no size set, the kernel grows the window, up to 19.3 MB a second. Then Ben stops unloading.",
                 "voice": "With no size set, the kernel grows the window, up to about nineteen megabytes a second. Then Ben stops unloading.",
                 "mark": ["ben"],
                 "notes": [["left", "no size set: 2.1 to 19.3 MB a second", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: flow control
            "part": 1,
            "title": "Ben stops unloading, his shelf fills, and Anna's vans stop",
            "chips": ["Each ACK carries the window", "Recv-Q 1,471,867 and Send-Q 2,771,589",
                      "A good `write()` says nothing of the reader"],
            "show": SHOW,
            "beats": [
                {"say": "Each note also says how much shelf space Ben has left. In the code, that is the receive window.",
                 "mark": ["shop"], "move": [[B_S, "heavy", 0], [B_S, "back", 1000, "back"], [W_B, "back", 1900, "back"]],
                 "notes": [["right", "the note carries the window", "sand"]]},
                {"say": "Ben stops reading for 3 seconds, and his shelf fills with 1,471,867 bytes.",
                 "voice": "Ben stops reading for three seconds, and his shelf fills with almost one and a half million bytes.",
                 "mark": ["shop"], "dim": ["ben"], "set": {"shop": {"goods": True}},
                 "move": [[B_S, "heavy", 0], [B_S, "heavy", 500]],
                 "notes": [["right", "Recv-Q 1,471,867", "danger"]]},
                {"say": "The note says 0 space, so the vans stop. Parcels pile up in the warehouse: 2,771,589 bytes.",
                 "voice": "The note says zero space, so the vans stop. Parcels pile up in the warehouse: almost three million bytes.",
                 "mark": ["wh"], "dim": ["ben"], "set": {"shop": {"goods": True}, "wh": {"boxes": 16}},
                 "move": [[B_S, "back", 0, "back"]],
                 "notes": [["left", "win 0, Send-Q 2,771,589", "danger"]]},
                {"say": "Then Anna's `write()` blocks. The slow side holds back the fast side, with no code of hers.",
                 "voice": "Then Anna's write blocks. The slow side holds back the fast side, with no code of hers.",
                 "mark": ["wh"], "dim": ["ben"], "set": {"shop": {"goods": True}, "wh": {"boxes": 16}},
                 "notes": [["left", "rwnd_limited 89.6%", "plain"]]},
                {"say": "The note protects Ben's shelf, and knows nothing of the road. Then the road fills.",
                 "mark": ["bridge"], "set": {"shop": {"goods": False}, "wh": {"boxes": 8}}},
            ],
        },
        {   # chapter 3, part 3: congestion control
            "part": 2,
            "title": "Anna finds the bridge's limit only when vans are turned away",
            "chips": ["cwnd: slow start, then CUBIC", "10, then 186, cut to 137, flat at 196",
                      "1% loss: 20.8 to 24.2 s for 10 MB"],
            "callout": ["warn", "Rule", "A loss costs much speed: the sender takes each loss as a full queue."],
            "show": SHOW,
            "beats": [
                {"say": "A narrow bridge on the road has a car park of 100 places. It carries 20 Mbit/s.",
                 "voice": "A narrow bridge on the road has a car park of one hundred places. It carries twenty megabits a second.",
                 "mark": ["bridge"],
                 "notes": [["top", "the bottleneck: 100 packets, 20 Mbit/s", "sand"]]},
                {"say": "Anna cannot see the bridge, so she guesses: 10 vans, then double each round trip.",
                 "voice": "Anna cannot see the bridge, so she guesses: ten vans, then double each round trip.",
                 "mark": ["wh"], "move": [[W_B, "heavy", 0], [W_B, "heavy", 300], [W_B, "heavy", 600]],
                 "notes": [["left", "slow start: 10 to 186 in 750 ms", "plain"]]},
                {"say": "Then the car park overflows, and vans are turned away. CUBIC cuts the guess to 137.",
                 "voice": "Then the car park overflows, and vans are turned away. Cubic cuts the guess by thirty percent.",
                 "mark": ["bridge"], "move": [[W_B, "heavy", 0], [W_B, "heavy", 200], [W_B, "heavy", 400]],
                 "notes": [["top", "a loss: ssthresh 137", "danger"]]},
                {"say": "The guess climbs again and goes flat at 196. In the code, the guess is the congestion window.",
                 "voice": "The guess climbs again and goes flat at one hundred and ninety-six. In the code, the guess is the congestion window.",
                 "mark": ["wh"], "move": [[W_B, "heavy", 0], [B_S, "heavy", 900], [B_S, "back", 1900, "back"]],
                 "notes": [["left", "cwnd flat at 196", "mint"]]},
                {"say": "With 1% lost, 10 MB took 20.8 to 24.2 seconds, not 1.1 to 2.1. And small parcels?",
                 "voice": "With one percent lost, ten megabytes took over twenty seconds, not about two. And small parcels?",
                 "mark": ["bridge"],
                 "notes": [["top", "1% lost: 20.8 to 24.2 s", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: Nagle and the delayed ACK; back to the first scene
            "part": 3,
            "title": "A small parcel waits 40 ms, because Ben holds back his note",
            "chips": ["Header, body, then a read", "42.86 ms with Nagle, 0.02 ms without",
                      "Each side waits for the other"],
            "callout": ["insight", "Rule", "Write each request with one write(), or set TCP_NODELAY."],
            "show": SHOW,
            "beats": [
                {"say": "In the day, Anna sends a payment as a 12-byte header and a 100-byte body. Then she waits.",
                 "voice": "In the day, Anna sends a payment as a small header and a small body. Then she waits.",
                 "mark": ["wh"], "move": [[W_B, "msg", 0], [B_S, "msg", 900]],
                 "notes": [["left", "header 12 bytes, body 100 bytes", "plain"]]},
                {"say": "Nagle's rule holds the body until the header has its note. Ben holds his note for the answer.",
                 "mark": ["ben"],
                 "notes": [["left", "a delayed ACK", "plain"]]},
                {"say": "Each side waits for the other, until Ben's timer fires. Each request takes 42.86 to 42.96 ms.",
                 "voice": "Each side waits for the other, until Ben's timer fires. Each request takes about forty-three milliseconds.",
                 "mark": ["ben"], "move": [[B_S, "back", 0, "back"], [W_B, "msg", 900], [B_S, "msg", 1800]],
                 "notes": [["top", "Nagle on: 42.86 ms for each request", "danger"]]},
                {"say": "With one `write()` for each request, or `TCP_NODELAY`, it takes 0.02 to 0.05 ms.",
                 "voice": "With one write for each request, or with no delay set, it takes less than a tenth of a millisecond.",
                 "mark": ["wh"], "move": [[W_B, "heavy", 0], [B_S, "heavy", 900], [B_S, "back", 1800, "back"]],
                 "notes": [["top", "TCP_NODELAY: 0.02 to 0.05 ms", "mint"]]},
                {"say": "The next night, the copy runs fast. Which client of yours writes a request in pieces?",
                 "mark": ["wh"],
                 "notes": [["top", "one write for each request", "mint"]]},
            ],
        },
    ],
}
