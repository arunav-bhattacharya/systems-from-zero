"""The stage of lesson stream-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/stream05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop at the rush, with a tab for each regular on the whiteboard by the till. The tabs are
   money, so each one must be right.
2. The people: Anna, who adds each payment to its tab (a task), and Ben, who keeps a second board (a standby, then a
   second task).
3. The stake: the board is the only copy of each tab, and somebody can wipe it (a lost disk).
4. The search: one tab, from near: four payments are four lines, and the board keeps only the last total.
5. The first fix: copy a wiped board back from the notebook by the door, and read on from the last mark in the till
   roll. The copy reads 1,000 lines for 10 tabs, and with a mark only each 30 seconds, the lost seconds count twice.
6. The turn: key each payment by the tab that it adds to, close a window by the newest stamp that Anna saw, and
   commit the tab, the notebook line and the mark together (exactly_once_v2). The limit: a call to a bank from the
   board can still run twice, and a quiet board never closes its last windows.
7. The return: the next morning the board is wiped again, and each tab comes back with no double count. In your code:
   is exactly_once_v2 set for each table of money?

The picture is the analogy of the lesson (brief/retrofit/stream-05.md): the whiteboard by the till of store-12 (a
table kept up to date from events) and the notebook by the door of store-06 (the log that rebuilds the board). Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The places are nine cells apart (seven on the phone, six to the till and to Ben),
as in cache-09. Anna stands in the centre. The board (right) and the notebook (left) behind her are a mirror pair, each
with a link to her. The window tally stands on the centre line at the back, in the chapter on windows only. The till
(front left) and Ben's board (front right), eleven cells from Anna, are a second mirror pair, each with a link to her.
The bin stands at the front on the centre line, eight cells out, in the chapter on windows only.
"""

A_B, A_N, T_A, A_R = "ab", "an", "ta", "ar"   # Anna to the board, Anna to the notebook, the till to Anna, Anna to Ben

BASE = ["anna", "board", "book", "till"]
TWO = ["1 75.00", "2 50.00", "", ""]
TEN = ["0 -3000", "", "", ""]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. Anna stands in the centre. Behind her, the whiteboard with a tab for each regular "
           "stands on the right, and the notebook by the door lies on the left. The till stands at the front left. "
           "Later, Ben's second board stands at the front right. A paper tally of one window stands at the back, and a "
           "bin stands at the front.",
    "legend": [["a payment", "req"], ["a change of a tab", "write"], ["a copy back from the notebook", "heavy"],
               ["a trip through a topic", "msg"]],
    "view": {"wide": [-350, -214, 700, 416], "phone": [-170, -234, 340, 492]},
    "slots": {
        "top": {"wide": [0, -190], "phone": [0, -210]},
        "left": {"wide": [-236, 178], "phone": [0, 200]},
        "right": {"wide": [236, 178], "phone": [0, 228]},
    },
    "things": {
        "anna": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Anna",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "board": {"kind": "WallBoard", "at": [0, 9], "phone": [0, 7], "name": "Whiteboard: tabs", "tag": "over",
                  "opts": {"rows": TWO}},
        "book": {"kind": "Ledger", "at": [-9, 0], "phone": [-7, 0], "name": "Notebook", "tag": "over",
                 "opts": {"rows": 0, "fresh": False}},
        "tally": {"kind": "Tally", "at": [-9, 9], "phone": [-7, 7], "name": "acct-7, 10:00", "tag": "over",
                  "opts": {"total": "0", "marks": 0}},
        "till": {"kind": "Till", "at": [0, -11], "phone": [0, -6], "name": "Till: payments"},
        "ben": {"kind": "ServiceDesk", "at": [11, 0], "phone": [6, 0], "name": "Ben's board",
                "opts": {"sign": "standby", "skin": "deep", "hair": "#1f1a17", "shirt": "blue"}},
        "bin": {"kind": "Bin", "at": [8, -8], "phone": [8, -8], "name": "Bin"},
    },
    "links": {
        A_B: ["anna", "board", {"heads": "end"}],
        A_N: ["anna", "book", {"heads": "end"}],
        T_A: ["till", "anna", {"heads": "end"}],
        A_R: ["anna", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a table is a stream folded by key (the stake)
            "part": 0,
            "title": "Four payments fold into two tabs",
            "chips": ["`groupByKey()`, then `aggregate(...)`", "4 payments: 4 updates, 2 rows",
                      "With the cache on, updates can merge"],
            "show": BASE,
            "set": {"board": {"rows": ["", "", "", ""]}, "book": {"rows": 0, "fresh": False}},
            "links": {A_N: "hide"},
            "beats": [
                {"say": "Your coffee shop keeps a tab for each regular on the whiteboard by the till. Each tab is money.",
                 "mark": ["board"],
                 "notes": [["top", "the whiteboard: a table of balances", "sand"]]},
                {"say": "Four payments come in for two accounts, and Anna adds each one to its tab.",
                 "mark": ["anna"], "set": {"board": {"rows": TWO}},
                 "move": [[T_A, "req", 0], [T_A, "req", 500], [T_A, "req", 1000], [T_A, "req", 1500],
                          [A_B, "write", 400], [A_B, "write", 900], [A_B, "write", 1400], [A_B, "write", 1900]],
                 "notes": [["left", "each payment: an event", "plain"]]},
                {"say": "The board keeps two rows, `acct-1` at 75.00 and `acct-2` at 50.00. Each change also goes out, so we get 4 updates.",
                 "voice": "The board keeps two rows, account one at seventy-five and account two at fifty. Each change also goes out, so we get four updates.",
                 "mark": ["board"],
                 "notes": [["right", "4 records on balances, 2 rows", "mint"]]},
                {"say": "In the code, the payments are a `KStream`, and the board is a `KTable`.",
                 "voice": "In the code, the payments are a K stream, and the board is a K table.",
                 "mark": ["board"],
                 "notes": [["top", "aggregate folds the stream into a table", "plain"]]},
                {"say": "But the board is the only copy of each tab. What if somebody wipes it?",
                 "mark": ["board"],
                 "notes": [["top", "one copy of the money", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the store is local, the changelog is not
            "part": 1,
            "title": "The notebook brings a wiped board back",
            "chips": ["A RocksDB store and its `-changelog` topic", "Run 2 restored 1,000 records, not 10",
                      "The restore time grows with the changelog"],
            "show": BASE + ["ben"],
            "set": {"board": {"rows": TWO}, "book": {"rows": 4, "fresh": False}, "ben": {"sign": "standby"}},
            "links": {A_R: "hide"},
            "beats": [
                {"say": "So before Anna changes a tab, she writes the new total in the notebook by the door.",
                 "mark": ["book"], "set": {"book": {"rows": 5, "fresh": True}},
                 "move": [[A_B, "write", 0], [A_N, "write", 300]],
                 "notes": [["top", "the notebook: the changelog topic", "sand"]]},
                {"say": "In the code, the board is a RocksDB store on disk. The notebook is a changelog topic.",
                 "voice": "In the code, the board is a Rocks D B store on disk. The notebook is a changelog topic.",
                 "mark": ["board"],
                 "notes": [["left", "cleanup.policy=compact", "plain"]]},
                {"say": "Then the disk dies, and the board is wiped. Anna copies the totals back before the next payment.",
                 "mark": ["book"], "set": {"board": {"rows": TEN}},
                 "move": [[A_N, "heavy", 0, "back"]],
                 "notes": [["top", "restore first, then read payments", "plain"]]},
                {"say": "For 10 tabs, she read 1,000 lines, not 10. A young notebook keeps each old line.",
                 "voice": "For ten tabs, she read one thousand lines, not ten. A young notebook keeps each old line.",
                 "mark": ["book"],
                 "notes": [["left", "the active segment is not compacted", "danger"]]},
                {"say": "Ben can keep a warm copy: a standby. But the rush grows past one board.",
                 "mark": ["ben"],
                 "notes": [["right", "num.standby.replicas: 0 by default", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: key the input by what you add up
            "part": 2,
            "title": "A new key sends each payment on a trip",
            "chips": ["`groupBy(...)` with a new key", "Two sub-topologies and `balances-repartition`",
                      "One more write and read for each record"],
            "show": BASE + ["ben"],
            "set": {"board": {"rows": TWO}, "book": {"rows": 5, "fresh": False}, "ben": {"sign": "task 2"}},
            "beats": [
                {"say": "Now Ben keeps a second board. Each of them owns the tabs of one partition.",
                 "mark": ["anna", "ben"], "move": [[T_A, "req", 0]],
                 "notes": [["right", "Ben: the second task", "sand"]]},
                {"say": "In the code, each clerk is a task. Kafka Streams makes one task for each input partition.",
                 "mark": ["ben"],
                 "notes": [["top", "a task: one partition, its store part", "plain"]]},
                {"say": "Then the owner wants totals by the first four letters of each account. Ben can own the new key.",
                 "mark": ["anna"],
                 "notes": [["top", "groupBy always repartitions", "plain"]]},
                {"say": "So each payment takes a trip through a topic in Kafka, to the clerk of its new key.",
                 "mark": ["ben"], "move": [[A_R, "msg", 0], [A_R, "msg", 600]],
                 "notes": [["right", "balances-repartition", "danger"]]},
                {"say": "Key the input by what you add up, and nothing moves. Now Anna wants an alarm for a stolen card.",
                 "mark": ["anna"],
                 "notes": [["top", "groupByKey: no repartition topic", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: stream time closes a window
            "part": 3,
            "title": "Another tab's debit closes the window",
            "chips": ["`ofSizeAndGrace`: 1 minute, 30 s of grace", "Debit 6 counts, and debit 8 is dropped",
                      "A quiet task never closes its windows"],
            "callout": ["insight", "Rule", "Stream time belongs to the task, not to the key."],
            "show": BASE + ["tally"],
            "set": {"board": {"rows": TWO}, "book": {"rows": 5, "fresh": False}, "tally": {"total": "0", "marks": 0}},
            "beats": [
                {"say": "More than 3 debits in one minute means a stolen card. Debit 4 of `acct-7` raises the alarm.",
                 "voice": "More than three debits in one minute means a stolen card. Debit four of account seven raises the alarm.",
                 "mark": ["tally"], "set": {"tally": {"total": "4", "marks": 4}},
                 "move": [[T_A, "req", 0], [T_A, "req", 400], [T_A, "req", 800], [T_A, "req", 1200]],
                 "notes": [["top", "ALERT 4 debits", "danger"]]},
                {"say": "Her clock is the newest stamp so far. She closes the 10:00 window 30 seconds after its end.",
                 "voice": "Her clock is the newest stamp so far. She closes the ten o'clock window thirty seconds after its end.",
                 "mark": ["anna"],
                 "notes": [["top", "stream time: the largest timestamp", "plain"]]},
                {"say": "Late debit 6 still counts, inside the grace. Then a debit of `acct-3` moves her clock to 10:01:45.",
                 "voice": "Late debit six still counts, inside the grace. Then a debit of account three moves her clock past the grace.",
                 "mark": ["tally"], "set": {"tally": {"total": "5", "marks": 5}}, "move": [[T_A, "req", 0], [T_A, "req", 900]],
                 "notes": [["left", "debit 6: count 5", "plain"]]},
                {"say": "So late debit 8 goes in the bin. A debit of another tab closed the window.",
                 "voice": "So late debit eight goes in the bin. A debit of another tab closed the window.",
                 "mark": ["bin"], "add": ["bin"], "set": {"bin": {"ticket": "8"}}, "move": [[T_A, "req", 0]],
                 "notes": [["right", "dropped-records-total = 1.0", "danger"]]},
                {"say": "In the code, her clock is stream time. And what if Anna faints?",
                 "mark": ["anna"],
                 "notes": [["top", "no records: the last windows stay open", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: exactly-once for a table of money; back to the first scene
            "part": 4,
            "title": "Tab, line and mark commit together",
            "chips": ["A transactional producer for each thread", "Run 2 restored offsets 0 to 1001",
                      "A call to a bank can still run twice"],
            "callout": ["warn", "Rule", "Set exactly_once_v2 for a table of money."],
            "show": BASE,
            "set": {"board": {"rows": TWO, "torn": False}, "book": {"rows": 5, "fresh": False}},
            "beats": [
                {"say": "By default, Anna marks her place each 30 seconds. Each tab change reaches the notebook first.",
                 "voice": "By default, Anna marks her place each thirty seconds. Each tab change reaches the notebook first.",
                 "mark": ["till"], "move": [[A_N, "write", 0]],
                 "notes": [["left", "at_least_once: commit each 30 s", "plain"]]},
                {"say": "Then Anna faints, and the new board comes back from the notebook with the last seconds.",
                 "mark": ["book"], "dim": ["anna"], "set": {"board": {"rows": ["", "", "", ""]}},
                 "move": [[A_N, "heavy", 0, "back"]]},
                {"say": "She reads the same payments again from her old mark, and adds them twice. KIP-129 gives this risk.",
                 "voice": "She reads the same payments again from her old mark, and adds them twice. A Kafka design note gives this risk.",
                 "mark": ["board"], "set": {"board": {"rows": TWO, "torn": True}}, "move": [[T_A, "req", 0], [A_B, "write", 500]],
                 "notes": [["top", "a double count, from the KIP", "danger"]]},
                {"say": "So the tab, the notebook line and the mark commit together. That is `exactly_once_v2`.",
                 "voice": "So the tab, the notebook line and the mark commit together. That is exactly once version two.",
                 "mark": ["book"], "set": {"book": {"rows": 6, "fresh": True}, "board": {"torn": False}},
                 "move": [[A_B, "write", 0], [A_N, "write", 0]],
                 "notes": [["left", "offsets 0 to 1001: one commit marker", "mint"]]},
                {"say": "Next morning, the board is wiped again, and no tab counts twice. Is your money table exactly-once?",
                 "mark": ["board"],
                 "notes": [["top", "is exactly_once_v2 set in your code?", "mint"]]},
            ],
        },
    ],
}
