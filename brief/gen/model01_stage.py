"""The stage of lesson model-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your supermarket, run from one price list with the same columns on each line (a table of
   1,000,000 rows). Four aisles stand around it, a delivery door feeds the front aisle, and the till reads from it.
2. The people: Anna, who keeps the price list and the rules of the door, and Ben, who reads the records at the till.
3. The stake: a new column costs 0.44 ms, but a changed column rewrites each line (2.0 to 2.5 s); one screen needs
   three tables; and the shop outgrows one machine.
4. The search: where the schema lives, and where on the shelves each record goes.
5. The first fix: a store that checks nothing at the door. The schema does not go away: it moves into Ben's
   `displayName`, and the record with `Name` prints `<no name>`.
6. The turn: put the check back at the door (a validator), and put the question at the start of the key, so that one
   shop's day is one run on one aisle (3 rows of 6). For failures, keep each key on three aisles of a ring, with a
   hint for a dead aisle (the place where the picture breaks: a tin sits in one place). The limit: conflicts.
7. The return: Anna, back at the price list, keeps the table for reports and new questions. In your code: which
   question must the store make cheap?

The picture is the analogy of the lesson (brief/retrofit/model-01.md): the supermarket of the video on access
patterns. An aisle in order along the shelf is a sorted key range (a tablet); "everything on offer" is a scan. The
same picture comes back in model-02 and model-04. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The price list is in the middle of the floor. The four
aisles stand around it as a ring: E at the back, A on the right, B at the front, D on the left (clockwise, as on the
ring of the demo). A and D are a mirror pair, and E and B are on the centre line. Ben (u = 6) and the delivery door
(v = -6) are a mirror pair in front of aisle B. Anna and the stopwatch are a mirror pair at the far left and right.
"""

E_A, A_B, B_D, D_E, DOOR, TILL = "ea", "ab", "bd", "de", "door", "till"

ALL = ["list", "e", "a", "b", "d", "anna", "ben", "door", "watch"]
RING_OFF = {E_A: "hide", A_B: "hide", B_D: "hide", D_E: "hide"}
RING_ON = {E_A: "solid", A_B: "solid", B_D: "solid", D_E: "solid"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric supermarket floor. A price list on a clipboard stands in the middle. Four aisle shelves stand "
           "around it as a ring. E is at the back, A is on the right, B is at the front, and D is on the left. "
           "Ben stands in front of aisle B at the till, and a delivery door with a barrier stands next to him. Anna stands at the far "
           "left, and a stopwatch stands at the far right.",
    "legend": [["a record that comes in", "write"], ["a read", "back"], ["a refused record", "kill"]],
    "view": {"wide": [-350, -200, 700, 420], "phone": [-170, -218, 340, 466]},
    "slots": {
        "top": {"wide": [0, -180], "phone": [0, -196]},
        "left": {"wide": [-222, -110], "phone": [0, 194]},
        "right": {"wide": [222, -110], "phone": [0, 222]},
    },
    "things": {
        "list": {"kind": "Form", "at": [0, 0], "phone": [0, 0], "name": "Price list", "tag": "over",
                 "opts": {"rows": [{"label": ""}, {"label": ""}, {"label": ""}, {"label": ""}]}},
        "e": {"kind": "ShopShelf", "at": [-6, 6], "phone": [-4, 4], "name": "Aisle E", "tag": "over"},
        "a": {"kind": "ShopShelf", "at": [6, 6], "phone": [4, 4], "name": "Aisle A"},
        "b": {"kind": "ShopShelf", "at": [6, -6], "phone": [4, -4], "name": "Aisle B"},
        "d": {"kind": "ShopShelf", "at": [-6, -6], "phone": [-4, -4], "name": "Aisle D"},
        "anna": {"kind": "Person", "at": [-10, -10], "phone": None, "name": "Anna",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "watch": {"kind": "Stopwatch", "at": [10, 10], "phone": None, "name": "Stopwatch",
                  "opts": {"value": 0.1}},
        "ben": {"kind": "Person", "at": [6, -11], "phone": [4, -9], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "door": {"kind": "Gate", "at": [11, -6], "phone": [9, -4], "name": "Door",
                 "opts": {"state": "open"}},
    },
    "links": {
        E_A: ["e", "a", {"heads": "end"}],
        A_B: ["a", "b", {"heads": "end"}],
        B_D: ["b", "d", {"heads": "end"}],
        D_E: ["d", "e", {"heads": "end"}],
        DOOR: ["door", "b", {"heads": "end"}],
        TILL: ["b", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: three things that a table makes hard
            "part": 0,
            "title": "A new column is cheap, and a changed column rewrites each row",
            "chips": ["`ADD COLUMN`, `UPDATE`, `ALTER TYPE`", "0.44 ms, then 2.0 to 2.5 s for 1,000,000 rows",
                      "Three tables for one screen, and one machine"],
            "show": ALL,
            "links": RING_OFF,
            "set": {"door": {"state": "open"}, "watch": {"value": 0.1}},
            "beats": [
                {"say": "Anna keeps one price list for your supermarket, with the same columns on each line. In the code, that is a table.",
                 "mark": ["list"],
                 "notes": [["top", "the price list: a table of 1,000,000 rows", "sand"]]},
                {"say": "She adds an empty column to 1,000,000 lines. It takes 0.44 ms.",
                 "voice": "She adds an empty column to one million lines. It takes zero point four four milliseconds.",
                 "mark": ["list"], "set": {"watch": {"value": 0.1}},
                 "notes": [["left", "ADD COLUMN: 0.44 ms", "mint"]]},
                {"say": "Then she changes what one column means. The `UPDATE` writes each row again, for 2.0 to 2.5 seconds.",
                 "voice": "Then she changes what one column means. The update writes each row again, for two point zero to two point five seconds.",
                 "mark": ["list"], "set": {"watch": {"value": 0.9}},
                 "notes": [["left", "ADD COLUMN: 0.44 ms", "mint"], ["right", "UPDATE: 2.0 to 2.5 s", "danger"]]},
                {"say": "Ben needs three tables for one payment screen, and the shop outgrows one machine.",
                 "mark": ["ben"],
                 "notes": [["top", "three tables for one screen", "danger"]]},
                {"say": "So a new store promises to check nothing at the door. Does the schema go away?",
                 "mark": ["door"]},
            ],
        },
        {   # chapter 2, part 2: schema-on-read, and the check back at the door
            "part": 1,
            "title": "A store that checks nothing moves the schema into each reader",
            "chips": ["`displayName` and a `$jsonSchema` validator", "Three shapes stored; `Name` prints `<no name>`",
                      "Under `strict`, old bad documents stay"],
            "show": ALL,
            "links": RING_OFF,
            "set": {"door": {"state": "open"}, "watch": {"value": 0.1}},
            "beats": [
                {"say": "The door stays open, and three shapes of shop record come in, one with `Name` for `name`.",
                 "voice": "The door stays open, and three shapes of shop record come in, one with a typo.",
                 "mark": ["door"],
                 "move": [[DOOR, "write", 0], [DOOR, "write", 700], [DOOR, "write", 1400]],
                 "notes": [["top", "MongoDB stores all three without a word", "plain"]]},
                {"say": "Ben reads them at the till with `displayName`. For the typo, it prints `<no name>`.",
                 "voice": "Ben reads them at the till with display name. For the typo, it prints no name.",
                 "mark": ["ben"], "move": [[TILL, "back", 0]],
                 "notes": [["left", "the typo prints <no name>", "danger"]]},
                {"say": "In the code, the schema now lives in each reader, with each shape that the data ever had.",
                 "mark": ["ben"]},
                {"say": "So Anna puts a `$jsonSchema` validator at the door. At `strict`, the insert with `Name` fails.",
                 "voice": "So Anna puts a validator at the door. At the strict level, the insert with the typo fails.",
                 "mark": ["door"], "set": {"door": {"state": "closed"}}, "move": [[DOOR, "kill", 0]],
                 "notes": [["right", "strict: Document failed validation", "mint"]]},
                {"say": "The level `constraint` even names the old record `M-0077`. But where does each record sit on the shelves?",
                 "voice": "The constraint level even names the old record, M zero zero seven seven. But where does each record sit on the shelves?",
                 "mark": ["door"],
                 "notes": [["right", "constraint names M-0077", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: Bigtable, sorted keys cut into ranges
            "part": 2,
            "title": "A sorted aisle puts one shop's day in one run of 3 rows",
            "chips": ["Row key `M-0042#2026-11-07T...`", "The range read returns 3 rows of 6",
                      "One server per range: a dead one stops writes"],
            "show": ALL,
            "links": RING_OFF,
            "set": {"door": {"state": "closed"}, "watch": {"value": 0.1}},
            "beats": [
                {"say": "Aisle B keeps its products in order, so all the pasta is one short walk.",
                 "mark": ["b"],
                 "notes": [["top", "an aisle in order: a sorted key range", "sand"]]},
                {"say": "In the code, the row key starts with the shop and the day, `M-0042#2026-11-07`, then the time.",
                 "voice": "In the code, the row key starts with the shop and the day, then the time.",
                 "mark": ["b"],
                 "notes": [["left", "M-0042#2026-11-07T08:15:03#pay-81701", "plain"]]},
                {"say": "A range read jumps to the prefix and walks the run. Ben gets 3 rows of 6.",
                 "voice": "A range read jumps to the prefix and walks the run. Ben gets three rows of six.",
                 "mark": ["ben"], "move": [[TILL, "back", 0]],
                 "notes": [["left", "the range read: 3 rows of 6", "mint"]]},
                {"say": "Keys compare as text, so `acct#10` sorts before `acct#9`. Pad the numbers to one width.",
                 "voice": "Keys compare as text, so account ten sorts before account nine. Pad the numbers to one width.",
                 "mark": ["b"],
                 "notes": [["right", "acct#10 sorts before acct#9", "danger"]]},
                {"say": "Each aisle is a tablet of 100 to 200 MB on one server. If it dies, who takes the writes?",
                 "voice": "Each aisle is a tablet of one hundred to two hundred megabytes on one server. If it dies, who takes the writes?",
                 "mark": ["b"],
                 "notes": [["top", "a tablet: one range, one server", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: Dynamo, a ring of copies; the picture breaks at copies
            "part": 3,
            "title": "Each key lives on three aisles, and a hint covers a dead one",
            "chips": ["MD5 ring, N = 3, R + W > N", "`pay-81723` at 79.0%: E, A, B",
                      "Copies conflict: a deleted item can come back"],
            "show": ALL,
            "links": RING_ON,
            "set": {"door": {"state": "closed"}, "watch": {"value": 0.1}},
            "beats": [
                {"say": "Here the picture breaks: Dynamo keeps each key on three aisles. In the code, an aisle is a node.",
                 "mark": ["e"],
                 "notes": [["top", "a tin has one place; Dynamo keeps N = 3", "sand"]]},
                {"say": "`pay-81723` hashes to 79.0% of the ring. Clockwise come node-E, node-A and node-B.",
                 "voice": "Pay eight one seven two three hashes to seventy-nine point zero percent. Clockwise come node E, node A and node B.",
                 "mark": ["e"], "move": [[E_A, "write", 0], [A_B, "write", 900]],
                 "notes": [["top", "pay-81723 at 79.0%: E, A, B", "plain"]]},
                {"say": "A write waits for W = 2 copies, and a read asks R = 2 nodes. So each read meets the latest write.",
                 "voice": "A write waits for two copies, and a read asks two nodes. So each read meets the latest write.",
                 "mark": ["a", "d"],
                 "notes": [["top", "R + W > N: 2 + 2 against 3", "mint"]]},
                {"say": "Then node-E goes down, and node-D keeps the write with a hint.",
                 "voice": "Then node E goes down, and node D keeps the write with a hint.",
                 "mark": ["d"], "dim": ["e"], "move": [[B_D, "write", 0]],
                 "notes": [["left", "a sloppy quorum with hinted handoff", "mint"]]},
                {"say": "Conflicts are the price: a deleted item can come back. Which store fits which question?",
                 "mark": ["a", "d"],
                 "notes": [["top", "a deleted item can come back", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: the families; back to the price list
            "part": 4,
            "title": "The way a store fills its shelves decides what is cheap",
            "chips": ["Key-value, wide-column, document, graph", "Each family makes one question cheap",
                      "New questions and reports still need tables"],
            "callout": ["insight", "Rule", "Choose a store by the question that you must make cheap."],
            "show": ALL,
            "links": RING_OFF,
            "set": {"door": {"state": "closed"}, "watch": {"value": 0.1}},
            "beats": [
                {"say": "Anna looks at four ways to fill the shelves, one for each family.",
                 "mark": ["list"]},
                {"say": "Key-value is Dynamo: a closed box behind each key. Wide-column is Bigtable: sorted rows in partitions.",
                 "mark": ["a", "d"],
                 "notes": [["left", "key-value: DynamoDB", "plain"], ["right", "wide-column: Cassandra", "plain"]]},
                {"say": "A document store sees inside the value, so a payment can hold its refunds. A graph store keeps the connections.",
                 "mark": ["e"],
                 "notes": [["left", "document: MongoDB", "plain"], ["right", "graph: SQL and Neo4j", "plain"]]},
                {"say": "And each store has a schema: the door refused the bad record.",
                 "mark": ["door"],
                 "notes": [["top", "no schema? Each store asks for a key", "danger"]]},
                {"say": "Back at the price list, Anna keeps the table for reports and new questions. Which question must your store make cheap?",
                 "mark": ["list"],
                 "notes": [["top", "which question must be cheap?", "mint"]]},
            ],
        },
    ],
}
