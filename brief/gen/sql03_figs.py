"""The three figures of lesson sql-03 that came from its older page: the pairs of card 8, ON against WHERE, and the times of the join methods.
The times are from a run on a Mac (brief/retrofit/sql-03.md)."""
from fig2 import Svg, bars, compare, figure


def pairs(wide):
    lab_ = ("The join of the four payments of card 8 with the merchants. Payment 6 matches Blue Fern Cafe, payments 17 and "
            "18 both match Volt Electronics, and payment 33 matches Quick Bite. Volt Electronics appears in two result rows.")
    W = 700 if wide else 340
    lw, rw = (150, 200) if wide else (120, 170)
    lx, rx = (90, 700 - 90 - 200) if wide else (10, 340 - 10 - 170)
    s = Svg(W, 186, lab_)
    s.text(lx + lw / 2, 16, "payments of card 8" if wide else "card 8", "cap mute")
    s.text(rx + rw / 2, 16, "merchants", "cap mute")
    ys = [26, 66, 106, 146]
    for y, t in zip(ys, ["payment 6", "payment 17", "payment 18", "payment 33"]):
        s.card(lx, y, lw, 32, t, "peach")
    rows = {"Blue Fern Cafe": 26, "Volt Electronics": 86, "Quick Bite": 146}
    for t, y in rows.items():
        s.card(rx, y, rw, 32, t, "acc" if t.startswith("Volt") else "lilac")
    for y, t in zip(ys, ["Blue Fern Cafe", "Volt Electronics", "Volt Electronics", "Quick Bite"]):
        s.line(lx + lw + 4, y + 16, rx - 6, rows[t] + 16, "ln", True)
    return s.svg()


FIG0 = figure(
    "Two payments match Volt, so Volt comes back two times",
    "The four payments of card 8 and the merchant that each one matches. Each arrow is one result row.",
    pairs(True), pairs(False),
    "The inner join on the course database returned 4 rows for card 8. The 37 payments give 37 rows, one for each match.")


def outer(where):
    def draw(s, x, y):
        rows = [("1", "34"), ("2", "36"), ("3", "37"), ("4", "∅"), ("5", "35"), ("6", "∅"), ("7", "∅"), ("8", "∅")]
        for i, (mid, pid) in enumerate(rows):
            col, r = i % 2, i // 2
            cx, cy = x + 10 + col * 156, y + r * 40
            gone = where and pid == "∅"
            hue = "stone" if gone else "lilac"
            if where and mid == "4":
                hue = "acc"
            s.card(cx, cy, 144, 32, f"{mid}: {'dropped' if gone else pid}", hue)
    return draw


L1 = ("Two versions of the LEFT JOIN of merchants with their June payments. With the June condition in ON, all 8 merchants "
      "stay, and merchants 4, 6, 7 and 8 have NULL as the payment. With the condition in WHERE, merchants 4, 6, 7 and 8 are "
      "dropped, and 4 rows remain.")


V1 = [("June condition in ON: 8 rows", outer(False)), ("June condition in WHERE: 4 rows", outer(True))]


FIG1 = figure(
    "The June condition in WHERE drops the four merchants that the LEFT JOIN kept",
    "Each card is one merchant id and its June payment id, or ∅ when it has none.",
    compare(L1, 154, *V1), compare(L1, 154, *V1, wide=False),
    "Both queries ran on the course database. In WHERE, `NULL >= '2026-06-01'` is unknown, so the NULL rows go.")


def anti(nin):
    def draw(s, x, y):
        s.card(x + 40, y, 240, 34, "Kofi, customer 11", "peach")
        s.line(x + 160, y + 38, x + 160, y + 54, "ln", True)
        s.card(x + 10, y + 58, 300, 34, "11 <> NULL: unknown" if nin else "a row with customer_id = 11?", "stone")
        s.line(x + 160, y + 96, x + 160, y + 112, "ln", True)
        if nin:
            s.card(x + 40, y + 116, 240, 34, "unknown: Kofi dropped", "acc")
        else:
            s.card(x + 40, y + 116, 240, 34, "no row: Kofi kept", "mint")
    return draw


L2 = ("Two versions of the anti join for Kofi, customer 11. With NOT EXISTS, PostgreSQL asks if a row with customer_id 11 "
      "exists, finds none, and keeps Kofi. With NOT IN, the list includes NULL, 11 <> NULL is unknown, and Kofi is dropped.")


V2 = [("NOT EXISTS", anti(False)), ("NOT IN (list with 9 NULLs)", anti(True))]


FIG2 = figure(
    "One NULL in the NOT IN list makes the test unknown, so Kofi disappears",
    "One customer through the two anti joins, from the top to the bottom.",
    compare(L2, 152, *V2), compare(L2, 152, *V2, wide=False),
    "On the course database, NOT EXISTS returned customer 11 and NOT IN returned 0 rows. 9 of 23 accounts have a NULL customer_id.")


FIG3 = figure(
    "The plain loop takes 17 s, and each method of the planner takes under 0.2 s",
    "The median of three runs of each join method, in milliseconds, on the large data set.",
    bars([("plain nested loop", 17242, "17,242 ms", "stone"), ("loop with index", 172.9, "172.9 ms", "stone"),
          ("hash join, 1 core", 110.7, "110.7 ms", "mint"), ("hash join, 2 workers", 50.4, "50.4 ms", "mint")], 17242,
         "Bars: the plain nested loop takes 17,242 ms, the nested loop with an index 172.9 ms, the hash join on one core "
         "110.7 ms, and the hash join with two workers 50.4 ms.", 0),
    bars([("plain nested loop", 17242, "17,242", "stone"), ("loop with index", 172.9, "172.9", "stone"),
          ("hash join, 1 core", 110.7, "110.7", "mint"), ("hash join, 2 workers", 50.4, "50.4", "mint")], 17242,
         "Bars in milliseconds: 17,242, 172.9, 110.7 and 50.4.", 0, wide=False),
    "`EXPLAIN (ANALYZE, TIMING OFF)` on the test Mac, PostgreSQL 18.7. 17,242 ms against 110.7 ms is about 156 times.")
