"""The six figures of the page store-07. The numbers are from brief/runs/store-07 (film.log, price.log and boxes.log)."""
from fig2 import Svg, bars, compare, figure

# six entries of an index: customer, shop, day of December
ROWS = [(1, 7, 10), (1, 1000, 12), (2, 30, 3), (2, 1000, 20), (3, 12, 15), (3, 1000, 5)]


def entries(s, x, y, rows, heads, mark):
    """A list of entries in a box of 320 units. Shop 1000 is the coloured part; mark = this list has the accent."""
    cols = [x + 62, x + 168, x + 268][:len(heads)] if len(heads) == 3 else [x + 92, x + 228]
    for c, h in zip(cols, heads): s.text(c, y + 12, h, "cap")
    hits = [i for i, r in enumerate(rows) if 1000 in r]
    if mark: s.rect(x + 4, y + 22 + hits[0] * 30, 312, 30 * len(hits) - 4, "bar acc", rx=4)
    for i, r in enumerate(rows):
        ry = y + 22 + i * 30
        if not (mark and i in hits): s.rect(x + 4, ry, 312, 26, "card " + ("peach" if i in hits else "stone"), rx=4)
        for c, v, h in zip(cols, r, heads): s.text(c, ry + 18, f"{v} December" if h == "day" else str(v), "lbl" + (" on-acc" if mark and i in hits else ""))


def places(wide):
    W = 700 if wide else 340
    s = Svg(W, 250, "Six entries of an index, sorted by the customer, then by the shop, then by the day. Customer 1: shop 7, shop 1000. Customer 2: shop 30, shop 1000. Customer 3: shop 12, shop 1000. So shop 1000 is in the lines 2, 4 and 6.")
    c = [34, 200, 380, 570] if wide else [24, 92, 172, 274]
    for x, h in zip(c, ["line", "customer", "shop", "day"]): s.text(x, 16, h, "cap")
    for i, (a, b, d) in enumerate(ROWS):
        y = 26 + i * 36
        s.rect(c[0] + (40 if wide else 20), y, W - c[0] - (56 if wide else 28), 30, "card " + ("acc" if i == 1 else "peach" if b == 1000 else "stone"), rx=4)
        on = " on-acc" if i == 1 else ""
        s.text(c[0], y + 20, str(i + 1), "lbl")
        for x, v in zip(c[1:], [a, b, f"{d} December" if wide else f"{d} Dec"]): s.text(x, y + 20, str(v), "lbl" + on)
    return s.svg()


PLACES = figure("The first column decides who stands side by side", "Six entries of the index `(customer_id, shop_id, paid_at)`. The coloured lines are shop 1000, and line 2 is the first one of them.",
                places(True), places(False), "An example for the head. In the real index, shop 1000 has 400 payments of December from 400 customers.")


def tree(wide):
    L = "The plan as a tree. At the top a Sort with 40 pages. Below it a Nested Loop with 40 pages, the sum of its two children: an Index Scan on payments with 13 pages, and an Index Scan on shops with 27 pages in 9 loops. The rows go from the bottom to the top."
    if wide:
        s = Svg(700, 208, L)
        s.card(240, 8, 220, 46, "Sort", "stone", sub="9 rows, 40 pages")
        s.card(240, 80, 220, 46, "Nested Loop", "acc", sub="40 pages = 13 + 27")
        s.card(70, 152, 250, 46, "Index Scan on payments", "lilac", sub="9 rows, 13 pages")
        s.card(380, 152, 250, 46, "Index Scan on shops", "lilac", sub="1 row, 9 loops, 27 pages")
        for a in [(350, 78, 350, 58), (195, 150, 300, 130), (505, 150, 400, 130)]: s.line(*a, "ln", True)
        s.text(600, 35, "the rows go up", "cap")
        return s.svg()
    s = Svg(340, 222, L)
    s.card(50, 6, 240, 46, "Sort", "stone", sub="9 rows, 40 pages")
    s.card(50, 76, 240, 46, "Nested Loop", "acc", sub="40 pages = 13 + 27")
    s.card(4, 146, 160, 46, "Scan: payments", "lilac", sub="9 rows, 13 pages")
    s.card(176, 146, 160, 46, "Scan: shops", "lilac", sub="9 loops, 27 pages")
    for a in [(170, 74, 170, 56), (84, 144, 130, 126), (256, 144, 210, 126)]: s.line(*a, "ln", True)
    s.text(170, 214, "the rows go up", "cap")
    return s.svg()


TREE = figure("A step also counts the pages of the steps below it", "The second plan of the box as a tree: the payments of customer 4242 since June, with the names of the shops.",
              tree(True), tree(False), "From the second run of the box. The numbers 13 and 27 are in the two lower steps, and the sum is in the two upper ones.")

two = sorted([(b, d) for _, b, d in ROWS], key=lambda r: r[1]); one = sorted(two)
VIEW = [("Sorted by the day", lambda s, x, y: entries(s, x, y, [(d, b) for b, d in two], ["day", "shop"], False)),
        ("Sorted by the shop", lambda s, x, y: entries(s, x, y, one, ["shop", "day"], True))]
L2 = "The same six entries in two orders. Sorted by the day, shop 1000 is in the lines 2, 4 and 6. Sorted by the shop, shop 1000 is one block at the end, and its days 5, 12 and 20 December are in order."
ORDER = figure("With the shop first, December of one shop is one block", "The same six entries without the customer. The coloured lines are shop 1000.",
               compare(L2, 204, *VIEW), compare(L2, 204, *VIEW, wide=False), "The entries of the figure above, without the customer.")

R4 = [("shop, date", 400, "400", "sky"), ("and the amount", 7, "7", "mint")]
L4 = "Bar chart of the pages for the statement: 400 with the index on shop and date, 7 when the amount is in the index too."
COVER = figure("With the amount in the index, 395 trips to the table are gone", "Pages of 8 KB that the statement uses, for two indexes.",
               bars(R4, 400, L4, 1), bars(R4, 400, L4, 1, wide=False), "From the plans of the film and of the box. The scan used 222,272 pages.")

R5 = [("scan", 2.5, "2.5 s", "mint"), ("index", 73.7, "73.7 s", "peach")]
L5 = "Bar chart of the time to read half of the table: 2.5 seconds with a scan, 73.7 seconds with the index on the amount."
HALF = figure("For half of the table, the scan is the quick way", "Time to read all payments of 50 euros or more: 5,052,316 of 10,000,000 rows.",
              bars(R5, 73.7, L5, 0), bars(R5, 73.7, L5, 0, wide=False), "One run each, with a disk of 500 MB in a second. For the second bar, the scan was switched off. An earlier run needed 79.6 s.")

R6 = [("1 index", 0.94, "0.9 s", "mint"), ("10 indexes", 19.0, "19.0 s", "peach")]
L6 = "Bar chart of the time to insert one million payments: 0.9 seconds with one index, 19.0 seconds with ten."
PRICE = figure("Ten indexes make the insert twenty times slower", "Time to insert 1,000,000 payments into an empty table.",
               bars(R6, 19.0, L6, 1), bars(R6, 19.0, L6, 1, wide=False), "The middle one of five runs on the test Mac: 0.9 to 1.0 s, and 17.2 to 23.1 s.")
