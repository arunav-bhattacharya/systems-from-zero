"""The stage of lesson msg-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the notebook by the till of your coffee shop. Each sale goes on the next empty line, and nobody rubs a
   line out.
2. The people: Anna at the till writes each payment (the producer). Ben, the accountant (the group `ledger`), and
   Nina, the manager (the group `fraud-check`), read the notebook, each with a bookmark.
3. The stake: the rail of the lesson on queues threw each slip away after its ack. A new program got no old payments,
   and nobody could read a day again after a bug fix.
4. The search: one line, from near: who gives its number, and what a reader must remember.
5. The first fix that fails: a bookmark in the pocket (lost at a restart), or a bookmark on the last line done (one
   off, and each restart skips a line or repeats one).
6. The turn: each line keeps its number for good, each reader keeps one number, the next line, and saves it in a
   second small book at the broker. A read changes nothing, so two bookmarks never touch. Only retention removes
   lines, and appends at the end are fast.
7. The return: the next morning a new reader starts at line 0 and reads the whole week. In your code: which job must
   read old events again, and where are they now?

The picture is the analogy of the lesson (brief/retrofit/msg-02.md and the key "analogy"): the coffee shop notebook
of the course (found-01, store-01: a log), with a bookmark for each reader (the course picture of a saved position,
sql-08 and repl-03). The small bookmark book is `__consumer_offsets`, "another log of the broker". The table by the
door is the page cache of the kernel, the picture of store-03. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook is on the centre line. Anna (back left,
link along v = 3) and the bookmark book (back right, link along u = -3) are a mirror pair, and so are Ben (front
left, link along u = -3) and Nina (front right, link along v = 3). Each bookmark stands next to its reader as a mirror
pair. The table by the door is on the centre line at the front.
"""

AB, BB, BN, BO = "ab", "bb", "bn", "bo"   # Anna to the notebook, the notebook to Ben and to Nina, to the bookmark book

FIVE = [{"t": "auth"}, {"t": "auth"}, {"t": "capt"}, {"t": "auth"}, {"t": "refund"}]


def lines(n, new=None, six=False):
    out = [dict(x) for x in FIVE[:n]]
    if six:
        out.append({"t": "auth"})
    if new is not None:
        out[new]["k"] = "new"
    return {"lines": out}


ANNA = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e"}
BEN = {"role": "person", "shirt": "orange", "face": "right", "hold": "book", "skin": "deep", "hair": "#1f1a17",
       "glasses": True}
NINA = {"role": "person", "shirt": "green", "face": "left", "hold": "book", "skin": "medium", "hair": "#2b211c"}

ALL = ["book", "anna", "offs", "ben", "nina", "bmB", "bmN"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. An open notebook with numbered lines stands upright in the middle. Anna "
           "stands behind it on the left, and a small bookmark book lies behind it on the right. Ben, the accountant, "
           "stands in front on the left, and Nina, the manager, in front on the right. Each one has a red bookmark "
           "with a line number.",
    "legend": [["a new line", "write"], ["the number of the line", "back"], ["a read", "req"],
               ["a saved bookmark", "msg"]],
    "view": {"wide": [-350, -200, 700, 420], "phone": [-170, -220, 340, 500]},
    "slots": {
        "top": {"wide": [0, -184], "phone": [0, -204]},
        "left": {"wide": [-226, 190], "phone": [0, 234]},
        "right": {"wide": [226, 190], "phone": [0, 264]},
    },
    "things": {
        "offs": {"kind": "Ledger", "at": [-3, 10], "phone": [-3, 8], "name": "Bookmark book", "tag": "over",
                 "opts": {"rows": 2, "fresh": False}},
        "anna": {"kind": "Person", "at": [-10, 3], "phone": [-10, 3], "name": "Anna", "opts": ANNA},
        "book": {"kind": "LogPage", "at": [-3, 3], "phone": [-3, 3], "name": "The notebook",
                 "opts": lines(3)},
        "ben": {"kind": "Person", "at": [-3, -7], "phone": [1, -5], "name": "Ben", "opts": BEN},
        "nina": {"kind": "Person", "at": [7, 3], "phone": [5, -1], "name": "Nina", "opts": NINA},
        "bmB": {"kind": "Bookmark", "at": [-7, -7], "phone": [-4, -4], "name": "Ben's mark", "opts": {"text": "5"}},
        "bmN": {"kind": "Bookmark", "at": [7, 7], "phone": [4, 4], "name": "Nina's mark", "opts": {"text": "2"}},
        "table": {"kind": "BookTable", "at": [10, -10], "phone": [8, -8], "name": "Table by the door"},
    },
    "links": {
        AB: ["anna", "book", {"heads": "end"}],
        BB: ["book", "ben", {"heads": "end"}],
        BN: ["book", "nina", {"heads": "end"}],
        BO: ["book", "offs", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a log and a bookmark for each reader
            "part": 0,
            "title": "Each reader keeps a bookmark, not a copy",
            "chips": ["A topic `payments` with one partition", "Append at the end; each reader keeps a number",
                      "A queue forgets: no replay, no new reader"],
            "show": ALL,
            "set": {"book": lines(3), "bmB": {"text": "3"}, "bmN": {"text": "2"}},
            "links": {BO: "hide"},
            "beats": [
                {"say": "Anna writes each sale on the next empty line of the notebook by the till.",
                 "mark": ["anna"], "move": [[AB, "write", 0]],
                 "notes": [["top", "nobody rubs a line out", "sand"]]},
                {"say": "The rail of the queue lesson threw each slip away after its ack, so Nina cannot replay old payments.",
                 "mark": ["nina"],
                 "notes": [["right", "a queue: no old payments, no replay", "danger"]]},
                {"say": "In the notebook, each line stays and has a number from 0. Each reader keeps one bookmark.",
                 "voice": "In the notebook, each line stays and has a number from zero. Each reader keeps one bookmark.",
                 "mark": ["bmB", "bmN"],
                 "notes": [["top", "a log: a list that only grows", "plain"]]},
                {"say": "A read changes nothing, so forty programs share one copy. A new reader starts at line 0.",
                 "voice": "A read changes nothing, so forty programs share one copy. A new reader starts at line zero.",
                 "mark": ["book"], "move": [[BB, "req", 0], [BN, "req", 400]]},
                {"say": "In Kafka, the notebook is a partition of `payments`, and a line is a record. What does a line number promise?",
                 "voice": "In Kafka, the notebook is a partition of payments, and a line is a record. What does a line number promise?",
                 "mark": ["book"],
                 "notes": [["top", "a topic with one partition: one log", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: each record gets a fixed offset
            "part": 1,
            "title": "Each line keeps its number for good",
            "chips": ["`send(...).get()`, then `md.offset()`", "Offsets 0 to 4; the end offset is 5",
                      "A correction is a new record, not an edit"],
            "show": ALL,
            "set": {"book": lines(3), "bmB": {"text": "3"}, "bmN": {"text": "2"}},
            "links": {BO: "hide"},
            "beats": [
                {"say": "Anna writes five payments, numbered 0 to 4. Line 2 is the capture of `acct-17`.",
                 "voice": "Anna writes five payments, numbered zero to four. Line two is the capture of account seventeen.",
                 "mark": ["book"], "set": {"book": lines(5, new=4)}, "move": [[AB, "write", 0]],
                 "notes": [["top", "offsets 0 to 4", "plain"]]},
                {"say": "Anna never picks the number. In the code, the reply of the broker gives the offset.",
                 "mark": ["anna"], "set": {"book": lines(5)}, "move": [[AB, "back", 0, "back"]],
                 "notes": [["left", "md.offset(): the broker chose it", "plain"]]},
                {"say": "Ben reads the five lines two times and gets the same five. A read removes nothing.",
                 "mark": ["ben"], "set": {"book": lines(5), "bmB": {"text": "5"}},
                 "move": [[BB, "req", 0], [BB, "req", 900]]},
                {"say": "A correction is a new line: the refund of `acct-42` is line 4. The end offset, the next empty line, is 5.",
                 "voice": "A correction is a new line: the refund of account forty-two is line four. The end offset, the next empty line, is five.",
                 "mark": ["book"], "set": {"book": lines(5), "bmB": {"text": "5"}},
                 "notes": [["top", "no insert, no edit; never used again", "mint"]]},
                {"say": "So what does Ben carry from one read to the next?",
                 "mark": ["bmB"], "set": {"book": lines(5), "bmB": {"text": "5"}}},
            ],
        },
        {   # chapter 3, part 3: a reader keeps one number
            "part": 2,
            "title": "A reader's whole state is one number",
            "chips": ["`seek(tp, 50)`, then `poll`", "Commit the next offset, not the last one",
                      "One off: a skip or a repeat at each restart"],
            "callout": ["insight", "Rule", "A bookmark points at the next line to read, not at the last line done."],
            "show": ALL,
            "set": {"book": lines(5)},
            "beats": [
                {"say": "Ben's bookmark says 5, the next line that he wants. In the code, that is his position.",
                 "voice": "Ben's bookmark says five, the next line that he wants. In the code, that is his position.",
                 "mark": ["bmB"], "set": {"bmB": {"text": "5"}},
                 "links": {BO: "hide"}},
                {"say": "A pocket loses it at a restart, so Ben saves it in the bookmark book, `__consumer_offsets`.",
                 "voice": "A pocket loses it at a restart, so Ben saves it in the bookmark book, consumer offsets.",
                 "mark": ["offs"], "set": {"bmB": {"text": "5"}, "offs": {"rows": 3, "fresh": True}},
                 "move": [[BB, "msg", 0, "back"], [BO, "msg", 700]],
                 "notes": [["top", "a commit: the committed offset", "sand"]]},
                {"say": "He saves the next line, not the last one done. One off, and each restart skips or repeats a line.",
                 "mark": ["bmB"], "set": {"bmB": {"text": "4", "bad": True}, "offs": {"rows": 3}},
                 "notes": [["left", "saved 4, not 5: line 4 again", "danger"]]},
                {"say": "With no group, a reader can `seek` to any line. The demo read offsets 50 to 54.",
                 "voice": "With no group, a reader can seek to any line. The demo read offsets fifty to fifty-four.",
                 "mark": ["ben"], "set": {"bmB": {"text": "50"}, "offs": {"rows": 3}}, "move": [[BB, "req", 0]],
                 "notes": [["left", "seek(tp, 50): no group", "plain"]]},
                {"say": "A second run read the same five from 50. Does Nina move Ben's mark?",
                 "voice": "A second run read the same five from fifty. Does Nina move Ben's mark?",
                 "mark": ["bmB"], "set": {"bmB": {"text": "50", "fresh": True}, "offs": {"rows": 3}},
                 "notes": [["left", "the same five records", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: a read deletes nothing
            "part": 3,
            "title": "Two bookmarks, one notebook, two lags",
            "chips": ["Two groups: `ledger` and `fraud-check`", "Lags 0 and 3, then 1 and 4",
                      "Each record stays for 7 days"],
            "show": ALL,
            "set": {"book": lines(5), "bmB": {"text": "5"}, "bmN": {"text": "2"}, "offs": {"rows": 3}},
            "beats": [
                {"say": "Ben read five lines, and Nina read two. Their lags are 0 and 3.",
                 "voice": "Ben read five lines, and Nina read two. Their lags are zero and three.",
                 "mark": ["bmB", "bmN"], "links": {BO: "hide"},
                 "notes": [["left", "ledger: 5 of 5, lag 0", "plain"], ["right", "fraud-check: 2 of 5, lag 3", "plain"]]},
                {"say": "Anna adds one more payment, so the end offset is 6. The lags are 1 and 4.",
                 "voice": "Anna adds one more payment, so the end offset is six. The lags are one and four.",
                 "mark": ["book"], "set": {"book": lines(5, six=True)}, "move": [[AB, "write", 0]],
                 "links": {BO: "hide"},
                 "notes": [["left", "ledger: lag 1", "plain"], ["right", "fraud-check: lag 4", "plain"]]},
                {"say": "Nina comes back and starts at her commit, line 2. A slow reader slows nobody.",
                 "voice": "Nina comes back and starts at her commit, line two. A slow reader slows nobody.",
                 "mark": ["nina"], "set": {"book": lines(5, six=True)}, "move": [[BO, "msg", 0, "back"], [BN, "req", 700]],
                 "notes": [["right", "restart at the committed offset 2", "mint"]]},
                {"say": "A crash repeats each line after the last commit: at-least-once. So a payment reader needs an idempotency key.",
                 "mark": ["ben"], "set": {"book": lines(5, six=True)}, "links": {BO: "hide"},
                 "notes": [["left", "at-least-once: use an idempotency key", "danger"]]},
                {"say": "Only retention removes lines, after 7 days by default. How can one notebook keep up with the shop?",
                 "voice": "Only retention removes lines, after seven days by default. How can one notebook keep up with the shop?",
                 "mark": ["book"], "set": {"book": lines(5, six=True)}, "links": {BO: "hide"},
                 "notes": [["top", "keep full card numbers out of a topic", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: appends are fast at the end; back to the first scene
            "part": 4,
            "title": "Appends at the end beat 400,000 a second",
            "chips": ["`kafka-producer-perf-test.sh`, 500,000 records", "419,463 to 634,518 records a second",
                      "A reader far behind can push recent data out"],
            "callout": ["next", "Rule", "Keep each event in the log, and let each reader keep its own place."],
            "show": ALL + ["table"],
            "set": {"book": lines(5, six=True), "bmB": {"text": "5"}, "bmN": {"text": "2"}, "offs": {"rows": 3}},
            "links": {BO: "hide"},
            "beats": [
                {"say": "Anna only writes at the end. On disk, that is one file that grows.",
                 "mark": ["anna"], "move": [[AB, "write", 0], [AB, "write", 400], [AB, "write", 800]]},
                {"say": "One broker on the test Mac took more than 400,000 records a second.",
                 "voice": "One broker on the test Mac took more than four hundred thousand records a second.",
                 "mark": ["book"],
                 "notes": [["top", "419,463 to 634,518 records a second", "mint"]]},
                {"say": "Recent lines stay on the table by the door, the page cache, so near readers read from memory.",
                 "mark": ["table"], "move": [[BB, "req", 0], [BN, "req", 300]],
                 "notes": [["top", "the page cache, not a cache in the JVM", "sand"]]},
                {"say": "The file was 298 bytes. The five payments were one batch, and the next record a second batch.",
                 "voice": "The file was two hundred ninety-eight bytes. The five payments were one batch, and the next record a second batch.",
                 "mark": ["book"],
                 "notes": [["top", "batch 0 to 4, then batch 5", "plain"]]},
                {"say": "Next morning, a new reader starts at line 0 and reads the week. Which job of yours must read old events?",
                 "voice": "Next morning, a new reader starts at line zero and reads the week. Which job of yours must read old events?",
                 "mark": ["book"], "move": [[BB, "req", 0]],
                 "notes": [["top", "a replay moves one number back", "mint"]]},
            ],
        },
    ],
}
