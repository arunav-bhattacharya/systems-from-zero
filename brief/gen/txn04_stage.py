"""The stage of lesson txn-04: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/txn04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop at closing time. You add up all the wallets on the shared paper tally, and the shop still sells.
2. The people: Anna and Ben, the two cashiers who share the tally. You are the auditor.
3. The stake: with one line for each wallet, you stop all sales while you count, or your total is wrong.
4. The search: one line of the tally, from near: what a change leaves behind, and which lines you read.
5. The first fix: nobody rubs out a line. A change crosses out the old line with its sale number and writes a new line.
   Readers never wait, but two writers of one line still take turns, and the paper fills up.
6. The turn: your list of open sales tells you which lines to skip, and VACUUM bins a dead line only when no open list
   can need it. The limit: one open count stops VACUUM, and the file never shrinks; InnoDB moves the cost to the old
   reader with an undo log.
7. The return: the next evening, you count, commit at once, and the tally stays small. In your code: which transaction
   stays open too long?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the paper tally that two cashiers share
(JVM Workbench), with one rule: nobody rubs out a line. A version is a crossed-out line, a snapshot is your list of open
sales, and the undo log is a drawer of old values (a filing cabinet; the notebook is the write-ahead log in this course). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The tally and you are on the centre line, Anna and Ben
are a mirror pair with links along u = -4 and v = 4 to the tally, and the bin (VACUUM) and the cabinet (the undo log
of InnoDB) are a mirror pair at the front, with no link.
"""

A_T, B_T = "at", "bt"     # Anna to the tally, Ben to the tally

FRESH = ["line", "line", "line", "free", "free", "free"]     # three wallets of 50000 cents

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor. A paper tally on a board stands at the back. Anna on the left and Ben on the right "
           "face it as a mirror pair. You stand at the front with your list. A waste bin and a filing cabinet stand "
           "at the front as a mirror pair.",
    "legend": [["a change to the tally", "write"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 98]},
        "right": {"wide": [218, -72], "phone": [0, 129]},
    },
    "things": {
        "tally": {"kind": "LineSheet", "at": [-4, 4], "phone": [-9, 9], "name": "The shared tally", "tag": "over",
                  "opts": {"title": "Tally", "lines": FRESH}},
        "you": {"kind": "Person", "at": [5, -5], "phone": [0, 0], "name": "You",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "book", "skin": "medium",
                         "hair": "#3b2a20"}},
        "anna": {"kind": "Person", "at": [-4, -8], "phone": [-9, 0], "name": "Anna",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#a0703c", "bun": True}},
        "ben": {"kind": "Person", "at": [8, 4], "phone": [0, 9], "name": "Ben",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "glasses": True}},
        "bin": {"kind": "Bin", "at": [1, -6], "phone": [-1, -6], "name": "VACUUM"},
        "undo": {"kind": "Cabinet", "at": [6, -1], "phone": [6, 1], "name": "Undo log", "opts": {}},
    },
    "links": {
        A_T: ["anna", "tally", {"heads": "end"}],
        B_T: ["ben", "tally", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one copy blocks or miscounts; nobody rubs out a line
            "part": 0,
            "title": "Anna crosses out the old line, and you still read 50000",
            "chips": ["`UPDATE` writes a new tuple and keeps the old one", "Page 0 holds four tuples for three rows",
                      "Dead tuples stay on the page"],
            "show": ["tally", "you", "anna", "ben"],
            "beats": [
                {"say": "At closing time, you add up the wallets on the tally, while Anna and Ben sell.",
                 "mark": ["you"],
                 "notes": [["top", "three wallets of 50000 cents", "sand"]]},
                {"say": "With one line for each wallet, you stop all sales, or you count wrong.",
                 "mark": ["tally"],
                 "notes": [["top", "one copy: you block, or you miscount", "danger"]]},
                {"say": "So the shop has one rule: nobody rubs out a line. Anna takes 2500 from wallet 2.",
                 "voice": "So the shop has one rule: nobody rubs out a line. Anna takes two thousand five hundred from wallet two.",
                 "mark": ["anna"], "move": [[A_T, "write", 0]],
                 "notes": [["left", "Anna: sale 858", "sand"]]},
                {"say": "She crosses out the old line and writes a new one. You still read 50000.",
                 "voice": "She crosses out the old line and writes a new one. You still read fifty thousand.",
                 "mark": ["tally"], "set": {"tally": {"lines": ["line", "crossed", "line", "new", "free", "free"]}},
                 "notes": [["top", "you read the old line, with no wait", "mint"]]},
                {"say": "In the code, the old line is a dead tuple with `t_xmax` 858. Which lines do you read?",
                 "voice": "In the code, the old line is a dead tuple with T X max eight hundred fifty-eight. Which lines do you read?",
                 "mark": ["tally"],
                 "notes": [["top", "slot 2: t_xmax 858, the old version", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: your list of open sales is the snapshot
            "part": 1,
            "title": "Your list of open sales says which lines you skip",
            "chips": ["`pg_current_snapshot()`", "`859:861:859`, and you read 50000",
                      "An id is not the order of the commits"],
            "show": ["tally", "you", "anna", "ben"],
            "set": {"tally": {"lines": ["crossed", "line", "line", "skip", "free", "free"]}},
            "beats": [
                {"say": "Before you count, you write down the open sales. Only sale 859 is open.",
                 "voice": "Before you count, you write down the open sales. Only sale eight hundred fifty-nine is open.",
                 "mark": ["you"],
                 "notes": [["top", "your list: 859:861:859", "sand"]]},
                {"say": "Anna's open sale 859 changed wallet 1. So you skip her new line and read 50000.",
                 "voice": "Anna's open sale eight hundred fifty-nine changed wallet one. So you skip her new line and read fifty thousand.",
                 "mark": ["tally"], "set": {"tally": {"lines": ["crossed", "line", "line", ["skip", True], "free", "free"]}},
                 "notes": [["left", "859 is on your list: skip", "plain"]]},
                {"say": "Ben's later sale 860 committed first. You read his new wallet 4, because it is not on your list.",
                 "voice": "Ben's later sale eight hundred sixty committed first. You read his new wallet four, because it is not on your list.",
                 "mark": ["ben"], "set": {"tally": {"lines": ["crossed", "line", "line", "skip", "new", "free"]}},
                 "move": [[B_T, "write", 0]],
                 "notes": [["right", "860 is not on your list: read", "mint"]]},
                {"say": "In the code, your list is the snapshot. An id says who started first, not who finished.",
                 "mark": ["you"],
                 "notes": [["top", "your list is the snapshot", "sand"]]},
                {"say": "Each reader picks its own line. But what if Anna and Ben change one wallet?",
                 "mark": ["anna", "ben"]},
            ],
        },
        {   # chapter 3, part 3: two writers of one line take turns
            "part": 2,
            "title": "Ben finds Anna's sale number on the line, so he waits for her",
            "chips": ["Two `UPDATE` statements on wallet 3", "B waits for A on `transactionid`",
                      "Repeatable Read: B fails with 40001"],
            "show": ["tally", "you", "anna", "ben"],
            "set": {"tally": {"lines": FRESH}},
            "beats": [
                {"say": "Anna takes 700 from wallet 3. She writes her sale number on the old line.",
                 "voice": "Anna takes seven hundred from wallet three. She writes her sale number on the old line.",
                 "mark": ["anna"], "set": {"tally": {"lines": ["line", "line", ["crossed", True], "new", "free", "free"]}},
                 "move": [[A_T, "write", 0]],
                 "notes": [["left", "Anna: sale 869", "sand"]]},
                {"say": "Ben wants to add 100 to that wallet. He sees her number and waits.",
                 "voice": "Ben wants to add one hundred to that wallet. He sees her number and waits.",
                 "mark": ["ben"],
                 "notes": [["right", "Ben waits for 869", "plain"]]},
                {"say": "In the code, that number is `t_xmax`, and it is the row lock.",
                 "voice": "In the code, that number is T X max, and it works as the lock on the row.",
                 "mark": ["tally"],
                 "notes": [["top", "t_xmax 869: the row lock", "sand"]]},
                {"say": "At Repeatable Read, Anna's commit makes Ben fail with 40001. At Read Committed, he goes to her line.",
                 "voice": "At repeatable read, Anna's commit makes Ben fail with a serialization error. At read committed, he goes to her line.",
                 "mark": ["ben"], "move": [[B_T, "write", 0]],
                 "notes": [["right", "Repeatable Read: 40001", "danger"]]},
                {"say": "Wallet 3 then shows 48700: nothing lost. But each change leaves one more dead line.",
                 "voice": "Wallet three then shows forty-eight thousand seven hundred: nothing lost. But each change leaves one more dead line.",
                 "mark": ["tally"], "set": {"tally": {"lines": ["line", "line", "crossed", "crossed", "new", "free"]}},
                 "notes": [["top", "Read Committed: 48700, nothing lost", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: VACUUM, the horizon, and the file that does not shrink
            "part": 3,
            "title": "One open count stops VACUUM, and the tally never gets smaller",
            "chips": ["`VACUUM` of `settlements`", "20000 dead but not yet removable",
                      "One open transaction holds back each table"],
            "callout": ["warn", "Rule", "Close each transaction when its work is done."],
            "show": ["tally", "you", "anna", "ben", "bin"],
            "set": {"tally": {"lines": ["crossed", "crossed", "crossed", "crossed", "line", "line"], "pages": 2}},
            "beats": [
                {"say": "After two changes to each of 10,000 rows, the file grows from 55 pages to 163.",
                 "voice": "After two changes to each of ten thousand rows, the file grows from fifty-five pages to one hundred sixty-three.",
                 "mark": ["tally"],
                 "notes": [["top", "55 pages, then 163", "plain"]]},
                {"say": "The cleaner, VACUUM, bins a dead line only when no open list can need it.",
                 "voice": "The cleaner, vacuum, bins a dead line only when no open list can need it.",
                 "mark": ["bin"],
                 "notes": [["left", "VACUUM: the cleaner", "sand"]]},
                {"say": "But your count of another table is still open, so 20000 dead lines stay.",
                 "voice": "But your count of another table is still open, so twenty thousand dead lines stay.",
                 "mark": ["you"],
                 "notes": [["top", "20000 dead but not yet removable", "danger"]]},
                {"say": "You commit, and VACUUM removes all 20000. Still, the file keeps 163 pages.",
                 "voice": "You commit, and vacuum removes all twenty thousand. Still, the file keeps one hundred sixty-three pages.",
                 "mark": ["bin"], "set": {"tally": {"lines": ["free", "free", "free", "free", "line", "line"]}},
                 "notes": [["top", "20000 removed, still 163 pages", "plain"]]},
                {"say": "In the code, the oldest open snapshot sets the horizon. Can old lines live outside the tally?",
                 "mark": ["you"],
                 "notes": [["top", "the oldest snapshot sets the horizon", "sand"]]},
            ],
        },
        {   # chapter 5, part 5: InnoDB keeps the old values in undo; back to the first scene
            "part": 4,
            "title": "InnoDB changes the line in place and keeps the old value in undo",
            "chips": ["`DB_ROLL_PTR` points at an undo record", "History list at 1001 while you read",
                      "The old reader pays, or `snapshot too old`"],
            "show": ["tally", "you", "anna", "ben", "undo"],
            "set": {"tally": {"lines": FRESH}},
            "beats": [
                {"say": "MySQL changes the line in place and copies the old value to a drawer.",
                 "voice": "My S Q L changes the line in place and copies the old value to a drawer.",
                 "mark": ["undo"], "move": [[A_T, "write", 0]],
                 "notes": [["right", "old value: a drawer", "plain"]]},
                {"say": "In the code, the drawer is the undo log. Your old count reads back through it.",
                 "mark": ["undo"],
                 "notes": [["right", "the drawer is the undo log", "sand"]]},
                {"say": "While 1,000 changes commit, you still read 10000000. The history list grows to 1001.",
                 "voice": "While one thousand changes commit, you still read ten million. The history list grows to one thousand and one.",
                 "mark": ["you"],
                 "notes": [["top", "you read 10000000, history list 1001", "plain"]]},
                {"say": "So MySQL makes the old reader pay. PostgreSQL makes the other queries pay.",
                 "voice": "So My S Q L makes the old reader pay. Postgres makes the other queries pay.",
                 "mark": ["undo", "tally"],
                 "notes": [["top", "InnoDB: the old reader pays", "plain"]]},
                {"say": "Next evening, you count, commit at once, and the tally stays small. Which transaction in your code stays open too long?",
                 "mark": ["tally"],
                 "notes": [["top", "which transaction stays open too long?", "mint"]]},
            ],
        },
    ],
}
