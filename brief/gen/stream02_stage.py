"""The stage of lesson stream-02: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/stream02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop again, with the notebook of payments. Nina, the copy clerk of the lesson on dual writes,
   now comes from an agency (Kafka Connect), and she puts each line on a catering form in the topic.
2. The people: Nina (the Debezium connector), Mia (the payment team, who changes the table and writes the payments)
   and Leo (the ledger team, one of six teams that read the forms).
3. The stake: six teams now read your columns. Mia renames the amount box, and Leo books 0.00 with no error.
4. The search: one form, from near: five bytes in front name its blank, and the reader matches the boxes by name.
5. The first fix: the desk refuses blank v3, so Mia wants to switch the check off (mode NONE). It fails: the failure
   only moves to Leo, later.
6. The turn: pick the mode by who upgrades first (FORWARD or FULL for a CDC topic), and make the change compatible.
   For Mia's own events, a carbon-copy sheet: the payment and the outbox row in one transaction. The limit: after a
   crash Nina sends the last minute again, so Leo drops repeat ids.
7. The return: the next week Mia changes the form again, the desk checks it, and Leo books each payment. In your code:
   which send follows a save, and which mode guards your CDC topic?

The picture is the analogy of the lesson (brief/retrofit/stream-02.md): the clerk with a bookmark of stream-01 for
CDC, Connect as an agency of such clerks, the catering form with numbered boxes and the blank on the wall of enc-02
for the schema (the same blank card, the same registry desk and the same cook Leo), and a carbon-copy sheet for the
outbox. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook is at the back on the centre line, and the
topic tray at the front on the centre line. Nina's copy runs from the notebook to her desk along v = 8, past the
registry desk and on to the topic along u = 8, and Leo reads the topic along v = -8. Leo's blank stands between the
notebook and Leo, opposite the registry desk. Mia (behind, left) writes the notebook along v = 8; the carbon pad
(behind, right) is her mirror, with a link to the notebook along u = -8.
"""

MB, NN, ND, DT, TL, MP, PB = "mb", "nn", "nd", "dt", "tl", "mp", "pb"

ALL = ["book", "mia", "nina", "desk", "tray", "leo", "blank"]
BLANK1 = ["1 id", "2 account", "3 amount"]
BLANK2 = ["2 account", "3 amount", "+ currency"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. The notebook of payments stands at the back, with Mia behind it. Nina, the clerk "
           "from the agency, sits at a desk on the right. Her forms pass the registry desk and go into the topic tray at "
           "the front. Leo, the ledger cook, reads the forms on the left, next to his blank form on a stand. A carbon "
           "pad stands behind the notebook.",
    "legend": [["a write by Mia", "write"], ["a line that Nina reads", "req"], ["a form in the topic", "msg"],
               ["a form that is refused", "kill"]],
    "view": {"wide": [-350, -262, 700, 470], "phone": [-170, -330, 340, 530]},
    "slots": {
        "top": {"wide": [0, -244], "phone": [0, -312]},
        "left": {"wide": [-236, 180], "phone": [0, 150]},
        "right": {"wide": [236, 180], "phone": [0, 178]},
    },
    "things": {
        "book": {"kind": "ReadPage", "at": [-8, 8], "phone": [-12, 12], "name": "Notebook", "tag": "over",
                 "opts": {"lines": ["pay-981"], "title": "payment", "mark": 1}},
        "mia": {"kind": "Visitor", "at": [-14, 8], "phone": [-18, 12], "name": "Mia", "tag": "over",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#6b4a2e", "bun": True}},
        "pad": {"kind": "CarbonPad", "at": [-8, 14], "phone": [-12, 18], "name": "Carbon pad", "tag": "over",
                "opts": {"sale": "pay-1", "note": "event"}},
        "nina": {"kind": "ServiceDesk", "at": [8, 8], "phone": [-4, 12], "name": "Nina, agency",
                 "opts": {"sign": "connect", "skin": "medium", "hair": "#2b211c", "bun": True, "shirt": "green"}},
        "desk": {"kind": "StampDesk", "at": [8, 0], "phone": [-4, 4], "name": "Registry desk",
                 "opts": {"skin": "light", "hair": "#a0703c"}},
        "tray": {"kind": "LetterTray", "at": [8, -8], "phone": [4, 4], "name": "Topic", "opts": {"letters": 0}},
        "leo": {"kind": "Cook", "at": [-8, -8], "phone": [4, -4], "name": "Leo, ledger",
                "opts": {"station": "board", "state": "work", "skin": "deep", "hair": "#1f1a17"}},
        "blank": {"kind": "NoteCard", "at": [-8, 0], "phone": [-2, -6], "name": "Leo's blank", "tag": "over",
                  "opts": {"title": "blank v1", "rows": BLANK1}},
    },
    "links": {
        MB: ["mia", "book", {"heads": "end"}],
        NN: ["book", "nina", {"heads": "end"}],
        ND: ["nina", "desk", {"heads": "end", "prefer": "V"}],
        DT: ["desk", "tray", {"heads": "end", "prefer": "U"}],
        TL: ["tray", "leo", {"heads": "end"}],
        MP: ["mia", "pad", {"heads": "end", "prefer": "U"}],
        PB: ["pad", "book", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: Connect runs the follower
            "part": 0,
            "title": "One request hires a clerk for a table",
            "chips": ["A Debezium connector in Kafka Connect", "`op` `c`, then `op` `u` with `\"before\":null`",
                      "The bookmark is saved each 60 seconds"],
            "show": ALL,
            "beats": [
                {"say": "Back in your coffee shop, Nina still copies the notebook. Now an agency sends her: Kafka Connect.",
                 "mark": ["nina"],
                 "notes": [["top", "the agency is Kafka Connect", "sand"]]},
                {"say": "You hire her with one JSON request. In the code, she is the Debezium connector.",
                 "voice": "You hire her with one J S O N request. In the code, she is the Debezium connector.",
                 "mark": ["nina"],
                 "notes": [["right", "one POST: HTTP 201", "plain"]]},
                {"say": "Mia inserts `pay-981`, then captures it. Nina puts two forms in the topic: `op` `c`, then `op` `u`.",
                 "voice": "Mia inserts payment nine hundred eighty-one, then captures it. Nina puts two forms in the topic: a create, then an update.",
                 "mark": ["tray"], "set": {"book": {"lines": ["pay-981", "pay-981"], "mark": 2}, "tray": {"letters": 2}},
                 "move": [[MB, "write", 0], [NN, "req", 600], [ND, "msg", 1200], [DT, "msg", 1700]],
                 "notes": [["right", "txId 769: op c; txId 770: op u", "plain"]]},
                {"say": "By default, the update form has an empty before box.",
                 "mark": ["tray"], "set": {"book": {"lines": ["pay-981", "pay-981"], "mark": 2}, "tray": {"letters": 2}},
                 "notes": [["right", "\"before\": null by default", "plain"]]},
                {"say": "Six teams now read these forms, Leo among them. One rename, and Leo books 0.00 with no error.",
                 "voice": "Six teams now read these forms, Leo among them. One rename, and Leo books zero with no error.",
                 "mark": ["leo"], "set": {"book": {"lines": ["pay-981", "pay-981"], "mark": 2}, "tray": {"letters": 2}},
                 "move": [[TL, "msg", 0]],
                 "notes": [["left", "six teams read your columns", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: a schema and a registry
            "part": 1,
            "title": "Five bytes name the blank of each form",
            "chips": ["Avro with a 5-byte registry prefix", "Reader v2 fills `currency` with `EUR`",
                      "A new field with no default fails"],
            "show": ALL,
            "set": {"tray": {"letters": 2}},
            "beats": [
                {"say": "Mia renames `amount` to `amount_minor`. Leo finds no amount box, and books 0.00.",
                 "voice": "Mia renames amount to amount minor. Leo finds no amount box, and books zero.",
                 "mark": ["leo"], "move": [[TL, "msg", 0]],
                 "notes": [["left", "the ledger books 0.00, and no error", "danger"]]},
                {"say": "So each form now names its blank: byte 0, the blank number in 4 bytes, then the answers.",
                 "voice": "So each form now names its blank: byte zero, the blank number in four bytes, then the answers.",
                 "mark": ["desk"], "move": [[ND, "msg", 0], [DT, "msg", 600]],
                 "notes": [["right", "byte 0, schema id, Avro bytes", "plain"]]},
                {"say": "In the code, the blank is the schema, and the front desk is the schema registry.",
                 "mark": ["desk"],
                 "notes": [["right", "the desk is the schema registry", "sand"]]},
                {"say": "Leo's blank v2 adds `currency`, with the default `EUR`. It reads the old 16-byte form.",
                 "voice": "Leo's blank version two adds currency, with the default euro. It reads the old sixteen-byte form.",
                 "mark": ["blank"], "set": {"blank": {"title": "blank v2", "rows": BLANK2, "mark": "ok"}},
                 "move": [[TL, "msg", 0]],
                 "notes": [["left", "reader v2: \"currency\": \"EUR\"", "mint"]]},
                {"say": "Blank v3 adds `merchantId` with no default, and it fails. Who must get a new blank first?",
                 "voice": "Blank version three adds merchant I D with no default, and it fails. Who must get a new blank first?",
                 "mark": ["blank"], "set": {"blank": {"title": "blank v3", "rows": BLANK2[:2] + ["merchantId"], "mark": "bad"}},
                 "notes": [["left", "missing required field merchantId", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: who upgrades first picks the mode
            "part": 2,
            "title": "The desk refuses v3 with HTTP 409",
            "chips": ["BACKWARD: consumers upgrade first", "v3 with no default: HTTP 409",
                      "Mode NONE moves the failure to a reader"],
            "callout": ["insight", "Rule", "Pick the mode by who upgrades first."],
            "show": ALL,
            "set": {"tray": {"letters": 2}, "blank": {"title": "blank v2", "rows": BLANK2}},
            "beats": [
                {"say": "The front desk checks each new blank against the latest one. The mode says in which direction.",
                 "mark": ["desk"],
                 "notes": [["right", "default mode: BACKWARD", "plain"]]},
                {"say": "Nina brings blank v3. The desk refuses it: HTTP 409, error 40901.",
                 "voice": "Nina brings blank version three. The desk refuses it with a conflict error.",
                 "mark": ["desk"], "move": [[ND, "kill", 0]],
                 "notes": [["right", "v3 refused: HTTP 409", "danger"]]},
                {"say": "Mia wants to switch the check off with mode NONE. The blank goes in, and Leo fails later.",
                 "voice": "Mia wants to switch the check off with mode none. The blank goes in, and Leo fails later.",
                 "mark": ["leo"], "set": {"blank": {"title": "blank v2", "rows": BLANK2, "mark": "bad"}},
                 "move": [[DT, "msg", 0], [TL, "msg", 600]],
                 "notes": [["left", "NONE only moves the failure", "danger"]]},
                {"say": "A table changes first, so old readers read new forms. A CDC topic needs FORWARD or FULL.",
                 "voice": "A table changes first, so old readers read new forms. A C D C topic needs forward or full.",
                 "mark": ["desk"],
                 "notes": [["right", "CDC topic: FORWARD or FULL", "mint"]]},
                {"say": "In the code, set `auto.register.schemas=false`, and register from CI. And the events that Mia writes herself?",
                 "voice": "In the code, set auto register schemas to false, and register from C I. And the events that Mia writes herself?",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 4, part 4: the outbox; back to the first scene
            "part": 3,
            "title": "One stroke writes the sale and the note",
            "chips": ["`payment` and `outbox` in one transaction", "Topic `outbox.event.payment`, key `acct-17`",
                      "Each event can come two times"],
            "show": ALL + ["pad"],
            "set": {"tray": {"letters": 1}, "blank": {"title": "blank v2", "rows": BLANK2}},
            "beats": [
                {"say": "Mia authorizes `pay-1`. A send after the insert loses the event in a crash.",
                 "voice": "Mia authorizes payment one. A send after the insert loses the event in a crash.",
                 "mark": ["mia"], "set": {"pad": {"torn": True}},
                 "notes": [["top", "producer.send after a save: a dual write", "danger"]]},
                {"say": "So Mia writes on a carbon pad. In the code, one transaction writes the payment and its outbox row.",
                 "mark": ["pad"], "set": {"book": {"lines": ["pay-981", "pay-981", "pay-1", "outbox"], "mark": 2}},
                 "move": [[MP, "write", 0], [PB, "write", 900]],
                 "notes": [["top", "the carbon copy is the outbox row", "sand"]]},
                {"say": "Nina reads only the outbox, and sends it to `outbox.event.payment`, keyed by `acct-17`.",
                 "voice": "Nina reads only the outbox, and sends it to outbox dot event dot payment, keyed by account seventeen.",
                 "mark": ["tray"], "set": {"book": {"lines": ["pay-981", "pay-981", "pay-1", "outbox"], "mark": 4}, "tray": {"letters": 2}},
                 "move": [[NN, "req", 0], [ND, "msg", 600], [DT, "msg", 1100]],
                 "notes": [["right", "key acct-17, header id", "plain"]]},
                {"say": "After a crash, Nina sends up to 60 seconds of events again. Leo drops repeat ids.",
                 "voice": "After a crash, Nina sends up to sixty seconds of events again. Leo drops repeat ids.",
                 "mark": ["leo"], "set": {"book": {"lines": ["pay-981", "pay-981", "pay-1", "outbox"], "mark": 4}, "tray": {"letters": 3}},
                 "move": [[TL, "msg", 0], [TL, "msg", 600]],
                 "notes": [["left", "at-least-once: drop repeat ids", "plain"]]},
                {"say": "Later, Mia changes the form again, and Leo still books each payment. Which send in your code follows a save?",
                 "mark": ["leo"], "set": {"book": {"lines": ["pay-981", "pay-981", "pay-1", "outbox"], "mark": 4},
                                          "blank": {"title": "blank v2", "rows": BLANK2, "mark": "ok"}},
                 "notes": [["top", "which send in your code follows a save?", "mint"]]},
            ],
        },
    ],
}
