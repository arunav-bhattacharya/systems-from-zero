"""The stage of lesson dist-04: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dist04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your company records card payments, and each shop has a ledger. Ivy and Ben update it from a video
   call, and only one of them may write at a time.
2. The people: Ivy (worker A), Ben (worker B), and Omar, who lends the turn to write (the lease service).
3. The stake: Ivy's picture freezes in the middle of a sentence for 3 s. She comes back and writes her old update on
   top of 13 updates from Ben, 1.4 s after her lease ran out.
4. The search: one run on a timeline: the check, the freeze, the late write; then what freezes her (her collector,
   her machine).
5. The first fix: a careful Ivy counts from the send, checks again before she sends, and keeps a margin. A freeze
   after the last check still gets through, and with 3 s freezes she still made 88 stale writes.
6. The turn: nothing inside Ivy can stop her late write. The ledger, which does not freeze with her, must refuse it
   (the lesson on fencing tokens).
7. The return: the next week, Ivy freezes on the call again. In your code: who refuses her old write?

The picture is the analogy of the lesson (brief/retrofit/dist-04.md): the frozen video call, a daily scene that no
other lesson uses. Ivy is the friend whose picture freezes, and she answers a question that the others left behind.
The picture breaks where the lesson says: on a call everyone waits for her, and here Omar gives the turn to Ben.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Omar's lease desk is at the back on the centre line. Ivy and Ben are a mirror pair, with
links to Omar along u = -6 and v = 6. The ledger is at the front on the centre line, with links along v = -6 and
u = 6. The dish washer (the garbage collector, step 3) and the host machine (step 4) stand at the
back left, behind Ivy.
"""

O_I, O_B, I_L, B_L = "oi", "ob", "il", "bl"     # Omar to Ivy, Omar to Ben, Ivy to the ledger, Ben to the ledger

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. Omar sits at a lease desk at the back. Ivy on the left and Ben on the right each "
           "hold a laptop for the video call. The shop ledger lies at the front. In some steps a dish washer, the "
           "garbage collector, or a host machine stands next to Ivy.",
    "legend": [["a lease: grant or renew", "msg"], ["an update to the ledger", "write"]],
    "view": {"wide": [-350, -160, 700, 354], "phone": [-170, -186, 340, 368]},
    "slots": {
        "top": {"wide": [0, -138], "phone": [0, -164]},
    },
    "things": {
        "omar": {"kind": "ServiceDesk", "at": [-6, 6], "phone": [-4, 4], "name": "Omar: leases",
                 "opts": {"sign": "lease", "skin": "medium", "hair": "#2b211c", "glasses": True}},
        "ivy": {"kind": "Person", "at": [-6, -6], "phone": [-4, -4], "name": "Ivy: worker A",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "laptop", "skin": "light",
                         "hair": "#a0703c"}},
        "ben": {"kind": "Person", "at": [6, 6], "phone": [4, 4], "name": "Ben: worker B",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "laptop", "skin": "deep",
                         "hair": "#1f1a17"}},
        "ledger": {"kind": "Ledger", "at": [6, -6], "phone": [4, -4], "name": "Shop ledger",
                   "opts": {"rows": 5, "fresh": False}},
        "gc": {"kind": "PlateWash", "at": [-13, 1], "phone": [-10, 3], "name": "Collector", "tag": "over",
               "opts": {"clean": 3, "dirty": 3}},
        "host": {"kind": "Server", "at": [-13, 1], "phone": [-10, 2], "name": "Host machine"},
    },
    "links": {
        O_I: ["omar", "ivy", {"heads": "end"}],
        O_B: ["omar", "ben", {"heads": "end"}],
        I_L: ["ivy", "ledger", {"heads": "end"}],
        B_L: ["ben", "ledger", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a check, a pause, then a late write
            "part": 0,
            "title": "Ivy checks, freezes, then writes late",
            "chips": ["Check the lease, then act: two steps", "Applied at 4,530 ms, 1.4 s after lease 1",
                      "A check is true only when it runs"],
            "show": ["omar", "ivy", "ben", "ledger"],
            "beats": [
                {"say": "Each of your shops has a ledger. One worker at a time may write it.",
                 "mark": ["ledger"],
                 "notes": [["top", "one writer at a time", "plain"]]},
                {"say": "Ivy and Ben work from a video call, and Omar lends the turn. In the code, that is a 2 s lease.",
                 "voice": "Ivy and Ben work from a video call, and Omar lends the turn. In the code, that is a two second lease.",
                 "mark": ["omar"], "move": [[O_I, "msg", 0]],
                 "notes": [["top", "lease 1: Ivy, for 2 s", "sand"]]},
                {"say": "At 1,500 ms, Ivy checks: 1.6 s left. Then her picture freezes for 3 s.",
                 "voice": "At one thousand five hundred milliseconds, Ivy checks: one point six seconds left. Then her picture freezes for three seconds.",
                 "mark": ["ivy"],
                 "notes": [["top", "frozen at 1,520 ms", "danger"]]},
                {"say": "Lease 1 runs out, and Ben gets lease 2 and writes 13 updates.",
                 "voice": "Lease one runs out, and Ben gets lease two and writes thirteen updates.",
                 "mark": ["ben"], "dim": ["ivy"], "set": {"ledger": {"rows": 8, "fresh": True}},
                 "move": [[O_B, "msg", 0], [B_L, "write", 700], [B_L, "write", 1300]],
                 "notes": [["top", "lease 1 ends at 3,105 ms", "plain"]]},
                {"say": "At 4,530 ms, Ivy's old update lands on top. Can one more check stop it?",
                 "voice": "At four thousand five hundred thirty milliseconds, Ivy's old update lands on top. Can one more check stop it?",
                 "mark": ["ledger"], "set": {"ledger": {"rows": 9, "fresh": True}},
                 "move": [[I_L, "write", 0]],
                 "notes": [["top", "1.4 s after lease 1 ran out", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: a second check moves the gap
            "part": 1,
            "title": "A second check shrinks the gap to 5 ms",
            "chips": ["Count from the send, check before the send", "A freeze at 1,562 ms still got through",
                      "No margin closes the gap"],
            "show": ["omar", "ivy", "ben", "ledger"],
            "beats": [
                {"say": "So Ivy checks again right before she sends. She counts her lease from the moment that she asked.",
                 "mark": ["ivy"], "move": [[O_I, "msg", 0]],
                 "notes": [["top", "the careful worker", "sand"]]},
                {"say": "In the code, this is the careful worker, with a 200 ms margin. The same freeze at 1,520 ms: Ivy drops her update.",
                 "voice": "In the code, this is the careful worker, with a margin of two hundred milliseconds. After the same freeze, Ivy drops her update.",
                 "mark": ["ivy"],
                 "notes": [["top", "the check before the send fails", "mint"]]},
                {"say": "Now the freeze starts at 1,562 ms, after her last check at 1,560 ms.",
                 "voice": "Now the freeze starts at one thousand five hundred sixty-two milliseconds, after her last check.",
                 "mark": ["ivy"]},
                {"say": "At 4,567 ms, the ledger applies her update under lease 1 again.",
                 "voice": "At four thousand five hundred sixty-seven milliseconds, the ledger applies her update under lease one again.",
                 "mark": ["ledger"], "set": {"ledger": {"rows": 9, "fresh": True}}, "move": [[I_L, "write", 0]],
                 "notes": [["top", "stale write at 4,567 ms", "danger"]]},
                {"say": "The gap shrank from 65 ms to 5 ms. So what freezes Ivy's picture?",
                 "voice": "The gap shrank from sixty-five to five milliseconds. So what freezes Ivy's picture?",
                 "mark": ["ivy"]},
            ],
        },
        {   # chapter 3, part 3: the collector stops each thread
            "part": 2,
            "title": "Her own collector froze the picture",
            "chips": ["G1 by default, ZGC on request", "ZGC paused under 0.1 ms, a thread stalled 58.5 ms",
                      "The lease renewer stops too"],
            "show": ["omar", "ivy", "ben", "ledger", "gc"],
            "beats": [
                {"say": "Inside Ivy's laptop, the garbage collector stops each thread to free memory. The thread that renews the lease stops too.",
                 "mark": ["gc"], "set": {"gc": {"stop": True}}, "dim": ["ivy"],
                 "notes": [["top", "stop the world: no code of yours runs", "danger"]]},
                {"say": "G1, the default collector, aims for pauses under 200 ms: a goal, not a promise.",
                 "voice": "G one, the default collector, aims for pauses under two hundred milliseconds: a goal, not a promise.",
                 "mark": ["gc"]},
                {"say": "In the lab, G1 stalled a thread for up to 137 ms.",
                 "voice": "In the lab, G one stalled a thread for up to one hundred thirty-seven milliseconds.",
                 "mark": ["ivy"],
                 "notes": [["top", "G1 up to 137 ms, Serial up to 437 ms", "plain"]]},
                {"say": "ZGC paused under 0.1 ms. The thread still stalled up to 58.5 ms.",
                 "voice": "Z G C paused under zero point one milliseconds. The thread still stalled up to fifty-eight point five.",
                 "mark": ["gc"], "set": {"gc": {"stop": False}},
                 "notes": [["top", "ZGC: the log and the thread disagree", "plain"]]},
                {"say": "Other programs need the same cores. And the collector is not the only thing that freezes Ivy.",
                 "mark": ["ivy"]},
            ],
        },
        {   # chapter 4, part 4: the machine can stop a program too
            "part": 3,
            "title": "The machine can freeze her too",
            "chips": ["Steal time, CPU quota, `SIGSTOP`, disk", "1.47 s of a 1.59 s pause was a log write",
                      "The stale write comes first"],
            "show": ["omar", "ivy", "ben", "ledger", "host"],
            "beats": [
                {"say": "The host can stop Ivy. Live migration usually stops a VM for much less than 1 s.",
                 "voice": "The host can stop Ivy. Live migration usually stops a V M for much less than one second.",
                 "mark": ["host"], "dim": ["ivy"]},
                {"say": "A CPU quota stops her until the next 100 ms period, and `SIGSTOP` until `SIGCONT`.",
                 "voice": "A C P U quota stops her until the next one hundred millisecond period, and sig stop until sig cont.",
                 "mark": ["host"], "dim": ["ivy"],
                 "notes": [["top", "quota period: 100 ms", "plain"]]},
                {"say": "A disk write can hide in a pause. LinkedIn found 1.47 s of GC log write in one G1 pause.",
                 "voice": "A disk write can hide in a pause. LinkedIn found one point four seven seconds of log write in one G one pause.",
                 "mark": ["host"],
                 "notes": [["top", "1.47 s of 1.59 s: one write() of the log", "danger"]]},
                {"say": "In the lab box, `kill -STOP` froze a lease holder for 4 s.",
                 "voice": "In the lab box, kill stop froze a lease holder for four seconds.",
                 "mark": ["ivy"]},
                {"say": "Its stale write came first, before it read its clock. How often does this occur?",
                 "mark": ["ledger"], "set": {"ledger": {"rows": 9, "fresh": True}}, "move": [[I_L, "write", 0]]},
            ],
        },
        {   # chapter 5, part 5: careful workers, 14 times fewer
            "part": 4,
            "title": "Careful Ivy writes late 14 times less",
            "chips": ["`DamageDemo`: random freezes on both", "3 s freezes: 1,282 stale writes, then 88",
                      "A margin adds nothing"],
            "callout": ["insight", "Rule", "Use all three fixes of the careful worker. A margin adds nothing."],
            "show": ["omar", "ivy", "ben", "ledger"],
            "beats": [
                {"say": "In the code, `DamageDemo` freezes both workers at random.",
                 "voice": "In the code, the damage demo freezes both workers at random.",
                 "mark": ["ivy", "ben"]},
                {"say": "With 3 s freezes, the naive worker wrote late 1,282 times. The careful worker wrote late 88 times.",
                 "voice": "With three second freezes, the naive worker wrote late one thousand two hundred eighty-two times. The careful worker wrote late eighty-eight times.",
                 "mark": ["ledger"], "move": [[I_L, "write", 0], [I_L, "write", 600]],
                 "notes": [["top", "naive 1,282, careful 88", "plain"]]},
                {"say": "Margins of 0, 200 or 500 ms each gave 88. A freeze that hurts lasts longer than 1 s.",
                 "voice": "Margins of zero, two hundred or five hundred milliseconds each gave eighty-eight. A freeze that hurts lasts longer than one second.",
                 "mark": ["ivy"]},
                {"say": "With a 10 s lease, 3 s freezes did no harm. 8 s freezes still gave 24 stale writes.",
                 "voice": "With a ten second lease, three second freezes did no harm. Eight second freezes still gave twenty-four stale writes.",
                 "mark": ["omar"], "move": [[O_I, "msg", 0]],
                 "notes": [["top", "10 s lease, 8 s freezes: 24 stale", "danger"]]},
                {"say": "And a long lease makes Ben wait longer after a real crash. So who can say no?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 6, part 6: only the ledger can refuse it; back to the first scene
            "part": 5,
            "title": "Only the ledger can refuse her",
            "chips": ["A check outside the worker", "64 of 88 stale writes landed on Ben's work",
                      "This lab's ledger accepts each write"],
            "callout": ["warn", "Rule", "Only something that does not stop with the worker can refuse its write."],
            "show": ["omar", "ivy", "ben", "ledger"],
            "beats": [
                {"say": "Each fix moves the line. A freeze after the last check, longer than the rest of the lease, gets through.",
                 "mark": ["ivy"]},
                {"say": "Of the 88 stale writes, 64 landed on top of Ben's newer work.",
                 "voice": "Of the eighty-eight stale writes, sixty-four landed on top of Ben's newer work.",
                 "mark": ["ledger"], "set": {"ledger": {"rows": 9, "fresh": True}},
                 "move": [[B_L, "write", 0], [I_L, "write", 700]],
                 "notes": [["top", "64 on top of a newer lease", "danger"]]},
                {"say": "Ivy cannot refuse her own late write. The ledger does not freeze with her, and it sees each write.",
                 "mark": ["ledger"]},
                {"say": "In the code, this ledger accepts each write. The lesson on fencing tokens gives each lease a number that grows.",
                 "mark": ["omar"], "move": [[O_B, "msg", 0]],
                 "notes": [["top", "next: a number on each lease", "mint"]]},
                {"say": "Later, Ivy freezes on the call again. In your code, who refuses her old write?",
                 "mark": ["ivy"],
                 "notes": [["top", "who refuses the late write?", "mint"]]},
            ],
        },
    ],
}
