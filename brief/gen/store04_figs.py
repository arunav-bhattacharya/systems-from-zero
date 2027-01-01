"""The five figures of the page store-04. The numbers are from brief/runs/store-04 (film.log, tree.log, price.log and boxes.log)."""
from fig2 import Svg, bars, compare, figure, flow, tw

# the search for 42 in 1 to 100: first, last, middle, answer (halves.sql)
LOOK = [(1, 100, 50, "too high"), (1, 49, 25, "too low"), (26, 49, 37, "too low"), (38, 49, 43, "too high"), (38, 42, 40, "too low"), (41, 42, 41, "too low"), (42, 42, 42, "found")]


def looks(wide):
    W, x0, w = (700, 90, 470) if wide else (340, 40, 190)
    s = Svg(W, 262, "The seven looks of a search by halves for 42 in the numbers 1 to 100. The part that is left gets smaller with each look: 1 to 100, 1 to 49, 26 to 49, 38 to 49, 38 to 42, 41 to 42, 42.")
    for i, (a, b, m, t) in enumerate(LOOK):
        y = 8 + i * 35
        s.text(8, y + 18, f"look {i + 1}" if wide else str(i + 1), "cap", "start")
        s.rect(x0, y + 4, w, 20, "bar stone", rx=3)
        s.rect(x0 + (a - 1) * w / 100, y + 4, (b - a + 1) * w / 100, 20, "bar " + ("acc" if i == 6 else "sky"), rx=3)
        s.text(W - 8, y + 18, f"{m}: {t}", "cap", "end")
    return s.svg()


LOOKS = figure("Each look leaves half of the rest", "The search for 42 in the numbers 1 to 100. The blue part is what is left before the look.",
               looks(True), looks(False), "From the run of the search. Ten million numbers need 24 looks at most.")


def page_wide():
    s = Svg(700, 120, "A leaf of the index, 8,192 bytes: a head of 24 bytes, a slot of 4 bytes for each entry, free room, the entries of 16 bytes each, and 16 bytes at the end with the links to the neighbours.")
    for x, w, t, sub, hue in [(10, 70, "head", "24 B", "stone"), (84, 150, "slots", "4 B each", "butter"), (238, 120, "free room", None, ""),
                              (362, 222, "entries", "16 B: number, address", "acc"), (588, 102, "links", "16 B", "stone")]:
        s.card(x, 10, w, 56, t, hue, sub=sub)
    s.text(350, 100, "(8,192 − 24 − 16) / (16 + 4) = 407 entries at most", "cap")
    return s.svg()


def page_phone():
    s = Svg(340, 300, "A leaf of the index from the top to the bottom: a head of 24 bytes, slots of 4 bytes, free room, entries of 16 bytes, and 16 bytes with the links.")
    for i, (t, sub, hue) in enumerate([("head", "24 B", "stone"), ("slots", "4 B for each entry", "butter"), ("free room", None, ""), ("entries", "16 B each: number, address", "acc"), ("links", "16 B: left and right leaf", "stone")]):
        s.card(20, 6 + i * 52, 300, 46, t, hue, sub=sub)
    s.text(170, 288, "8,152 / 20 = 407 entries at most", "cap")
    return s.svg()


PAGE = figure("407 entries of 20 bytes fit into one page of 8 KB", "The parts of one leaf of the index, from byte 0 to byte 8,192. Not to scale.",
              page_wide(), page_phone(), "From `page_header` and `bt_page_items` of leaf 11634. `CREATE INDEX` fills it to 90%.")

R = [(("Root, page 290", "Root, page 290"), ("to page 11405", "from 4157761: page 11405"), "lilac"), ("Page 11405", ("to page 11634", "from 4242307: page 11634"), "lilac"),
     ("Leaf 11634", ("to (178599,12)", "4242424: row (178599,12)"), "acc"), ("Table, slot 12", ("page 178599", "page 178599: shop 7"), "mint")]
L2 = "Four pages, one after the other: the root, page 290, leads to page 11405. This leads to the leaf 11634. The leaf has the number 4242424 and the address (178599,12). The last page is page 178599 of the table."
WAY = figure("Three pages of the index and one page of the table", "The way of payment 4242424. Each box is one page that the database reads.",
             flow(L2, R), flow(L2, R, wide=False), "From `bt_page_items` on the index of ten million numbers.")


def tree(s, x0, y0, width, levels, rowh=56, h=30):
    """Rows from the root down; each page is (label, [places of its pages in the next row], hue). The leaves are spread over the width."""
    need = lambda t: tw(t, "sm") + 14
    ws = [need(n[0]) for n in levels[-1]]; free = (width - sum(ws)) / (len(ws) - 1); xs, x = [], x0
    assert free >= 5, f"the leaves do not fit: {free:.0f}"
    for w in ws: xs.append(x + w / 2); x += w + free
    C = [xs]
    for row in reversed(levels[:-1]): C.insert(0, [sum(C[0][c] for c in n[1]) / len(n[1]) for n in row])
    for d, row in enumerate(levels):
        for (t, kids, hue), cx in zip(row, C[d]):
            y, w = y0 + d * rowh, need(t)
            for c in kids: s.line(cx, y + h, C[d + 1][c], y + rowh, "ln")
            s.card(cx - w / 2, y, w, h, t, hue, cls="sm")


def split(after):
    def draw(s, x, y):
        leaf = lambda *n: [(t, [], "lilac") for t in n]
        if after: tree(s, x + 2, y + 4, 316, [[("60", [0, 1], "acc")], [("25 40", [0, 1, 2], "sky"), ("80 100", [3, 4, 5], "sky")], leaf("10", "25", "40", "60", "80", "100")])
        else: tree(s, x + 2, y + 60, 316, [[("25 40 60 80", [0, 1, 2, 3, 4], "sky")], leaf("10", "25", "40", "60", "80")])
    return draw


L3 = "The small tree before and after the number 120. Before: one page with the signs 25, 40, 60 and 80 over five leaves. After: a new root with the sign 60 over two pages, 25 40 and 80 100, and six leaves."
V3 = [("Before 120: two levels", split(False)), ("After 120: three levels", split(True))]
SPLIT = figure("The sign in the middle goes up, and the tree gets a new root", "The small tree of the film, with four places in a page. Each leaf shows only its first number.",
               compare(L3, 156, *V3), compare(L3, 156, *V3, wide=False), "From a run of the finished lab code with four places in a page.")

R4 = [("no index", 1.0, "1.0 s", "mint"), ("one index", 4.9, "4.9 s", "sky"), ("two indexes", 8.2, "8.2 s", "peach")]
L4 = "Bar chart of the time to insert one million payments: with no index 1.0 seconds, with one index 4.9, with two indexes 8.2."
PRICE = figure("Each index makes the insert slower", "Time to insert 1,000,000 payments into an empty table.",
               bars(R4, 8.2, L4, 2), bars(R4, 8.2, L4, 2, wide=False), "The middle one of five runs on the test Mac. The times change a lot from run to run.")
