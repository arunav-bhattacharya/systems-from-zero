"""The stage of lesson store-07: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/store-07): the owner of shop 1000 with the app, the table of payments, the database, the index and Grace.
The places are those of store-04, whose stage was checked: one thing in the middle and one on each side."""

MD, DL, DI, GD = "md", "dl", "di", "gd"
ALL = ["shop", "table", "db", "grace", "index"]
SCAN = [[DL, "back", 0, "back"], [DL, "back", 300, "back"], [DL, "back", 600, "back"]]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with a database in the middle. The owner of shop 1000 stands behind it on the left, and the table of payments lies behind it on the right. In front stands Grace on the left, and the index lies on the right.",
    "legend": [["a question", "req"], ["pages that are read", "back"], ["the answer", "msg"], ["a new row", "write"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -150, 340, 332]},
    "slots": {"table": {"wide": [182, -142], "phone": [88, -114]}, "shop": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "shop": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Shop 1000",
                 "opts": {"role": "customer", "shirt": "plum", "face": "right", "hold": "phone", "skin": "light", "hair": "#4A3A30", "scale": 1.25}},
        "table": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Payments", "opts": {"rows": 6, "fresh": False, "scale": 1.15}},
        "db": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Database", "tag": "over"},
        "grace": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Grace",
                  "opts": {"role": "engineer", "shirt": "teal", "face": "right", "hold": "laptop", "skin": "light", "hair": "#2B2320", "scale": 1.25}},
        "index": {"kind": "Ledger", "at": [13, 0], "phone": [7, 0], "name": "Index", "opts": {"rows": 6, "fresh": False, "scale": 1.15}},
    },
    "links": {MD: ["shop", "db", {"heads": "both"}], DL: ["db", "table", {"heads": "both"}], DI: ["db", "index", {"heads": "both"}], GD: ["grace", "db", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "The index is there", "show": ALL,
         "beats": [
             {"say": "A shop asks for its payments of December.", "mark": ["shop"], "move": [[MD, "req", 0]], "notes": [["shop", "my December?", "sand"]]},
             {"say": "The index has the shop in it, but it is sorted by the customer first.", "mark": ["index"], "notes": [["right", "customer, shop, date", "sand"]]},
             {"say": "So the payments of this shop lie in four hundred places.", "mark": ["index", "shop"], "notes": [["right", "400 places", "danger"]]},
         ]},
        {"part": 1, "title": "Read a plan from the bottom", "show": ALL,
         "beats": [
             {"say": "Grace asks the database for the plan of a small question.", "mark": ["grace"], "move": [[GD, "req", 0]], "notes": [["left", "EXPLAIN ANALYZE", "sand"]]},
             {"say": "In this plan, the lowest step runs first. It goes down the index for one customer.", "mark": ["db", "index"], "move": [[DI, "back", 0, "back"]], "notes": [["right", "4 pages", "sand"]]},
             {"say": "It finds fourteen rows in the table, and the step above sorts them.", "mark": ["table"], "move": [[DL, "back", 0, "back"], [GD, "msg", 800, "back"]], "notes": [["table", "14 pages", "mint"]]},
         ]},
        {"part": 2, "title": "Four numbers show the fault", "show": ALL,
         "beats": [
             {"say": "Now Grace asks for the plan of the statement. The lowest step is a scan.", "mark": ["grace", "table"], "move": [[GD, "req", 0], *[[a, b, c + 600, d] for a, b, c, d in SCAN]], "notes": [["table", "Seq Scan", "danger"]]},
             {"say": "It reads ten million rows, and it throws nearly all of them away.", "mark": ["table"], "move": SCAN, "notes": [["table", "9,999,600 removed", "danger"]]},
             {"say": "The index stands beside it, and nobody asks it.", "mark": ["index"], "notes": [["right", "not in the plan", "danger"]]},
         ]},
        {"part": 3, "title": "Equal first, then the range", "show": ALL,
         "beats": [
             {"say": "First try: the date in front. All shops are mixed in December.", "mark": ["index"], "move": [[GD, "write", 0], [DI, "write", 500]], "notes": [["right", "3,652 pages", "danger"]]},
             {"say": "Second try: the shop in front, and then the date.", "mark": ["grace", "index"], "move": [[GD, "write", 0], [DI, "write", 500]], "notes": [["right", "shop, then date", "sand"]]},
             {"say": "Now December of this shop is one place in the index.", "mark": ["index", "shop"], "move": [[DI, "back", 0, "back"]], "notes": [["right", "5 pages", "mint"]]},
         ]},
        {"part": 4, "title": "Richer and smaller", "show": ALL,
         "beats": [
             {"say": "The amount is only in the table. So the database goes there for each payment.", "mark": ["db", "table"], "move": SCAN, "notes": [["table", "395 pages", "danger"]]},
             {"say": "Grace puts the amount into the index too. Now the table can rest.", "mark": ["index"], "move": [[DI, "back", 0, "back"], [MD, "msg", 700, "back"]], "notes": [["right", "7 pages", "mint"]]},
             {"say": "For the open payments, she makes an index with only these rows.", "mark": ["grace", "index"], "move": [[GD, "write", 0], [DI, "write", 500]], "notes": [["right", "2 MB, not 301", "mint"]]},
         ]},
        {"part": 5, "title": "Why an index is ignored", "show": ALL,
         "beats": [
             {"say": "A question with small letters does not fit an index with the typed emails.", "mark": ["index"], "move": [[DI, "req", 0]], "notes": [["right", "lower(email)?", "danger"]]},
             {"say": "A question for the last digits does not fit an order that begins with the first.", "mark": ["index"], "move": [[DI, "req", 0]], "notes": [["right", "ends with 4242?", "danger"]]},
             {"say": "And for half of the table, the database is right to scan.", "mark": ["table"], "move": SCAN, "notes": [["table", "2.5 s, not 74 s", "mint"]]},
         ]},
        {"part": 6, "title": "The price, and the index that nobody uses", "show": ALL,
         "callout": ["insight", "Rule", "Equal columns first, then the range. Then read the plan, and count the pages."],
         "beats": [
             {"say": "Each new payment goes into the table, and also into each of ten indexes.", "mark": ["db"], "move": [[DL, "write", 0], [DI, "write", 400]], "notes": [["mid", "1 million rows: 19 s", "danger"]]},
             {"say": "So Grace looks at the counters, and she removes an index that nobody uses.", "mark": ["grace"], "move": [[GD, "req", 0]], "notes": [["left", "0 uses", "sand"]]},
             {"say": "The shop has its statement at once.", "mark": ["shop"], "move": [[MD, "req", 0], [MD, "msg", 700, "back"]], "notes": [["shop", "400 payments", "mint"]]},
         ]},
    ],
}
