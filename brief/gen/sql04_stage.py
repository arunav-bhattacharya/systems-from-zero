"""The stage of lesson sql-04: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the books of your card company. A shoebox holds the receipts of March, one for each payment, and each
   shop wants its own total.
2. The people: Anna, who sorts the receipts into one tray for each shop and writes the total on the label (the
   database), and the fraud team and the report, who ask the questions.
3. The stake: one day the tray of Harbor Hotel shows 48000 too much, and nobody sees an error.
4. The search: one tray from near: which receipts went into it, and how many times?
5. The first fix that fails: filter with WHERE. Before the sort it cannot count, and it drops the shops with no
   failure; coalesce labels a real NULL group as a subtotal.
6. The turn: filter after the fold (HAVING), count inside the tray (FILTER), label with GROUPING, and fold the
   refunds to one line per payment before the join.
7. The return: next month each tray holds each receipt one time. In your code: which sum runs after a join to a
   child table?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson and of its
video, a shoebox of receipts sorted into one tray for each shop with the total on its label. The join of part 5
puts a photocopy of a receipt into the tray. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The shoebox, Anna and the tray of all shops are on
the centre line. The trays of shops 4 and 5 are a mirror pair at the back, with links to Anna along v = 0 and
u = 0. The trays of shops 1 and 7 are a mirror pair in front, with links to Anna along u = 0 and v = 0.
"""

A4, A5, A1, A7 = "a4", "a5", "a1", "a7"     # Anna and the trays of shops 4, 5, 1 and 7

EMPTY = {"receipts": 0, "total": "", "copy": False, "bad": False}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric desk of receipts. A shoebox of receipts stands at the back, and Anna stands behind a counter "
           "in the middle. Four wooden trays sit around her, one for each shop, each with a total on its label. A "
           "tray for all shops sits at the front.",
    "legend": [["a receipt that Anna files", "write"], ["a tray that Anna reads", "back"]],
    "view": {"wide": [-350, -232, 700, 470], "phone": [-170, -190, 340, 500]},
    "slots": {
        "top": {"wide": [0, -210], "phone": [0, 267]},
        "left": {"wide": [-215, -140], "phone": [0, 205]},
        "right": {"wide": [215, -140], "phone": [0, 236]},
    },
    "things": {
        "box": {"kind": "Shoebox", "at": [-10, 10], "phone": [-9, 9], "name": "Shoebox", "tag": "over",
                "opts": {"fill": 3}},
        "anna": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Anna",
                 "opts": {"sign": "receipts", "skin": "light", "hair": "#a0703c", "shirt": "blue"}},
        "e4": {"kind": "LabelTray", "at": [-14, 0], "phone": [-8, 0], "name": "Shop 4, Volt", "tag": "over",
               "opts": EMPTY},
        "e5": {"kind": "LabelTray", "at": [0, 14], "phone": [0, 8], "name": "Shop 5, hotel", "tag": "over",
               "opts": EMPTY},
        "e1": {"kind": "LabelTray", "at": [0, -10], "phone": [0, -8], "name": "Shop 1", "opts": EMPTY},
        "e7": {"kind": "LabelTray", "at": [10, 0], "phone": [8, 0], "name": "Shop 7", "opts": EMPTY},
        "all": {"kind": "LabelTray", "at": [9, -9], "phone": [7, -7], "name": "All shops",
                "opts": {"receipts": 3, "total": ""}},
    },
    "links": {
        A4: ["anna", "e4", {"heads": "end"}],
        A5: ["anna", "e5", {"heads": "end"}],
        A1: ["anna", "e1", {"heads": "end"}],
        A7: ["anna", "e7", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: GROUP BY sorts rows into groups and folds each group
            "part": 0,
            "title": "Ten March receipts become four trays, one for each shop",
            "chips": ["`GROUP BY merchant_id`", "8 rows become 4 lines of count and sum",
                      "A shop with no rows gets no line"],
            "show": ["box", "anna", "e4", "e5", "e1", "e7"],
            "beats": [
                {"say": "A shoebox holds the 10 receipts of March, one for each payment of your card company.",
                 "voice": "A shoebox holds the ten receipts of March, one for each payment of your card company.",
                 "mark": ["box"],
                 "notes": [["top", "10 payments in March", "sand"]]},
                {"say": "Anna drops the failed and the pending receipts first, payments 15 and 20. That leaves 8.",
                 "voice": "Anna drops the failed and the pending receipts first, payments fifteen and twenty. That leaves "
                          "eight.",
                 "mark": ["anna"], "set": {"box": {"fill": 2}},
                 "notes": [["top", "WHERE status = 'succeeded': 8 rows", "plain"]]},
                {"say": "She sorts the rest into one tray for each shop, and writes the total on the label.",
                 "mark": ["anna"],
                 "set": {"box": {"fill": 0},
                         "e4": {"receipts": 3, "total": "56997"},
                         "e5": {"receipts": 3, "total": "147500"},
                         "e1": {"receipts": 1, "total": "5310"},
                         "e7": {"receipts": 1, "total": "1325"}},
                 "move": [[A4, "write", 0], [A5, "write", 250], [A1, "write", 500], [A7, "write", 750]]},
                {"say": "Shop 5 gets 3 receipts and 147500: one group of `GROUP BY`.",
                 "voice": "Shop five gets three receipts and one hundred forty-seven thousand five hundred: one group of "
                          "group by.",
                 "mark": ["e5"],
                 "notes": [["right", "merchant 5: 3 rows, sum 147500", "mint"]]},
                {"say": "Shops 6 and 8 sold nothing, so they get no tray. One day, the hotel tray shows too much.",
                 "voice": "Shops six and eight sold nothing, so they get no tray. One day, the hotel tray shows "
                          "too much.",
                 "mark": ["e5"],
                 "notes": [["top", "no rows, no group: merchants 6 and 8", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: WHERE before the fold, HAVING after it
            "part": 1,
            "title": "WHERE cannot count yet, so HAVING keeps the busy shops",
            "chips": ["`HAVING count(*) > 5`", "Merchants 1, 4 and 5 pass", "`WHERE count(*) > 5` is an error"],
            "show": ["box", "anna", "e4", "e5", "e1", "e7"],
            "set": {"box": {"fill": 3}, "e4": {"receipts": 3, "total": ""},
                    "e5": {"receipts": 3, "total": ""}, "e1": {"receipts": 3, "total": ""},
                    "e7": {"receipts": 1, "total": ""}},
            "beats": [
                {"say": "The fraud team wants the shops with more than five receipts. Anna tries to filter before she sorts.",
                 "mark": ["box"],
                 "notes": [["top", "succeeded payments, all months", "plain"]]},
                {"say": "That fails: aggregate functions are not allowed in WHERE. No tray exists yet, so no count "
                        "exists.",
                 "mark": ["anna"],
                 "notes": [["top", "aggregate functions are not allowed in WHERE", "danger"]]},
                {"say": "So she sorts first, counts, and then sets trays aside. That later filter is the `HAVING` clause.",
                 "voice": "So she sorts first, counts, and then sets trays aside. That later filter is the having clause.",
                 "mark": ["e7"], "dim": ["e7"], "set": {"box": {"fill": 0}},
                 "move": [[A7, "back", 0, "back"]],
                 "notes": [["top", "HAVING count(*) > 5", "mint"]]},
                {"say": "Shops 1, 4 and 5 pass, with 7, 7 and 6 receipts.",
                 "voice": "Shops one, four and five pass, with seven, seven and six receipts.",
                 "mark": ["e4", "e5"], "dim": ["e7"],
                 "notes": [["left", "merchant 4: 7", "mint"], ["right", "merchant 5: 6", "mint"]]},
                {"say": "Then the team wants the failures next to the successes, on one line for each shop.",
                 "mark": ["anna"], "dim": ["e7"]},
            ],
        },
        {   # chapter 3, part 3: FILTER keeps the group and counts only the rows it names
            "part": 2,
            "title": "WHERE drops shops with no failure, and FILTER keeps them at 0",
            "chips": ["`count(*) FILTER (WHERE ...)`", "6 lines, and merchant 1 shows 0 failed",
                      "`WHERE` drops each group with no match"],
            "show": ["box", "anna", "e4", "e5", "e1", "e7"],
            "set": {"box": {"fill": 0}, "e4": {"receipts": 3, "total": ""},
                    "e5": {"receipts": 3, "total": ""}, "e1": {"receipts": 3, "total": ""},
                    "e7": {"receipts": 1, "total": ""}},
            "beats": [
                {"say": "Anna keeps only the failed receipts, then sorts. Shops 1 and 5 have no failure, so their "
                        "trays vanish.",
                 "voice": "Anna keeps only the failed receipts, then sorts. Shops one and five have no failure, so their "
                          "trays vanish.",
                 "mark": ["e4", "e7"], "dim": ["e1", "e5"],
                 "notes": [["top", "WHERE status = 'failed': 3 lines", "danger"]]},
                {"say": "With `FILTER`, each tray stays, and each count reads only the receipts that it names.",
                 "voice": "With filter, each tray stays, and each count reads only the receipts that it names.",
                 "mark": ["anna"],
                 "notes": [["top", "FILTER (WHERE status = 'failed'): 6 lines", "mint"]]},
                {"say": "Shop 1 now shows 0 failed, next to its good receipts.",
                 "voice": "Shop one now shows zero failed, next to its good receipts.",
                 "mark": ["e1"], "set": {"e1": {"total": "0"}},
                 "notes": [["left", "merchant 1: 0 failed", "mint"]]},
                {"say": "Shop 4 failed 1 of 8. Integer math gives 12, and `100.0 *` gives 12.5.",
                 "voice": "Shop four failed one of eight. Integer math gives twelve, and a decimal gives twelve point five.",
                 "mark": ["e4"], "set": {"e4": {"total": "12.5"}},
                 "notes": [["left", "merchant 4: 12, then 12.5", "plain"]]},
                {"say": "In the code, `FILTER` turns rows into columns. Next, the report wants subtotals by country.",
                 "voice": "In the code, filter turns rows into columns. Next, the report wants subtotals by country.",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 4, part 4: ROLLUP, and GROUPING against coalesce
            "part": 3,
            "title": "Two lines say all, and only GROUPING tells them apart",
            "chips": ["`ROLLUP (...)` with `GROUPING()`", "11 lines, and a grand total of 720455",
                      "`coalesce` labels a real NULL as a total"],
            "show": ["box", "anna", "e4", "e5", "e1", "e7", "all"],
            "set": {"box": {"fill": 0}, "e4": {"receipts": 3, "total": ""},
                    "e5": {"receipts": 3, "total": ""}, "e1": {"receipts": 3, "total": ""},
                    "e7": {"receipts": 1, "total": ""}, "all": {"total": ""}},
            "beats": [
                {"say": "The report wants subtotals by country and a grand total, so Anna stacks the trays in bigger groups.",
                 "mark": ["all"],
                 "notes": [["top", "GROUP BY ROLLUP (country_code, name)", "plain"]]},
                {"say": "In the code, that is `ROLLUP`: 11 lines, and the grand total is 720455.",
                 "voice": "In the code, that is roll up: eleven lines, with a grand total of about seven hundred twenty "
                          "thousand.",
                 "mark": ["all"], "set": {"all": {"total": "720455"}},
                 "notes": [["top", "11 lines: 6 shops, 4 countries, 1 total", "mint"]]},
                {"say": "A subtotal has NULL where it covers many shops. So does a payment with no channel.",
                 "voice": "A subtotal has null where it covers many shops. So does a payment with no channel.",
                 "mark": ["all"],
                 "notes": [["top", "a rolled-up key and a real key: both NULL", "plain"]]},
                {"say": "With `coalesce`, both lines say all: 1 payment of 5000, and 13 payments of 264664.",
                 "voice": "With coalesce, both lines say all: one payment of five thousand, and thirteen payments of "
                          "about two hundred sixty-five thousand.",
                 "mark": ["all"], "set": {"all": {"total": "all", "bad": True}},
                 "notes": [["left", "all: 1 payment, 5000", "danger"], ["right", "all: 13 payments, 264664", "danger"]]},
                {"say": "`GROUPING()` labels only the real subtotal. Then the refunds join the hotel tray.",
                 "voice": "Grouping labels only the real subtotal. Then the refunds join the hotel tray.",
                 "mark": ["e5"], "set": {"all": {"total": "all", "bad": False}},
                 "notes": [["top", "GROUPING(channel) = 1: the real subtotal", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: the join copies a payment; back to the first scene
            "part": 4,
            "title": "Two refunds copy payment 5, so the hotel total grows by 48000",
            "chips": ["`JOIN refunds`, then `sum`", "Harbor Hotel: 383500, not 335500", "A double count, with no error"],
            "callout": ["insight", "Rule", "Fold the child rows to one row for each parent, then join."],
            "show": ["box", "anna", "e4", "e5", "e1", "e7"],
            "set": {"box": {"fill": 0}, "e4": {"receipts": 3, "total": ""},
                    "e5": {"receipts": 3, "total": "335500"},
                    "e1": {"receipts": 3, "total": ""},
                    "e7": {"receipts": 1, "total": ""}},
            "beats": [
                {"say": "Anna joins the refunds to the hotel receipts. Payment 5 has two refunds, so the join copies it.",
                 "voice": "Anna joins the refunds to the hotel receipts. Payment five has two refunds, so the join "
                          "copies it.",
                 "mark": ["e5"], "move": [[A5, "write", 0]],
                 "notes": [["right", "payment 5: refunds of 12000 and 6000", "plain"]]},
                {"say": "The hotel tray gets a photocopy of payment 5, 48000. Its total grows by 48000, with no error.",
                 "voice": "The hotel tray gets a photocopy of payment five, forty-eight thousand. Its total grows by "
                          "forty-eight thousand, with no error.",
                 "mark": ["e5"], "set": {"e5": {"copy": True, "total": "383500", "bad": True}},
                 "notes": [["right", "Harbor Hotel: 7 rows, 383500", "danger"]]},
                {"say": "A person sees the copy. `GROUP BY` adds it.",
                 "voice": "A person sees the copy. Group by adds it.",
                 "mark": ["e5"]},
                {"say": "So Anna folds the refunds to one line per payment, then joins. The total is 335500 again.",
                 "voice": "So Anna folds the refunds to one line per payment, then joins. The total is three hundred "
                          "thirty-five thousand five hundred again.",
                 "mark": ["e5"], "set": {"e5": {"copy": False, "total": "335500", "bad": False}},
                 "notes": [["right", "fold first: 6 payments, 335500", "mint"]]},
                {"say": "Next month, each receipt is in its tray one time. Which sum in your code runs after a join?",
                 "mark": ["anna"], "set": {"box": {"fill": 3}},
                 "notes": [["top", "which sum in your code follows a join?", "mint"]]},
            ],
        },
    ],
}
