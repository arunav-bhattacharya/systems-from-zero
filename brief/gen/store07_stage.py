"""The stage of lesson store-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the support screen of your payment service. A caller asks Mia for the payments of card 4242.
2. The people: Mia at the support desk.
3. The stake: the payments table is a thick book of 23,818 pages, and each payment sits where a page had room. With
   no index, each question reads each page (23.7 to 27.1 ms for one card).
4. The search: one card from near: which pages does a lookup read, and in which order does the plan read them?
5. The first fix: the index at the back of the book. One card costs 17 pages. Then a two-column index in the wrong
   order (date first, then shop) reads 397 pages for the dashboard of one shop.
6. The turn: the shop first, then the dates: 23 pages. The amount in the index, and a VACUUM: 4 pages, and the book
   stays shut.
7. The return: after a release, a changed column (`created_at::date`) and an id sent as `numeric` miss the index.
   With the bare column and `setLong`, card 4242 costs 17 pages again. In your code: which query tops
   `pg_stat_statements`?

The picture is the analogy of the lesson (brief/retrofit/store-07.md): the index at the back of a cookbook, with
sub-entries for an index on two columns ("all lemon dishes are together, but the tarts are spread under each fruit").
The table is the thick book. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Mia's desk is on the centre line in front, the payments
book on the centre line at the back. The index and the book of shops are a mirror pair, with links to Mia along
v = -4 and u = 4; the index points into the payments book along u = -6. The visibility map stands behind the payments
book on the left, and the stopwatch in front of the shops.
"""

MI, IB, MS = "mi", "ib", "ms"     # Mia and the index, the index and the payments book, Mia and the shops

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Mia sits at a support desk in front. A thick red book of payments lies on a "
           "stand at the back, in the middle. An open index book stands on the left, and a blue book of shops lies on "
           "the right. A stopwatch stands on the front right, and a card of tick boxes, the visibility map, stands on "
           "the front left in one step.",
    "legend": [["a lookup that Mia makes", "req"], ["the rows that come back", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -190, 340, 460]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -172]},
        "left": {"wide": [-205, 132], "phone": [0, 184]},
        "right": {"wide": [205, 132], "phone": [0, 215]},
    },
    "things": {
        "book": {"kind": "Cookbook", "at": [-6, 6], "phone": [-6, 6], "name": "Payments (the table)", "tag": "over"},
        "index": {"kind": "IndexBook", "at": [-6, -4], "phone": [-6, -2], "name": "The index", "tag": "over",
                  "opts": {"rows": ["4241", "4242", "4243"]}},
        "shops": {"kind": "Cookbook", "at": [4, 6], "phone": [2, 6], "name": "Shops", "tag": "over", "opts": {"mat": "#4f7fbf"}},
        "mia": {"kind": "ServiceDesk", "at": [4, -4], "phone": [2, -2], "name": "Mia, support",
                "opts": {"sign": "support", "skin": "deep", "hair": "#1f1a17", "bun": True, "shirt": "green"}},
        "watch": {"kind": "Stopwatch", "at": [9, 2], "phone": [3, -7], "name": "Stopwatch", "opts": {"value": .1}},
        "vis": {"kind": "TickForm", "at": [-12, 6], "phone": [8, -1], "name": "Visibility map",
                "opts": {"ticks": [0, 0, 0, 0, 0, 0, 0]}},
    },
    "links": {
        MI: ["mia", "index", {"heads": "both"}],
        IB: ["index", "book", {"heads": "end"}],
        MS: ["mia", "shops", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a sequential scan against the index at the back
            "part": 0,
            "title": "Card 4242 costs 17 pages, not 23,818",
            "chips": ["`CREATE INDEX ... (card_id)`", "3 index pages, then 14 table pages",
                      "No index: each of 23,818 pages read"],
            "show": ["book", "index", "shops", "mia", "watch"],
            "links": {MS: "hide"},
            "set": {"index": {"rows": ["4241", "4242", "4243"]}, "watch": {"value": .1}},
            "beats": [
                {"say": "A caller asks Mia for the payments of card 4242. The table is a thick book of 23,818 pages.",
                 "voice": "A caller asks Mia for the payments of card four thousand two hundred forty-two. The table is a thick book of twenty-three thousand eight hundred eighteen pages.",
                 "mark": ["book"],
                 "notes": [["top", "the book: the table in its heap file", "sand"]]},
                {"say": "With no index, PostgreSQL reads each page: 23.7 to 27.1 ms.",
                 "voice": "With no index, Postgres reads each page: twenty-three point seven to twenty-seven point one milliseconds.",
                 "mark": ["book"], "set": {"book": {"all": True}, "watch": {"value": .8}},
                 "notes": [["right", "a sequential scan: 23,818 pages", "danger"]]},
                {"say": "So Mia opens the index at the back: each card, with its pages.",
                 "mark": ["index"], "set": {"book": {"all": False}, "index": {"hot": 1}, "watch": {"value": .1}},
                 "move": [[MI, "req", 0]],
                 "notes": [["left", "the index at the back of the book", "sand"]]},
                {"say": "Three index pages lead to the 14 pages of the card: 17 in all.",
                 "voice": "Three index pages lead to the fourteen pages of the card: seventeen in all.",
                 "mark": ["book"], "set": {"book": {"slips": 8}},
                 "move": [[IB, "req", 0], [IB, "back", 700, "back"], [MI, "back", 1300, "back"]],
                 "notes": [["left", "root, inner page, leaf: 3 pages", "plain"], ["left", "then 14 table pages", "mint"]]},
                {"say": "In the code, the index is a B+tree on `card_id`. Now the screen wants each shop too.",
                 "voice": "In the code, the index is a B plus tree on card I D. Now the screen wants each shop too.",
                 "mark": ["shops"], "links": {MS: "solid"},
                 "notes": [["top", "1,136 pages for 1,000,478 payments", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: read a plan from the bottom up
            "part": 1,
            "title": "The join reads 59 pages: 17 plus 42",
            "chips": ["`EXPLAIN ANALYZE`, from the bottom up", "Index Scan on `merchants_pkey`, `loops=14`",
                      "Estimate 11 rows, got 14: check the miss"],
            "show": ["book", "index", "shops", "mia", "watch"],
            "set": {"index": {"rows": ["4241", "4242", "4243"], "hot": 1}, "book": {"slips": 8}, "watch": {"value": .1}},
            "beats": [
                {"say": "The plan lists the steps of Mia, the last step on top. In the code, that list is `EXPLAIN ANALYZE`.",
                 "voice": "The plan lists the steps of Mia, the last step on top. In the code, that list is explain analyze.",
                 "mark": ["mia"],
                 "notes": [["top", "a plan is a tree, and rows flow up", "plain"]]},
                {"say": "Mia reads it from the bottom: the index and 14 table pages cost 17 buffers.",
                 "voice": "Mia reads it from the bottom: the index and fourteen table pages cost seventeen buffers.",
                 "mark": ["index"], "move": [[MI, "req", 0], [IB, "req", 600], [IB, "back", 1200, "back"]],
                 "notes": [["left", "Bitmap Heap Scan: 17 buffers", "plain"]]},
                {"say": "For each payment, Mia looks up its shop in the book of shops: `loops=14`, 42 buffers.",
                 "voice": "For each payment, Mia looks up its shop in the book of shops: loops equals fourteen, forty-two buffers.",
                 "mark": ["shops"], "set": {"shops": {"slips": 6}},
                 "move": [[MS, "req", 0], [MS, "req", 450], [MS, "req", 900]],
                 "notes": [["right", "Index Scan: loops=14, 42 buffers", "plain"]]},
                {"say": "The join on top counts its children: 17 + 42 = 59. Then a sort puts the newest payment first.",
                 "voice": "The join on top counts its children: seventeen plus forty-two is fifty-nine. Then a sort puts the newest payment first.",
                 "mark": ["mia"],
                 "notes": [["top", "Nested Loop: 17 + 42 = 59 buffers", "mint"]]},
                {"say": "The planner guessed 11 rows, and got 14. Then shop 1000 asks for a dashboard.",
                 "voice": "The planner guessed eleven rows, and got fourteen. Then shop one thousand asks for a dashboard.",
                 "mark": ["shops"],
                 "notes": [["right", "a miss of ten times: wrong numbers", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the order of the columns, the sub-entries of the index
            "part": 2,
            "title": "Shop first: 23 pages; time first: 397",
            "chips": ["An index on `(merchant_id, created_at)`", "Time first: 397 pages; shop first: 23",
                      "Both plans show `Index Cond`"],
            "callout": ["insight", "Rule", "Put the equality column first, then the column of the range or the sort."],
            "show": ["book", "index", "shops", "mia", "watch"],
            "links": {MS: "hide"},
            "set": {"index": {"rows": ["4241", "4242", "4243"], "hot": None}, "book": {"slips": 0}, "watch": {"value": .1}},
            "beats": [
                {"say": "Shop 1000 wants its 20 newest payments of one month. With no index, that reads 23,818 pages.",
                 "voice": "Shop one thousand wants its twenty newest payments of one month. With no index, that reads twenty-three thousand eight hundred eighteen pages.",
                 "mark": ["book"], "set": {"book": {"all": True}, "watch": {"value": .8}},
                 "notes": [["top", "31.8 to 36.7 ms with no index", "danger"]]},
                {"say": "Mia tries sub-entries: under each date, the shops in order.",
                 "mark": ["index"], "set": {"book": {"all": False}, "index": {"rows": ["09-30", ">1000", ">1001"], "hot": 1}},
                 "notes": [["left", "(created_at, merchant_id)", "plain"]]},
                {"say": "The shop is spread under each date. PostgreSQL walks September backward and reads 397 pages.",
                 "voice": "The shop is spread under each date. Postgres walks September backward and reads three hundred ninety-seven pages.",
                 "mark": ["book"], "set": {"book": {"slips": 8}, "watch": {"value": .35}},
                 "move": [[MI, "req", 0], [IB, "req", 300], [IB, "req", 700], [IB, "req", 1100]],
                 "notes": [["left", "time first: 397 pages", "danger"]]},
                {"say": "So she turns it round: under shop 1000, its dates in order. The month is one short run: 23 pages.",
                 "voice": "So she turns it round: under shop one thousand, its dates in order. The month is one short run: twenty-three pages.",
                 "mark": ["index"], "set": {"index": {"rows": ["1000", ">09-30", ">09-29"], "hot": 0},
                                            "book": {"slips": 3}, "watch": {"value": .1}},
                 "move": [[MI, "req", 0], [IB, "req", 600], [IB, "back", 1200, "back"]],
                 "notes": [["left", "shop first: 23 pages", "mint"]]},
                {"say": "In the code, both plans show `Index Cond`, so judge an index by its pages. Can Mia skip the book?",
                 "voice": "In the code, both plans show index cond, so judge an index by its pages. Can Mia skip the book?",
                 "mark": ["book"],
                 "notes": [["top", "judge an index by its buffers", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the amount in the index, the visibility map and VACUUM
            "part": 3,
            "title": "Amount in the index: 4 pages, no table",
            "chips": ["`INCLUDE (amount_minor)`, then `VACUUM`", "45 buffers before, then 4 and `Heap Fetches: 0`",
                      "One UPDATE: `Heap Fetches: 2`"],
            "show": ["book", "index", "shops", "mia", "watch", "vis"],
            "links": {MS: "hide", IB: "hide"},
            "set": {"index": {"rows": ["1000", ">09-30", ">09-29"], "hot": 0}, "book": {"slips": 3},
                    "vis": {"ticks": [0, 0, 0, 0, 0, 0, 0]}, "watch": {"value": .1}},
            "beats": [
                {"say": "Each lookup still ends in the book. So Mia adds the amount to each index entry: `INCLUDE` in the code.",
                 "voice": "Each lookup still ends in the book. So Mia adds the amount to each index entry: include, in the code.",
                 "mark": ["index"],
                 "notes": [["left", "in the entry, not in the sort order", "plain"]]},
                {"say": "Only the book knows which row versions a query can see. A card with one tick for each page says all-visible.",
                 "mark": ["vis"],
                 "notes": [["top", "the visibility map: a bit for each page", "sand"]]},
                {"say": "Before VACUUM, no page had a tick: 45 buffers. After it, the total read 4 index pages, with `Heap Fetches: 0`.",
                 "voice": "Before vacuum, no page had a tick: forty-five buffers. After it, the total read four index pages, with zero heap fetches.",
                 "mark": ["vis"], "set": {"vis": {"ticks": [1, 1, 1, 1, 1, 1, 1]}, "book": {"slips": 0}},
                 "move": [[MI, "req", 0], [MI, "back", 700, "back"]],
                 "notes": [["top", "Index Only Scan: 4 buffers", "mint"], ["right", "one UPDATE: 2 heap fetches", "plain"]]},
                {"say": "And each index costs writes: 42 MB of log with none, 89 to 90 MB with three. Then the next release comes.",
                 "voice": "And each index costs writes: forty-two megabytes of log with none, eighty-nine to ninety megabytes with three. Then the next release comes.",
                 "mark": ["index"],
                 "notes": [["left", "a cookbook is printed once; an index is not", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: five ways to miss an index; back to the first scene
            "part": 4,
            "title": "A changed column or type skips the index",
            "chips": ["`created_at::date`, `lower(email)`, `numeric` ids", "2,741 pages in place of 13",
                      "`setBigDecimal`: a Seq Scan of 23,818 pages"],
            "callout": ["warn", "Rule", "Keep the bare column on one side, and send ids with the type of the column."],
            "show": ["book", "index", "shops", "mia", "watch"],
            "links": {MS: "hide"},
            "set": {"index": {"rows": ["09-01", "09-02", "09-03"], "hot": None}, "book": {"slips": 0}, "watch": {"value": .1}},
            "beats": [
                {"say": "After a release, the screen is slow. The query turns `created_at` into a date with `::date`.",
                 "voice": "After a release, the screen is slow. The query turns created at into a date.",
                 "mark": ["mia"], "set": {"watch": {"value": .6}},
                 "notes": [["top", "a Filter, not an Index Cond", "danger"]]},
                {"say": "That is sliced lemon in an index of lemon. PostgreSQL reads the full index: 2,741 pages.",
                 "voice": "That is sliced lemon in an index of lemon. Postgres reads the full index: two thousand seven hundred forty-one pages.",
                 "mark": ["index"], "set": {"index": {"bad": 0}},
                 "move": [[MI, "req", 0], [MI, "req", 400], [MI, "req", 800]],
                 "notes": [["left", "the bare column: 13 pages", "mint"]]},
                {"say": "A program that sends the id as a `numeric` also misses. PostgreSQL reads all 23,818 pages.",
                 "voice": "A program that sends the id as a numeric also misses. Postgres reads all twenty-three thousand eight hundred eighteen pages.",
                 "mark": ["book"], "set": {"book": {"all": True}, "index": {"bad": None}, "watch": {"value": .8}},
                 "notes": [["right", "setBigDecimal: (payment_id)::numeric", "danger"]]},
                {"say": "The fix: a range on the bare column, and ids sent with `setLong`. Card 4242 costs 17 pages again.",
                 "voice": "The fix: a range on the bare column, and ids sent with set long. Card four thousand two hundred forty-two costs seventeen pages again.",
                 "mark": ["book"], "set": {"book": {"all": False, "slips": 8}, "index": {"rows": ["4241", "4242", "4243"], "hot": 1},
                                           "watch": {"value": .1}},
                 "move": [[MI, "req", 0], [IB, "req", 600], [IB, "back", 1200, "back"]],
                 "notes": [["right", "setLong: the primary key is used", "mint"]]},
                {"say": "Which query tops `pg_stat_statements` in your service?",
                 "voice": "Which query tops P G stat statements in your service?",
                 "mark": ["mia"],
                 "notes": [["top", "sort by total_exec_time, then EXPLAIN", "mint"]]},
            ],
        },
    ],
}
