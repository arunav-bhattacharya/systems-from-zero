"""The stage of lesson stream-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/stream01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop. Each card payment goes on the next line of the notebook by the till, and support staff
   search a copy of it in the index binder.
2. The people: Anna captures `pay-981` and Ben refunds it at the same moment (the two clients). Nina is the clerk who
   copies the notebook into the binder with a bookmark (the follower and its slot).
3. The stake: the notebook says REFUNDED, the binder says CAPTURED, and no call failed, so nothing retries.
4. The search: one race, from near: four writes, and nothing makes the two orders the same.
5. The first fix: one transaction across the notebook and the binder. It fails: the binder has no prepare step, and
   each payment would wait for the binder.
6. The turn: the cashiers write only the notebook, and Nina copies each committed line in line order, with a bookmark
   that she moves after the binder has the line. The bookmark goes in before the copy. The limit: a bookmark that
   nobody moves keeps each page, and a full disk stops the shop.
7. The return: the next morning, support looks up `pay-981`, and the binder says REFUNDED. In your code: which save is
   followed by a second client call, and which slot does nobody read?

The picture is the analogy of the lesson (brief/retrofit/stream-01.md): the notebook by the till is the log (found-01,
msg-02), the index binder at the support desk is the search index, and the clerk with a bookmark is the follower with
its saved position (msg-07, msg-10). The finger and the red ribbon of the notebook are Nina's reading place and her
bookmark. The shelf of kept notebooks is the WAL that the slot keeps. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook is at the back on the centre line, and the
binder at the front on the centre line. Anna and Ben stand behind the notebook as a mirror pair (links along v = 8 and
u = -8). Nina (right) and the shelf of kept WAL (left) are a mirror pair: Nina's copy runs from the notebook to her
desk along v = 8 and on to the binder along u = 8. In step 1 only, each cashier also walks to the binder: a long link
round the outside, through the places of Nina and the shelf, which are empty in that step.
"""

AN, BN, AB, BB, NK, NB = "an", "bn", "ab", "bb", "nk", "nb"

ALL = ["book", "anna", "ben", "nina", "binder", "shelf"]
NOTE = lambda *xs: list(xs)


def page(lines, **kw):
    return dict(lines=lines, **kw)


TWO = ["capture", "refund"]
BULK = ["capture", "refund", "bulk", "bulk", "bulk", "bulk"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. The notebook by the till stands at the back, with Anna and Ben behind it. The "
           "index binder of the support desk stands at the front. Nina, the copy clerk, sits at a desk on the right, "
           "between the notebook and the binder. A shelf of kept notebooks stands on the left.",
    "legend": [["a write by a cashier", "write"], ["a line that Nina reads", "req"], ["Nina moves her bookmark", "back"],
               ["a copy of each page", "heavy"]],
    "view": {"wide": [-350, -214, 700, 440], "phone": [-170, -214, 340, 520]},
    "slots": {
        "top": {"wide": [0, -196], "phone": [0, -196]},
        "left": {"wide": [-226, 170], "phone": [0, 250]},
        "right": {"wide": [226, 170], "phone": [0, 278]},
    },
    "things": {
        "book": {"kind": "ReadPage", "at": [-6, 6], "phone": [-4, 4], "name": "Notebook", "tag": "over",
                 "opts": {"lines": [], "title": "payments"}},
        "anna": {"kind": "Visitor", "at": [-12, 6], "phone": [-8, 4], "name": "Anna", "tag": "over",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "Visitor", "at": [-6, 12], "phone": [-4, 8], "name": "Ben", "tag": "over",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "nina": {"kind": "ServiceDesk", "at": [6, 6], "phone": [5, 4], "name": "Nina, clerk",
                 "opts": {"sign": "copy", "skin": "medium", "hair": "#2b211c", "bun": True, "shirt": "green"}},
        "binder": {"kind": "NoteCard", "at": [6, -6], "phone": [5, -5], "name": "Index binder",
                   "opts": {"title": "index", "rows": ["pay-981"]}},
        "shelf": {"kind": "NotebookShelf", "at": [-6, -6], "phone": [-3, -5], "name": "Kept WAL",
                  "opts": {"books": []}},
    },
    "links": {
        AN: ["anna", "book", {"heads": "end"}],
        BN: ["ben", "book", {"heads": "end"}],
        AB: ["anna", "binder", {"heads": "end", "prefer": "V"}],
        BB: ["ben", "binder", {"heads": "end", "prefer": "U"}],
        NK: ["book", "nina", {"heads": "end"}],
        NB: ["nina", "binder", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the dual write, and the race that splits the order
            "part": 0,
            "title": "Both writes succeed, the binder is wrong",
            "chips": ["`setStatus`: the table, then the index", "`REFUNDED` in the table, `CAPTURED` in the index",
                      "No call fails, so nothing retries"],
            "show": ["book", "anna", "ben", "binder"],
            "set": {"book": page([], mark=None)},
            "beats": [
                {"say": "In your coffee shop, each payment goes on a line of the notebook. Support staff search a copy in the index binder.",
                 "mark": ["book"],
                 "notes": [["top", "notebook: PostgreSQL; binder: the index", "sand"]]},
                {"say": "Anna captures `pay-981`, and Ben refunds it. Each one writes the notebook, then the binder.",
                 "voice": "Anna captures payment nine hundred eighty-one, and Ben refunds it. Each one writes the notebook, then the binder.",
                 "mark": ["anna", "ben"], "set": {"book": page(TWO[:1])},
                 "move": [[AN, "write", 0]]},
                {"say": "A phone call stops Anna after the notebook. Ben writes `REFUNDED` in both places.",
                 "voice": "A phone call stops Anna after the notebook. Ben writes refunded in both places.",
                 "mark": ["ben"], "set": {"book": page(TWO), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}},
                 "move": [[BN, "write", 0], [BB, "write", 900]]},
                {"say": "Then Anna writes the binder with her old status. The binder says `CAPTURED`, and the notebook says `REFUNDED`.",
                 "voice": "Then Anna writes the binder with her old status. The binder says captured, and the notebook says refunded.",
                 "mark": ["binder"], "set": {"book": page(TWO), "binder": {"rows": ["pay-981", "CAPTURED"], "mark": "bad"}},
                 "move": [[AB, "write", 0]],
                 "notes": [["top", "table REFUNDED, index CAPTURED", "danger"]]},
                {"say": "In the code, each call returned OK, so nothing retries. So who picks the order?",
                 "voice": "In the code, each call returned okay, so nothing retries. So who picks the order?",
                 "mark": ["anna", "ben"], "set": {"book": page(TWO), "binder": {"rows": ["pay-981", "CAPTURED"], "mark": "bad"}},
                 "notes": [["top", "no error, and the index stays wrong", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: one writer, and the copies follow
            "part": 1,
            "title": "Only the notebook takes the writes",
            "chips": ["Each write goes to PostgreSQL only", "The refund waits for the commit of the capture",
                      "The index hears each change late"],
            "callout": ["insight", "Rule", "One store picks the order, and each copy follows its log."],
            "show": ["book", "anna", "ben", "binder"],
            "set": {"book": page([], mark=None), "binder": {"rows": ["pay-981"], "mark": None}},
            "beats": [
                {"say": "Your first idea is one transaction across both. The binder has no prepare step, so two-phase commit cannot start.",
                 "mark": ["binder"],
                 "notes": [["top", "the index API has no prepare call", "danger"]]},
                {"say": "So the cashiers write only the notebook. In the code, PostgreSQL is the system of record.",
                 "mark": ["book"], "links": {AB: "hide", BB: "hide"},
                 "notes": [["top", "notebook: the system of record", "sand"]]},
                {"say": "Anna holds the row until she commits, so Ben waits. The notebook ends with `REFUNDED`.",
                 "voice": "Anna holds the row until she commits, so Ben waits. The notebook ends with refunded.",
                 "mark": ["ben"], "links": {AB: "hide", BB: "hide"}, "set": {"book": page(TWO)},
                 "move": [[AN, "write", 0], [BN, "write", 1400]],
                 "notes": [["left", "the refund waits for the row lock", "plain"]]},
                {"say": "Now Nina copies each line into the binder, in line order. Nobody else writes the binder.",
                 "mark": ["nina"], "add": ["nina", "shelf"], "links": {AB: "hide", BB: "hide"},
                 "set": {"book": page(TWO), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}},
                 "move": [[NK, "req", 0], [NB, "write", 900]]},
                {"say": "The binder is a little late, but it never splits. How does Nina miss no line?",
                 "mark": ["binder"], "links": {AB: "hide", BB: "hide"},
                 "set": {"book": page(TWO), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}},
                 "notes": [["right", "the price is lag", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: CDC reads the WAL through a slot
            "part": 2,
            "title": "Nina copies 768, then 769",
            "chips": ["A slot, read with `test_decoding`", "768 `CAPTURED`, then 769 `REFUNDED`",
                      "The slot keeps WAL until it is confirmed"],
            "show": ALL,
            "set": {"book": page(TWO, mark=0), "binder": {"rows": ["pay-981"], "mark": None}},
            "links": {AB: "hide", BB: "hide"},
            "beats": [
                {"say": "In the code, the notebook is the write-ahead log. Each change has a place in it, the LSN.",
                 "voice": "In the code, the notebook is the write-ahead log. Each change has a place in it, the L S N.",
                 "mark": ["book"],
                 "notes": [["top", "the notebook is the WAL", "sand"]]},
                {"say": "Nina keeps a red bookmark in it: a replication slot. PostgreSQL keeps each line that the slot needs.",
                 "mark": ["book"],
                 "notes": [["top", "the bookmark is the slot", "sand"]]},
                {"say": "Past the bookmark, she finds transaction 768 with `CAPTURED`, then 769 with `REFUNDED`.",
                 "voice": "Past the bookmark, she finds transaction seven hundred sixty-eight with captured, then seven hundred sixty-nine with refunded.",
                 "mark": ["nina"], "set": {"book": page(TWO, mark=0, finger=1)},
                 "move": [[NK, "req", 0], [NK, "req", 700]],
                 "notes": [["right", "commit order: 768, then 769", "plain"]]},
                {"say": "She writes both into the binder, then moves the bookmark. The binder says `REFUNDED`.",
                 "voice": "She writes both into the binder, then moves the bookmark. The binder says refunded.",
                 "mark": ["binder"], "set": {"book": page(TWO, mark=2), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}},
                 "move": [[NB, "write", 0], [NK, "back", 1300, "back"]],
                 "notes": [["right", "confirm after the index has it", "mint"]]},
                {"say": "Debezium does this job for most teams. But a new binder starts empty: what does Nina copy first?",
                 "mark": ["nina"], "set": {"book": page(TWO, mark=2), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}}},
            ],
        },
        {   # chapter 4, part 4: start a copy: slot first, then copy
            "part": 3,
            "title": "Bookmark first, then copy the pages",
            "chips": ["Create the slot, then copy the table", "A refund at 10:00:02 is in neither copy",
                      "Some changes arrive two times"],
            "show": ALL,
            "set": {"book": page(TWO, mark=None), "binder": {"rows": [], "mark": None}},
            "links": {AB: "hide", BB: "hide"},
            "beats": [
                {"say": "A new binder needs the old lines. Nina copies the pages at 10:00:00.",
                 "voice": "A new binder needs the old lines. Nina copies the pages at ten o'clock.",
                 "mark": ["nina"], "set": {"binder": {"rows": ["pay-981", "CAPTURED"], "mark": None}},
                 "move": [[NK, "heavy", 0], [NB, "heavy", 900]]},
                {"say": "Ben refunds at 10:00:02, and Nina puts in her bookmark at 10:00:05. The refund is in neither place.",
                 "voice": "Ben refunds at two seconds past ten, and Nina puts in her bookmark at five seconds past ten. The refund is in neither place.",
                 "mark": ["binder"], "set": {"book": page(TWO, mark=2), "binder": {"rows": ["pay-981", "CAPTURED"], "mark": "bad"}},
                 "move": [[BN, "write", 0]],
                 "notes": [["left", "the refund is not in the copy", "danger"], ["left", "and not in the slot", "danger"]]},
                {"say": "So the bookmark goes in first. A refund during the copy is then in the slot.",
                 "mark": ["book"], "set": {"book": page(TWO, mark=1), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}},
                 "move": [[NK, "heavy", 0], [NK, "req", 1100]],
                 "notes": [["left", "slot first, then copy", "mint"]]},
                {"say": "Some lines come two times. Each one carries the full row, so a repeat changes nothing.",
                 "mark": ["binder"], "set": {"book": page(TWO, mark=2), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}},
                 "move": [[NB, "write", 0], [NB, "write", 700]],
                 "notes": [["right", "at-least-once, and that is safe", "plain"]]},
                {"say": "In the code, skip each change at or before the stored LSN. Then Nina goes home sick.",
                 "voice": "In the code, skip each change at or before the stored L S N. Then Nina goes home sick.",
                 "mark": ["nina"], "set": {"book": page(TWO, mark=2), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}},
                 "notes": [["right", "skip each LSN at or before the bookmark", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: an unread slot fills the disk; back to the first scene
            "part": 4,
            "title": "A bookmark nobody moves fills the disk",
            "chips": ["`restart_lsn` in `pg_replication_slots`", "37.6 MB kept after 200,000 inserts",
                      "A full `pg_wal` stops the server"],
            "callout": ["warn", "Rule", "Measure each slot, keep it moving, and drop each slot that nobody reads."],
            "show": ALL,
            "set": {"book": page(BULK, mark=2), "binder": {"rows": ["pay-981", "REFUNDED"], "mark": None}},
            "links": {AB: "hide", BB: "hide"},
            "beats": [
                {"say": "Nina is away, so her bookmark does not move.",
                 "mark": ["book"], "dim": ["nina"], "set": {"shelf": {"books": [{"t": "9.4", "k": "active"}]}},
                 "move": [[AN, "write", 0], [BN, "write", 500]]},
                {"say": "The notebook keeps each page after the bookmark. After 200,000 lines, it keeps 37.6 MB.",
                 "voice": "The notebook keeps each page after the bookmark. After two hundred thousand lines, it keeps thirty-seven point six megabytes.",
                 "mark": ["shelf"], "dim": ["nina"],
                 "set": {"shelf": {"books": ["9.4", "18.7", {"t": "37.6", "k": "active"}]}},
                 "move": [[AN, "write", 0], [BN, "write", 400]],
                 "notes": [["left", "37.6 MB of WAL that nobody reads", "danger"]]},
                {"say": "On Amazon RDS, one idle slot filled a 200 GiB disk in less than two weeks. A full disk stops the server.",
                 "voice": "On Amazon R D S, one idle slot filled a two hundred gibibyte disk in less than two weeks. A full disk stops the server.",
                 "mark": ["shelf"], "dim": ["nina"],
                 "set": {"shelf": {"books": ["9.4", "18.7", "37.6", {"t": "full", "k": "active"}]}},
                 "notes": [["left", "a full pg_wal stops each payment", "danger"]]},
                {"say": "So you watch each slot. Nina moves her bookmark, and 176 bytes stay.",
                 "voice": "So you watch each slot. Nina moves her bookmark, and one hundred seventy-six bytes stay.",
                 "mark": ["book"], "set": {"book": page(BULK, mark=6), "shelf": {"books": []}},
                 "move": [[NK, "back", 0, "back"]],
                 "notes": [["left", "after the confirm: 176 bytes", "mint"]]},
                {"say": "Next morning, support looks up `pay-981`, and the binder says `REFUNDED`. Which save in your code writes twice?",
                 "voice": "Next morning, support looks up payment nine hundred eighty-one, and the binder says refunded. Which save in your code writes twice?",
                 "mark": ["binder"], "set": {"book": page(BULK, mark=6), "shelf": {"books": []}},
                 "notes": [["top", "which save in your code writes twice?", "mint"]]},
            ],
        },
    ],
}
