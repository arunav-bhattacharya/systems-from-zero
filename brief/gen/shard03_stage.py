"""The stage of lesson shard-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your cloakroom, with the coat rail of the lesson on Redis Cluster: hooks, clerks and a board that says
   which clerk looks after which hooks.
2. The people: Leo, the manager who keeps the board and decides the moves (the rebalancer), and Mia, a guest who keeps
   her own copy of the board (a client with its own map).
3. The stake: a new clerk starts, and with "ticket mod clerks" 91,032 of 100,000 coats change hooks, most of them
   from one old clerk to another.
4. The search: which coats move, and who carries them.
5. The first fix: fixed hooks that move whole (8,955 coats). But the count of hooks is fixed, a stretch of a sorted
   rail must split to grow, and an automatic move away from a slow clerk takes the full cloakroom to 0.
6. The turn: many fixed hooks with many divisors (480), a full stretch that splits at its middle coat, a person who
   approves each move (4,520 a second in each second), and a clerk who points: MOVED corrects the copy of the board,
   ASK sends one request and leaves it.
7. The return: the cloakroom serves again, and Mia's board names the new clerk. In your code: where does the map live
   in your client?

The picture is the analogy of the lesson (brief/retrofit/shard-03.md): the coat rail of cache-10, with fixed hooks
(slots or partitions), clerks (nodes) and a board (the map). A clerk who points you to another clerk is MOVED, and
"ask her, just this once" is ASK. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail is in the centre. Clerk A (left) and clerk C,
the new clerk (right), are a mirror pair; clerk B stands at the back and Mia at the front, both on the centre line.
Mia has a link to A (along v = -10) and to C (along u = 10), and B has a link to A (along u = -8) and to C (along
v = 8). The phone drawing puts Mia between the clerks and the rail in front of her, so that her links stay short. Leo (upper left) and the gauge (upper right) are a second mirror pair. Mia's copy of the board stands at
her left.
"""

M_A, M_C, B_A, B_C = "ma", "mc", "ba", "bc"   # Mia to A, Mia to C, B to A, B to C

COATS = ["navy", "red", "camel", "grey"]
CLERK = {"skin": "light", "hair": "#6b4a2e", "shirt": "purple"}
BASE = ["rail", "ca", "cb", "cc", "mia", "leo"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cloakroom. A coat rail stands in the centre. Clerk A stands at a desk on the left, clerk B at "
           "the back, and clerk C, the new clerk, on the right. Mia, a guest, stands at the front with her own copy of "
           "the board. Leo, the manager, stands at the upper left, and a gauge stands at the upper right.",
    "legend": [["coats that move", "write"], ["a request", "req"], ["an answer", "back"]],
    "view": {"wide": [-350, -200, 700, 452], "phone": [-170, -212, 340, 512]},
    "slots": {
        "top": {"wide": [0, -180], "phone": [0, -192]},
        "left": {"wide": [-225, -130], "phone": [0, 246]},
        "right": {"wide": [225, -130], "phone": [0, 274]},
    },
    "things": {
        "rail": {"kind": "CoatRail", "at": [0, 0], "phone": [7, -7], "name": "The rail",
                 "opts": {"coats": COATS}},
        "ca": {"kind": "ServiceDesk", "at": [-8, -10], "phone": [-6, -1], "name": "Clerk A",
               "opts": dict(CLERK, sign="A")},
        "cc": {"kind": "ServiceDesk", "at": [10, 8], "phone": [1, 6], "name": "Clerk C",
               "opts": dict(CLERK, sign="C", skin="deep", hair="#1f1a17", shirt="green")},
        "cb": {"kind": "ServiceDesk", "at": [-8, 8], "phone": [-6, 6], "name": "Clerk B", "tag": "over",
               "opts": dict(CLERK, sign="B", skin="medium", hair="#2b211c", shirt="blue")},
        "mia": {"kind": "Person", "at": [10, -10], "phone": [1, -1], "name": "Mia",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light",
                         "hair": "#a0703c"}},
        "card": {"kind": "NoteCard", "at": [5, -13], "phone": [4, -12], "name": "Mia's board",
                 "opts": {"title": "Mia's map", "rows": ["slot 0: A", "", ""]}},
        "leo": {"kind": "Person", "at": [-12, 2], "phone": [-13, 5], "name": "Leo, manager", "tag": "over",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "gauge": {"kind": "Gauge", "at": [-2, 12], "phone": [-5, 11], "name": "Clerk B's load", "tag": "over",
                  "opts": {"value": 0.88}},
    },
    "links": {
        M_A: ["mia", "ca", {"heads": "end"}],
        M_C: ["mia", "cc", {"heads": "end"}],
        B_A: ["cb", "ca", {"heads": "end"}],
        B_C: ["cb", "cc", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: hash mod N moves 91% of the keys
            "part": 0,
            "title": "Ticket mod clerks moves 91% of coats",
            "chips": ["`h mod 10` against `h mod 11`", "91,032 of 100,000 keys move",
                      "Old nodes trade keys with each other"],
            "show": ["rail", "ca", "cb", "cc", "mia", "leo"],
            "links": {M_A: "hide", M_C: "hide", B_C: "hide"},
            "beats": [
                {"say": "Your cloakroom has 10 clerks and 100,000 coats. Each coat hangs at its ticket mod 10.",
                 "voice": "Your cloakroom has ten clerks and one hundred thousand coats. Each coat hangs at its ticket modulo ten.",
                 "mark": ["rail"], "dim": ["cc"],
                 "notes": [["top", "a coat: a key; a clerk: a node", "sand"]]},
                {"say": "Clerk C starts as the eleventh clerk, so the rule becomes ticket mod 11.",
                 "voice": "Clerk C starts as the eleventh clerk, so the rule becomes ticket modulo eleven.",
                 "mark": ["cc"]},
                {"say": "Then 91,032 of the 100,000 coats change hooks. Most go from one old clerk to another.",
                 "voice": "Then ninety-one thousand thirty-two of the one hundred thousand coats change hooks. Most go from one old clerk to another.",
                 "mark": ["cb", "ca"], "move": [[B_A, "write", 0], [B_A, "write", 400], [B_A, "write", 800]],
                 "notes": [["top", "hash mod N: 91,032 of 100,000 move", "danger"]]},
                {"say": "Clerk C needs only a fair share: 1/11 of the coats. In the code, each key above that is waste.",
                 "voice": "Clerk C needs only a fair share: one eleventh of the coats. In the code, each key above that is waste.",
                 "mark": ["cc"],
                 "notes": [["top", "the least any design moves: 1/11", "plain"]]},
                {"say": "So Leo fixes the hooks in place, and the clerks trade whole hooks.",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 2, part 2: fixed partitions, moved whole
            "part": 1,
            "title": "Whole hooks move, then the board flips",
            "chips": ["`hash mod P`, then a table of owners", "node-11 takes 90 of 1,000; 8,955 keys move",
                      "12 partitions: a 13th node gets none"],
            "callout": ["insight", "Rule", "Choose P one time, for the size in some years, with many divisors."],
            "show": BASE,
            "links": {M_A: "hide", M_C: "hide", B_A: "hide"},
            "beats": [
                {"say": "Leo hangs 1,000 fixed hooks, 100 for each clerk. A coat never changes its hook.",
                 "voice": "Leo hangs one thousand fixed hooks, one hundred for each clerk. A coat never changes its hook.",
                 "mark": ["rail"],
                 "notes": [["top", "key to partition: hash mod P", "plain"]]},
                {"say": "Clerk C takes whole hooks until it holds 90. Only 8,955 coats move.",
                 "voice": "Clerk C takes whole hooks until it holds ninety. Only eight thousand nine hundred fifty-five coats move.",
                 "mark": ["cc"], "move": [[B_C, "write", 0], [B_C, "write", 400], [B_C, "write", 800]],
                 "notes": [["top", "90 partitions: 8,955 keys, from all 10", "mint"]]},
                {"say": "Each old clerk copies a hook while it serves, then the board names the new owner.",
                 "mark": ["leo"],
                 "notes": [["top", "copy, then switch the map, then drop", "plain"]]},
                {"say": "In the code, a hook is a partition. Notion keeps 480 of them, because 480 has many divisors.",
                 "voice": "In the code, a hook is a partition. Notion keeps four hundred eighty of them, because four hundred eighty has many divisors.",
                 "mark": ["rail"],
                 "notes": [["top", "480 shards on 32, then 96 machines", "plain"]]},
                {"say": "But the count is fixed: with 12 hooks, a thirteenth clerk gets none. Can the hooks grow?",
                 "voice": "But the count is fixed: with twelve hooks, a thirteenth clerk gets none. Can the hooks grow?",
                 "mark": ["rail"],
                 "notes": [["top", "a new P moves most keys", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: ranges split as they grow
            "part": 2,
            "title": "A full stretch splits at its middle",
            "chips": ["`DynamicRanges.insert`, `maxKeys`", "A range splits at its median key",
                      "Time-ordered keys still hit the last range"],
            "show": BASE,
            "set": {"rail": {"coats": COATS, "signs": ["1", "2"]}},
            "links": {M_A: "hide", M_C: "hide", B_A: "hide"},
            "beats": [
                {"say": "Some stores keep coats in ticket order, in stretches of the rail. Nobody knows ahead how full a stretch gets.",
                 "mark": ["rail"],
                 "notes": [["top", "a stretch: a key range", "sand"]]},
                {"say": "A stretch that passes its limit splits at its middle coat. MongoDB uses 128 MB as the limit.",
                 "voice": "A stretch that passes its limit splits at its middle coat. MongoDB uses one hundred twenty-eight megabytes as the limit.",
                 "mark": ["rail"], "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}},
                 "notes": [["top", "split at the median key", "plain"]]},
                {"say": "A split moves no coat. It only makes a new unit that a clerk can take whole.",
                 "mark": ["cc"], "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}},
                 "move": [[B_C, "write", 0]]},
                {"say": "In the code, time-ordered tickets still land on the last stretch, however often it splits.",
                 "mark": ["rail"], "set": {"rail": {"coats": ["navy", "red", ["camel", "mark"], ["grey", "mark"]],
                                                    "signs": ["1", "2", "3"]}},
                 "notes": [["top", "time-ordered keys: always the last range", "danger"]]},
                {"say": "Then one hook gets busy, and its clerk slows down. Leo's board reacts by itself.",
                 "mark": ["cb"], "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}}},
            ],
        },
        {   # chapter 4, part 4: automatic moves can cascade
            "part": 3,
            "title": "An automatic move spreads the overload",
            "chips": ["Heartbeats, a failure detector, a rebalancer", "Partition 7 jumps to 660: node-3 carries 1,320",
                      "Automatic moves: 0 requests a second at second 3"],
            "callout": ["warn", "Rule", "Let a person approve a move that a failure detector starts."],
            "show": BASE + ["gauge"],
            "set": {"gauge": {"value": 0.88}},
            "links": {M_A: "hide", M_C: "hide"},
            "beats": [
                {"say": "Five clerks each carry 880 a second, against a limit of 1,000.",
                 "voice": "Five clerks each carry eight hundred eighty a second, against a limit of one thousand.",
                 "mark": ["gauge"],
                 "notes": [["top", "20 partitions of 220 a second", "plain"]]},
                {"say": "At second 1, hook 7 at clerk B jumps to 660: B carries 1,320.",
                 "voice": "At second one, hook seven at clerk B jumps to six hundred sixty: B carries one thousand three hundred twenty.",
                 "mark": ["cb"], "set": {"gauge": {"value": 1}},
                 "notes": [["top", "node-3: 1,320 against 1,000", "danger"]]},
                {"say": "B answers late, so the board calls B dead and gives its hooks away.",
                 "mark": ["cb"], "dim": ["cb"], "set": {"gauge": {"value": 1}},
                 "move": [[B_A, "write", 0], [B_C, "write", 0], [B_A, "write", 500], [B_C, "write", 500]]},
                {"say": "The cluster served 4,520, then 4,000, then 0. In the code, the fix spread the overload.",
                 "voice": "The cluster served four thousand five hundred twenty, then four thousand, then zero. In the code, the fix spread the overload.",
                 "mark": ["ca", "cc"], "dim": ["cb"], "set": {"gauge": {"value": 1}},
                 "notes": [["top", "automatic: 4,520, 4,000, then 0 a second", "danger"]]},
                {"say": "So Leo approves each move, and the cluster keeps 4,520 a second. Then Mia comes back.",
                 "voice": "So Leo approves each move, and the cluster keeps four thousand five hundred twenty a second. Then Mia comes back.",
                 "mark": ["leo"], "set": {"gauge": {"value": 1}},
                 "notes": [["top", "an alert: 4,520 of 4,840 in each second", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: MOVED and ASK; back to the first scene
            "part": 4,
            "title": "ASK just this once; MOVED fixes the map",
            "chips": ["`ASK 0 C`, then `ASKING`; `MOVED 0 C`", "`pay-103`: ASK, then MOVED, then the map says C",
                      "A stale map costs one extra hop"],
            "show": BASE + ["card"],
            "set": {"card": {"rows": ["slot 0: A", "", ""]}},
            "links": {B_A: "hide", B_C: "hide"},
            "beats": [
                {"say": "Mia keeps her own copy of the board, and it says hook 0 is at clerk A.",
                 "voice": "Mia keeps her own copy of the board, and it says hook zero is at clerk A.",
                 "mark": ["card"],
                 "notes": [["top", "a client keeps the slot map", "sand"]]},
                {"say": "Hook 0 moves from A to clerk C. Mia asks A for `pay-103`.",
                 "voice": "Hook zero moves from A to clerk C. Mia asks A for pay one hundred three.",
                 "mark": ["ca"], "move": [[M_A, "req", 0], [M_A, "back", 1100, "back"]],
                 "notes": [["left", "ASK 0 C", "plain"]]},
                {"say": "A says: ask C, just this once. Mia sends one request to C, and her board stays.",
                 "mark": ["cc"], "move": [[M_C, "req", 0], [M_C, "back", 1100, "back"]],
                 "notes": [["right", "ASKING, then GET: one request", "plain"]]},
                {"say": "After the move, A answers `MOVED 0 C`. Mia corrects her board, and next reads go straight to C.",
                 "voice": "After the move, A answers that hook zero moved to C. Mia corrects her board, and next reads go straight to C.",
                 "mark": ["card"], "set": {"card": {"rows": ["slot 0: C", "", ""]}},
                 "move": [[M_C, "req", 0], [M_C, "back", 1100, "back"]],
                 "notes": [["top", "MOVED 0 C: the map switches to C", "mint"]]},
                {"say": "The cloakroom serves again. Where does the map live in your client?",
                 "mark": ["mia"], "set": {"card": {"rows": ["slot 0: C", "", ""]}}},
            ],
        },
    ],
}
