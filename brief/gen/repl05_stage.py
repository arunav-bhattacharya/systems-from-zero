"""The stage of lesson repl-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/repl05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your card app keeps the open holds of shop M-0042. With one leader in Virginia, a reader in Frankfurt
   waits 70 ms for each write. So the coffee shop notebook gets a copy at a branch in each region.
2. The people: Anna writes in the Frankfurt copy (leader eu), and Ben in the Virginia copy (leader us). In chapter 2,
   Mia opens a third branch (ap).
3. The stake: at 0 ms Anna adds h-eu, at 10 ms Ben adds h-us. After the calls, Frankfurt shows only h-us and Virginia
   only h-eu. Both clients got an OK, and no copy has both holds.
4. The search: one phone call from near: what it carries, and the order in which it arrives (the overtake at ap).
5. The first fix that fails: a timestamp on each line. Ben's clock runs 60 ms behind, the capture gets the stamp -15,
   and the insert stays.
6. The turn: each line says which lines it saw; each shop gets one home branch that writes its lines; where two
   writers stay, keep both lines as siblings, not the higher timestamp.
7. The return: the next morning, each hold of M-0042 goes to Anna in Frankfurt, and the copies agree. In your code:
   which place writes each row of money?

The picture is the analogy of the lesson (brief/retrofit/repl-05.md and the key "analogy"): two branches of one coffee shop,
each with its own copy of the coffee shop notebook, and the phone call that carries the new lines (the log). It is the same
notebook-at-branches picture as repl-01 to repl-03 for a copy of the log at each site. Each number of the stage is a
number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The phone line between the first two branches is on the
centre line at the back. Anna (eu, left) and Ben (us, right) are a mirror pair, each with a link to the phone. Mia (ap)
comes in chapter 2 on the centre line at the front, with a direct link to each of the two first branches. Each branch
keeps its copy of the notebook behind or in front of its desk.
"""

E_T, U_T, E_A, U_A = "et", "ut", "ea", "ua"   # Anna to the phone, Ben to the phone, Anna to Mia, Ben to Mia

BASE = ["tel", "eu", "us", "beu", "bus"]
ALL = BASE + ["ap", "bap"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor with the branches of one coffee shop. A telephone stands at the back on the centre line. "
           "Anna's desk, signed eu, stands on the left with her copy of the notebook. Ben's desk, signed us, "
           "stands on the right with his own copy. Later Mia's desk, signed ap, stands at the front with a third copy. "
           "Lines join her desk to the two other desks.",
    "legend": [["a call with new lines: the log", "msg"], ["a hold sent to its home branch", "req"]],
    "view": {"wide": [-350, -150, 700, 360], "phone": [-170, -190, 340, 420]},
    "slots": {
        "top": {"wide": [0, -128], "phone": [0, -166]},
        "left": {"wide": [-228, 150], "phone": [0, 172]},
        "right": {"wide": [228, 150], "phone": [0, 200]},
    },
    "things": {
        "tel": {"kind": "Telephone", "at": [-4, 4], "phone": [-5, 5], "name": "Phone line", "tag": "over"},
        "eu": {"kind": "ServiceDesk", "at": [-4, -5], "phone": [-5, -2], "name": "Anna, eu",
               "opts": {"sign": "eu", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "us": {"kind": "ServiceDesk", "at": [5, 4], "phone": [2, 5], "name": "Ben, us",
               "opts": {"sign": "us", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "beu": {"kind": "Ledger", "at": [-8, -5], "phone": None, "opts": {"rows": 4, "fresh": False}},
        "bus": {"kind": "Ledger", "at": [5, 8], "phone": None, "opts": {"rows": 4, "fresh": False}},
        "ap": {"kind": "ServiceDesk", "at": [5, -5], "phone": [2, -2], "name": "Mia, ap",
               "opts": {"sign": "ap", "skin": "medium", "hair": "#2b211c"}},
        "bap": {"kind": "Ledger", "at": [9, -9], "phone": None, "opts": {"rows": 3, "fresh": False}},
    },
    "links": {
        E_T: ["eu", "tel", {"heads": "both"}],
        U_T: ["us", "tel", {"heads": "both"}],
        E_A: ["eu", "ap", {"heads": "both"}],
        U_A: ["us", "ap", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a leader in each region, and the first conflict
            "part": 0,
            "title": "Two branches confirm, and a hold is lost",
            "chips": ["A leader in each region, copied after the OK", "`eu` reads `{h-us}`, `us` reads `{h-eu}`",
                      "Both clients got an OK, and no error came"],
            "show": BASE,
            "links": {E_A: "hide", U_A: "hide"},
            "beats": [
                {"say": "Your card app keeps the holds of one shop. With one leader in Virginia, Frankfurt waits 70 ms.",
                 "voice": "Your card app keeps the holds of one shop. With one leader in Virginia, Frankfurt waits seventy milliseconds.",
                 "mark": ["eu"], "move": [[E_T, "msg", 0], [U_T, "msg", 500], [U_T, "back", 1100, "back"], [E_T, "back", 1600, "back"]],
                 "notes": [["top", "one leader: 70 ms for each write", "plain"]]},
                {"say": "So each region gets a branch with a copy of the notebook: Anna in Frankfurt, Ben in Virginia.",
                 "mark": ["eu", "us"],
                 "notes": [["left", "Anna: leader eu, OK in 1 ms", "sand"], ["right", "Ben: leader us, OK in 1 ms", "sand"]]},
                {"say": "Each branch writes at once and phones its lines later. In the code, each branch is a leader.",
                 "mark": ["tel"], "move": [[E_T, "msg", 0], [U_T, "msg", 700]],
                 "notes": [["top", "multi-leader: the call carries the log", "sand"]]},
                {"say": "At 0 ms, Anna adds the hold `h-eu`. At 10 ms, Ben adds `h-us`.",
                 "voice": "At zero milliseconds, Anna adds the hold H E U. At ten, Ben adds H U S.",
                 "mark": ["eu", "us"], "set": {"beu": {"rows": 5, "fresh": True}, "bus": {"rows": 5, "fresh": True}},
                 "notes": [["left", "h-eu, confirmed", "plain"], ["right", "h-us, confirmed", "plain"]]},
                {"say": "Then Frankfurt shows only `h-us`, and Virginia only `h-eu`. What does a third branch add?",
                 "voice": "Then Frankfurt shows only H U S, and Virginia only H E U. What does a third branch add?",
                 "mark": ["eu", "us"], "set": {"beu": {"rows": 5, "fresh": False}, "bus": {"rows": 5, "fresh": False}},
                 "move": [[E_T, "msg", 0], [U_T, "msg", 0]],
                 "notes": [["top", "two OKs, and no copy has both holds", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: topologies, the origin tag, and the overtake
            "part": 1,
            "title": "A fast call overtakes, and Mia skips it",
            "chips": ["Each change carries its origin: `origin = none`", "`ap` keeps AUTHORIZED: `update_missing`",
                      "A skewed timestamp keeps the insert"],
            "show": BASE,
            "beats": [
                {"say": "Mia opens a third branch, `ap`. Each line carries the name of its first branch.",
                 "voice": "Mia opens a third branch, A P. Each line carries the name of its first branch.",
                 "mark": ["ap"], "add": ["ap", "bap"],
                 "notes": [["top", "all to all, with origin = none", "plain"]]},
                {"say": "Anna writes the payment pay-81723 as AUTHORIZED. Ben hears it at 40 ms and captures it.",
                 "voice": "Anna writes the payment pay eight one seven two three as authorized. Ben hears it at forty milliseconds and captures it.",
                 "mark": ["eu"], "move": [[E_T, "msg", 0], [U_T, "msg", 600, "back"]],
                 "notes": [["left", "insert: AUTHORIZED", "plain"], ["right", "update: CAPTURED", "plain"]]},
                {"say": "Ben's call reaches Mia in 30 ms, and Anna's in 150 ms. So the capture comes first.",
                 "voice": "Ben's call reaches Mia in thirty milliseconds, and Anna's in one hundred fifty. So the capture comes first.",
                 "mark": ["ap"], "move": [[U_A, "msg", 0], [E_A, "msg", 1400]],
                 "notes": [["top", "us to ap 30 ms, eu to ap 150 ms", "plain"]]},
                {"say": "Mia has no such row, so PostgreSQL skips the capture (`update_missing`), and `ap` stays AUTHORIZED.",
                 "voice": "Mia has no such row, so Postgres skips the capture, and A P stays authorized.",
                 "mark": ["ap"],
                 "notes": [["top", "ap: AUTHORIZED, for good", "danger"]]},
                {"say": "A timestamp fails too, because Ben's clock runs 60 ms behind. Then the capture says which line it saw.",
                 "voice": "A timestamp fails too, because Ben's clock runs sixty milliseconds behind. Then the capture says which line it saw.",
                 "mark": ["us"],
                 "notes": [["right", "stamp -15: the insert stays", "danger"], ["left", "carry what it saw: all CAPTURED", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: a home region, unique keys and balances
            "part": 2,
            "title": "One home branch writes each shop",
            "chips": ["M-0042 has its home in `eu`", "Both servers stop with `insert_exists`",
                      "A balance rule has no merge"],
            "callout": ["insight", "Rule", "Give each row one home leader. Move the home only after the old leader stops."],
            "show": ALL,
            "beats": [
                {"say": "Mia waits for that line, and all three read CAPTURED. Then the shop gets a home: Frankfurt.",
                 "voice": "Mia waits for that line, and all three read captured. Then the shop gets a home: Frankfurt.",
                 "mark": ["eu"],
                 "notes": [["left", "home of M-0042: eu", "mint"]]},
                {"say": "Ben sends each hold to Anna. In the code, that is a home region.",
                 "mark": ["us"], "move": [[U_T, "req", 0], [E_T, "req", 600, "back"]]},
                {"say": "A unique key needs each line, but each branch checks only its own copy.",
                 "mark": ["eu", "us"]},
                {"say": "During a cut, Anna and Ben each add the shop M-0077. Both calls stop with `insert_exists`.",
                 "voice": "During a cut, Anna and Ben each add the shop M zero zero seven seven. Both calls stop with a duplicate-row error.",
                 "mark": ["eu", "us"], "move": [[E_T, "msg", 0], [U_T, "msg", 0]],
                 "notes": [["top", "insert_exists: the link waits for a person", "danger"]]},
                {"say": "Two approvals of 600 from 1,000 have no merge either. Where two branches still write, which line wins?",
                 "voice": "Two approvals of six hundred from one thousand have no merge either. Where two branches still write, which line wins?",
                 "mark": ["tel"],
                 "notes": [["top", "600 + 600 against 1,000: one place decides", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: last write wins against siblings
            "part": 3,
            "title": "The higher stamp wins, and holds vanish",
            "chips": ["Keep the higher timestamp, or keep both", "Gap 300 ms: 75 holds lost (12.5%)",
                      "No error tells anybody"],
            "show": BASE,
            "links": {E_A: "hide", U_A: "hide"},
            "beats": [
                {"say": "The usual default keeps the line with the higher timestamp, and drops the other with no error.",
                 "mark": ["eu", "us"],
                 "notes": [["top", "last write wins", "plain"]]},
                {"say": "In the lab, each call between Anna and Ben takes 20 to 80 ms.",
                 "voice": "In the lab, each call between Anna and Ben takes twenty to eighty milliseconds.",
                 "mark": ["tel"], "move": [[E_T, "msg", 0], [U_T, "msg", 300], [U_T, "msg", 1200, "back"], [E_T, "msg", 1500, "back"]]},
                {"say": "With 300 ms between writes, 75 of 600 holds were lost. With 10 ms, 330.",
                 "voice": "With three hundred milliseconds between writes, seventy-five of six hundred holds were lost. With ten milliseconds, three hundred thirty.",
                 "mark": ["eu", "us"],
                 "notes": [["top", "300 ms: 75 lost; 10 ms: 330 lost", "danger"]]},
                {"say": "The other way keeps both lines, called siblings. Each line lists what its branch saw, and the reader merges them.",
                 "mark": ["eu", "us"],
                 "notes": [["top", "siblings: 0 holds lost", "mint"]]},
                {"say": "The price: one write carried more than 590 ids. So who writes a line in real products?",
                 "voice": "The price: one write carried more than five hundred ninety ids. So who writes a line in real products?",
                 "mark": ["us"],
                 "notes": [["right", "one write: more than 590 ids", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: multi-region products; back to the first scene
            "part": 4,
            "title": "For money, one branch writes each row",
            "chips": ["Aurora, CockroachDB, DynamoDB, MySQL", "MREC charged the card 2 times, MRSC 1 time",
                      "Last write wins on money drops a payment"],
            "show": BASE,
            "links": {E_A: "hide", U_A: "hide"},
            "beats": [
                {"say": "Ask two questions: how many branches write one row, and does a write wait?",
                 "mark": ["tel"]},
                {"say": "Aurora has one writing region. CockroachDB keeps a home region for each row.",
                 "voice": "Aurora has one writing region. Cockroach D B keeps a home region for each row.",
                 "mark": ["eu"],
                 "notes": [["left", "one writer: Aurora, CockroachDB", "plain"]]},
                {"say": "In DynamoDB MREC, each region writes, and the last writer wins.",
                 "voice": "In Dynamo D B, M R E C lets each region write, and the last writer wins.",
                 "mark": ["us"],
                 "notes": [["right", "MREC: many writers, last one wins", "plain"]]},
                {"say": "A retried checkout: MREC charged the card 2 times, MRSC 1 time.",
                 "voice": "A retried checkout: M R E C charged the card two times, M R S C one time.",
                 "mark": ["eu", "us"], "move": [[E_T, "msg", 0], [U_T, "msg", 0]],
                 "notes": [["top", "MREC: 2 charges; MRSC: 1", "danger"]]},
                {"say": "Next morning, each hold of the shop goes to Anna, and the copies agree. Who writes each row of money in your service?",
                 "mark": ["eu"], "move": [[U_T, "req", 0], [E_T, "req", 600, "back"]],
                 "notes": [["top", "one writer for each row of money", "mint"]]},
            ],
        },
    ],
}
