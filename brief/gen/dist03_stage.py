"""The stage of lesson dist-03: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dist03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your clothes shop with two tills. Each till prints the time on each receipt, and in the evening you
   keep only the receipt with the latest time for each item (last write wins).
2. The people: Nina at till A and Omar at till B (in the code, the two copies of the payments program, pod-a and
   pod-b). Till B runs 15 ms slow.
3. The stake: a customer returns a jacket at till B, and the books say that it was never returned: the store drops
   the refund and still says OK.
4. The search: the printed times, from near: where they come from (a drifting crystal, synced by NTP) and how far
   apart they are.
5. The first fix: better clocks. A sync each 30 s keeps them 7 ms apart, and 20 ms of skew still lost 13.8% of
   confirmed writes. Better clocks make the window smaller, and they do not close it.
6. The turn: each till prints the latest time that it can be, and holds the receipt until that time is past: commit
   wait. It costs about twice the bound, and it is safe only while the bound is honest (a bound that claims 5 ms for
   20 ms of skew lost 71 writes).
7. The return: that evening, the books show the return. In your code: which write wins by the clock of another
   machine?

The picture is the analogy of the lesson (brief/retrofit/dist-03.md): the two tills that stamp receipts, the
picture of the video. repl-08 uses the same two tills for its version vectors, so the picture stays with clocks.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. The box of the latest receipts (the store) is at the back on the centre line. The two
tills are a mirror pair, with links along u = -7 and v = 7. The time server (NTP) is at the front on the centre line,
with links along v = -3 and u = 3. The stopwatch (step 1) and the hourglass of commit wait (steps 5 and 6) stand in
the middle.
"""

A_S, B_S, T_A, T_B = "as", "bs", "ta", "tb"     # till A to the store, till B to the store, time server to each till

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor. A shoebox of the latest receipts stands at the back. Two tills face it as a "
           "mirror pair: Nina at till A on the left, and Omar at till B on the right. A tall clock, the time server, "
           "stands at the front. A stopwatch, and later an hourglass, stand in the middle.",
    "legend": [["a receipt: a write", "write"], ["an OK", "back"], ["a time sync", "ping"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -184, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -162]},
    },
    "things": {
        "books": {"kind": "Shoebox", "at": [-7, 7], "phone": [-5, 5], "name": "Latest receipts", "tag": "over",
                  "opts": {"fill": 2}},
        "tilla": {"kind": "ServiceDesk", "at": [-7, -3], "phone": [-5, -3], "name": "Nina: till A",
                  "opts": {"sign": "pod-a", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "tillb": {"kind": "ServiceDesk", "at": [3, 7], "phone": [3, 5], "name": "Omar: till B",
                  "opts": {"sign": "pod-b", "skin": "medium", "hair": "#2b211c"}},
        "ntp": {"kind": "TallClock", "at": [3, -3], "phone": [3, -3], "name": "Time server"},
        "watch": {"kind": "Stopwatch", "at": [-3, 3], "phone": [-3, 3], "name": "Stopwatch",
                  "opts": {"value": 0.2}},
        "glass": {"kind": "Hourglass", "at": [-3, 3], "phone": [-3, 3], "name": "Commit wait"},
    },
    "links": {
        A_S: ["tilla", "books", {"heads": "both"}],
        B_S: ["tillb", "books", {"heads": "both"}],
        T_A: ["ntp", "tilla", {"heads": "end"}],
        T_B: ["ntp", "tillb", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: two clocks for two jobs
            "part": 0,
            "title": "Stopwatch for waits, clock for stamps",
            "chips": ["`nanoTime()` for a duration", "A step back made 18 ms read -982 ms",
                      "`Random.nextLong(-982)` threw"],
            "show": ["books", "tilla", "tillb", "watch"],
            "links": {T_A: "hide", T_B: "hide"},
            "beats": [
                {"say": "Your shop has two tills that print the time on receipts. Nina works till A, Omar till B.",
                 "mark": ["tilla", "tillb"], "move": [[A_S, "write", 0], [B_S, "write", 400]],
                 "notes": [["top", "two tills: two copies of the program", "sand"]]},
                {"say": "Nina also times each card payment by the till clock. Then it steps back one second.",
                 "mark": ["tilla"],
                 "notes": [["top", "a wall clock can step back", "plain"]]},
                {"say": "In the code, an 18 ms trip read -982 ms, and `Random.nextLong` threw an exception.",
                 "voice": "In the code, an eighteen millisecond trip read minus nine hundred eighty-two, and random next long threw an exception.",
                 "mark": ["tilla"],
                 "notes": [["top", "-982 ms: IllegalArgumentException", "danger"]]},
                {"say": "A leap second did the same to Cloudflare DNS on 1 January 2017.",
                 "voice": "A leap second did the same to Cloudflare D N S on the first of January, twenty seventeen.",
                 "mark": ["tilla"]},
                {"say": "So Nina times each wait with a stopwatch, `nanoTime`. But how right is the receipt clock?",
                 "voice": "So Nina times each wait with a stopwatch, nano time. But how right is the receipt clock?",
                 "mark": ["watch"], "set": {"watch": {"value": 0.6}},
                 "notes": [["top", "a duration: nanoTime, 18 ms", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: clocks drift, and NTP pulls them back
            "part": 1,
            "title": "Till clocks drift; sync pulls them back",
            "chips": ["NTP, and a bound: earliest and latest", "Never synced: 23,328 ms apart in a day",
                      "A one-way queue fools NTP"],
            "show": ["books", "tilla", "tillb", "ntp"],
            "beats": [
                {"say": "Each till clock is a crystal, a bit fast or slow.",
                 "mark": ["tillb"]},
                {"say": "In the code, one ran fast and one slow. Never synced, they were 23,328 ms apart after a day.",
                 "voice": "In the code, one ran fast and one slow. Never synced, they were twenty-three thousand three hundred twenty-eight milliseconds apart after a day.",
                 "mark": ["tilla", "tillb"],
                 "notes": [["top", "never synced: 23,328 ms apart", "danger"]]},
                {"say": "So the tills sync with a time server, NTP. Synced each 30 s, they were 7 ms apart.",
                 "voice": "So the tills sync with a time server, N T P. Synced each thirty seconds, they were seven milliseconds apart.",
                 "mark": ["ntp"], "move": [[T_A, "ping", 0], [T_B, "ping", 300]],
                 "notes": [["top", "each 30 s: 7 ms apart", "mint"]]},
                {"say": "NTP assumes equal trips there and back, and a queue on one side breaks that.",
                 "voice": "N T P assumes equal trips there and back, and a queue on one side breaks that.",
                 "mark": ["ntp"], "move": [[T_B, "ping", 0]]},
                {"say": "So an honest clock gives an interval: about 4 ms in Spanner. What does that gap do?",
                 "voice": "So an honest clock gives an interval: about four milliseconds in Spanner. What does that gap do?",
                 "mark": ["tillb"],
                 "notes": [["top", "earliest and latest: the error bound", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: last write wins drops the refund
            "part": 2,
            "title": "Till B's return loses, with an OK",
            "chips": ["Last write wins, stamps from the client", "Four writes, four OKs, two lost",
                      "No log line reports it"],
            "show": ["books", "tilla", "tillb", "ntp"],
            "links": {T_A: "hide", T_B: "hide"},
            "beats": [
                {"say": "At till A, a jacket is paid: captured, stamped 10:00:00.002.",
                 "voice": "At till A, a jacket is paid: captured, stamped two milliseconds after ten.",
                 "mark": ["tilla"], "move": [[A_S, "write", 0], [A_S, "back", 800, "back"]],
                 "notes": [["top", "captured, 10:00:00.002", "plain"]]},
                {"say": "6 ms later, it comes back at till B, 15 ms slow. Its stamp is 09:59:59.993.",
                 "voice": "Six milliseconds later, it comes back at till B, fifteen milliseconds slow. Its stamp is seven milliseconds before ten.",
                 "mark": ["tillb"], "move": [[B_S, "write", 0]],
                 "notes": [["top", "refunded, 09:59:59.993", "plain"]]},
                {"say": "The books keep the latest stamp, so the refund is dropped. The store still says OK.",
                 "mark": ["books"], "move": [[B_S, "back", 0, "back"]],
                 "notes": [["top", "refund dropped, and the store says OK", "danger"]]},
                {"say": "In the code, this is last write wins, with stamps from the client. Four writes, four OKs, two gone.",
                 "mark": ["books"],
                 "notes": [["top", "4 writes, 4 OKs, 2 lost", "danger"]]},
                {"say": "With 5 ms of skew, less than the 6 ms gap, nothing was lost. So how much skew is too much?",
                 "voice": "With five milliseconds of skew, less than the six millisecond gap, nothing was lost. So how much skew is too much?",
                 "mark": ["tillb"]},
            ],
        },
        {   # chapter 4, part 4: a small skew loses many writes
            "part": 3,
            "title": "A few ms of skew lose many writes",
            "chips": ["`LwwDemo`: 1,000 writes, two pods", "20 ms of skew: 13.8% of confirmed writes lost",
                      "Better clocks only shrink the window"],
            "show": ["books", "tilla", "tillb", "ntp"],
            "links": {T_A: "hide", T_B: "hide"},
            "beats": [
                {"say": "In the code, `LwwDemo` sends 1,000 writes from both tills. The store says OK to each.",
                 "voice": "In the code, the demo sends one thousand writes from both tills. The store says OK to each.",
                 "mark": ["tilla", "tillb"], "move": [[A_S, "write", 0], [B_S, "write", 500], [A_S, "write", 1000]]},
                {"say": "With 10 ms of skew, 4.2% are lost. With 20 ms, 13.8%.",
                 "voice": "With ten milliseconds of skew, four point two percent are lost. With twenty, thirteen point eight percent.",
                 "mark": ["books"],
                 "notes": [["top", "20 ms: 13.8% of confirmed writes lost", "danger"]]},
                {"say": "At 100 ms or more, it stops at 50.0%. Each till B write after till A is lost.",
                 "voice": "At one hundred milliseconds or more, it stops at fifty percent. Each till B write after till A is lost.",
                 "mark": ["tillb"]},
                {"say": "Jepsen saw Cassandra lose 285 acknowledged writes, about 28%.",
                 "voice": "Jepsen saw Cassandra lose two hundred eighty-five acknowledged writes, about twenty-eight percent.",
                 "mark": ["books"],
                 "notes": [["top", "Jepsen: 285 acknowledged writes lost", "plain"]]},
                {"say": "Better clocks shrink the window, and they do not close it. Can a till wait out its own error?",
                 "mark": ["ntp"]},
            ],
        },
        {   # chapter 5, part 5: commit wait
            "part": 4,
            "title": "Print the latest time, then wait",
            "chips": ["Stamp at `TT.now().latest`", "Wait until `earliest` passes the stamp",
                      "The wait is about twice the bound"],
            "callout": ["insight", "Rule", "Stamp with the latest possible time, and wait until the earliest time passes it."],
            "show": ["books", "tilla", "tillb", "ntp", "glass"],
            "links": {T_A: "hide", T_B: "hide"},
            "beats": [
                {"say": "Now each till prints the latest time it can be, and holds the receipt until then.",
                 "mark": ["glass"], "move": [[B_S, "write", 0]],
                 "notes": [["top", "commit wait", "sand"]]},
                {"say": "In Spanner, the stamp is at least `TT.now().latest`. The commit stays hidden until `earliest` passes it.",
                 "voice": "In Spanner, the stamp is at least the latest bound. The commit stays hidden until the earliest bound passes it.",
                 "mark": ["tillb"],
                 "notes": [["top", "stamp: TT.now().latest", "plain"]]},
                {"say": "After the wait, the stamp is past on each honest clock, so a later write gets a larger stamp.",
                 "mark": ["books"], "move": [[A_S, "write", 0], [A_S, "back", 800, "back"]]},
                {"say": "With a bound of 4 ms, the wait is about 8 ms: twice the bound.",
                 "voice": "With a bound of four milliseconds, the wait is about eight milliseconds: twice the bound.",
                 "mark": ["glass"],
                 "notes": [["top", "bound 4 ms, wait about 8 ms", "plain"]]},
                {"say": "The property test lost no write in 200 runs. But what if a till lies about its bound?",
                 "voice": "The property test lost no write in two hundred runs. But what if a till lies about its bound?",
                 "mark": ["tillb"],
                 "notes": [["top", "honest bounds: no lost write", "mint"]]},
            ],
        },
        {   # chapter 6, part 6: a clock bound is a promise; back to the first scene
            "part": 5,
            "title": "The wait is safe while the bound is true",
            "chips": ["`CommitWaitDemo`, a sync each second", "Bound claims 5 ms, skew 20 ms: 71 lost",
                      "A broken bound loses writes quietly"],
            "callout": ["warn", "Rule", "Check the clock bound, and stop a machine that breaks it."],
            "show": ["books", "tilla", "tillb", "ntp", "glass"],
            "beats": [
                {"say": "With 20 ms of skew and an honest 20 ms bound, till B lost 0 writes and waited 41.0 ms.",
                 "voice": "With twenty milliseconds of skew and an honest bound, till B lost nothing and waited forty-one milliseconds.",
                 "mark": ["glass"],
                 "notes": [["top", "honest 20 ms: 0 lost, 41.0 ms wait", "mint"]]},
                {"say": "Then its bound claimed 5 ms. It waited 11.0 ms and lost 71 of 1,000 confirmed writes.",
                 "voice": "Then its bound claimed five milliseconds. It waited eleven milliseconds and lost seventy-one of one thousand confirmed writes.",
                 "mark": ["tillb"], "move": [[B_S, "write", 0]],
                 "notes": [["top", "claims 5 ms: 71 of 1,000 lost", "danger"]]},
                {"say": "The bound is a promise. CockroachDB crashes a server past its maximum offset, 500 ms by default.",
                 "voice": "The bound is a promise. Cockroach D B crashes a server past its maximum offset, five hundred milliseconds by default.",
                 "mark": ["ntp"], "move": [[T_A, "ping", 0], [T_B, "ping", 300]]},
                {"say": "Leap seconds break clocks too, and the CGPM decided to stop them by 2035.",
                 "voice": "Leap seconds break clocks too, and the C G P M decided to stop them by twenty thirty-five.",
                 "mark": ["ntp"]},
                {"say": "That evening, the books show the return. Whose clock decides the writes in your code?",
                 "mark": ["books"], "move": [[B_S, "write", 0], [B_S, "back", 800, "back"]],
                 "notes": [["top", "whose clock decides your writes?", "mint"]]},
            ],
        },
    ],
}
