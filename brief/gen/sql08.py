"""Lesson sql-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql08.py

The running examples: the shop screen (each merchant with its three largest sales), Metro Transit (merchant 3) with
three tied rides of 2.75, and the support screen that lists payments newest first, 20 for each page. The data is the
course database `course` (labs/env/postgres.yml, PostgreSQL 18.7) and the schema `big` (labs/env/seed/load-big.sql,
1,000,478 payments at 2,500 merchants). Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/sql-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/sql/src"


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"
BIG = f"`{PSQL} -f /seed/load-big.sql`"

# ------------------------------------------------------------------ part 1
S0 = """Put `LATERAL` in front of a subquery in FROM when it must read a column of a table to its left. PostgreSQL then runs the subquery one time for each row of that table.

The company wants a shop screen: each merchant with its three largest succeeded payments. The first attempt puts a small query in FROM:

```sql
SELECT m.merchant_id, t.payment_id, t.amount_minor
FROM merchants m
CROSS JOIN (SELECT payment_id, amount_minor
            FROM payments p
            WHERE p.merchant_id = m.merchant_id AND p.status = 'succeeded'
            ORDER BY amount_minor DESC, payment_id
            LIMIT 3) AS t;
```

On the test Mac, PostgreSQL 18.7 rejected it:

```text
ERROR:  invalid reference to FROM-clause entry for table "m"
HINT:  To reference that table, you must mark this subquery with LATERAL.
```

The PostgreSQL docs explain why: without `LATERAL`, each subquery in FROM is evaluated on its own, so it cannot see `m`. A subquery in the SELECT list can see `m`, but it must return one value. With three payments it failed with `more than one row returned by a subquery used as an expression`.

Write `CROSS JOIN LATERAL (...)`. Now, for each merchant, PostgreSQL runs the subquery with that merchant's id and joins the merchant to the rows that come back. This is the correlated subquery of sql-05, but in FROM, so it can return many rows and many columns.

On the test Mac, the query returned 18 rows for 6 merchants. Paper Lantern Books (6) and Sunrise Grocers (8) were missing. Their runs returned no rows, and a CROSS JOIN drops a row with no partner. Two changes keep them:

1. Write `LEFT JOIN LATERAL (...) AS t ON true`. The payment columns are NULL for a shop with no sales.
2. `ON true` is there because LEFT JOIN needs an ON. The subquery already did the matching.

On the test Mac, the LEFT JOIN with `LIMIT 1` gave 8 rows, two of them with NULL.

A function in FROM can read earlier columns with or without the keyword. `CROSS JOIN LATERAL jsonb_array_elements_text(p.metadata -> 'risk' -> 'rules')` gives one row for each fraud rule of a payment. On the test Mac, that was 5 rows.

Next action: run the first query of the box, and read the HINT."""


def fig0(wide):
    return sequence(
        "Sequence with three parties: the merchants table sends merchant 1 to the LATERAL subquery, which returns three "
        "payment rows to the result. Merchant 6 returns no rows. CROSS JOIN drops merchant 6; LEFT JOIN keeps it with NULL.",
        [(("merchants m", "merchants"), "peach"), (("LATERAL subquery", "subquery"), "lilac"), ("result", "sky")],
        [("call", 0, 1, ("run with m = 1", "m = 1")), ("reply", 1, 2, ("3 rows: 7, 34, 14", "3 rows")),
         ("call", 0, 1, ("run with m = 6", "m = 6")), ("note", 1, ("no rows", "no rows"), "stone"),
         ("call*", 1, 2, ("LEFT JOIN: 6 with NULL", "6, NULL"))],
        wide=wide)


FIG0 = figure(
    "LATERAL runs the subquery once for each merchant, with that merchant's id",
    "The order of the work for two of the eight merchants, from the top to the bottom.",
    fig0(True), fig0(False),
    "On the test Mac: CROSS JOIN LATERAL gave 18 rows for 6 merchants; LEFT JOIN LATERAL with LIMIT 1 gave all 8.")

TRY0 = psql("psql, database course", """
SELECT m.merchant_id, t.payment_id, t.amount_minor
FROM merchants m
CROSS JOIN (SELECT payment_id, amount_minor
            FROM payments p
            WHERE p.merchant_id = m.merchant_id AND p.status = 'succeeded'
            ORDER BY amount_minor DESC, payment_id
            LIMIT 3) AS t;

SELECT m.merchant_id, m.name, t.payment_id, t.amount_minor
FROM merchants m
CROSS JOIN LATERAL (SELECT payment_id, amount_minor
                    FROM payments p
                    WHERE p.merchant_id = m.merchant_id AND p.status = 'succeeded'
                    ORDER BY amount_minor DESC, payment_id
                    LIMIT 3) AS t
ORDER BY m.merchant_id, t.amount_minor DESC, t.payment_id;

SELECT m.merchant_id, m.name, t.payment_id, t.amount_minor
FROM merchants m
LEFT JOIN LATERAL (SELECT payment_id, amount_minor
                   FROM payments p
                   WHERE p.merchant_id = m.merchant_id AND p.status = 'succeeded'
                   ORDER BY amount_minor DESC, payment_id
                   LIMIT 1) AS t ON true
ORDER BY m.merchant_id;

SELECT p.payment_id, r.rule
FROM payments p
CROSS JOIN LATERAL jsonb_array_elements_text(p.metadata -> 'risk' -> 'rules') AS r (rule)
ORDER BY p.payment_id;
""")

# ------------------------------------------------------------------ part 2
S1 = """Decide what a tie means before you write a top three. Then choose `row_number`, `rank` or `WITH TIES`, and start from the table that has each group.

The shop screen is one case of top N per group: the newest payment of each card, the latest login of each customer. PostgreSQL gives three ways:

1. A window, from sql-06. Number the rows of each merchant with `row_number() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC, payment_id)`, and keep `place <= 3` one level up.
2. LATERAL with `LIMIT 3`, from the part before.
3. `DISTINCT ON (merchant_id)`, for N = 1. It keeps the first row of each merchant in the ORDER BY of the query.

The ORDER BY of a DISTINCT ON query must start with the DISTINCT ON columns. On the test Mac, an ORDER BY that started with `amount_minor` failed with `SELECT DISTINCT ON expressions must match initial ORDER BY expressions`. DISTINCT ON is PostgreSQL syntax, not standard SQL.

The three ways agree only on ties. Metro Transit (merchant 3) has one ride of 5.50 and three rides of 2.75. Its top three cut through the tie:

- `row_number` with `payment_id` as the tiebreak kept payments 32, 4 and 9, and dropped 26. Without the tiebreak, PostgreSQL chooses which 2.75 ride stays.
- `rank() <= 3` gives tied rows one place. On the test Mac, Metro Transit got 4 rows: place 1, then 2, 2, 2.
- `FETCH FIRST 3 ROWS WITH TIES` inside the LATERAL subquery kept the same 4 rows.

None of them warns you. Each one keeps the rows that come first.

The three ways also differ in which groups appear. The window and DISTINCT ON start from `payments`, so a merchant with no payments has no row to number. On the test Mac, DISTINCT ON gave 6 rows, not 8. LATERAL starts from `merchants`, and LEFT JOIN LATERAL keeps all 8. When the screen must list each shop, start from the shops.

On 37 payments, each way answers at once. The next part runs them on a million.

Next action: run the box, and find the 2.75 ride that the first query drops."""


def tie_fig(rank):
    def draw(s, x, y):
        rows = [("32", "550"), ("4", "275"), ("9", "275"), ("26", "275")]
        places = ["1", "2", "2", "2"] if rank else ["1", "2", "3", "4"]
        for i, (pid, amt) in enumerate(rows):
            cut = not rank and i == 3
            s.card(x + 50, y + i * 36, 150, 30, f"payment {pid}, {amt}", "acc" if cut else "lilac", "lbl sm")
            s.text(x + 244, y + i * 36 + 20, f"place {places[i]}", "cap", "middle")
        s.text(x + 160, y + 164, "kept 4 rows" if rank else "kept 3; 26 dropped", "lbl")
    return draw


L1 = ("Two versions of the top three of Metro Transit. With row_number and payment_id as the tiebreak, the places are "
      "1, 2, 3 and 4, so payment 26, a ride of 275, is dropped. With rank, the three rides of 275 share place 2, so "
      "all four rows are kept.")
V1 = [("row_number() <= 3", tie_fig(False)), ("rank() <= 3", tie_fig(True))]
FIG1 = figure(
    "row_number cuts through the tie at 275; rank keeps all three rides",
    "The succeeded payments of Metro Transit, largest first.",
    compare(L1, 172, *V1), compare(L1, 172, *V1, wide=False),
    "On the test Mac: the row_number query kept payments 32, 4 and 9; the rank query kept 32, 4, 9 and 26.")

TRY1 = psql("psql, database course", """
SELECT merchant_id, payment_id, amount_minor, place
FROM (SELECT merchant_id, payment_id, amount_minor,
             row_number() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC, payment_id) AS place
      FROM payments
      WHERE status = 'succeeded') AS ranked
WHERE place <= 3 AND merchant_id IN (3, 4)
ORDER BY merchant_id, place;

SELECT merchant_id, payment_id, amount_minor, place
FROM (SELECT merchant_id, payment_id, amount_minor,
             rank() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC) AS place
      FROM payments
      WHERE status = 'succeeded') AS ranked
WHERE place <= 3 AND merchant_id IN (3, 4)
ORDER BY merchant_id, place, payment_id;

SELECT DISTINCT ON (merchant_id) merchant_id, payment_id, amount_minor
FROM payments
WHERE status = 'succeeded'
ORDER BY merchant_id, amount_minor DESC, payment_id;
""")

# ------------------------------------------------------------------ part 3
S2 = """Use LATERAL with LIMIT when an index matches the ORDER BY of the subquery. With no such index, the window with its one sort is faster.

The large data set has 1,000,478 payments at 2,500 merchants. On the test Mac, 930,826 of them succeeded. The two ways do very different work:

- The window reads each succeeded payment and sorts all 930,826 by merchant and amount. Six runs took 405 to 556 ms, and one took 1,056 ms. The plan showed `Sort Method: external merge  Disk: 31000kB`: the sort was too big for memory.
- LATERAL with no index runs its subquery one time for each merchant. Each run reads the full table to find one merchant. For 20 merchants, three runs took 1.45 to 2.15 s, about 73 ms for each merchant. For all 2,500, that is 3 to 4.5 minutes (computed, not run).

An index changes LATERAL. An index keeps chosen columns in sorted order, each entry with a pointer to its row. Create one on `(merchant_id, amount_minor DESC, payment_id)`, the order of the subquery. Then "the three largest payments of merchant 1000" is one trip down the index and three entries.

`EXPLAIN ANALYZE` runs a query and prints its plan. With the index, the LATERAL plan was a Nested Loop over 2,500 merchants with an Index Scan inside, `rows=3.00 loops=2500`. Three runs took 102, 56 and 17 ms. It got faster as the index pages came into memory.

The same index made the window slower. PostgreSQL chose to read the full table through the index to skip the sort. Three runs took 2.0 to 2.7 s. An index read jumps to each row in index order. When a query reads each row anyway, one pass over the table and a sort is often faster.

A rule to start from:

1. A few rows from each large group, and an index that matches: LATERAL with LIMIT.
2. No such index, or most of each group: the window.
3. Before you decide, read the plan.

Next action: load the large data set, and run the box."""


def fig2(wide):
    return bars([("LATERAL + index", 56, "17–102 ms", "lilac"),
                 ("window, one sort", 430, "0.41–0.56 s", "stone"),
                 ("window + index", 2550, "2.0–2.7 s", "stone")],
                2800,
                "Bar chart of the time for the top three of each of 2,500 merchants on the test Mac: LATERAL with a "
                "matching index 17 to 102 ms; the window with one sort 0.41 to 0.56 s; the window read through the "
                "index 2.0 to 2.7 s. LATERAL with no index is not drawn: about 3 to 4.5 minutes.",
                0, wide)


FIG2 = figure(
    "With a matching index, LATERAL reads 3 entries for each shop and wins",
    "The top three of each of 2,500 merchants, three runs of each query. LATERAL with no index is off this scale: about 3 to 4.5 minutes.",
    fig2(True), fig2(False),
    "On the test Mac, PostgreSQL 18.7. The bar lengths use the middle run. Your times depend on the machine and on what is in memory.")

TRY2 = psql("psql, database course (large data set)", """
SET search_path = big, public;
\\timing on
SELECT count(*)
FROM (SELECT merchant_id, payment_id,
             row_number() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC, payment_id) AS place
      FROM payments
      WHERE status = 'succeeded') AS ranked
WHERE place <= 3;

SELECT count(*)
FROM merchants m
CROSS JOIN LATERAL (SELECT payment_id
                    FROM payments p
                    WHERE p.merchant_id = m.merchant_id AND p.status = 'succeeded'
                    ORDER BY amount_minor DESC, payment_id
                    LIMIT 3) AS t
WHERE m.merchant_id <= 20;

CREATE INDEX payments_merchant_amount_idx ON payments (merchant_id, amount_minor DESC, payment_id);

EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
SELECT m.merchant_id, t.payment_id, t.amount_minor
FROM merchants m
CROSS JOIN LATERAL (SELECT payment_id, amount_minor
                    FROM payments p
                    WHERE p.merchant_id = m.merchant_id AND p.status = 'succeeded'
                    ORDER BY amount_minor DESC, payment_id
                    LIMIT 3) AS t;

DROP INDEX payments_merchant_amount_idx;
\\timing off
RESET search_path;
""")

# ------------------------------------------------------------------ part 4 (the video "keyset-pagination" sits here)
S3 = """Do not page deep lists with OFFSET. To skip rows, PostgreSQL reads them, so the cost grows with the page number. The pages also shift when rows arrive.

The support staff have a screen that lists payments newest first, 20 for each page. The first query for a page uses LIMIT and OFFSET:

```sql
SELECT payment_id, created_at, amount_minor
FROM payments
ORDER BY created_at DESC, payment_id DESC
LIMIT 20 OFFSET 100000;          -- page 5,001
```

The PostgreSQL docs say that the rows skipped by OFFSET "still have to be computed inside the server". An index does not help here. It stores keys and pointers, not positions, so no entry says "I am number 100,001".

On the large data set, with an index on `(created_at, payment_id)`, three runs of each page gave:

| Page | Rows read | Buffers | Time |
|---|---|---|---|
| 1 | 20 | 5 | 0.02 to 0.05 ms |
| 5,001 | 100,020 | 2,865 | 20 to 26 ms |
| 45,001 | 900,020 | 25,691 | 299 to 318 ms |

A buffer is one 8 kB page of data. Each page returns 20 rows. Page 45,001 reads 45,001 times as many entries as page 1.

OFFSET is also wrong when rows change. On the small data, with 5 for each page, page 1 showed payments 37 to 33. Then a new payment arrived. Page 2, `OFFSET 5`, showed 33 again, because the new row moved each row down one place. A deleted row does the opposite: with payment 35 deleted, page 2 started at 31, and nobody saw 32. A nightly export that pages with OFFSET can copy a row twice or miss one, with no error.

The trap is easy to fall into. Page numbers look like OFFSET, and with a few hundred test rows each page is fast and nothing moves.

The screen already knows where the last page ended: the last row that it showed. The next part asks for the rows after it.

Next action: run the block of the box with BEGIN, and find the payment that page 2 shows a second time."""


def fig3(wide):
    return bars([("page 1", 20, "20", "lilac"),
                 ("page 5,001", 100020, "100,020", "lilac"),
                 ("page 45,001", 900020, "900,020", "lilac")],
                900020,
                "Bar chart of the index entries that OFFSET reads for one page of 20 rows: page 1 reads 20, page 5,001 "
                "reads 100,020 and page 45,001 reads 900,020.",
                1, wide)


FIG3 = figure(
    "OFFSET reads 100,020 entries to return the 20 rows of page 5,001",
    "Index entries read for one page of 20 rows, newest first, on 1,000,478 payments.",
    fig3(True), fig3(False),
    "From `EXPLAIN ANALYZE` on the test Mac: the `rows` of the Index Scan Backward. Page 5,001 read 2,865 buffers in 20 to 26 ms.")

TRY3 = psql("psql, database course", """
BEGIN;
SELECT payment_id, created_at FROM payments
ORDER BY created_at DESC, payment_id DESC
LIMIT 5;
INSERT INTO payments (payment_id, card_id, merchant_id, amount_minor, status, created_at)
VALUES (38, 1, 1, 999, 'succeeded', '2026-07-01 10:00+00');
SELECT payment_id, created_at FROM payments
ORDER BY created_at DESC, payment_id DESC
LIMIT 5 OFFSET 5;
ROLLBACK;

SET search_path = big, public;
CREATE INDEX payments_created_at_idx ON payments (created_at, payment_id);
EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, created_at, amount_minor
FROM payments
ORDER BY created_at DESC, payment_id DESC
LIMIT 20;
EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, created_at, amount_minor
FROM payments
ORDER BY created_at DESC, payment_id DESC
LIMIT 20 OFFSET 100000;
RESET search_path;
""")

# ------------------------------------------------------------------ part 5
S4 = """Keep the sort key of the last row as a cursor, and ask for the rows after it with a row comparison. Each page then costs the same.

```sql
SELECT payment_id, created_at, amount_minor
FROM payments
WHERE (created_at, payment_id) < (:last_created_at, :last_payment_id)
ORDER BY created_at DESC, payment_id DESC
LIMIT 20;
```

`(a, b) < (x, y)` is a row comparison. PostgreSQL compares the pairs from left to right and stops at the first pair that is not equal. So a row comes before the cursor if its time is earlier, or if the time is equal and its id is smaller. The list is newest first, so "before" in value is "after" on the screen.

This is keyset pagination, also called the seek method. On the test Mac, the cursor at the end of page 5,000 was `2026-09-28 00:21:42.29383+00` and 900050. The plan showed the comparison as an `Index Cond`: one trip down the index to the cursor, then 20 entries. Three runs read 5 buffers in 0.02 to 0.09 ms, the cost of page 1. New payments sort before the cursor, so they show up on page 1 and move nothing. On the small data, page 2 after payment 33 was 32 to 28, also after the new payment 38.

Three details make it correct:

1. The ORDER BY must be unique, so it ends with `payment_id`.
2. The WHERE must compare the full pair. `created_at < :t` alone skips each row that shares the cursor's time, with no error. The lab tests this with a tie.
3. The ORDER BY, the comparison and the index must use the same columns in the same direction.

Write the row comparison, not the long form. On the test Mac, `created_at < :t OR (created_at = :t AND payment_id < :id)` gave the same rows. But PostgreSQL 18.7 used it as a `Filter`: it read and threw away 100,000 entries and 2,865 buffers, like OFFSET.

You give up page numbers. A cursor moves one page at a time, so it cannot jump to page 4,000. For an endless scroll, an export or an API with a `next` token, that costs nothing. Send the cursor to the client as one opaque token, so that no client builds its own.

Next action: run the box, and compare where the condition appears in the two plans."""


def fig4(wide):
    return sequence(
        "Sequence with three parties: the app asks the API for payments; the API runs LIMIT 20 and gets 20 rows whose last "
        "row is 2026-09-28 00:21 and id 900050; the API sends the rows and a next token; the app sends the token back; "
        "the API runs the row comparison as one index seek and reads 5 buffers.",
        [("App", "peach"), ("API", "sky"), ("PostgreSQL", "lilac")],
        [("call", 0, 1, ("GET /payments", "GET")), ("call", 1, 2, ("ORDER BY ... LIMIT 20", "LIMIT 20")),
         ("reply", 2, 1, ("20 rows, last (t, 900050)", "20 rows")),
         ("reply", 1, 0, ("rows + next token", "rows, token")),
         ("call", 0, 1, ("GET ?after=token", "token")),
         ("call*", 1, 2, ("(created_at, id) < (t, 900050)", "(t, id) < cursor")),
         ("note", 2, ("Index Cond: 5 buffers", "5 buffers"), "stone")],
        wide=wide)


FIG4 = figure(
    "The cursor is the last row of the page, so the next page starts with one index seek",
    "Two page requests from an app, from the top to the bottom.",
    fig4(True), fig4(False),
    "On the test Mac, the next page after the cursor read 5 buffers in 0.02 to 0.09 ms, the same as page 1.")

TRY4 = psql("psql, database course (large data set, index from the part before)", """
SET search_path = big, public;
SELECT created_at AS last_at, payment_id AS last_id
FROM payments
ORDER BY created_at DESC, payment_id DESC
LIMIT 1 OFFSET 99999 \\gset
\\echo :last_at :last_id
EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, created_at, amount_minor
FROM payments
WHERE (created_at, payment_id) < (:'last_at', :last_id)
ORDER BY created_at DESC, payment_id DESC
LIMIT 20;
EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, created_at, amount_minor
FROM payments
WHERE created_at < :'last_at' OR (created_at = :'last_at' AND payment_id < :last_id)
ORDER BY created_at DESC, payment_id DESC
LIMIT 20;
DROP INDEX payments_created_at_idx;
RESET search_path;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-08",
 "format": 2,
 "title": "LATERAL joins, top-N per group and keyset pagination",
 "minutes": 65,
 "goal": "By the end, you can write a subquery that runs once for each row (LATERAL). You can get the top rows of each group three ways and say what each does with ties. You can page through a million rows so that page 5,001 costs the same as page 1.",
 "before": [
  {"id": "sql-05", "idea": "A correlated subquery reads a column of the outer row, so it runs again for each outer row."},
  {"id": "sql-06", "idea": "`row_number() OVER (PARTITION BY ...)` numbers the rows of each group, and a filter on it goes one query level up."}
 ],
 "warmup": {
  "q": "A table has 1,000,000 payments and an index on `(created_at, payment_id)`. Page 5,001 of 20 rows is `ORDER BY created_at DESC, payment_id DESC LIMIT 20 OFFSET 100000`. About how many index entries does PostgreSQL read?",
  "options": ["20: the index jumps to entry 100,001", "About 100,020", "All 1,000,000",
              "About 40: one trip down the index, then 20 entries"],
  "answer": 1,
  "why": "An index stores keys and pointers, not positions, so no entry 100,001 exists to jump to. OFFSET reads the first 100,000 entries and throws them away. On the test Mac, the plan showed `rows=100020.00` on the index scan. One trip down the index and 20 entries is the keyset cursor of the last part."
 },
 "sections": [
  {"h": "LATERAL: a subquery that runs once for each row", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: LATERAL subqueries", "url": PG + "queries-table-expressions.html#QUERIES-LATERAL", "kind": "docs"}],
   "try": {"title": "From an error to one row for each shop", "minutes": 4,
    "steps": [f"From the `labs` folder, start PostgreSQL: `{UP}`.",
              f"Open psql: `{PSQL}`. Run the first query, and read the HINT.",
              "Run the CROSS JOIN LATERAL query. Count the shops.",
              "Run the LEFT JOIN LATERAL query. Find the shops with empty columns.",
              "Run the last query: one row for each fraud rule."],
    "code": TRY0,
    "expect": "The first query fails with the HINT above. The CROSS JOIN LATERAL query (trimmed):\n\n```text\n merchant_id |       name        | payment_id | amount_minor\n-------------+-------------------+------------+--------------\n           1 | Northwind Grocers |          7 |         6120\n           1 | Northwind Grocers |         34 |         5875\n           1 | Northwind Grocers |         14 |         5310\n           2 | Blue Fern Cafe    |         25 |         2275\n...\n           7 | Quick Bite        |         21 |         1325\n(18 rows)\n```\n\nThe LEFT JOIN query gives 8 rows. Paper Lantern Books (6) and Sunrise Grocers (8) have empty payment columns. The rules query gives 5 rows: 3 velocity, 8 geo_mismatch, 15 velocity, 18 velocity, 31 geo_mismatch."}},
  {"h": "Top three per shop, three ways, and the ties", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: SELECT, DISTINCT ON and FETCH WITH TIES", "url": PG + "sql-select.html", "kind": "docs"}],
   "try": {"title": "Ties and missing shops", "minutes": 4,
    "steps": ["Run the window query for merchants 3 and 4. Find the 2.75 ride that is missing.",
              "Run the rank query. Count the rows of Metro Transit.",
              "Run the DISTINCT ON query. Then move `amount_minor DESC` to the front of its ORDER BY, and run it again."],
    "code": TRY1,
    "expect": "```text\n merchant_id | payment_id | amount_minor | place\n-------------+------------+--------------+-------\n           3 |         32 |          550 |     1\n           3 |          4 |          275 |     2\n           3 |          9 |          275 |     3\n           4 |          3 |       129900 |     1\n           4 |         31 |        75000 |     2\n           4 |          8 |        54999 |     3\n(6 rows)\n```\n\nPayment 26 is missing. The rank query gives 7 rows: Metro Transit has 32 in place 1 and 4, 9 and 26 in place 2. DISTINCT ON gives 6 rows: 7, 25, 32, 3, 23 and 33. With the ORDER BY changed, it fails with `SELECT DISTINCT ON expressions must match initial ORDER BY expressions`."}},
  {"h": "One big sort or three rows from an index", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"}],
   "try": {"title": "The window, LATERAL, and LATERAL with an index", "minutes": 6,
    "steps": [f"Load the large data set if you have not yet: {BIG}. On the test Mac, it took 65 s.",
              "Run the block. It times the window, then LATERAL for 20 merchants, then creates the index.",
              "In the plan, find `loops=2500` and the rows of each loop. Multiply them."],
    "code": TRY2,
    "expect": "From one run on the test Mac (your times differ):\n\n```text\n count\n-------\n  7500\nTime: 435.575 ms\n\n count\n-------\n    60\nTime: 2151.325 ms (00:02.151)\n\n Nested Loop (actual time=0.058..101.498 rows=7500.00 loops=1)\n   ->  Seq Scan on merchants m (actual time=0.008..0.555 rows=2500.00 loops=1)\n   ->  Limit (actual time=0.021..0.040 rows=3.00 loops=2500)\n         ->  Index Scan using payments_merchant_amount_idx on payments p (actual time=0.021..0.039 rows=3.00 loops=2500)\n Execution Time: 102.058 ms\n```\n\n3 rows times 2,500 loops: 7,500 index entries for 7,500 result rows. A second EXPLAIN is faster, because the index is then in memory."}},
  {"h": "OFFSET reads each row it skips", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: LIMIT and OFFSET", "url": PG + "queries-limit.html", "kind": "docs"}],
   "try": {"title": "A page that repeats, and a page that is slow", "minutes": 4,
    "steps": ["Run the block from BEGIN to ROLLBACK. ROLLBACK removes the new payment again.",
              f"With the large data set loaded ({BIG}), run the rest. It creates an index on `(created_at, payment_id)`. Keep the index for the next part.",
              "Compare `rows` on the Index Scan line and `Buffers` in the two plans."],
    "code": TRY3,
    "expect": "Page 1 is 37, 36, 35, 34, 33. After the insert, page 2 is 33, 32, 31, 30, 29: payment 33 again. On the large data set (plans trimmed):\n\n```text\n Limit (actual time=0.028..0.034 rows=20.00 loops=1)\n   Buffers: shared hit=2 read=3\n   ->  Index Scan Backward using payments_created_at_idx on payments (actual time=0.027..0.031 rows=20.00 loops=1)\n Execution Time: 0.047 ms\n\n Limit (actual time=26.376..26.382 rows=20.00 loops=1)\n   Buffers: shared hit=2163 read=702\n   ->  Index Scan Backward using payments_created_at_idx on payments (actual time=0.005..22.008 rows=100020.00 loops=1)\n Execution Time: 26.395 ms\n```\n\nBoth pages return 20 rows. Page 5,001 reads 100,020 entries and 2,865 buffers."}},
  {"h": "Keyset pagination: start after the last row", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Row constructor comparison", "url": PG + "functions-comparisons.html#ROW-WISE-COMPARISON", "kind": "docs"}],
   "try": {"title": "One seek against a filter", "minutes": 4,
    "steps": ["Use the large data set and the index from the part before.",
              "Run the first statement. `\\gset` keeps the last row of page 5,000 in `last_at` and `last_id`.",
              "Run the two plans. Find `Index Cond` and `Filter`, and compare the buffers."],
    "code": TRY4,
    "expect": "The cursor is `2026-09-28 00:21:42.29383+00 900050`. The load script makes the same rows on each run. Plans trimmed:\n\n```text\n Limit (actual time=0.023..0.034 rows=20.00 loops=1)\n   Buffers: shared hit=2 read=3\n   ->  Index Scan Backward using payments_created_at_idx on payments (actual time=0.022..0.031 rows=20.00 loops=1)\n         Index Cond: (ROW(created_at, payment_id) < ROW('2026-09-28 00:21:42.29383+00'::timestamp with time zone, 900050))\n Execution Time: 0.092 ms\n\n Limit (actual time=15.236..15.242 rows=20.00 loops=1)\n   Buffers: shared hit=2865\n   ->  Index Scan Backward using payments_created_at_idx on payments (actual time=15.234..15.238 rows=20.00 loops=1)\n         Filter: ((created_at < '2026-09-28 00:21:42.29383+00'::timestamp with time zone) OR ((created_at = '2026-09-28 00:21:42.29383+00'::timestamp with time zone) AND (payment_id < 900050)))\n         Rows Removed by Filter: 100000\n Execution Time: 15.260 ms\n```\n\nThe row comparison reads 5 buffers. The OR form reads 2,865, the same as OFFSET."}}
 ],
 "analogy": "Picture a shoebox of paper receipts, sorted by date, newest at the front. No receipt has a number on it. A friend asks for receipts 100,001 to 100,020. You count from the front, one receipt at a time: that is OFFSET.\n\nWhile you count, someone puts a new receipt at the front, and your count is off by one. \n\nNow put a bookmark in the box, just after the last receipt that you showed. Next time, open the box at the bookmark and take the next 20: that is the keyset cursor. A new receipt at the front does not move the bookmark. The picture breaks in one place. You find the bookmark at once, but in PostgreSQL that seek needs an index in the same order.",
 "in_your_world": "Each list endpoint of your services has this choice. An endpoint that takes `?page=5001` and turns it into OFFSET has the cost and the shifts of this lesson. An endpoint that returns a `next` token, or an export job that keeps the last id, is keyset. LATERAL is the SQL form of the loop that calls the database once for each order: one statement in place of N calls.",
 "mistake": "The usual mistake is a keyset cursor on the time alone: `WHERE created_at < :last_created_at`. In tests each payment has its own time, so it works. In a batch, many payments share one time, and each one after the cursor in that second is skipped, with no error. Put a unique column in the ORDER BY, compare the full pair `(created_at, payment_id) < (...)`, and build the index on the same columns.",
 "worked": {
  "title": "The shop screen in one statement: the latest sale and the June count",
  "steps": [
   {"say": "An app that loads the merchants, then asks for the latest sale of each, makes 1 + N round trips. That is 9 on the small data and 2,501 on the large. Move the loop body into a LEFT JOIN LATERAL. The `?` of the loop becomes `m.merchant_id`.", "lang": "sql",
    "code": "SELECT m.merchant_id, m.name, last.payment_id, last.created_at, n.payments_june\nFROM merchants m\nLEFT JOIN LATERAL (\n    SELECT p.payment_id, p.created_at\n    FROM payments p\n    WHERE p.merchant_id = m.merchant_id AND p.status = 'succeeded'\n    ORDER BY p.created_at DESC, p.payment_id DESC\n    LIMIT 1\n) AS last ON true"},
   {"say": "Add a second LATERAL for the June count. An aggregate with no GROUP BY always returns one row, 0 over no rows, so CROSS JOIN drops no merchant here.", "lang": "sql",
    "code": "CROSS JOIN LATERAL (\n    SELECT count(*) AS payments_june\n    FROM payments p\n    WHERE p.merchant_id = m.merchant_id AND p.status = 'succeeded'\n      AND p.created_at >= '2026-06-01' AND p.created_at < '2026-07-01'\n) AS n\nORDER BY m.merchant_id;"},
   {"say": "On the test Mac, the statement gave 8 rows, one for each merchant. The two shops with no sales show NULL and 0.", "lang": "text",
    "code": " merchant_id |        name         | payment_id |       created_at       | payments_june\n-------------+---------------------+------------+------------------------+---------------\n           1 | Northwind Grocers   |         34 | 2026-06-04 18:05:00+00 |             1\n           2 | Blue Fern Cafe      |         30 | 2026-05-09 08:20:00+00 |             0\n           3 | Metro Transit       |         32 | 2026-05-21 07:45:00+00 |             0\n           4 | Volt Electronics    |         31 | 2026-05-16 15:55:00+00 |             0\n           5 | Harbor Hotel        |         35 | 2026-06-12 21:30:00+00 |             1\n           6 | Paper Lantern Books |            |                        |             0\n           7 | Quick Bite          |         33 | 2026-05-28 12:40:00+00 |             0\n           8 | Sunrise Grocers     |            |                        |             0\n(8 rows)"}
  ]
 },
 "lab": {
  "title": "Three per shop, the latest login per customer, and the next page",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l08/top_payments_per_merchant.sql",
            f"{lab}/main/resources/sfz/sql/l08/latest_login.sql",
            f"{lab}/main/resources/sfz/sql/l08/payments_after_cursor.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts PostgreSQL 18 with the course data. On the test Mac, all 6 tests failed.",
   "Fix `top_payments_per_merchant.sql`: the top three of each merchant, and keep the merchants with none.",
   "Fix `latest_login.sql`: take the full latest row of each customer, not `max()` of each column.",
   "Fix `payments_after_cursor.sql`: the 5 payments after the cursor, with no OFFSET, and keep the rows that tie with its time.",
   "Run the tests until all 6 pass. Each second test adds rows first, so an answer typed by hand fails."
  ],
  "hints": [
   "`FROM merchants m LEFT JOIN LATERAL (SELECT ..., row_number() OVER (ORDER BY p.amount_minor DESC, p.payment_id) AS place FROM payments p WHERE p.merchant_id = m.merchant_id AND ... LIMIT 3) AS t ON true`.",
   "`SELECT DISTINCT ON (customer_id) customer_id, event_id, occurred_at, success, ip FROM login_events ORDER BY customer_id, occurred_at DESC, event_id DESC`.",
   "`CROSS JOIN page_cursor c WHERE (p.created_at, p.payment_id) < (c.created_at, c.payment_id)`, then the same ORDER BY and `LIMIT 5`."
  ],
  "done_when": "All 6 tests in `LateralAndPagingTest` pass."
 },
 "drill": {
  "title": "A keyset page for one card",
  "minutes": 4,
  "prompt": "Close the lab. Write the next page of the payments of card 8, newest first, 20 for each page. The page before ended with payment 18, made at 2026-03-12 16:42:10 UTC. Then write the index for it. On the test Mac, the answer has 2 rows: 17 and 6.",
  "answer": {"lang": "sql", "title": "card_page.sql",
             "src": "SELECT payment_id, created_at, amount_minor\nFROM payments\nWHERE card_id = 8\n  AND (created_at, payment_id) < (timestamptz '2026-03-12 16:42:10+00', 18)\nORDER BY created_at DESC, payment_id DESC\nLIMIT 20;\n-- 17 | 2026-03-12 16:40:00+00 | 18999\n--  6 | 2026-01-22 12:05:00+00 |  2150\n\n-- the equality column first, then the sort key in the same order\nCREATE INDEX payments_card_created_idx ON payments (card_id, created_at, payment_id);\n"}
 },
 "recap": [
  "LATERAL lets a subquery in FROM read the tables to its left; it runs once for each of their rows.",
  "CROSS JOIN LATERAL drops a row whose run returns nothing; LEFT JOIN LATERAL ... ON true keeps it with NULL.",
  "Top N per group: row_number one level up, LATERAL with LIMIT, or DISTINCT ON for one row. Decide the ties first.",
  "LATERAL with LIMIT is fast when an index matches its ORDER BY; with no such index, the window sort is faster.",
  "OFFSET reads each row that it skips, and its pages shift when rows change.",
  "Keyset pagination compares the full sort key of the last row, `(created_at, id) < (...)`, with a matching index."
 ],
 "quiz": [
  {"q": "The shop screen must list each shop with its largest payment, also the shops with no payments. Which FROM clause does that?",
   "options": ["`merchants m CROSS JOIN LATERAL (... LIMIT 1) t`",
               "`(SELECT DISTINCT ON (merchant_id) ... FROM payments ORDER BY merchant_id, amount_minor DESC) t`",
               "`merchants m LEFT JOIN LATERAL (... LIMIT 1) t ON true`",
               "`merchants m JOIN (SELECT ... FROM payments ORDER BY amount_minor DESC LIMIT 1) t ON t.merchant_id = m.merchant_id`"],
   "answer": 2,
   "why": "LEFT JOIN LATERAL runs the subquery for each shop and keeps a shop with no rows. CROSS JOIN LATERAL drops it, and DISTINCT ON starts from payments, so it never sees it. The plain JOIN takes the one largest payment of all."},
  {"q": "Which payment of each card does `SELECT DISTINCT ON (card_id) card_id, payment_id FROM payments ORDER BY card_id, created_at` return?",
   "options": ["The latest payment of the card", "The earliest payment of the card",
               "A payment that PostgreSQL chooses, because DISTINCT ON ignores ORDER BY", "None: the query fails"],
   "answer": 1,
   "why": "DISTINCT ON keeps the first row of each card in the ORDER BY, and `created_at` ascending puts the earliest first. For the latest, write `ORDER BY card_id, created_at DESC, payment_id DESC`."},
  {"q": "A page ended with the payment at 10:00:00, id 500. The next page uses `WHERE created_at < '10:00:00'`. Payments 498 and 499 also have 10:00:00. What happens to them?",
   "options": ["Nobody sees them: the condition skips each row at 10:00:00", "They come first on the next page",
               "The query fails, because created_at is not unique", "They come on the next page in a random order"],
   "answer": 0,
   "why": "A comparison on the time alone treats the full second as shown. The query does not fail. `(created_at, payment_id) < ('10:00:00', 500)` keeps them, because for equal times it compares the ids."},
  {"q": "With no index, the window took about 0.4 s for all shops. LATERAL with LIMIT 3 took about 73 ms for each shop. Why is LATERAL slower?",
   "options": ["LIMIT turns off the use of indexes",
               "The window reads the table one time; each LATERAL run reads the full table again",
               "LATERAL sorts each row two times", "The window uses more memory, so it is faster"],
   "answer": 1,
   "why": "With no index, each run of the subquery is a Seq Scan of the table for one merchant. That is the correlated subquery cost of sql-05 again. A matching index makes each run three index entries.",
   "from": "sql-05"},
  {"q": "With an index on `(created_at, payment_id)`, which condition does PostgreSQL 18.7 use as an Index Cond for the next page?",
   "options": ["`created_at < :t OR (created_at = :t AND payment_id < :id)`", "`OFFSET :n` with the same ORDER BY",
               "Both forms: they give the same plan", "`(created_at, payment_id) < (:t, :id)`"],
   "answer": 3,
   "why": "On the test Mac, the row comparison was an Index Cond and read 5 buffers. The OR form gave the same rows, but as a Filter it read 2,865 buffers, like OFFSET."}
 ],
 "terms": [
  {"term": "LATERAL", "plain": "A keyword that lets a subquery in FROM read the tables before it; it runs once for each of their rows."},
  {"term": "Top N per group", "plain": "The first N rows of each group in an order, such as the three largest payments of each shop."},
  {"term": "DISTINCT ON", "plain": "PostgreSQL syntax that keeps the first row, in the ORDER BY, of each set of rows with the same values."},
  {"term": "OFFSET", "plain": "Skips the first n rows of a result. PostgreSQL still reads the skipped rows."},
  {"term": "Keyset pagination", "plain": "Paging that keeps the sort key of the last row shown and asks for the rows after it. Also called the seek method."},
  {"term": "Cursor (in an API)", "plain": "The sort key of the last row, sent to the client as a token that it sends back for the next page."},
  {"term": "Row comparison", "plain": "`(a, b) < (x, y)`: compares the pairs from left to right and stops at the first pair that is not equal."}
 ],
 "explain_back": {
  "prompt": "A nightly export copies 50 million rows of `ledger_entries`, 1,000 at a time, with `ORDER BY entry_id LIMIT 1000 OFFSET :n`. Each hour it gets slower, and sometimes it copies an entry twice. Explain both, and give the fix.",
  "answer": "OFFSET does not jump. To skip n rows, PostgreSQL reads them, so batch k reads about k times 1,000 entries and keeps only the last 1,000. The total work grows with the square of the number of batches, so each hour is slower. The copies come from rows that change during the export. OFFSET counts positions, so a deleted or a new row moves each later row by one place, and a batch can repeat or skip a row. The fix is keyset pagination: keep the last entry_id of each batch and ask for `WHERE entry_id > :last ORDER BY entry_id LIMIT 1000`. The primary key index lets each batch start with one seek, so each batch costs the same."
 },
 "deeper": {
  "minutes": 8,
  "body": "LATERAL is not always a loop. When the subquery has no LIMIT and no aggregate, the planner can often turn it into a plain join. On the test Mac, `merchants m CROSS JOIN LATERAL (SELECT payment_id FROM payments p WHERE p.merchant_id = m.merchant_id)` got a Hash Join, with no loop. A Nested Loop with `loops` equal to the outer rows is the form that runs for each row.\n\nTo go back one page, flip both the comparison and the sort: `(created_at, payment_id) > (:first_created_at, :first_payment_id) ORDER BY created_at, payment_id LIMIT 20`, then reverse the 20 rows in the app.\n\nA total count, \"page 3 of 51,231\", is a separate cost. `count(*)` reads each row on each request, with any kind of paging. Most screens need \"more results\" and not an exact total.\n\nThe PostgreSQL docs on LIMIT also say that without a unique ORDER BY, different LIMIT and OFFSET values can give inconsistent results. That is the same tiebreak rule as the keyset cursor."
 },
 "sources": [
  {"title": "PostgreSQL 18: Table expressions, LATERAL subqueries", "url": PG + "queries-table-expressions.html#QUERIES-LATERAL"},
  {"title": "PostgreSQL 18: LIMIT and OFFSET", "url": PG + "queries-limit.html"},
  {"title": "PostgreSQL 18: Row constructor comparison", "url": PG + "functions-comparisons.html#ROW-WISE-COMPARISON"},
  {"title": "PostgreSQL 18: SELECT (DISTINCT ON, FETCH ... WITH TIES)", "url": PG + "sql-select.html"},
  {"title": "Use The Index, Luke: Paging through results", "url": "https://use-the-index-luke.com/sql/partial-results/fetch-next-page"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/sql08_stage.py)
from sql08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
