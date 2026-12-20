"""The stage of lesson batch-08: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee counter at the morning rush, with four baristas. Each slip goes to a barista by the name of
   its customer.
2. The people: Omar, the manager, who reads each order before work starts and plans it again (Catalyst and AQE in the
   driver), and Mia and Ben, two of the baristas (join tasks).
3. The stake: an office orders 40 coffees under one name, and Mia makes them all while the others wait: the busiest
   join task fetches 346,023 rows against a median of 43,593.
4. The search: one order, from near: what Omar rewrites before work starts, what he learns only after the first
   stage, and which barista gets which slip.
5. The first fix: more baristas (more partitions). One name still goes to one barista, and AQE with its default
   thresholds changes nothing.
6. The turn: Omar cuts the office order into the bags it came in (the skew join of AQE: 19 tasks, busiest 86,635), or
   the office writes 8 names from its own data (salting: busiest 125,793). The sticky note (a cache) pays only for a
   costly total that two people read.
7. The return: the next morning the office order is split and the queue moves. In your code: find the hot key with a
   count by key, and unpersist each cache.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter with slips on a rail
is the course picture for a work queue (as in the lesson on the Spark execution model, where Omar's order list is the
plan), and the sticky note is the course picture for a cache entry. Each number of the stage is a number of the lesson
text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar (back), the rail (middle) and the sticky note
(front) are on the centre line. Mia and Ben are a mirror pair, each with a link from the rail (u = -4, v = 4) and a
link to the sticky note (v = -7, u = 7). The stopwatch (back left) and the order list (back right) stand beside Omar.
"""

RM, RB, MN, BN = "rm", "rb", "mn", "bn"   # rail to Mia, rail to Ben, Mia to the note, Ben to the note

RAW = {"title": "Fraud", "rows": ["join all", "then filter", ""]}
PLAN = {"title": "Fraud", "rows": ["filter NL", "mcc 5001", "then join"]}
OFFICE = [{"n": "40", "kind": "late"}, "a", "b", "c"]
ALL = ["omar", "card", "watch", "rail", "mia", "ben", "note"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter at the morning rush. Omar, the manager, stands at the back between a stopwatch "
           "and his order list. A rail of order slips is in the middle. Mia and Ben, two baristas, stand at their "
           "counters as a mirror pair, and a sticky note on a small board is at the front.",
    "legend": [["a slip to a barista", "req"], ["a total onto the note", "write"], ["a read from the note", "back"]],
    "view": {"wide": [-350, -236, 700, 466], "phone": [-170, -262, 340, 456]},
    "slots": {
        "top": {"wide": [0, -216], "phone": [0, -242]},
        "left": {"wide": [-215, 206], "phone": [0, 148]},
        "right": {"wide": [215, 206], "phone": [0, 176]},
    },
    "things": {
        "omar": {"kind": "Waiter", "at": [-11, 11], "phone": [-13, 13], "name": "Omar, manager", "tag": "over",
                 "opts": {"manager": True, "skin": "medium", "hair": "#2b211c"}},
        "watch": {"kind": "Stopwatch", "at": [-11, 4], "phone": [-15, 9], "name": "Time", "tag": "over",
                  "opts": {"value": .3}},
        "card": {"kind": "NoteCard", "at": [-4, 11], "phone": [-9, 15], "name": "Order list", "tag": "over",
                 "opts": RAW},
        "rail": {"kind": "Rail", "at": [-4, 4], "phone": [-7, 7], "name": "Slip rail",
                 "opts": {"orders": ["a", "b", "c", "d"], "slots": 6}},
        "mia": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-7, -1], "name": "Mia, barista",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#a0703c", "bun": True, "shirt": "green"}},
        "ben": {"kind": "ServiceDesk", "at": [7, 4], "phone": [1, 7], "name": "Ben, barista",
                "opts": {"sign": "coffee", "skin": "deep", "hair": "#1f1a17", "glasses": True, "shirt": "green"}},
        "note": {"kind": "StickyNote", "at": [7, -7], "phone": [1, -1], "name": "Sticky note",
                 "opts": {"total": ""}},
    },
    "links": {
        RM: ["rail", "mia", {"heads": "end"}],
        RB: ["rail", "ben", {"heads": "end"}],
        MN: ["mia", "note", {"heads": "end"}],
        BN: ["ben", "note", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: Catalyst rewrites the query by rules
            "part": 0,
            "title": "Omar moves each filter to its own list",
            "chips": ["A SQL join with a `WHERE`", "100 rules tried, 6 change the plan",
                      "No rule sees inside a lambda or a UDF"],
            "show": ALL,
            "links": {MN: "hide", BN: "hide"},
            "beats": [
                {"say": "At the morning rush of your coffee counter, one barista works and three wait. Omar, the manager, wants to know why.",
                 "mark": ["omar"],
                 "notes": [["top", "one barista works, three wait", "danger"]]},
                {"say": "First he reads the fraud order: Dutch card payments over 1,000 euros, at merchants with code 5001.",
                 "voice": "First he reads the fraud order: Dutch card payments over one thousand euros, at merchants with code five thousand one.",
                 "mark": ["card"],
                 "notes": [["top", "read as written: join all, then filter", "plain"]]},
                {"say": "Read as written, it joins all payments first. Omar moves each filter to its own table.",
                 "mark": ["card"], "set": {"card": PLAN},
                 "notes": [["top", "the mcc test goes to the merchants", "mint"]]},
                {"say": "In the code, Omar is Catalyst. Spark tried 100 rules, and 6 changed the plan.",
                 "voice": "In the code, Omar is Catalyst. Spark tried one hundred rules, and six changed the plan.",
                 "mark": ["omar"], "set": {"card": PLAN},
                 "notes": [["top", "100 rules tried, 6 changed the plan", "sand"]]},
                {"say": "But each choice of Omar rests on a guess about sizes. What if a guess is wrong?",
                 "mark": ["omar"], "set": {"card": PLAN}},
            ],
        },
        {   # chapter 2, part 1: AQE plans again at each shuffle
            "part": 1,
            "title": "AQE plans again once the sizes are known",
            "chips": ["`spark.sql.adaptive.enabled`", "Off: sort-merge; on: broadcast after the map stages",
                      "The switch comes after the shuffle write"],
            "show": ALL,
            "set": {"card": PLAN},
            "links": {MN: "hide", BN: "hide"},
            "beats": [
                {"say": "Omar guesses the flagged list at 3.9 MiB, too big to copy. It holds only 747 rows.",
                 "voice": "Omar guesses the flagged list at three point nine mebibytes, too big to copy. It holds only seven hundred forty-seven rows.",
                 "mark": ["card"],
                 "notes": [["top", "estimate 3.9 MiB, real 747 rows", "danger"]]},
                {"say": "So he plans a sort-merge join, and both sides move: 325 to 406 ms.",
                 "voice": "So he plans a sort-merge join, and both sides move: three hundred twenty-five to four hundred six milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .8}},
                 "move": [[RM, "req", 0], [RB, "req", 300]]},
                {"say": "With AQE on, Omar reads the real sizes at each shuffle, and plans again.",
                 "voice": "With A Q E on, Omar reads the real sizes at each shuffle, and plans again.",
                 "mark": ["omar"],
                 "notes": [["top", "AQE: plan again at each shuffle", "sand"]]},
                {"say": "In the code, AQE switched to a broadcast hash join: 200 to 300 ms.",
                 "voice": "In the code, A Q E switched to a broadcast hash join: two hundred to three hundred milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .5}},
                 "notes": [["top", "AQE on: 5 jobs, 200 to 300 ms", "mint"]]},
                {"say": "The switch comes late, after both map stages. Then an office orders 40 coffees under one name.",
                 "voice": "The switch comes late, after both map stages. Then an office orders forty coffees under one name.",
                 "mark": ["rail"], "set": {"rail": {"orders": OFFICE}}},
            ],
        },
        {   # chapter 3, part 2: skew, one hot key
            "part": 2,
            "title": "One office order keeps Mia busy",
            "chips": ["A sort-merge join on `merchant_id`", "Busiest task 346,023 rows, median 43,593",
                      "More partitions do not split one key"],
            "callout": ["warn", "Rule", "Find the hot key first. More partitions never split one key."],
            "show": ALL,
            "set": {"card": PLAN, "rail": {"orders": OFFICE}},
            "links": {MN: "hide", BN: "hide"},
            "beats": [
                {"say": "Each slip goes to a barista by the customer name. So Mia makes all 40 coffees, and Ben waits.",
                 "voice": "Each slip goes to a barista by the customer name. So Mia makes all forty coffees, and Ben waits.",
                 "mark": ["mia"], "set": {"mia": {"bad": True, "sign": "40 cups"}, "ben": {"sleep": True}},
                 "move": [[RM, "req", 0], [RM, "req", 400], [RM, "req", 800]]},
                {"say": "In the code, merchant 7 has 30% of the payments. The busiest task fetched 346,023 rows.",
                 "voice": "In the code, merchant seven has thirty percent of the payments. The busiest task fetched three hundred forty-six thousand twenty-three rows.",
                 "mark": ["mia"],
                 "notes": [["left", "busiest: 346,023 rows", "danger"], ["right", "median: 43,593 rows", "plain"]]},
                {"say": "More baristas do not help, because one name still goes to one barista.",
                 "mark": ["ben"],
                 "notes": [["top", "one key lands in one partition", "danger"]]},
                {"say": "So Omar cuts the office order into the bags it came in. Then 19 tasks share it.",
                 "voice": "So Omar cuts the office order into the bags it came in. Then nineteen tasks share it.",
                 "mark": ["omar"], "set": {"mia": {"bad": False, "sign": "coffee"}, "ben": {"sleep": False}},
                 "move": [[RM, "req", 0], [RB, "req", 200]],
                 "notes": [["top", "scaled AQE: 19 tasks, busiest 86,635", "mint"]]},
                {"say": "Or the office writes 8 names, from its own data. Then why make one total two times?",
                 "voice": "Or the office writes eight names, from its own data. Then why make one total two times?",
                 "mark": ["rail"],
                 "notes": [["top", "salt of 8: busiest 125,793", "mint"]]},
            ],
        },
        {   # chapter 4, part 3: cache() and its price; back to the first scene
            "part": 3,
            "title": "A sticky note pays for costly totals",
            "chips": ["`cache()`, then `unpersist()`", "361 to 367 ms with no cache, 87 to 117 ms from it",
                      "A big cache makes the next join spill"],
            "show": ALL,
            "set": {"card": PLAN},
            "beats": [
                {"say": "Two reports ask for the total of each card. With no note, each takes 361 to 367 ms.",
                 "voice": "Two reports ask for the total of each card. With no note, each takes three hundred sixty-one to three hundred sixty-seven milliseconds.",
                 "mark": ["mia"], "set": {"watch": {"value": .7}}, "links": {MN: "hide", BN: "hide"},
                 "move": [[RM, "req", 0], [RM, "req", 900]]},
                {"say": "So Mia keeps the totals on a sticky note: `cache()`. The second report reads it in 87 to 117 ms.",
                 "voice": "So Mia keeps the totals on a sticky note, a cache. The second report reads it in eighty-seven to one hundred seventeen milliseconds.",
                 "mark": ["note"], "set": {"note": {"total": "sum"}, "watch": {"value": .2}},
                 "links": {MN: "solid", BN: "solid"},
                 "move": [[MN, "write", 0], [BN, "back", 900, "back"]],
                 "notes": [["top", "from the cache: 87 to 117 ms", "mint"]]},
                {"say": "But the fill took 254 to 399 ms, and the note takes memory from joins.",
                 "voice": "But the fill took two hundred fifty-four to three hundred ninety-nine milliseconds, and the note takes memory from joins.",
                 "mark": ["note"],
                 "notes": [["top", "fill: 254 to 399 ms, plus memory", "danger"]]},
                {"say": "Next morning, the office order is split, and the queue moves. In your code, find the hot key, and unpersist each cache.",
                 "voice": "Next morning, the office order is split, and the queue moves. In your code, find the hot key, and call unpersist on each cache.",
                 "mark": ["omar"],
                 "notes": [["top", "groupBy(key).count(), then unpersist()", "mint"]]},
            ],
        },
    ],
}
