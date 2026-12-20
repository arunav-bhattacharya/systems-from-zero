"""The stage of lesson batch-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop with three branches. A month of receipts is too big for one desk, and you want a count of
   each status stamp (approved, declined, refunded).
2. The people: Anna, Ben and Nina, who run branches 0, 1 and 2. Ben owns the tray of `approved`.
3. The stake: a branch can burn down (a machine dies), and the counts of one key must still meet in one place.
4. The search: one key from near. Each branch takes the hash of `approved` modulo 3, so each `approved` goes to Ben,
   reducer 1, and Ben writes `approved=5`. The shuffle moved 9 records.
5. The first fix that fails: a note in place of receipts (a combiner). 7 records in place of 9, but a unique payment id
   saves nothing, and an average of averages gives 6,000 where the true average is 4,667.
6. The turn: carry the sum and the count. Spark keeps the trays on the table between steps, and counts a lost tray
   again from its steps (the lineage).
7. The return: the branches move their stacks to an object store, where a rename copies each object and is not
   atomic. In your code: which jobs still commit output by a rename?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the shoebox
of receipts at three branches with one tray for each key (sql-04: a tray is a group), and a note "approved: 2" as the
combiner. The three copies of each stack are the copies of HDFS. Each number of the stage is a number of the lesson
text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The card of stacks and Ben are on the centre line. Anna
and Nina are a mirror pair, with links to the card along u = -8 and v = 8, and to Ben along v = -2 and u = 2. The
tray of Ben stands at his right, and the object store on the centre line in front, linked to the tray along u = 8.
"""

LA, LN, AB, NB, BT, BS = "la", "ln", "ab", "nb", "bt", "bs"

ROWS = ["s1: 0 1 2", "s2: 1 2 0", "s3: 2 0 1"]
PERSON = {"Anna": {"skin": "light", "hair": "#a0703c", "shirt": "blue"},
          "Ben": {"skin": "deep", "hair": "#1f1a17", "shirt": "green", "glasses": True},
          "Nina": {"skin": "medium", "hair": "#6b4a2e", "shirt": "orange", "bun": True}}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor with three branch desks. A card on a stand at the back lists the stacks of receipts "
           "and the branches that keep a copy. Anna's desk is on the left, Nina's desk on the right, and Ben's desk in "
           "the middle at the front. Ben's tray for approved stands at his right, and an object store in front of the tray.",
    "legend": [["a receipt, one pair", "req"], ["a note with a total", "msg"], ["a copy of a stack or a result", "write"]],
    "view": {"wide": [-350, -215, 700, 420], "phone": [-170, -150, 340, 450]},
    "slots": {
        "top": {"wide": [0, -195], "phone": [0, 210]},
        "left": {"wide": [-218, 120], "phone": [0, 239]},
        "right": {"wide": [218, 120], "phone": [0, 268]},
    },
    "things": {
        "card": {"kind": "NoteCard", "at": [-8, 8], "phone": [-6, 6], "name": "Card of stacks", "tag": "over",
                 "opts": {"title": "stacks", "rows": ROWS}},
        "anna": {"kind": "ServiceDesk", "at": [-8, -2], "phone": [-6, -1], "name": "Anna, branch 0",
                 "opts": dict(PERSON["Anna"], sign="0")},
        "nina": {"kind": "ServiceDesk", "at": [2, 8], "phone": [1, 6], "name": "Nina, branch 2",
                 "opts": dict(PERSON["Nina"], sign="2")},
        "ben": {"kind": "ServiceDesk", "at": [2, -2], "phone": [1, -1], "name": "Ben, branch 1",
                "opts": dict(PERSON["Ben"], sign="1")},
        "tray": {"kind": "LabelTray", "at": [8, -2], "phone": [7, -1], "name": "Tray: approved",
                 "opts": {"receipts": 0, "total": ""}},
        "store": {"kind": "Server", "at": [8, -8], "phone": [7, -7], "name": "Object store"},
    },
    "links": {
        LA: ["card", "anna", {"heads": "both"}],
        LN: ["card", "nina", {"heads": "both"}],
        AB: ["anna", "ben", {"heads": "end"}],
        NB: ["nina", "ben", {"heads": "end"}],
        BT: ["ben", "tray", {"heads": "end"}],
        BS: ["tray", "store", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: big blocks, three copies, one card (HDFS)
            "part": 0,
            "title": "Three stacks, three copies of each",
            "chips": ["HDFS: blocks of 128 MB, 3 copies", "300 MB: 3 blocks, 3 Spark tasks",
                      "Millions of small files fill the NameNode"],
            "show": ["card", "anna", "nina", "ben"],
            "links": {BT: "hide", BS: "hide"},
            "beats": [
                {"say": "Your shop has three branches: Anna, Ben and Nina. A month of receipts is too big for one desk.",
                 "mark": ["anna", "nina"],
                 "notes": [["top", "a count of each status stamp", "sand"]]},
                {"say": "So you cut the 300 MB log into stacks of 128 MB at most: three stacks.",
                 "voice": "So you cut the three hundred megabyte log into stacks of one hundred twenty-eight megabytes at "
                          "most: three stacks.",
                 "mark": ["card"],
                 "notes": [["top", "300 MB: 3 blocks of 128 MB at most", "plain"]]},
                {"say": "Each stack has three copies at different branches. A branch can burn down, and no receipt is lost.",
                 "mark": ["anna", "nina"], "move": [[AB, "write", 0], [NB, "write", 300], [AB, "write", 700, "back"]],
                 "notes": [["top", "3 copies of each block", "plain"]]},
                {"say": "A card at the back lists each stack and its branches. In the code, that card is the NameNode.",
                 "voice": "A card at the back lists each stack and its branches. In the code, that card is the name node.",
                 "mark": ["card"], "move": [[LA, "msg", 0], [LA, "msg", 900, "back"]],
                 "notes": [["top", "the card is the NameNode", "sand"]]},
                {"say": "Spark runs one task for each stack. Now who counts each stamp?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 2, part 2: map, shuffle, reduce
            "part": 1,
            "title": "Each approved goes to Ben, reducer 1",
            "chips": ["`(key.hashCode() & Integer.MAX_VALUE) % R`", "`approved=5` at reducer 1; 9 records moved",
                      "A lost machine runs its map tasks again"],
            "show": ["card", "anna", "nina", "ben", "tray"],
            "links": {BS: "hide"},
            "set": {"tray": {"receipts": 0, "total": ""}},
            "beats": [
                {"say": "For a test, each branch takes one line of stamps. Each stamp becomes a pair, such as approved and 1.",
                 "voice": "For a test, each branch takes one line of stamps. Each stamp becomes a pair, such as approved "
                          "and one.",
                 "mark": ["anna", "nina"]},
                {"say": "Each branch takes the hash of the key modulo 3. So each branch finds the same owner alone.",
                 "voice": "Each branch takes the hash of the key modulo three. So each branch finds the same owner alone.",
                 "mark": ["anna", "nina"],
                 "notes": [["top", "hash(key) mod 3: the owner", "plain"]]},
                {"say": "Each approved goes to Ben, reducer 1, and Ben writes `approved=5`.",
                 "voice": "Each approved goes to Ben, reducer one, and Ben writes approved equals five.",
                 "mark": ["ben"], "set": {"tray": {"receipts": 3, "total": "5"}},
                 "move": [[AB, "req", 0], [NB, "req", 200], [AB, "req", 600], [NB, "req", 800], [BT, "req", 1300]],
                 "notes": [["top", "approved=5, at reducer 1", "mint"]]},
                {"say": "That move between the branches is the shuffle. It moved 9 records.",
                 "voice": "That move between the branches is the shuffle. It moved nine records.",
                 "mark": ["tray"],
                 "notes": [["right", "the shuffle: 9 records", "plain"]]},
                {"say": "Google killed 200 of 1,746 workers, and the sort ran only 5% longer. But must each receipt travel?",
                 "voice": "Google killed two hundred of one thousand seven hundred forty-six workers, and the sort ran "
                          "only five percent longer. But must each receipt travel?",
                 "mark": ["anna"], "dim": ["anna"]},
            ],
        },
        {   # chapter 3, part 3: the note in place of receipts, the combiner (the first fix that fails)
            "part": 2,
            "title": "A note saves receipts, but not averages",
            "chips": ["A combiner: reduce before the shuffle", "7 records in place of 9",
                      "An average of averages: 6,000, not 4,667"],
            "callout": ["warn", "Rule", "Carry the parts of the result, such as the sum and the count."],
            "show": ["card", "anna", "nina", "ben", "tray"],
            "links": {BS: "hide"},
            "set": {"tray": {"receipts": 1, "total": "5"}},
            "beats": [
                {"say": "So Anna sends one note, approved and 2, for two receipts. In the code, that is a combiner.",
                 "voice": "So Anna sends one note, approved and two, for two receipts. In the code, that is a combiner.",
                 "mark": ["anna"], "move": [[AB, "msg", 0]],
                 "notes": [["left", "a note: (approved,2)", "sand"]]},
                {"say": "On the three lines, the shuffle now moves 7 records in place of 9.",
                 "voice": "On the three lines, the shuffle now moves seven records in place of nine.",
                 "mark": ["tray"], "move": [[AB, "msg", 0], [NB, "msg", 300]],
                 "notes": [["top", "with a combiner: 7 records, not 9", "mint"]]},
                {"say": "A key that occurs once in each task, such as a payment id, saves nothing.",
                 "mark": ["nina"],
                 "notes": [["top", "unique ids: 1,000,000 stay 1,000,000", "danger"]]},
                {"say": "For an average, Anna sends 2,000, the average of 1,000 and 3,000. Nina sends 10,000.",
                 "voice": "For an average, Anna sends two thousand, the average of one thousand and three thousand. Nina "
                          "sends ten thousand.",
                 "mark": ["anna", "nina"], "move": [[AB, "msg", 0], [NB, "msg", 300]]},
                {"say": "Ben gets 6,000, but the true average is 4,667. So each note carries the sum and the count.",
                 "voice": "Ben gets six thousand, but the true average is four thousand six hundred sixty-seven. So each "
                          "note carries the sum and the count.",
                 "mark": ["ben"], "set": {"tray": {"total": "6,000", "bad": True}},
                 "notes": [["top", "average of averages: 6,000, not 4,667", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: why MapReduce lost; Spark keeps the trays on the table (the turn)
            "part": 3,
            "title": "Spark keeps the trays on the table",
            "chips": ["`Exchange hashpartitioning(word#6, 4)`", "`partial_count`, then `count`",
                      "Shuffle files still go to the local disk"],
            "show": ["card", "anna", "nina", "ben", "tray"],
            "links": {BS: "hide"},
            "set": {"tray": {"receipts": 2, "total": "5", "bad": False}},
            "beats": [
                {"say": "MapReduce copies each result to three branches after each job. Five chained jobs write it five times.",
                 "mark": ["ben"], "move": [[AB, "write", 0, "back"], [NB, "write", 0, "back"]],
                 "notes": [["top", "each job: output to HDFS, 3 copies", "danger"]]},
                {"say": "Spark keeps the trays on the table between steps. In the code, the table is memory.",
                 "mark": ["tray"],
                 "notes": [["right", "data in memory between steps", "mint"]]},
                {"say": "If a table burns, Ben counts again from the copies of the stacks. That chain of steps is the lineage.",
                 "mark": ["ben"], "set": {"tray": {"receipts": 0, "total": ""}},
                 "move": [[AB, "req", 0], [NB, "req", 300]],
                 "notes": [["top", "lost data: computed again from lineage", "mint"]]},
                {"say": "The plan of Spark shows the same steps: `partial_count` is the note, and `Exchange` is the shuffle.",
                 "voice": "The plan of Spark shows the same steps: partial count is the note, and exchange is the shuffle.",
                 "mark": ["tray"], "set": {"tray": {"receipts": 2, "total": "5"}}},
                {"say": "Then the branches move their stacks to a rented store. Can that store rename a folder?",
                 "mark": ["card"]},
            ],
        },
        {   # chapter 5, part 5: object storage took the place of HDFS; back to the first scene
            "part": 4,
            "title": "On S3, a rename copies each object",
            "chips": ["S3A, `ListObjectsV2`", "At most 1,000 keys for each list request",
                      "A commit by rename is not atomic"],
            "show": ["card", "anna", "nina", "ben", "tray", "store"],
            "set": {"tray": {"receipts": 2, "total": "5", "bad": False}},
            "beats": [
                {"say": "The stacks now live in an object store, such as S3. Nobody keeps the card at the back.",
                 "voice": "The stacks now live in an object store, such as S three. Nobody keeps the card at the back.",
                 "mark": ["store"], "dim": ["card"], "move": [[BS, "write", 0], [BS, "write", 400]],
                 "notes": [["left", "S3: storage apart from the machines", "sand"]]},
                {"say": "It has keys, not folders, and one list returns at most 1,000 keys.",
                 "voice": "It has keys, not folders, and one list returns at most one thousand keys.",
                 "mark": ["store"], "dim": ["card"],
                 "notes": [["left", "ListObjectsV2: 1,000 keys at most", "plain"]]},
                {"say": "A rename copies each object to a new key. A reader in between sees part of the output.",
                 "mark": ["store"], "dim": ["card"], "move": [[BS, "write", 0], [BS, "write", 300], [BS, "write", 600]],
                 "notes": [["top", "a rename: one copy for each object", "danger"]]},
                {"say": "So a commit by rename is not safe there. Table formats publish a change in one atomic write.",
                 "mark": ["store"], "dim": ["card"],
                 "notes": [["top", "table formats: one atomic write", "mint"]]},
                {"say": "Next month, the branches count again, and no receipt is lost. Which jobs of your team commit by a rename?",
                 "mark": ["ben"], "dim": ["card"],
                 "notes": [["top", "which jobs still commit by rename?", "mint"]]},
            ],
        },
    ],
}
