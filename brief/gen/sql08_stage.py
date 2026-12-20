"""The stage of lesson sql-08: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the support office of your payment company. Ivy keeps the payments as paper receipts in shoe boxes,
   one box for each shop, with no number on any receipt. Leo builds the support screens and asks Ivy for receipts.
2. The people: Leo (the app) and Ivy (the database).
3. The stake: the payments screen gets slower with each page, and the nightly export copies a payment twice or
   misses one, with no error.
4. The search: one deep page, from near: how many receipts does Ivy count to reach page 5,001? 100,020.
5. The first fix that fails: count from the front of the box (OFFSET). Before that: a small query in FROM that
   cannot see the shop, a big sort of all receipts on one table, and a search of the full table for each shop.
6. The turn: LATERAL opens one box for each shop, and a box sorted by amount (an index) gives the top three at the
   front. For the pages, a bookmark after the last receipt shown: the next page starts at the bookmark.
7. The return: page 5,001 costs what page 1 costs, and no receipt shows twice. In your code: which list pages with
   OFFSET?

The picture is the analogy of the lesson (brief/retrofit/sql-08.md): a shoe box of paper receipts sorted by date, with
no numbers (OFFSET counts), and a bookmark after the last receipt shown (the keyset cursor). The boxes of the shops
carry the same picture to the first parts: one box for each group, and a box kept in order is an index. Each number
of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Three shop boxes stand in a row; the middle one is on
the centre line. Leo and Ivy are a mirror pair at the front, with links to the middle box along u = -3 and v = 3.
The table where the window pours all receipts stands at the front on the centre line. In the last two parts, the box of
all payments takes the place of the middle box.
"""

L_B, B_I, L_A, A_I = "lb", "bi", "la", "ai"     # Leo-shop box, shop box-Ivy, Leo-all box, all box-Ivy
SHOP = [L_B, B_I]
ALL = [L_A, A_I]
hide = lambda ids: {k: "hide" for k in ids}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. Three open shoe boxes of paper receipts stand in a row, one box for each shop; the box "
           "on the right is empty. Leo stands at the front left with a laptop, and Ivy stands at the front right. A "
           "small table with a pile of receipts stands at the front in the middle.",
    "legend": [["a request from Leo", "req"], ["receipts that come back", "back"]],
    "view": {"wide": [-350, -176, 700, 400], "phone": [-170, -230, 340, 530]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -210]},
        "left": {"wide": [-222, 150], "phone": [0, 252]},
        "right": {"wide": [222, 150], "phone": [0, 282]},
    },
    "things": {
        "box3": {"kind": "PhotoShoebox", "at": [-8, -2], "phone": [-9, 9], "name": "Metro", "tag": "over",
                 "opts": {"receipts": 4, "label": "shop 3"}},
        "box4": {"kind": "PhotoShoebox", "at": [-3, 3], "phone": [0, 0], "name": "Volt", "tag": "over",
                 "opts": {"receipts": 5, "label": "shop 4"}},
        "box6": {"kind": "PhotoShoebox", "at": [2, 8], "phone": [9, -9], "name": "Paper Lantern", "tag": "over",
                 "opts": {"receipts": 0, "label": "shop 6"}},
        "all": {"kind": "LongShoebox", "at": [-3, 3], "phone": [0, 0], "name": "All payments", "tag": "over",
                "opts": {"receipts": 14, "label": "newest"}},
        "leo": {"kind": "Person", "at": [-3, -12], "phone": [0, -7], "name": "Leo, support app",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "laptop", "skin": "medium",
                         "hair": "#2b211c"}},
        "ivy": {"kind": "Person", "at": [12, 3], "phone": [7, 0], "name": "Ivy, the boxes",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "pile": {"kind": "ReceiptPile", "at": [7, -7], "phone": [-2, 10], "name": "One big sort",
                 "opts": {"receipts": 5}},
    },
    "links": {
        L_B: ["leo", "box4", {"heads": "end"}],
        B_I: ["box4", "ivy", {"heads": "both"}],
        L_A: ["leo", "all", {"heads": "end"}],
        A_I: ["all", "ivy", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: LATERAL runs the subquery once for each row
            "part": 0,
            "title": "LATERAL opens one box for each shop and takes its top three",
            "chips": ["`LEFT JOIN LATERAL (...) AS t ON true`", "One run for each shop, with its id",
                      "CROSS JOIN drops a shop with no rows"],
            "show": ["box3", "box4", "box6", "leo", "ivy"],
            "links": hide(ALL),
            "beats": [
                {"say": "Leo builds a shop screen: each shop with its three largest payments. Ivy keeps one box per shop.",
                 "mark": ["leo"], "move": [[L_B, "req", 0]],
                 "notes": [["top", "each shop with its three largest payments", "sand"]]},
                {"say": "Leo first puts a small query in FROM. PostgreSQL rejects it: the query cannot see the shop.",
                 "voice": "Leo first puts a small query in from. Postgres rejects it: the query cannot see the shop.",
                 "mark": ["box4"],
                 "notes": [["left", "invalid reference to FROM-clause entry", "danger"]]},
                {"say": "With LATERAL, Ivy opens one box at a time and takes the top three. In the code, it is a correlated subquery.",
                 "voice": "With lateral, Ivy opens one box at a time and takes the top three. In the code, it is a correlated subquery.",
                 "mark": ["ivy"], "set": {"box4": {"read": 3}, "box3": {"read": 3}},
                 "move": [[B_I, "back", 0, "back"], [L_B, "back", 700, "back"]],
                 "notes": [["right", "one run for each shop", "mint"]]},
                {"say": "Leo gets 18 rows for 6 shops. Two boxes are empty, so CROSS JOIN drops them.",
                 "voice": "Leo gets eighteen rows for six shops. Two boxes are empty, so cross join drops them.",
                 "mark": ["box6"],
                 "notes": [["right", "Paper Lantern and Sunrise Grocers: gone", "danger"]]},
                {"say": "A LEFT JOIN with `ON true` keeps all 8 shops. But Metro's top three hold a tie.",
                 "voice": "A left join with on true keeps all eight shops. But Metro's top three hold a tie.",
                 "mark": ["box3"],
                 "notes": [["left", "LEFT JOIN LATERAL: 8 rows, 2 with NULL", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: top three per shop, three ways, and the ties
            "part": 1,
            "title": "row_number cuts the tie at 2.75; rank keeps all three rides",
            "chips": ["`row_number`, `rank`, `WITH TIES`, `DISTINCT ON`", "Each way keeps the rows that come first",
                      "None of them warns you about a tie"],
            "show": ["box3", "box4", "box6", "leo", "ivy"],
            "links": hide(ALL),
            "set": {"box3": {"read": 3}},
            "beats": [
                {"say": "Metro Transit has one ride of 5.50 and three rides of 2.75. Its top three cut the tie.",
                 "voice": "Metro Transit has one ride of five point five zero and three rides of two point seven five. Its top three cut the tie.",
                 "mark": ["box3"],
                 "notes": [["top", "Metro: 5.50, then three rides of 2.75", "sand"]]},
                {"say": "With a tiebreak, `row_number` keeps payments 32, 4 and 9, and drops 26.",
                 "voice": "With a tiebreak, row number keeps payments thirty-two, four and nine, and drops twenty-six.",
                 "mark": ["box3"],
                 "notes": [["left", "row_number: 32, 4, 9; 26 is dropped", "danger"]]},
                {"say": "`rank` and `WITH TIES` keep all 4 rides, and none of them warns you.",
                 "voice": "Rank and with ties keep all four rides, and none of them warns you.",
                 "mark": ["box3"], "set": {"box3": {"read": 4}},
                 "notes": [["right", "rank and WITH TIES: 4 rows", "plain"]]},
                {"say": "`DISTINCT ON` starts from the payments, so an empty box gives no row.",
                 "voice": "Distinct on starts from the payments, so an empty box gives no row.",
                 "mark": ["box6"],
                 "notes": [["right", "DISTINCT ON: 6 rows, not 8", "danger"]]},
                {"say": "In the code, start from the table that has each group. Then the boxes grow to a million receipts.",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 3, part 3: one big sort or three rows from an index
            "part": 2,
            "title": "With each box sorted by amount, LATERAL takes three and wins",
            "chips": ["Index on `(merchant_id, amount_minor DESC, payment_id)`", "`rows=3.00 loops=2500`",
                      "The same index slows the window down"],
            "callout": ["insight", "Rule", "A few rows from each large group and a matching index: LATERAL with LIMIT."],
            "show": ["box3", "box4", "box6", "leo", "ivy"],
            "links": hide(ALL),
            "beats": [
                {"say": "The large data set has 2,500 shops.",
                 "voice": "The large data set has two thousand five hundred shops.",
                 "mark": ["ivy"],
                 "notes": [["top", "930,826 payments, 2,500 shops", "plain"]]},
                {"say": "The window pours all receipts on one table and sorts them. That takes 405 to 556 ms.",
                 "voice": "The window pours all receipts on one table and sorts them. That takes four hundred five to five hundred fifty-six milliseconds.",
                 "mark": ["pile"], "add": ["pile"],
                 "notes": [["left", "external merge, Disk: 31000kB", "plain"]]},
                {"say": "LATERAL with no index searches the full table for each shop. For all shops, that is 3 to 4.5 minutes.",
                 "voice": "Lateral with no index searches the full table for each shop. For all shops, that is three to four and a half minutes.",
                 "mark": ["box4"], "move": [[B_I, "req", 0], [B_I, "back", 900, "back"]],
                 "notes": [["right", "no index: 3 to 4.5 minutes for 2,500 shops", "danger"]]},
                {"say": "Then Ivy keeps each box sorted by amount: an index. Each shop is now three receipts at the front.",
                 "mark": ["box4"], "set": {"box3": {"read": 3}, "box4": {"read": 3}},
                 "move": [[B_I, "back", 0, "back"]],
                 "notes": [["right", "with the index: 102, 56, 17 ms", "mint"]]},
                {"say": "The same index makes the window slower. Then support wants all payments, 20 a page.",
                 "voice": "The same index makes the window slower. Then support wants all payments, twenty a page.",
                 "mark": ["pile"],
                 "notes": [["left", "window with that index: 2.0 to 2.7 s", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: OFFSET reads each row it skips
            "part": 3,
            "title": "To reach page 5,001, Ivy counts 100,020 receipts from the front",
            "chips": ["`LIMIT 20 OFFSET 100000`", "OFFSET reads each row it skips",
                      "A new row shifts each page by one"],
            "show": ["all", "leo", "ivy"],
            "links": hide(SHOP),
            "beats": [
                {"say": "Leo's payments screen shows 20 a page, newest first. Ivy keeps all receipts in one box, by date.",
                 "voice": "Leo's payments screen shows twenty a page, newest first. Ivy keeps all receipts in one box, by date.",
                 "mark": ["all"],
                 "notes": [["top", "20 a page, newest first", "sand"]]},
                {"say": "For page 5,001, Ivy counts 100,020 receipts from the front.",
                 "voice": "For page five thousand and one, Ivy counts one hundred thousand and twenty receipts from the front.",
                 "mark": ["ivy"], "set": {"all": {"read": 8}}, "move": [[L_A, "req", 0], [A_I, "back", 700, "back"]],
                 "notes": [["left", "page 1: 0.02 to 0.05 ms, 5 buffers", "plain"]]},
                {"say": "Page 45,001 reads 900,020 rows and takes 299 to 318 ms.",
                 "voice": "Page forty-five thousand and one reads about nine hundred thousand rows and takes about three hundred milliseconds.",
                 "mark": ["all"], "set": {"all": {"read": 14}},
                 "notes": [["right", "page 45,001: 299 to 318 ms", "danger"]]},
                {"say": "Then a new receipt comes in at the front, and page 2 shows payment 33 again.",
                 "voice": "Then a new receipt comes in at the front, and page two shows payment thirty-three again.",
                 "mark": ["all"], "set": {"all": {"read": 0, "fresh": True}},
                 "notes": [["right", "a new payment: 33 shows two times", "danger"]]},
                {"say": "In the code, OFFSET reads each row that it skips. But Leo knows the last receipt that Leo saw.",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 5, part 5: keyset pagination; back to the first scene
            "part": 4,
            "title": "A bookmark after the last receipt makes each page cost the same",
            "chips": ["`WHERE (created_at, payment_id) < (:t, :id)`", "One index seek, then 20 entries",
                      "No page numbers, and a half pair skips rows"],
            "callout": ["warn", "Rule", "Compare the full pair, and keep ORDER BY, comparison and index in one order."],
            "show": ["all", "leo", "ivy"],
            "links": hide(SHOP),
            "set": {"all": {"fresh": True}},
            "beats": [
                {"say": "So Ivy puts a bookmark in the box after the last receipt she gave out. In the code, the bookmark is a cursor.",
                 "mark": ["all"], "set": {"all": {"bookmark": 5}},
                 "notes": [["top", "the cursor: created_at and payment_id", "sand"]]},
                {"say": "Ivy opens the box at the bookmark and takes the next 20. Page 5,001 now costs what page 1 costs.",
                 "voice": "Ivy opens the box at the bookmark and takes the next twenty. Page five thousand and one now costs what page one costs.",
                 "mark": ["ivy"], "set": {"all": {"bookmark": 5}}, "move": [[L_A, "req", 0], [A_I, "back", 700, "back"]],
                 "notes": [["left", "keyset: 5 buffers, 0.02 to 0.09 ms", "mint"]]},
                {"say": "A new receipt goes in at the front, and the bookmark does not move.",
                 "mark": ["all"], "set": {"all": {"bookmark": 6}},
                 "notes": [["right", "page 2 after 33: payments 32 to 28", "mint"]]},
                {"say": "Leo gives up page numbers: a bookmark moves one page at a time.",
                 "mark": ["leo"],
                 "notes": [["right", "created_at < :t alone skips ties", "danger"]]},
                {"say": "Each page is fast now, and the export misses nothing. Which list in your code uses OFFSET?",
                 "mark": ["all"],
                 "notes": [["top", "which list in your code uses OFFSET?", "mint"],
                           ["left", "page 5,001: 5 buffers, as page 1", "mint"], ["right", "no payment shows two times", "mint"]]},
            ],
        },
    ],
}
