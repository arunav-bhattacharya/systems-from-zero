"""The stage of lesson sql-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the records office of your card company. A box of 13 sign-up forms (customers) and a box of 37 payment
   slips (payments) stand on the desk of the clerk.
2. The people: Nina, the clerk, who finds the answers (the planner and the database), and Omar, who asks the questions
   and writes the reports (your code).
3. The stake: Omar asks for the customers that Asha did not invite. He expects 11 forms, he gets 6, and nobody reports
   an error.
4. The search: one question from near: where does each form go? The yes pile, the no pile, or neither.
5. The first fix that fails: a new number on each slip. The reader sends one payment again, and the card pays two times.
6. The turn: rules that answer only yes or no. A uid that the reader makes stops the copy, and IS DISTINCT FROM puts the
   sealed envelopes on the yes pile: 11 forms.
7. The return: the next morning Omar counts 11. In your code: which <> reads a column that can be NULL?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, a clerk who
sorts sign-up forms into a yes pile and a no pile, where a sealed envelope in the field "Invited by" is NULL (the
picture of the video null-logic). The index is the index card of the lesson on files (found-01), and a pile of forms is
a LetterTray, as in the other lessons. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The index card, Nina and Omar are on the centre line. The
two boxes are a mirror pair with links to Nina along u = -3 and v = 3. The two piles are a mirror pair in front, with
links to Omar along v = -7 and u = 7.
"""

NF, NS, OY, ON = "nf", "ns", "oy", "on"     # Nina and the forms, Nina and the slips, Omar and the yes pile, Omar and the no pile

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric records office. Nina, a clerk, stands behind a counter in the middle, with an index card behind "
           "her. A box of sign-up forms stands on her left, and a box of payment slips on her right. In front, a yes "
           "pile and a no pile stand as a mirror pair, and Omar stands between them.",
    "legend": [["a form or a slip that Nina reads", "back"], ["a slip that Nina files", "write"],
               ["a pile that Omar takes", "req"]],
    "view": {"wide": [-350, -262, 700, 442], "phone": [-170, -240, 340, 546]},
    "slots": {
        "top": {"wide": [0, -238], "phone": [0, 262]},
        "left": {"wide": [-218, -110], "phone": [0, 200]},
        "right": {"wide": [218, -110], "phone": [0, 231]},
    },
    "things": {
        "index": {"kind": "NoteCard", "at": [-13, 13], "phone": [-13, 13], "name": "Index card", "tag": "over",
                  "opts": {"title": "index", "rows": ["17 → slip", "18 → slip", "19 → slip"]}},
        "nina": {"kind": "ServiceDesk", "at": [-3, 3], "phone": [-5, 5], "name": "Nina, the clerk",
                 "opts": {"sign": "records", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "forms": {"kind": "LetterTray", "at": [-3, -10], "phone": [-5, -1], "name": "Sign-up forms",
                  "opts": {"letters": 3}},
        "slips": {"kind": "LetterTray", "at": [10, 3], "phone": [1, 5], "name": "Payment slips",
                  "opts": {"letters": 3}},
        "yes": {"kind": "LetterTray", "at": [2, -7], "phone": [1, -7], "name": "Yes pile", "opts": {"letters": 0}},
        "no": {"kind": "LetterTray", "at": [7, -2], "phone": [7, -1], "name": "No pile", "opts": {"letters": 0}},
        "omar": {"kind": "Person", "at": [7, -7], "phone": [7, -7], "name": "Omar",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
    },
    "links": {
        NF: ["nina", "forms", {"heads": "both"}],
        NS: ["nina", "slips", {"heads": "both"}],
        OY: ["omar", "yes", {"heads": "end"}],
        ON: ["omar", "no", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a query says what, and the planner picks the path
            "part": 0,
            "title": "Omar asks for payment 17, and Nina picks the path",
            "chips": ["`WHERE payment_id = 17`", "The planner picks a `Seq Scan`, cost 1.46",
                      "The path is not in your code"],
            "show": ["index", "nina", "forms", "slips", "yes", "no", "omar"],
            "beats": [
                {"say": "Your card company keeps its facts in the office of Nina: 13 sign-up forms and 37 payment slips.",
                 "voice": "Your card company keeps its facts in the office of Nina: thirteen sign-up forms and "
                          "thirty-seven payment slips.",
                 "mark": ["forms", "slips"],
                 "notes": [["left", "13 customers", "sand"], ["right", "37 payments", "sand"]]},
                {"say": "Omar asks for payment 17, and he never says how to find it.",
                 "voice": "Omar asks for payment seventeen, and he never says how to find it.",
                 "mark": ["omar"],
                 "notes": [["top", "WHERE payment_id = 17: what, not how", "plain"]]},
                {"say": "All 37 slips fit in one box, so Nina reads them all: a `Seq Scan`, cost 1.46.",
                 "voice": "All thirty-seven slips fit in one box, so Nina reads them all: a sequential scan, cost one "
                          "point four six.",
                 "mark": ["slips"], "move": [[NS, "back", 0, "back"]],
                 "notes": [["right", "Seq Scan: cost 1.46", "mint"]]},
                {"say": "With that path banned, she uses the index card: cost 8.16, and the same question.",
                 "voice": "With that path banned, she uses the index card: cost eight point one six, and the same question.",
                 "mark": ["index"],
                 "notes": [["top", "Index Scan: cost 8.16", "plain"]]},
                {"say": "In the code, Nina is the planner. One day her answer is too low, with no error.",
                 "mark": ["nina"],
                 "notes": [["top", "the planner picks the path", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: a table is a bag with no order
            "part": 1,
            "title": "One rewrite moves form 1 back, and the first three change",
            "chips": ["`LIMIT 3` with no `ORDER BY`", "1, 2 and 3, then 2, 3 and 4", "A test passes for months, then fails"],
            "show": ["index", "nina", "forms", "slips", "yes", "no", "omar"],
            "beats": [
                {"say": "It starts small. Omar asks for the first three forms, with no sort, and gets customers 1, 2 and 3.",
                 "voice": "It starts small. Omar asks for the first three forms, with no sort, and gets customers one, "
                          "two and three.",
                 "mark": ["forms"], "move": [[NF, "back", 0, "back"]],
                 "notes": [["left", "LIMIT 3: customers 1, 2, 3", "plain"]]},
                {"say": "Nina writes form 1 again with no change, and files the new copy at the back of the box.",
                 "voice": "Nina writes form one again with no change, and files the new copy at the back of the box.",
                 "mark": ["forms"], "move": [[NF, "write", 0]],
                 "notes": [["left", "customer 1: from (0,1) to (0,14)", "plain"]]},
                {"say": "Omar asks again and gets 2, 3 and 4, with no warning.",
                 "voice": "Omar asks again and gets two, three and four, with no warning.",
                 "mark": ["omar"], "move": [[NF, "back", 0, "back"]],
                 "notes": [["left", "LIMIT 3: customers 2, 3, 4", "danger"]]},
                {"say": "In the code, a table is a bag of rows with no order. Only `ORDER BY` gives one.",
                 "voice": "In the code, a table is a bag of rows with no order. Only order by gives one.",
                 "mark": ["forms"],
                 "notes": [["top", "a table is a bag: no first row", "sand"]]},
                {"say": "Order is one surprise. The next one costs money: when are two slips one payment?",
                 "mark": ["slips"]},
            ],
        },
        {   # chapter 3, part 3: keys decide when two rows are the same fact
            "part": 2,
            "title": "The reader sends one payment twice, and the uid stops the copy",
            "chips": ["`UNIQUE (payment_uid)`", "The retry fails with a duplicate key error",
                      "A new id alone lets a card pay two times"],
            "show": ["index", "nina", "forms", "slips", "yes", "no", "omar"],
            "beats": [
                {"say": "Slips 17 and 18 have the same card, merchant and amount. One purchase or two?",
                 "voice": "Slips seventeen and eighteen have the same card, merchant and amount. One purchase or two?",
                 "mark": ["slips"],
                 "notes": [["right", "17 and 18: the same card and amount", "plain"]]},
                {"say": "A card reader sends a payment, the reply is lost, and the reader sends it again.",
                 "mark": ["slips"], "move": [[NS, "write", 0], [NS, "write", 1400]]},
                {"say": "Nina files a second slip with a new number, and the card pays two times.",
                 "mark": ["slips"],
                 "notes": [["right", "a new payment_id for each attempt", "danger"]]},
                {"say": "The fix is a uid that the reader sends with each attempt. Nina refuses a second slip with that uid.",
                 "voice": "The fix is a U I D that the reader sends with each attempt. Nina refuses a second slip with "
                          "that U I D.",
                 "mark": ["slips"], "move": [[NS, "write", 0]],
                 "notes": [["right", "duplicate key: payments_payment_uid_key", "mint"]]},
                {"say": "In the code, that is a `UNIQUE` key. Then a form comes in that nobody can read.",
                 "voice": "In the code, that is a unique key. Then a form comes in that nobody can read.",
                 "mark": ["forms"],
                 "notes": [["top", "payment_uid: the idempotency key", "sand"]]},
            ],
        },
        {   # chapter 4, part 4: NULL is unknown, and WHERE keeps only true (the stake)
            "part": 3,
            "title": "Five sealed envelopes go on neither pile, so Omar gets 6, not 11",
            "chips": ["`WHERE referred_by <> 1`", "6 true, 2 false and 5 unknown", "5 rows lost, with no error"],
            "callout": ["insight", "Rule", "WHERE keeps only true. Write `IS DISTINCT FROM` when NULL must count."],
            "show": ["index", "nina", "forms", "slips", "yes", "no", "omar"],
            "beats": [
                {"say": "Kofi joined with no invitation. His field Invited by is a sealed envelope: NULL.",
                 "voice": "Kofi joined with no invitation. His field invited by is a sealed envelope: null.",
                 "mark": ["forms"],
                 "notes": [["left", "referred_by is NULL: a sealed envelope", "sand"]]},
                {"say": "Omar asks for the forms that Asha did not invite, and he expects 11 of 13.",
                 "voice": "Omar asks for the forms that Asha did not invite, and he expects eleven of thirteen.",
                 "mark": ["omar"],
                 "notes": [["top", "WHERE referred_by <> 1", "plain"]]},
                {"say": "Nina puts 6 on the yes pile and 2 on the no pile. The 5 sealed envelopes go on neither pile.",
                 "voice": "Nina puts six on the yes pile and two on the no pile. The five sealed envelopes go on "
                          "neither pile.",
                 "mark": ["yes", "no"], "set": {"yes": {"letters": 3}, "no": {"letters": 1}, "forms": {"letters": 1}},
                 "move": [[NF, "back", 0, "back"]],
                 "notes": [["left", "5 unknown: still in the box", "danger"]]},
                {"say": "WHERE takes only the yes pile. Omar gets 6 forms, and no error.",
                 "voice": "The filter takes only the yes pile. Omar gets six forms, and no error.",
                 "mark": ["yes"], "move": [[OY, "req", 0, "back"]],
                 "notes": [["top", "6 rows, not 11, and no error", "danger"]]},
                {"say": "With `IS DISTINCT FROM 1`, a test that says only yes or no, he gets 11. Then he names a column.",
                 "voice": "With is distinct from one, a test that says only yes or no, he gets eleven. Then he names "
                          "a column.",
                 "mark": ["yes"], "set": {"forms": {"letters": 0}}, "move": [[OY, "req", 0, "back"]],
                 "notes": [["top", "IS DISTINCT FROM 1: 11 rows", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: the logical order of a SELECT; back to the first scene
            "part": 4,
            "title": "Nina filters before she makes the name amount",
            "chips": ["`WHERE amount > 500` on an output name", "`column \"amount\" does not exist`",
                      "The query stops with an error"],
            "show": ["index", "nina", "forms", "slips", "yes", "no", "omar"],
            "set": {"yes": {"letters": 0}, "no": {"letters": 0}},
            "beats": [
                {"say": "Omar names a column `amount` and asks for each amount over 500. Nina says that the column "
                        "does not exist.",
                 "voice": "Omar names a column amount and asks for each amount over five hundred. Nina says that the "
                          "column does not exist.",
                 "mark": ["omar"],
                 "notes": [["top", "column \"amount\" does not exist", "danger"]]},
                {"say": "Nina filters first and writes the list of names after it. When she filters, `amount` does "
                        "not exist yet.",
                 "voice": "Nina filters first and writes the list of names after it. When she filters, amount does "
                          "not exist yet.",
                 "mark": ["nina"], "move": [[NS, "back", 0, "back"]],
                 "notes": [["top", "FROM, WHERE, then the select list", "sand"]]},
                {"say": "In the code, that is the logical order of a SELECT. `ORDER BY` comes later, so it can use "
                        "the name.",
                 "voice": "In the code, that is the logical order of a select. Order by comes later, so it can use "
                          "the name.",
                 "mark": ["nina"],
                 "notes": [["top", "ORDER BY amount DESC works", "mint"]]},
                {"say": "Next morning, Omar counts 11 forms that Asha did not invite. In your code, which `<>` reads "
                        "a column that can be NULL?",
                 "voice": "Next morning, Omar counts eleven forms that Asha did not invite. In your code, which not "
                          "equal test reads a column that can be null?",
                 "mark": ["yes"], "set": {"yes": {"letters": 3}},
                 "notes": [["top", "which <> in your code reads a NULL?", "mint"]]},
            ],
        },
    ],
}
