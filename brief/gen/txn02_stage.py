"""The stage of lesson txn-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/txn02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your bank on the first of the month. Ivy's account 109 is one paper tally, and it shows 5000.
2. The people: Anna brings a card payment of 1000 and Ben brings a monthly fee of 1000, two cashiers with one pen
   (the row lock) for the tally.
3. The stake: two charges, and the tally ends at 4000, not 3000. Nobody sees an error.
4. The search: one pair of charges from near: both read 5000, Ben waits for the pen, then writes the 4000 that he
   computed before the wait.
5. The first fix that fails: the pen itself. It puts the writes in order and computes nothing again. The level name
   "repeatable read" fails the same way in MySQL.
6. The turn: write "minus 1000" with the pen in hand (or take the pen to read, or compare and set). Then the same
   idea on the rail of jobs (skip a ticket that another cashier holds) and on two tallies (take the pens in one order).
7. The return: the next first of the month, the tally ends at 3000. In your code: a SELECT of a number, then an
   UPDATE that writes a computed value.

The picture is the one of JVM Workbench (rule 7 of brief/LESSON2.md): the cashiers Anna and Ben, one paper tally and
one pen. The tally is row 109, the pen is the row lock, the number in the head is the value that Kotlin computed. The
same cashiers and tallies are the picture of txn-01. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The tally of 109 is on the centre line at the back, the
pen on the centre line at the front, and Anna and Ben are a mirror pair, as in conc-03 of JVM Workbench. Step 4 puts
the rail of jobs in the place of the tally and a third cashier in the place of the pen. Step 5 puts the tally of 209
in the place of the pen, so each cashier has a link to each tally.
"""

A1, B1 = "at", "bt"          # Anna and Ben to the tally of 109
PA, PB = "pa", "pb"          # the pen to Anna and to Ben
AR, BR = "ar", "br"          # Anna and Ben to the rail of jobs
A2, B2 = "a2", "b2"          # Anna and Ben to the tally of 209

ANNA = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#5a3a24"}
BEN = {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17",
       "glasses": True}
ALL = ["t109", "anna", "ben", "pen"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric bank floor. A paper tally for account 109 stands at the back, and a holder with one pen "
           "stands at the front. Anna stands on the left and Ben on the right, each with a link to the tally and to "
           "the pen. Later a rail of job tickets and a second tally for account 209 take the places of the tally "
           "and the pen.",
    "legend": [["a write", "req"], ["a read", "back"], ["the pen: a row lock", "mine"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 98]},
        "right": {"wide": [218, -72], "phone": [0, 129]},
    },
    "things": {
        "t109": {"kind": "Tally", "at": [-6, 6], "phone": [-8, 8], "name": "Account 109", "tag": "over",
                 "opts": {"total": "5000", "marks": 5}},
        "rail": {"kind": "Rail", "at": [-6, 6], "phone": [-8, 8], "name": "Jobs", "tag": "over",
                 "opts": {"orders": ["2", "3", {"n": ""}, "5", {"n": ""}], "slots": 5}},
        "anna": {"kind": "Person", "at": [-6, -5], "phone": [-8, 1], "name": "Anna", "opts": ANNA},
        "ben": {"kind": "Person", "at": [5, 6], "phone": [-1, 8], "name": "Ben", "opts": BEN},
        "pen": {"kind": "Pen", "at": [5, -5], "phone": [-1, 1], "name": "One pen"},
        "third": {"kind": "Person", "at": [5, -5], "phone": [-1, 1], "name": "Third cashier",
                  "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "mid",
                           "hair": "#3b2a20", "bun": True}},
        "t209": {"kind": "Tally", "at": [5, -5], "phone": [-1, 1], "name": "Account 209",
                 "opts": {"total": "5000", "marks": 5}},
    },
    "links": {
        A1: ["anna", "t109", {"heads": "both"}],
        B1: ["ben", "t109", {"heads": "both"}],
        PA: ["pen", "anna", {"heads": "none", "variant": "dashed"}],
        PB: ["pen", "ben", {"heads": "none", "variant": "dashed"}],
        AR: ["anna", "rail", {"heads": "both"}],
        BR: ["ben", "rail", {"heads": "both"}],
        A2: ["anna", "t209", {"heads": "both"}],
        B2: ["ben", "t209", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: two charges, and one of them is lost
            "part": 0,
            "title": "Both cashiers read 5000, and the tally ends at 4000, not 3000",
            "chips": ["Read in SQL, subtract in Kotlin", "Both read 5000, both write 4000",
                      "One charge is lost, with no error"],
            "show": ["t109", "anna", "ben"],
            "beats": [
                {"say": "On the first of the month, Ivy's tally for account 109 shows 5000.",
                 "voice": "On the first of the month, Ivy's tally for account one hundred nine shows five thousand.",
                 "mark": ["t109"],
                 "notes": [["top", "the tally is row 109", "sand"]]},
                {"say": "Anna brings a payment of 1000, and Ben brings a fee of 1000. You expect 3000.",
                 "voice": "Anna brings a payment of one thousand, and Ben brings a fee of one thousand. You expect three thousand.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "you expect 3000", "plain"]]},
                {"say": "Both read 5000 and compute 4000 in their heads. Anna takes the pen and writes 4000.",
                 "voice": "Both read five thousand and compute four thousand in their heads. Anna takes the pen and writes four thousand.",
                 "mark": ["pen"], "add": ["pen"], "set": {"pen": {"state": "out"}, "t109": {"total": "4000"}},
                 "move": [[A1, "back", 0, "back"], [B1, "back", 300, "back"], [PA, "mine", 2600], [A1, "req", 3600]],
                 "notes": [["left", "Anna: 5000 - 1000 = 4000", "plain"], ["right", "Ben: 5000 - 1000 = 4000", "plain"]]},
                {"say": "Ben waits for the pen, then writes his 4000 too. That is a lost update.",
                 "voice": "Ben waits for the pen, then writes his four thousand too. That is a lost update.",
                 "mark": ["t109"], "set": {"pen": {"state": "out"}, "t109": {"total": "4000"}},
                 "move": [[PB, "mine", 0], [B1, "req", 1200]],
                 "notes": [["top", "two charges, and the tally fell by 1000", "danger"]]},
                {"say": "In the code, the pen is the row lock, and it computes nothing again. So who must subtract?",
                 "mark": ["pen"], "set": {"pen": {"state": "in"}},
                 "notes": [["top", "the pen is the row lock", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: the subtraction with the pen in hand, the pen at the read, compare and set
            "part": 1,
            "title": "Ben subtracts with the pen in hand, and the tally ends at 3000",
            "chips": ["`SET balance_minor = balance_minor - 1000`", "The wait, then a subtraction from 4000",
                      "A value from code needs a lock or a check"],
            "callout": ["insight", "Rule", "Let the database compute the new value, or lock the row when you read it."],
            "show": ALL,
            "beats": [
                {"say": "So you change the rule: write minus 1000 with the pen in hand.",
                 "voice": "So you change the rule: write minus one thousand with the pen in hand.",
                 "mark": ["pen"],
                 "notes": [["top", "write minus 1000, not 4000", "mint"]]},
                {"say": "Ben waits, then subtracts from 4000. In the code, the UPDATE subtracts, and the tally ends at 3000.",
                 "voice": "Ben waits, then subtracts from four thousand. In the code, the update subtracts, and the tally ends at three thousand.",
                 "mark": ["t109"], "set": {"t109": {"total": "3000"}},
                 "move": [[PB, "mine", 0], [B1, "req", 1400]],
                 "notes": [["top", "balance_minor - 1000 gives 3000", "mint"]]},
                {"say": "Logic that SQL cannot do needs the pen before the read: `FOR UPDATE`.",
                 "voice": "Logic that S Q L cannot do needs the pen before the read: for update.",
                 "mark": ["pen"], "set": {"t109": {"total": "4000"}, "pen": {"state": "out"}},
                 "move": [[PB, "mine", 0], [B1, "back", 1400, "back"]],
                 "notes": [["top", "lock on read: take the pen, then read", "mint"], ["right", "FOR UPDATE: Ben reads 4000", "plain"]]},
                {"say": "The third way checks at the write: Ben writes only if the tally still shows his first number.",
                 "mark": ["ben"], "set": {"t109": {"total": "4000"}, "pen": {"state": "in"}},
                 "notes": [["top", "compare-and-set: write only if unchanged", "mint"], ["right", "WHERE balance_minor = 5000", "plain"]]},
                {"say": "Ben gets `UPDATE 0`, reads 4000 again and subtracts a fee of 300. Can a stricter level help?",
                 "voice": "Ben gets update zero, reads four thousand again and subtracts a fee of three hundred. Can a stricter level help?",
                 "mark": ["t109"], "set": {"t109": {"total": "3700"}},
                 "move": [[B1, "req", 0], [B1, "back", 1500, "back"], [B1, "req", 3000]],
                 "notes": [["right", "UPDATE 0, then 4000 - 300 = 3700", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: Repeatable Read in PostgreSQL and in MySQL
            "part": 2,
            "title": "At Repeatable Read, PostgreSQL stops Ben, and MySQL does not",
            "chips": ["The old code at `REPEATABLE READ`", "PostgreSQL: 40001; MySQL: 4700",
                      "In MySQL, the payment of 1000 is lost"],
            "show": ALL,
            "set": {"t109": {"total": "5000"}},
            "beats": [
                {"say": "Now Ben keeps the old way at the level Repeatable Read.",
                 "mark": ["ben"],
                 "notes": [["right", "Ben writes a number from his head", "plain"]]},
                {"say": "Ben finds a write of Anna after his first look. PostgreSQL refuses his write: 40001.",
                 "voice": "Ben finds a write of Anna after his first look. Postgres refuses his write with a serialization error.",
                 "mark": ["ben"], "set": {"t109": {"total": "4000"}},
                 "move": [[A1, "req", 0], [PB, "mine", 1500], [B1, "req", 2600]],
                 "notes": [["right", "PostgreSQL refuses the write: 40001", "danger"]]},
                {"say": "Ben starts again and reads 4000. In the code, this rule is first-updater-wins.",
                 "voice": "Ben starts again and reads four thousand. In the code, this rule is first updater wins.",
                 "mark": ["t109"], "move": [[B1, "back", 0, "back"]],
                 "notes": [["top", "first-updater-wins", "mint"]]},
                {"say": "MySQL runs the same script at its own Repeatable Read, and Ben writes 4700.",
                 "voice": "My S Q L runs the same script at its own Repeatable Read, and Ben writes four thousand seven hundred.",
                 "mark": ["t109"], "set": {"t109": {"total": "4700"}}, "move": [[B1, "req", 0]],
                 "notes": [["top", "MySQL 8.4.13: 109 reads 4700", "danger"], ["right", "MySQL: no error, Ben writes 4700", "danger"]]},
                {"say": "Two charges of 1300, and the tally fell by only 300. The same trap waits on the rail of jobs.",
                 "voice": "Two charges of one thousand three hundred, and the tally fell by only three hundred. The same trap waits on the rail of jobs.",
                 "mark": ["t109"], "set": {"t109": {"total": "4700"}},
                 "notes": [["top", "charges of 1300, and the tally fell by 300", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: the rail of jobs: claim with SKIP LOCKED
            "part": 3,
            "title": "With SKIP LOCKED, 5 jobs take 2.01 seconds, not 5.04",
            "chips": ["`FOR UPDATE SKIP LOCKED` in the claim", "Each cashier takes a job that nobody holds",
                      "Never for a report or a balance check"],
            "show": ["rail", "anna", "ben", "third"],
            "beats": [
                {"say": "Five jobs wait on the rail, and job 2 is the oldest. Anna, Ben and a third cashier claim them.",
                 "voice": "Five jobs wait on the rail, and job two is the oldest. Anna, Ben and a third cashier claim them.",
                 "mark": ["rail"],
                 "notes": [["top", "five queued jobs: a table of rows", "sand"]]},
                {"say": "With no pen, each reads the next job, then takes it. Job 2 runs three times.",
                 "voice": "With no pen, each reads the next job, then takes it. Job two runs three times.",
                 "mark": ["rail"], "move": [[AR, "back", 0, "back"], [BR, "back", 300, "back"]],
                 "notes": [["top", "no lock: job 2 runs three times", "danger"]]},
                {"say": "With `FOR UPDATE`, the others wait for job 2, and five jobs take 5.04 seconds.",
                 "voice": "With for update, the others wait for job two, and five jobs take five point zero four seconds.",
                 "mark": ["anna", "ben"], "move": [[AR, "back", 0, "back"], [BR, "back", 2400, "back"]],
                 "notes": [["top", "FOR UPDATE: one job at a time, 5.04 s", "danger"]]},
                {"say": "In the code, `SKIP LOCKED` takes a free job. The cashiers get jobs 2, 3 and 5 at once.",
                 "voice": "In the code, skip locked takes a free job. The cashiers get jobs two, three and five at once.",
                 "mark": ["third"], "move": [[AR, "back", 0, "back"], [BR, "back", 0, "back"]],
                 "notes": [["left", "Anna: job 2", "plain"], ["right", "Ben: job 3", "plain"],
                           ["top", "third cashier: job 5", "plain"]]},
                {"say": "Five jobs take 2.01 seconds. Then two transfers reach for two tallies.",
                 "voice": "Five jobs take two point zero one seconds. Then two transfers reach for two tallies.",
                 "mark": ["rail"],
                 "notes": [["top", "SKIP LOCKED: 2.01 s", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: two tallies, two pens, opposite orders; back to the first scene
            "part": 4,
            "title": "Each cashier holds one pen and waits for the other: a deadlock",
            "chips": ["Two transfers lock 109 and 209 in opposite orders", "PostgreSQL aborts one after 1 s: 40P01",
                      "Neither transfer can finish alone"],
            "callout": ["warn", "Rule", "Lock the rows of a transaction in one order: sort the ids first."],
            "show": ["t109", "t209", "anna", "ben"],
            "set": {"t109": {"total": "5000"}},
            "beats": [
                {"say": "Anna moves 1000 of Ivy's to account 209, and Ben moves 3000 back.",
                 "voice": "Anna moves one thousand of Ivy's to account two hundred nine, and Ben moves three thousand back.",
                 "mark": ["t209"],
                 "notes": [["left", "Anna: 1000 from 109 to 209", "plain"], ["right", "Ben: 3000 from 209 to 109", "plain"]]},
                {"say": "Anna takes one pen, and Ben takes the other. Then each waits for the other pen.",
                 "mark": ["anna", "ben"], "links": {A2: "dashed", B1: "dashed"},
                 "move": [[A1, "mine", 0, "back"], [B2, "mine", 600, "back"]],
                 "notes": [["top", "a ring: each waits for the other", "danger"]]},
                {"say": "That is a deadlock. After 1 second, PostgreSQL stops Anna with 40P01.",
                 "voice": "That is a deadlock. After one second, Postgres stops Anna with a deadlock error.",
                 "mark": ["anna"], "links": {A2: "hide", B1: "solid"},
                 "notes": [["left", "deadlock detected: 40P01", "danger"]]},
                {"say": "So both take the pen of 109 first. Ben waits with empty hands, and both end.",
                 "voice": "So both take the pen of one hundred nine first. Ben waits with empty hands, and both end.",
                 "mark": ["t109"], "set": {"t109": {"total": "7000"}, "t209": {"total": "3000"}},
                 "move": [[A1, "mine", 0, "back"], [B1, "mine", 2200, "back"]],
                 "notes": [["top", "one order: 109 ends at 7000, 209 at 3000", "mint"],
                           ["left", "Anna: the pen of 109 first", "mint"], ["right", "Ben: the pen of 109 first", "mint"]]},
                {"say": "Next month, the two charges leave 3000. In your code, find a number that you SELECT, change and UPDATE.",
                 "voice": "Next month, the two charges leave three thousand. In your code, find a number that you select, change and update.",
                 "mark": ["t109"], "remove": ["t209"], "set": {"t109": {"total": "3000"}},
                 "notes": [["top", "read, compute in code, write: look for it", "mint"],
                           ["left", "Anna: payment of 1000", "plain"], ["right", "Ben: fee of 1000", "plain"]]},
            ],
        },
    ],
}
