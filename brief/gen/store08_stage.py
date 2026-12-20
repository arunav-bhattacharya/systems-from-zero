"""The stage of lesson store-08: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the support desk of your payments company. Callers describe shops, times, places and complaints in their
   own words, and Ivy keeps a road atlas on her desk.
2. The people: Ivy at the support desk, and the callers she answers.
3. The stake: a sorted list of whole names cannot find "bike" in the middle of a name, so each question reads each
   name. A B+tree on (lat, lon) reads a band across Europe, 4,098 entries for 11 readers.
4. The search: what each part of the atlas does: the street index at the back, the pages inside pages, the roads.
5. The first fix: one sorted index for each question. It fails for words, for time, for a map and for meaning.
6. The turn: the right index for each shape: the street index (an inverted index), a tear-off pad with one sheet an
   hour (chunks; here the atlas breaks), pages inside pages (an R-tree, GiST), roads in layers (HNSW). The limit: the
   road walk with a filter returns 4.0 rows of 10, with no error.
7. The return: an iterative scan gives the caller of the complaint all 10 matches. In your code: do you count the rows
   that come back?

The picture is the analogy of the lesson (brief/retrofit/store-08.md): the road atlas, its street index, its pages
inside pages, and the drive to a friend in another city. The analogy breaks at time, and the stage says so; the hours
are the sheets of a tear-off pad. The street index is the same picture as the index at the back of the cookbook of the
lesson on indexes. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Ivy's desk is on the centre line in front, the atlas on
the centre line at the back. The street index and the tear-off pad are a mirror pair, with links to Ivy along v = -4
and u = 4; the street index points into the atlas along u = -6.
"""

IX, XA, IP = "ix", "xa", "ip"     # Ivy and the street index, the street index and the atlas, Ivy and the pad

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Ivy sits at a support desk in front. An open road atlas stands at the back, in "
           "the middle. An open index book, the street index of the atlas, stands on the left. A tear-off pad with one "
           "sheet for each hour stands on the right.",
    "legend": [["a question that Ivy looks up", "req"], ["the answer that comes back", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -190, 340, 460]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -172]},
        "left": {"wide": [-205, 132], "phone": [0, 184]},
        "right": {"wide": [205, 132], "phone": [0, 215]},
    },
    "things": {
        "atlas": {"kind": "Atlas", "at": [-6, 6], "phone": [-6, 6], "name": "Road atlas", "tag": "over",
                  "opts": {"grid": True}},
        "index": {"kind": "IndexBook", "at": [-6, -4], "phone": [-6, -2], "name": "Street index", "tag": "over",
                  "opts": {"rows": ["bike", "bikes", "coffee"]}},
        "pad": {"kind": "TearPad", "at": [4, 6], "phone": [2, 6], "name": "Hour pad",
                "opts": {"label": "09:00", "sheets": 24}},
        "ivy": {"kind": "ServiceDesk", "at": [4, -4], "phone": [2, -2], "name": "Ivy, support",
                "opts": {"sign": "support", "skin": "medium", "hair": "#2b211c", "bun": True, "shirt": "purple"}},
    },
    "links": {
        IX: ["ivy", "index", {"heads": "both"}],
        XA: ["index", "atlas", {"heads": "end"}],
        IP: ["ivy", "pad", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the inverted index, the street index at the back
            "part": 0,
            "title": "Each word points to the shops with it",
            "chips": ["An inverted index: a posting list for each word", "Short name 0.506, long name 0.313",
                      "Two analyzers: `bikes` never meets `bike`"],
            "show": ["atlas", "index", "pad", "ivy"],
            "links": {IP: "hide"},
            "set": {"index": {"rows": ["bike", "bikes", "coffee"]}},
            "beats": [
                {"say": "A caller tells Ivy about the Northwind bike place. A sorted list of whole names cannot find bike in the middle.",
                 "mark": ["ivy"],
                 "notes": [["top", "a B+tree on name: LIKE reads each name", "danger"]]},
                {"say": "So Ivy opens the street index at the back of her atlas. In the code, that is an inverted index.",
                 "mark": ["index"], "set": {"index": {"hot": 1}}, "move": [[IX, "req", 0], [IX, "back", 900, "back"]],
                 "notes": [["left", "each word: a posting list of shops", "sand"]]},
                {"say": "A rare word counts more, and a long name counts less. Northwind Coffee scores 0.506, and Northwind Bikes 0.313.",
                 "voice": "A rare word counts more, and a long name counts less. Northwind Coffee scores zero point five zero six, and Northwind Bikes zero point three one three.",
                 "mark": ["index"],
                 "notes": [["left", "BM25: idf times a tf part", "plain"]]},
                {"say": "The same analyzer must cut both sides, or bikes never meets bike. Then a caller asks about the bank waits.",
                 "mark": ["pad"], "links": {IP: "solid"},
                 "notes": [["right", "standard keeps bikes, english stems it", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: chunks of time; the atlas breaks here
            "part": 1,
            "title": "One sheet an hour; old sheets go whole",
            "chips": ["A hypertable: one chunk for each hour", "09:00 opens 1 chunk; the drop takes 18",
                      "An average of averages: 500 ms, not 108"],
            "show": ["atlas", "index", "pad", "ivy"],
            "links": {XA: "hide"},
            "set": {"index": {"rows": ["bike", "bikes", "coffee"], "hot": None}, "pad": {"label": "09:00", "sheets": 24, "torn": 0}},
            "beats": [
                {"say": "Each card tap waits for the bank, and the program records each wait.",
                 "mark": ["ivy"],
                 "notes": [["top", "2,000 taps a second: a time series", "plain"]]},
                {"say": "The atlas fails here: it never grows. So Ivy keeps a tear-off pad, one sheet for each hour.",
                 "mark": ["pad"],
                 "notes": [["right", "the pad: one chunk for each hour", "sand"]]},
                {"say": "A question about 09:00 opens one sheet of 24. In the code, a sheet is a chunk.",
                 "voice": "A question about nine in the morning opens one sheet of twenty-four. In the code, a sheet is a chunk.",
                 "mark": ["pad"], "set": {"pad": {"hot": True}}, "move": [[IP, "req", 0], [IP, "back", 900, "back"]],
                 "notes": [["right", "the other 23 chunks are not in the plan", "mint"]]},
                {"say": "To drop the hours before 18:00, Ivy tears off 18 sheets whole, not row by row.",
                 "voice": "To drop the hours before six in the evening, Ivy tears off eighteen sheets whole, not row by row.",
                 "mark": ["pad"], "set": {"pad": {"hot": False, "label": "18:00", "sheets": 6, "torn": 3}},
                 "notes": [["right", "drop_chunks: 64,800 rows stay", "mint"]]},
                {"say": "Keep sums and counts, because averages do not add up. Then a skimmer turns up in Amsterdam.",
                 "mark": ["atlas"],
                 "notes": [["top", "10,800 / 100 = 108 ms, not 500", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: pages inside pages, an R-tree in GiST
            "part": 2,
            "title": "Pages inside pages: 8 reads, not 22",
            "chips": ["GiST: an R-tree of rectangles", "The box: B+tree 22 pages, GiST 8",
                      "No index: 8,334 pages, 122 to 131 ms"],
            "callout": ["insight", "Rule", "Index a map by areas, not by one sorted direction."],
            "show": ["atlas", "index", "pad", "ivy"],
            "links": {IP: "hide"},
            "set": {"pad": {"label": "18:00", "sheets": 6, "torn": 3}, "index": {"rows": ["bike", "bikes", "coffee"], "hot": None}},
            "beats": [
                {"say": "A shop in Amsterdam reports a skimmer, so Ivy checks each card reader near it.",
                 "mark": ["atlas"], "set": {"atlas": {"box": True, "pin": True}},
                 "notes": [["top", "a box of about 11 km by 10 km", "plain"]]},
                {"say": "A B+tree on latitude, then longitude, reads one band across Europe: 4,098 entries for 11 readers.",
                 "voice": "A B plus tree on latitude, then longitude, reads one band across Europe: four thousand ninety-eight entries for eleven readers.",
                 "mark": ["atlas"], "set": {"atlas": {"band": True}},
                 "notes": [["left", "(lat, lon): one direction in order", "danger"]]},
                {"say": "A region page of the atlas holds the city pages. Ivy opens only the pages that overlap the box.",
                 "mark": ["atlas"], "set": {"atlas": {"band": False, "boxes": True}},
                 "notes": [["left", "each node: the rectangle around its entries", "sand"]]},
                {"say": "In the code, that is an R-tree, GiST in PostgreSQL. It read 8 pages, and the B+tree 22.",
                 "voice": "In the code, that is an R tree, gist in Postgres. It read eight pages, and the B plus tree twenty-two.",
                 "mark": ["atlas"],
                 "notes": [["top", "GiST 8 pages, B+tree 22", "mint"]]},
                {"say": "Then a caller describes a complaint, with no exact word to look up.",
                 "mark": ["index"],
                 "notes": [["right", "GiST: 12 pages, 0.13 to 0.17 ms", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: HNSW, the roads in layers, and the filter trap; back to the first scene
            "part": 3,
            "title": "The road walk finds 10; a filter, 4",
            "chips": ["HNSW: `m` 16, `ef_search` 40", "Recall 0.940 to 0.955 at 10, 1.000 at 40",
                      "A filter after the walk: 4.0 rows, no error"],
            "callout": ["warn", "Rule", "Count the rows that come back, and set hnsw.iterative_scan."],
            "show": ["atlas", "index", "pad", "ivy"],
            "links": {IP: "hide"},
            "set": {"pad": {"label": "18:00", "sheets": 6, "torn": 3}, "atlas": {"route": 0}},
            "beats": [
                {"say": "A caller says charged twice for one bike rental. A model turns each text into a vector.",
                 "mark": ["ivy"],
                 "notes": [["top", "close meanings: close vectors", "plain"]]},
                {"say": "Ivy drives as to a friend's city: motorway, main road, then streets.",
                 "mark": ["atlas"], "set": {"atlas": {"route": 3}},
                 "notes": [["left", "the layers of the graph: few, then all", "sand"]]},
                {"say": "In the code, that is an HNSW graph. A query took 0.33 to 0.38 ms.",
                 "voice": "In the code, that is an H N S W graph. A query took zero point three three to zero point three eight milliseconds.",
                 "mark": ["atlas"],
                 "notes": [["left", "exact search: 2,138 pages, 7.5 to 7.9 ms", "plain"]]},
                {"say": "Then a filter runs after the walk, and `LIMIT 10` gives 4.0 rows, with no error.",
                 "voice": "Then a filter runs after the walk, and limit ten gives four point zero rows, with no error.",
                 "mark": ["atlas"],
                 "notes": [["right", "a filter that keeps 1 row in 11", "danger"]]},
                {"say": "An iterative scan gives the caller all 10. Does your code count the rows that come back?",
                 "voice": "An iterative scan gives the caller all ten. Does your code count the rows that come back?",
                 "mark": ["ivy"],
                 "notes": [["right", "iterative scan: 10.0 rows", "mint"]]},
            ],
        },
    ],
}
