"""The stage of lesson shard-08: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your supermarket of the lessons on data modelling, with an aisle for each account.
2. The people: Anna, a shopper with a write (your app), Ben, the shelf stacker of her aisle (the leader of a
   partition), and the door clerk (the request router), who has no name.
3. The stake: in a sale, shoppers are turned away at one aisle while the shop has spare capacity.
4. The search: one write from the door to the shelf, then the speed of one stacker.
5. The first fix that fails: raise the capacity of the table. The hot item still has 1,000 write units a second.
6. The turn: read the reason of the throttle (KeyRange), then burst and adaptive capacity, or on-demand; the stand by
   the door and the notebook get each write after the OK.
7. The return: back at the door, Anna brings the next write to the new payments table. Which reason do you read first?

The picture is the analogy of the lesson (brief/retrofit/shard-08.md): the supermarket of model-01, model-02 and
model-04. An aisle = a partition, one shelf stacker for each aisle = the ceiling of a partition, the stand by the door
= a global secondary index (the picture of model-04), the notebook = the stream. Each number of the stage is a number
of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna stands at the front and the door clerk in front
of the centre, both on the centre line. Aisle 1 (left) and aisle 2 (right) are a mirror pair, each with a link to the
door clerk (they share v or u), and each with its stacker. The stand by the door stands at the back on the centre line,
with a link from aisle 1. Ben's rate (left front) and the split card or the notebook (right front) are a mirror pair.
"""

A_R, R_1, R_2, S_1 = "ar", "r1", "r2", "s1"

BEN = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "deep", "hair": "#1f1a17"}
BASE = ["anna", "router", "a1", "a2", "ben", "s2"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric supermarket floor. Anna, a shopper with a cart, stands at the front. A door clerk sits at a "
           "desk in front of the centre. Aisle 1 stands on the left with Ben, its stacker, and aisle 2 on the right "
           "with a second stacker. Later a stand by the door stands at the back.",
    "legend": [["a request", "req"], ["an answer", "back"], ["a copy after the OK", "write"],
               ["a refused write", "kill"]],
    "view": {"wide": [-350, -200, 700, 430], "phone": [-170, -200, 340, 520]},
    "slots": {
        "top": {"wide": [0, -180], "phone": [0, -178]},
        "left": {"wide": [-236, 190], "phone": [0, 262]},
        "right": {"wide": [236, 190], "phone": [0, 290]},
    },
    "things": {
        "anna": {"kind": "Shopper", "at": [8, -8], "phone": [5, -5], "name": "Anna",
                 "opts": {"shirt": "blue", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "router": {"kind": "ServiceDesk", "at": [2, -2], "phone": [0, 0], "name": "Door clerk", "tag": "over",
                   "opts": {"sign": "router", "skin": "medium", "hair": "#2b211c", "shirt": "purple"}},
        "a1": {"kind": "ShopShelf", "at": [-8, -2], "phone": [-7, 0], "name": "Aisle 1", "tag": "over"},
        "a2": {"kind": "ShopShelf", "at": [2, 8], "phone": [0, 7], "name": "Aisle 2", "tag": "over"},
        "ben": {"kind": "Person", "at": [-9, -6], "phone": [-5, -4], "name": "Ben, stacker", "opts": BEN},
        "s2": {"kind": "Person", "at": [6, 9], "phone": [4, 5], "name": "Stacker 2",
               "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light",
                        "hair": "#a0703c"}},
        "gauge": {"kind": "Gauge", "at": [-3, -13], "phone": [4, -10], "name": "Ben's rate", "opts": {"value": 0.4}},
        "card": {"kind": "NoteCard", "at": [13, 3], "phone": [10, -4], "name": "Split plan",
                 "opts": {"title": "aisles", "rows": ["4 of 800", "", ""]}},
        "book": {"kind": "Ledger", "at": [12, 2], "phone": [10, -4], "name": "Notebook: the stream",
                 "opts": {"rows": 2}},
        "stand": {"kind": "GoodsShelf", "at": [-8, 8], "phone": [-7, 7], "name": "Stand by the door: GSI",
                  "tag": "over", "opts": {"goods": "card", "items": 3, "sign": "pay"}},
    },
    "links": {
        A_R: ["anna", "router", {"heads": "both"}],
        R_1: ["router", "a1", {"heads": "both"}],
        R_2: ["router", "a2", {"heads": "both"}],
        S_1: ["a1", "stand", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one write
            "part": 0,
            "title": "A write is OK once a quorum has it",
            "chips": ["`ACCT#A-1001`, hashed to a partition", "Write 1.0, strong read 1.0, eventual 0.5",
                      "An eventual read can miss a new write"],
            "show": BASE,
            "beats": [
                {"say": "Your supermarket has an aisle for each account. Anna brings a write for `ACCT#A-1001`.",
                 "voice": "Your supermarket has an aisle for each account. Anna brings a write for account A one zero zero one.",
                 "mark": ["anna"], "move": [[A_R, "req", 0]],
                 "notes": [["top", "an aisle: a partition", "sand"]]},
                {"say": "The door clerk is the request router. He hashes the key and finds the aisle.",
                 "mark": ["router"], "move": [[R_1, "req", 0]],
                 "notes": [["top", "the routing data: MemDS", "plain"]]},
                {"say": "Ben, the stacker, leads that partition. He logs the write and sends it to his copies.",
                 "mark": ["ben"],
                 "notes": [["left", "Multi-Paxos; copies in other zones", "plain"]]},
                {"say": "Once a quorum has it on disk, Ben says OK. An eventual read can ask any copy.",
                 "mark": ["ben"], "move": [[R_1, "back", 0, "back"], [A_R, "back", 700, "back"]],
                 "notes": [["right", "write 1.0; strong 1.0; eventual 0.5", "mint"]]},
                {"say": "A write unit pays for 1 KB. So how fast is Ben?",
                 "voice": "A write unit pays for one kilobyte. So how fast is Ben?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 2, part 2: the ceiling
            "part": 1,
            "title": "Ben serves 1,000 writes a second",
            "chips": ["3,000 read and 1,000 write units", "3,200 units: 4 of 800; 6,000: 8 of 750",
                      "One hot item: about 500 a second refused"],
            "callout": ["insight", "Rule", "A split cannot help one item that takes the traffic."],
            "show": BASE + ["gauge", "card"],
            "beats": [
                {"say": "Each stacker serves at most 3,000 read units and 1,000 write units a second.",
                 "voice": "Each stacker serves at most three thousand read units and one thousand write units a second.",
                 "mark": ["ben", "gauge"],
                 "notes": [["top", "the ceiling of a partition", "plain"]]},
                {"say": "A table of 3,200 write units gets 4 aisles of 800 each.",
                 "voice": "A table of three thousand two hundred write units gets four aisles of eight hundred each.",
                 "mark": ["card"], "set": {"card": {"rows": ["4 of 800", "", ""]}, "gauge": {"value": 0.8}}},
                {"say": "At 6,000, each share passes the ceiling. So each aisle is cut in two: 8 of 750.",
                 "voice": "At six thousand, each share passes the ceiling. So each aisle is cut in two: eight of seven hundred fifty.",
                 "mark": ["a1", "a2"], "set": {"card": {"rows": ["4 of 800", "8 of 750", ""]}, "gauge": {"value": 0.75}}},
                {"say": "Back at 5,000, the shop keeps 8 aisles. An aisle never merges.",
                 "voice": "Back at five thousand, the shop keeps eight aisles. An aisle never merges.",
                 "mark": ["card"], "set": {"card": {"rows": ["8 of 750", "8 of 625", ""]}, "gauge": {"value": 0.6}}},
                {"say": "But the total of M-0042 is one item on Ben's shelf. At 1,500 updates a second, about 500 are refused.",
                 "voice": "But the total of one big shop is one item on Ben's shelf. At one thousand five hundred updates, about five hundred are refused.",
                 "mark": ["ben", "gauge"], "set": {"gauge": {"value": 1}}, "move": [[R_1, "kill", 0]],
                 "notes": [["left", "TableWriteKeyRangeThroughputExceeded", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: capacity
            "part": 2,
            "title": "One aisle over its share, not the shop",
            "chips": ["Provisioned or `PAY_PER_REQUEST`", "Burst: up to 300 s of unused units",
                      "More units do not fix `KeyRange`"],
            "callout": ["warn", "Rule", "Read the throttle reason before you change the capacity."],
            "show": BASE + ["gauge"],
            "set": {"gauge": {"value": 1}},
            "beats": [
                {"say": "So you raise the capacity of the table. The hot item still has 1,000 write units a second.",
                 "voice": "So you raise the capacity of the table. The hot item still has one thousand write units a second.",
                 "mark": ["gauge"], "move": [[R_1, "kill", 0]],
                 "notes": [["top", "a KeyRange reason: a better key", "danger"]]},
                {"say": "In the docs, 400 units go to 4 partitions. The fourth gets 150 writes a second, over its 100.",
                 "voice": "In the docs, four hundred units go to four partitions. The fourth gets one hundred fifty writes a second, over its one hundred.",
                 "mark": ["a1"],
                 "notes": [["left", "the table uses less than its 400", "plain"]]},
                {"say": "Burst capacity keeps up to 300 seconds of unused units. A quiet aisle saves 15,000.",
                 "voice": "Burst capacity keeps up to three hundred seconds of unused units. A quiet aisle saves fifteen thousand.",
                 "mark": ["a2"], "set": {"gauge": {"value": 0.8}}},
                {"say": "Adaptive capacity lends the hot aisle the unused units of the table.",
                 "mark": ["ben"], "set": {"gauge": {"value": 0.6}},
                 "notes": [["right", "over 99.99% of skewed throttling", "mint"]]},
                {"say": "On-demand takes 4,000 writes and 12,000 reads at first. So what happens after Ben says OK?",
                 "voice": "On demand takes four thousand writes and twelve thousand reads at first. So what happens after Ben says OK?",
                 "mark": ["router"],
                 "notes": [["right", "then up to double the previous peak", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: indexes and streams
            "part": 3,
            "title": "The stand by the door fills up later",
            "chips": ["`byPayment`, `NEW_AND_OLD_IMAGES`", "Table 1.0 and index 1.0 for each write",
                      "A slow index throttles the table"],
            "show": BASE + ["stand", "book"],
            "beats": [
                {"say": "Ben has said OK. Only then do the stand by the door and the notebook get the write.",
                 "mark": ["stand"], "move": [[S_1, "write", 0]],
                 "notes": [["top", "after the OK, not before", "sand"]]},
                {"say": "The stand is a global secondary index by `paymentId`. It answers only eventual reads.",
                 "voice": "The stand is a global secondary index by payment id. It answers only eventual reads.",
                 "mark": ["stand"],
                 "notes": [["left", "--consistent-read: ValidationException", "danger"]]},
                {"say": "Each copy costs a write: 1.0 on the table and 1.0 on `byPayment`.",
                 "voice": "Each copy costs a write: one unit on the table and one unit on the index.",
                 "mark": ["a1", "stand"], "move": [[S_1, "write", 0]]},
                {"say": "If the stand has too little write capacity, the table is throttled too.",
                 "mark": ["stand"],
                 "notes": [["left", "back-pressure from a GSI", "danger"]]},
                {"say": "The notebook is the stream. It keeps each change for up to 24 hours: `INSERT`, then `MODIFY` to SETTLED.",
                 "voice": "The notebook is the stream. It keeps each change for up to twenty-four hours: an insert, then a modify to settled.",
                 "mark": ["book"], "set": {"book": {"rows": 2}},
                 "notes": [["right", "MODIFY: AUTHORIZED to SETTLED", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: create the table
            "part": 4,
            "title": "Back at the door: the payments table",
            "chips": ["`--on-demand-throughput`, `--deletion-protection-enabled`", "24,000 reads and 8,000 writes at most",
                      "`delete-table` fails while protected"],
            "show": BASE + ["stand", "book"],
            "beats": [
                {"say": "Now you open the real shop, on `PAY_PER_REQUEST`. A sale day is many times a quiet night.",
                 "voice": "Now you open the real shop, on demand. A sale day is many times a quiet night.",
                 "mark": ["router"],
                 "notes": [["top", "pk HASH, sk RANGE", "plain"]]},
                {"say": "A cap of 24,000 reads and 8,000 writes throttles a runaway retry loop.",
                 "voice": "A cap of twenty-four thousand reads and eight thousand writes throttles a runaway retry loop.",
                 "mark": ["router"],
                 "notes": [["top", "--on-demand-throughput", "plain"]]},
                {"say": "Two stands, `byPayment` and `byMerchant`, and a stream of new and old images.",
                 "voice": "Two stands, by payment and by merchant, and a stream of new and old images.",
                 "mark": ["stand", "book"]},
                {"say": "Deletion protection blocks `delete-table`. On Local, point-in-time recovery fails with `UnknownOperationException`.",
                 "voice": "Deletion protection blocks a delete of the table. On Local, point in time recovery fails as an unknown operation.",
                 "mark": ["a1"],
                 "notes": [["right", "protected: true", "mint"]]},
                {"say": "Back at the door, Anna brings her next write. When it throttles, which reason do you read first?",
                 "mark": ["anna"], "move": [[A_R, "req", 0], [R_1, "req", 600]]},
            ],
        },
    ],
}
