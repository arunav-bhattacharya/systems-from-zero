"""The stage of lesson dist-01: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dist01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your coffee shop at the morning rush (the counter of found-03 and enc-04). Ivy
   orders a latte, and her card must pay 12.50 for it.
2. The people: Ivy, the customer (in the code, the card reader of the shop, the client), and Leo, the barista (the
   card issuer, the server). The slip rail behind Leo holds the slips that he already handled.
3. The stake: Ivy waits 2,000 ms and nothing comes. If she calls it "failed" and orders again, she pays twice in 4 of
   the 6 worlds.
4. The search: one order, from near: where the slip can be (three places, two states at each), and the audit of
   1,000 orders through a counter that loses slips one way or both ways.
5. The first fix: order again, and trust the line under the counter (TCP). The ACK of TCP comes from the kernel, and
   three tries with no key charged 175 cards twice.
6. The turn: Ivy keeps the slip number and says "slip 17" with each try. Leo finds slip 17 on the rail and gives the
   first latte: the idempotency key. The limit: 37 orders still lose each answer, and no timeout is long enough.
7. The return: the next morning Ivy waits, says "slip 17", and pays one time. In your code: which timeout says
   "failed"?

The picture is the analogy of the lesson (brief/retrofit/dist-01.md): the coffee counter of the course, where the
slip number is the idempotency key, the same picture that found-03, enc-04 and model-03 use for a retry. Each number
of the stage is a number of the lesson text.

Layout: a place is [u, v]. Leo stands at the centre. Ivy comes from the left along v = 0. The coffee machine (the
charge) is up to the right along u = 0, and the slip rail is down to the left on the same line. The bin for lost
slips is at the front left, and Ivy's clock is at the front right.
"""

I_L, L_M, L_R = "il", "lm", "lr"          # Ivy to Leo, Leo to the coffee machine, Leo to the rail

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. Leo, the barista, stands at a desk in the centre. Ivy, the customer, comes "
           "from the left. A coffee machine stands behind Leo to the right, and a rail for order slips stands in front "
           "of him to the left. A waste bin for lost slips stands at the front left, and an alarm clock at the front right.",
    "legend": [["an order", "req"], ["an answer", "back"], ["a lost message", "empty"],
               ["an ACK from the kernel", "ping"], ["an order with slip 17", "msg"], ["a slow message", "slow"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -200, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -178]},
    },
    "things": {
        "ivy": {"kind": "Person", "at": [-10, 0], "phone": [-9, 0], "name": "Ivy: card reader",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#a0703c"}},
        "leo": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Leo: card issuer",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "machine": {"kind": "CoffeeMachine", "at": [0, 11], "phone": [0, 8], "name": "The charge",
                    "opts": {"on": True, "cups": 0}},
        "rail": {"kind": "Rail", "at": [0, -10], "phone": [0, -8], "name": "Slip rail",
                 "opts": {"orders": [], "slots": 6}},
        "bin": {"kind": "Bin", "at": [9, 1], "phone": [8, 2], "name": "Lost slips"},
        "clock": {"kind": "AlarmClock", "at": [8, -8], "phone": [7, -3], "name": "Ivy's timeout"},
    },
    "links": {
        I_L: ["ivy", "leo", {"heads": "both"}],
        L_M: ["leo", "machine", {"heads": "end"}],
        L_R: ["leo", "rail", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: silence has six causes, and the shop sees one
            "part": 0,
            "title": "Silence has six causes and one view",
            "chips": ["A remote call can return silence", "`pay-1`, 12.50, and 2,000 ms of waiting",
                      "Charged twice in 4 of 6 worlds"],
            "show": ["ivy", "leo", "machine", "rail"],
            "beats": [
                {"say": "At the morning rush, Ivy orders a latte from Leo. In the code, Ivy is the card reader, and Leo is the card issuer.",
                 "mark": ["ivy", "leo"], "move": [[I_L, "req", 0]],
                 "notes": [["top", "charge pay-1, 12.50", "sand"]]},
                {"say": "Ivy waits 2,000 ms, and nothing comes back.",
                 "voice": "Ivy waits two thousand milliseconds, and nothing comes back.",
                 "mark": ["clock"], "add": ["clock"], "set": {"clock": {"ringing": True}},
                 "move": [[I_L, "empty", 0]]},
                {"say": "Maybe the slip fell off, or it waits behind ten others. Maybe Leo stopped before the charge.",
                 "mark": ["leo"], "move": [[I_L, "empty", 0]],
                 "notes": [["top", "lost, in a queue, crashed, or paused", "plain"]]},
                {"say": "Or the latte is made, and it waits at the far end of the counter.",
                 "mark": ["machine"], "set": {"machine": {"cups": 1}},
                 "move": [[L_M, "req", 0], [I_L, "empty", 900, "back"]],
                 "notes": [["top", "six worlds, and Ivy sees one: unknown", "danger"]]},
                {"say": "If Ivy calls it failed and orders again, she pays twice in 4 of 6 worlds. How often do slips go missing?",
                 "voice": "If Ivy calls it failed and orders again, she pays twice in four of the six worlds. How often do slips go missing?",
                 "mark": ["ivy"]},
            ],
        },
        {   # chapter 2, part 2: network faults are routine
            "part": 1,
            "title": "Lost slips are routine, not rare",
            "chips": ["Faults in each network, each day", "40.8 failed links a day at Microsoft",
                      "90% of partition failures were silent"],
            "show": ["ivy", "leo", "machine", "rail", "bin", "clock"],
            "set": {"bin": {"ticket": "1"}},
            "beats": [
                {"say": "Is a lost slip rare? The studies say no.",
                 "mark": ["bin"], "move": [[I_L, "empty", 0]]},
                {"say": "Microsoft counted about 40.8 failed links a day. At Google, Chubby had 61 outages in 700 days.",
                 "voice": "Microsoft counted about forty point eight failed links a day. At Google, Chubby had sixty-one outages in seven hundred days.",
                 "mark": ["bin"],
                 "notes": [["top", "40.8 failed links a day", "plain"]]},
                {"say": "In the code, a slip is a packet, and a cut between machines is a network partition.",
                 "mark": ["ivy", "leo"], "move": [[I_L, "empty", 0]]},
                {"say": "Of 136 partition failures, 80% were catastrophic, and 90% gave the client no error.",
                 "voice": "Of one hundred thirty-six partition failures, eighty percent were catastrophic, and ninety percent gave the client no error.",
                 "mark": ["ivy"],
                 "notes": [["top", "90% silent: no error, no warning", "danger"]]},
                {"say": "In 88% of them, a cut of one node was enough. And a cut can go one way only.",
                 "voice": "In eighty-eight percent of them, a cut of one node was enough. And a cut can go one way only.",
                 "mark": ["leo"],
                 "notes": [["top", "88%: a one-node cut was enough", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: one-way and partial cuts
            "part": 2,
            "title": "One-way cuts: same silence, new truth",
            "chips": ["`AuditDemo oneway`: 1,000 payments", "277 unknown, 0 charged; 303 unknown, all charged",
                      "The shop cannot tell which"],
            "show": ["ivy", "leo", "machine", "rail", "bin", "clock"],
            "set": {"bin": {"ticket": "1"}},
            "beats": [
                {"say": "Now only slips to Leo get lost.",
                 "mark": ["ivy"], "move": [[I_L, "empty", 0]]},
                {"say": "In the code, `AuditDemo` sends 1,000 payments and loses requests at 0.3. 277 stay unknown, and 0 are charged.",
                 "voice": "In the code, the audit demo sends one thousand payments and loses requests at zero point three. Two hundred seventy-seven stay unknown, and none are charged.",
                 "mark": ["bin"],
                 "notes": [["top", "requests lost: 277 unknown, 0 charged", "plain"]]},
                {"say": "Then only the answers get lost. 303 stay unknown, and all 303 are charged.",
                 "voice": "Then only the answers get lost. Three hundred three stay unknown, and all are charged.",
                 "mark": ["machine"], "set": {"machine": {"cups": 2}},
                 "move": [[I_L, "req", 0], [L_M, "req", 500], [I_L, "empty", 1100, "back"]],
                 "notes": [["top", "replies lost: 303 unknown, 303 charged", "danger"]]},
                {"say": "Lose each way at 0.15, and 122 of the 251 unknown are charged.",
                 "voice": "Lose each way at zero point one five, and one hundred twenty-two of the two hundred fifty-one unknown are charged.",
                 "mark": ["ivy", "leo"], "move": [[I_L, "empty", 0], [I_L, "empty", 700, "back"]]},
                {"say": "Each time, Ivy sees about 300 silent orders. Can the line itself tell her more?",
                 "voice": "Each time, Ivy sees about three hundred silent orders. Can the line itself tell her more?",
                 "mark": ["ivy"]},
            ],
        },
        {   # chapter 4, part 4: what TCP promises, and its limits
            "part": 3,
            "title": "The ACK comes from the kernel, not Leo",
            "chips": ["TCP: bytes in order, one time", "600 bytes in `Recv-Q`, read by no program",
                      "A retry on a new connection is new"],
            "show": ["ivy", "leo", "machine", "rail", "clock"],
            "beats": [
                {"say": "The line itself is TCP. It numbers each byte and sends again each byte with no ACK.",
                 "voice": "The line itself is T C P. It numbers each byte, and sends again each byte with no acknowledgment.",
                 "mark": ["ivy", "leo"], "move": [[I_L, "req", 0], [I_L, "ping", 800, "back"]]},
                {"say": "Ivy's slip lands, and the line says got it. But Leo never reads it.",
                 "mark": ["leo"], "set": {"leo": {"sleep": True}},
                 "move": [[I_L, "req", 0], [I_L, "ping", 800, "back"]],
                 "notes": [["top", "the ACK comes from the kernel", "danger"]]},
                {"say": "In the lab box, the server kernel held 600 bytes that no program read. The client had 0 bytes that waited.",
                 "voice": "In the lab box, the server kernel held six hundred bytes that no program read. The client had zero bytes that waited.",
                 "mark": ["leo"], "set": {"leo": {"sleep": True}},
                 "notes": [["top", "Recv-Q 600 on port 9000", "plain"]]},
                {"say": "Then the server program ended, and the client got `Connection reset by peer`.",
                 "voice": "Then the server program ended, and the client got connection reset by peer.",
                 "mark": ["ivy"], "set": {"leo": {"sleep": True}},
                 "notes": [["top", "Connection reset by peer", "danger"]]},
                {"say": "Linux tries 15 times, and a new connection is a new order. So Ivy needs her own number.",
                 "voice": "Linux tries fifteen times, and a new connection is a new order. So Ivy needs her own number.",
                 "mark": ["rail"],
                 "notes": [["top", "net.ipv4.tcp_retries2 = 15", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: one key makes retries safe
            "part": 4,
            "title": "Say slip 17 again, and pay one time",
            "chips": ["One idempotency key for each payment", "No key: 175 cards charged twice",
                      "A new key for each try is no key"],
            "callout": ["insight", "Rule", "Make the key once for each payment, and send it with each try."],
            "show": ["ivy", "leo", "machine", "rail", "clock"],
            "set": {"rail": {"orders": ["17"]}, "machine": {"cups": 1}},
            "beats": [
                {"say": "So Ivy keeps the slip number. She orders again and says slip 17.",
                 "voice": "So Ivy keeps the slip number. She orders again and says slip seventeen.",
                 "mark": ["ivy"], "move": [[I_L, "msg", 0]],
                 "notes": [["top", "the same key with each try", "sand"]]},
                {"say": "Leo finds slip 17 on the rail and gives the first latte. The slip number is the idempotency key.",
                 "voice": "Leo finds slip seventeen on the rail and gives the first latte. The slip number is the idempotency key.",
                 "mark": ["rail"], "move": [[L_R, "req", 0], [L_R, "back", 600, "back"], [I_L, "back", 1200, "back"]],
                 "notes": [["top", "slip 17: the first answer again", "mint"]]},
                {"say": "With 20% of packets lost, three tries with no key check charged 175 cards twice. With the key, 0 cards.",
                 "voice": "With twenty percent of packets lost, three tries with no key check charged one hundred seventy-five cards twice. With the key, zero cards.",
                 "mark": ["machine"],
                 "notes": [["top", "no key: 175 double-charged; key: 0", "plain"]]},
                {"say": "Leo writes the key in the same transaction as the charge. A new key for each try protects nothing.",
                 "mark": ["rail"],
                 "notes": [["top", "a UUID made in the retry loop: no key", "danger"]]},
                {"say": "But 37 orders lost each answer and stay unknown. How long must Ivy wait?",
                 "voice": "But thirty-seven orders lost each answer and stay unknown. How long must Ivy wait?",
                 "mark": ["clock"]},
            ],
        },
        {   # chapter 6, part 6: no timeout is long enough; back to the first scene
            "part": 5,
            "title": "No timeout tells slow from gone",
            "chips": ["Queues in switches, hosts and TCP", "100 ms: 35 unknown, and each one charged",
                      "A real network has no upper limit"],
            "show": ["ivy", "leo", "machine", "rail", "clock"],
            "set": {"rail": {"orders": ["17"]}},
            "beats": [
                {"say": "A slip can wait in any queue: a switch, a busy machine, a hypervisor, or TCP.",
                 "voice": "A slip can wait in any queue: a switch, a busy machine, a hypervisor, or T C P.",
                 "mark": ["ivy", "leo"], "move": [[I_L, "slow", 0]]},
                {"say": "In the code, `DelayDemo` loses nothing, and 2% of packets wait up to 3,000 ms.",
                 "voice": "In the code, the delay demo loses nothing, and two percent of packets wait up to three thousand milliseconds.",
                 "mark": ["clock"], "move": [[I_L, "slow", 0], [I_L, "back", 600, "back"]]},
                {"say": "A 100 ms timeout left 35 payments unknown, and each was charged.",
                 "voice": "A timeout of one hundred milliseconds left thirty-five payments unknown, and each was charged.",
                 "mark": ["machine"], "set": {"machine": {"cups": 2}},
                 "notes": [["top", "p50 56 ms, p99 2,329 ms, max 3,053 ms", "plain"]]},
                {"say": "So pick a timeout, and call each silent order unknown. A later job settles it with the same slip.",
                 "mark": ["rail"],
                 "notes": [["top", "a timeout means unknown, not failed", "mint"]]},
                {"say": "The next morning, Ivy waits, says slip 17, and pays one time. Which timeout in your code says failed?",
                 "voice": "The next morning, Ivy waits, says slip seventeen, and pays one time. Which timeout in your code says failed?",
                 "mark": ["ivy"], "set": {"machine": {"cups": 1}}, "move": [[I_L, "msg", 0], [I_L, "back", 900, "back"]],
                 "notes": [["top", "where does your code say failed?", "mint"]]},
            ],
        },
    ],
}
