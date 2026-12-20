"""The stage of lesson batch-04: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the archive room of your card company. One cupboard holds one shoebox of receipts for each day of
   November, with the day on its lid, and a list inside the door.
2. The people: Mia, an analyst who asks questions, and Omar, whose nightly job fills the boxes.
3. The stake: a file with '12.50 EUR' lands unchecked and the next query fails; a question by the time on each receipt
   opens every box; a box that is not on the list shows 0 rows. Nothing reports any of them.
4. The search: which boxes does each question open? `Scanning Files: 1/8` against all 8.
5. The first fix that fails: ask by `created_at`, the time inside the files, or list the shelf before each question
   (30,000 hourly boxes cost 30 list requests in a row).
6. The turn: ask by the lid (`dt`), and keep the list of boxes in the door (the metastore). Register each new day with
   `ADD PARTITION`: day 11-08 goes from 0 rows to 10,000.
7. The return: Hive tracks boxes, not files, so a box filled one file at a time shows part of a day, and 350 small
   files take about 8 times as long as 7. Table formats keep a list of each file. Next morning Mia opens one box. In
   your code: does each dashboard query filter on `dt`?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the shoebox
of receipts of the lesson on why big data systems exist, one box for each day with the date on the lid, and the list
inside the cupboard door as the metastore. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The cupboard and the stopwatch are on the centre line.
Omar and Mia are a mirror pair, with links to the cupboard along u = -8 and v = 8. The open door of the cupboard is on
the side of Omar, so his link ends at the list.
"""

OC, CM = "oc", "cm"     # Omar to the cupboard (a write), the cupboard to Mia (a read)

WEEK = ["1", "2", "3", "4", "5", "6", "7", None]
EIGHT = ["1", "2", "3", "4", "5", "6", "7", "8"]
LIST7 = ["1", "2", "3", "4", "5", "6", "7"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric archive room. A wooden cupboard stands at the back in the middle, with two shelves of "
           "shoeboxes, one for each day, and the day on each lid. Its left door stands open, with a paper list of the "
           "days inside. Omar stands on the left and Mia on the right. A stopwatch stands at the front.",
    "legend": [["a file that the job writes", "write"], ["receipts that a query reads", "req"]],
    "view": {"wide": [-350, -230, 700, 420], "phone": [-170, -170, 340, 475]},
    "slots": {
        "top": {"wide": [0, -210], "phone": [0, 190]},
        "left": {"wide": [-215, 95], "phone": [0, 249]},
        "right": {"wide": [215, 95], "phone": [0, 278]},
    },
    "things": {
        "cup": {"kind": "DayCupboard", "at": [-8, 8], "phone": [-6, 6], "name": "Cupboard of day boxes", "tag": "over",
                "opts": {"days": WEEK, "listed": LIST7}},
        "omar": {"kind": "Person", "at": [-8, -2], "phone": [-6, -1], "name": "Omar",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "deep",
                          "hair": "#1f1a17"}},
        "mia": {"kind": "Person", "at": [2, 8], "phone": [1, 6], "name": "Mia",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "light",
                         "hair": "#a0703c"}},
        "watch": {"kind": "Stopwatch", "at": [3, -3], "phone": [2, -2], "name": "Stopwatch", "opts": {"value": .2}},
    },
    "links": {
        OC: ["omar", "cup", {"heads": "end"}],
        CM: ["cup", "mia", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a folder plus a description is a table; schema on read (the stake)
            "part": 0,
            "title": "A cupboard plus a list is a table",
            "chips": ["`CREATE EXTERNAL TABLE ... LOCATION`", "2,000 rows, then 3,000, with no INSERT",
                      "'12.50 EUR' fails at the next query"],
            "show": ["cup", "omar", "mia"],
            "set": {"cup": {"days": WEEK, "listed": LIST7, "open": [], "bad": None, "half": None, "tiny": []}},
            "beats": [
                {"say": "Your card company keeps one shoebox of receipts for each day, in one cupboard. Mia asks the questions.",
                 "mark": ["cup"],
                 "notes": [["top", "one box for each day, the day on the lid", "sand"]]},
                {"say": "A list inside the door gives the name, columns and place of the boxes: the metastore.",
                 "mark": ["cup"],
                 "notes": [["top", "the list in the door: the metastore", "sand"]]},
                {"say": "Omar copies a file into a box, with no INSERT. The count goes from 2,000 to 3,000 rows.",
                 "voice": "Omar copies a file into a box, with no insert. The count goes from two thousand to three "
                          "thousand rows.",
                 "mark": ["omar"], "move": [[OC, "write", 0]],
                 "notes": [["left", "2,000 rows, then 3,000", "plain"]]},
                {"say": "Then a file with '12.50 EUR' as an amount lands unchecked. The next query fails.",
                 "voice": "Then a file with twelve point five zero E U R as an amount lands unchecked. The next query "
                          "fails.",
                 "mark": ["cup"], "set": {"cup": {"bad": 1}}, "move": [[OC, "write", 0], [CM, "req", 900]],
                 "notes": [["top", "'12.50 EUR' as INT64: the query fails", "danger"]]},
                {"say": "That is schema on read. PostgreSQL rejected the same row at the INSERT.",
                 "voice": "That is schema on read. Postgres rejected the same row at the insert.",
                 "mark": ["mia"], "set": {"cup": {"bad": 1}},
                 "notes": [["right", "PostgreSQL 18.7: rejected at INSERT", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: one directory per day, partition pruning
            "part": 1,
            "title": "The day on the lid opens 1 of 8 files",
            "chips": ["`WHERE dt = '2026-11-03'`", "`Scanning Files: 1/8`", "A filter on `created_at` opens all 8"],
            "show": ["cup", "omar", "mia"],
            "set": {"cup": {"days": WEEK, "listed": LIST7, "open": [], "bad": None, "half": None, "tiny": []}},
            "beats": [
                {"say": "Mia asks about 3 November. She reads the lids and opens one box.",
                 "voice": "Mia asks about the third of November. She reads the lids and opens one box.",
                 "mark": ["cup"], "set": {"cup": {"open": [2]}}, "move": [[CM, "req", 0]]},
                {"say": "In the code, each box is a directory, `dt=2026-11-03`. DuckDB opened 1 of 8 files.",
                 "voice": "In the code, each box is a directory, named D T equals the date. Duck D B opened one of eight "
                          "files.",
                 "mark": ["cup"], "set": {"cup": {"open": [2]}},
                 "notes": [["top", "WHERE dt = ...: Scanning Files: 1/8", "mint"]]},
                {"say": "Then she asks by the time printed on each receipt, `created_at`. The lids show only the date, so she opens each box.",
                 "voice": "Then she asks by the time printed on each receipt, created at. The lids show only the date, so "
                          "she opens each box.",
                 "mark": ["cup"], "set": {"cup": {"open": [0, 1, 2, 3, 4, 5, 6]}},
                 "move": [[CM, "req", 0], [CM, "req", 300], [CM, "req", 600]],
                 "notes": [["top", "created_at: opens all 8 files", "danger"]]},
                {"say": "The answer is right, and nothing reports the extra reads.",
                 "mark": ["mia"], "set": {"cup": {"open": [0, 1, 2, 3, 4, 5, 6]}}},
                {"say": "So Mia puts `dt` next to the time filter. But how does she know which boxes exist?",
                 "voice": "So Mia puts D T next to the time filter. But how does she know which boxes exist?",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 3, part 3: the metastore keeps the list of days
            "part": 2,
            "title": "A box not on the list shows 0 rows",
            "chips": ["`ALTER TABLE ... ADD PARTITION`", "2026-11-08: 0 rows, then 10,000",
                      "`MSCK REPAIR` lists the whole location"],
            "callout": ["warn", "Rule", "Register each new day when you write it."],
            "show": ["cup", "omar", "mia"],
            "set": {"cup": {"days": WEEK, "listed": LIST7, "open": [], "bad": None, "half": None, "tiny": []}},
            "beats": [
                {"say": "Mia can list the shelf first, but one S3 request lists at most 1,000 keys.",
                 "voice": "Mia can list the shelf first, but one S three request lists at most one thousand keys.",
                 "mark": ["cup"],
                 "notes": [["right", "ListObjectsV2: 1,000 keys at most", "plain"]]},
                {"say": "So 30,000 hourly boxes cost 30 requests in a row. The list in the door keeps each box.",
                 "voice": "So thirty thousand hourly boxes cost thirty requests in a row. The list in the door keeps each "
                          "box.",
                 "mark": ["cup"],
                 "notes": [["top", "30,000 partitions: 30 requests in a row", "danger"]]},
                {"say": "Omar shelves the box of 8 November, but not on the list. Mia gets 0 rows.",
                 "voice": "Omar shelves the box of the eighth of November, but not on the list. Mia gets zero rows.",
                 "mark": ["omar"], "set": {"cup": {"days": EIGHT}}, "move": [[OC, "write", 0], [CM, "req", 900]],
                 "notes": [["top", "rows for 2026-11-08, before: 0", "danger"]]},
                {"say": "In the code, Omar writes the day with `ADD PARTITION`, and Mia gets 10,000 rows.",
                 "voice": "In the code, Omar writes the day with add partition, and Mia gets ten thousand rows.",
                 "mark": ["cup"], "set": {"cup": {"days": EIGHT, "listed": EIGHT, "fresh": "8", "open": [7]}},
                 "move": [[OC, "write", 0], [CM, "req", 700]],
                 "notes": [["top", "after ADD PARTITION: 10,000 rows", "mint"]]},
                {"say": "`MSCK REPAIR` lists the whole shelf, which is slow. Does the list know each file?",
                 "voice": "M S C K repair lists the whole shelf, which is slow. Does the list know each file?",
                 "mark": ["cup"], "set": {"cup": {"days": EIGHT, "listed": EIGHT}}},
            ],
        },
        {   # chapter 4, part 4: where Hive breaks; back to the first scene
            "part": 3,
            "title": "350 small files take 8 times as long",
            "chips": ["Hive tracks directories, not files", "7 files 1.5 to 2.7 ms; 350 files 16.3 to 18.5 ms",
                      "A reader sees a day half written"],
            "show": ["cup", "omar", "mia", "watch"],
            "set": {"cup": {"days": EIGHT, "listed": EIGHT, "open": [], "bad": None, "half": None, "tiny": [],
                            "fresh": None}},
            "beats": [
                {"say": "Omar fills one day with 200 files, one at a time.",
                 "voice": "Omar fills one day with two hundred files, one at a time.",
                 "mark": ["omar"], "set": {"cup": {"half": 7}},
                 "move": [[OC, "write", 0], [OC, "write", 350], [OC, "write", 700]],
                 "notes": [["left", "a write is not atomic", "danger"]]},
                {"say": "Mia can open the box in between. In the code, Hive tracks directories, not files.",
                 "mark": ["mia"], "set": {"cup": {"half": 7, "open": [7]}}, "move": [[CM, "req", 0]],
                 "notes": [["right", "a reader sees part of a day", "danger"]]},
                {"say": "The same 70,000 payments in 350 files took about 8 times as long as in 7 files.",
                 "voice": "The same seventy thousand payments in three hundred fifty files took about eight times as long "
                          "as in seven files.",
                 "mark": ["watch"], "set": {"cup": {"tiny": [0, 1, 2, 3, 4, 5, 6, 7]}, "watch": {"value": .8}},
                 "notes": [["top", "7 files: 1.5 to 2.7 ms", "plain"], ["top", "350 files: 16.3 to 18.5 ms", "danger"]]},
                {"say": "Iceberg and Delta Lake keep a list of each file, and publish a write in one step.",
                 "mark": ["cup"],
                 "notes": [["top", "a table format: a list of each file", "mint"]]},
                {"say": "Next morning, Mia asks by the lid and opens one box. Does each dashboard query of your team filter on `dt`?",
                 "voice": "Next morning, Mia asks by the lid and opens one box. Does each dashboard query of your team "
                          "filter on D T?",
                 "mark": ["cup"], "set": {"cup": {"open": [2]}, "watch": {"value": .2}}, "move": [[CM, "req", 0]],
                 "notes": [["top", "does each query filter on dt?", "mint"]]},
            ],
        },
    ],
}
