"""The stage of lesson cache-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the cloakroom at the party of your card company. Ben, the one clerk, keeps the things of the payments
   app: a ticket is a key, a coat is a value (Redis).
2. The people: Ben, the clerk, and Mia, a guest who comes back to the counter again and again (a client).
3. The stake: Mia keeps payment 43 as one closed bag. She takes the full bag out to change one status and hands it back,
   and a change by another guest in between is lost.
4. The search: watch the room that the coats take. A few coats lie on one chair; at the 129th coat they move to the
   rail, and the key grows from 1,072 to 10,956 bytes.
5. The first fix that fails: give each tiny value its own ticket. Each hanger and ticket costs 55 bytes before the coat,
   so 40 million keys are about 2.2 GB of bookkeeping.
6. The turn: pack small values in one bag on a chair (fields of a small hash, 9 bytes each), keep a ranking in score
   order on a board (the sorted set), and hand out a big pile in pages (SSCAN, UNLINK).
7. The return: at the next party, Mia's change is one HSET, and Ben never stops for one big pile. In your code: which
   key grows with no limit?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the cloakroom
of the lesson on joins (sql-03), with the same clerk Ben. A few coats on one chair are a listpack, and the rail split by
the last digit of the ticket is the hash table, the picture that the course already uses for a hash table. The ranking
board is where the picture breaks (the analogy says so): a cloakroom keeps no list in score order. Each number of the
stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Ben's counter is on the centre line. The chair and the
rail are a mirror pair at the back, with links to Ben along v = 0 and u = 0. Mia and the stopwatch are a mirror pair in
front; Mia's link to Ben runs along u = 0. The ranking board is on the centre line at the front.
"""

MB, BC, BR = "mb", "bc", "br"     # Mia and Ben, Ben and the chair, Ben and the rail

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cloakroom. Ben stands behind a counter in the middle. A chair with a small pile of coats stands "
           "at the back left. A coat rail with tickets on the coats stands at the back right. Mia, a guest, stands "
           "in front on the left, and a stopwatch stands in front on the right. A ranking board stands at the front.",
    "legend": [["a command from Mia", "req"], ["an answer", "back"], ["coats that Ben moves to the rail", "write"],
               ["a read of a full big key", "heavy"]],
    "view": {"wide": [-350, -196, 700, 446], "phone": [-170, -205, 340, 476]},
    "slots": {
        "top": {"wide": [0, -176], "phone": [0, -188]},
        "left": {"wide": [-228, 30], "phone": [0, 196]},
        "right": {"wide": [228, 30], "phone": [0, 226]},
    },
    "things": {
        "ben": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Ben, clerk",
                "opts": {"sign": "cloaks", "skin": "deep", "hair": "#1f1a17", "glasses": True, "shirt": "blue"}},
        "chair": {"kind": "CoatChair", "at": [-11, 0], "phone": [-8, 0], "name": "Chair", "tag": "over",
                  "opts": {"coats": 3}},
        "rail": {"kind": "CoatRail", "at": [0, 11], "phone": [0, 8], "name": "Coat rail", "tag": "over",
                 "opts": {"coats": ["navy", "red", "camel", ["green", "gap"]], "signs": ["0", "1", "2"]}},
        "mia": {"kind": "Person", "at": [0, -8], "phone": [0, -7], "name": "Mia",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light",
                         "hair": "#6b4a2e"}},
        "watch": {"kind": "Stopwatch", "at": [8, 0], "phone": [7, 0], "name": "Stopwatch", "opts": {"value": .05}},
        "board": {"kind": "LineSheet", "at": [7, -7], "phone": [8, -8], "name": "Ranking board",
                  "opts": {"title": "ranking", "lines": ["line", "line", "line", "line"]}},
    },
    "links": {
        MB: ["mia", "ben", {"heads": "both"}],
        BC: ["ben", "chair", {"heads": "both"}],
        BR: ["ben", "rail", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: one closed bag loses a change; a hash changes one field
            "part": 0,
            "title": "One bag loses a change, a hash keeps it",
            "chips": ["`HSET payment:43 status settled`", "One field changes in one command",
                      "GET, change, SET: a change is lost"],
            "show": ["ben", "chair", "rail", "mia", "watch"],
            "set": {"chair": {"coats": 3}, "rail": {"coats": ["navy", "red", "camel", ["green", "gap"]]}},
            "beats": [
                {"say": "At your card company's party, Ben runs the cloakroom. A ticket is a key, and a coat is a value.",
                 "mark": ["ben"],
                 "notes": [["top", "the cloakroom: Redis", "sand"]]},
                {"say": "Mia keeps payment 43 as one closed bag. To change its status, she takes out the full bag.",
                 "voice": "Mia keeps payment forty-three as one closed bag. To change its status, she takes out the full bag.",
                 "mark": ["mia"], "move": [[MB, "req", 0], [MB, "back", 900, "back"]]},
                {"say": "Another guest writes into the bag first. Mia's old copy then wipes out that change.",
                 "mark": ["ben"], "move": [[MB, "req", 0]],
                 "notes": [["left", "GET, change, SET: a change is lost", "danger"]]},
                {"say": "In the code, the bag is a JSON string. A hash is a bag with pockets, and `HSET` changes one pocket.",
                 "voice": "In the code, the bag is a Jason string. A hash is a bag with pockets, and H set changes one pocket.",
                 "mark": ["mia"], "move": [[MB, "req", 0], [MB, "back", 900, "back"]],
                 "notes": [["left", "HSET: one field in one command", "mint"]]},
                {"say": "So pick the type by the operation. How much room does each type take?"},
            ],
        },
        {   # chapter 2, part 2: a few coats on one chair, then the rail at coat 129
            "part": 1,
            "title": "Coat 129 sends all coats to the rail",
            "chips": ["`OBJECT ENCODING board`", "listpack, then skiplist at member 129",
                      "The key grows ten times, and stays big"],
            "callout": ["insight", "Rule", "One limit is enough: 129 members or one value of 65 bytes."],
            "show": ["ben", "chair", "rail", "mia", "watch"],
            "set": {"chair": {"coats": 3}, "rail": {"coats": [["navy", "gap"], ["red", "gap"], ["camel", "gap"], ["green", "gap"]]}},
            "beats": [
                {"say": "With a few coats, Ben lays them on one chair and looks through the pile from the top.",
                 "mark": ["chair"], "move": [[BC, "req", 0]],
                 "notes": [["left", "a listpack: entries side by side", "sand"]]},
                {"say": "Up to 128 coats, that walk is cheap. At the 129th coat, Ben moves each coat to the rail.",
                 "voice": "Up to one hundred twenty-eight coats, that walk is cheap. At the one hundred twenty-ninth coat, Ben moves each coat to the rail.",
                 "mark": ["rail"], "set": {"chair": {"coats": 0}, "rail": {"coats": ["navy", "red", "camel", "green"]}},
                 "move": [[BC, "back", 0, "back"], [BR, "write", 900]]},
                {"say": "Hangers and tickets take more room than coats. One sorted set grew from 1,072 to 10,956 bytes.",
                 "voice": "Hangers and tickets take more room than coats. One sorted set grew from one thousand seventy-two to ten thousand nine hundred fifty-six bytes.",
                 "mark": ["rail"], "set": {"chair": {"coats": 0}, "rail": {"coats": ["navy", "red", "camel", "green"]}},
                 "notes": [["right", "member 129: 1,072 to 10,956 bytes", "danger"]]},
                {"say": "In the code, `OBJECT ENCODING` shows the change. The coats stay on the rail when guests leave.",
                 "voice": "In the code, object encoding shows the change. The coats stay on the rail when guests leave.",
                 "mark": ["rail"], "set": {"chair": {"coats": 0}, "rail": {"coats": ["navy", "red", "camel", "green"]}},
                 "notes": [["right", "the switch goes one way", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: a fixed cost for each ticket, and the bag of small values
            "part": 2,
            "title": "Each ticket costs 55 bytes, a pocket 9",
            "chips": ["100,000 keys with the value `done`", "55 bytes a key, 78 with a TTL, 9 as a field",
                      "40 million keys: 2.2 GB of bookkeeping"],
            "show": ["ben", "chair", "rail", "mia", "watch"],
            "set": {"chair": {"coats": 0}, "rail": {"coats": ["navy", "red", "camel", "green"]}},
            "beats": [
                {"say": "Ben weighs 100,000 tiny keys. Each costs 55 bytes, and the useful part is about 14.",
                 "voice": "Ben weighs one hundred thousand tiny keys. Each costs fifty-five bytes, and the useful part is about fourteen.",
                 "mark": ["rail"],
                 "notes": [["right", "a tiny key: 55 bytes", "danger"]]},
                {"say": "The rest is the hanger and the ticket. A key with a TTL costs 78 bytes.",
                 "voice": "The rest is the hanger and the ticket. A key with a deadline costs seventy-eight bytes.",
                 "mark": ["rail"],
                 "notes": [["right", "with a TTL: 78 bytes", "danger"]]},
                {"say": "In the code, 40 million session keys at 55 bytes are about 2.2 GB of bookkeeping alone.",
                 "voice": "In the code, forty million session keys at fifty-five bytes are about two point two gigabytes of bookkeeping alone.",
                 "mark": ["ben"],
                 "notes": [["top", "40 million keys: about 2.2 GB", "danger"]]},
                {"say": "So Ben puts 100 small values in one bag on a chair. Each value now costs 9 bytes.",
                 "voice": "So Ben puts one hundred small values in one bag on a chair. Each value now costs nine bytes.",
                 "mark": ["chair"], "set": {"chair": {"coats": 4}}, "move": [[BC, "write", 0]],
                 "notes": [["left", "a field of a small hash: 9 bytes", "mint"]]},
                {"say": "The bag has one deadline for all its values. Then the guests want a ranking.",
                 "mark": ["chair"], "set": {"chair": {"coats": 4}}},
            ],
        },
        {   # chapter 4, part 4: the ranking board, where the picture breaks
            "part": 3,
            "title": "The third place is rank 2",
            "chips": ["`ZREVRANK merchants:today m-anna`", "Ranks from 0, ties by name, scores as doubles",
                      "A rank on screen is off by one"],
            "callout": ["warn", "Rule", "Add one to a rank before a person sees it."],
            "show": ["ben", "chair", "rail", "mia", "watch", "board"],
            "set": {"chair": {"coats": 4}, "rail": {"coats": ["navy", "red", "camel", "green"]}},
            "beats": [
                {"say": "A cloakroom has no list in score order, so Ben adds a board. In the code, that is a sorted set.",
                 "mark": ["board"],
                 "notes": [["top", "a sorted set: kept in score order", "plain"]]},
                {"say": "The shop `m-anna` is third, and `ZREVRANK` answers 2. Ranks start at 0.",
                 "voice": "The shop M Anna is third, and Z rev rank answers two. Ranks start at zero.",
                 "mark": ["board"], "move": [[MB, "req", 0], [MB, "back", 800, "back"]],
                 "set": {"board": {"lines": ["line", "line", ["line", True], "line"]}},
                 "notes": [["top", "third place: rank 2", "danger"]]},
                {"say": "Shops `m-anna` and `m-bert` both have 5. Ties sort by name, and `REV` flips them too.",
                 "voice": "Shops M Anna and M Bert both have five. Ties sort by name, and reverse flips them too.",
                 "mark": ["board"],
                 "notes": [["top", "a tie sorts by name, byte by byte", "plain"]]},
                {"say": "Scores are doubles, so 9007199254740993 came back as 9007199254740992. Store cents below 2^53.",
                 "voice": "Scores are doubles, so one very large whole number came back one lower. Store cents below two to the fifty-third.",
                 "mark": ["board"],
                 "notes": [["top", "store cents as whole numbers below 2^53", "plain"]]},
                {"say": "The board stays small. But one set of flagged cards grows for two years.",
                 "mark": ["rail"]},
            ],
        },
        {   # chapter 5, part 5: one big key holds the one clerk; back to the first scene
            "part": 4,
            "title": "One big pile makes each guest wait",
            "chips": ["`SMEMBERS flagged:cards`", "A PING waited 48 to 56 ms",
                      "Read in pages, delete with `UNLINK`"],
            "show": ["ben", "chair", "rail", "mia", "watch"],
            "set": {"chair": {"coats": 4}, "rail": {"coats": ["navy", "red", "camel", "green"]}},
            "beats": [
                {"say": "The flagged cards started at 50. Two years later, the set holds a million.",
                 "voice": "The flagged cards started at fifty. Two years later, the set holds a million.",
                 "mark": ["rail"],
                 "notes": [["right", "flagged:cards: 1,000,000 members", "danger"]]},
                {"say": "A report reads all of it with one `SMEMBERS`. For 50 to 62 ms, Ben serves nobody.",
                 "voice": "A report reads all of it with one S members. For fifty to sixty-two milliseconds, Ben serves nobody.",
                 "mark": ["ben"], "move": [[BR, "heavy", 0, "back"]]},
                {"say": "Mia sends a PING during that read. It waits 48 to 56 ms, not 0.3 ms.",
                 "voice": "Mia sends a ping during that read. It waits forty-eight to fifty-six milliseconds, not zero point three.",
                 "mark": ["watch"], "set": {"watch": {"value": .75}}, "move": [[MB, "req", 0], [MB, "back", 2400, "back"]],
                 "notes": [["left", "PING: 48 to 56 ms, not 0.3 ms", "danger"]]},
                {"say": "So Ben hands the pile out in pages with `SSCAN`, and `UNLINK` frees it on another thread.",
                 "voice": "So Ben hands the pile out in pages with S scan, and unlink frees it on another thread.",
                 "mark": ["ben"], "set": {"watch": {"value": .05}}, "move": [[BR, "back", 0, "back"], [BR, "back", 800, "back"]],
                 "notes": [["left", "SSCAN in pages, UNLINK to delete", "mint"]]},
                {"say": "At the next party, Mia's change is one `HSET`, and nobody waits. Which key in your code grows with no limit?",
                 "voice": "At the next party, Mia's change is one H set, and nobody waits. Which key in your code grows with no limit?",
                 "mark": ["mia"], "move": [[MB, "req", 0], [MB, "back", 700, "back"]]},
            ],
        },
    ],
}
