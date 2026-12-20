"""The stage of lesson stream-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/stream03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the wallet desk of your coffee shop. The account `acct-17` of Mira has a notebook, and a sticky note by
   the till shows its balance, 20.00.
2. The people: Mira, the customer who calls the help line; Anna and Ben, the two cashiers who write in the notebook
   (the two command handlers).
3. The stake: Mira asks why her balance is 20.00, and the note cannot say. Then she taps send two times, and two
   withdrawals of 80.00 take the account to -60.00.
4. The search: the lines of the notebook, from near: six lines explain the 20.00.
5. The first fix: each cashier writes on the next free line. It fails: both decide on one old balance.
6. The turn: a cashier writes on line 3 only if line 3 is still empty (the expected version). The note is a
   projection that the owner adds up again from the notebook, a photo of the totals keeps it fast, and an old line is
   read through an upcaster. The limit: a rule across accounts has no line to check, and a notebook cannot forget.
7. The return: Mira calls again, and the help line reads her six lines. In your code: does each append pass an
   expected version?

The picture is the analogy of the lesson (brief/retrofit/stream-03.md): the notebook of found-01 and stream-01 for an
append-only log, the sticky note with the balance by the till as the projection (the note of found-01), a cashier who
writes on a line only if it is still empty for the expected version, and a photo of the totals for the snapshot.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook of the account is at the back on the centre
line, with Anna and Ben behind it as a mirror pair (links along v = 6 and u = -6). The sticky note (right, along
v = 6) and the photo of the totals (left, along u = -6) are a mirror pair. Mira stands at the front on the centre line
and reads the note along u = 6.
"""

AN, BN, NB, PB, NM = "an", "bn", "nb", "pb", "nm"

ALL = ["book", "anna", "ben", "note", "photo", "mira"]
SIX = ["open", "+100", "-30", "-45", "+45", "-50"]


def page(lines, **kw):
    return dict(lines=lines, **kw)


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. The notebook of account acct-17 stands at the back, with the cashiers Anna and Ben "
           "behind it. A sticky note with the balance stands on the right, and a framed photo of the totals on the "
           "left. Mira, the customer, stands at the front and reads the note.",
    "legend": [["a line that a cashier writes", "write"], ["the notebook added up", "req"],
               ["the notebook added up from line 1", "heavy"], ["a write that is refused", "kill"],
               ["a line that a reader cannot read", "poison"]],
    "view": {"wide": [-350, -214, 700, 440], "phone": [-170, -240, 340, 540]},
    "slots": {
        "top": {"wide": [0, -196], "phone": [0, -222]},
        "left": {"wide": [-226, 170], "phone": [0, 250]},
        "right": {"wide": [226, 170], "phone": [0, 278]},
    },
    "things": {
        "book": {"kind": "ReadPage", "at": [-6, 6], "phone": [-4, 4], "name": "Notebook of acct-17", "tag": "over",
                 "opts": {"lines": SIX, "from": 1, "title": "acct-17"}},
        "anna": {"kind": "Visitor", "at": [-12, 6], "phone": [-12, 4], "name": "Anna", "tag": "over",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "Visitor", "at": [-6, 12], "phone": [-4, 12], "name": "Ben", "tag": "over",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "note": {"kind": "StickyNote", "at": [6, 6], "phone": [4, 4], "name": "Balance note",
                 "opts": {"total": "20.00"}},
        "photo": {"kind": "Photo", "at": [-6, -6], "phone": [-4, -4], "name": "Photo of totals"},
        "mira": {"kind": "Person", "at": [6, -6], "phone": [8, -8], "name": "Mira",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "phone", "skin": "medium",
                          "hair": "#2b211c"}},
    },
    "links": {
        AN: ["anna", "book", {"heads": "end"}],
        BN: ["ben", "book", {"heads": "end"}],
        NB: ["book", "note", {"heads": "end"}],
        PB: ["book", "photo", {"heads": "end"}],
        NM: ["note", "mira", {"heads": "end", "prefer": "V"}],
    },
    "steps": [
        {   # chapter 1, part 1: a balance cannot say why
            "part": 0,
            "title": "The note says 20.00, and not why",
            "chips": ["`LedgerDemo`: a fold over six events", "0.00, 100.00, 70.00, 25.00, 70.00, 20.00",
                      "A row keeps only its last value"],
            "show": ALL,
            "set": {"book": page([])},
            "beats": [
                {"say": "Mira calls the help line of your coffee shop. Her note says 20.00, and she asks why.",
                 "voice": "Mira calls the help line of your coffee shop. Her note says twenty, and she asks why.",
                 "mark": ["mira"], "move": [[NM, "req", 0]],
                 "notes": [["top", "accounts: balance = 20.00, and nothing else", "plain"]]},
                {"say": "The note keeps only the last number. Each change wrote over the one before.",
                 "mark": ["note"],
                 "notes": [["right", "the row cannot say why", "danger"]]},
                {"say": "So the shop keeps a notebook too. Each change goes on a new line, and nobody rubs one out.",
                 "mark": ["book"], "set": {"book": page(SIX)},
                 "move": [[AN, "write", 0], [BN, "write", 700]]},
                {"say": "Add up the lines in order: 100.00, 70.00, 25.00, 70.00, 20.00. Line 5 refunds `pay-982`.",
                 "voice": "Add up the lines in order: one hundred, seventy, twenty-five, seventy, twenty. Line five refunds payment nine hundred eighty-two.",
                 "mark": ["book"], "set": {"book": page(SIX, finger=4)},
                 "move": [[NB, "req", 0]],
                 "notes": [["top", "v5: the refund of pay-982", "sand"]]},
                {"say": "In the code, that is event sourcing, and the note is a projection. Then Mira taps send two times.",
                 "mark": ["note"], "set": {"book": page(SIX)},
                 "notes": [["right", "the note is a projection", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: aggregates decide with an expected version
            "part": 1,
            "title": "Line 3 must still be empty",
            "chips": ["Append with an expected version", "No check: -60.00; with the check: 20.00",
                      "Two handlers decide on one old state"],
            "callout": ["insight", "Rule", "Append only if the stream is still at the version that you loaded."],
            "show": ALL,
            "set": {"book": page(["open", "+100"]), "note": {"total": "100"}},
            "beats": [
                {"say": "Anna and Ben each take one tap. Each one reads two lines and a balance of 100.00.",
                 "voice": "Anna and Ben each take one tap. Each one reads two lines and a balance of one hundred.",
                 "mark": ["anna", "ben"]},
                {"say": "Each one writes a withdrawal of 80.00 on the next free line. The account ends at -60.00.",
                 "voice": "Each one writes a withdrawal of eighty on the next free line. The account ends at minus sixty.",
                 "mark": ["book"], "set": {"book": page(["open", "+100", {"t": "-80", "k": "red"}, {"t": "-80", "k": "red"}])},
                 "move": [[AN, "write", 0], [BN, "write", 300]],
                 "notes": [["top", "4 events, balance -60.00", "danger"]]},
                {"say": "Now a cashier writes on line 3 only if it is still empty. In the code, that is the expected version.",
                 "voice": "Now a cashier writes on line three only if it is still empty. In the code, that is the expected version.",
                 "mark": ["book"], "set": {"book": page(["open", "+100", {"t": "-80", "k": "new"}])},
                 "move": [[AN, "write", 0]],
                 "notes": [["top", "append only if the stream is at v2", "mint"]]},
                {"say": "Ben finds line 3 taken. He reads it, sees 20.00, and refuses: insufficient funds.",
                 "voice": "Ben finds line three taken. He reads it, sees twenty, and refuses: insufficient funds.",
                 "mark": ["ben"], "set": {"book": page(["open", "+100", "-80"]), "note": {"total": "20.00"}},
                 "move": [[BN, "kill", 0]],
                 "notes": [["top", "expected version 2, stream is at 3", "plain"]]},
                {"say": "The note follows the notebook a little late. Can you write a wrong note again?",
                 "mark": ["note"], "set": {"book": page(["open", "+100", "-80"]), "note": {"total": "20.00"}},
                 "move": [[NB, "req", 0]],
                 "notes": [["right", "a read model lags the log", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: replay rebuilds; snapshots keep it fast
            "part": 2,
            "title": "Spill the note, add up the notebook",
            "chips": ["Rebuild a projection from position 0", "200,000 events: 5.3 to 5.9 ms",
                      "Compaction keeps only the last event"],
            "show": ALL,
            "beats": [
                {"say": "Coffee spills on the note. The owner adds up the notebook again from line 1.",
                 "voice": "Coffee spills on the note. The owner adds up the notebook again from line one.",
                 "mark": ["note"], "set": {"note": {"total": "20.00", "fresh": True}},
                 "move": [[NB, "heavy", 0]],
                 "notes": [["right", "rebuild the read model from 0", "mint"]]},
                {"say": "This works only if the same lines always give the same note.",
                 "mark": ["book"],
                 "notes": [["top", "no side effects in a projection", "danger"]]},
                {"say": "On the test Mac, 200,000 lines took 5.3 to 5.9 ms.",
                 "voice": "On the test Mac, two hundred thousand lines took five point three to five point nine milliseconds.",
                 "mark": ["book"], "move": [[NB, "heavy", 0]]},
                {"say": "A photo of the totals at line 199,900 helps. The owner adds up only the lines after it.",
                 "voice": "A photo of the totals at line one hundred ninety-nine thousand nine hundred helps. The owner adds up only the lines after it.",
                 "mark": ["photo"], "move": [[PB, "req", 0]],
                 "notes": [["left", "snapshot + 100 events: 0.020 ms", "mint"]]},
                {"say": "In the code, never compact an event topic: it keeps one event for each account. Can next year's code read these lines?",
                 "mark": ["book"],
                 "notes": [["top", "compaction keeps -50.00 only", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: events outlive the code
            "part": 3,
            "title": "An old line stays as it is",
            "chips": ["An upcaster turns schema 1 into schema 2", "`[8000, 1250]` from both events",
                      "A new meaning for an old event type"],
            "show": ALL,
            "set": {"book": page(["80.00", "1250"])},
            "beats": [
                {"say": "Last year, a withdrawal said 80.00, in euros as text. Now the code wants cents.",
                 "voice": "Last year, a withdrawal said eighty, in euros as text. Now the code wants cents.",
                 "mark": ["book"],
                 "notes": [["top", "schema 1: amount = \"80.00\"", "plain"]]},
                {"say": "A strict reader of the new shape fails on the old line: `no field amountMinor`.",
                 "voice": "A strict reader of the new shape fails on the old line: no field amount minor.",
                 "mark": ["note"], "set": {"note": {"total": "?", "bad": True}},
                 "move": [[NB, "poison", 0]],
                 "notes": [["right", "strict reader: no field amountMinor", "danger"]]},
                {"say": "So an upcaster reads each old line into the new shape. Both lines give cents: 8000 and 1250.",
                 "voice": "So an upcaster reads each old line into the new shape. Both lines give cents: eight thousand and one thousand two hundred fifty.",
                 "mark": ["note"], "set": {"note": {"total": "20.00", "fresh": True}},
                 "move": [[NB, "req", 0]],
                 "notes": [["right", "upcast, then strict: [8000, 1250]", "mint"]]},
                {"say": "The old line never changes. In the code, the stored event stays at schema 1.",
                 "voice": "The old line never changes. In the code, the stored event stays at schema one.",
                 "mark": ["book"],
                 "notes": [["top", "stored event 1: still schema 1", "sand"]]},
                {"say": "Never give an old event type a new meaning: no error shows it. Where do you keep the notebook?",
                 "mark": ["book"]},
            ],
        },
        {   # chapter 5, part 5: event stores, and where it hurts; back to the first scene
            "part": 4,
            "title": "A unique key keeps line 3 for one",
            "chips": ["`UNIQUE (stream_id, version)`", "The second INSERT of version 3 fails",
                      "A rule across accounts has no version"],
            "show": ALL,
            "set": {"book": page(["open", "+100"])},
            "beats": [
                {"say": "In PostgreSQL, a unique key on the stream and the version is the rule of line 3.",
                 "voice": "In Postgres, a unique key on the stream and the version is the rule of line three.",
                 "mark": ["book"],
                 "notes": [["top", "UNIQUE (stream_id, version)", "sand"]]},
                {"say": "Anna and Ben both insert version 3. The second INSERT fails: `duplicate key value violates unique constraint`.",
                 "voice": "Anna and Ben both insert version three. The second insert fails with a unique violation error.",
                 "mark": ["ben"], "set": {"book": page(["open", "+100", "-80"])},
                 "move": [[AN, "write", 0], [BN, "kill", 400]],
                 "notes": [["top", "the second INSERT of version 3 fails", "mint"]]},
                {"say": "A Kafka send takes no expected version, so keep the notebook in a store with the rule.",
                 "mark": ["book"], "set": {"book": page(["open", "+100", "-80"])},
                 "notes": [["right", "publish with the outbox or CDC", "plain"]]},
                {"say": "A rule across many accounts has no line to check. Most of a shop needs no notebook at all.",
                 "mark": ["book"], "set": {"book": page(SIX)},
                 "notes": [["top", "a saga or DCB for a rule across streams", "danger"]]},
                {"say": "Mira calls again, and the help line reads her six lines. Does each append in your code pass an expected version?",
                 "mark": ["mira"], "set": {"book": page(SIX)},
                 "move": [[NB, "req", 0], [NM, "req", 600]],
                 "notes": [["top", "does your append pass a version?", "mint"]]},
            ],
        },
    ],
}
