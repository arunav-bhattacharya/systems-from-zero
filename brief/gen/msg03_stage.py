"""The stage of lesson msg-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the notebook by the till of your coffee shop, now on a busy day, with three notebooks on the counter and
   a shelf behind them.
2. The people: Anna, the owner, writes each sale and keeps the shelf (the producer, and the broker's cleanup). Ben
   and Nina read the notebooks (two consumers of one group).
3. The stake: one notebook gives a group one reader at a time, and a capture must never come before its auth. Later
   the shelf fills up, and the card list loses quiet cards.
4. The search: one card, from near: which notebook gets its lines, and when a notebook can leave.
5. The first fix that fails: deal the sales to the notebooks in turn (the order of a card breaks), and throw out old
   lines by age (a card with no change for three weeks drops out of the card list).
6. The turn: the card number picks the notebook; a full notebook is closed and goes on the shelf; old lines leave one
   whole notebook at a time; the card list keeps a copy with the newest line of each card; closed notebooks can move
   to a store in another town.
7. The return: the next Monday the shop holds only recent notebooks. In your code: which topic holds a state, and
   does it use compaction?

The picture is the analogy of the lesson (brief/retrofit/msg-03.md and the key "analogy"): the coffee shop notebook
of the course, now several notebooks (partitions), a full notebook on the shelf (a closed segment), the owner who
throws out old notebooks each Monday (retention), the copy with the newest line of each card (compaction), and the
store in another town (the remote tier). The store is the course picture of a service on another computer. Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna, notebook 1 and the shelf are on the centre
line. Notebook 0 (left, link from Anna along v = -8) and notebook 2 (right, link along u = 8) are a mirror pair, and
so are Ben (left of notebook 0) and Nina (right of notebook 2). The store (left, link from the shelf along v = 8) and
the bin (right, link along u = -8) are a mirror pair at the back.
"""

A0, A1, A2, B0, N2, SS, SB = "a0", "a1", "a2", "b0", "n2", "ss", "sb"
# Anna to the three notebooks, notebook 0 to Ben, notebook 2 to Nina, the shelf to the store and to the bin

ANNA = {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "light", "hair": "#6b4a2e"}
BEN = {"role": "person", "shirt": "orange", "face": "right", "hold": "book", "skin": "deep", "hair": "#1f1a17",
       "glasses": True}
NINA = {"role": "person", "shirt": "green", "face": "left", "hold": "book", "skin": "medium", "hair": "#2b211c"}


def shelf(*xs):
    """The books of the shelf: '000' is closed, '+312' active, '-000' gone, '~000' thin, '>000' sent, '<000' away."""
    kinds = {"+": "active", "-": "gone", "~": "thin", ">": "sent", "<": "away"}
    return {"books": [{"t": x[1:], "k": kinds[x[0]]} if x[0] in kinds else {"t": x} for x in xs]}


FULL = shelf("0", "104", "208", "+312")
BASE = ["shelf", "p0", "p1", "p2", "anna", "ben", "nina"]
ALL = BASE + ["store", "bin"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop counter. Three open notebooks lie on the counter in a row. Anna stands in front "
           "of the middle one. Ben reads the left notebook and Nina the right one. Behind them is a low shelf with "
           "closed notebooks, a store from another town on the left and a bin on the right.",
    "legend": [["a sale that Anna writes", "write"], ["a read", "req"], ["a notebook to the bin", "empty"],
               ["a copy to the store", "msg"]],
    "view": {"wide": [-350, -214, 700, 420], "phone": [-170, -226, 340, 500]},
    "slots": {
        "top": {"wide": [0, -198], "phone": [0, -210]},
        "left": {"wide": [-226, 180], "phone": [0, 228]},
        "right": {"wide": [226, 180], "phone": [0, 258]},
    },
    "things": {
        "store": {"kind": "PaperStore", "at": [-19, 8], "phone": [-11, 5], "name": "Remote store",
                  "opts": {"rolls": 0, "sign": "S3"}},
        "bin": {"kind": "Bin", "at": [-8, 19], "phone": [-5, 11], "name": "Bin"},
        "shelf": {"kind": "NotebookShelf", "at": [-8, 8], "phone": [-6, 6], "name": "Shelf", "tag": "over",
                  "opts": FULL},
        "p0": {"kind": "Ledger", "at": [0, -8], "phone": [0, -7], "name": "Notebook 0", "tag": "over", "opts": {"rows": 0}},
        "p1": {"kind": "Ledger", "at": [1, -1], "phone": [1, -1], "name": "Notebook 1", "tag": "over", "opts": {"rows": 2}},
        "p2": {"kind": "Ledger", "at": [8, 0], "phone": [7, 0], "name": "Notebook 2", "tag": "over", "opts": {"rows": 3}},
        "ben": {"kind": "Person", "at": [-6, -8], "phone": [-3, -7], "name": "Ben", "opts": BEN},
        "nina": {"kind": "Person", "at": [8, 6], "phone": [7, 3], "name": "Nina", "opts": NINA},
        "anna": {"kind": "Person", "at": [8, -8], "phone": [7, -7], "name": "Anna", "opts": ANNA},
    },
    "links": {
        A0: ["anna", "p0", {"heads": "end"}],
        A1: ["anna", "p1", {"heads": "end"}],
        A2: ["anna", "p2", {"heads": "end"}],
        B0: ["p0", "ben", {"heads": "end"}],
        N2: ["p2", "nina", {"heads": "end"}],
        SS: ["shelf", "store", {"heads": "end"}],
        SB: ["shelf", "bin", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: partitions, logs side by side
            "part": 0,
            "title": "The card number picks the notebook",
            "chips": ["A topic with 3 partitions, and a key", "`card-1` in partition 2, in order",
                      "No order between two partitions"],
            "show": BASE,
            "set": {"shelf": shelf(), "p0": {"rows": 0}, "p1": {"rows": 0}, "p2": {"rows": 0}},
            "links": {SS: "hide", SB: "hide"},
            "beats": [
                {"say": "Your coffee shop is busy, and one notebook is too slow. Ben and Nina cannot share one bookmark.",
                 "mark": ["ben", "nina"], "set": {"p1": {"rows": 4}},
                 "notes": [["top", "one log: one reader of a group at a time", "danger"]]},
                {"say": "So Anna keeps three notebooks, and each reader takes one. In Kafka, each notebook is a partition.",
                 "mark": ["anna"], "move": [[A0, "write", 0], [A1, "write", 300], [A2, "write", 600]],
                 "notes": [["top", "a notebook: one partition, offsets from 0", "sand"]]},
                {"say": "Sales dealt in turn can put a capture before its auth. So the card number picks the notebook.",
                 "mark": ["anna"], "move": [[A2, "write", 0]],
                 "notes": [["top", "the hash of the key picks the partition", "mint"]]},
                {"say": "The three lines of `card-1` went to notebook 2, in order. `card-2` and `card-3` went to notebook 1.",
                 "voice": "The three lines of card one went to notebook two, in order. Cards two and three went to notebook one.",
                 "mark": ["p2", "p1"], "set": {"p1": {"rows": 3}, "p2": {"rows": 3}},
                 "move": [[A2, "write", 0], [A1, "write", 400]],
                 "notes": [["right", "card-1: partition 2, in order", "plain"]]},
                {"say": "Notebook 0 got nothing: the key is hashed, not dealt. What happens when a notebook is full?",
                 "voice": "Notebook zero got nothing: the key is hashed, not dealt. What happens when a notebook is full?",
                 "mark": ["p0"], "set": {"p1": {"rows": 3}, "p2": {"rows": 3}},
                 "notes": [["left", "partition 0: nothing", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: a partition is a chain of segments
            "part": 1,
            "title": "A full notebook goes on the shelf",
            "chips": ["`segment.bytes`: 1 MiB in the box", "Four files: 0, 104, 208, and 312 active",
                      "A delete of old data needs whole files"],
            "show": BASE,
            "set": {"p1": {"rows": 7}, "p2": {"rows": 3}},
            "links": {SS: "hide", SB: "hide"},
            "beats": [
                {"say": "Anna writes 400 sales of 10,000 bytes. Each notebook takes 1 MiB.",
                 "voice": "Anna writes four hundred sales of ten thousand bytes. Each notebook takes one mebibyte.",
                 "mark": ["p1"], "set": {"shelf": shelf()}, "move": [[A1, "write", 0], [A1, "write", 400]]},
                {"say": "After 104 sales, Anna puts the full notebook on the shelf and opens a new one.",
                 "voice": "After one hundred four sales, Anna puts the full notebook on the shelf and opens a new one.",
                 "mark": ["shelf"], "set": {"shelf": shelf("0", "+104")},
                 "notes": [["top", "the broker rolls the segment", "sand"]]},
                {"say": "The shelf holds `0`, `104` and `208`, and `312` is open. In the code, each is a segment file.",
                 "voice": "The shelf holds zero, one hundred four and two hundred eight, and three hundred twelve is open. In the code, each is a segment file.",
                 "mark": ["shelf"], "set": {"shelf": FULL},
                 "notes": [["top", "only the active segment grows", "plain"]]},
                {"say": "Each notebook has the number of its first line. For line 230, Anna opens `208`.",
                 "voice": "Each notebook has the number of its first line. For line two hundred thirty, Anna opens two hundred eight.",
                 "mark": ["shelf"], "set": {"shelf": FULL},
                 "notes": [["top", "the base offset, and a sparse .index", "plain"]]},
                {"say": "A closed notebook never changes again. So how do old lines leave?",
                 "mark": ["shelf"], "set": {"shelf": FULL}},
            ],
        },
        {   # chapter 3, part 3: retention deletes whole segments
            "part": 2,
            "title": "Old lines leave one notebook at a time",
            "chips": ["`retention.bytes` 2,500,000 in the box", "Segment 0 goes; earliest jumps to 104",
                      "Records can live about 14 days"],
            "callout": ["warn", "Rule", "Retention deletes whole files, so a record can outlive retention.ms."],
            "show": ALL,
            "set": {"shelf": FULL, "p1": {"rows": 7}, "p2": {"rows": 3}},
            "links": {SS: "hide"},
            "beats": [
                {"say": "Each Monday, Anna throws out whole notebooks, never single lines. In the code, that is retention.",
                 "mark": ["anna"],
                 "notes": [["top", "the broker deletes files, not records", "sand"]]},
                {"say": "A cap of 2,500,000 bytes removes notebook `0`. The first line is now 104.",
                 "voice": "A cap of two million five hundred thousand bytes removes notebook zero. The first line is now one hundred four.",
                 "mark": ["bin"], "set": {"shelf": shelf("-0", "104", "208", "+312")},
                 "move": [[SB, "empty", 0]],
                 "notes": [["right", "earliest offset: 104", "danger"]]},
                {"say": "The broker renames the file with the end `.deleted`, and removes it later.",
                 "voice": "The broker renames the file with the end dot deleted, and removes it later.",
                 "mark": ["shelf"], "set": {"shelf": shelf("-0", "104", "208", "+312")},
                 "notes": [["top", "a lazy delete: .log.deleted", "plain"]]},
                {"say": "A notebook goes only when its newest line is too old. So a quiet line can stay about 14 days.",
                 "voice": "A notebook goes only when its newest line is too old. So a quiet line can stay about fourteen days.",
                 "mark": ["shelf"], "set": {"shelf": shelf("-0", "104", "208", "+312")},
                 "notes": [["top", "7 days to roll, then 7 days to expire", "danger"]]},
                {"say": "A bookmark inside `0` now gets an out-of-range error. And the card list must keep each card.",
                 "voice": "A bookmark inside notebook zero now gets an out-of-range error. And the card list must keep each card.",
                 "mark": ["ben"], "set": {"shelf": shelf("-0", "104", "208", "+312")},
                 "notes": [["left", "auto.offset.reset decides", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: compaction keeps the last value
            "part": 3,
            "title": "The copy keeps each card's newest line",
            "chips": ["`cleanup.policy=compact`, a null value", "Offsets 3, 4, 5 stay with their old numbers",
                      "The tombstone stays one day only"],
            "callout": ["insight", "Rule", "Compact a topic that holds a state, and delete a key with a tombstone."],
            "show": ALL,
            "set": {"shelf": shelf("0", "+"), "p1": {"rows": 7}, "p2": {"rows": 3}},
            "links": {SS: "hide"},
            "beats": [
                {"say": "Age is wrong for the topic `card-status`: a quiet card drops out after 7 days.",
                 "voice": "Age is wrong for the topic card status: a quiet card drops out after seven days.",
                 "mark": ["nina"],
                 "notes": [["top", "card-status: active, frozen or closed", "sand"]]},
                {"say": "So Anna copies a closed notebook with only the newest line of each card: compaction.",
                 "mark": ["shelf"], "set": {"shelf": shelf("~0", "+")},
                 "notes": [["top", "the log cleaner copies closed segments", "sand"]]},
                {"say": "Six updates end with a tombstone for `card-2`. Lines 0, 1 and 2 go, and 3, 4 and 5 stay.",
                 "voice": "Six updates end with a tombstone for card two. Lines zero, one and two go, and three, four and five stay.",
                 "mark": ["shelf"], "set": {"shelf": shelf("~0", "+")},
                 "notes": [["top", "kept: 3 card-3, 4 card-1, 5 tombstone", "mint"]]},
                {"say": "The kept lines keep their numbers, so the copy has gaps. The open notebook is never cleaned.",
                 "mark": ["shelf"], "set": {"shelf": shelf("~0", "+")},
                 "notes": [["top", "the active segment is never cleaned", "plain"]]},
                {"say": "The tombstone stays one day, so readers see the delete. Where can the full shelf go?",
                 "mark": ["shelf"], "set": {"shelf": shelf("~0", "+")},
                 "notes": [["top", "delete.retention.ms: one day", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: old segments off the broker; back to the first scene
            "part": 4,
            "title": "Closed notebooks move to another town",
            "chips": ["`remote.storage.enable`, and a plugin", "Closed segments copy to S3; active stays",
                      "Compacted topics are not supported"],
            "show": ALL,
            "set": {"shelf": FULL, "p1": {"rows": 7}, "p2": {"rows": 3}},
            "links": {SB: "hide"},
            "beats": [
                {"say": "A closed notebook never changes, so a copy can go to a store in another town: tiered storage.",
                 "mark": ["store"], "set": {"shelf": shelf(">0", ">104", "208", "+312"), "store": {"rolls": 2}},
                 "move": [[SS, "msg", 0], [SS, "msg", 500]],
                 "notes": [["top", "the remote tier: S3 or HDFS", "sand"]]},
                {"say": "The open notebook stays home, and old lines come back from the store.",
                 "mark": ["ben"], "set": {"shelf": shelf("<0", ">104", "208", "+312"), "store": {"rolls": 2}},
                 "move": [[SS, "msg", 0, "back"]],
                 "notes": [["left", "an old offset comes from the remote tier", "plain"]]},
                {"say": "Kafka brings no store plugin, and tiered storage is off by default. Compacted topics cannot use it.",
                 "mark": ["store"], "set": {"shelf": shelf("<0", ">104", "208", "+312"), "store": {"rolls": 2}},
                 "notes": [["top", "not measured: the lab has no plugin", "danger"]]},
                {"say": "A diskless topic goes further: KIP-1150 keeps even new lines in the store.",
                 "voice": "A diskless topic goes further: K I P one thousand one hundred fifty keeps even new lines in the store.",
                 "mark": ["store"], "set": {"shelf": shelf("<0", "<104", ">208", "+312"), "store": {"rolls": 3}},
                 "notes": [["top", "KIP-1150: accepted, no release named", "plain"]]},
                {"say": "Next Monday, the shop holds only recent notebooks. Which of your topics holds a state, and is it compacted?",
                 "mark": ["shelf"], "set": {"shelf": shelf("<0", "<104", ">208", "+312"), "store": {"rolls": 3}},
                 "notes": [["top", "delete by age, or compact by key?", "mint"]]},
            ],
        },
    ],
}
