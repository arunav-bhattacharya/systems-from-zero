"""The stage of lesson repl-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/repl02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee shop notebook of the lesson on one leader, copied at two branches. Anna, the head clerk, must
   tell each branch about each change: today, add 30 to each fee of merchant m1.
2. The people: Anna, the head clerk; Ben, at a branch with the same kind of notebook; Nina, at a branch with a newer
   kind of notebook.
3. The stake: Ben's copy says fee 60 where the head shop says 30, and his times and refs differ. Nobody gets an error.
4. The search: one instruction slip, from near: Ben runs it later, with his own clock and dice, and a reconnect
   delivers it two times.
5. The first fix that fails: Anna pins her own time and dice into the slip. The fee still says 60. MySQL logs rows by
   default, and only notes the unsafe statements that nobody reads.
6. The turn: send the result, not the instruction: a photocopy of the page (the WAL) for an exact copy of the same
   kind of notebook, or a row line ("refund 9 now has 350") that is safe two times. A trigger log costs 2.6 times.
7. The return: the next fee change, Ben and Nina match the head shop. In your code: which log do you ship?

The picture is the analogy of the lesson (brief/retrofit/repl-02.md and the key "analogy"): the café notebook copied at
two branches; the head clerk sends the instruction or the result; a photocopy of her page is the WAL. Each number of
the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's notebook and Anna are on the centre line at the
back. The two branch desks are a mirror pair with links along u = -4 and v = 4, and a paper tally stands behind each
desk. The photocopier (link to Ben along v = -7) and Anna's log sheet (link to Nina along u = 7) are a mirror pair in
front.
"""

A_B, A_N = "ab", "an"   # Anna to Ben, Anna to Nina

BASE = ["book", "anna", "ben", "nina", "tb", "tn"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. Anna, the head clerk, stands at the back in front of the open notebook. Two "
           "branch desks face her as a mirror pair, Ben on the left and Nina on the right, each with a paper tally "
           "behind it. A photocopier stands in front of Ben's desk, and a log sheet stands in front of Nina's desk.",
    "legend": [["an instruction: the SQL text", "msg"], ["a photocopy of a page", "heavy"],
               ["a result: one row", "write"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 98]},
        "right": {"wide": [218, -72], "phone": [0, 129]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-7, 7], "phone": [-10, 10], "name": "Anna's notebook", "tag": "over",
                 "opts": {"rows": 5, "fresh": False}},
        "anna": {"kind": "Person", "at": [-4, 4], "phone": [-7, 7], "name": "Anna, head clerk",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "ben": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-7, -2], "name": "Ben",
                "opts": {"sign": "branch", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "nina": {"kind": "ServiceDesk", "at": [7, 4], "phone": [2, 7], "name": "Nina",
                 "opts": {"sign": "branch", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "tb": {"kind": "Tally", "at": [-6, -11], "phone": None, "name": "fee, id 1", "opts": {"total": "0", "marks": 2}},
        "tn": {"kind": "Tally", "at": [11, 6], "phone": None, "name": "refund 9", "opts": {"total": "300", "marks": 3}},
        "copier": {"kind": "CopyMachine", "at": [1, -5], "phone": [-3, -2], "name": "Photocopier",
                   "opts": {"sheets": 0}},
        "sheet": {"kind": "LineSheet", "at": [5, -1], "phone": [2, 3], "name": "Log sheet",
                  "opts": {"title": "log", "lines": ["free", "free", "free"]}},
    },
    "links": {
        A_B: ["anna", "ben", {"heads": "end"}],
        A_N: ["anna", "nina", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the statement log runs the SQL again
            "part": 0,
            "title": "The slip runs twice, and the fee is 60",
            "chips": ["`UPDATE payments SET fee = fee + 30`", "Ben runs it 350 ms later, with his clock",
                      "Sent two times: the fee is 60, not 30"],
            "show": BASE,
            "links": {A_N: "hide"},
            "beats": [
                {"say": "Anna sends Ben the instruction itself: add 30 to each fee of merchant `m1`.",
                 "voice": "Anna sends Ben the instruction itself: add thirty to each fee of merchant M one.",
                 "mark": ["anna"], "move": [[A_B, "msg", 0]],
                 "notes": [["top", "the slip: fee = fee + 30", "sand"]]},
                {"say": "Ben runs each slip 350 ms later, with his own clock and dice. His time and his random ref differ.",
                 "voice": "Ben runs each slip three hundred fifty milliseconds later, with his own clock and dice. His time and his random ref differ.",
                 "mark": ["ben"], "set": {"tb": {"total": "30", "marks": 3}},
                 "notes": [["left", "created_at 1000360, not 1000010", "danger"]]},
                {"say": "After a reconnect, the log end arrives again. Ben adds 30 again, and his fee says 60.",
                 "voice": "After a reconnect, the log end arrives again. Ben adds thirty again, and his fee says sixty.",
                 "mark": ["ben"], "set": {"tb": {"total": "60", "marks": 6}}, "move": [[A_B, "msg", 0]],
                 "notes": [["left", "fee 60, not 30", "danger"]]},
                {"say": "Anna then writes her own time and dice into the slip. The fee still says 60.",
                 "voice": "Anna then writes her own time and dice into the slip. The fee still says sixty.",
                 "mark": ["anna"], "move": [[A_B, "msg", 0]],
                 "notes": [["left", "pinned: ref and time match, fee 60", "plain"]]},
                {"say": "In the code, this is a statement log. What does MySQL send?",
                 "voice": "In the code, this is a statement log. What does My S Q L send?",
                 "mark": ["book"],
                 "notes": [["top", "a statement log runs the SQL again", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: MySQL logs rows by default, and notes the unsafe statements
            "part": 1,
            "title": "MySQL logs rows unless you ask",
            "chips": ["`binlog_format` is `ROW` by default", "LIMIT and `SYSDATE` get note 1592",
                      "A note is not an error"],
            "show": BASE,
            "set": {"tb": {"total": "30", "marks": 3}},
            "links": {A_N: "hide"},
            "beats": [
                {"say": "MySQL keeps its own log for replicas, the binary log. By default it logs rows: three new rows became one event.",
                 "voice": "My S Q L keeps its own log for replicas, the binary log. By default it logs rows: three new rows became one event.",
                 "mark": ["book"], "move": [[A_B, "write", 0]],
                 "notes": [["top", "@@binlog_format: ROW, one Write_rows", "plain"]]},
                {"say": "Ask for statements, and MySQL warns that the setting is deprecated.",
                 "voice": "Ask for statements, and My S Q L warns that the setting is deprecated.",
                 "mark": ["anna"],
                 "notes": [["top", "warning 1287: deprecated", "danger"]]},
                {"say": "A DELETE with LIMIT 1 then goes in as text, flagged as unsafe.",
                 "voice": "A delete with limit one then goes in as text, flagged as unsafe.",
                 "mark": ["ben"], "move": [[A_B, "msg", 0]],
                 "notes": [["left", "note 1592: unsafe statement", "danger"]]},
                {"say": "Before an INSERT, the log holds `INSERT_ID=4`. The server pins its own id for Ben.",
                 "voice": "Before an insert, the log holds insert I D equals four. The server pins its own id for Ben.",
                 "mark": ["book"], "move": [[A_B, "msg", 0]],
                 "notes": [["left", "Intvar INSERT_ID=4", "mint"]]},
                {"say": "Nobody reads a note in a session. Can Anna send a thing that Ben cannot get wrong?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 3, part 3: the WAL ships the bytes of the pages
            "part": 2,
            "title": "A photocopy fits only the same notebook",
            "chips": ["Physical replication ships the WAL", "4 records: row, index key, lock, commit",
                      "A 17 standby cannot follow an 18 primary"],
            "show": BASE + ["copier"],
            "set": {"tb": {"total": "30", "marks": 3}},
            "links": {A_N: "hide"},
            "beats": [
                {"say": "Anna can photocopy her page and send the copy. In PostgreSQL, that page is the WAL.",
                 "voice": "Anna can photocopy her page and send the copy. In Postgres, that page is the W A L.",
                 "mark": ["copier"], "set": {"copier": {"sheets": 1}}, "move": [[A_B, "heavy", 0]],
                 "notes": [["top", "the WAL: which bytes changed on which page", "sand"]]},
                {"say": "One refund wrote four records: the row, the index key, a lock on payment 3, and the commit.",
                 "voice": "One refund wrote four records: the row, the index key, a lock on payment three, and the commit.",
                 "mark": ["copier"], "set": {"copier": {"sheets": 3}},
                 "notes": [["left", "Heap, Btree, Heap LOCK, COMMIT", "plain"]]},
                {"say": "Ben writes the same bytes into the same pages. Nothing is left to compute, so nothing can drift.",
                 "mark": ["ben"], "move": [[A_B, "heavy", 0]],
                 "notes": [["left", "the same bytes in the same pages", "mint"]]},
                {"say": "But Nina keeps a newer kind of notebook. A PostgreSQL 17 standby cannot follow an 18 primary.",
                 "voice": "But Nina keeps a newer kind of notebook. A Postgres seventeen standby cannot follow an eighteen primary.",
                 "mark": ["nina"],
                 "notes": [["right", "17 cannot follow 18", "danger"]]},
                {"say": "The copy also holds each index and cleanup page. How does Nina get only the results?",
                 "mark": ["nina"],
                 "notes": [["top", "no single table, no other reader", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: a row log ships results
            "part": 3,
            "title": "A result line is safe to apply twice",
            "chips": ["Logical decoding with `test_decoding`", "`amount_minor` 350: the `+ 50` is gone",
                      "80,000 rows make 80,000 entries"],
            "callout": ["insight", "Rule", "Ship the result, not the instruction."],
            "show": BASE,
            "set": {"tb": {"total": "30", "marks": 3}, "tn": {"total": "300", "marks": 3}},
            "links": {A_B: "hide"},
            "beats": [
                {"say": "So Anna sends Nina the result: refund 9 now has amount 350. The plus 50 is gone.",
                 "voice": "So Anna sends Nina the result: refund nine now has amount three hundred fifty. The plus fifty is gone.",
                 "mark": ["nina"], "set": {"tn": {"total": "350", "marks": 4}}, "move": [[A_N, "write", 0]],
                 "notes": [["right", "UPDATE: amount_minor 350", "sand"]]},
                {"say": "The line arrives two times. Nina still has 350: the line is idempotent.",
                 "voice": "The line arrives two times. Nina still has three hundred fifty: the line is idempotent.",
                 "mark": ["nina"], "move": [[A_N, "write", 0], [A_N, "write", 700]],
                 "notes": [["right", "two times: still 350", "mint"]]},
                {"say": "The line names no page, so Nina can run a newer version. In the code, this is a logical log.",
                 "mark": ["book"],
                 "notes": [["top", "a newer version, or some tables only", "mint"]]},
                {"say": "But one UPDATE of 80,000 rows is 80,000 lines. The schema and the sequences do not travel.",
                 "voice": "But one update of eighty thousand rows is eighty thousand lines. The schema and the sequences do not travel.",
                 "mark": ["nina"],
                 "notes": [["top", "DDL and sequences: not replicated", "danger"]]},
                {"say": "And what if Anna wants a shape that no log of the database gives?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 5, part 5: a log built with a trigger; back to the first scene
            "part": 4,
            "title": "Anna's own log sheet costs 2.6 times",
            "chips": ["A trigger with `to_jsonb(NEW)`", "176 to 182 ms, not 67 to 69 ms",
                      "A new table or TRUNCATE is missed"],
            "show": BASE + ["sheet"],
            "set": {"tb": {"total": "30", "marks": 3}, "tn": {"total": "350", "marks": 4}},
            "links": {A_B: "hide"},
            "beats": [
                {"say": "Anna keeps her own log sheet. A trigger writes a second row for each change, in the same transaction.",
                 "mark": ["sheet"], "set": {"sheet": {"lines": ["new", "new", "new"]}},
                 "notes": [["right", "INSERT, UPDATE, DELETE of refund 10", "plain"]]},
                {"say": "A separate program reads the sheet in order and sends each change to Nina.",
                 "mark": ["sheet"], "move": [[A_N, "write", 0], [A_N, "write", 500], [A_N, "write", 1000]]},
                {"say": "With the trigger, 20,000 inserts took 176 to 182 ms. With none, they took 67 to 69 ms.",
                 "voice": "With the trigger, twenty thousand inserts took one hundred seventy-six to one hundred eighty-two milliseconds. With none, they took sixty-seven to sixty-nine.",
                 "mark": ["anna"],
                 "notes": [["top", "about 2.6 times as long", "danger"]]},
                {"say": "A new table has no trigger, and TRUNCATE fires no row trigger.",
                 "voice": "A new table has no trigger, and truncate fires no row trigger.",
                 "mark": ["sheet"],
                 "notes": [["right", "missed: new tables, column changes", "danger"]]},
                {"say": "At the next fee change, Ben and Nina match the head shop. Which log does your code ship?",
                 "mark": ["ben", "nina"], "links": {A_B: "solid"}, "move": [[A_B, "write", 0], [A_N, "write", 0]],
                 "notes": [["top", "the same rows at each branch", "mint"]]},
            ],
        },
    ],
}
