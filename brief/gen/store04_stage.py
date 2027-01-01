"""The stage of lesson store-04: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/store-04): Henry with his app, the table of payments, the database, the index and Emma.
The places are those of sql-08, whose stage was checked: one thing in the middle and one on each side."""

MD, DL, DI, ED = "md", "dl", "di", "ed"
ALL = ["henry", "table", "db", "emma", "index"]
FIRST = ["henry", "table", "db", "emma"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with a database in the middle. Henry stands behind it on the left, and the table of payments lies behind it on the right. In front stands Emma on the left, and the index lies on the right.",
    "legend": [["a question", "req"], ["pages that are read", "back"], ["the answer", "msg"], ["a new row", "write"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -150, 340, 332]},
    "slots": {"table": {"wide": [182, -142], "phone": [88, -114]}, "henry": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "henry": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Henry",
                  "opts": {"role": "customer", "shirt": "plum", "face": "right", "hold": "phone", "skin": "light", "hair": "#B9B4AC", "scale": 1.25}},
        "table": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Payments", "opts": {"rows": 6, "fresh": False, "scale": 1.15}},
        "db": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Database", "tag": "over"},
        "emma": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Emma",
                 "opts": {"role": "engineer", "shirt": "teal", "face": "right", "hold": "laptop", "skin": "light", "hair": "#2B2320", "scale": 1.25}},
        "index": {"kind": "Ledger", "at": [13, 0], "phone": [7, 0], "name": "Index", "opts": {"rows": 6, "fresh": False, "scale": 1.15}},
    },
    "links": {MD: ["henry", "db", {"heads": "both"}], DL: ["db", "table", {"heads": "both"}], DI: ["db", "index", {"heads": "both"}], ED: ["emma", "db", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Ten million rows for one", "show": FIRST,
         "beats": [
             {"say": "Henry searches for one old payment by its number.", "mark": ["henry"], "move": [[MD, "req", 0]], "notes": [["henry", "4242424", "sand"]]},
             {"say": "The database does not know where the row is. So it reads the whole table.", "mark": ["table"], "move": [[DL, "back", 0, "back"], [DL, "back", 300, "back"], [DL, "back", 600, "back"]], "notes": [["table", "10,000,000 rows", "danger"]]},
             {"say": "The answer is right, but each search takes three seconds.", "mark": ["henry"], "move": [[MD, "msg", 0, "back"]], "notes": [["henry", "3 seconds", "danger"]]},
         ]},
        {"part": 1, "title": "Cut in half", "show": ALL,
         "beats": [
             {"say": "Emma wants a second list beside the table, with all numbers in order.", "mark": ["index", "emma"], "notes": [["right", "a sorted list", "sand"]]},
             {"say": "Look in the middle, and half of the list is out. Then do it again.", "mark": ["index"], "move": [[DI, "req", 0]], "notes": [["right", "half is out", "sand"]]},
             {"say": "Ten million numbers need up to twenty-four looks, on about fifteen pages.", "mark": ["db", "index"], "move": [[DI, "back", 0, "back"], [DI, "back", 300, "back"], [DI, "back", 600, "back"]], "notes": [["right", "about 15 pages", "danger"]]},
         ]},
        {"part": 2, "title": "A page full of signs", "show": ALL,
         "beats": [
             {"say": "Now Emma makes an index, a tree of pages.", "mark": ["emma"], "move": [[ED, "req", 0], [DI, "write", 700]], "notes": [["left", "CREATE INDEX", "sand"]]},
             {"say": "The upper pages hold only signs. Each sign says which page comes next.", "mark": ["index"], "notes": [["right", "1 root, 97 pages", "sand"]]},
             {"say": "The leaves at the bottom hold each number with the address of its row.", "mark": ["index"], "notes": [["right", "27,323 leaves", "mint"]]},
         ]},
        {"part": 3, "title": "Four pages to one row", "show": ALL,
         "beats": [
             {"say": "Henry searches again. The database reads three pages of the index.", "mark": ["db", "index"], "move": [[MD, "req", 0], [DI, "back", 600, "back"], [DI, "back", 900, "back"], [DI, "back", 1200, "back"]], "notes": [["right", "3 pages", "sand"]]},
             {"say": "The leaf has the address, so it reads only one page of the table.", "mark": ["table"], "move": [[DL, "back", 0, "back"]], "notes": [["table", "1 page", "mint"]]},
             {"say": "For many numbers in a row, it walks from leaf to leaf.", "mark": ["index"], "notes": [["right", "leaf to leaf", "sand"]]},
         ]},
        {"part": 4, "title": "A full page splits", "show": ALL,
         "beats": [
             {"say": "A new payment comes. Its number must go into the leaf where it belongs.", "mark": ["db"], "move": [[DL, "write", 0], [DI, "write", 400]], "notes": [["mid", "a new row", "sand"]]},
             {"say": "If the leaf is full, the database cuts it in two and writes one more sign above.", "mark": ["index"], "notes": [["right", "two leaves", "sand"]]},
             {"say": "If the root is full, a new root comes on top. So all leaves stay equally far away.", "mark": ["index"], "notes": [["right", "a new root", "mint"]]},
         ]},
        {"part": 5, "title": "Two columns, one order", "show": ALL,
         "beats": [
             {"say": "This index is sorted by the shop first, and then by the day.", "mark": ["index"], "notes": [["right", "shop, then day", "sand"]]},
             {"say": "All payments of Henry stand side by side.", "mark": ["henry", "index"], "move": [[MD, "req", 0], [DI, "back", 600, "back"]], "notes": [["henry", "13 looks", "mint"]]},
             {"say": "But one day for all shops lies in many places.", "mark": ["db", "index"], "move": [[DI, "back", 0, "back"], [DI, "back", 300, "back"], [DI, "back", 600, "back"]], "notes": [["right", "7,537 looks", "danger"]]},
         ]},
        {"part": 6, "title": "The price, and when a scan is right", "show": ALL,
         "callout": ["insight", "Rule", "An index is for a few rows out of many, and each insert pays for it."],
         "beats": [
             {"say": "Each new row goes into the table, and also into each index.", "mark": ["db"], "move": [[DL, "write", 0], [DI, "write", 400]], "notes": [["mid", "two writes", "danger"]]},
             {"say": "For a small table, a scan is good enough. For most of the rows, it is right.", "mark": ["table"], "move": [[DL, "back", 0, "back"]], "notes": [["table", "a scan", "sand"]]},
             {"say": "But for one payment out of ten million, Henry has his answer at once.", "mark": ["henry"], "move": [[MD, "req", 0], [MD, "msg", 700, "back"]], "notes": [["henry", "4 pages", "mint"]]},
         ]},
    ],
}
