"""The stage of lesson sql-08: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/sql-08): the phone of Miriam, the database, the list with its index, a program that copies the list, and Emma.
The places are those of sql-03, whose stage was checked: one thing in the middle and one on each side."""

MD, DL, DI, ED = "md", "dl", "di", "ed"
ALL = ["miriam", "list", "db", "emma", "index"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with a database in the middle. Miriam stands behind it on the left, and the list of payments lies behind it on the right. In front stands Emma on the left, and the index lies on the right.",
    "legend": [["a question", "req"], ["rows that are read", "back"], ["rows of the answer", "msg"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -150, 340, 332]},
    "slots": {"list": {"wide": [182, -142], "phone": [88, -114]}, "miriam": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "miriam": {"kind": "Person", "at": [-13, 0], "phone": [-7, 0], "name": "Miriam",
                   "opts": {"role": "customer", "shirt": "plum", "face": "right", "hold": "phone", "skin": "light", "hair": "#4A3A30", "scale": 1.25}},
        "list": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Payments", "opts": {"rows": 6, "fresh": False, "scale": 1.15}},
        "db": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Database", "tag": "over"},
        "emma": {"kind": "Person", "at": [0, -13], "phone": [0, -7], "name": "Emma",
                 "opts": {"role": "engineer", "shirt": "teal", "face": "right", "hold": "laptop", "skin": "light", "hair": "#2B2320", "scale": 1.25}},
        "index": {"kind": "Ledger", "at": [13, 0], "phone": [7, 0], "name": "Index", "opts": {"rows": 6, "fresh": False, "scale": 1.15}},
    },
    "links": {MD: ["miriam", "db", {"heads": "both"}], DL: ["db", "list", {"heads": "both"}], DI: ["db", "index", {"heads": "both"}], ED: ["emma", "db", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "A payment on no page", "show": ALL,
         "beats": [
             {"say": "Miriam opens her payments, page by page.", "mark": ["miriam"], "move": [[MD, "req", 0], [MD, "msg", 700, "back"]], "notes": [["miriam", "page 1, 2, 3", "sand"]]},
             {"say": "The payment to the doctor is in the table.", "mark": ["list"], "notes": [["list", "40, Doctor", "mint"]]},
             {"say": "But it is on no page, and no error comes.", "mark": ["miriam"], "notes": [["miriam", "no doctor", "danger"]]},
         ]},
        {"part": 1, "title": "A list that moves", "show": ALL,
         "beats": [
             {"say": "For page two, the database skips twenty rows from the top.", "mark": ["db"], "move": [[MD, "req", 0], [DL, "back", 500, "back"]], "notes": [["mid", "OFFSET 20", "sand"]]},
             {"say": "Between the two pages, one row leaves the list, and all others move up.", "mark": ["list"], "set": {"list": {"rows": 5}}, "notes": [["list", "one row less", "danger"]]},
             {"say": "So the doctor is one of the twenty skipped rows.", "mark": ["miriam"], "set": {"list": {"rows": 5}}, "notes": [["miriam", "doctor skipped", "danger"]]},
         ]},
        {"part": 2, "title": "Remember the last row", "show": ALL,
         "beats": [
             {"say": "Now the app remembers the last row that it showed.", "mark": ["miriam"], "notes": [["miriam", "8:00, number 41", "sand"]]},
             {"say": "It asks for the rows after this one. Nobody counts from the top.", "mark": ["db"], "move": [[MD, "req", 0]], "notes": [["mid", "after this row", "sand"]]},
             {"say": "One row leaves the list, and the doctor is still the next row.", "mark": ["list", "miriam"], "set": {"list": {"rows": 5}}, "move": [[MD, "msg", 300, "back"]], "notes": [["miriam", "40, Doctor", "mint"]]},
         ]},
        {"part": 3, "title": "What it costs to skip", "show": ALL,
         "beats": [
             {"say": "Emma opens page five thousand of the long list.", "mark": ["emma"], "move": [[ED, "req", 0]], "notes": [["left", "page 5,000", "sand"]]},
             {"say": "The database reads each row that it skips.", "mark": ["db", "list"], "move": [[DL, "back", 0, "back"], [DL, "back", 300, "back"], [DL, "back", 600, "back"]], "notes": [["list", "100,000 rows read", "danger"]]},
             {"say": "She gets twenty rows.", "mark": ["emma"], "move": [[ED, "msg", 0, "back"]], "notes": [["left", "20 rows", "plain"]]},
         ]},
        {"part": 4, "title": "One way down", "show": ALL,
         "beats": [
             {"say": "An index knows the order of the rows, but no row knows its number.", "mark": ["index"], "notes": [["right", "no row numbers", "sand"]]},
             {"say": "A cursor is a value. So the database goes down one time to this place.", "mark": ["db", "index"], "move": [[DI, "req", 0]], "notes": [["right", "one way down", "sand"]]},
             {"say": "Then it reads twenty rows, and each page is quick.", "mark": ["index"], "move": [[DI, "back", 0, "back"], [ED, "msg", 700, "back"]], "notes": [["right", "20 rows read", "mint"]]},
         ]},
        {"part": 5, "title": "Three rows for each shop", "show": ALL,
         "beats": [
             {"say": "Emma wants the three largest payments of each shop.", "mark": ["emma"], "move": [[ED, "req", 0]], "notes": [["left", "top 3 of each shop", "sand"]]},
             {"say": "With the word LATERAL, the database asks the index one time for each shop.", "voice": "With the word lateral, the database asks the index one time for each shop.", "mark": ["db", "index"], "move": [[DI, "req", 0], [DI, "req", 300], [DI, "req", 600]], "notes": [["mid", "LATERAL", "sand"]]},
             {"say": "Without the right index, each small question reads the whole table.", "mark": ["list"], "notes": [["list", "the whole table", "danger"]]},
         ]},
        {"part": 6, "title": "Count, or remember", "show": ALL,
         "callout": ["insight", "Rule", "Do not count the rows that you skip. Remember the last one."],
         "beats": [
             {"say": "To count is fine for a short list that stands still.", "mark": ["list"], "notes": [["list", "short, no change", "sand"]]},
             {"say": "For a list that changes, the app remembers the last row.", "mark": ["miriam"], "notes": [["miriam", "the last row", "mint"]]},
             {"say": "Miriam opens page two, and the doctor is the first row.", "mark": ["miriam"], "move": [[MD, "req", 0], [MD, "msg", 700, "back"]], "notes": [["miriam", "40, Doctor", "mint"]]},
         ]},
    ],
}
