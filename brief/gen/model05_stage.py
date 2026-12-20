"""The stage of lesson model-05: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of your payment service, with 50 million payments. Nina keeps one statement for each
   account, its lines newest first. Your app asks for the payments of A-1001 from this morning.
2. The people: Nina keeps the statements (a node), Ben keeps a copy at the next desk (a replica, and the payouts of
   shop M-0042), and Omar runs your app (the client, the payout worker, the retries).
3. The stake: the answer must come from one sheet of 50 million payments, and a question that skips a column of the
   key gets a refusal.
4. The search: one statement from near. A change is a new line with a time, and nothing is rubbed out.
5. The first fix: erase the line of a cancelled payment. It fails: Ben was away, and repair copies the row back.
6. The turn: write a void line (a tombstone) that wins each merge. The limit: void lines stay 10 days, so a queue in
   one sheet steps over 1,990 of them and fails past 100,000; a question with no account reads each sheet; two
   retries both win a plain insert.
7. The return: the next morning A-1001 still reads from one sheet, the payout read starts after the last paid id, and a
   key claim uses IF NOT EXISTS. In your code: which table deletes rows from one partition?

The picture is the analogy of the lesson (brief/retrofit/model-05.md): the statement of one bank account is a
partition, a correction is a new dated line, a cancel is a void line (a tombstone). Nina's notebook is the commit log,
the same "notebook on disk" that the course uses for the write-ahead log. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The statement of A-1001 is at the back of the centre
line and Omar at the front. Nina and Ben are a mirror pair, left and right, with links to the statement along u = -7
and v = 7, and to Omar along v = -6 and u = 6. Nina's notebook and Ben's payout sheet are a mirror pair in front of
the desks, and the two index cards are a mirror pair at the far left and the far right.
"""

O_N, O_B, S_N, S_B = "on", "ob", "sn", "sb"     # Omar to Nina, Omar to Ben, the statement to Nina, to Ben

LINES = ["line", "line", "line", "line", "line"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office of a bank. A paper statement on a board stands at the back of the centre line. "
           "Nina sits at a desk on the left, with a notebook behind her. Ben sits at a desk on the right, with a "
           "second sheet behind him. Omar, who runs the app, stands at the front between them.",
    "legend": [["a request of the app", "req"], ["an answer", "back"], ["a copy between the nodes", "msg"],
               ["a refused request", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 500]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -96], "phone": [0, 220]},
        "right": {"wide": [218, -96], "phone": [0, 251]},
    },
    "things": {
        "stmt": {"kind": "LineSheet", "at": [-7, 7], "phone": [-5, 5], "name": "A-1001 statement", "tag": "over",
                 "opts": {"title": "A-1001", "lines": LINES}},
        "nina": {"kind": "ServiceDesk", "at": [-7, -6], "phone": [-5, -3], "name": "Nina, node",
                 "opts": {"sign": "node A", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "ServiceDesk", "at": [6, 7], "phone": [3, 5], "name": "Ben, copy",
                "opts": {"sign": "node C", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "omar": {"kind": "Person", "at": [6, -6], "phone": [3, -3], "name": "Omar, app",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "book": {"kind": "Ledger", "at": [-8, -11], "phone": None, "name": "Commit log",
                 "opts": {"rows": 4, "fresh": False}},
        "pay": {"kind": "LineSheet", "at": [11, 8], "phone": [9, -2], "name": "M-0042 payouts",
                "opts": {"title": "payouts", "lines": ["line"] * 6}},
        "idxn": {"kind": "NoteCard", "at": [-17, -4], "phone": None, "name": "Index A", "tag": "over",
                 "opts": {"title": "FAILED", "rows": ["pay-81720", "", ""]}},
        "idxb": {"kind": "NoteCard", "at": [4, 17], "phone": None, "name": "Index C", "tag": "over",
                 "opts": {"title": "FAILED", "rows": ["pay-81724", "", ""]}},
    },
    "links": {
        O_N: ["omar", "nina", {"heads": "both"}],
        O_B: ["omar", "ben", {"heads": "both"}],
        S_N: ["stmt", "nina", {"heads": "both"}],
        S_B: ["stmt", "ben", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: one account, one sorted sheet
            "part": 0,
            "title": "One account is one sorted sheet, and the key is the way in",
            "chips": ["Partition key `account_id`", "The token picks the nodes",
                      "A query that skips a key column is refused"],
            "show": ["stmt", "nina", "ben", "omar", "book", "pay"],
            "beats": [
                {"say": "Your service keeps 50 million payments. The app wants the payments of `A-1001` from this morning.",
                 "voice": "Your service keeps fifty million payments. The app wants the payments of A one thousand one from this morning.",
                 "mark": ["omar"], "move": [[O_N, "req", 0]],
                 "notes": [["top", "the newest payments of A-1001", "sand"]]},
                {"say": "Nina keeps one statement for each account, sorted by date, newest first.",
                 "mark": ["stmt"],
                 "notes": [["top", "one statement: one partition", "sand"]]},
                {"say": "In the code, `account_id` is the partition key. Its hash, the token, picks the nodes.",
                 "voice": "In the code, the account ID is the partition key. Its hash, the token, picks the nodes.",
                 "mark": ["nina", "ben"],
                 "notes": [["left", "Nina: a node", "sand"], ["right", "Ben: a node with a copy", "sand"]]},
                {"say": "So a time window is one slice of one sheet, read from its first line to its last.",
                 "mark": ["stmt"], "move": [[S_N, "back", 0], [O_N, "back", 900, "back"]]},
                {"say": "A query on the payment id alone skips the date, so Cassandra refuses it. How does a new line get in?",
                 "mark": ["nina"], "move": [[O_N, "kill", 0]],
                 "notes": [["left", "payment_id cannot be restricted", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: every write adds
            "part": 1,
            "title": "A change is a new dated line, and the old line stays",
            "chips": ["`UPDATE` of one cell", "Commit log, memtable, SSTable",
                      "Last write wins, with no error"],
            "show": ["stmt", "nina", "ben", "omar", "book", "pay"],
            "beats": [
                {"say": "Omar captures the new payment `pay-81723`. Nina reads nothing first, and adds a line with a time on it.",
                 "voice": "Omar captures the new payment. Nina reads nothing first, and adds a line with a time on it.",
                 "mark": ["omar"], "move": [[O_N, "req", 0]]},
                {"say": "Nina writes it in a notebook first, so it survives a crash. In the code, that is the commit log.",
                 "mark": ["book"], "set": {"book": {"rows": 5, "fresh": True}},
                 "notes": [["left", "the commit log: the notebook", "sand"]]},
                {"say": "Then the line goes to the memtable, and later to a sheet on disk that never changes.",
                 "mark": ["stmt"], "set": {"stmt": {"lines": LINES + ["new"], "pages": 1}},
                 "move": [[S_N, "req", 0, "back"]],
                 "notes": [["right", "flush: a sheet on disk, an SSTable", "plain"]]},
                {"say": "So the row is in pieces: `nb-1` says AUTHORIZED, and `nb-2` says CAPTURED. The higher write time wins.",
                 "voice": "So the row is in pieces: one file says authorized, and one says captured. The higher write time wins.",
                 "mark": ["stmt"], "set": {"stmt": {"lines": LINES + ["new"], "pages": 2}},
                 "notes": [["right", "two pieces: the newer time wins", "plain"]]},
                {"say": "Compaction merges the pieces into one file, `nb-3`. But what does Nina write for a cancelled payment?",
                 "voice": "Compaction merges the pieces into one file. But what does Nina write for a cancelled payment?",
                 "mark": ["stmt"], "set": {"stmt": {"lines": LINES + ["line"], "pages": 0}},
                 "notes": [["top", "compaction: one file, nb-3", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: the erase fails, the void line works
            "part": 2,
            "title": "An erased line comes back, so a delete writes a void line",
            "chips": ["`DELETE` of `pay-81655`", "A tombstone, kept 10 days", "A node down over 10 days brings rows back"],
            "callout": ["insight", "Rule", "A delete is a write. Repair each node more often than every 10 days."],
            "show": ["stmt", "nina", "ben", "omar", "book", "pay"],
            "set": {"stmt": {"lines": LINES + ["line"]}},
            "beats": [
                {"say": "The test payment `pay-81655` must go. Ben keeps a copy, and Ben is away for an hour.",
                 "voice": "One test payment must go. Ben keeps a copy, and Ben is away for an hour.",
                 "mark": ["ben"], "set": {"ben": {"sleep": True}},
                 "notes": [["top", "Ben: down for an hour", "danger"]]},
                {"say": "First, Nina erases the line. When Ben comes back, repair copies the row back to Nina.",
                 "mark": ["stmt"], "set": {"stmt": {"lines": LINES + ["torn"]}, "ben": {"sleep": False}},
                 "move": [[S_B, "msg", 600, "back"]],
                 "notes": [["top", "an erase: repair copies the row back", "danger"]]},
                {"say": "So Nina writes a void line, with a time. In the code, that is a tombstone, and it wins each merge.",
                 "mark": ["stmt"], "set": {"stmt": {"lines": LINES + ["crossed"]}},
                 "notes": [["top", "Read 4 live rows and 1 tombstone cells", "plain"]]},
                {"say": "Now repair copies the void line to Ben. After 10 days, compaction may drop it.",
                 "voice": "Now repair copies the void line to Ben. After ten days, compaction may drop it.",
                 "mark": ["ben"], "set": {"stmt": {"lines": LINES + ["crossed"]}}, "move": [[S_B, "msg", 0]],
                 "notes": [["right", "gc_grace_seconds = 864000", "plain"]]},
                {"say": "A key with a TTL also ends as a tombstone. What happens when void lines pile up?",
                 "voice": "A key with a time to live also ends as a tombstone. What happens when void lines pile up?",
                 "mark": ["stmt"], "set": {"stmt": {"lines": LINES + ["crossed"]}},
                 "notes": [["top", "an expired cell is a tombstone too", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the queue in one sheet
            "part": 3,
            "title": "A queue in one sheet steps over 1,990 void lines to read 10",
            "chips": ["`payout_queue`: one partition for shop `M-0042`", "1,990 tombstone cells for 10 live rows",
                      "Past 100,000 tombstones, the read fails"],
            "callout": ["warn", "Rule", "Do not use one partition as a queue."],
            "show": ["stmt", "nina", "ben", "omar", "book", "pay"],
            "set": {"stmt": {"lines": LINES + ["crossed"]}},
            "beats": [
                {"say": "Ben keeps the payouts of shop `M-0042` on one sheet. Omar deletes each paid line and asks for the next 10.",
                 "voice": "Ben keeps the payouts of one shop on one sheet. Omar deletes each paid line and asks for the next ten.",
                 "mark": ["pay"], "move": [[O_B, "req", 0]]},
                {"say": "The demo deletes 1,990 of 2,000 payouts. The read of the next 10 steps over each void line.",
                 "voice": "The demo deletes all but ten of two thousand payouts. The read of the next ten steps over each void line.",
                 "mark": ["pay"], "set": {"pay": {"lines": ["crossed"] * 5 + ["line"]}},
                 "notes": [["right", "10 live rows, 1990 tombstone cells", "danger"]]},
                {"say": "Past 100,000, the read fails, with no error at write time. That is a tombstone storm.",
                 "voice": "Past one hundred thousand, the read fails, with no error at write time. That is a tombstone storm.",
                 "mark": ["ben"], "set": {"pay": {"lines": ["crossed"] * 6}}, "move": [[O_B, "kill", 0]],
                 "notes": [["right", "Scanned over 100001 tombstones", "danger"]]},
                {"say": "The fix: Omar keeps the last paid id and asks for `payout_id > 1989`. The trace shows 0 tombstones.",
                 "voice": "The fix: Omar keeps the last paid ID and asks for the payouts after it. The trace shows zero tombstones.",
                 "mark": ["pay"], "set": {"pay": {"lines": ["skip"] * 5 + ["line"]}},
                 "move": [[O_B, "req", 0], [O_B, "back", 1200, "back"]],
                 "notes": [["right", "10 live rows and 0 tombstone cells", "mint"]]},
                {"say": "Then support wants each FAILED payment of any account.",
                 "voice": "Then support wants each failed payment of any account.",
                 "mark": ["omar"]},
            ],
        },
        {   # chapter 5, part 5: a question with no account
            "part": 4,
            "title": "A question with no account reads each sheet, and an index helps",
            "chips": ["`ALLOW FILTERING`, then `USING 'sai'`", "6 rows read for 2 results, then 2 for 2",
                      "Each node is still asked: 17 ranges"],
            "show": ["stmt", "nina", "ben", "omar", "book", "pay"],
            "set": {"stmt": {"lines": LINES + ["crossed"]}, "pay": {"lines": ["skip"] * 5 + ["line"]}},
            "beats": [
                {"say": "No sheet is sorted by status. So Cassandra refuses the plain query, and asks for ALLOW FILTERING.",
                 "voice": "No sheet is sorted by status. So Cassandra refuses the plain query, and asks for allow filtering.",
                 "mark": ["nina"], "move": [[O_N, "kill", 0]]},
                {"say": "With ALLOW FILTERING, each node reads each sheet from start to end. It reads 6 rows to return 2.",
                 "voice": "With allow filtering, each node reads each sheet from start to end. It reads six rows to return two.",
                 "mark": ["nina", "ben"], "move": [[O_N, "req", 0], [O_B, "req", 0], [O_N, "back", 1400, "back"],
                                                   [O_B, "back", 1400, "back"]],
                 "notes": [["top", "a full scan: 6 live rows for 2", "danger"]]},
                {"say": "Then each node writes an index of its own sheets. In the code, that is a storage-attached index.",
                 "mark": ["idxn", "idxb"], "add": ["idxn", "idxb"],
                 "notes": [["top", "an index at each node, next to its data", "plain"]]},
                {"say": "The same query now reads 2 rows for 2. But Omar still asks each node, because any node can hold one.",
                 "voice": "The same query now reads two rows for two. But Omar still asks each node, because any node can hold one.",
                 "mark": ["omar"], "move": [[O_N, "req", 0], [O_B, "req", 0], [O_N, "back", 1200, "back"],
                                            [O_B, "back", 1200, "back"]],
                 "notes": [["top", "still 17 ranges: each node", "plain"]]},
                {"say": "So a frequent question gets its own table. Then a client retries a payment.",
                 "mark": ["omar"], "remove": ["idxn", "idxb"]},
            ],
        },
        {   # chapter 6, part 6: one claim of one key; back to the first scene
            "part": 5,
            "title": "Two retries claim one key, and only the first claim wins",
            "chips": ["`INSERT ... IF NOT EXISTS`", "`True`, then `False` with `pay-81723`",
                      "Paxos adds round trips between replicas"],
            "show": ["stmt", "nina", "ben", "omar", "book", "pay"] ,
            "set": {"stmt": {"lines": LINES + ["crossed"]}, "pay": {"lines": ["skip"] * 5 + ["line"]}},
            "beats": [
                {"say": "Two requests with the key `idem-7f3a` arrive at the same moment. A plain insert lets both succeed.",
                 "voice": "Two requests with the same idempotency key arrive at the same moment. A plain insert lets both succeed.",
                 "mark": ["omar"], "move": [[O_N, "req", 0], [O_B, "req", 200]],
                 "notes": [["top", "two plain inserts: no error", "danger"]]},
                {"say": "With IF NOT EXISTS, the nodes first agree, with a round of Paxos, that the key is absent.",
                 "voice": "With if not exists, the nodes first agree, with a round of Paxos, that the key is absent.",
                 "mark": ["nina", "ben"], "move": [[S_N, "msg", 0, "back"], [S_B, "msg", 0, "back"]]},
                {"say": "The first claim returns True. The second returns False, with the winner `pay-81723`.",
                 "voice": "The first claim returns true. The second returns false, with the payment of the winner.",
                 "mark": ["nina", "ben"],
                 "move": [[O_N, "back", 0, "back"], [O_B, "back", 300, "back"]],
                 "notes": [["top", "[applied] False: pay-81723", "mint"]]},
                {"say": "So the late retry returns the first result. Paxos costs round trips, so keep it for claims.",
                 "mark": ["omar"]},
                {"say": "Next morning, `A-1001` still reads from one sheet. Which table in your code deletes rows from one partition?",
                 "voice": "Next morning, A one thousand one still reads from one sheet. Which table in your code deletes rows from one partition?",
                 "mark": ["stmt"],
                 "notes": [["top", "which table deletes from one partition?", "mint"]]},
            ],
        },
    ],
}
