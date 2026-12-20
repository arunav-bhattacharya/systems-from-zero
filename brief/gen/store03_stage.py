"""The stage of lesson store-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the desk of your payments office, with four places for open books. The shelf with all the books is
   across the room: a look at the desk takes a second, and a walk to the shelf takes a minute.
2. The people: Ivy, who answers the questions at the desk; Omar, a colleague who reads from her books; Nina, who runs
   the nightly report.
3. The stake: the desk is full, so each new book sends one book back. A wrong choice takes a book that Omar still reads,
   or sends the busy books back, and Ivy walks to the shelf all day.
4. The search: one miss, from near: which book goes back to the shelf?
5. The first fix: send back any book. It takes a book from under Omar's hand. A list in the order of last use is exact,
   but each look rewrites one shared list. And the nightly report still pushes each busy book off the desk.
6. The turn: a hand on a book keeps it (the pin), paper tabs show recent use and a round takes one tab off each book
   (the clock sweep, at most 5 tabs), and a corner of the desk takes the books that the report opens once (the ring).
7. The return: the next morning the busy books are still on the desk. In your code: before you call the drive slow,
   what do `I/O Timings` and the page cache say?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the desk with four places and the shelf
across the room, as the note brief/retrofit/store-03.md names it (a place is a frame, a book is a page, a hand is a pin,
a tab is the usage count, the corner is the ring buffer). The table by the door is the page cache of the kernel, and the
three helpers on the bench are the I/O workers. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The desk lies near the centre line, long along U, drawn 1.5
times the normal size, one cell to the front left so that the shelf does not pull the drawing to the right. The shelf
is at the back on the right (link along u = -1) and Nina at the back on the left (link along v = -1). Ivy stands in front of the desk on the left and Omar in front on the right, a mirror pair. The table by the
door comes in between the desk and the shelf, and the helpers come in at the back on the left in the last step.
"""

DS, DT, TS, ND = "ds", "dt", "ts", "nd"   # desk to shelf, desk to table, table to shelf, Nina to the desk


def books(*items):
    """Four places, the near place first: (label, tabs) or (label, tabs, flags) with flags of 'pin', 'dirty', 'bad'."""
    out = []
    for it in items:
        if it is None:
            out.append(None)
            continue
        b = {"n": it[0], "tabs": it[1]}
        for f in (it[2] if len(it) > 2 else ()):
            b[f] = True
        out.append(b)
    return out


START = books(("12", 1), ("8", 2), ("9", 0), ("13", 1))
REPORT = books(("S", 1), ("S", 1), ("S", 1), ("S", 1))
BUSY = books(("12", 5), ("8", 5), ("42", 5), ("13", 5))

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office. A long desk in the middle has four places with books. Each book has a label and paper "
           "tabs, and the desk has a small corner tray. Ivy stands in front of the desk on the left and Omar on the "
           "right. A bookcase stands at the back on the right, and Nina stands at the back on the left. Later a small "
           "table with books and a bench with three helpers appear.",
    "legend": [["a page read from the shelf", "req"], ["a page written back", "back"], ["a scan of each page", "heavy"]],
    "view": {"wide": [-350, -186, 700, 372], "phone": [-170, -236, 340, 460]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -218]},
        "left": {"wide": [-212, 150], "phone": [0, 172]},
        "right": {"wide": [200, 150], "phone": [0, 200]},
    },
    "things": {
        "desk": {"kind": "BookDesk", "at": [-1, -1], "phone": [0, 0], "name": "Desk",
                 "opts": {"books": START}},
        "shelf": {"kind": "Shelf", "at": [-1, 12], "phone": [0, 8], "name": "Shelf", "tag": "over"},
        "nina": {"kind": "Person", "at": [-11, -1], "phone": [-8, 0], "name": "Nina", "tag": "over",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "laptop", "skin": "deep",
                          "hair": "#1f1a17"}},
        "ivy": {"kind": "Person", "at": [3, -8], "phone": [2, -7], "name": "Ivy",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#6b4a2e", "bun": True}},
        "omar": {"kind": "Person", "at": [6, -5], "phone": [7, -2], "name": "Omar",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "table": {"kind": "BookTable", "at": [-1, 8], "phone": [0, 5], "name": "Table by the door", "tag": "over"},
        "helpers": {"kind": "HelperRow", "at": [-12, 4], "phone": [-7, 0], "name": "Helpers", "tag": "over",
                    "opts": {"place": "bench", "people": ["idle", "idle", "idle"]}},
    },
    "links": {
        DS: ["desk", "shelf", {"heads": "both"}],
        DT: ["desk", "table", {"heads": "both"}],
        TS: ["table", "shelf", {"heads": "both"}],
        ND: ["nina", "desk", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the pool, hits and misses, the stake
            "part": 0,
            "title": "A small desk saves a walk to the shelf",
            "chips": ["`shared_buffers`: 16,384 frames of 8 KB", "`shared read=1280`, then `shared hit=1280`",
                      "A full pool must pick a victim"],
            "show": ["desk", "shelf", "ivy", "omar"],
            "links": {DT: "hide", TS: "hide", ND: "hide"},
            "beats": [
                {"say": "Ivy works at a desk with four places for books, and the shelf with the rest is across the room.",
                 "mark": ["desk"],
                 "notes": [["top", "four places on the desk, the rest on a shelf", "sand"]]},
                {"say": "A look at the desk takes a second, and a walk to the shelf takes a minute.",
                 "mark": ["shelf"], "move": [[DS, "req", 0, "back"]],
                 "notes": [["right", "a miss: a walk to the shelf", "danger"]]},
                {"say": "In the code, the desk is the buffer pool, a place is a frame, and the shelf is the drive.",
                 "mark": ["desk"],
                 "notes": [["top", "the desk: the buffer pool", "sand"]]},
                {"say": "The first count read 1,280 pages, and the second found them all.",
                 "voice": "The first count read one thousand two hundred eighty pages, and the second found them all.",
                 "mark": ["desk"], "move": [[DS, "req", 0, "back"]],
                 "notes": [["left", "shared read=1280, then hit=1280", "mint"]]},
                {"say": "Now the desk is full, and a new book comes. Which book goes back?",
                 "mark": ["shelf"], "move": [[DS, "req", 0, "back"]],
                 "notes": [["top", "a full pool: one page must leave", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: pins and dirty pages
            "part": 1,
            "title": "A hand on a book keeps it on the desk",
            "chips": ["`fetch` pins, `unpin(pageId, dirty)` lets go", "Pinned pages 0 and 1, then 1 and 2",
                      "A skipped `unpin`: no frame for the next miss"],
            "show": ["desk", "shelf", "ivy", "omar"],
            "links": {DT: "hide", TS: "hide", ND: "hide"},
            "beats": [
                {"say": "Ivy sends back the book that Omar still reads. Now he reads the wrong pages.",
                 "mark": ["omar"], "set": {"desk": {"books": books(("99", 0, ["bad"]), ("8", 2), ("9", 0), ("13", 1))}},
                 "move": [[DS, "back", 0], [DS, "req", 900, "back"]],
                 "notes": [["right", "page 99 in the frame of page 12", "danger"]]},
                {"say": "So each reader keeps a hand on the book. In the code, the hand is a pin, and a pinned frame never leaves.",
                 "mark": ["desk"], "set": {"desk": {"books": books(("12", 1, ["pin"]), ("8", 2), ("9", 0), ("13", 1))}},
                 "notes": [["top", "pin count above 0: never a victim", "mint"]]},
                {"say": "Ivy also writes in a book. That dirty book goes back to the shelf before its place is used again.",
                 "mark": ["desk"], "set": {"desk": {"books": books(("12", 1, ["pin"]), ("8", 2), ("9", 0), ("13", 1, ["dirty"]))}},
                 "move": [[DS, "back", 0]],
                 "notes": [["left", "dirty: written back once, when it leaves", "plain"]]},
                {"say": "A forgotten hand blocks its place. With a hand on each book, the next miss fails.",
                 "mark": ["desk"], "set": {"desk": {"books": books(("12", 1, ["pin"]), ("8", 2, ["pin"]), ("9", 0, ["pin"]), ("13", 1, ["pin"]))}},
                 "notes": [["top", "no unpinned buffers available", "danger"]]},
                {"say": "But most books have no hand. Which of them goes back?",
                 "mark": ["ivy"], "set": {"desk": {"books": books(("12", 1), ("8", 2, ["pin"]), ("9", 0), ("13", 1))}}},
            ],
        },
        {   # chapter 3, part 3: the clock sweep
            "part": 2,
            "title": "Paper tabs pick the book that goes back",
            "chips": ["Usage count 0 to 5, one lap of the hand", "Usage 2, then 3, then 5 after more scans",
                      "Exact LRU makes each read wait on one list"],
            "callout": ["insight", "Rule", "Each use adds a credit. Each lap takes one. The first unpinned frame at 0 leaves."],
            "show": ["desk", "shelf", "ivy", "omar"],
            "links": {DT: "hide", TS: "hide", ND: "hide"},
            "set": {"desk": {"books": books(("12", 1), ("8", 2, ["pin"]), ("9", 0), ("13", 1))}},
            "beats": [
                {"say": "A list by last use is exact. But each look rewrites one shared list, so each reader waits for it.",
                 "mark": ["ivy"],
                 "notes": [["top", "exact LRU: one list, one lock", "danger"]]},
                {"say": "So each book gets paper tabs. Each use adds a tab, up to 5.",
                 "voice": "So each book gets paper tabs. Each use adds a tab, up to five.",
                 "mark": ["desk"], "set": {"desk": {"books": books(("12", 1), ("8", 2, ["pin"]), ("9", 0), ("13", 1)), "hand": 0}},
                 "notes": [["top", "a tab: one credit of the usage count", "sand"]]},
                {"say": "For a free place, Ivy walks round the desk and takes one tab off each book. The first book with no tab goes back.",
                 "mark": ["desk"], "set": {"desk": {"books": books(("12", 0), ("8", 2, ["pin"]), ("9", 0), ("13", 1)), "hand": 2}},
                 "notes": [["left", "page 12: 1 tab, then 0", "plain"]]},
                {"say": "She skips each book with a hand. In the code, this is the clock sweep.",
                 "mark": ["desk"], "set": {"desk": {"books": books(("12", 0), ("8", 2, ["pin"]), ("42", 1), ("13", 1)), "hand": 2}},
                 "move": [[DS, "req", 0, "back"]],
                 "notes": [["left", "skip page 8, evict page 9", "mint"]]},
                {"say": "Busy books keep their tabs. Then Nina starts the nightly report, and it opens each book once.",
                 "mark": ["nina"], "add": ["nina"], "links": {ND: "solid"},
                 "set": {"desk": {"books": BUSY, "hand": 2}},
                 "notes": [["top", "14,857 of 16,384 frames at usage 0", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: sequential flooding, and the ring buffer
            "part": 3,
            "title": "A corner for books opened only once",
            "chips": ["Bulk-read strategy: a ring of 256 KB", "7,680 pages read, 94 left in the pool",
                      "A table under a quarter of the pool gets no ring"],
            "show": ["desk", "shelf", "ivy", "omar", "nina"],
            "links": {DT: "hide", TS: "hide"},
            "set": {"desk": {"books": BUSY, "hand": 2}},
            "beats": [
                {"say": "Nina's report reads `settlements`: 7,680 pages, each once.",
                 "voice": "Nina's report reads seven thousand six hundred eighty pages, each one time.",
                 "mark": ["nina"], "move": [[ND, "heavy", 0], [DS, "req", 300, "back"]],
                 "notes": [["left", "settlements: 7,680 pages", "plain"]]},
                {"say": "Each miss sends Ivy round the desk again, and after five laps the busiest book has no tabs.",
                 "mark": ["desk"], "set": {"desk": {"books": REPORT, "hand": 1}},
                 "notes": [["top", "the busy pages are gone: flooding", "danger"]]},
                {"say": "So a big scan gets its own corner. In the code, that is a ring buffer of 256 KB.",
                 "voice": "So a big scan gets its own corner. In the code, that is a ring buffer of two hundred fifty-six kilobytes.",
                 "mark": ["desk"], "set": {"desk": {"books": BUSY, "hand": 2, "corner": 3}},
                 "move": [[ND, "heavy", 0]],
                 "notes": [["top", "the corner: a ring for one big scan", "sand"]]},
                {"say": "After the scan, 94 report pages stayed, and all 1,280 pages of `payments` were still there.",
                 "voice": "After the scan, ninety-four report pages stayed, and all one thousand two hundred eighty payment pages were still there.",
                 "mark": ["desk"], "set": {"desk": {"books": BUSY, "hand": 2, "corner": 3}},
                 "notes": [["left", "settlements 94, payments 1,280", "mint"]]},
                {"say": "But the first 1,280 reads took only 0.119 ms. Where did they come from?",
                 "voice": "But the first reads took only zero point one one nine milliseconds. Where did they come from?",
                 "mark": ["shelf"], "set": {"desk": {"books": BUSY, "hand": 2, "corner": 3}}},
            ],
        },
        {   # chapter 5, part 5: two caches and asynchronous reads; back to the first scene
            "part": 4,
            "title": "Two caches, and helpers who read ahead",
            "chips": ["`shared_buffers` near 25% of RAM; `io_method`", "worker: I/O Timings 44 to 206 ms; sync: 179 to 267",
                      "EXPLAIN counts only the wait of the backend"],
            "callout": ["warn", "Rule", "Read I/O Timings before you call the drive slow."],
            "show": ["desk", "shelf", "ivy", "omar", "table"],
            "links": {DS: "hide", ND: "hide"},
            "set": {"desk": {"books": BUSY, "hand": 2, "corner": 3}},
            "beats": [
                {"say": "A table by the door keeps the books fetched last: the page cache of the kernel.",
                 "mark": ["table"], "move": [[TS, "req", 0, "back"], [DT, "req", 900, "back"]],
                 "notes": [["right", "the table: the page cache", "sand"]]},
                {"say": "So a `shared read` can come from memory. Give the pool about 25% of RAM, and not over 40%.",
                 "voice": "So a shared read can come from memory. Give the pool about twenty-five percent of memory, and not over forty.",
                 "mark": ["desk"], "move": [[DT, "req", 0, "back"]],
                 "notes": [["right", "shared_buffers: start near 25% of RAM", "mint"]]},
                {"say": "PostgreSQL 18 adds three helpers who fetch books before Ivy asks. In the code, these are the I/O workers.",
                 "voice": "Postgres eighteen adds three helpers who fetch books before Ivy asks. In the code, these are the I O workers.",
                 "mark": ["helpers"], "add": ["helpers"], "set": {"helpers": {"people": ["wait", "wait", "wait"]}},
                 "notes": [["right", "io_method = worker, io_workers = 3", "plain"]]},
                {"say": "EXPLAIN now shows only Ivy's own wait, so read its `I/O Timings` with care.",
                 "voice": "Explain now shows only Ivy's own wait, so read its timings with care.",
                 "mark": ["ivy"], "set": {"helpers": {"people": ["wait", "wait", "wait"]}},
                 "notes": [["left", "worker 44 to 206 ms; sync 179 to 267", "plain"]]},
                {"say": "Next morning, the busy books are still on the desk. Before you blame your drive, what does EXPLAIN say?",
                 "voice": "Next morning, the busy books are still on the desk. Before you blame your drive, what does explain say?",
                 "mark": ["desk"], "set": {"helpers": {"people": ["idle", "idle", "idle"]}},
                 "notes": [["left", "read I/O Timings first", "mint"]]},
            ],
        },
    ],
}
