"""The stage of lesson cons-06: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cons06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your payments app, now spread over many machines, as a shop with two tills that print the time on each
   receipt. A transfer of 100 touches two rows in two ranges, and the nightly payout pays batch 1.
2. The people: Nina at till A (the server `settle`, its clock 10 ms fast) and Omar, the auditor at till B (`audit-0`,
   10 ms slow).
3. The stake: Omar's audit starts after batch 1 is paid, and it reads `payouts = 0`, with no error: a stale read.
4. The search: one receipt, from near: the time printed on it against the time of the audit.
5. The first fix that fails: trust the clock of each till. The tills disagree, so the audit misses the batch.
6. The turn: three shop rules. A head office prints every time (the oracle); till A holds the receipt until its time
   has surely passed (commit wait); Omar counts again for a receipt inside his window (the restart). A fourth design
   checks once at commit, and the limit is write skew under snapshot isolation.
7. The return: tonight Omar's audit sees batch 1. In your code: which isolation level does your database give, and who
   pays for the order of time, the writer, the reader or one server?

The picture is the analogy of the lesson (brief/retrofit/cons-06.md and the key "analogy"): the shop with two tills of
the lesson on clocks (dist-03), with Nina at till A and Omar at till B as there, and the hourglass of commit wait as
there. The head office that prints every time is the timestamp oracle. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The books (the stored versions) stand on the centre line
at the back, the head office on the centre line at the front. Till A and till B are a mirror pair, with links to the
books (u = -7, v = 7) and to the head office (v = -5, u = 5). The hourglass of commit wait, and the check of Aurora
DSQL, stand on the centre line between the books and the head office (one at a time).
"""

AB, BB, OA, OB = "ab", "bb", "oa", "ob"   # till A to the books, till B to the books, head office to till A and to till B

NINA = {"skin": "light", "hair": "#6b4a2e", "bun": True}
OMAR = {"skin": "medium", "hair": "#2b211c"}
HEAD = {"skin": "deep", "hair": "#1f1a17", "glasses": True}


def tills(a, b, bad_b=False):
    return {"tilla": dict(NINA, sign=a, bad=False), "tillb": dict(OMAR, sign=b, bad=bad_b)}


SHOP = ["books", "tilla", "tillb"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor with two tills. The books, a shoebox of receipts, stand at the back. Nina works at "
           "till A on the left and Omar audits at till B on the right. A head office desk stands at the front, and an "
           "hourglass or a check gate stands in the middle when a step needs it.",
    "legend": [["a receipt written: a commit", "write"], ["a read of the books", "back"],
               ["a call to the head office", "msg"]],
    "view": {"wide": [-350, -180, 700, 336], "phone": [-170, -196, 340, 330]},
    "slots": {
        "top": {"wide": [0, -162], "phone": [0, -178]},
    },
    "things": {
        "books": {"kind": "Shoebox", "at": [-7, 7], "phone": [-3, 3], "name": "The books", "tag": "over",
                  "opts": {"fill": 2}},
        "tilla": {"kind": "ServiceDesk", "at": [-7, -5], "phone": [-3, -3], "name": "Nina: till A",
                  "opts": dict(NINA, sign="settle")},
        "tillb": {"kind": "ServiceDesk", "at": [5, 7], "phone": [3, 3], "name": "Omar: till B",
                  "opts": dict(OMAR, sign="audit-0")},
        "office": {"kind": "ServiceDesk", "at": [5, -5], "phone": [3, -3], "name": "Head office",
                   "opts": dict(HEAD, sign="PD")},
        "glass": {"kind": "Hourglass", "at": [-1, 1], "phone": [-1, 1], "name": "Commit wait"},
        "gate": {"kind": "Gate", "at": [-1, 1], "phone": [-1, 1], "name": "Commit check"},
    },
    "links": {
        AB: ["tilla", "books", {"heads": "both"}],
        BB: ["tillb", "books", {"heads": "both"}],
        OA: ["office", "tilla", {"heads": "both"}],
        OB: ["office", "tillb", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: four layers under one transfer
            "part": 0,
            "title": "Two rows, two ranges, one commit time",
            "chips": ["Ranges, Raft, two-phase commit, versions", "Both rows carry one commit timestamp",
                      "Who gives the time? Is higher later?"],
            "show": SHOP,
            "set": tills("settle", "audit-0"),
            "beats": [
                {"say": "Your payments app is now a shop with two tills, on two machines. Each till prints the time on its receipts.",
                 "mark": ["tilla", "tillb"],
                 "notes": [["top", "the shop with two tills", "sand"]]},
                {"say": "Nina at till A moves 100 between two accounts. The two rows sit in ranges 87 and 88.",
                 "voice": "Nina at till A moves one hundred between two accounts. The two rows sit in ranges eighty-seven and eighty-eight.",
                 "mark": ["tilla"], "move": [[AB, "write", 0]],
                 "notes": [["top", "A-1001 in range 87, M-2001 in range 88", "plain"]]},
                {"say": "Each range is a Raft group, and two-phase commit joins them. Both rows get one commit time.",
                 "mark": ["books"],
                 "notes": [["top", "both rows: one commit timestamp", "mint"]]},
                {"say": "In the code, each version carries that time. A reader sees each commit at or below its time.",
                 "mark": ["books"], "move": [[BB, "back", 0, "back"]]},
                {"say": "But which till gives the time, and is a higher time always later?",
                 "mark": ["tillb"]},
            ],
        },
        {   # chapter 2, part 2: one server hands out each timestamp
            "part": 1,
            "title": "A head office prints every time",
            "chips": ["TiDB: PD gives `start_ts` and `commit_ts`", "Without it, the audit reads `payouts = 0`",
                      "Each transaction calls one server"],
            "show": SHOP,
            "set": tills("+10 ms", "-10 ms"),
            "beats": [
                {"say": "Nina pays batch 1 at till A, 10 ms fast. Omar audits at till B, 10 ms slow.",
                 "voice": "Nina pays batch one at till A, ten milliseconds fast. Omar audits at till B, ten milliseconds slow.",
                 "mark": ["tilla", "tillb"]},
                {"say": "Till A stamps 10, and Nina hears paid at 8 ms. Then Omar starts, with his clock at -1.",
                 "voice": "Till A stamps ten, and Nina hears paid at eight milliseconds. Then Omar starts, with his clock at minus one.",
                 "mark": ["tilla"], "set": tills("at 10", "read -1"), "move": [[AB, "write", 0]]},
                {"say": "Batch 1 looks like the future to him. He reads `payouts = 0`, a stale read.",
                 "voice": "Batch one looks like the future to him. He reads zero payouts, a stale read.",
                 "mark": ["tillb"], "set": tills("at 10", "read -1", bad_b=True), "move": [[BB, "back", 0, "back"]],
                 "notes": [["top", "STALE: the audit missed batch 1", "danger"]]},
                {"say": "So a head office prints every time, each higher than the last. TiDB works this way.",
                 "voice": "So a head office prints every time, each higher than the last. Ti D B works this way.",
                 "mark": ["office"], "add": ["office"], "set": tills("ask PD", "ask PD"),
                 "move": [[OA, "msg", 0], [OB, "msg", 900], [OA, "back", 0, "back"], [OB, "back", 900, "back"]],
                 "notes": [["top", "an oracle: 46 bits of ms, an 18-bit counter", "plain"]]},
                {"say": "Omar asks after the commit, so he sees the batch. But each transaction calls one server.",
                 "mark": ["office"], "move": [[BB, "back", 0, "back"]],
                 "notes": [["top", "fresh, but one or two round trips to PD", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: Spanner, wait out the clock error
            "part": 2,
            "title": "Till A holds the receipt until 20 ms",
            "chips": ["TrueTime: `TT.now()` gives an interval", "Told at 20 ms; the audit at 21 sees it",
                      "Each write waits about twice the error"],
            "callout": ["insight", "Rule", "Tell no one about a commit until its time has surely passed on each clock."],
            "show": SHOP + ["glass"],
            "set": tills("+10 ms", "-10 ms"),
            "beats": [
                {"say": "Spanner has no head office. Each clock also reports its error: TrueTime.",
                 "voice": "Spanner has no head office. Each clock also reports its error: true time.",
                 "mark": ["tilla"]},
                {"say": "With an error of 10 ms, till A stamps batch 1 at 20: its clock plus the error.",
                 "voice": "With an error of ten milliseconds, till A stamps batch one at twenty: its clock plus the error.",
                 "mark": ["tilla"], "set": tills("at 20", "-10 ms"), "move": [[AB, "write", 0]]},
                {"say": "The commit is decided at 8 ms, but Nina hears of it only at 20 ms.",
                 "voice": "The commit is decided at eight milliseconds, but Nina hears of it only at twenty milliseconds.",
                 "mark": ["glass"], "set": tills("at 20", "-10 ms"),
                 "notes": [["top", "decided at 8 ms, told at 20 ms", "plain"]]},
                {"say": "Omar reads at 21 and sees batch 1. In the code, that hold is commit wait.",
                 "voice": "Omar reads at twenty-one and sees batch one. In the code, that hold is commit wait.",
                 "mark": ["tillb"], "set": tills("at 20", "read 21"), "move": [[BB, "back", 0, "back"]],
                 "notes": [["top", "fresh: the audit sees batch 1", "mint"]]},
                {"say": "The wait is about twice the error, so special clocks keep it small. What can an ordinary clock do?",
                 "mark": ["glass"]},
            ],
        },
        {   # chapter 4, part 4: CockroachDB, the reader restarts
            "part": 3,
            "title": "Omar counts again inside his window",
            "chips": ["An HLC and a max offset of 500 ms", "Restart at 10: 4 ms, not 2",
                      "Skew past the bound breaks one key"],
            "show": SHOP,
            "set": tills("+10 ms", "-10 ms"),
            "beats": [
                {"say": "CockroachDB uses ordinary clocks. Till A stamps batch 1 at 10 and tells Nina at 8 ms.",
                 "voice": "Cockroach D B uses ordinary clocks. Till A stamps batch one at ten and tells Nina at eight milliseconds.",
                 "mark": ["tilla"], "set": tills("at 10", "-10 ms"), "move": [[AB, "write", 0]]},
                {"say": "Omar reads at -1. Any clock can be off by the bound, so his window goes up to 19.",
                 "voice": "Omar reads at minus one. Any clock can be off by the bound, so his window goes up to nineteen.",
                 "mark": ["tillb"], "set": tills("at 10", "read -1"),
                 "notes": [["top", "uncertain up to 19", "plain"]]},
                {"say": "Batch 1, at 10, is inside the window. Omar cannot place it, so he restarts at 10.",
                 "voice": "Batch one, at ten, is inside the window. Omar cannot place it, so he restarts at ten.",
                 "mark": ["tillb"], "set": tills("at 10", "read 10"), "move": [[BB, "back", 0, "back"]],
                 "notes": [["top", "a restart at 10", "plain"]]},
                {"say": "Now he sees batch 1. The audit took 4 ms, not 2.",
                 "voice": "Now he sees batch one. The audit took four milliseconds, not two.",
                 "mark": ["tillb"],
                 "notes": [["top", "fresh: 1 restart, 4 ms", "mint"]]},
                {"say": "In the code, the bound is 500 ms. Can a database just check once?",
                 "voice": "In the code, the bound is five hundred milliseconds. Can a database just check once?",
                 "mark": ["tilla"]},
            ],
        },
        {   # chapter 5, part 5: Aurora DSQL, one check at commit
            "part": 4,
            "title": "The second writer gets 40001 at commit",
            "chips": ["Aurora DSQL: one check at `COMMIT`", "The later writer of a row gets `40001`",
                      "Snapshot isolation allows write skew"],
            "callout": ["warn", "Rule", "Distributed SQL does not mean serializable. Read the level of each product."],
            "show": SHOP + ["gate"],
            "set": tills("m-cafe", "m-cafe"),
            "beats": [
                {"say": "Aurora DSQL takes no locks. At commit, one check asks if another sale wrote the row first.",
                 "voice": "Aurora D S Q L takes no locks. At commit, one check asks if another sale wrote the row first.",
                 "mark": ["gate"]},
                {"say": "Nina and Omar both add to the shop balance. Omar commits first, so Nina gets `40001`.",
                 "voice": "Nina and Omar both add to the shop balance. Omar commits first, so Nina gets a serialization failure.",
                 "mark": ["tilla"], "set": {"gate": {"state": "closed"}, "tilla": dict(NINA, sign="40001", bad=True)},
                 "move": [[BB, "write", 0, "back"], [AB, "write", 600, "back"]],
                 "notes": [["top", "SQLSTATE 40001: retry the transaction", "danger"]]},
                {"say": "Nothing waits on a lock, so no deadlocks occur. A busy row becomes a retry loop.",
                 "mark": ["gate"], "set": {"tilla": dict(NINA, sign="retry", bad=False)}},
                {"say": "Two limits must sum to 300 or more. Each sale reads 600 and lowers its own.",
                 "voice": "Two limits must sum to three hundred or more. Each sale reads six hundred and lowers its own.",
                 "mark": ["books"], "set": tills("-250", "-250"),
                 "move": [[AB, "back", 0, "back"], [BB, "back", 0, "back"]]},
                {"say": "Both commit, and the sum is 100: write skew. So what does each design cost?",
                 "voice": "Both commit, and the sum is one hundred: write skew. So what does each design cost?",
                 "mark": ["books"], "set": {"gate": {"state": "open"}},
                 "move": [[AB, "write", 0], [BB, "write", 0]],
                 "notes": [["top", "the sum falls from 600 to 100", "danger"]]},
            ],
        },
        {   # chapter 6, part 6: what each design costs; back to the first scene
            "part": 5,
            "title": "Each rule charges for time somewhere",
            "chips": ["`UncertaintyDemo sweep`", "At 10 ms: 283.8 stale audits of 1,000",
                      "At a 250 ms bound, writes take 500 ms"],
            "show": SHOP + ["office"],
            "set": tills("+10 ms", "-10 ms"),
            "beats": [
                {"say": "The lab runs each rule for 10 s. Trusting clocks gives 283.8 stale audits of 1,000.",
                 "voice": "The lab runs each rule for ten seconds. Trusting clocks gives about two hundred eighty-four stale audits of one thousand.",
                 "mark": ["tillb"], "set": tills("+10 ms", "-10 ms", bad_b=True),
                 "notes": [["top", "trust the clocks: 283.8 stale of 1,000", "danger"]]},
                {"say": "Commit wait has none, but each write takes 20 ms, and 500 ms at a bound of 250.",
                 "voice": "Commit wait has none, but each write takes twenty milliseconds, and five hundred at a bound of two hundred fifty.",
                 "mark": ["tilla"],
                 "notes": [["top", "commit wait: writes of 20 ms at 10 ms", "plain"]]},
                {"say": "Restarts cost the writer nothing. But 565.4 audits of 1,000 restart.",
                 "voice": "Restarts cost the writer nothing. But about five hundred sixty-five audits of one thousand restart.",
                 "mark": ["tillb"],
                 "notes": [["top", "restarts: 565.4 of 1,000, audits 4.6 ms", "plain"]]},
                {"say": "So the clock error bound sets the price. The head office charges one call per transaction.",
                 "mark": ["office"]},
                {"say": "Tonight, Omar sees batch 1. Which level does your database give, and who pays for time?",
                 "voice": "Tonight, Omar sees batch one. Which level does your database give, and who pays for time?",
                 "mark": ["tillb"], "set": tills("+10 ms", "read 21"), "move": [[BB, "back", 0, "back"]],
                 "notes": [["top", "the writer, the reader, or one server pays", "mint"]]},
            ],
        },
    ],
}
