"""The stage of lesson store-12: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store12.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the payments page of each shop, with its payments for each day, told as the whiteboard by the till of a
   coffee shop, with the takings of the day.
2. The people: Anna, who runs the coffee shop and keeps the board, and Leo, a customer who brings back a tea.
3. The stake: each page load counts the same payments again (7,356 pages for shop 42). The stored board is fast, but it
   says 43 payments when there are 44, and nothing tells the reader.
4. The search: one new payment for shop 42, from near.
5. The first fix that fails: recount all the receipts (a refresh): 181 to 204 ms to change one number, with the board
   turned to the wall (ACCESS EXCLUSIVE), or 282 to 292 ms with CONCURRENTLY.
6. The turn: add each sale and take off each refund (delta rules): 1,402 rows against 20,200,500. The limit: Leo's tea,
   the cheapest sale, comes back, and the board never kept the second cheapest (the delete problem of MIN).
7. The return: the next morning the board says 44 and nobody waits (pg_ivm, in the same transaction). In your work:
   which total needs which choice?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the whiteboard
by the till of a coffee shop. It is the same picture as the whiteboard of store-06 for the same idea: a derived copy that
the receipts can rebuild. The receipts in the shoebox are payment rows (sql-04, store-11). Each number of the stage is a
number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The whiteboard is on the centre line at the back, and Anna
on the centre line in front. The shoebox of receipts and the till are a mirror pair, with links to the board along
u = -6 and v = 6. Leo comes in on the front left, and the stopwatch stands on the front right.
"""

BX, TB = "bx", "tb"     # the receipts to the board (a recount), the till to the board (one sale)

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. A whiteboard with the takings of the day stands in the middle at the back. A "
           "shoebox of receipts stands on the left, and a till stands on the right. Anna stands in front. A customer, "
           "Leo, stands on the front left, and a stopwatch stands on the front right.",
    "legend": [["a recount of all receipts", "heavy"], ["one sale or one refund", "req"]],
    "view": {"wide": [-350, -185, 700, 385], "phone": [-170, -185, 340, 425]},
    "slots": {
        "top": {"wide": [0, -170], "phone": [0, 206]},
        "left": {"wide": [-236, -60], "phone": [0, 148]},
        "right": {"wide": [236, -60], "phone": [0, 177]},
    },
    "things": {
        "board": {"kind": "WallBoard", "at": [-6, 6], "phone": [-5, 5], "name": "Whiteboard: the view", "tag": "over",
                  "opts": {"rows": ["43 pays", "", "", ""]}},
        "box": {"kind": "Shoebox", "at": [-6, -6], "phone": [-5, -2], "name": "Receipts: the table", "opts": {"fill": 3}},
        "till": {"kind": "Till", "at": [6, 6], "phone": [2, 5], "name": "Till: each new sale"},
        "anna": {"kind": "Person", "at": [5, -5], "phone": [4, -4], "name": "Anna",
                 "opts": {"role": "person", "shirt": "purple", "face": "left", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "leo": {"kind": "Person", "at": [2, -13], "phone": [1, -10], "name": "Leo",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "watch": {"kind": "Stopwatch", "at": [12, -1], "phone": [9, -1], "name": "Stopwatch", "opts": {"value": .1}},
    },
    "links": {
        BX: ["box", "board", {"heads": "end"}],
        TB: ["till", "board", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: store the answer, and the stored answer goes stale (the stake)
            "part": 0,
            "title": "Store the answer: 14 pages, not 7,356",
            "chips": ["`CREATE MATERIALIZED VIEW daily_totals`", "0.033 ms, not 23.6 to 24.7 ms",
                      "The view says 43, not 44"],
            "show": ["board", "box", "till", "anna", "watch"],
            "links": {TB: "hide"},
            "set": {"board": {"rows": ["", "", "", ""], "torn": False}, "watch": {"value": .1}},
            "beats": [
                {"say": "Each shop opens a page with its payments for each day. For shop 42, PostgreSQL reads all 7,356 pages.",
                 "voice": "Each shop opens a page with its payments for each day. For shop forty-two, Postgres reads all seven thousand three hundred fifty-six pages.",
                 "mark": ["box"], "move": [[BX, "heavy", 0]],
                 "notes": [["left", "23.6 to 24.7 ms, at each page load", "danger"]]},
                {"say": "Anna, who runs a coffee shop, writes the takings of the day on a whiteboard by the till.",
                 "mark": ["anna"], "set": {"board": {"rows": ["43 pays", "", "", ""]}},
                 "notes": [["top", "the receipts: the table; the board: the view", "sand"]]},
                {"say": "In the code, the board is a materialized view. The question now reads 14 pages in 0.033 ms.",
                 "voice": "In the code, the board is a materialized view. The question now reads fourteen pages in zero point zero three three milliseconds.",
                 "mark": ["board"], "set": {"board": {"rows": ["43 pays", "", "", ""]}},
                 "notes": [["top", "14 pages, 0.033 ms", "mint"]]},
                {"say": "Then shop 42 gets one more payment. The board still says 43 payments, not 44.",
                 "voice": "Then shop forty-two gets one more payment. The board still says forty-three payments, not forty-four.",
                 "mark": ["board"], "set": {"board": {"rows": ["43 pays", "", "", ""], "torn": True}},
                 "notes": [["right", "stale: 43, not 44", "danger"]]},
                {"say": "Nothing says that the number is old. When does Anna count again?",
                 "mark": ["anna"], "set": {"board": {"rows": ["43 pays", "", "", ""], "torn": True}}},
            ],
        },
        {   # chapter 2, part 2: a refresh redoes all the work (the first fix that fails)
            "part": 1,
            "title": "A recount does all the work for one sale",
            "chips": ["`REFRESH MATERIALIZED VIEW`", "181 to 204 ms to change one number",
                      "A plain refresh makes each reader wait"],
            "show": ["board", "box", "till", "anna", "watch"],
            "links": {TB: "hide"},
            "set": {"board": {"rows": ["43 pays", "", "", ""], "torn": True}, "watch": {"value": .1}},
            "beats": [
                {"say": "Anna recounts every receipt to rewrite the board. That is a refresh: it read all 1,000,001 payments.",
                 "voice": "Anna recounts every receipt to rewrite the board. That is a refresh: it read all one million and one payments.",
                 "mark": ["box"], "move": [[BX, "heavy", 0], [BX, "heavy", 600]],
                 "set": {"board": {"rows": ["44 pays", "", "", ""], "torn": False}},
                 "notes": [["top", "a refresh: the full query again", "plain"]]},
                {"say": "It took 181 to 204 ms to change one number.",
                 "voice": "It took one hundred eighty-one to two hundred four milliseconds to change one number.",
                 "mark": ["watch"], "set": {"board": {"rows": ["44 pays", "", "", ""]}, "watch": {"value": .6}},
                 "notes": [["right", "181 to 204 ms for one payment", "danger"]]},
                {"say": "During a plain refresh, the board faces the wall. Its `ACCESS EXCLUSIVE` lock makes each `SELECT` wait.",
                 "voice": "During a plain refresh, the board faces the wall. Its access exclusive lock makes each select wait.",
                 "mark": ["board"], "set": {"board": {"rows": ["", "", "", ""]}, "watch": {"value": .1}},
                 "notes": [["top", "ACCESS EXCLUSIVE: readers wait", "danger"]]},
                {"say": "`CONCURRENTLY` counts on paper first, then fixes the changed numbers. It took 282 to 292 ms, and nobody waited.",
                 "voice": "Concurrently counts on paper first, then fixes the changed numbers. It took two hundred eighty-two to two hundred ninety-two milliseconds, and nobody waited.",
                 "mark": ["board"], "set": {"board": {"rows": ["44 pays", "", "", ""]}, "watch": {"value": .8}},
                 "notes": [["top", "CONCURRENTLY: 282 to 292 ms, no wait", "mint"]]},
                {"say": "Each recount pays for all the receipts. Can Anna change only what one sale changes?",
                 "mark": ["till"], "set": {"board": {"rows": ["44 pays", "", "", ""]}, "watch": {"value": .1}}},
            ],
        },
        {   # chapter 3, part 3: delta rules, and the delete of a minimum
            "part": 2,
            "title": "Add each sale, until the cheapest leaves",
            "chips": ["Delta rules for count, sum and min", "1,402 rows against 20,200,500",
                      "A deleted minimum needs a rescan"],
            "callout": ["insight", "Rule", "Make the work follow the change, and keep what a delete needs."],
            "show": ["board", "box", "till", "anna", "watch"],
            "set": {"board": {"rows": ["44 pays", "", "", ""], "torn": False}, "watch": {"value": .1}},
            "beats": [
                {"say": "So Anna adds each sale: the count goes up by 1, the sum by the amount.",
                 "voice": "So Anna adds each sale: the count goes up by one, the sum by the amount.",
                 "mark": ["till"], "move": [[TB, "req", 0], [TB, "req", 700]],
                 "notes": [["right", "count + 1, sum + amount", "mint"]]},
                {"say": "In the code, that is a delta rule. In the demo, 1,000 changes cost 1,402 rows.",
                 "voice": "In the code, that is a delta rule. In the demo, one thousand changes cost one thousand four hundred two rows.",
                 "mark": ["board"],
                 "notes": [["top", "deltas 1,402 rows, refreshes 20,200,500", "mint"]]},
                {"say": "Anna adds a line: cheapest sale today, 1.20. Then Leo brings that tea back.",
                 "voice": "Anna adds a line: cheapest sale today, one point two zero. Then Leo brings that tea back.",
                 "mark": ["leo"], "add": ["leo"], "set": {"board": {"rows": ["44 pays", "min 1.20", "", ""]}},
                 "notes": [["left", "a delete of the minimum", "danger"]]},
                {"say": "The board never kept the second cheapest, so Anna reads those receipts again.",
                 "mark": ["box"], "set": {"board": {"rows": ["44 pays", "min ?", "", ""]}}, "move": [[BX, "heavy", 0]],
                 "notes": [["left", "pg_ivm reads the group again", "plain"]]},
                {"say": "After a delete of 90% of the table, one full refresh cost 2,200 rows. The deltas cost more.",
                 "voice": "After a delete of ninety percent of the table, one full refresh cost two thousand two hundred rows. The deltas cost more.",
                 "mark": ["box"], "remove": ["leo"],
                 "notes": [["top", "deltas 35,994 rows, one refresh 2,200", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: a data cube stores each grouping
            "part": 3,
            "title": "One cube holds each total: 390 cells",
            "chips": ["`GROUP BY CUBE (day, currency, category)`", "240 base cells and 150 totals",
                      "Cells multiply with each column"],
            "show": ["board", "box", "till", "anna", "watch"],
            "links": {TB: "hide"},
            "set": {"board": {"rows": ["44 pays", "", "", ""], "torn": False}, "watch": {"value": .1}},
            "beats": [
                {"say": "Now shops want totals by day, currency and kind of shop. Anna draws a grid with totals on its edges.",
                 "mark": ["board"], "set": {"board": {"rows": ["by day", "by cur", "by kind", "!total"]}},
                 "notes": [["top", "a grid with totals on its edges", "sand"]]},
                {"say": "In the code, that is `GROUP BY CUBE`. Three columns give 8 grouping sets.",
                 "voice": "In the code, that is group by cube. Three columns give eight grouping sets.",
                 "mark": ["board"], "set": {"board": {"rows": ["by day", "by cur", "by kind", "!total"]}},
                 "notes": [["right", "2 x 2 x 2 = 8 grouping sets", "plain"]]},
                {"say": "The box made 390 cells, and each question reads 1 to 4 rows.",
                 "voice": "The box made three hundred ninety cells, and each question reads one to four rows.",
                 "mark": ["board"], "set": {"board": {"rows": ["by day", "by cur", "by kind", "!total"]}, "watch": {"value": .05}},
                 "notes": [["top", "240 base cells and 150 totals", "mint"]]},
                {"say": "But cells multiply: 365 days and 2,000 shops give up to 2.9 million base cells.",
                 "voice": "But cells multiply: three hundred sixty-five days and two thousand shops give up to two point nine million base cells.",
                 "mark": ["board"], "set": {"board": {"rows": ["by day", "by cur", "by kind", "!total"]}},
                 "notes": [["right", "up to 2.9 million base cells", "danger"]]},
                {"say": "And one new sale changes a cell at each of the 8 levels. Who keeps them all fresh?",
                 "voice": "And one new sale changes a cell at each of the eight levels. Who keeps them all fresh?",
                 "mark": ["till"], "links": {TB: "solid"}, "move": [[TB, "req", 0]]},
            ],
        },
        {   # chapter 5, part 5: who keeps views fresh today; back to the first scene
            "part": 4,
            "title": "Choose when the board changes",
            "chips": ["`pgivm.create_immv` or a dynamic table", "An update: 9.052 ms, then 15.448 ms",
                      "Incremental can cost more than full"],
            "show": ["board", "box", "till", "anna", "watch"],
            "set": {"board": {"rows": ["43 pays", "", "", ""], "torn": False}, "watch": {"value": .1}},
            "beats": [
                {"say": "The extension pg_ivm changes the board in the same transaction as each sale. So the board is never stale.",
                 "voice": "The extension P G I V M changes the board in the same transaction as each sale. So the board is never stale.",
                 "mark": ["till"], "move": [[TB, "req", 0]], "set": {"board": {"rows": ["44 pays", "", "", ""]}},
                 "notes": [["right", "triggers: the delta in the same transaction", "mint"]]},
                {"say": "Each write pays for it: an update took 15.448 ms, not 9.052.",
                 "voice": "Each write pays for it: an update took fifteen point four four eight milliseconds, not nine point zero five two.",
                 "mark": ["watch"], "set": {"board": {"rows": ["44 pays", "", "", ""]}, "watch": {"value": .3}},
                 "notes": [["top", "a full refresh there: about 20.6 s", "plain"]]},
                {"say": "A Snowflake dynamic table refreshes on a schedule, with a target lag. Streaming databases keep state that grows with the data.",
                 "mark": ["board"], "set": {"board": {"rows": ["44 pays", "", "", ""]}, "watch": {"value": .1}},
                 "notes": [["top", "on a schedule, or as data arrives", "plain"]]},
                {"say": "The next morning, the board says 44, and nobody waits. Which total in your work needs which choice?",
                 "voice": "The next morning, the board says forty-four, and nobody waits. Which total in your work needs which choice?",
                 "mark": ["board"], "set": {"board": {"rows": ["44 pays", "", "", ""]}},
                 "notes": [["top", "fresh by refresh, or by deltas?", "mint"]]},
            ],
        },
    ],
}
