"""The four figures of the page sql-08. The numbers are from brief/runs/sql-08/film.log."""
from fig2 import sequence, bars, compare, figure


def rows(after):
    def draw(s, x, y):
        R = [("row 19: 42", "stone"), ("row 20: 41 Pharmacy", "sky"), ("row 21: 40 Doctor", "mint"), ("row 22: 39", "stone")] if not after else \
            [("row 19: 41 Pharmacy", "sky"), ("row 20: 40 Doctor", "acc"), ("row 21: 39", "stone"), ("row 22: 38", "stone")]
        for i, (n, c) in enumerate(R): s.card(x + 50, y + 4 + i * 46 + (14 if i > 1 else 0), 220, 38, n, c)
        s.text(x + 160, y + 222, "page 2 starts at 39" if after else "page 2 starts at 40", "cap mute")
    return draw


L0 = ("Two versions of the list around the cut between page 1 and page 2. Before: row 20 is payment 41, and row 21 is payment 40, the doctor. "
      "After payment 55 left: row 20 is the doctor, and page 2 starts at payment 39.")
V0 = [("Before", rows(False)), ("Payment 55 left the list", rows(True))]
MOVES = figure("One row leaves page 1, and the doctor slips over the cut", "Rows 19 to 22 of the list. The space is the cut between page 1 and page 2.",
               compare(L0, 232, *V0), compare(L0, 232, *V0, wide=False), "From the run: `OFFSET 20` gives 40 first, and after the delete 39.")

P1 = [("App", "peach"), (("Payment service", "Service"), "sky"), ("PostgreSQL", "lilac")]
R1 = [("call", 0, 1, ("first page", "page 1")), ("call", 1, 2, ("LIMIT 20", "LIMIT 20")), ("reply", 2, 1, ("20 rows, last: 8:00, 41", "last: 41")), ("reply", 1, 0, ("rows and cursor", "rows, cursor")),
      ("note", 2, ("payment 55 leaves", "55 leaves"), "stone"), ("call", 0, 1, ("more, after (8:00, 41)", "after 41")), ("call*", 1, 2, ("(time, id) < (8:00, 41)", "< (8:00, 41)")), ("reply", 2, 1, ("40 Doctor, 39, 38 ...", "40, 39 ..."))]
L1 = ("Sequence with three parties. The app asks for the first page and gets 20 rows and a cursor, the last row with the time 8:00 and the number 41. "
      "Payment 55 leaves the list. The app asks for the rows after the cursor, and the first one is payment 40, the doctor.")
CURSOR = figure("The app sends the last row back, so a row that leaves changes nothing", "Two pages of the list, from the top to the bottom.",
                sequence(L1, P1, R1), sequence(L1, P1, R1, wide=False), "From the run with the row comparison, after the delete of payment 55.")

R2 = [("page 1", 20, "20", "mint"), ("page 50", 1000, "1,000", "sky"), ("page 5,000", 100000, "100,000", "peach")]
L2 = "Bar chart of the rows that the database reads for one page of 20 rows: page 1 reads 20, page 50 reads 1,000, and page 5,000 reads 100,000."
SKIP = figure("The database reads 100,000 rows to give the 20 rows of page 5,000", "Rows read for one page of 20 rows with `OFFSET`.",
              bars(R2, 100000, L2, 0), bars(R2, 100000, L2, 0, wide=False), "From `EXPLAIN ANALYZE` on 1,000,000 payments.")

R3 = [("window, no index", 646, "646 ms", "peach"), ("window, with index", 147, "147 ms", "stone"), ("LATERAL, with index", 18, "18 ms", "mint")]
L3 = "Bar chart of three ways to the three largest payments of 2,500 shops: a window with no index 646 milliseconds, a window with the index 147, LATERAL with the index 18."
TOP = figure("With the right index, LATERAL reads three rows for each shop", "Time for the three largest payments of 2,500 shops.",
             bars(R3, 646, L3, 0), bars(R3, 646, L3, 0, wide=False), "From `EXPLAIN ANALYZE`, the middle one of three runs. `LATERAL` with no index is not here: 70 seconds, calculated.")
