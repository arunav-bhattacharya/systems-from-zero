"""The stage of lesson sql-03: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are the software of the film (videos/films/sql-03): Zoe, the shop database, its two tables, and the list that comes out.
The places are those of txn-07, whose stage was checked: one thing in the middle and one on each side."""

ZQ, DC, DP, DL = "zq", "dc", "dp", "dl"

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the shop database in the middle. Zoe stands behind it on the left, and the list that she gets lies behind it on the right. In front lie the two tables: customers on the left, and payments on the right.",
    "legend": [["a question", "req"], ["rows that are read", "back"], ["rows of the answer", "msg"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -150, 340, 332]},
    "slots": {"list": {"wide": [182, -142], "phone": [100, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "zoe": {"kind": "Person", "at": [-13, 0], "phone": [-7, 0], "name": "Zoe",
                "opts": {"role": "engineer", "shirt": "green", "face": "right", "hold": "laptop", "skin": "deep", "hair": "#1F1B1A", "scale": 1.25}},
        "list": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "The list", "opts": {"rows": 0, "fresh": False, "scale": 1.15}},
        "db": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Shop database", "tag": "over"},
        "cu": {"kind": "Ledger", "at": [0, -13], "phone": [0, -7], "name": "customers", "opts": {"rows": 4, "fresh": False, "scale": 1.15}},
        "pa": {"kind": "Ledger", "at": [13, 0], "phone": [7, 0], "name": "payments", "opts": {"rows": 6, "fresh": False, "scale": 1.15}},
    },
    "links": {ZQ: ["zoe", "db", {"heads": "end"}], DC: ["db", "cu", {"heads": "both"}], DP: ["db", "pa", {"heads": "both"}], DL: ["db", "list", {"heads": "end"}]},
    "steps": [
        {"part": 0, "title": "A list with zero names", "show": ["zoe", "list", "db", "cu", "pa"],
         "callout": ["warn", "Rule", "Zero rows can be a fault, and not good news."],
         "beats": [
             {"say": "Zoe asks the shop database: who has not paid since April?", "mark": ["zoe"], "move": [[ZQ, "req", 200]], "notes": [["mid", "who did not pay?", "sand"]]},
             {"say": "The database reads four customers and six payments.", "mark": ["cu", "pa"], "move": [[DC, "back", 0, "back"], [DP, "back", 300, "back"]],
              "notes": [["left", "4 rows", "plain"], ["right", "6 rows, 1 with ∅", "plain"]]},
             {"say": "The list comes back with zero names, but Ben and Lena belong on it.", "mark": ["list"], "notes": [["list", "0 names", "danger"]]},
         ]},
        {"part": 1, "title": "A join gives pairs", "show": ["zoe", "list", "db", "cu", "pa"],
         "beats": [
             {"say": "For a join, the database holds each customer beside each payment.", "mark": ["cu", "pa"], "move": [[DC, "back", 0, "back"], [DP, "back", 300, "back"]], "notes": [["mid", "4 x 6 = 24 pairs", "sand"]]},
             {"say": "It keeps a pair only if the two customer numbers are the same.", "mark": ["db"], "notes": [["mid", "same number: 5 pairs", "mint"]]},
             {"say": "Each pair is one row of the answer, so Farid comes three times.", "mark": ["list"], "set": {"list": {"rows": 5}}, "move": [[DL, "msg", 0]], "notes": [["list", "5 rows, 3 x Farid", "plain"]]},
         ]},
        {"part": 2, "title": "Keep the row with no partner", "show": ["zoe", "list", "db", "cu", "pa"],
         "beats": [
             {"say": "Lena has no payment, so a join leaves her out.", "mark": ["cu"], "set": {"list": {"rows": 5}}, "notes": [["left", "Lena: no partner", "danger"]]},
             {"say": "A left join keeps each customer, and Lena gets an empty place.", "mark": ["list"], "set": {"list": {"rows": 6}}, "move": [[DL, "msg", 0]], "notes": [["list", "6 rows, Lena: ∅", "mint"]]},
             {"say": "With the April condition in `WHERE`, Ben and Lena go away again.", "voice": "With the April condition in where, Ben and Lena go away again.", "mark": ["list"], "set": {"list": {"rows": 4}}, "notes": [["list", "4 rows", "danger"]]},
             {"say": "In `ON`, the condition is a part of the join, and both stay.", "voice": "Behind the word on, the condition is a part of the join, and both stay.", "mark": ["list"], "set": {"list": {"rows": 6}}, "notes": [["list", "6 rows", "mint"]]},
         ]},
        {"part": 3, "title": "Is there a partner?", "show": ["zoe", "list", "db", "cu", "pa"],
         "beats": [
             {"say": "Zoe needs only a yes or a no for each customer.", "mark": ["zoe"], "move": [[ZQ, "req", 0]], "notes": [["mid", "is there a payment?", "sand"]]},
             {"say": "For Farid, the database stops at the first payment that fits.", "mark": ["pa"], "move": [[DP, "back", 0, "back"]], "notes": [["right", "Farid: found one", "plain"]]},
             {"say": "For Ben and Lena it finds none, and `NOT EXISTS` keeps these two names.", "voice": "For Ben and Lena it finds none, and not exists keeps these two names.", "mark": ["list"], "set": {"list": {"rows": 2}}, "move": [[DL, "msg", 0]], "notes": [["list", "Ben, Lena", "mint"]]},
         ]},
        {"part": 4, "title": "One empty value in the list", "show": ["zoe", "list", "db", "cu", "pa"],
         "beats": [
             {"say": "Somebody paid with no account, so payment six has an empty customer number.", "mark": ["pa"], "notes": [["right", "1, 3, 3, 3, ∅", "danger"]]},
             {"say": "`NOT IN` compares Lena with each value: not one, not three, and then unknown.", "voice": "Not in compares Lena with each value: not one, not three, and then unknown.", "mark": ["db"], "notes": [["mid", "4 <> ∅ : unknown", "danger"]]},
             {"say": "So no customer is kept, and the list is empty.", "mark": ["list"], "set": {"list": {"rows": 0}}, "notes": [["list", "0 names", "danger"]]},
             {"say": "`NOT EXISTS` only looks for a payment that fits, so the empty number does no harm.", "voice": "Not exists only looks for a payment that fits, so the empty number does no harm.", "mark": ["list"], "set": {"list": {"rows": 2}}, "move": [[DL, "msg", 0]], "notes": [["mid", "no payment fits 4", "plain"], ["list", "Ben, Lena", "mint"]]},
         ]},
        {"part": 5, "title": "What the database does", "show": ["zoe", "list", "db", "cu", "pa"],
         "beats": [
             {"say": "PostgreSQL has a faster way than to try each pair.", "mark": ["db"], "notes": [["mid", "Hash Anti Join", "sand"]]},
             {"say": "It reads the payments one time, and puts them into places in memory.", "mark": ["pa"], "move": [[DP, "back", 0, "back"]], "notes": [["right", "read one time", "plain"]]},
             {"say": "Then each customer looks into one place, and a name with nothing there stays.", "mark": ["cu"], "set": {"list": {"rows": 2}}, "move": [[DC, "back", 0, "back"], [DL, "msg", 600]], "notes": [["left", "one look each", "plain"], ["list", "Ben, Lena", "mint"]]},
         ]},
        {"part": 6, "title": "When to use which", "show": ["zoe", "list", "db", "cu", "pa"],
         "callout": ["insight", "Rule", "Ask first what one row of your answer is."],
         "beats": [
             {"say": "One row is a payment with a name: take a join.", "mark": ["pa"], "set": {"list": {"rows": 5}}, "notes": [["list", "JOIN: 5 rows", "plain"]]},
             {"say": "One row is a customer, with or without payments: take a left join.", "mark": ["cu"], "set": {"list": {"rows": 6}}, "notes": [["list", "LEFT JOIN: 6 rows", "plain"]]},
             {"say": "One row is a customer with no payment: take `NOT EXISTS`, and the letter goes out.", "voice": "One row is a customer with no payment: take not exists, and the letter goes out.", "mark": ["list"], "set": {"list": {"rows": 2}}, "notes": [["list", "Ben, Lena", "mint"]]},
         ]},
    ],
}
