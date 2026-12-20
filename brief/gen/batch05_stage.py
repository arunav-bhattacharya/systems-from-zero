"""The stage of lesson batch-05: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: moving day. Leo packs his books into four boxes, and writes on each box the range of authors inside,
   such as A-C. In the code: 400,000 payments in one Parquet file with four row groups.
2. The people: Leo, who packs and later reads, and his friend Nina, who packs in any order.
3. The stake: in the new flat, Leo wants only the last authors (each payment above 240,000 cents) and does not want to
   open each box.
4. The search: the sheet of labels, written last (the footer, 2,315 bytes, before `PAR1`). The reader starts there.
5. The first fix that fails: Nina's boxes each say A-Z (rows in random order), so Leo opens all four: 400,000 rows for
   16,200 matches.
6. The turn: pack in order. Only the last box can match: 98,944 rows, the same 16,200 matches.
7. The return: the label still fails three ways (a function around the column, an unsorted column, INT96 times with no
   range), and each reads all 200,000 rows. Next move, Leo packs in order. In your code: count the rows that the scan
   handed on, not the pushed filters.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson and of its
video, moving boxes labelled with the range inside (min and max of a row group). A label "A-Z" is a wide range (rows in
random order); a label "books" has no range (no statistics). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The row of boxes and the sheet are on the centre line.
Leo and Nina are a mirror pair, with links to the boxes along u = -8 and v = 8. Leo reads the sheet along v = -2.
"""

LB, NB, LS = "lb", "nb", "ls"     # Leo to the boxes, Nina to the boxes, Leo to the sheet

SORTED = ["A-C", "D-H", "I-N", "O-Z"]
RANDOM = ["A-Z", "A-Z", "A-Z", "A-Z"]
WEEK = ["1-2", "3-4", "5-6", "7"]
NONE = ["books", "books", "books", "books"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor on moving day. Four cardboard boxes stand in a row at the back, each with a label of the "
           "range of authors inside. Leo stands on the left and Nina on the right. A sheet on a stand at the front "
           "lists the labels of all four boxes.",
    "legend": [["books that go into a box", "write"], ["a look at a sheet or a box", "req"]],
    "view": {"wide": [-350, -230, 700, 445], "phone": [-170, -150, 340, 460]},
    "slots": {
        "top": {"wide": [0, -210], "phone": [0, 220]},
        "left": {"wide": [-215, 110], "phone": [0, 249]},
        "right": {"wide": [215, 110], "phone": [0, 278]},
    },
    "things": {
        "boxes": {"kind": "MovingBoxes", "at": [-8, 8], "phone": [-6, 6], "name": "Four boxes", "tag": "over",
                  "opts": {"labels": SORTED}},
        "leo": {"kind": "Person", "at": [-8, -2], "phone": [-6, -2], "name": "Leo",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#6b4a2e"}},
        "nina": {"kind": "Person", "at": [2, 8], "phone": [2, 6], "name": "Nina",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "sheet": {"kind": "LabelSheet", "at": [2, -2], "phone": [2, -2], "name": "Sheet of labels",
                  "opts": {"title": "labels", "rows": SORTED}},
    },
    "links": {
        LB: ["leo", "boxes", {"heads": "end"}],
        NB: ["nina", "boxes", {"heads": "end"}],
        LS: ["leo", "sheet", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: row groups, chunks, and a footer written last
            "part": 0,
            "title": "The sheet of labels is written last",
            "chips": ["Row groups, column chunks, a footer", "A footer of 2,315 bytes, then `PAR1`",
                      "One run for each column needs all rows first"],
            "show": ["boxes", "leo", "nina", "sheet"],
            "links": {NB: "hide"},
            "set": {"boxes": {"labels": SORTED, "open": [], "skip": []},
                    "sheet": {"rows": SORTED, "hot": None, "bad": False}},
            "beats": [
                {"say": "Leo moves house. On each of four book boxes, he writes the range of authors, such as A-C.",
                 "voice": "Leo moves house. On each of four book boxes, he writes the range of authors, such as A to C.",
                 "mark": ["boxes"], "move": [[LB, "write", 0], [LB, "write", 400]],
                 "notes": [["top", "a box with a range on its label", "sand"]]},
                {"say": "In the code, the books are 400,000 payments, and a box is a row group.",
                 "voice": "In the code, the books are four hundred thousand payments, and a box is a row group.",
                 "mark": ["boxes"],
                 "notes": [["top", "a box: one row group", "sand"]]},
                {"say": "He knows the labels only after packing, so he writes the sheet last: the footer.",
                 "mark": ["sheet"], "move": [[LS, "write", 0]],
                 "notes": [["top", "the footer: written last", "sand"]]},
                {"say": "After the footer come its length and `PAR1`. This footer was 2,315 bytes.",
                 "voice": "After the footer come its length and P A R one. This footer was two thousand three hundred "
                          "fifteen bytes.",
                 "mark": ["sheet"],
                 "notes": [["right", "footer: 2,315 bytes, then PAR1", "plain"]]},
                {"say": "A reader reads the sheet first, then only the boxes it needs. What is in a box?",
                 "mark": ["leo"], "move": [[LS, "req", 0], [LB, "req", 800]]},
            ],
        },
        {   # chapter 2, part 2: codes, runs and differences
            "part": 1,
            "title": "A code for each word: 99 bytes",
            "chips": ["Dictionary, runs, `DELTA_BINARY_PACKED`", "status: 1,254,547, then 25,577, then 99 bytes",
                      "Too many distinct values: back to plain"],
            "show": ["boxes", "leo", "nina", "sheet"],
            "links": {NB: "hide"},
            "set": {"boxes": {"labels": SORTED, "open": [0], "skip": []},
                    "sheet": {"rows": SORTED, "hot": None, "bad": False}},
            "beats": [
                {"say": "Each payment has a status word, such as AUTHORIZED. In full, the status chunk took 1,254,547 bytes.",
                 "voice": "Each payment has a status word, such as authorized. In full, the status chunk took one million "
                          "two hundred fifty-four thousand five hundred forty-seven bytes.",
                 "mark": ["boxes"],
                 "notes": [["top", "PLAIN status: 1,254,547 bytes", "danger"]]},
                {"say": "In the code, a dictionary keeps the four words once. Each row gets a 2-bit code: 25,577 bytes.",
                 "voice": "In the code, a dictionary keeps the four words once. Each row gets a two-bit code: twenty-five "
                          "thousand five hundred seventy-seven bytes.",
                 "mark": ["boxes"], "move": [[LB, "write", 0]],
                 "notes": [["top", "dictionary and 2-bit codes: 25,577 bytes", "plain"]]},
                {"say": "Sort by status, and the codes form four long runs: 99 bytes.",
                 "voice": "Sort by status, and the codes form four long runs: ninety-nine bytes.",
                 "mark": ["boxes"],
                 "notes": [["top", "sorted by status: 99 bytes", "mint"]]},
                {"say": "Ids that grow by 1 pack into 469 bytes as differences.",
                 "voice": "Ids that grow by one pack into four hundred sixty-nine bytes as differences.",
                 "mark": ["boxes"],
                 "notes": [["right", "DELTA_BINARY_PACKED ids: 469 bytes", "mint"]]},
                {"say": "Snappy or Zstd squeeze the rest. How does Leo skip a whole box?",
                 "voice": "Snappy or Z standard squeeze the rest. How does Leo skip a whole box?",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 3, part 3: min and max skip whole boxes, in sorted order only (the first fix fails, the turn)
            "part": 2,
            "title": "Packed in order, Leo opens 1 box of 4",
            "chips": ["`WHERE amount_cents > 240000`", "Sorted: 98,944 rows; random: 400,000",
                      "Min and max do not help unsorted rows"],
            "callout": ["insight", "Rule", "Sort each file by the column that you filter on most."],
            "show": ["boxes", "leo", "nina", "sheet"],
            "set": {"boxes": {"labels": SORTED, "open": [], "skip": []},
                    "sheet": {"rows": SORTED, "hot": None, "bad": False}},
            "links": {NB: "hide"},
            "beats": [
                {"say": "In the new flat, Leo wants amounts above 240,000. The sheet shows that only the last box can match.",
                 "voice": "In the new flat, Leo wants amounts above two hundred forty thousand. The sheet shows that only "
                          "the last box can match.",
                 "mark": ["sheet"], "set": {"sheet": {"hot": 3}}, "move": [[LS, "req", 0]],
                 "notes": [["top", "the last box: 188,241 to 250,099", "plain"]]},
                {"say": "Spark read 98,944 rows, one box of four, and 16,200 match.",
                 "voice": "Spark read ninety-eight thousand nine hundred forty-four rows, one box of four, and sixteen "
                          "thousand two hundred match.",
                 "mark": ["boxes"], "set": {"sheet": {"hot": 3}, "boxes": {"open": [3], "skip": [0, 1, 2]}},
                 "move": [[LB, "req", 0]],
                 "notes": [["top", "sorted: 98,944 rows read, 16,200 match", "mint"]]},
                {"say": "Nina packed in any order, so each label says A-Z. Leo opens all four.",
                 "voice": "Nina packed in any order, so each label says A to Z. Leo opens all four.",
                 "mark": ["nina"], "links": {NB: "solid"},
                 "set": {"boxes": {"labels": RANDOM, "open": [0, 1, 2, 3], "skip": []},
                         "sheet": {"rows": RANDOM, "hot": None}},
                 "move": [[NB, "write", 0], [NB, "write", 400]]},
                {"say": "Spark read 400,000 rows, and the filter then dropped 96% of them.",
                 "voice": "Spark read four hundred thousand rows, and the filter then dropped ninety-six percent of them.",
                 "mark": ["boxes"], "links": {NB: "solid"},
                 "set": {"boxes": {"labels": RANDOM, "open": [0, 1, 2, 3], "skip": []},
                         "sheet": {"rows": RANDOM, "hot": None}},
                 "notes": [["top", "random: 400,000 rows read, 16,200 match", "danger"]]},
                {"say": "In the code, a label is the min and max of a chunk. Can it still fail?",
                 "mark": ["sheet"]},
            ],
        },
        {   # chapter 4, part 4: pushed down, and still reads everything; back to the first scene
            "part": 3,
            "title": "Three of four filters still read it all",
            "chips": ["`PushedFilters` in the Spark plan", "31,502 rows; then 200,000, three times",
                      "INT96 times: no min and no max"],
            "show": ["boxes", "leo", "nina", "sheet"],
            "links": {NB: "hide"},
            "set": {"boxes": {"labels": WEEK, "open": [], "skip": []},
                    "sheet": {"rows": WEEK, "hot": None, "bad": False}},
            "beats": [
                {"say": "Leo packs a week of 200,000 payments by time. The raw time filter read 31,502 rows.",
                 "voice": "Leo packs a week of two hundred thousand payments by time. The raw time filter read thirty-one "
                          "thousand five hundred two rows.",
                 "mark": ["boxes"], "set": {"boxes": {"open": [3], "skip": [0, 1, 2]}, "sheet": {"hot": 3}},
                 "move": [[LS, "req", 0], [LB, "req", 700]],
                 "notes": [["top", "created_at >= ...: 31,502 of 200,000", "mint"]]},
                {"say": "A filter through `date_format` hides the time, so he opens each box.",
                 "voice": "A filter through date format hides the time, so he opens each box.",
                 "mark": ["boxes"], "set": {"boxes": {"open": [0, 1, 2, 3], "skip": []}, "sheet": {"hot": None}},
                 "notes": [["top", "date_format(...): 200,000 rows", "danger"]]},
                {"say": "A filter on one shop opens each box too: each holds shops 0 to 499.",
                 "voice": "A filter on one shop opens each box too: each holds shops zero to four hundred ninety-nine.",
                 "mark": ["boxes"], "set": {"boxes": {"open": [0, 1, 2, 3], "skip": []}, "sheet": {"hot": None}},
                 "notes": [["top", "merchant_id = 42: 200,000 rows", "danger"]]},
                {"say": "By default, Spark writes INT96 times with no range. All 200,000 rows again.",
                 "voice": "By default, Spark writes I N T ninety-six times with no range. All two hundred thousand rows "
                          "again.",
                 "mark": ["sheet"], "set": {"boxes": {"labels": NONE, "open": [0, 1, 2, 3], "skip": []},
                                            "sheet": {"rows": ["", "", "", ""], "hot": None}},
                 "notes": [["top", "INT96: min and max in 0 of 28 chunks", "danger"]]},
                {"say": "Next move, Leo packs in order. Do you count the rows that your scan read?",
                 "mark": ["leo"], "set": {"boxes": {"labels": SORTED, "open": [3], "skip": [0, 1, 2]},
                                          "sheet": {"rows": SORTED, "hot": 3}},
                 "move": [[LS, "req", 0], [LB, "req", 700]],
                 "notes": [["top", "count the rows that the scan handed on", "mint"]]},
            ],
        },
    ],
}
