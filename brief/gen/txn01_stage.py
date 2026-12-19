"""The stage of lesson txn-01: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/txn01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your bank on a quiet morning. Ivy moves 20.00 from account 109 to account 209, and each account is one
   paper tally with 5000.
2. The people: Anna and Ben, two cashiers who share the two tallies, and the notebook of the bank (the write-ahead log).
3. The stake: the lights go out after the debit. 109 shows 3000, 209 still shows 5000, and 20.00 is gone.
4. The search: one transfer from near, then two looks of Anna at one tally, then two withdrawals at the same moment:
   what each cashier saw and wrote.
5. The first fix that fails: pencil and one notebook line (a transaction) at the default level. Each cashier sees
   10000, each takes 8000 from a different tally, and Ivy ends at minus 6000 with no error.
6. The turn: one pen for both tallies, or a manager who notes each read and stops Ben at COMMIT, so Ben starts again
   and refuses. For a lost answer, one key for each charge.
7. The return: the next quiet morning, the tallies are correct and Ivy pays one time. In your code: which retry has
   no key?

The picture is the one of JVM Workbench (rule 7 of brief/LESSON2.md): the cashiers Anna and Ben, a paper tally, and a
pen as a lock. The same cashiers, tallies and pen are the picture of txn-02. The notebook is "the notebook of the
database on disk", the course picture of the write-ahead log. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The tally of 109 is on the centre line at the back and
the tally of 209 on the centre line at the front. Anna and Ben are a mirror pair, and each has a link to each tally.
The middle of the floor holds one thing in each step: the notebook, the pen, the manager or the key.
"""

A1, A2 = "a1", "a2"          # Anna to the tally of 109 and of 209
B1, B2 = "b1", "b2"          # Ben to the tally of 109 and of 209

ANNA = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#5a3a24"}
BEN = {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17",
       "glasses": True}
FLOOR = ["t109", "t209", "anna", "ben"]
FIVE = {"t109": {"total": "5000"}, "t209": {"total": "5000"}}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric bank floor. A paper tally for account 109 stands at the back and a paper tally for account "
           "209 at the front. Anna stands on the left and Ben on the right, each with a link to each tally. The middle "
           "of the floor holds the notebook of the bank, then one pen, then a manager, then a key.",
    "legend": [["a write", "req"], ["a read", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 384]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -205]},
        "left": {"wide": [-218, -72], "phone": [0, 112]},
        "right": {"wide": [218, -72], "phone": [0, 137]},
    },
    "things": {
        "t109": {"kind": "Tally", "at": [-6, 6], "phone": [-9, 9], "name": "Account 109", "tag": "over",
                 "opts": {"total": "5000", "marks": 5}},
        "t209": {"kind": "Tally", "at": [5, -5], "phone": [0, 0], "name": "Account 209",
                 "opts": {"total": "5000", "marks": 5}},
        "anna": {"kind": "Person", "at": [-6, -5], "phone": [-9, 0], "name": "Anna", "opts": ANNA},
        "ben": {"kind": "Person", "at": [5, 6], "phone": [0, 9], "name": "Ben", "opts": BEN},
        "book": {"kind": "Ledger", "at": [0, 0], "phone": [-4, 4], "opts": {"rows": 3, "fresh": False}},
        "pen": {"kind": "Pen", "at": [0, 0], "phone": [-4, 4]},
        "boss": {"kind": "Waiter", "at": [0, 0], "phone": [-4, 4], 
                 "opts": {"manager": True, "face": "right", "skin": "mid", "hair": "#6a4a33", "bun": True}},
        "key": {"kind": "Key", "at": [0, 0], "phone": [-4, 4]},
    },
    "links": {
        A1: ["anna", "t109", {"heads": "both"}],
        A2: ["anna", "t209", {"heads": "both"}],
        B1: ["ben", "t109", {"heads": "both"}],
        B2: ["ben", "t209", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a crash between two changes, and one notebook line
            "part": 0,
            "title": "A crash after the debit loses 20.00, unless COMMIT holds both",
            "chips": ["`BEGIN`, two `UPDATE`s, `COMMIT`", "A crash before `COMMIT` undoes the debit",
                      "In autocommit, 20.00 is gone"],
            "show": FLOOR,
            "beats": [
                {"say": "On a quiet morning, Ivy moves 20.00 from 109 to 209.",
                 "voice": "On a quiet morning, Ivy moves twenty from one hundred nine to two hundred nine.",
                 "mark": ["t109", "t209"],
                 "notes": [["top", "each tally is one row: 5000 cents", "sand"]]},
                {"say": "Anna takes 2000 from 109, and then the lights go out.",
                 "voice": "Anna takes two thousand from one hundred nine, and then the lights go out.",
                 "mark": ["t109"], "set": {"t109": {"total": "3000"}}, "move": [[A1, "req", 0]],
                 "notes": [["left", "debit 109: committed", "plain"]]},
                {"say": "Each change counted alone, so 209 still shows 5000. That is autocommit, and 20.00 is gone.",
                 "voice": "Each change counted alone, so two hundred nine still shows five thousand. That is autocommit, and twenty is gone.",
                 "mark": ["t209"], "set": {"t109": {"total": "3000"}},
                 "notes": [["top", "autocommit: 109 at 3000, 209 at 5000", "danger"]]},
                {"say": "So Anna writes both changes in pencil first. In the code, the pencil is `BEGIN`, and the notebook line is `COMMIT`.",
                 "voice": "So Anna writes both changes in pencil first. In the code, the pencil is begin, and the notebook line is commit.",
                 "mark": ["book"], "add": ["book"], "set": FIVE,
                 "notes": [["top", "the notebook: the write-ahead log", "sand"], ["left", "BEGIN: a draft in pencil", "plain"]]},
                {"say": "Now the same crash erases the pencil, and both tallies keep 5000. What else does that line promise?",
                 "voice": "Now the same crash erases the pencil, and both tallies keep five thousand. What else does that line promise?",
                 "mark": ["t109", "t209"], "set": FIVE, "move": [[A1, "req", 0]],
                 "notes": [["top", "a crash before COMMIT: 109 and 209 at 5000", "mint"], ["left", "the draft is gone", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: four promises, and the fine print
            "part": 1,
            "title": "The bank keeps the rules that you wrote down, and no others",
            "chips": ["`CHECK (amount_minor > 0)` on refunds", "A refund of 0 fails; 58000 of refunds pass",
                      "\"ACID compliant\" says little about isolation"],
            "show": FLOOR + ["book"],
            "set": FIVE,
            "beats": [
                {"say": "That line has a name: ACID, four promises. You just saw all or nothing.",
                 "voice": "That line has a name: acid, four promises. You just saw all or nothing.",
                 "mark": ["book"],
                 "notes": [["top", "atomicity: all or nothing", "mint"]]},
                {"say": "Ben refuses a refund of 0 on payment 5, because a CHECK rule forbids it.",
                 "voice": "Ben refuses a refund of zero on payment five, because a check rule forbids it.",
                 "mark": ["ben"],
                 "notes": [["right", "CHECK: a refund of 0 fails", "mint"]]},
                {"say": "Then he accepts refunds of 58000 on a payment of 48000. Nobody wrote that rule down.",
                 "voice": "Then he accepts refunds of fifty-eight thousand on a payment of forty-eight thousand. Nobody wrote that rule down.",
                 "mark": ["ben"],
                 "notes": [["right", "refunds of 58000 on a payment of 48000", "danger"]]},
                {"say": "The notebook line is on disk before `COMMIT` answers. With `synchronous_commit` off, a crash loses the newest commits.",
                 "voice": "The notebook line is on disk before commit answers. With synchronous commit off, a crash loses the newest commits.",
                 "mark": ["book"],
                 "notes": [["top", "durability: on disk before COMMIT answers", "mint"]]},
                {"say": "Isolation is only what your level allows, and the default is Read Committed. So what does Anna see while Ben works?",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "isolation: the default is Read Committed", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: two looks at one tally, at two levels
            "part": 2,
            "title": "Each look of Anna sees new commits, unless she keeps one photo",
            "chips": ["`BEGIN ISOLATION LEVEL REPEATABLE READ`", "RC: 5000, then 4000; RR: 4000 two times",
                      "RR refuses a write over a newer row: 40001"],
            "show": FLOOR,
            "set": FIVE,
            "beats": [
                {"say": "Anna reads 109 and sees 5000. Then Ben takes 1000 and commits.",
                 "voice": "Anna reads one hundred nine and sees five thousand. Then Ben takes one thousand and commits.",
                 "mark": ["anna", "ben"], "move": [[A1, "back", 0, "back"], [B1, "req", 2400]],
                 "notes": [["left", "Anna reads 5000", "plain"], ["right", "Ben commits 4000", "plain"]]},
                {"say": "Anna looks again in the same transaction and sees 4000. At Read Committed, each statement takes a new look.",
                 "voice": "Anna looks again in the same transaction and sees four thousand. At Read Committed, each statement takes a new look.",
                 "mark": ["t109"], "set": {"t109": {"total": "4000"}}, "move": [[A1, "back", 0, "back"]],
                 "notes": [["left", "Anna reads 4000", "danger"], ["top", "Read Committed: a new look each time", "plain"]]},
                {"say": "At Repeatable Read, Anna keeps a photo of her first look, and she reads 4000 two times.",
                 "voice": "At Repeatable Read, Anna keeps a photo of her first look, and she reads four thousand two times.",
                 "mark": ["anna"], "set": {"t109": {"total": "3000"}}, "move": [[B1, "req", 0], [A1, "back", 1800, "back"]],
                 "notes": [["left", "her photo: 4000, and 4000 again", "plain"], ["right", "Ben commits 3000", "plain"],
                           ["top", "Repeatable Read: one photo", "plain"]]},
                {"say": "Anna then tries to change 109, and PostgreSQL refuses: 40001.",
                 "voice": "Anna then tries to change one hundred nine, and Postgres refuses with a serialization error.",
                 "mark": ["anna"], "set": {"t109": {"total": "3000"}}, "move": [[A1, "req", 0]],
                 "notes": [["left", "PostgreSQL refuses: 40001", "danger"]]},
                {"say": "In the code, the photo is a snapshot. But what if each cashier changes a different tally?",
                 "mark": ["t109", "t209"], "set": {"t109": {"total": "3000"}},
                 "notes": [["top", "the photo is a snapshot", "sand"]]},
            ],
        },
        {   # chapter 4, part 4: write skew, and one pen for both tallies
            "part": 3,
            "title": "Both cashiers see 10000 and take 8000, so Ivy ends at minus 6000",
            "chips": ["Check a total, then update one row", "Both commit: 109 and 209 at minus 3000",
                      "No row has two writers, so no error"],
            "show": FLOOR,
            "set": FIVE,
            "beats": [
                {"say": "The bank rule: Ivy's total must stay at zero or above.",
                 "mark": ["t109", "t209"],
                 "notes": [["top", "the rule: Ivy's total stays at 0 or above", "sand"]]},
                {"say": "Two withdrawals of 8000 come at once. Anna serves 109, and Ben serves 209.",
                 "voice": "Two withdrawals of eight thousand come at once. Anna serves one hundred nine, and Ben serves two hundred nine.",
                 "mark": ["anna", "ben"],
                 "notes": [["left", "Anna: 8000 from 109", "plain"], ["right", "Ben: 8000 from 209", "plain"]]},
                {"say": "Each looks at both tallies and sees 10000. Each takes 8000 from a different tally.",
                 "voice": "Each looks at both tallies and sees ten thousand. Each takes eight thousand from a different tally.",
                 "mark": ["anna", "ben"],
                 "move": [[A1, "back", 0, "back"], [A2, "back", 0, "back"], [B1, "back", 400, "back"],
                          [B2, "back", 400, "back"], [A1, "req", 2600], [B2, "req", 2600]],
                 "notes": [["top", "each sees a total of 10000", "plain"]]},
                {"say": "Both commit, and each tally shows minus 3000, with no error. This bug is called write skew.",
                 "voice": "Both commit, and each tally shows minus three thousand, with no error. This bug is called write skew.",
                 "mark": ["t109", "t209"], "set": {"t109": {"total": "-3000"}, "t209": {"total": "-3000"}},
                 "notes": [["top", "Ivy's total: minus 6000, and no error", "danger"]]},
                {"say": "In the code, one pen for both tallies is `FOR UPDATE`: Ben waits, then sees 2000. Who remembers that pen in each script?",
                 "voice": "In the code, one pen for both tallies is for update: Ben waits, then sees two thousand. Who remembers that pen in each script?",
                 "mark": ["pen"], "add": ["pen"], "set": {"t109": {"total": "-3000"}, "t209": {"total": "5000"}, "pen": {"state": "out"}},
                 "notes": [["top", "one pen for both: FOR UPDATE on customer 9", "mint"], ["right", "Ben waits, then sees 2000", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: Serializable, and a retry from the start
            "part": 4,
            "title": "The manager stops Ben at COMMIT, and his second run refuses",
            "chips": ["`ISOLATION LEVEL SERIALIZABLE` and a retry", "Ben's COMMIT: 40001; the retry reads 2000",
                      "A retry of one statement keeps the old read"],
            "callout": ["insight", "Rule", "Run the full transaction again from BEGIN, and send emails after the commit."],
            "show": FLOOR + ["boss"],
            "set": FIVE,
            "beats": [
                {"say": "So you hire a manager who notes each read. She checks each write against them.",
                 "mark": ["boss"],
                 "notes": [["top", "the manager notes each read", "sand"]]},
                {"say": "Anna read 209, and Ben wrote it. Ben read 109, and Anna wrote it.",
                 "voice": "Anna read two hundred nine, and Ben wrote it. Ben read one hundred nine, and Anna wrote it.",
                 "mark": ["anna", "ben"], "move": [[A2, "back", 0, "back"], [B1, "back", 0, "back"], [A1, "req", 1800], [B2, "req", 1800]],
                 "notes": [["top", "no order of the two explains both", "danger"]]},
                {"say": "Anna commits, and the manager stops Ben at `COMMIT` with 40001. In the code, the manager is Serializable.",
                 "voice": "Anna commits, and the manager stops Ben at commit with a serialization error. In the code, the manager is Serializable.",
                 "mark": ["boss"], "set": {"t109": {"total": "-3000"}},
                 "notes": [["right", "COMMIT fails: 40001", "danger"]]},
                {"say": "Ben runs again from `BEGIN`, sees 2000, and refuses.",
                 "voice": "Ben runs again from begin, sees two thousand, and refuses.",
                 "mark": ["ben"], "set": {"t109": {"total": "-3000"}},
                 "move": [[B1, "back", 0, "back"], [B2, "back", 0, "back"]],
                 "notes": [["right", "the retry reads 2000 and refuses", "mint"]]},
                {"say": "Retry only this failure or a deadlock, and send emails after the commit. But what if Ben never hears an answer?",
                 "mark": ["ben"], "set": {"t109": {"total": "-3000"}},
                 "notes": [["top", "retry 40001 and 40P01, never 23514", "plain"]]},
            ],
        },
        {   # chapter 6, part 6: a lost answer and one key; back to the first scene
            "part": 5,
            "title": "Ben sends one key with each try, so Ivy pays 42.00 one time",
            "chips": ["`ON CONFLICT (payment_uid) DO NOTHING`", "Lost answer: 08006, result unknown",
                      "A new key on each try charges two times"],
            "show": FLOOR + ["key"],
            "set": FIVE,
            "beats": [
                {"say": "Ben charges Ivy 42.00, and the line drops before the answer comes: 08006.",
                 "voice": "Ben charges Ivy forty-two, and the line drops before the answer comes: a connection error.",
                 "mark": ["ben"], "move": [[B1, "req", 0]],
                 "notes": [["right", "08006: the result is unknown", "danger"]]},
                {"say": "Did the charge commit? Ben cannot know, and a blind retry can charge two times.",
                 "mark": ["ben"],
                 "notes": [["top", "a retry after a lost answer", "plain"]]},
                {"say": "With no key, two tries made two charges, rows 38 and 39.",
                 "voice": "With no key, two tries made two charges, rows thirty-eight and thirty-nine.",
                 "mark": ["t109"], "move": [[B1, "req", 0], [B1, "req", 1400]],
                 "notes": [["right", "no key: rows 38 and 39", "danger"]]},
                {"say": "So Ben picks one key before the first try. In the code, the key is a unique `payment_uid`, and a second insert adds nothing.",
                 "voice": "So Ben picks one key before the first try. In the code, the key is a unique payment U I D, and a second insert adds nothing.",
                 "mark": ["key"], "move": [[B1, "req", 0], [B1, "req", 2200]],
                 "notes": [["right", "same key: row 40, then INSERT 0 0", "mint"]]},
                {"say": "On the next quiet morning, Ivy's tallies are correct. In your code, which retry has no key?",
                 "mark": ["t109", "t209"],
                 "notes": [["top", "a crash, a race, a lost answer: no loss", "mint"],
                           ["right", "one key for each charge", "mint"]]},
            ],
        },
    ],
}
