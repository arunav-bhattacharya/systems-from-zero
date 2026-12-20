"""The stage of lesson store-11: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store11.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of your payments company at the end of the month. Omar must add up the amounts of
   1,000,000 card payments, and each payment is a paper receipt in one shoebox (a row store).
2. The people: Omar, who makes the monthly report.
3. The stake: one sum of one column reads all 8,404 pages, 66 MB, because each receipt carries six details.
4. The search: one receipt from near: 64 bytes, and the amount is 8 of them.
5. The first fix that fails: the date on the spine of each binder (a zone map) skips 7 of 9 row groups, but on a
   shuffled copy it skips nothing (9 of 9).
6. The turn: cut each receipt into strips in six binders (the column layout), squeeze each binder (5.5 MB), and load in
   time order so that the spines stay narrow. Warehouses do the same with files.
7. The return: the app keeps its single payments in the shoebox (PostgreSQL), batches go to the binders, and Omar's sum
   opens one binder. In your work: which report reads two columns of millions of rows?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, a shoebox of
receipts cut into strips and filed in binders. A receipt is already a payment row (sql-04, sql-08). The binders break
at compression, and the stage says so, as the text does. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The binder shelf is on the centre line at the back, and
Omar on the centre line in front. The shoebox (PostgreSQL) and the cloud warehouse are a mirror pair, with links to the
shelf along u = -6 and v = 6.
"""

BS, SW = "bs", "sw"     # the shoebox to the binders, the binders to the warehouse

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office. A low shelf with six ring binders stands in the middle at the back. An open "
           "shoebox full of receipts stands on the left, and a server rack, the cloud warehouse, stands on the right. "
           "Omar stands in front.",
    "legend": [["strips or rows that move to the binders", "write"], ["files that move to the warehouse", "back"]],
    "view": {"wide": [-350, -190, 700, 345], "phone": [-170, -185, 340, 420]},
    "slots": {
        "top": {"wide": [0, -170], "phone": [0, 200]},
        "left": {"wide": [-236, 100], "phone": [0, 142]},
        "right": {"wide": [236, 100], "phone": [0, 171]},
    },
    "things": {
        "shelf": {"kind": "BinderShelf", "at": [-6, 6], "phone": [-5, 5], "name": "Six binders", "tag": "over",
                  "opts": {"labels": ["id", "shop", "cur", "stat", "amt", "time"]}},
        "box": {"kind": "Shoebox", "at": [-6, -6], "phone": [-5, -3], "name": "Shoebox of receipts",
                "opts": {"fill": 3}},
        "wh": {"kind": "Server", "at": [6, 6], "phone": [2, 5], "name": "Cloud warehouse", "tag": "over"},
        "omar": {"kind": "Person", "at": [5, -5], "phone": [4, -4], "name": "Omar",
                 "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "deep",
                          "hair": "#1f1a17"}},
    },
    "links": {
        BS: ["box", "shelf", {"heads": "end"}],
        SW: ["shelf", "wh", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a sum of one column reads all six (the stake), then the binders
            "part": 0,
            "title": "One sum reads all 8,404 pages",
            "chips": ["`SELECT sum(amount_cents) FROM payments`", "`Buffers: shared hit=8404`",
                      "One column, and the scan pays for six"],
            "show": ["shelf", "box", "wh", "omar"],
            "links": {SW: "hide"},
            "set": {"shelf": {"open": None, "skip": [], "labels": ["id", "shop", "cur", "stat", "amt", "time"]}},
            "beats": [
                {"say": "Omar adds up the amounts of 1,000,000 card payments. Each payment is a receipt in one shoebox, with six details.",
                 "voice": "Omar adds up the amounts of one million card payments. Each payment is a receipt in one shoebox, with six details.",
                 "mark": ["box"],
                 "notes": [["left", "a receipt: one row with six columns", "sand"]]},
                {"say": "To add up the amounts, he reads every receipt. PostgreSQL touched all 8,404 pages, 66 MB.",
                 "voice": "To add up the amounts, he reads every receipt. Postgres touched all eight thousand four hundred four pages, sixty-six megabytes.",
                 "mark": ["box"],
                 "notes": [["top", "8,404 pages for one column", "danger"]]},
                {"say": "One row took 64 bytes, and its amount took 8 of them.",
                 "voice": "One row took sixty-four bytes, and its amount took eight of them.",
                 "mark": ["omar"]},
                {"say": "So Omar cuts each receipt into strips and files them in six binders, in the same order.",
                 "mark": ["shelf"], "move": [[BS, "write", 0], [BS, "write", 450], [BS, "write", 900]],
                 "notes": [["top", "one binder for each column", "sand"]]},
                {"say": "In the code, that is the column layout. The amount binder holds 8 MB, not 66.",
                 "voice": "In the code, that is the column layout. The amount binder holds eight megabytes, not sixty-six.",
                 "mark": ["shelf"], "set": {"shelf": {"open": 4}},
                 "notes": [["top", "the amount array: 8 MB", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: alike values squeeze small
            "part": 1,
            "title": "Alike values squeeze small: 5.5 MB",
            "chips": ["Dictionary, bit-packing, runs", "DuckDB: 5.5 MB against 66 MB",
                      "RLE on data with no runs grows"],
            "show": ["shelf", "box", "wh", "omar"],
            "links": {SW: "hide"},
            "set": {"shelf": {"open": None, "skip": [], "labels": ["id", "shop", "cur", "stat", "amt", "time"]}},
            "beats": [
                {"say": "The currency binder holds only four different strings. Omar gives each one a code.",
                 "mark": ["shelf"], "set": {"shelf": {"open": 2}},
                 "notes": [["top", "dictionary: four currencies, codes 0 to 3", "plain"]]},
                {"say": "Codes 0 to 3 need 2 bits, so 1,000,000 currencies take 250 kB. That is bit-packing.",
                 "voice": "Codes zero to three need two bits, so one million currencies take two hundred fifty kilobytes. That is bit-packing.",
                 "mark": ["shelf"], "set": {"shelf": {"open": 2}},
                 "notes": [["top", "bit-packing: 250 kB", "mint"]]},
                {"say": "Here the binders stop being a good picture. A strip with a code is as thick as a strip with EUR.",
                 "voice": "Here the binders stop being a good picture. A strip with a code is as thick as a strip with E U R.",
                 "mark": ["shelf"], "set": {"shelf": {"open": 2}},
                 "notes": [["right", "bits get smaller, paper does not", "danger"]]},
                {"say": "DuckDB stored all the payments in 5.5 MB, against the 66 MB heap of PostgreSQL.",
                 "voice": "Duck D B stored all the payments in five point five megabytes, against the sixty-six megabyte heap of Postgres.",
                 "mark": ["shelf"],
                 "notes": [["top", "5.5 MB against 66 MB", "mint"]]},
                {"say": "But a report for one day still opens each date binder. Can Omar skip some?",
                 "mark": ["omar"], "set": {"shelf": {"open": 5}}},
            ],
        },
        {   # chapter 3, part 3: zone maps skip chunks, only in load order (the first fix that fails on a shuffle)
            "part": 2,
            "title": "Dates on the spines skip 7 of 9 groups",
            "chips": ["A zone map: min and max of each chunk", "2 of 9 row groups; shuffled: 9 of 9",
                      "A random load order skips nothing"],
            "callout": ["warn", "Rule", "A zone map skips only what the load order kept together."],
            "show": ["shelf", "box", "wh", "omar"],
            "links": {SW: "hide"},
            "set": {"shelf": {"open": None, "skip": [], "labels": ["id", "shop", "cur", "stat", "amt", "time"]}},
            "beats": [
                {"say": "Omar files the dates in binders of a few days, with the first and last date on each spine.",
                 "mark": ["shelf"], "set": {"shelf": {"labels": ["time", "time", "time", "time", "time", "time"]}},
                 "notes": [["top", "a zone map: min and max of a chunk", "sand"]]},
                {"say": "In the code, these are zone maps. The one-day query scanned 2 of the 9 row groups.",
                 "voice": "In the code, these are zone maps. The one-day query scanned two of the nine row groups.",
                 "mark": ["shelf"], "set": {"shelf": {"labels": ["time", "time", "time", "time", "time", "time"], "skip": [0, 1, 4, 5]}},
                 "notes": [["top", "2 of 9 row groups scanned", "mint"]]},
                {"say": "Then the demo shuffles the same rows into a second table. The same query scanned 9 of 9.",
                 "voice": "Then the demo shuffles the same rows into a second table. The same query scanned nine of nine.",
                 "mark": ["shelf"], "set": {"shelf": {"labels": ["time", "time", "time", "time", "time", "time"], "skip": []}}, "move": [[BS, "write", 0], [BS, "write", 500]],
                 "notes": [["top", "shuffled: 9 of 9 row groups", "danger"]]},
                {"say": "In PostgreSQL, a BRIN index read 512 of the 8,404 pages.",
                 "voice": "In Postgres, a block range index read five hundred twelve of the eight thousand four hundred four pages.",
                 "mark": ["box"],
                 "notes": [["left", "BRIN: Heap Blocks: lossy=512", "plain"]]},
                {"say": "So the load order decides what a scan skips. How do the big warehouses use that?",
                 "mark": ["wh"], "links": {SW: "solid"}},
            ],
        },
        {   # chapter 4, part 4: cloud warehouses skip files
            "part": 3,
            "title": "Warehouses skip files by load order",
            "chips": ["Micro-partitions and sort keys", "1 hour of a year: 1/8760 of the files",
                      "A filter on one shop prunes little"],
            "show": ["shelf", "box", "wh", "omar"],
            "set": {"shelf": {"open": None, "skip": [], "labels": ["id", "shop", "cur", "stat", "amt", "time"]}},
            "beats": [
                {"say": "In the code, a warehouse keeps a zone map for each file. Snowflake calls the files micro-partitions.",
                 "mark": ["wh"], "move": [[SW, "back", 0], [SW, "back", 500]],
                 "notes": [["right", "micro-partitions of 50 to 500 MB", "plain"]]},
                {"say": "The ideal case: one hour of a year reads 1/8760 of the micro-partitions.",
                 "voice": "The ideal case: one hour of a year reads one part in eight thousand seven hundred sixty.",
                 "mark": ["wh"],
                 "notes": [["top", "one hour of a year: 1/8760", "mint"]]},
                {"say": "Payments loaded in time order prune well by date. A filter on one shop does not.",
                 "mark": ["wh"],
                 "notes": [["top", "each file holds payments of many shops", "danger"]]},
                {"say": "Redshift keeps the min and max of each 1 MB block. For one month of five years, a sort key removes up to 98%.",
                 "voice": "Redshift keeps the min and max of each one megabyte block. For one month of five years, a sort key removes up to ninety-eight percent.",
                 "mark": ["wh"],
                 "notes": [["right", "a sort key: up to 98% of blocks removed", "mint"]]},
                {"say": "But one changed value means a new file. Where do single payments live?",
                 "mark": ["box"]},
            ],
        },
        {   # chapter 5, part 5: rows for the app, binders for reports; back to the first scene
            "part": 4,
            "title": "Rows for the app, binders for reports",
            "chips": ["A row store, then batches to a column store", "A full payment reads six chunks",
                      "One insert at a time: many small pieces"],
            "callout": ["insight", "Rule", "Keep single rows in a row store, and load the column store in large batches."],
            "show": ["shelf", "box", "wh", "omar"],
            "links": {SW: "hide"},
            "set": {"shelf": {"open": None, "skip": [], "labels": ["id", "shop", "cur", "stat", "amt", "time"]}},
            "beats": [
                {"say": "A new payment writes to six binders, and one full payment reads from six places.",
                 "mark": ["shelf"],
                 "notes": [["top", "one row: six arrays", "danger"]]},
                {"say": "So the app keeps its payments in the shoebox, in PostgreSQL. A read of payment 42 reads one page.",
                 "voice": "So the app keeps its payments in the shoebox, in Postgres. A read of payment forty-two reads one page.",
                 "mark": ["box"],
                 "notes": [["left", "PostgreSQL: one payment at a time", "sand"]]},
                {"say": "Each night, a batch moves to the binders, sorted by the column that you filter on most.",
                 "mark": ["shelf"], "move": [[BS, "write", 0], [BS, "write", 300], [BS, "write", 600], [BS, "write", 900]],
                 "notes": [["top", "a nightly batch, sorted", "mint"]]},
                {"say": "At the end of the next month, Omar's sum opens one binder. Which report of yours reads two columns of millions of rows?",
                 "mark": ["shelf"], "set": {"shelf": {"open": 4}},
                 "notes": [["top", "which report reads two columns?", "mint"]]},
            ],
        },
    ],
}
