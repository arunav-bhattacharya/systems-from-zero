"""The stage of lesson cache-10: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache10.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your cloakroom, with the coat rail of the lesson on joins, now with 16,384 hooks.
2. The people: Mia, a guest with tickets (the program, a client of the cluster), and three clerks (the three primaries,
   nodes 7001, 7002 and 7003).
3. The stake: one clerk alone is too slow, and the plain split (ticket mod 3) moves 75% of the coats when a fourth
   clerk comes.
4. The search: one ticket, from near: which hook does it pick, and which clerk owns that hook?
5. The first fix: hand the ticket to any clerk. The wrong clerk only points (MOVED), and two coats on the hooks of two
   clerks cannot change in one move (CROSSSLOT).
6. The turn: a board says which clerk owns which hooks, and Mia copies it (the slot table of a cluster client). A family
   asks for one hook (a hash tag). The limit: one clerk does one job at a time, so one long search, one huge coat or one
   hot coat stays with one clerk however many clerks there are.
7. The return: the three clerks serve the queue again. In your code: which key holds a whole shop?

The picture is the analogy of the lesson (brief/retrofit/cache-10.md): the coat rail of sql-03 and cache-03, now with
16,384 hooks and three clerks, the board for the slot table, the pointing clerk for MOVED, and one hook for a family
for the hash tag. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail is in the centre. The clerks and Mia stand at
the four corners of a square around it: clerk 1 on the left and clerk 2 on the right (a mirror pair), clerk 3 at the
back and Mia at the front (on the centre line). Mia has a link to clerks 1 and 2. The board (upper left) and the stopwatch (upper right) are a second mirror pair.
"""

M_1, M_2 = "m1", "m2"

CLERK = {"skin": "light", "hair": "#6b4a2e", "shirt": "purple"}
BASE = ["rail", "c1", "c2", "c3", "mia", "board"]
COATS = ["navy", "red", "camel", "grey"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cloakroom. A coat rail stands in the centre, split by three cards into the hooks of three "
           "clerks. Clerk 1 stands at a desk on the left, clerk 2 on the right, and clerk 3 at the back. Mia, a guest, "
           "stands at the front. A board with the hooks of each clerk stands at the upper left, and a stopwatch at the "
           "upper right.",
    "legend": [["a ticket", "req"], ["an answer", "back"]],
    "view": {"wide": [-350, -178, 700, 380], "phone": [-170, -204, 340, 420]},
    "slots": {
        "top": {"wide": [0, -152], "phone": [0, -180]},
        "left": {"wide": [-236, 168], "phone": [0, 160]},
        "right": {"wide": [236, 168], "phone": [0, 188]},
    },
    "things": {
        "rail": {"kind": "CoatRail", "at": [0, 0], "phone": [-1, 1], "name": "Rail: 16,384 hooks", "tag": "over",
                 "opts": {"coats": COATS, "signs": ["1", "2", "3"]}},
        "c1": {"kind": "ServiceDesk", "at": [-8, -8], "phone": [-4, -4], "name": "Clerk 1",
               "opts": dict(CLERK, sign="7001")},
        "c2": {"kind": "ServiceDesk", "at": [8, 8], "phone": [4, 4], "name": "Clerk 2",
               "opts": dict(CLERK, sign="7002", skin="deep", hair="#1f1a17", shirt="green")},
        "c3": {"kind": "ServiceDesk", "at": [-6, 6], "phone": [-6, 6], "name": "Clerk 3", "tag": "over",
               "opts": dict(CLERK, sign="7003", skin="medium", hair="#2b211c", shirt="blue")},
        "mia": {"kind": "Person", "at": [8, -8], "phone": [4, -4], "name": "Mia",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light",
                         "hair": "#a0703c"}},
        "board": {"kind": "NoteCard", "at": [-12, 4], "phone": [-9, 1], "name": "Board",
                  "opts": {"title": "hooks", "rows": ["0-5460: 1", "5461-: 2", "10923-: 3"]}},
        "watch": {"kind": "Stopwatch", "at": [-4, 12], "phone": [-1, 9], "name": "Mia's wait",
                  "opts": {"value": 0.3}},
    },
    "links": {
        M_1: ["mia", "c1", {"heads": "both"}],
        M_2: ["mia", "c2", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: 16,384 slots
            "part": 0,
            "title": "A ticket always picks the same hook",
            "chips": ["`CRC16(key) mod 16384`", "Slots 0 to 5460, 5461 to 10922, 10923 to 16383",
                      "`hash mod N`: 75% of the keys move"],
            "show": BASE,
            "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}},
                        "beats": [
                {"say": "Your cloakroom rail has 16,384 hooks, and three clerks share the work. One clerk alone is too slow.",
                 "voice": "Your cloakroom rail has sixteen thousand three hundred eighty-four hooks, and three clerks share the work. One clerk alone is too slow.",
                 "mark": ["rail"],
                 "notes": [["top", "the rail: the keys; a clerk: a primary", "sand"]]},
                {"say": "The plain split is the ticket mod 3. A fourth clerk then moves 75% of the coats.",
                 "voice": "The plain split is the ticket modulo three. A fourth clerk then moves seventy-five percent of the coats.",
                 "mark": ["rail"],
                 "notes": [["top", "hash mod N, 3 to 4 servers: 75% move", "danger"]]},
                {"say": "So each ticket always picks the same hook, and a board says which clerk owns which hooks.",
                 "mark": ["board"],
                 "notes": [["left", "CRC16(key) mod 16384", "plain"]]},
                {"say": "In the code, a hook is a hash slot. A fourth clerk takes some hooks, and only those coats move: 25.0%.",
                 "voice": "In the code, a hook is a hash slot. A fourth clerk takes some hooks, and only those coats move, twenty-five percent.",
                 "mark": ["rail"],
                 "notes": [["top", "4,098 slots to a fourth node: 25.0% move", "mint"]]},
                {"say": "Then Mia hands her ticket to the wrong clerk.",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 2, part 2: MOVED, and the client keeps the table
            "part": 1,
            "title": "The wrong clerk points at the right one",
            "chips": ["`MOVED 9055 127.0.0.1:7002`, `redis-cli -c`", "A cluster client keeps the slot table",
                      "The address in MOVED must work for the client"],
            "show": BASE,
            "set": {"rail": {"coats": ["navy", ["red", "mark"], "camel", "grey"], "signs": ["1", "2", "3"]}},
                        "beats": [
                {"say": "Mia hands the ticket `payment:42` to clerk 1. Its hook belongs to clerk 2, so clerk 1 only points.",
                 "voice": "Mia hands the ticket payment forty-two to clerk one. Its hook belongs to clerk two, so clerk one only points.",
                 "mark": ["c1"], "move": [[M_1, "req", 0], [M_1, "back", 1200, "back"]],
                 "notes": [["left", "GET payment:42 at node 1", "plain"]]},
                {"say": "In the code, the answer is `MOVED 9055 127.0.0.1:7002`. A node never fetches for you.",
                 "voice": "In the code, the answer is a moved error for slot nine thousand fifty-five. A node never fetches for you.",
                 "mark": ["c1"],
                 "notes": [["left", "(error) MOVED 9055 127.0.0.1:7002", "danger"]]},
                {"say": "Mia walks to clerk 2. Each wrong guess costs one more round trip.",
                 "voice": "Mia walks to clerk two. Each wrong guess costs one more round trip.",
                 "mark": ["c2"], "move": [[M_2, "req", 0], [M_2, "back", 1200, "back"]],
                 "notes": [["right", "slot 9055 is on 7002", "plain"]]},
                {"say": "So Mia copies the board onto a card and goes straight to the owner of each hook.",
                 "mark": ["board"],
                 "notes": [["top", "CLUSTER SHARDS: the slot table", "plain"]]},
                {"say": "In the code, a cluster client keeps the slot table. But Mia has two coats for two hooks.",
                 "mark": ["mia"],
                 "notes": [["top", "payment:42 on 7002, payment:43 on 7003", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: keys that change together share a slot
            "part": 2,
            "title": "One tag puts a family on one hook",
            "chips": ["`{merchant:7}:payments` and `{merchant:7}:refunds`", "Both in slot 10890, and MSET works again",
                      "One tag for each shop makes one hot slot"],
            "show": BASE,
            "set": {"rail": {"coats": ["navy", ["red", "mark"], "camel", ["grey", "mark"]], "signs": ["1", "2", "3"]}},
            "links": {M_1: "hide"},
            "beats": [
                {"say": "Mia wants to change payments 42 and 43 in one move. Their hooks belong to clerks 2 and 3.",
                 "voice": "Mia wants to change payments forty-two and forty-three in one move. Their hooks belong to clerks two and three.",
                 "mark": ["c2", "c3"], "move": [[M_2, "req", 0]],
                 "notes": [["right", "slots 9055 and 13182", "plain"]]},
                {"say": "No clerk holds both, so the cluster refuses the move with `CROSSSLOT`.",
                 "voice": "No clerk holds both, so the cluster refuses the move with a cross-slot error.",
                 "mark": ["c2"], "move": [[M_2, "back", 0, "back"]],
                 "notes": [["right", "CROSSSLOT: no node holds both keys", "danger"]]},
                {"say": "So a family asks for one hook. One tag in both keys puts both in slot 10890.",
                 "voice": "So a family asks for one hook. One tag in both keys puts both in slot ten thousand eight hundred ninety.",
                 "mark": ["rail"], "set": {"rail": {"coats": ["navy", ["red", "mark"], ["grey", "mark"], "camel"],
                                                    "signs": ["1", "2", "3"]}},
                 "notes": [["top", "{merchant:7}: both keys in slot 10890", "mint"]]},
                {"say": "Hooks can also move. Redis 8.4 moved a slot of 1,002 keys in 2 to 4 ms.",
                 "voice": "Hooks can also move. Redis eight point four moved a slot of one thousand two keys in two to four milliseconds.",
                 "mark": ["c3"],
                 "notes": [["left", "CLUSTER MIGRATION IMPORT", "plain"]]},
                {"say": "Then one guest asks a clerk to search every hook, and the whole queue waits.",
                 "mark": ["c2"]},
            ],
        },
        {   # chapter 4, part 4: find the one slow command
            "part": 3,
            "title": "One long search makes every guest wait",
            "chips": ["`KEYS` against `SCAN`, then `SLOWLOG GET 2`", "`KEYS` 91 to 102 ms; a GET waits as long",
                      "`SCAN` can return a key twice"],
            "show": BASE + ["watch"],
            "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}, "watch": {"value": 0.3}},
            "links": {M_1: "hide"},
            "beats": [
                {"say": "A guest asks clerk 2 for each refund coat. The clerk walks past 1,000,000 coats and finds none.",
                 "voice": "A guest asks clerk two for each refund coat. The clerk walks past one million coats and finds none.",
                 "mark": ["c2"],
                 "notes": [["right", "KEYS demo:l10:refund:* finds nothing", "plain"]]},
                {"say": "That walk took 91 to 102 ms, and Mia waited just as long for one coat.",
                 "voice": "That walk took ninety-one to one hundred two milliseconds, and Mia waited just as long for one coat.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.9}}, "move": [[M_2, "req", 0]],
                 "notes": [["top", "a GET waited 89 to 98 ms", "danger"]]},
                {"say": "In the code, each clerk is one thread, and the search is `KEYS`.",
                 "voice": "In the code, each clerk is one thread, and the search is the keys command.",
                 "mark": ["c2"],
                 "notes": [["top", "one thread: each command waits its turn", "plain"]]},
                {"say": "So the clerk searches in steps with a bookmark, and serves guests between them. Mia then waited 1 to 3 ms.",
                 "voice": "So the clerk searches in steps with a bookmark, and serves guests between them. Mia then waited one to three milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.1}}, "move": [[M_2, "req", 0], [M_2, "back", 900, "back"]],
                 "notes": [["top", "SCAN: 1,000 calls, the slowest GET 1 to 3 ms", "mint"]]},
                {"say": "The slow log keeps the evidence. But what if one coat itself grows huge?",
                 "mark": ["c2"],
                 "notes": [["right", "SLOWLOG GET 2: the KEYS on top", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: big keys, hot keys, memory; back to the first scene
            "part": 4,
            "title": "A huge coat stays on one hook",
            "chips": ["`--bigkeys`, `--memkeys`, `HOTKEYS`", "One hash: 9,634,717 bytes; one key: 78% of the time",
                      "The RSS stays at 110 MB after a delete"],
            "callout": ["insight", "Rule", "More clerks do not split a big key or a hot key, so split the key."],
            "show": BASE + ["watch"],
            "set": {"rail": {"coats": ["navy", "red", ["camel", "mark"], "grey"], "signs": ["1", "2", "3"]},
                    "watch": {"value": 0.3}},
            "links": {M_1: "hide"},
            "beats": [
                {"say": "One ticket now covers a bag of 200,000 payments. More clerks do not split one bag.",
                 "voice": "One ticket now covers a bag of two hundred thousand payments. More clerks do not split one bag.",
                 "mark": ["rail"],
                 "notes": [["top", "MEMORY USAGE: 9,634,717 bytes", "danger"]]},
                {"say": "Another coat is hot: the profile of the busiest shop took 78% of the command time.",
                 "voice": "Another coat is hot: the profile of the busiest shop took seventy-eight percent of the command time.",
                 "mark": ["c2"], "move": [[M_2, "req", 0], [M_2, "req", 400], [M_2, "req", 800]],
                 "notes": [["right", "HOTKEYS: merchant:7:profile, 78%", "danger"]]},
                {"say": "In the code, find them with `--bigkeys` and `HOTKEYS`, and split them.",
                 "voice": "In the code, find them with the big keys scan and the hot keys command, and split them.",
                 "mark": ["rail"],
                 "notes": [["top", "split by day, or by a hash of the id", "mint"]]},
                {"say": "When half the coats leave, the room keeps its size: the RSS stayed at 110 MB.",
                 "voice": "When half the coats leave, the room keeps its size: the process stayed at one hundred ten megabytes.",
                 "mark": ["rail"], "set": {"rail": {"coats": ["navy", ["red", "gap"], ["camel", "mark"], ["grey", "gap"]],
                                                    "signs": ["1", "2", "3"]}},
                 "notes": [["left", "used_memory 44 MB, RSS 110 MB", "plain"]]},
                {"say": "Now the three clerks serve the queue again. Which key in your code holds a whole shop?",
                 "mark": ["rail"], "links": {M_1: "solid"},
                 "notes": [["top", "which key in your code holds a whole shop?", "mint"]]},
            ],
        },
    ],
}
