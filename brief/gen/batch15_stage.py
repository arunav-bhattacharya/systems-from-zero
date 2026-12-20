"""The stage of lesson batch-15: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch15.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: a courier depot with one shelf of parcels (one Iceberg table of payments), a bike, a fleet of vans and a
   lorry.
2. The people: Nina at the dispatch desk, and her customers: finance with an envelope (the monthly report), forty
   offices of analysts (the dashboard) and the fraud team with an archive (the backfill).
3. The stake: a team says that a table of 4 TB needs Spark. A lorry sent for an envelope wastes time and a cluster, and
   a bike sent for an archive does not finish.
4. The search: Nina weighs one parcel: the finance report reads 110 GB of 4 TB after the days, and 7.3 GB after the
   columns, so 1.7 to 2.7 seconds.
5. The first fix that fails: one vehicle for every parcel. The lorry's best run took 13 to 17 times the bike's, and the
   bike alone serves 40 users in 206 to 318 seconds.
6. The turn: route each parcel on its own, and keep one shelf that all take from (the picture breaks there: no copy;
   both engines read 800,000, then 1,200,000). The vans are Trino, with a retry policy; ClickHouse is a shop with its
   own stock, a second copy.
7. The return: back at the desk, most parcels are envelopes (90% of queries under 100 MB; a $700 laptop, cold, 59.73
   s), but the archive still needs the lorry. In your work: what does your largest job read?

The picture is the analogy of the lesson text (brief/retrofit/batch-15.md): the courier company, bike, vans and
lorries. The shelf is the place where the lesson text says the picture breaks. Each number of the stage is a number
of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The shelf stands in the middle, and four spokes leave it:
the bike (front left, along u = -2) and the vans (front right, along v = 2) are a mirror pair, and so are the lorry
(back right, along u = -2) and ClickHouse's own stock (back left, along v = 2). Nina's desk is on the centre line, at
the front. The own stock is faint until step 4.
"""

S_B, S_V, S_L, S_C = "sb", "sv", "sl", "sc"     # shelf to bike, vans, lorry and the own stock


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


ALL = ["shelf", "bike", "van", "lorry", "copy", "desk"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric courier depot. One shelf of parcel boxes stands in the middle, and four lines leave it. A bike "
           "at the front left, vans at the front right and a lorry at the back right take from the shelf. A second "
           "shelf at the back left holds its own stock. Nina's dispatch desk with scales stands at the front.",
    "legend": [["an envelope by bike", "req"], ["a box by van", "msg"], ["an archive by lorry", "heavy"],
               ["a breakdown", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -268, 340, 504]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -246]},
        "left": {"wide": [-225, 20], "phone": [0, 174]},
        "right": {"wide": [225, 20], "phone": [0, 202]},
    },
    "things": {
        "shelf": {"kind": "ShoeStore", "at": [-2, 2], "phone": [-4, 4], "name": "one table", "tag": "over",
                  "opts": {"boxes": 9}},
        "bike": {"kind": "Bicycle", "at": [-2, -12], "phone": [-4, -4], "name": "bike: DuckDB"},
        "van": {"kind": "Van", "at": [12, 2], "phone": [4, 4], "name": "vans: Trino", "opts": {"load": False}},
        "lorry": {"kind": "LoadTruck", "at": [-2, 10], "phone": [-4, 12], "name": "lorry: Spark",
                  "opts": {"load": "box", "fill": 4}},
        "copy": {"kind": "ShoeStore", "at": [-10, 2], "phone": [-12, 4], "name": "ClickHouse copy", "tag": "over",
                 "opts": {"boxes": 5}},
        "desk": {"kind": "PostCounter", "at": [6, -6], "phone": [4, -4], "name": "Nina, dispatch",
                 "opts": {"parcel": True}},
    },
    "links": {
        S_B: ["shelf", "bike", {"heads": "end"}],
        S_V: ["shelf", "van", {"heads": "end"}],
        S_L: ["shelf", "lorry", {"heads": "end"}],
        S_C: ["shelf", "copy", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: size the query, not the table
            "part": 0,
            "title": "Weigh the parcel, not the warehouse",
            "chips": ["4 TB table, 30 of 1,095 days, 4 of 60 columns", "7.3 GB in 1.7 to 2.7 s on one machine",
                      "40 dashboard users share one machine"],
            "callout": ["insight", "Rule", "Size the query, not the table."],
            "show": ALL,
            "beats": [
                B("Nina runs the dispatch desk of a courier. A team says that a table of 4 TB needs Spark.",
                  "Nina runs the dispatch desk of a courier. A team says that a table of four terabytes needs Spark.",
                  mark=["desk"],
                  notes=[["top", "4 TB: 3 years, 60 columns", "sand"]]),
                B("Nina weighs the parcel instead. The finance report reads 30 of 1,095 days: 110 GB.",
                  "Nina weighs the parcel instead. The finance report reads thirty of one thousand ninety-five days: one hundred ten gigabytes.",
                  mark=["shelf"], set={"shelf": {"boxes": 5}}),
                B("It reads 4 of 60 columns, so 7.3 GB is left. That takes 1.7 to 2.7 seconds on the test Mac.",
                  "It reads four of sixty columns, so seven point three gigabytes is left. That takes one point seven to two point seven seconds on the test Mac.",
                  mark=["bike"], set={"shelf": {"boxes": 2}}, move=[[S_B, "req", 0]],
                  notes=[["left", "4 TB, then 110 GB, then 7.3 GB", "mint"]]),
                B("A dashboard for 40 users is different. Each query is small, but together they took 206 to 318 seconds.",
                  "A dashboard for forty users is different. Each query is small, but together they took two hundred six to three hundred eighteen seconds.",
                  mark=["van"], set={"shelf": {"boxes": 9}}, move=[[S_V, "msg", 0], [S_V, "msg", 500]],
                  notes=[["right", "40 users at once: 206 to 318 s", "danger"]]),
            ],
        },
        {   # chapter 2, part 1: DuckDB against Spark on one laptop
            "part": 1,
            "title": "A bike beats a lorry across town",
            "chips": ["10,000,000 payments, 106 MB, 140 rows", "DuckDB 26 to 32 ms, Spark best 413 to 450 ms",
                      "Spark pays the costs of a cluster each time"],
            "show": ALL,
            "beats": [
                B("The envelope is one query over 10,000,000 payments. The bike is DuckDB, a library inside your program.",
                  "The envelope is one query over ten million payments. The bike is Duck D B, a library inside your program.",
                  mark=["bike"],
                  notes=[["top", "same 12 cores, same 140 rows", "plain"]]),
                B("The bike took 26 to 32 ms when warm.",
                  "The bike took twenty-six to thirty-two milliseconds when warm.",
                  mark=["bike"], move=[[S_B, "req", 0]],
                  notes=[["left", "DuckDB: 26 to 32 ms", "mint"]]),
                B("The lorry is Spark. Its best run took 413 to 450 ms.",
                  "The lorry is Spark. Its best run took four hundred thirteen to four hundred fifty milliseconds.",
                  mark=["lorry"], move=[[S_L, "heavy", 0]],
                  notes=[["right", "session start: 1,485 to 1,597 ms", "danger"]]),
                B("The lorry plans the trip and writes shuffle files, even for one envelope. That is 13 to 17 times slower.",
                  "The lorry plans the trip and writes shuffle files, even for one envelope. That is thirteen to seventeen times slower.",
                  mark=["lorry"]),
                B("When does the lorry pay off? Past about 1.7 to 2.6 TB in 10 minutes, or 32 GiB.",
                  "When does the lorry pay off? Past about one point seven to two point six terabytes in ten minutes, or thirty-two gibibytes.",
                  mark=["shelf"],
                  notes=[["top", "past 1.7 to 2.6 TB, or 32 GiB: a cluster", "sand"]]),
            ],
        },
        {   # chapter 3, part 2: one Iceberg table, two engines
            "part": 2,
            "title": "Bike and lorry take from one shelf",
            "chips": ["`iceberg_scan` on the table folder", "800,000, then 1,200,000 in both engines",
                      "Snapshots `[1]`, then `[1, 2]`"],
            "show": ALL,
            "beats": [
                B("Here the picture breaks. A real courier stocks each van, but this depot has one shelf: one Iceberg table.",
                  mark=["shelf"],
                  notes=[["top", "one table; each engine reads it", "sand"]]),
                B("The lorry puts 1,000,000 payments on the shelf. The bike then counts 800,000 captured ones, like the lorry.",
                  "The lorry puts one million payments on the shelf. The bike then counts eight hundred thousand captured ones, like the lorry.",
                  mark=["lorry"], move=[[S_L, "write", 0, "back"], [S_B, "req", 1100]],
                  notes=[["left", "both: 800,000 captured", "mint"]]),
                B("The lorry adds 500,000 more. Both see 1,200,000 payments, and the bike sees snapshots `[1, 2]`.",
                  "The lorry adds five hundred thousand more. Both see one million two hundred thousand payments, and the bike sees snapshots one and two.",
                  mark=["bike"], move=[[S_L, "write", 0, "back"], [S_B, "req", 1100]],
                  notes=[["right", "both: 1,200,000; snapshots [1, 2]", "mint"]]),
                B("The bike never talked to the lorry. It read the metadata and the listed files.",
                  mark=["shelf"]),
                B("Nothing was copied. So who takes boxes to forty offices?",
                  mark=["van"]),
            ],
        },
        {   # chapter 4, part 3: Trino and ClickHouse
            "part": 3,
            "title": "Vans for many users, a shop with stock",
            "chips": ["`iceberg.catalog.type=rest` in Trino 484", "`retry-policy`: `QUERY` or `TASK`",
                      "ClickHouse MergeTree: a second copy"],
            "show": ALL,
            "beats": [
                B("Forty offices that each want a box by noon need a fleet of vans: Trino. It reads the same shelf.",
                  mark=["van"], move=[[S_V, "msg", 0], [S_V, "msg", 400], [S_V, "msg", 800]],
                  notes=[["top", "Trino 484: the same REST catalog", "plain"]]),
                B("The trade is a breakdown. Without fault tolerance, a failed worker fails the whole query.",
                  mark=["van"], move=[[S_V, "kill", 0]],
                  notes=[["right", "no retry: the query fails", "danger"]]),
                B("With `retry-policy` set to `TASK`, only the failed tasks run again. That needs an exchange manager.",
                  "With the retry policy set to task, only the failed tasks run again. That needs an exchange manager.",
                  mark=["van"],
                  notes=[["right", "TASK: needs an exchange manager", "mint"]]),
                B("Spark keeps that data in shuffle files, so it suits long jobs.",
                  mark=["lorry"]),
                B("ClickHouse is a shop with its own stock. It answers in under a second, from a second copy of the data.",
                  "Click House is a shop with its own stock. It answers in under a second, from a second copy of the data.",
                  mark=["copy"], move=[[S_C, "write", 0]],
                  notes=[["left", "MergeTree: its own sorted parts", "sand"]]),
            ],
        },
        {   # chapter 5, part 4: most questions are small; back to the desk
            "part": 4,
            "title": "Most parcels are envelopes",
            "chips": ["90% of queries under 100 MB", "A $700 laptop: 59.73 s cold on ClickBench",
                      "A backfill of 3 years is a job"],
            "show": ALL,
            "beats": [
                B("Back at the desk, most parcels are envelopes. An essay says 90% of BigQuery queries read under 100 MB.",
                  "Back at the desk, most parcels are envelopes. An essay says ninety percent of Big Query queries read under one hundred megabytes.",
                  mark=["desk"],
                  notes=[["top", "90% of queries: under 100 MB", "plain"]]),
                B("On ClickBench, a $700 laptop took 59.73 seconds cold. Two cloud machines took longer.",
                  "On Click Bench, a laptop of seven hundred dollars took fifty-nine point seven three seconds cold. Two cloud machines took longer.",
                  mark=["bike"], move=[[S_B, "req", 0]],
                  notes=[["right", "cold: 59.73 s, not 145.08 or 169.67 s", "mint"]]),
                B("A backfill of three years is still a job for the lorry.",
                  mark=["lorry"], move=[[S_L, "heavy", 0]],
                  notes=[["left", "backfill: 2,000 GB, a job", "sand"]]),
                B("Route each parcel on its own. A team with 300 GB can start with Iceberg, a REST catalog and DuckDB.",
                  "Route each parcel on its own. A team with three hundred gigabytes can start with Iceberg, a rest catalog and Duck D B.",
                  mark=["shelf"]),
                B("What does your largest job read, and who waits for it?",
                  mark=["desk"],
                  notes=[["top", "your largest job: what does it read?", "mint"]]),
            ],
        },
    ],
}

# The own stock stands in the scene from the start, faint until step 4, so the scene keeps one size in each step.
for _i, _st in enumerate(STAGE["steps"]):
    for _b in _st["beats"]:
        if _i < 3:
            _b["dim"] = _b.get("dim", []) + ["copy"]
