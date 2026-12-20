"""The stage of lesson store-09: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your payments service. Mia's nightly report job reads payments from a partner API, page by page, with a
   `next` cursor (the executor and its `next()` calls).
2. The people: Mia, who runs the report job, and Ben, the cloakroom clerk of the lesson on joins (the hash table).
3. The stake: the report must name the shop of each payment, and the plain join takes 2.2 to 2.8 seconds.
4. The search: count the reads: `loops=1000`, so the job pages through all payments again for each merchant.
5. The first fix: one lookup by id for each payment (the index nested loop). It fits 10 payments, not the full report.
6. The turn: Ben hangs the 1,000 merchants on his rails once, and each payment goes to one rail (the hash join). Then
   pages of 1,024 values cut the cost of each call (batches).
7. The return: a compiled loop pays to compile, so it helps only a long query. The next night the report names each
   shop in 14 to 18 ms. In your code: read `loops` on the inner node of EXPLAIN ANALYZE.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, a partner API
read page by page (pull, LIMIT, page size), and for the hash join the cloakroom clerk with coat rails of the lesson on
joins (sql-03), the same idea. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Mia's desk is on the centre line in front, Ben's coat
rail on the centre line at the back. The partner API (payments) and the merchant list are a mirror pair, with links to
Mia along v = -4 and u = 4, and links to the rail along u = -10 and v = 10. The stopwatch stands on the front right.
"""

MA, MM, RA, RM = "ma", "mm", "ra", "rm"     # Mia and the API, Mia and the merchants, rail and API, rail and merchants

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Mia sits at a desk in front, with the label report. A server rack with the "
           "partner API stands on the left, and a paper list of merchants stands on the right. At the back, in the "
           "middle, Ben stands next to a coat rail with coats on hangers. A stopwatch stands on the front right.",
    "legend": [["a call for the next row or page", "req"], ["rows that come back", "back"],
               ["a merchant that Ben hangs on a rail", "write"], ["a full read of all payments", "heavy"]],
    "view": {"wide": [-350, -228, 700, 410], "phone": [-170, -175, 340, 395]},
    "slots": {
        "top": {"wide": [0, -210], "phone": [0, 194]},
        "left": {"wide": [-236, 60], "phone": [0, 136]},
        "right": {"wide": [236, -150], "phone": [0, 165]},
    },
    "things": {
        "mia": {"kind": "ServiceDesk", "at": [4, -4], "phone": [1, -1], "name": "Mia, report job",
                "opts": {"sign": "report", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "blue"}},
        "api": {"kind": "Server", "at": [-10, -4], "phone": [-6, -1], "name": "Partner API", "tag": "over"},
        "shops": {"kind": "LineSheet", "at": [4, 10], "phone": [1, 6], "name": "Merchants", "tag": "over",
                  "opts": {"title": "shops", "lines": ["line", "line", "line", "line"]}},
        "rail": {"kind": "CoatRail", "at": [-10, 10], "phone": [-6, 6], "name": "Ben's coat rail", "tag": "over",
                 "opts": {"coats": ["navy", "red", "camel", "green"], "signs": ["0", "1", "2"]}},
        "watch": {"kind": "Stopwatch", "at": [14, -2], "phone": [7, 0], "name": "Stopwatch", "opts": {"value": .1}},
    },
    "links": {
        MA: ["mia", "api", {"heads": "both"}],
        MM: ["mia", "shops", {"heads": "both"}],
        RA: ["api", "rail", {"heads": "end"}],
        RM: ["shops", "rail", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: pull one row at a time, and LIMIT stops the pull
            "part": 0,
            "title": "LIMIT 5 stops the scan at row 62",
            "chips": ["`next()` on the child operator", "62 rows read for `LIMIT 5`",
                      "A sort reads all rows first"],
            "show": ["mia", "api", "shops", "rail", "watch"],
            "links": {MM: "hide", RA: "hide", RM: "hide"},
            "set": {"watch": {"value": .1}},
            "beats": [
                {"say": "Mia's report job reads payments from a partner API, page by page, with a `next` cursor.",
                 "voice": "Mia's report job reads payments from a partner A P I, page by page, with a next cursor.",
                 "mark": ["api"],
                 "notes": [["top", "the partner API: the table of payments", "sand"]]},
                {"say": "Mia asks for a page only when the job needs more. In the code, each operator calls `next()` on its child.",
                 "voice": "Mia asks for a page only when the job needs more. In the code, each operator calls next on its child.",
                 "mark": ["mia"], "move": [[MA, "req", 0], [MA, "back", 900, "back"]],
                 "notes": [["left", "next(): one row, or null at the end", "plain"]]},
                {"say": "For `LIMIT 5`, the scan read 62 rows and stopped. Without the limit, it read all 100,000.",
                 "voice": "For limit five, the scan read sixty-two rows and stopped. Without the limit, it read all one hundred thousand.",
                 "mark": ["api"], "move": [[MA, "back", 0, "back"]],
                 "notes": [["left", "LIMIT 5: 62 rows read, 57 removed", "mint"]]},
                {"say": "A sort reads all of its input first, so a limit above it saves nothing.",
                 "mark": ["mia"],
                 "notes": [["left", "a sort is a pipeline breaker", "danger"]]},
                {"say": "Tonight the report must also name the shop of each payment. How does the job pair them?",
                 "mark": ["shops"], "links": {MM: "solid"}},
            ],
        },
        {   # chapter 2, part 2: the plain nested loop (the stake), then the index lookup
            "part": 1,
            "title": "1,000 full reads, then 10 quick lookups",
            "chips": ["A nested loop join", "`loops=1000`: 100 million pairs",
                      "No index: 2.2 to 2.8 seconds"],
            "show": ["mia", "api", "shops", "rail", "watch"],
            "links": {RA: "hide", RM: "hide"},
            "set": {"watch": {"value": .1}},
            "beats": [
                {"say": "The plain join is two loops. For each of the 1,000 merchants, the job reads all payments again.",
                 "voice": "The plain join is two loops. For each of the one thousand merchants, the job reads all payments again.",
                 "mark": ["shops"], "move": [[MM, "back", 0, "back"], [MA, "heavy", 700, "back"]],
                 "notes": [["right", "1,000 merchants: the outer side", "sand"]]},
                {"say": "PostgreSQL printed `loops=1000`. It compared 100 million pairs to keep 100,000.",
                 "voice": "Postgres printed loops equals one thousand. It compared one hundred million pairs to keep one hundred thousand.",
                 "mark": ["api"], "move": [[MA, "heavy", 0, "back"], [MA, "heavy", 900, "back"]],
                 "notes": [["left", "loops=1000: 99900000 rows removed", "danger"]]},
                {"say": "Five runs took 2.2 to 2.8 seconds.",
                 "voice": "Five runs took two point two to two point eight seconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .9}},
                 "notes": [["top", "2.2 to 2.8 s for one join", "danger"]]},
                {"say": "So Mia asks the partner for one lookup by id for each payment. That is the index nested loop.",
                 "mark": ["api"], "set": {"watch": {"value": .1}},
                 "move": [[MA, "req", 0], [MA, "back", 700, "back"]],
                 "notes": [["left", "a B+tree index: one lookup each", "mint"]]},
                {"say": "For 10 payments, that is 10 lookups. But the report reads all 100,000 payments.",
                 "voice": "For ten payments, that is ten lookups. But the report reads all one hundred thousand payments.",
                 "mark": ["mia"],
                 "notes": [["top", "best for a small outer side", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: the hash join, with the cloakroom rails of the lesson on joins
            "part": 2,
            "title": "Ben hangs the shops once: 14 to 18 ms",
            "chips": ["A hash join: build, then probe", "48 kB table, payments read once",
                      "Equal sign only, and it needs memory"],
            "callout": ["insight", "Rule", "Build the smaller side once, then read the other side one time."],
            "show": ["mia", "api", "shops", "rail", "watch"],
            "links": {MM: "hide"},
            "set": {"watch": {"value": .1}},
            "beats": [
                {"say": "Mia calls in Ben, the cloakroom clerk of the lesson on joins. Ben hangs each merchant on a rail by the last digit.",
                 "mark": ["rail"], "move": [[RM, "write", 0], [RM, "write", 500], [RM, "write", 1000]],
                 "notes": [["top", "the rails: a hash table of merchants", "sand"]]},
                {"say": "No payment comes out before the rails are full. The build side is a pipeline breaker.",
                 "mark": ["shops"],
                 "notes": [["right", "build: all 1,000 merchants first", "plain"]]},
                {"say": "Then each payment sends Ben to one rail, not along each coat. That is a probe.",
                 "mark": ["api"], "move": [[RA, "req", 0], [RA, "req", 500], [RA, "req", 1000]],
                 "notes": [["left", "probe: each payment, one time", "plain"]]},
                {"say": "In the code, this is a hash join: a table of 48 kB, and 14 to 18 ms.",
                 "voice": "In the code, this is a hash join: a table of forty-eight kilobytes, and fourteen to eighteen milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .15}},
                 "notes": [["top", "14 to 18 ms, not 2.2 to 2.8 s", "mint"]]},
                {"say": "But each payment still costs one call. What does one call cost?",
                 "mark": ["rail"],
                 "notes": [["top", "limit: work_mem times hash_mem_multiplier", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: batches, one call for 1,024 rows
            "part": 3,
            "title": "Pages of 1,024 rows: 7 times faster",
            "chips": ["`nextBatch()` returns 1,024 values", "6.13 ns a row, then 0.81 ns",
                      "A call for each row costs more than the work"],
            "show": ["mia", "api", "shops", "rail", "watch"],
            "links": {MM: "hide", RA: "hide", RM: "hide"},
            "set": {"watch": {"value": .15}},
            "beats": [
                {"say": "The check `amount > 9000` takes less than one nanosecond. The call around it takes more.",
                 "voice": "The check amount greater than nine thousand takes less than one nanosecond. The call around it takes more.",
                 "mark": ["mia"]},
                {"say": "With a page size of 1, each row pays for a full call.",
                 "voice": "With a page size of one, each row pays for a full call.",
                 "mark": ["api"], "move": [[MA, "req", 0], [MA, "back", 500, "back"], [MA, "req", 1000], [MA, "back", 1500, "back"]],
                 "notes": [["left", "page size 1: one call for each row", "danger"]]},
                {"say": "Over 10 million payments, that cost 6.13 to 6.20 ns a row.",
                 "voice": "Over ten million payments, that cost six point one three to six point two zero nanoseconds a row.",
                 "mark": ["watch"], "set": {"watch": {"value": .7}},
                 "notes": [["top", "Volcano: 6.13 to 6.20 ns a row", "danger"]]},
                {"say": "Pages of 1,024 values cut it to 0.81 ns, about 7 times faster.",
                 "voice": "Pages of one thousand twenty-four values cut it to zero point eight one nanoseconds, about seven times faster.",
                 "mark": ["api"], "set": {"watch": {"value": .1}}, "move": [[MA, "req", 0], [MA, "heavy", 600, "back"]],
                 "notes": [["top", "batches: 0.80 to 0.82 ns a row", "mint"]]},
                {"say": "A plain loop took 0.25 ns a row. Can the database write that loop itself?",
                 "voice": "A plain loop took zero point two five nanoseconds a row. Can the database write that loop itself?",
                 "mark": ["mia"],
                 "notes": [["left", "a plain loop: 0.25 ns a row", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: a compiled query pays to compile; back to the first scene
            "part": 4,
            "title": "The compile pays only on a long query",
            "chips": ["JIT compiles the query with LLVM", "Off: 7.2 to 8.0 ms, on: 17.3 to 20.4 ms",
                      "On a 2 ms lookup, the compile is most"],
            "callout": ["warn", "Rule", "A fast executor with a bad plan is still slow."],
            "show": ["mia", "api", "shops", "rail", "watch"],
            "links": {MM: "hide"},
            "set": {"watch": {"value": .1}},
            "beats": [
                {"say": "A compiled engine writes that loop for one query. PostgreSQL 18 does it with its JIT.",
                 "voice": "A compiled engine writes that loop for one query. Postgres eighteen does it with its J I T.",
                 "mark": ["mia"],
                 "notes": [["left", "one loop of machine code", "plain"]]},
                {"say": "But the compile costs time. On the sum, JIT off took 7.2 to 8.0 ms.",
                 "voice": "But the compile costs time. On the sum, J I T off took seven point two to eight point zero milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .1}},
                 "notes": [["top", "JIT off: 7.2 to 8.0 ms", "mint"]]},
                {"say": "JIT on took 17.3 to 20.4 ms.",
                 "voice": "J I T on took seventeen point three to twenty point four milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .8}},
                 "notes": [["top", "JIT on: 17.3 to 20.4 ms", "danger"]]},
                {"say": "On a query of 10 seconds, that compile is small.",
                 "voice": "On a query of ten seconds, that compile is small.",
                 "mark": ["watch"], "set": {"watch": {"value": .1}}},
                {"say": "The next night, Ben's rails name each shop in 14 to 18 ms. In your code, read `loops` on the inner node.",
                 "voice": "The next night, Ben's rails name each shop in fourteen to eighteen milliseconds. In your code, read loops on the inner node.",
                 "mark": ["rail"],
                 "notes": [["top", "how large is loops on your inner node?", "mint"]]},
            ],
        },
    ],
}
