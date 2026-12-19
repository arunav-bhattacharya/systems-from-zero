"""The stage of lesson txn-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/txn05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop at the morning rush. The payments app keeps two paper tallies, tally 1 for the cafe
   (account 1) and tally 2 for Ivy (account 2), with one pen on each tally.
2. The people: Anna and Ben, the two cashiers of JVM Workbench (two transactions). A manager (PostgreSQL) watches.
3. The stake: a refund and a payment change one tally at the same moment, and one change must not get lost.
4. The search: who holds which pen? The row names its locker (`xmax` 884), and `pg_locks` shows the waiter.
5. The first fix: give the pen back early. The undo of a failed refund then removes a value that Ben used. Keep each
   pen to the end, and a migration and two pens in opposite orders show the price: a queue, and a deadlock.
6. The turn: under SERIALIZABLE, a reader takes no pen. It writes initials on a slip, and the manager reads the
   slips at the end and stops the second commit (40001).
7. The return: the morning rush again. SSI kept 97% of the speed, two-phase locking 48%, a hot row still fails, and
   a guarantee is code. In your code: in which order do you take the pens, and where is the retry loop?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the two cashiers of JVM Workbench, a
pen is a lock, and the same picture for the same idea. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The two tallies are on the centre line (tally 1 at the
back, tally 2 at the front), and Anna and Ben are a mirror pair, so each cashier has a link to each tally along an
axis. Pen 1 stands behind tally 1 and pen 2 in front of tally 2. The manager and the slip are a mirror pair at the
back. Max (the migration) comes in on v = 4, behind tally 1.
"""

A1, A2, B1, B2, M1 = "a1", "a2", "b1", "b2", "m1"   # Anna and Ben to each tally, Max to tally 1

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor. Two paper tallies stand on the centre line, one at the back and one at the "
           "front. Each tally has one pen in a holder. Anna stands on the left and Ben on the right, and each cashier "
           "has a link to each tally. A manager stands at the back left, and a slip on a clipboard at the back right.",
    "legend": [["a write, with the pen", "req"], ["a read", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, 112], "phone": [0, 100]},
        "right": {"wide": [218, 112], "phone": [0, 126]},
    },
    "things": {
        "t1": {"kind": "Tally", "at": [-5, 5], "phone": [-7, 7], "name": "Tally 1", "opts": {"total": "", "marks": 6}},
        "t2": {"kind": "Tally", "at": [5, -5], "phone": [-1, 1], "name": "Tally 2", "opts": {"total": "", "marks": 3}},
        "pen1": {"kind": "Pen", "at": [-8, 8], "phone": [-10, 10], "name": "Pen 1", "tag": "over"},
        "pen2": {"kind": "Pen", "at": [8, -3], "phone": [3, 2], "name": "Pen 2"},
        "anna": {"kind": "Person", "at": [-5, -5], "phone": [-7, 1], "name": "Anna",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#5a3a24"}},
        "ben": {"kind": "Person", "at": [5, 5], "phone": [-1, 7], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "glasses": True}},
        "mgr": {"kind": "Person", "at": [-12, -2], "phone": None, "name": "Manager",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "slip": {"kind": "Form", "at": [2, 12], "phone": None, "name": "Read slip",
                 "opts": {"rows": [{}, {}, {}]}},
        "max": {"kind": "Person", "at": [-12, 5], "phone": None, "name": "Max, migration",
                "opts": {"role": "person", "shirt": "purple", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#a0703c"}},
        "watch": {"kind": "Stopwatch", "at": [2, -9], "phone": None, "opts": {"value": 0.2}},
    },
    "links": {
        A1: ["anna", "t1", {"heads": "both"}],
        A2: ["anna", "t2", {"heads": "both"}],
        B1: ["ben", "t1", {"heads": "both"}],
        B2: ["ben", "t2", {"heads": "both"}],
        M1: ["max", "t1", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: Ben waits for the pen of Anna, and the row names her
            "part": 0,
            "title": "Ben waits for the pen that Anna holds, and the row names her",
            "chips": ["`UPDATE` takes an X lock on the row", "Transaction 884 is in `xmax` of the row",
                      "The second writer waits: `granted` false"],
            "show": ["t1", "t2", "pen1", "pen2", "anna", "ben"],
            "links": {A2: "hide", B2: "hide", M1: "hide"},
            "beats": [
                {"say": "At the morning rush in your coffee shop, Anna and Ben share two tallies, one pen on each.",
                 "mark": ["t1", "t2"],
                 "notes": [["top", "tally 1: the café, tally 2: Ivy", "sand"]]},
                {"say": "Anna takes pen 1 for a refund on the café tally. Ben wants it for a payment, so he waits.",
                 "voice": "Anna takes pen one for a refund on the coffee tally. Ben wants it for a payment, so he waits.",
                 "mark": ["pen1"], "set": {"pen1": {"state": "out"}},
                 "move": [[A1, "req", 0], [B1, "req", 1800]],
                 "notes": [["top", "a refund and a payment on one tally", "sand"], ["left", "Anna holds pen 1", "plain"]]},
                {"say": "In PostgreSQL, the pen is her transaction id, 884, written in the row as `xmax`.",
                 "voice": "In Postgres, the pen is her transaction id, eight hundred eighty-four, written in the row as X max.",
                 "mark": ["t1"], "set": {"pen1": {"state": "out"}},
                 "notes": [["top", "xmax 884: the row names its locker", "plain"]]},
                {"say": "Ben asks for a lock on that id. The view `pg_locks` shows `granted` false.",
                 "voice": "Ben asks for a lock on that id. A system view shows granted false.",
                 "mark": ["ben"], "set": {"pen1": {"state": "out"}},
                 "notes": [["right", "ShareLock on 884: granted f", "danger"]]},
                {"say": "Anna commits, and Ben gets `UPDATE 1` at once. Why must she keep the pen to the end?",
                 "voice": "Anna commits, and Ben gets update one at once. Why must she keep the pen to the end?",
                 "mark": ["anna"], "set": {"pen1": {"state": "in"}}, "move": [[B1, "req", 300]],
                 "notes": [["right", "UPDATE 1 after the commit", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: an early pen breaks an undo; the pen stays to the end, and a migration blocks the line
            "part": 1,
            "title": "Each pen stays to the end, and one migration stops the line",
            "chips": ["Strict 2PL, and `ALTER TABLE` on `accounts`", "A plain SELECT waits behind the ALTER",
                      "One open transaction stops each read"],
            "callout": ["insight", "Rule", "Keep each lock until the transaction ends, and keep transactions short."],
            "show": ["t1", "t2", "pen1", "pen2", "anna", "ben"],
            "links": {A2: "hide", B2: "hide", M1: "hide"},
            "beats": [
                {"say": "Say Anna gives pen 1 back early. Ben then writes on top of her refund.",
                 "voice": "Say Anna gives pen one back early. Ben then writes on top of her refund.",
                 "mark": ["pen1"], "move": [[B1, "req", 600]]},
                {"say": "Then her refund fails on tally 2, and she undoes it. The undo also removes a value that Ben used.",
                 "voice": "Then her refund fails on tally two, and she undoes it. The undo removes a value that Ben used.",
                 "mark": ["t1"], "links": {A2: "solid"}, "move": [[A2, "req", 0]],
                 "notes": [["top", "an early pen: the undo hits Ben", "danger"]]},
                {"say": "So each pen stays until the sale ends. In the code, that is strict two-phase locking.",
                 "mark": ["anna"], "set": {"pen1": {"state": "out"}},
                 "notes": [["top", "strict 2PL: each lock until COMMIT", "mint"]]},
                {"say": "Now Max runs a migration. He waits for an open read of Anna, and the read of Ben waits behind him.",
                 "mark": ["max"], "add": ["max"], "set": {"pen1": {"state": "out"}}, "links": {M1: "solid"},
                 "move": [[M1, "req", 0], [B1, "back", 1400]],
                 "notes": [["left", "ALTER waits for the open read", "danger"], ["right", "SELECT blocked_by {520}", "danger"]]},
                {"say": "With `lock_timeout` at 2s, Max gives up after 2.00 seconds. But what if each cashier holds one pen?",
                 "voice": "With a time limit, Max gives up after two seconds. But what if each cashier holds one pen?",
                 "mark": ["watch"], "add": ["watch"], "remove": ["max"], "links": {M1: "hide"},
                 "set": {"watch": {"value": 0.4}},
                 "move": [[B1, "back", 400, "back"]],
                 "notes": [["top", "lock timeout: the ALTER fails after 2.00 s", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: two pens in opposite orders, a cycle, and one cashier goes back
            "part": 2,
            "title": "Each cashier holds one pen and waits for the other, so one loses",
            "chips": ["Two transfers lock rows in opposite orders", "After 1 second, one gets 40P01",
                      "The loser must run again"],
            "show": ["t1", "t2", "pen1", "pen2", "anna", "ben", "mgr", "slip"],
            "links": {M1: "hide"},
            "beats": [
                {"say": "Anna moves 12.00 from tally 1 to tally 2. Ben moves 8.00 back, and each takes the first pen.",
                 "voice": "Anna moves twelve from tally one to tally two. Ben moves eight back, and each takes the first pen.",
                 "mark": ["anna", "ben"], "set": {"pen1": {"state": "out"}, "pen2": {"state": "out"}},
                 "move": [[A1, "req", 0], [B2, "req", 300]]},
                {"say": "Now Anna waits for pen 2, and Ben waits for pen 1. That cycle is a deadlock.",
                 "voice": "Now Anna waits for pen two, and Ben waits for pen one. That cycle is a deadlock.",
                 "mark": ["pen1", "pen2"], "set": {"pen1": {"state": "out"}, "pen2": {"state": "out"}},
                 "move": [[A2, "req", 0], [B1, "req", 300]],
                 "notes": [["top", "a cycle of waits: a deadlock", "danger"]]},
                {"say": "PostgreSQL does not search at once. After 1 second, Ben's timer fires, and he finds the cycle.",
                 "voice": "Postgres does not search at once. After one second, Ben's timer fires, and he finds the cycle.",
                 "mark": ["watch"], "add": ["watch"], "set": {"pen1": {"state": "out"}, "pen2": {"state": "out"},
                                                             "watch": {"value": 0.17}},
                 "notes": [["top", "deadlock_timeout: 1s", "plain"]]},
                {"say": "The manager sends Ben back with 40P01. Anna goes on, and the tallies show 98800 and 21200.",
                 "voice": "The manager sends Ben back with a deadlock error. Anna goes on, and only her refund shows.",
                 "mark": ["mgr"], "remove": ["watch"], "set": {"pen1": {"state": "out"}, "pen2": {"state": "in"}, "t1": {"total": "98800"},
                                                               "t2": {"total": "21200"}},
                 "move": [[A2, "req", 0]],
                 "notes": [["right", "Ben: 40P01, deadlock detected", "danger"]]},
                {"say": "In your code, take the pens in one order, lowest account first. But some bugs need no pen.",
                 "mark": ["t1"], "set": {"t1": {"total": "98800"}, "t2": {"total": "21200"}},
                 "notes": [["top", "one lock order: the lowest id first", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: write skew, and SSI: initials on a slip, and the manager stops the second commit
            "part": 3,
            "title": "Nobody takes a pen to read, and the manager stops one commit",
            "chips": ["`SERIALIZABLE`: SSI and its SIREAD locks", "Nobody waits; a pivot fails with 40001",
                      "Each transaction needs a retry loop"],
            "show": ["t1", "t2", "pen1", "pen2", "anna", "ben", "mgr", "slip"],
            "set": {"t1": {"total": "7500"}, "t2": {"total": "7500"}},
            "links": {M1: "hide"},
            "beats": [
                {"say": "Now the tallies are two cards of `acct-17`, 75.00 each. Their total must not go below zero.",
                 "voice": "Now the tallies are two cards of one account, seventy-five each. Their total must not go below zero.",
                 "mark": ["t1", "t2"],
                 "notes": [["top", "acct-17: two cards, 75.00 each", "sand"]]},
                {"say": "Anna and Ben each read 150.00. Then each takes 100.00 from a different card.",
                 "voice": "Anna and Ben each read one hundred fifty. Then each takes one hundred from a different card.",
                 "mark": ["anna", "ben"],
                 "move": [[A1, "back", 0, "back"], [B2, "back", 0, "back"], [A1, "req", 1500], [B2, "req", 1500]]},
                {"say": "Under REPEATABLE READ, nobody waits, and both commit. Each card ends at -2500.",
                 "voice": "Under repeatable read, nobody waits, and both commit. Each card ends at minus two thousand five hundred cents.",
                 "mark": ["t1", "t2"], "set": {"t1": {"total": "-2500"}, "t2": {"total": "-2500"}},
                 "notes": [["top", "write skew: each card at -2500", "danger"]]},
                {"say": "Under SERIALIZABLE, a reader takes no pen. It writes initials on a slip, and a slip blocks nobody.",
                 "voice": "Under serializable, a reader takes no pen. It writes initials on a slip, and a slip blocks nobody.",
                 "mark": ["slip"], "set": {"slip": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {}]}, "t1": {"total": "7500"}, "t2": {"total": "7500"}},
                 "notes": [["top", "SIREAD lock: a mark that blocks nobody", "plain"]]},
                {"say": "At the end, the manager reads the slips and finds a cycle. Anna commits, and Ben's commit fails with 40001.",
                 "voice": "At the end, the manager reads the slips and finds a cycle. Anna commits, and Ben's commit fails.",
                 "mark": ["mgr"], "set": {"t1": {"total": "-2500"}, "slip": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {}]}},
                 "notes": [["top", "COMMIT of Ben: 40001, a pivot", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: the price, a hot row, a bug in the database; back to the morning rush
            "part": 4,
            "title": "Slips keep 97% of the speed, and pens on each read keep 48%",
            "chips": ["pgbench with `--max-tries=10`", "A hot row: 1,278 to 5,553 a second",
                      "31% to 36% still failed after 10 tries"],
            "callout": ["warn", "Rule", "Measure SERIALIZABLE with your own transactions, and test your rule."],
            "show": ["t1", "t2", "pen1", "pen2", "anna", "ben", "mgr", "slip"],
            "set": {"slip": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {}]}},
            "links": {M1: "hide"},
            "beats": [
                {"say": "What do the slips cost? In one paper, SSI kept 97% of the speed of snapshot isolation.",
                 "voice": "What do the slips cost? One paper says S S I kept ninety-seven percent of the speed of snapshot isolation.",
                 "mark": ["slip"],
                 "notes": [["left", "SSI: 97%", "mint"]]},
                {"say": "Pens on each read kept 48%. On the test Mac, spread load ran as fast under both levels.",
                 "voice": "Pens on each read kept forty-eight percent. On the test machine, spread load ran as fast under both levels.",
                 "mark": ["pen1", "pen2"],
                 "notes": [["left", "SSI: 97%", "mint"], ["right", "strict 2PL: 48%", "danger"]]},
                {"say": "With 10 hot rows, 31% to 36% failed after 10 tries in the slowest runs.",
                 "voice": "With ten hot rows, thirty-one to thirty-six percent failed after ten tries in the slowest runs.",
                 "mark": ["mgr"],
                 "notes": [["top", "hot rows: 31% to 36% failed", "danger"]]},
                {"say": "Jepsen found six cases of write skew in PostgreSQL 12.3, fixed in August 2020.",
                 "voice": "Jepsen found six cases of write skew in Postgres twelve point three, fixed in two thousand twenty.",
                 "mark": ["slip"],
                 "notes": [["top", "install each minor release", "plain"]]},
                {"say": "Back at the morning rush, no change is lost. In your code, which order takes the pens?",
                 "mark": ["anna", "ben"], "move": [[A1, "req", 0], [B2, "req", 300]],
                 "notes": [["top", "your code: one lock order, one retry loop", "mint"]]},
            ],
        },
    ],
}
