"""The stage of lesson txn-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/txn03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the front desk of your office. One paper sheet keeps the lunch duty of the desk and the bookings of
   room 4.
2. The people: Mia and Leo, two colleagues who use the same sheet.
3. The stake: both leave the lunch duty, so nobody stays at the desk. Then both book room 4 at noon, and room 4 has two
   bookings from 12:30 to 13:00. Nobody gets an error.
4. The search: one line of the sheet, from near: a hand holds a line that is there, and an empty line has nothing to
   hold.
5. The first fix: a hand on each line in the way (FOR UPDATE). It saves the lunch duty, and it fails for the empty
   12:00 line of room 4.
6. The turn: the one pen of the sheet (the lock on the row of room 4), or a stamp on the sheet that refuses an overlap
   (the exclusion constraint). The limits: a path that forgets the pen; a MySQL hand that also covers the gap before a
   line; Serializable, where nobody waits and the database tears up one line at the end.
7. The return: the next day, room 4 has one booking at noon. In your code: which check looks for a row that is not
   there yet?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson (the paper
booking sheet), with "a lock is a hold on one row" (a hand on a line) and "one pen as a lock" (JVM Workbench). Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The sheet and the pen are on the centre line, Mia and Leo
are a mirror pair with links along u = -4 and v = 4 to the sheet, and the pen links reach them with one bend. The
hourglass is on the centre line at the front.
"""

M_S, L_S, P_M, P_L = "ms", "ls", "pm", "pl"     # Mia to the sheet, Leo to the sheet, the pen to Mia, the pen to Leo

# the lines of the sheet: 0 Mia's duty, 1 Leo's duty, 2 room 4 at 09:00, 3 room 4 at 12:00, 4 room 4 at 14:00
DUTY = ["line", "line"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric front desk. A paper sheet on a board stands at the back: two lines of lunch duty and the "
           "bookings of room 4. A pen in a holder stands in front of it. Mia on the left and Leo on the right face "
           "the sheet as a mirror pair. An hourglass stands at the front.",
    "legend": [["a read of the sheet", "back"], ["a new line", "write"], ["the pen", "mine"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 98]},
        "right": {"wide": [218, -72], "phone": [0, 129]},
    },
    "things": {
        "sheet": {"kind": "LineSheet", "at": [-4, 4], "phone": [-8, 8], "name": "The desk sheet", "tag": "over",
                  "opts": {"title": "Desk", "lines": DUTY + ["line", "free", "line"]}},
        "pen": {"kind": "Pen", "at": [3, -3], "phone": [0, 0]},
        "mia": {"kind": "Person", "at": [-4, -8], "phone": [-8, -1], "name": "Mia",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#6b4a2e", "bun": True}},
        "leo": {"kind": "Person", "at": [8, 4], "phone": [1, 8], "name": "Leo",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "glass": {"kind": "Hourglass", "at": [7, -7], "phone": None},
    },
    "links": {
        M_S: ["mia", "sheet", {"heads": "both"}],
        L_S: ["leo", "sheet", {"heads": "both"}],
        P_M: ["pen", "mia", {"heads": "end", "prefer": "V"}],
        P_L: ["pen", "leo", {"heads": "end", "prefer": "U"}],
    },
    "steps": [
        {   # chapter 1, part 1: write skew on the lunch duty, and a hand on each line
            "part": 0,
            "title": "Mia and Leo both count 2 names and both leave the desk",
            "chips": ["`SELECT count(*)`, then `UPDATE` of your own row", "Both count 2, and both commit",
                      "Nobody stays, and no error comes"],
            "show": ["sheet", "pen", "mia", "leo"],
            "links": {P_M: "hide", P_L: "hide"},
            "beats": [
                {"say": "At the front desk of your office, one sheet keeps the lunch duty and room 4.",
                 "voice": "At the front desk of your office, one sheet keeps the lunch duty and room four.",
                 "mark": ["sheet"],
                 "notes": [["top", "one sheet: lunch duty and room 4", "sand"]]},
                {"say": "Mia and Leo both have lunch duty, and one must stay. Each counts the names first.",
                 "mark": ["mia", "leo"], "move": [[M_S, "back", 0, "back"], [L_S, "back", 200, "back"]],
                 "notes": [["left", "Mia counts 2", "plain"], ["right", "Leo counts 2", "plain"]]},
                {"say": "Both see 2 names, so both mark their line off and leave. Nobody stays, and no error comes.",
                 "voice": "Both see two names, so both mark their line off and leave. Nobody stays, and no error comes.",
                 "mark": ["sheet"], "set": {"sheet": {"lines": ["clash", "clash", "line", "free", "line"]}},
                 "move": [[M_S, "write", 0], [L_S, "write", 200]],
                 "notes": [["top", "both left: nobody on duty", "danger"]]},
                {"say": "In the code, each line is a row of `on_call`, and this race is write skew.",
                 "voice": "In the code, each line is a row of on call, and this race is write skew.",
                 "mark": ["sheet"],
                 "notes": [["top", "write skew: two rows, one broken rule", "sand"]]},
                {"say": "With a hand on both lines, Leo waits, sees one name, and stays. But can a hand hold an empty line?",
                 "mark": ["leo"], "set": {"sheet": {"lines": ["held", "held", "line", "free", "line"]}},
                 "notes": [["top", "a hand on each line: FOR UPDATE", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the empty line, and the phantom
            "part": 1,
            "title": "The 12:00 line is empty, so the hand holds nothing",
            "chips": ["`FOR UPDATE` on the check of room 4", "Both checks give `(0 rows)`, with no wait",
                      "Two bookings from 12:30 to 13:00"],
            "show": ["sheet", "pen", "mia", "leo"],
            "set": {"sheet": {"lines": DUTY + ["line", ["free", True], "line"]}},
            "links": {P_M: "hide", P_L: "hide"},
            "beats": [
                {"say": "At noon, Mia wants room 4 from 12:00 to 13:00. Leo wants it from 12:30 to 13:30.",
                 "voice": "At noon, Mia wants room four from noon to one. Leo wants it from half past twelve to half past one.",
                 "mark": ["mia", "leo"],
                 "notes": [["left", "Mia: 12:00 to 13:00", "plain"], ["right", "Leo: 12:30 to 13:30", "plain"]]},
                {"say": "Each looks for a line in the way. The 12:00 line is empty, so a hand has nothing to hold.",
                 "voice": "Each looks for a line in the way. The noon line is empty, so a hand has nothing to hold.",
                 "mark": ["sheet"], "move": [[M_S, "back", 0, "back"], [L_S, "back", 200, "back"]],
                 "notes": [["top", "both checks: (0 rows)", "plain"]]},
                {"say": "Leo does not wait. Both write a line, and room 4 has two bookings from 12:30 to 13:00.",
                 "voice": "Leo does not wait. Both write a line, and room four has two bookings from half past twelve to one.",
                 "mark": ["sheet"], "set": {"sheet": {"lines": DUTY + ["line", "clash", "clash", "line"]}},
                 "move": [[M_S, "write", 0], [L_S, "write", 200]],
                 "notes": [["top", "two bookings: 12:30 to 13:00", "danger"]]},
                {"say": "In the code, that second booking is a phantom: it came after the search.",
                 "mark": ["sheet"],
                 "notes": [["top", "a phantom: a row that came later", "sand"]]},
                {"say": "A hand holds only a line that exists. What can Leo wait for?",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 3, part 3: the pen of the sheet, and the stamp
            "part": 2,
            "title": "The pen of room 4 makes Leo wait, and a stamp refuses overlaps",
            "chips": ["Lock row 4 of `rooms`, or `EXCLUDE USING gist`", "Leo counts 1, or gets 23P01",
                      "One path in the code forgets the pen"],
            "callout": ["insight", "Rule", "If the rule fits a constraint, make it one. Then lock a row that you can name."],
            "show": ["sheet", "pen", "mia", "leo"],
            "set": {"sheet": {"lines": DUTY + ["line", "free", "line"]}},
            "beats": [
                {"say": "The sheet gets one pen, and only its holder writes. Mia takes it first.",
                 "mark": ["pen"], "set": {"pen": {"state": "out"}}, "move": [[P_M, "mine", 0]],
                 "notes": [["left", "Mia has the pen", "sand"]]},
                {"say": "Leo waits for the pen. Then he counts 1 booking and does not book.",
                 "voice": "Leo waits for the pen. Then he counts one booking and does not book.",
                 "mark": ["leo"], "add": ["glass"],
                 "set": {"sheet": {"lines": DUTY + ["line", "new", "line"]}},
                 "notes": [["right", "Leo waits, then counts 1", "mint"]]},
                {"say": "In the code, the pen is a lock on the row of room 4. One path that forgets the pen breaks it.",
                 "voice": "In the code, the pen is a lock on the row of room four. One path that forgets the pen breaks it.",
                 "mark": ["pen"], "remove": ["glass"], "set": {"pen": {"state": "in"}},
                 "notes": [["top", "the pen: a lock on the parent row", "sand"]]},
                {"say": "A stamp on the sheet has no such hole. The exclusion constraint refuses Leo's line with 23P01.",
                 "voice": "A stamp on the sheet has no such hole. The exclusion constraint refuses Leo's line with error twenty-three P zero one.",
                 "mark": ["sheet"], "set": {"sheet": {"stamp": True}},
                 "notes": [["right", "23P01: the stamp refuses Leo", "mint"]]},
                {"say": "But a total fits no stamp. Can a hand hold the empty space itself?",
                 "mark": ["sheet"]},
            ],
        },
        {   # chapter 4, part 4: the predicate lock, and the next-key locks of MySQL
            "part": 3,
            "title": "In MySQL, the hand covers the 14:00 line and the gap before it",
            "chips": ["`FOR UPDATE` through the index `room_time`", "Leo's 13:30 waits, then error 1205",
                      "The hand also stops harmless lines"],
            "show": ["sheet", "pen", "mia", "leo"],
            "set": {"sheet": {"lines": DUTY + ["line", "free", "line"]}},
            "links": {P_M: "hide", P_L: "hide"},
            "beats": [
                {"say": "Picture a hand on the search itself, which covers later lines too. That is a predicate lock.",
                 "mark": ["sheet"],
                 "notes": [["top", "a predicate lock: a hand on the search", "sand"]]},
                {"say": "In MySQL, Mia's check finds nothing. Still, her hand covers the 09:00 and 14:00 lines, with the gap before each.",
                 "voice": "In My S Q L, Mia's check finds nothing. Still, her hand covers the lines at nine and two, with the gap before each.",
                 "mark": ["mia"], "set": {"sheet": {"lines": DUTY + ["held", "gap", "held"]}},
                 "move": [[M_S, "back", 0, "back"]],
                 "notes": [["left", "Mia's check: Empty set", "plain"]]},
                {"say": "Leo books 13:30 to 14:00, which overlaps nothing. After 5 seconds, he gets error 1205.",
                 "voice": "Leo books half past one to two, which overlaps nothing. After five seconds, he gets a lock wait timeout error.",
                 "mark": ["leo"], "add": ["glass"], "move": [[L_S, "write", 0]],
                 "notes": [["right", "error 1205: lock wait timeout", "danger"]]},
                {"say": "In the code, these are next-key locks. At Read Committed, they go, and the phantom comes back.",
                 "voice": "In the code, these are next-key locks. At read committed, they go, and the phantom comes back.",
                 "mark": ["sheet"], "remove": ["glass"],
                 "notes": [["top", "next-key lock: a line and its gap", "sand"]]},
                {"say": "PostgreSQL has no such hand. What does its Serializable level do?",
                 "voice": "Postgres has no such hand. What does its serializable level do?",
                 "mark": ["sheet"]},
            ],
        },
        {   # chapter 5, part 5: Serializable, and back to the first scene
            "part": 4,
            "title": "At Serializable nobody waits, and one line is torn up at commit",
            "chips": ["Check and insert at Serializable", "Leo's `COMMIT` fails with 40001",
                      "Retries and false alarms, or deadlocks"],
            "callout": ["next", "Rule", "Keep Serializable for sums across rows, and give it a retry loop."],
            "show": ["sheet", "pen", "mia", "leo"],
            "set": {"sheet": {"lines": DUTY + ["line", "free", "line"]}},
            "links": {P_M: "hide", P_L: "hide"},
            "beats": [
                {"say": "Back in PostgreSQL, Mia and Leo book at Serializable. Both count 0, and both write a line.",
                 "voice": "Back in Postgres, Mia and Leo book at serializable. Both count zero, and both write a line.",
                 "mark": ["mia", "leo"], "set": {"sheet": {"lines": DUTY + ["line", "clash", "clash", "line"]}},
                 "move": [[M_S, "write", 0], [L_S, "write", 200]],
                 "notes": [["top", "nobody waits for the pen", "plain"]]},
                {"say": "Mia commits first. Then the database tears up Leo's line with 40001.",
                 "voice": "Mia commits first. Then the database tears up Leo's line with a serialization error.",
                 "mark": ["sheet"], "set": {"sheet": {"lines": DUTY + ["line", "new", "torn", "line"]}},
                 "notes": [["right", "40001: Leo's line is torn up", "danger"]]},
                {"say": "Leo retries, counts 1, and does not book. Your code pays with that retry loop.",
                 "voice": "Leo retries, counts one, and does not book. Your code pays with that retry loop.",
                 "mark": ["leo"], "set": {"sheet": {"lines": DUTY + ["line", "new", "line"]}},
                 "notes": [["right", "the retry counts 1", "mint"]]},
                {"say": "In MySQL, the two hands wait for each other, until error 1213 ends the deadlock.",
                 "voice": "In My S Q L, the two hands wait for each other, until a deadlock error ends the deadlock.",
                 "mark": ["mia", "leo"],
                 "notes": [["top", "MySQL: waits, then error 1213", "danger"]]},
                {"say": "The next day, room 4 has one booking at noon. In your code, which check looks for a missing row?",
                 "voice": "The next day, room four has one booking at noon. In your code, which check looks for a missing row?",
                 "mark": ["sheet"],
                 "notes": [["top", "which check looks for a missing row?", "mint"]]},
            ],
        },
    ],
}
