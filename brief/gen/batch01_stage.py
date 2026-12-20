"""The stage of lesson batch-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of your card company at month end. The accountants want one total for each shop, and
   the 10 million payments are paper receipts in one shoebox.
2. The people: Anna, who reads the receipts, and her friend Ben, who later brings a crowd of machines.
3. The stake: alone, Anna reads 581 to 661 MB per second, so 1 TB takes 25 to 29 minutes.
4. The search: one reader from near. The box is fast (the page cache), and Anna is the slow stage: one core.
5. The first fix that fails: more readers. 12 threads read only 4.9 to 5.1 times as fast, and on 1,000 machines 60 of
   the 62 seconds are startup. The count ends when the slowest friend ends.
6. The turn: cut each receipt into strips, one binder for each detail. The total opens two binders: 47.7 MB, against
   about 1 GB of CSV. Shrink the bytes first, then decide on more readers.
7. The return: the shoebox again. Most piles are small (90% of queries read less than 100 MB), and Anna reads 100 MB
   in about a sixth of a second. In your code: how many bytes does the nightly job read after each skip?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the shoebox
of receipts of the lesson on column stores. Friends who take stacks are more readers, and strips in binders are the
column layout, the same picture as store-11. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The shoebox, the stopwatch and the binders are on the
centre line, from the back to the front. Anna and Ben are a mirror pair, with links to the box along u = -7 and v = 7.
The crowd of machines stands at the place of Ben.
"""

A, B, C = "a", "b", "c"     # the box to Anna, the box to Ben, the box to the crowd

LABELS = ["id", "time", "shop", "card", "amt", "stat"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office. An open shoebox of receipts stands at the back in the middle. Anna stands on the "
           "left and Ben on the right, and each takes receipts from the box. A stopwatch stands in the middle, and a "
           "low shelf with six ring binders stands at the front.",
    "legend": [["receipts that a reader takes", "req"]],
    "view": {"wide": [-350, -205, 700, 410], "phone": [-170, -135, 340, 420]},
    "slots": {
        "top": {"wide": [0, -185], "phone": [0, 190]},
        "left": {"wide": [-205, 75], "phone": [0, 219]},
        "right": {"wide": [205, 75], "phone": [0, 248]},
    },
    "things": {
        "box": {"kind": "Shoebox", "at": [-8, 8], "phone": [-6, 6], "name": "Shoebox of receipts", "tag": "over",
                "opts": {"fill": 3}},
        "anna": {"kind": "Person", "at": [-8, -5], "phone": [-6, -2], "name": "Anna",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#a0703c"}},
        "ben": {"kind": "Person", "at": [5, 8], "phone": [2, 6], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "crowd": {"kind": "Crowd", "at": [5, 8], "phone": [2, 6], "name": "Machines",
                  "opts": {"people": 6, "face": "left"}},
        "watch": {"kind": "Stopwatch", "at": [-1, 1], "phone": [-1, 1], "name": "Stopwatch", "opts": {"value": .3}},
        "shelf": {"kind": "BinderShelf", "at": [5, -5], "phone": [3, -3], "name": "Binders",
                  "opts": {"labels": LABELS}},
    },
    "links": {
        A: ["box", "anna", {"heads": "end"}],
        B: ["box", "ben", {"heads": "end"}],
        C: ["box", "crowd", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one reader, and the slow stage (the stake)
            "part": 0,
            "title": "Anna alone reads 600 MB a second",
            "chips": ["`scan time = bytes read / bandwidth`", "581, 661 and 592 MB per second",
                      "1 TB takes 25 to 29 minutes"],
            "show": ["box", "anna", "ben", "watch"],
            "links": {B: "hide", C: "hide"},
            "set": {"watch": {"value": .2}},
            "beats": [
                {"say": "It is month end at your card company. The accountants want one total for each shop.",
                 "mark": ["box"],
                 "notes": [["top", "one total for each shop", "sand"]]},
                {"say": "The 10 million payments are receipts in one shoebox, and each total needs each receipt.",
                 "voice": "The ten million payments are receipts in one shoebox, and each total needs each receipt.",
                 "mark": ["box"],
                 "notes": [["top", "10 million payments: 846 MB of CSV", "plain"]]},
                {"say": "Anna reads each receipt one time. In the code, that is a full scan: bytes read over bandwidth.",
                 "mark": ["anna"], "move": [[A, "req", 0], [A, "req", 500], [A, "req", 1000]],
                 "notes": [["left", "a full scan", "sand"]]},
                {"say": "The file sits in the page cache, so the slow stage is Anna: one core.",
                 "mark": ["anna"],
                 "notes": [["left", "one core: 581 to 661 MB/s", "plain"]]},
                {"say": "She reads 581 to 661 MB per second, so 1 TB takes 25 to 29 minutes. Anna calls a friend.",
                 "voice": "She reads five hundred eighty-one to six hundred sixty-one megabytes per second, so one "
                          "terabyte takes twenty-five to twenty-nine minutes. Anna calls a friend.",
                 "mark": ["watch"], "set": {"watch": {"value": .8}},
                 "notes": [["top", "1 TB: 25 to 29 minutes", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: more threads, less than the count (the first fix)
            "part": 1,
            "title": "12 threads read only 5 times as fast",
            "chips": ["`SET threads` in DuckDB", "12 threads: 4.9 to 5.1 times as fast",
                      "Each doubling gives less than the last"],
            "show": ["box", "anna", "ben", "watch"],
            "links": {C: "hide"},
            "set": {"watch": {"value": .5}},
            "beats": [
                {"say": "Ben takes a stack from the box, and Anna takes the next. In the code, each friend is a thread.",
                 "mark": ["ben"], "move": [[A, "req", 0], [B, "req", 200], [A, "req", 700], [B, "req", 900]],
                 "notes": [["right", "Ben: a second thread", "sand"]]},
                {"say": "Four threads read 2.9 to 3.6 times as fast as one.",
                 "voice": "Four threads read two point nine to three point six times as fast as one.",
                 "mark": ["anna", "ben"], "move": [[A, "req", 0], [B, "req", 0], [A, "req", 500], [B, "req", 500]],
                 "notes": [["top", "4 threads: 2.9 to 3.6 times", "plain"]]},
                {"say": "So you expect 12 times as fast from 12 threads. The demo gave 4.9 to 5.1 times.",
                 "voice": "So you expect twelve times as fast from twelve threads. The demo gave four point nine to "
                          "five point one times.",
                 "mark": ["watch"], "set": {"watch": {"value": .35}},
                 "notes": [["top", "12 threads: 4.9 to 5.1 times", "danger"]]},
                {"say": "The test Mac has 8 performance cores and 4 slower efficiency cores. That explains only part of the gap.",
                 "voice": "The test Mac has eight performance cores and four slower efficiency cores. That explains only "
                          "part of the gap.",
                 "mark": ["ben"],
                 "notes": [["right", "8 performance + 4 efficiency cores", "plain"]]},
                {"say": "Each doubling gave less than the doubling before. So the accountants rent machines.",
                 "mark": ["anna", "ben"]},
            ],
        },
        {   # chapter 3, part 3: machines, startup and stragglers
            "part": 2,
            "title": "1,000 machines: 60 of 62 s is startup",
            "chips": ["`clusterSeconds` of the lab", "100 machines 80 s; 1,000 machines 62 s",
                      "The slowest machine sets the end"],
            "show": ["box", "anna", "crowd", "watch"],
            "links": {B: "hide"},
            "set": {"watch": {"value": .5}},
            "beats": [
                {"say": "Ben comes back with a crowd of machines, and they cut 1 TB into 7,451 blocks.",
                 "voice": "Ben comes back with a crowd of machines, and they cut one terabyte into seven thousand four "
                          "hundred fifty-one blocks.",
                 "mark": ["crowd"], "move": [[C, "req", 0], [C, "req", 300], [C, "req", 600]],
                 "notes": [["right", "7,451 blocks of 128 MiB", "plain"]]},
                {"say": "Each machine reads 500 MB a second, after 60 seconds of startup. One machine takes 2,060 seconds.",
                 "voice": "Each machine reads five hundred megabytes a second, after sixty seconds of startup. One "
                          "machine takes two thousand sixty seconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .95}},
                 "notes": [["top", "1 machine: 2,060 s", "plain"]]},
                {"say": "100 machines take 80 seconds. 1,000 machines take 62 seconds, and 60 of them are startup.",
                 "voice": "One hundred machines take eighty seconds. One thousand machines take sixty-two seconds, and "
                          "sixty of them are startup.",
                 "mark": ["watch"], "set": {"watch": {"value": .3}},
                 "notes": [["top", "1,000 machines: 60 of 62 s is startup", "danger"]]},
                {"say": "The count ends with the slowest friend. One bad disk read 1 MB/s in place of 30.",
                 "voice": "The count ends with the slowest friend. One bad disk read one megabyte per second in "
                          "place of thirty.",
                 "mark": ["crowd"],
                 "notes": [["right", "a straggler: 1 MB/s in place of 30", "danger"]]},
                {"say": "More machines make only the reading shorter. Can Anna read fewer bytes?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 4, part 4: fewer bytes, the binders (the turn)
            "part": 3,
            "title": "Two binders: 47.7 MB, not 1 GB",
            "chips": ["Parquet, one column after the other", "Parquet 47.7 MB; CSV 878 MB to 1.0 GB",
                      "A row layout cannot skip a field"],
            "callout": ["insight", "Rule", "Shrink the bytes first. Then decide if you need more readers."],
            "show": ["box", "anna", "ben", "watch", "shelf"],
            "links": {B: "hide", C: "hide"},
            "set": {"watch": {"value": .2}},
            "beats": [
                {"say": "Anna cuts each receipt into strips, and files the strips in one binder for each detail.",
                 "mark": ["shelf"],
                 "notes": [["top", "one binder for each column", "sand"]]},
                {"say": "To add up the amounts, she opens two binders and leaves the rest shut.",
                 "mark": ["shelf"], "set": {"shelf": {"open": 4, "skip": [1, 2, 3, 5]}}},
                {"say": "In the code, that is Parquet, a columnar layout. The total read 47.7 MB, against about 1 GB of CSV.",
                 "voice": "In the code, that is Parquet, a columnar layout. The total read forty-seven point seven "
                          "megabytes, against about one gigabyte of C S V.",
                 "mark": ["shelf"], "set": {"shelf": {"open": 4, "skip": [1, 2, 3, 5]}},
                 "notes": [["top", "Parquet, 2 columns: 47.7 MB read", "mint"],
                           ["left", "CSV: 878 MB to 1.0 GB read", "danger"]]},
                {"say": "On 1 TB, the 3 columns of the lab test shrink to 30 GB. One machine reads that in a minute.",
                 "voice": "On one terabyte, the three columns of the lab test shrink to thirty gigabytes. One machine "
                          "reads that in a minute.",
                 "mark": ["watch"], "set": {"shelf": {"open": 4, "skip": [1, 2, 3, 5]}, "watch": {"value": .4}},
                 "notes": [["top", "1 TB, 3 of 25 columns: 30 GB", "plain"]]},
                {"say": "So shrink the bytes first. But how big are most piles of receipts?",
                 "mark": ["box"]},
            ],
        },
        {   # chapter 5, part 5: most piles are small; back to the first scene
            "part": 4,
            "title": "90% of queries read under 100 MB",
            "chips": ["Tigani, \"Big Data is Dead\"", "90% of queries under 100 MB",
                      "A count for each card needs a sort"],
            "show": ["box", "anna", "crowd", "watch", "shelf"],
            "links": {B: "hide", C: "hide"},
            "set": {"watch": {"value": .1}, "shelf": {"open": 4, "skip": [1, 2, 3, 5]}},
            "beats": [
                {"say": "Back at the shoebox, Anna asks how big most piles are.",
                 "mark": ["box"]},
                {"say": "Jordan Tigani of BigQuery says that most customers had less than 1 TB. For big spenders, 90% of queries read under 100 MB.",
                 "voice": "Jordan Tigani of Big Query says that most customers had less than one terabyte. For big "
                          "spenders, ninety percent of queries read under one hundred megabytes.",
                 "mark": ["box"],
                 "notes": [["top", "90% of queries: under 100 MB", "plain"]]},
                {"say": "At her speed, 100 MB takes about a sixth of a second.",
                 "voice": "At her speed, one hundred megabytes takes about a sixth of a second.",
                 "mark": ["anna"],
                 "notes": [["left", "100 MB in about a sixth of a second", "mint"]]},
                {"say": "Rent the crowd for terabytes a day, a backfill, a huge join, or hours of work.",
                 "mark": ["crowd"],
                 "notes": [["right", "a cluster: terabytes a day, or hours", "plain"]]},
                {"say": "Next month end, Anna opens two binders, and the crowd stays home. How many bytes does your nightly job read after each skip?",
                 "mark": ["shelf"],
                 "notes": [["top", "bytes after each skip / bandwidth", "mint"]]},
            ],
        },
    ],
}
