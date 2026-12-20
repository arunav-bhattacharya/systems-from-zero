"""The stage of lesson model-08: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the fraud room of your payment service at 09:12. The team flags account A-3101 and wants each account
   that shares a phone or a device with it, up to three steps away.
2. The people: Leo keeps the links in a table (account_identifier), and Mia keeps a pinboard of photos and strings.
3. The stake: in the table, each step costs two index lookups and a self join, and the planner guesses worse at each
   join.
4. The search: one step from near: a finger on the photo of A-3101, along its strings.
5. The first fix: walk with no bound and no filter. It fails at step 3: one kiosk brings in four more customers, and
   2 paths become 14.
6. The turn: the list by the door finds the first photo (a uniqueness constraint, 44 hits down to 19), and each walk
   gets a bound and a filter for the busy node. The limit: the database sees only the strings that it follows.
7. The return: the next morning A-3101 is flagged again, and the walk is bounded. In your code: which walk has no
   upper bound?

The picture is the analogy of the lesson (brief/retrofit/model-08.md): the pinboard of a fraud investigator, a photo
for each account and phone, a string for each link, and the list by the door as the index. Each number of the stage is
a number of the lesson text. The identifier between A-3102 and A-3103 has no name in the lesson, so the stage gives it
none.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The board runs from left to right across the middle:
A-3101, then P-0177 and D-77 as a pair (two paths), then A-3102, one shared identifier, A-3103 and the kiosk at the
back right. Each string runs along one u or one v. The list by the door is at the far left with a string to A-3101.
Leo and the table are at the front left, and Mia stands at the front right.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor laid out as a pinboard. Framed photos of accounts, phones and devices stand in a chain "
           "from left to right, with strings between them. A paper list by the door stands at the far left. Leo stands "
           "at a table of rows at the front left, and Mia, the investigator, stands at the front right.",
    "legend": [["a step along a string", "req"], ["a lookup in a list or a table", "msg"],
               ["the flood through one busy node", "heavy"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -130, 340, 510]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -108]},
        "left": {"wide": [-230, -128], "phone": [0, 318]},
        "right": {"wide": [230, -128], "phone": [0, 349]},
    },
    "things": {
        "s": {"kind": "Photo", "at": [-7, -4], "phone": [12, -12], "name": "A-3101"},
        "p": {"kind": "Photo", "at": [-7, 2], "phone": [12, -6], "name": "P-0177"},
        "d": {"kind": "Photo", "at": [-1, -4], "phone": [6, -12], "name": "D-77"},
        "a2": {"kind": "Photo", "at": [-1, 2], "phone": [6, -6], "name": "A-3102"},
        "x": {"kind": "Photo", "at": [-1, 8], "phone": [6, 0], "name": "shared ID"},
        "a3": {"kind": "Photo", "at": [5, 8], "phone": [0, 0], "name": "A-3103"},
        "k": {"kind": "Photo", "at": [5, 14], "phone": [0, 6], "name": "D-KIOSK"},
        "list": {"kind": "NameList", "at": [-13, -4], "phone": [12, -16], "name": "List by the door",
                 "opts": {"lines": 4}},
        "table": {"kind": "Table", "at": [-2, -12], "phone": None, "name": "account_identifier",
                  "opts": {"rows": 4, "cols": 2}},
        "leo": {"kind": "Person", "at": [2, -12], "phone": None, "name": "Leo",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "mia": {"kind": "Person", "at": [14, 2], "phone": [-6, 0], "name": "Mia",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "light",
                         "hair": "#6b4a2e"}},
    },
    "links": {
        "sp": ["s", "p", {"heads": "none"}],
        "sd": ["s", "d", {"heads": "none"}],
        "pa": ["p", "a2", {"heads": "none"}],
        "da": ["d", "a2", {"heads": "none"}],
        "ax": ["a2", "x", {"heads": "none"}],
        "xa": ["x", "a3", {"heads": "none"}],
        "ak": ["a3", "k", {"heads": "none"}],
        "ls": ["list", "s", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: two lookups per step in a table, one string on the board
            "part": 0,
            "title": "A table pays two lookups per step; the board follows a string",
            "chips": ["`account_identifier` with two indexes", "Two lookups and a self join per step",
                      "Each join makes the row guess worse"],
            "callout": ["insight", "Rule", "A graph changes the price of a step. The fan-out stays."],
            "show": ["s", "p", "d", "a2", "x", "a3", "k", "list", "table", "leo", "mia"],
            "beats": [
                {"say": "At 09:12, the fraud team flags `A-3101`. Who shares a phone or a device with it?",
                 "voice": "At nine twelve, the fraud team flags one account. Who shares a phone or a device with it?",
                 "mark": ["s"],
                 "notes": [["top", "flagged at 09:12: A-3101", "sand"]]},
                {"say": "Leo keeps the links in a table. Each step costs two index lookups and a self join.",
                 "voice": "Leo keeps the links in a table. Each step costs two index lookups and a self join.",
                 "mark": ["table"],
                 "notes": [["left", "two lookups and a self join per step", "plain"]]},
                {"say": "Three steps are six joins, and the planner guesses worse at each one. The recursive CTE finds 8 accounts.",
                 "voice": "Three steps are six joins, and the planner guesses worse at each one. The recursive query finds eight accounts.",
                 "mark": ["leo"],
                 "notes": [["left", "the recursive CTE: 8 accounts", "plain"]]},
                {"say": "Mia keeps a pinboard: a photo for each account and phone, a string for each link.",
                 "mark": ["mia"],
                 "notes": [["top", "a photo for each node, a string per link", "sand"]]},
                {"say": "Mia puts a finger on `A-3101` and follows the strings. In the code, a step reads the next record.",
                 "voice": "Mia puts a finger on that photo and follows the strings. In the code, a step reads the next record.",
                 "mark": ["s"], "move": [["sp", "req", 0], ["sd", "req", 0]],
                 "notes": [["right", "Expand(All) uses no index", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the photo, the string, and the drawing of a query
            "part": 1,
            "title": "A Cypher pattern draws the photos and the string it wants",
            "chips": ["`MATCH (a:Account)-[:USES]->(x)`", "Round brackets are nodes, arrows are relationships",
                      "A fact about three things needs its own node"],
            "show": ["s", "p", "d", "a2", "x", "a3", "k", "list", "table", "leo", "mia"],
            "beats": [
                {"say": "On the board, a photo is a node, and a string is a relationship with a type, such as USES.",
                 "voice": "On the board, a photo is a node, and a string is a relationship with a type, such as uses.",
                 "mark": ["s", "p"], "move": [["sp", "req", 0]],
                 "notes": [["top", "(:Account)-[:USES]->(:Phone)", "plain"]]},
                {"say": "A node has labels and properties. A transfer string can carry `amountMinor: 95000`, that is 950.00.",
                 "voice": "A node has labels and properties. A transfer string can carry an amount, such as nine hundred fifty.",
                 "mark": ["a2"],
                 "notes": [["top", "amountMinor: 95000 is 950.00", "plain"]]},
                {"say": "Cypher draws the shape that Mia looks for. Round brackets are nodes, and an arrow is a string.",
                 "mark": ["mia"],
                 "notes": [["top", "MATCH (a)-[:USES]->(x)", "plain"]]},
                {"say": "`MATCH` finds each place where the drawing fits. `MERGE` finds the pattern, or creates it.",
                 "voice": "Match finds each place where the drawing fits. Merge finds the pattern, or creates it.",
                 "mark": ["p", "d"], "move": [["pa", "req", 0], ["da", "req", 0]]},
                {"say": "GQL, the ISO standard graph language, came out in 2024. So how far does the finger go?",
                 "voice": "G Q L, the standard graph language, came out in twenty twenty-four. So how far does the finger go?",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 3, part 3: the repeated step, and the kiosk at step 3
            "part": 2,
            "title": "The walk from A-3101 jumps from 2 paths to 14 at step 3",
            "chips": ["A quantified path pattern, `{1,3}`", "2, 2, then 14 paths; 8 accounts",
                      "One kiosk brings in four more customers"],
            "show": ["s", "p", "d", "a2", "x", "a3", "k", "list", "table", "leo", "mia"],
            "beats": [
                {"say": "Mia repeats the step one to three times. In Cypher, that is a quantified path pattern, `{1,3}`.",
                 "voice": "Mia repeats the step one to three times. In Cypher, that is a quantified path pattern.",
                 "mark": ["mia"],
                 "notes": [["top", "the step in brackets, then {1,3}", "plain"]]},
                {"say": "Step 1 reaches `A-3102` along 2 paths, through `P-0177` and through `D-77`.",
                 "voice": "Step one reaches the next account along two paths, through one phone and through one device.",
                 "mark": ["a2"], "move": [["sp", "req", 0], ["sd", "req", 0], ["pa", "req", 700], ["da", "req", 700]],
                 "notes": [["top", "step 1: 2 paths", "plain"]]},
                {"say": "Step 2 reaches `A-3103`, again along 2 paths.",
                 "voice": "Step two reaches one more account, again along two paths.",
                 "mark": ["a3"], "move": [["ax", "req", 0], ["xa", "req", 700]],
                 "notes": [["top", "step 2: 2 paths", "plain"]]},
                {"say": "Step 3 gives 14 paths to 6 accounts. `A-3103` used a store kiosk, and four customers signed in there.",
                 "voice": "Step three gives fourteen paths to six accounts. That account used a store kiosk, and four customers signed in there.",
                 "mark": ["k"], "move": [["ak", "heavy", 0]],
                 "notes": [["top", "step 3: 14 paths to 6 accounts", "danger"]]},
                {"say": "The query returns 8 accounts, the same 8 as the CTE. But where does each walk start?",
                 "voice": "The query returns eight accounts, the same eight as the recursive query. But where does each walk start?",
                 "mark": ["s"]},
            ],
        },
        {   # chapter 4, part 4: the list by the door, and the busy kiosk; back to the first scene
            "part": 3,
            "title": "The list by the door finds the start; the kiosk floods the walk",
            "chips": ["`CREATE CONSTRAINT ... REQUIRE a.id IS UNIQUE`", "44 database hits, then 19",
                      "A supernode brings in each of its accounts"],
            "callout": ["warn", "Rule", "Give each walk an upper bound, and filter or cap the busy node."],
            "show": ["s", "p", "d", "a2", "x", "a3", "k", "list", "table", "leo", "mia"],
            "beats": [
                {"say": "With no index, the query reads each account and checks its id: 44 hits in all.",
                 "voice": "With no index, the query reads each account and checks its ID: forty-four hits in all.",
                 "mark": ["s"],
                 "notes": [["top", "NodeByLabelScan: 44 hits in all", "danger"]]},
                {"say": "With a uniqueness constraint, the list by the door finds `A-3101` at once: 19 hits.",
                 "voice": "With a uniqueness constraint, the list by the door finds the photo at once: nineteen hits.",
                 "mark": ["list"], "move": [["ls", "msg", 0]],
                 "notes": [["top", "NodeUniqueIndexSeek: 19 hits in all", "mint"]]},
                {"say": "The kiosk links 5 accounts, more than any other identifier. A real kiosk can link 50,000.",
                 "voice": "The kiosk links five accounts, more than any other identifier. A real kiosk can link fifty thousand.",
                 "mark": ["k"], "move": [["ak", "heavy", 0]],
                 "notes": [["right", "D-KIOSK: 5 accounts, a supernode", "danger"]]},
                {"say": "Here the pinboard breaks. Mia sees each string, and a walk sees only the strings that it follows.",
                 "mark": ["mia"]},
                {"say": "Next morning, the walk from `A-3101` has a bound and skips the kiosk. Which walk in your code has no bound?",
                 "voice": "Next morning, the walk from the flagged account has a bound and skips the kiosk. Which walk in your code has no bound?",
                 "mark": ["s"], "move": [["sp", "req", 0], ["sd", "req", 0]],
                 "notes": [["top", "a bound {1,3} and a filter on the kiosk", "mint"]]},
            ],
        },
    ],
}
