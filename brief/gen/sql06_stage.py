"""The stage of lesson sql-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: Farid's bank app and the support desk of your payment company. Farid sees 189.99 at Volt Electronics
   two times, two minutes apart.
2. The people: Farid, the customer, and Mia in support.
3. The stake: Farid paid two times, and support must find each case like his without false alarms.
4. The search: one statement, from near: each line keeps its row, and the bank adds a column that reads other lines.
5. The first fix that fails: the summary page of GROUP BY folds the lines, and the payment id is gone. Later, a
   partition without the card pairs Chloe's purchase with Farid's charge, and a window in WHERE is an error.
6. The turn: a window keeps each line; the partition says what "the same charge" means; the filter goes one level up,
   and only payment 18 is left.
7. The return: Farid's statement shows 12002 after the double charge and 31001 after the refund, and support finds
   his case. In your code: which columns mean "the same thing" in your PARTITION BY?

The picture is the analogy of the lesson (brief/retrofit/sql-06.md): the bank statement with a balance column (a
window with ORDER BY) against the monthly summary page (GROUP BY). Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The statement stands at the back on the centre line.
Farid and Mia's desk are a mirror pair, with links to the statement along u = -9 and v = 9. The summary page stands
at the front on the centre line.
"""

F_S, S_M = "fs", "sm"      # Farid-statement, statement-Mia

MARCH = [["pay 17", "18999"], ["pay 18", "18999"], ["pay 19", "18999"]]
TOTAL = [["pay 17", "56997"], ["pay 18", "56997"], ["pay 19", "56997"]]
ACCT = lambda vals: [["deposit", vals[0]], ["pay 17", vals[1]], ["pay 18", vals[2]], ["refund", vals[3]],
                     ["purchase", vals[4]]]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. A printed bank statement stands at the back in the middle. Farid stands on the left with "
           "his phone, and Mia sits at the support desk on the right. A monthly summary page stands at the front.",
    "legend": [["a line that Mia reads", "req"], ["a value that the window adds", "back"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -218, 340, 500]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-222, 120], "phone": [0, 230]},
        "right": {"wide": [222, 120], "phone": [0, 260]},
    },
    "things": {
        "stmt": {"kind": "BankStatement", "at": [-9, 9], "phone": [-9, 9], "name": "Statement",
                 "opts": {"title": "March", "rows": MARCH}},
        "farid": {"kind": "Person", "at": [-9, -2], "phone": [-9, 0], "name": "Farid",
                  "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "phone", "skin": "medium",
                           "hair": "#2b211c"}},
        "mia": {"kind": "ServiceDesk", "at": [1, 9], "phone": [-1, 9], "name": "Mia, support",
                "opts": {"sign": "support", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "page": {"kind": "NoteCard", "at": [8, -8], "phone": [7, -7], "name": "Summary page",
                 "opts": {"title": "GROUP BY", "rows": ["Volt 56997", "3 more", "no pay id"]}},
    },
    "links": {
        F_S: ["farid", "stmt", {"heads": "end"}],
        S_M: ["stmt", "mia", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a window keeps each row
            "part": 0,
            "title": "The summary page folds the lines; the statement keeps each one",
            "chips": ["`sum(...) OVER (PARTITION BY merchant_id)`", "8 rows in, 8 rows out",
                      "GROUP BY drops the payment id"],
            "show": ["stmt", "farid", "mia"],
            "beats": [
                {"say": "Farid opens his bank app. He sees 189.99 at Volt Electronics two times, two minutes apart.",
                 "voice": "Farid opens his bank app. He sees one hundred eighty-nine point nine nine at Volt Electronics two times, two minutes apart.",
                 "mark": ["farid"], "move": [[F_S, "req", 0]],
                 "notes": [["top", "189.99 at Volt, two times", "sand"]]},
                {"say": "Mia in support wants each March payment next to its merchant's March total.",
                 "mark": ["mia"], "move": [[S_M, "req", 0], [S_M, "req", 500]]},
                {"say": "The summary page folds the 8 payments into 4 lines. Ask for a payment id, and the query fails.",
                 "voice": "The summary page folds the eight payments into four lines. Ask for a payment id, and the query fails.",
                 "mark": ["page"], "add": ["page"],
                 "notes": [["left", "GROUP BY: 4 lines, no payment id", "danger"]]},
                {"say": "The statement keeps each line and adds a column. In the code, that column is a window function.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": TOTAL, "hot": [0, 1, 2]}},
                 "move": [[S_M, "back", 0]],
                 "notes": [["right", "a window: each line stays", "mint"]]},
                {"say": "Each Volt line shows 56997. Then Mia sorts all payments by size, and three of them tie.",
                 "voice": "Each Volt line shows one total. Then Mia sorts all payments by size, and three of them tie.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": TOTAL, "hot": [0, 1, 2]}},
                 "notes": [["top", "PARTITION BY merchant_id: 56997", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: ranking and ties
            "part": 1,
            "title": "Three charges tie, and each ranking function treats them its way",
            "chips": ["`row_number()`, `rank()`, `dense_rank()`", "Peers share a place, or not",
                      "`row_number` breaks ties by chance"],
            "show": ["stmt", "farid", "mia", "page"],
            "set": {"stmt": {"title": "By size", "rows": [["28 23450", "10"], ["17 18999", "12"], ["18 18999", "13"],
                                                         ["19 18999", "11"], ["7 6120", "14"]]}},
            "beats": [
                {"say": "Mia sorts the 30 payments by size, the largest first. Payments 17, 18 and 19 all have 18999.",
                 "voice": "Mia sorts the thirty payments by size, the largest first. Payments seventeen, eighteen and nineteen have the same amount.",
                 "mark": ["stmt"], "set": {"stmt": {"hot": [1, 2, 3]}},
                 "notes": [["top", "three peers at 18999", "plain"]]},
                {"say": "`row_number()` gives them 12, 13 and 11. Nothing in SQL fixes that order.",
                 "voice": "Row number gives them twelve, thirteen and eleven. Nothing in S Q L fixes that order.",
                 "mark": ["stmt"], "set": {"stmt": {"red": [1, 2, 3]}},
                 "notes": [["left", "row_number: 12, 13, 11", "danger"]]},
                {"say": "`rank()` gives all three 11th place, as a race does. The next payment is 14th.",
                 "voice": "Rank gives all three eleventh place, as a race does. The next payment is fourteenth.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": [["28 23450", "10"], ["17 18999", "11"], ["18 18999", "11"],
                                                            ["19 18999", "11"], ["7 6120", "14"]], "hot": [1, 2, 3], "red": []}},
                 "notes": [["right", "rank: 11, 11, 11, then 14", "plain"]]},
                {"say": "`dense_rank()` does not skip, so payment 7 is 12th. In the code, the function decides what a tie means.",
                 "voice": "Dense rank does not skip, so payment seven is twelfth. In the code, the function decides what a tie means.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": [["28 23450", "10"], ["17 18999", "11"], ["18 18999", "11"],
                                                            ["19 18999", "11"], ["7 6120", "12"]], "hot": [4]}},
                 "notes": [["right", "dense_rank: payment 7 is 12th", "plain"]]},
                {"say": "Three equal amounts, and one of them is a mistake. Which charge came just before Farid's second one?",
                 "mark": ["farid"]},
            ],
        },
        {   # chapter 3, part 3: LAG reads the row before in the same partition
            "part": 2,
            "title": "LAG finds the charge before, if the card is in the partition",
            "chips": ["`lag(payment_id) OVER w`", "Payment 18 finds 17, `00:02:10` before",
                      "No card in the partition: a false pair"],
            "callout": ["insight", "Rule", "Say what \"the same thing\" means first. Then put those columns in PARTITION BY."],
            "show": ["stmt", "farid", "mia", "page"],
            "set": {"stmt": {"title": "card 8", "rows": [["pay 17", ""], ["pay 18", "17"]]}},
            "beats": [
                {"say": "Mia wants each charge next to the same charge before it: same card, merchant and amount.",
                 "mark": ["mia"],
                 "notes": [["top", "the same charge: card, merchant, amount", "plain"]]},
                {"say": "`lag()` reads the line before in that partition. Payment 18 finds 17, two minutes and ten seconds earlier.",
                 "voice": "Lag reads the line before in that partition. Payment eighteen finds seventeen, two minutes and ten seconds earlier.",
                 "mark": ["stmt"], "set": {"stmt": {"hot": [1]}}, "move": [[S_M, "back", 0]],
                 "notes": [["left", "payment 18: prev_id 17, 00:02:10", "mint"]]},
                {"say": "Then Mia drops the card from the partition. Payment 19, a purchase by Chloe Martin, now finds 18.",
                 "voice": "Then Mia drops the card from the partition. Payment nineteen, a purchase by Chloe Martin, now finds eighteen.",
                 "mark": ["stmt"], "set": {"stmt": {"title": "Volt", "rows": [["pay 17", ""], ["pay 18", "17"], ["pay 19", "18"]],
                                                   "red": [2]}},
                 "notes": [["right", "no card: payment 19 finds 18", "danger"]]},
                {"say": "Chloe paid 3 days later, so the 5-minute check saves Mia at Volt. At Metro Transit, it does not.",
                 "voice": "Chloe paid three days later, so the five-minute check saves Mia at Volt. At Metro Transit, it does not.",
                 "mark": ["mia"]},
                {"say": "In the code, the partition means the same charge. Now Farid wants a balance on each line.",
                 "mark": ["farid"]},
            ],
        },
        {   # chapter 4, part 4: a running total
            "part": 3,
            "title": "ORDER BY in the window gives each line its balance",
            "chips": ["`sum(...) OVER (ORDER BY created_at, entry_id)`", "One sort, one addition for each row",
                      "Without ORDER BY: one total on each row"],
            "show": ["stmt", "farid", "mia", "page"],
            "set": {"stmt": {"title": "acct 106", "rows": ACCT(["", "", "", "", ""])}},
            "beats": [
                {"say": "Farid wants his balance after each line, to see the double charge and the refund.",
                 "mark": ["farid"], "move": [[F_S, "req", 0]]},
                {"say": "Without ORDER BY, the window is the full account. All 5 lines show 29281.",
                 "voice": "Without order by, the window is the full account. All five lines show one total.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": ACCT(["29281"] * 5), "red": [0, 1, 2, 3]}},
                 "notes": [["left", "no ORDER BY: 29281 on each line", "danger"]]},
                {"say": "With ORDER BY, each line sums the lines up to itself. After the double charge, the balance is 12002.",
                 "voice": "With order by, each line sums the lines up to itself. After the double charge, the balance is twelve thousand and two.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": ACCT(["50000", "31001", "12002", "31001", "29281"]), "hot": [2], "red": []}},
                 "move": [[S_M, "back", 0]],
                 "notes": [["right", "50000, 31001, 12002", "plain"]]},
                {"say": "The refund puts it back to 31001. The last line, 29281, matches the stored balance.",
                 "voice": "The refund puts it back to thirty-one thousand and one. The last line matches the stored balance.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": ACCT(["50000", "31001", "12002", "31001", "29281"]), "hot": [3, 4]}},
                 "notes": [["right", "refund 31001; stored balance 29281", "mint"]]},
                {"say": "In the code, PostgreSQL sorts one time and adds one row at a time. Now Mia wants only the duplicates.",
                 "voice": "In the code, Postgres sorts one time and adds one row at a time. Now Mia wants only the duplicates.",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 5, part 5: filter one level up; back to the first scene
            "part": 4,
            "title": "Filter on the window one level up, and payment 18 is left",
            "chips": ["`WHERE since_prev <= interval '5 minutes'`", "Windows run after WHERE",
                      "A sort of each row: 684 to 695 ms"],
            "callout": ["warn", "Rule", "Compute the window in a subquery, and filter in the query around it."],
            "show": ["stmt", "farid", "mia", "page"],
            "set": {"stmt": {"title": "card 8", "rows": [["pay 17", ""], ["pay 18", "02:10"]]}},
            "beats": [
                {"say": "Mia keeps only the lines where the charge before is 5 minutes away or less.",
                 "voice": "Mia keeps only the lines where the charge before is five minutes away or less.",
                 "mark": ["mia"],
                 "notes": [["top", "keep since_prev of 5 minutes or less", "plain"]]},
                {"say": "She puts the window function in WHERE, and the query fails. While WHERE runs, no window result exists.",
                 "mark": ["stmt"], "set": {"stmt": {"red": [0, 1]}},
                 "notes": [["left", "window functions are not allowed in WHERE", "danger"]]},
                {"say": "So Mia computes the window in a subquery and filters in the query around it. Only payment 18 is left.",
                 "voice": "So Mia computes the window in a subquery and filters in the query around it. Only payment eighteen is left.",
                 "mark": ["stmt"], "set": {"stmt": {"rows": [["pay 18", "02:10"]], "hot": [0], "red": []}},
                 "move": [[S_M, "back", 0]],
                 "notes": [["left", "one level up: payment 18 only", "mint"]]},
                {"say": "On a million payments, the window took 684 to 695 ms, and GROUP BY 71 to 75.",
                 "voice": "On a million payments, the window took about seven hundred milliseconds, and group by about seventy.",
                 "mark": ["page"],
                 "notes": [["right", "window 684 to 695 ms, GROUP BY 71 to 75 ms", "plain"]]},
                {"say": "Farid gets his refund, and support finds his case. In your code, which columns mean the same thing?",
                 "mark": ["farid"], "set": {"stmt": {"title": "acct 106", "rows": ACCT(["50000", "31001", "12002", "31001", "29281"]),
                                                     "hot": [2, 3]}},
                 "notes": [["top", "which columns mean the same thing?", "mint"],
                           ["left", "one duplicate: payment 18", "mint"], ["right", "after the refund: 31001", "mint"]]},
            ],
        },
    ],
}
