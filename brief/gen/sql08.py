"""Lesson sql-08, the page of the film "Pages of a long list" (brief/FILM.md). Run: python3 brief/gen/sql08.py

The running example is the one of the film: the database `lists` (labs/env/postgres/lists.sql) with 60 payments of one person and 1,000,000 payments of all.
The lab and the drill use the course database `course`. Each output is from a run with PostgreSQL 18 on Linux, 31 December 2026 (brief/runs/sql-08),
or from arithmetic, or from a source that the text names.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import sql08_figs as F
from sql08_parts import ANALOGY, sections
from sql08_stage import STAGE

lab = "labs/sql/src"
PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
DB = "docker compose -f env/postgres.yml exec db psql -U sfz -d "


def psql(src):
    return {"lang": "postgresql", "title": "psql, database lists", "src": src.strip() + "\n"}


ORD = "ORDER BY paid_at DESC, id DESC"
TRIES = {
 "make": {"title": "Make the two lists", "minutes": 4,
  "steps": [f"Open a terminal in the `labs` folder. Start PostgreSQL 18 with `{UP}`.", f"Open the SQL console with `{DB}course`.", "Run the box. The file makes both tables in some seconds."],
  "code": psql(f"""
CREATE DATABASE lists;
\\c lists
\\i /seed/lists.sql
SELECT id, text, amount, paid_at FROM payments {ORD} LIMIT 3 OFFSET 18;
"""),
  "expect": "```text\n id |   text   | amount |        paid_at         \n----+----------+--------+------------------------\n 42 | Shop 7   |     59 | 2026-03-13 15:00:00+00\n 41 | Pharmacy |     12 | 2026-03-13 08:00:00+00\n 40 | Doctor   |     40 | 2026-03-13 08:00:00+00\n(3 rows)\n```\n\nThe pharmacy is row 20, and the doctor is row 21. Both have the same second."},
 "moves": {"title": "Lose a row, then see one two times", "minutes": 4,
  "steps": ["The first block removes the hotel payment, and then it asks for page 2.", "The second block adds a payment at the top. Guess the first row of page 2.", "Run the box. `ROLLBACK` puts the list back."],
  "code": psql(f"""
BEGIN;
DELETE FROM payments WHERE id = 55;
SELECT id, text FROM payments {ORD} LIMIT 3 OFFSET 20;
ROLLBACK;

BEGIN;
INSERT INTO payments VALUES (61, '2026-03-20 10:00+00', 'Shop 3', 8);
SELECT id, text FROM payments {ORD} LIMIT 3 OFFSET 20;
ROLLBACK;
"""),
  "expect": "```text\n 39 | Shop 4\n 38 | Shop 3\n 37 | Shop 2\n\n 41 | Pharmacy\n 40 | Doctor\n 39 | Shop 4\n```\n\nThe rows of both answers. In the first one, the doctor is missing. In the second one, the pharmacy comes again."},
 "cursor": {"title": "Ask for the rows after payment 41", "minutes": 4,
  "steps": ["The box removes the hotel payment again.", "The first query compares the time and the number. The second one compares only the time.", "Run the box, and find the query that loses the doctor."],
  "code": psql(f"""
BEGIN;
DELETE FROM payments WHERE id = 55;
SELECT id, text FROM payments WHERE (paid_at, id) < ('2026-03-13 08:00+00', 41) {ORD} LIMIT 3;
SELECT id, text FROM payments WHERE paid_at < '2026-03-13 08:00+00' {ORD} LIMIT 3;
ROLLBACK;
"""),
  "expect": "```text\n 40 | Doctor\n 39 | Shop 4\n 38 | Shop 3\n\n 39 | Shop 4\n 38 | Shop 3\n 37 | Shop 2\n```\n\nWith both columns, page 2 starts with the doctor. With the time alone, the doctor is lost, because the pharmacy has the same second."},
 "skip": {"title": "Count the rows that are read", "minutes": 4,
  "steps": ["The box asks for page 1 and for page 5,000.", "Find `rows=` in the line with `Index Only Scan`, and the time in the last line."],
  "code": psql(f"""
EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF) SELECT id, paid_at FROM all_payments {ORD} LIMIT 20;
EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF) SELECT id, paid_at FROM all_payments {ORD} LIMIT 20 OFFSET 99980;
"""),
  "expect": "```text\n   ->  Index Only Scan Backward using all_payments_time on all_payments (actual time=0.020..8.288 rows=100000.00 loops=1)\n Execution Time: 11.033 ms\n```\n\nTwo lines of the second plan. The first plan has `rows=20.00` and about 0.04 ms. Your times are different, and the number of rows is the same."},
 "index": {"title": "Page 5,000 with a cursor", "minutes": 4,
  "steps": ["The first query finds the last row of page 4,999.", "The second query asks for the rows after it.", "Run the box, and find `Index Cond` and the number of buffers. A buffer is one block of 8 KB."],
  "code": psql(f"""
SELECT paid_at, id FROM all_payments {ORD} LIMIT 1 OFFSET 99979;
EXPLAIN (ANALYZE, COSTS OFF) SELECT id, paid_at FROM all_payments
WHERE (paid_at, id) < ('2026-01-21 10:12:57+00', 900021) {ORD} LIMIT 20;
"""),
  "expect": "```text\n Limit (actual time=0.025..0.029 rows=20.00 loops=1)\n   Buffers: shared hit=4\n   ->  Index Only Scan Backward using all_payments_time on all_payments (actual time=0.024..0.026 rows=20.00 loops=1)\n         Index Cond: (ROW(paid_at, id) < ROW('2026-01-21 10:12:57+00'::timestamp with time zone, 900021))\n Execution Time: 0.076 ms\n```\n\nThe important lines. The plan reads 20 rows from 4 blocks, for a page that needs 100,000 rows with `OFFSET`."},
 "top": {"title": "The three largest payments of each shop", "minutes": 5,
  "steps": ["The first query has no index for the shop. It asks only for 20 shops.", "Then the box makes the index, and asks for all 2,500 shops.", "Compare `loops` and the time of both plans."],
  "code": psql("""
EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
SELECT s.shop_id, t.id, t.amount FROM generate_series(1, 20) AS s(shop_id)
CROSS JOIN LATERAL (SELECT id, amount FROM all_payments p WHERE p.shop_id = s.shop_id ORDER BY amount DESC, id LIMIT 3) t;

CREATE INDEX all_payments_shop ON all_payments (shop_id, amount DESC, id);
ANALYZE all_payments;
EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
SELECT s.shop_id, t.id, t.amount FROM generate_series(1, 2500) AS s(shop_id)
CROSS JOIN LATERAL (SELECT id, amount FROM all_payments p WHERE p.shop_id = s.shop_id ORDER BY amount DESC, id LIMIT 3) t;
"""),
  "expect": "```text\n               ->  Seq Scan on all_payments p (actual time=0.074..28.431 rows=402.95 loops=20)\n Execution Time: 590.279 ms\n         ->  Index Only Scan using all_payments_shop on all_payments p (actual time=0.006..0.006 rows=3.00 loops=2500)\n Execution Time: 18.414 ms\n```\n\nThe important lines. With no index, 20 shops take about 600 ms. With the index, 2,500 shops take about 18 ms."},
 "copy": {"title": "Copy a list in parts of 20", "minutes": 4,
  "steps": ["The box copies `payments` in three parts of 20 rows. Each part starts after the last row of the part before.", "After the first part, payment 55 leaves the list.", "Run it, and count the rows. Then remove the database."],
  "code": psql(f"""
CREATE TABLE copy AS SELECT * FROM payments {ORD} LIMIT 20;
DELETE FROM payments WHERE id = 55;
INSERT INTO copy SELECT * FROM payments WHERE (paid_at, id) < (SELECT paid_at, id FROM copy ORDER BY paid_at, id LIMIT 1) {ORD} LIMIT 20;
INSERT INTO copy SELECT * FROM payments WHERE (paid_at, id) < (SELECT paid_at, id FROM copy ORDER BY paid_at, id LIMIT 1) {ORD} LIMIT 20;
SELECT count(*), count(DISTINCT id) FROM copy;
\\c course
DROP DATABASE lists;
"""),
  "expect": "```text\n count | count \n-------+-------\n    60 |    60\n```\n\nAll 60 rows are in the copy, each one time. Payment 55 is there too, because it was in the first part before it left the list."},
}
REFS = {
 "limit": [{"title": "PostgreSQL 18: LIMIT and OFFSET", "url": PG + "queries-limit.html", "kind": "docs"}],
 "row": [{"title": "PostgreSQL 18: Row constructor comparison", "url": PG + "functions-comparisons.html#ROW-WISE-COMPARISON", "kind": "docs"}],
 "luke": [{"title": "Use The Index, Luke: Paging through results", "url": "https://use-the-index-luke.com/sql/partial-results/fetch-next-page", "kind": "read"}],
 "lateral": [{"title": "PostgreSQL 18: LATERAL subqueries", "url": PG + "queries-table-expressions.html#QUERIES-LATERAL", "kind": "docs"}],
}
FIGS = {"moves": F.MOVES, "cursor": F.CURSOR, "skip": F.SKIP, "top": F.TOP}

L = {
 "id": "sql-08",
 "format": 2,
 "title": "LATERAL joins, top-N per group and keyset pagination",
 "film": "sql-08",
 "terminal": {"dir": "labs"},
 "minutes": 65,
 "lead": "A payment is in the table, but on no page of the app. Each page looks complete. The app counts rows to find the next page, and the list moved while somebody was reading.",
 "goal": "By the end, you can cut a long list into pages and lose no row. You can also say why a high page with `OFFSET` is slow, and get the first rows of each group with `LATERAL`.",
 "before": [
  {"id": "sql-01", "idea": "Rows have no order until you write `ORDER BY`."},
  {"id": "sql-05", "idea": "`EXPLAIN` shows the plan of a query: which rows the database reads, and how."}
 ],
 "warmup": {
  "q": "An app shows a list with 20 rows for each page, with `LIMIT 20 OFFSET 20` for page 2. You read page 1, and one of its rows is deleted. Then you open page 2. What is wrong?",
  "options": ["Nothing, page 2 is the same as before", "Page 2 has only 19 rows", "One row comes two times", "One row is on no page"],
  "answer": 3,
  "why": "All rows after the deleted one move up by one. The old row 21 is row 20 now. `OFFSET 20` skips it, and page 1 is already on your screen without it. No error comes."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "You meet this in each list with a word such as more, next or page. Look at the address of the page: `page=7` or `offset=120` means that somebody counts. `after=` or `cursor=` means that somebody remembers. The APIs of GitHub, Slack and Stripe give you such a cursor. In Spring Data, `Pageable` uses `OFFSET`, and `ScrollPosition.keyset()` uses the last row.",
 "mistake": "The usual mistake is to copy a large table with `OFFSET` in a loop. In a test with some hundred rows, it is quick and right. In production, each part is slower than the one before, and a row that is deleted during the copy pushes another row over a cut. The copy has fewer rows, and no error tells you. Use the last row of each part as the start of the next one.",
 "compare": {
  "title": "Page 2 after payment 55 left the list",
  "a": {"label": "Count: the doctor is lost", "lang": "postgresql", "title": "OFFSET 20",
        "src": "SELECT id, text FROM payments\nORDER BY paid_at DESC, id DESC\nLIMIT 3 OFFSET 20;\n\n-- 39 | Shop 4\n-- 38 | Shop 3\n-- 37 | Shop 2\n"},
  "b": {"label": "Remember: the doctor is first", "lang": "postgresql", "title": "the rows after (8:00, 41)",
        "src": "SELECT id, text FROM payments\nWHERE (paid_at, id) < ('2026-03-13 08:00+00', 41)\nORDER BY paid_at DESC, id DESC\nLIMIT 3;\n\n-- 40 | Doctor\n-- 39 | Shop 4\n-- 38 | Shop 3\n"},
  "note": "Both are from the boxes of this page. The left query needs only the number of the page. The right one needs the last row, so the app must keep it or send it."
 },
 "worked": {
  "title": "Change a list from OFFSET to a cursor",
  "steps": [
   {"say": "Look at the order first. `paid_at` alone is not unique, because two payments can have the same second. Add the primary key.", "lang": "postgresql",
    "code": "ORDER BY paid_at DESC, id DESC"},
   {"say": "Make an index with the same columns. PostgreSQL can read it from both ends, so it needs no `DESC` here.", "lang": "postgresql",
    "code": "CREATE INDEX all_payments_time ON all_payments (paid_at, id);"},
   {"say": "Take the last row of a page as the cursor, and compare the full pair.", "lang": "postgresql",
    "code": "SELECT id, paid_at FROM all_payments\nWHERE (paid_at, id) < ('2026-01-21 10:12:57+00', 900021)\nORDER BY paid_at DESC, id DESC\nLIMIT 20;"},
   {"say": "Prove it with the plan. `Index Cond` means one way down, and `rows=20` means that nothing is thrown away.", "lang": "text",
    "code": "Index Only Scan Backward ... rows=20.00\n  Index Cond: (ROW(paid_at, id) < ROW('2026-01-21 10:12:57+00', 900021))\nExecution Time: 0.076 ms      (with OFFSET: 11 ms, rows=100000)"}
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
  "`OFFSET` counts rows from the top. When the list changes between two pages, a row is lost or comes two times.",
  "A cursor is the last row that somebody saw. The next page has the rows after it.",
  "Compare all columns of the order, `(paid_at, id) < (...)`, and end the order with a unique column.",
  "To skip a row, the database reads it. With a cursor and an index, each page costs the same.",
  "`LATERAL` asks a small question for each row on its left. It is quick only with an index for this question."
 ],
 "quiz": [
  {"q": "The shop screen must list each shop with its largest payment, also the shops with no payments. Which FROM clause does that?",
   "options": ["`merchants m CROSS JOIN LATERAL (... LIMIT 1) t`",
               "`(SELECT DISTINCT ON (merchant_id) ... FROM payments ORDER BY merchant_id, amount_minor DESC) t`",
               "`merchants m LEFT JOIN LATERAL (... LIMIT 1) t ON true`",
               "`merchants m JOIN (SELECT ... FROM payments ORDER BY amount_minor DESC LIMIT 1) t ON t.merchant_id = m.merchant_id`"],
   "answer": 2,
   "why": "LEFT JOIN LATERAL runs the subquery for each shop and keeps a shop with no rows. CROSS JOIN LATERAL drops it, and DISTINCT ON starts from payments, so it never sees it. The plain JOIN takes the one largest payment of all."},
  {"q": "A list shows 20 rows for each page with `OFFSET`. Between page 1 and page 2, two new rows come to the top. What does the reader see?",
   "options": ["Two rows are on no page", "The last two rows of page 1 are on page 2 again", "Page 2 has 22 rows", "An error, because the list changed"],
   "answer": 1,
   "why": "New rows at the top move all others down by two. So the rows 19 and 20 of page 1 are the rows 21 and 22 now, and page 2 starts with them. A row that leaves the list moves the others up, and then a row is on no page."},
  {"q": "A page ended with the payment at 10:00:00, id 500. The next page uses `WHERE created_at < '10:00:00'`. Payments 498 and 499 also have 10:00:00. What happens to them?",
   "options": ["Nobody sees them: the condition skips each row at 10:00:00", "They come first on the next page",
               "The query fails, because created_at is not unique", "They come on the next page in a random order"],
   "answer": 0,
   "why": "A comparison on the time alone treats the full second as shown. The query does not fail. `(created_at, payment_id) < ('10:00:00', 500)` keeps them, because for equal times it compares the ids."},
  {"q": "With no index, a window took about 0.6 s for all 2,500 shops. `LATERAL` with `LIMIT 3` took about 28 ms for each shop. Why is LATERAL slower?",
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
   "why": "In an earlier run on a Mac, the row comparison was an `Index Cond` and read 5 blocks. The `OR` form gave the same rows, but as a `Filter` it read 2,865 blocks, like `OFFSET`."}
 ],
 "terms": [
  {"term": "LIMIT", "plain": "How many rows a query gives back at most."},
  {"term": "OFFSET", "plain": "How many rows the database skips first. It still reads them."},
  {"term": "Cursor", "plain": "The values of the last row that somebody saw. The next page starts after it."},
  {"term": "Keyset pagination", "plain": "Pages that start after the last row, and not at a number."},
  {"term": "Row comparison", "plain": "`(a, b) < (x, y)`: first compare a with x. Only when they are equal, compare b with y."},
  {"term": "LATERAL", "plain": "A word before a small query in `FROM`. The query then runs one time for each row on its left."},
  {"term": "Top N for each group", "plain": "The first N rows of each group, such as the three largest payments of each shop."}
 ],
 "explain_back": {
  "prompt": "A nightly export copies 50 million rows of `ledger_entries`, 1,000 at a time, with `ORDER BY entry_id LIMIT 1000 OFFSET :n`. Each hour it gets slower, and sometimes it copies an entry twice. Explain both, and give the fix.",
  "answer": "OFFSET does not jump. To skip n rows, PostgreSQL reads them, so batch k reads about k times 1,000 entries and keeps only the last 1,000. The total work grows with the square of the number of batches, so each hour is slower. The copies come from rows that change during the export. OFFSET counts positions, so a deleted or a new row moves each later row by one place, and a batch can repeat or skip a row. The fix is keyset pagination: keep the last entry_id of each batch and ask for `WHERE entry_id > :last ORDER BY entry_id LIMIT 1000`. The primary key index lets each batch start with one seek, so each batch costs the same."
 },
 "deeper": {
  "minutes": 8,
  "body": "For only one row of each group, PostgreSQL has a short form. `SELECT DISTINCT ON (shop_id) ... ORDER BY shop_id, amount DESC, id` keeps the first row of each shop. The lab uses it.\n\nTo go back one page, turn the comparison and the order around: `(paid_at, id) > (...)` and `ORDER BY paid_at, id`. Then turn the 20 rows around in the app.\n\nA cursor does not freeze the list. When a row gets a new time and moves to a page that you saw, you do not see it again. If you need one fixed picture of all rows, read all of them in one transaction. The lessons on transactions show how."
 },
 "sources": [
  {"title": "PostgreSQL 18: Table expressions, LATERAL subqueries", "url": PG + "queries-table-expressions.html#QUERIES-LATERAL"},
  {"title": "PostgreSQL 18: LIMIT and OFFSET", "url": PG + "queries-limit.html"},
  {"title": "PostgreSQL 18: Row constructor comparison", "url": PG + "functions-comparisons.html#ROW-WISE-COMPARISON"},
  {"title": "PostgreSQL 18: SELECT (DISTINCT ON, FETCH ... WITH TIES)", "url": PG + "sql-select.html"},
  {"title": "Use The Index, Luke: Paging through results", "url": "https://use-the-index-luke.com/sql/partial-results/fetch-next-page"}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/sql-08.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
