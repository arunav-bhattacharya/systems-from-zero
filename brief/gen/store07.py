"""Lesson store-07, the page of the film "The index is there, and nobody uses it" (brief/FILM.md). Run: python3 brief/gen/store07.py

The running example is the one of the film: the table `payments` with 10,000,000 rows, made by the first box. The lab and the drill use the
schema of the course (labs/sql). Each output is from a run with PostgreSQL 18 in Docker on a Mac (Apple M2 Max), 1 January 2027
(brief/runs/store-07), or from arithmetic, or from a source that the text names.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import store07_figs as F
from store07_parts import ANALOGY, sections
from store07_stage import STAGE
from store07_expect import EXPECT

lab = "labs/sql/src"
PG = "https://www.postgresql.org/docs/18/"
SOL = f"{lab}/solution/resources/sfz/store/l07/"
UP = "docker compose -f env/postgres.yml up -d --wait"
DB = "docker compose -f env/postgres.yml exec db psql -U sfz"
X = "EXPLAIN (ANALYZE, COSTS OFF)"
STATEMENT = "SELECT paid_at, amount FROM payments\nWHERE shop_id = 1000\n  AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01'\nORDER BY paid_at DESC;"


def psql(src):
    return {"lang": "postgresql", "title": "psql, database sfz", "src": src.strip() + "\n"}


def sql(path):      # a solution file of the lab, without its comment lines
    return "\n".join(l.split(" --")[0].rstrip() for l in (ROOT / path).read_text().splitlines() if not l.startswith("--") and l.split(" --")[0].strip()).strip() + "\n"


def data():         # the same tables as in brief/runs/store-07/data.sql, without its comment lines
    return "\n".join(l for l in (ROOT / "brief/runs/store-07/data.sql").read_text().splitlines() if not l.startswith("--"))


TRIES = {
 "make": {"title": "Make ten million payments, and look at the indexes", "minutes": 6,
  "steps": [f"Open a terminal in the `labs` folder. Start PostgreSQL 18 with `{UP}`. You need 5 GB of free disk.", f"Open the SQL console with `{DB}`.",
            "Run the box. The tables need about one minute.", "Find the three columns of `payments_customer_idx`. Keep this console open for all boxes."],
  "code": psql(data() + f"""
SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'payments';
SELECT count(*) AS payments, count(DISTINCT customer_id) AS customers
FROM payments
WHERE shop_id = 1000
  AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01';
""")},
 "plan": {"title": "Read two small plans", "minutes": 4,
  "steps": ["The first line only wakes up the console: the first question of a new console has some pages more.", "In the first plan, begin at `Index Scan`. Then read the step above it.",
            "In the second plan, find the two steps under `Nested Loop`. Add their pages."],
  "code": psql(f"""
SELECT count(*) FROM payments WHERE customer_id = 4241;
{X}
SELECT paid_at, amount FROM payments
WHERE customer_id = 4242 ORDER BY paid_at DESC;
{X}
SELECT p.paid_at, p.amount, s.name
FROM payments p JOIN shops s ON s.shop_id = p.shop_id
WHERE p.customer_id = 4242 AND p.paid_at >= '2026-06-01'
ORDER BY p.paid_at DESC;
""")},
 "slow": {"title": "Find the fault in the slow plan", "minutes": 4,
  "steps": ["The first plan is the statement of shop 1000. Multiply `rows` and `Rows Removed by Filter` by `loops`.", "`SET enable_seqscan = off` tells PostgreSQL to avoid a scan. This is only for a look, and not for a service.",
            "Guess the pages of the second plan: about 400, or thousands? `RESET` switches the scan on again."],
  "code": psql(f"""
{X}
{STATEMENT}
SET enable_seqscan = off;
{X}
{STATEMENT}
RESET enable_seqscan;
""")},
 "order": {"title": "Try both orders", "minutes": 4,
  "steps": ["The box makes the index with the date first, and then the one with the shop first. Each one needs some seconds.", "Before each plan, guess the pages.", "Look at `Index Cond` in both plans: do the words show which one is better?"],
  "code": psql(f"""
CREATE INDEX payments_day_shop ON payments (paid_at, shop_id);
{X}
{STATEMENT}
DROP INDEX payments_day_shop;
CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at);
{X}
{STATEMENT}
""")},
 "rich": {"title": "Save the trips, and index only the open ones", "minutes": 4,
  "steps": ["The box makes the index again with the amount in it. Find the new name of the step, and the pages.", "Then it makes two indexes for the open payments, one with all rows and one with few. Guess the two sizes."],
  "code": psql(f"""
DROP INDEX payments_shop_idx;
CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at)
  INCLUDE (amount);
{X}
{STATEMENT}
CREATE INDEX payments_status_idx ON payments (status, paid_at);
CREATE INDEX payments_open_idx ON payments (paid_at)
  WHERE status = 'open';
SELECT relname, pg_size_pretty(pg_relation_size(oid)) AS size
FROM pg_class
WHERE relname IN ('payments_shop_idx', 'payments_status_idx',
                  'payments_open_idx')
ORDER BY relname;
DROP INDEX payments_status_idx;
{X}
SELECT payment_no, paid_at, amount FROM payments
WHERE status = 'open' ORDER BY paid_at LIMIT 20;
""")},
 "ignored": {"title": "Four questions that do not use their index", "minutes": 5,
  "steps": ["Each column of this box has an index. Guess for each plan: `Index Cond` or `Filter`?", "For the email, the box makes the right index, and asks again."],
  "code": psql(f"""
{X}
SELECT name FROM customers
WHERE lower(email) = 'person4242@example.com';
CREATE INDEX customers_lower_idx ON customers (lower(email));
{X}
SELECT name FROM customers
WHERE lower(email) = 'person4242@example.com';
{X}
SELECT name FROM customers WHERE phone LIKE '%4242';
{X}
SELECT amount FROM payments WHERE payment_no = 4242424::numeric;
CREATE INDEX payments_amount_idx ON payments (amount);
{X}
SELECT payment_no, paid_at, amount FROM payments WHERE amount >= 5000;
""")},
 "price": {"title": "Pay for ten indexes, and find an unused one", "minutes": 5,
  "steps": ["The box puts one million payments into a table with one index, and then into a table with ten.", "`idx_scan` counts the uses of each index. Your numbers are different if you ran a box two times.",
            "At the end, the box removes all tables. Leave the console with `\\q`, and stop the database with `docker compose -f env/postgres.yml down`."],
  "code": psql("""
CREATE TABLE one (LIKE payments);
ALTER TABLE one ADD PRIMARY KEY (payment_no);
CREATE TABLE ten (LIKE payments);
ALTER TABLE ten ADD PRIMARY KEY (payment_no);
CREATE INDEX ON ten (customer_id, shop_id, paid_at);
CREATE INDEX ON ten (shop_id, paid_at) INCLUDE (amount);
CREATE INDEX ON ten (paid_at);
CREATE INDEX ON ten (amount);
CREATE INDEX ON ten (status, paid_at);
CREATE INDEX ON ten (shop_id, amount);
CREATE INDEX ON ten (shop_id, status);
CREATE INDEX ON ten (customer_id, paid_at);
CREATE INDEX ON ten (customer_id, amount);
\\timing on
INSERT INTO one SELECT * FROM payments LIMIT 1000000;
INSERT INTO ten SELECT * FROM payments LIMIT 1000000;
\\timing off
SELECT indexrelname, idx_scan FROM pg_stat_user_indexes
WHERE relname = 'payments' ORDER BY idx_scan;
DROP TABLE payments, shops, customers, one, ten;
""")},
}
for k, v in TRIES.items(): v["expect"] = EXPECT[k]

REFS = {
 "multi": [{"title": "PostgreSQL 18: Multicolumn indexes", "url": PG + "indexes-multicolumn.html", "kind": "docs"}],
 "explain": [{"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"},
             {"title": "PostgreSQL 18: Release notes (Buffers, Index Searches)", "url": "https://www.postgresql.org/docs/release/18.0/", "kind": "docs"}],
 "skip": [{"title": "PostgreSQL 18: Multicolumn indexes (skip scan)", "url": PG + "indexes-multicolumn.html", "kind": "docs"},
          {"title": "PostgreSQL 18: Query planning settings", "url": PG + "runtime-config-query.html", "kind": "docs"}],
 "rich": [{"title": "PostgreSQL 18: Index-only scans and covering indexes", "url": PG + "indexes-index-only-scans.html", "kind": "docs"},
          {"title": "PostgreSQL 18: Partial indexes", "url": PG + "indexes-partial.html", "kind": "docs"}],
 "ignored": [{"title": "PostgreSQL 18: Indexes on expressions", "url": PG + "indexes-expressional.html", "kind": "docs"},
             {"title": "PostgreSQL 18: Operator classes (text_pattern_ops)", "url": PG + "indexes-opclass.html", "kind": "docs"}],
 "price": [{"title": "PostgreSQL 18: CREATE INDEX (CONCURRENTLY)", "url": PG + "sql-createindex.html", "kind": "docs"},
           {"title": "PostgreSQL 18: The statistics views (pg_stat_user_indexes)", "url": PG + "monitoring-stats.html", "kind": "docs"},
           {"title": "PostgreSQL 18: Constraints (foreign keys)", "url": PG + "ddl-constraints.html", "kind": "docs"}],
}
FIGS = {"places": F.PLACES, "tree": F.TREE, "order": F.ORDER, "cover": F.COVER, "half": F.HALF, "price": F.PRICE}

L = {
 "id": "store-07",
 "format": 2,
 "title": "Indexes and reading EXPLAIN",
 "film": "store-07",
 "terminal": {"dir": "labs"},
 "minutes": 70,
 "lead": "A table has an index with the shop and the date in it, and the statement of one shop still reads the whole table. The plan of the query shows why, and how to repair it.",
 "goal": "By the end, you can read a plan from the bottom to the top and find the expensive step. You can put the columns of an index in the right order. You can also name four reasons why PostgreSQL does not use an index.",
 "before": [
  {"id": "store-04", "idea": "An index is a tree of pages. In an index on two columns, the first one decides which rows stand side by side."},
  {"id": "store-02", "idea": "A table is a file of 8 KB pages. The address of a row is its page and its slot."},
  {"id": "sql-05", "idea": "The plan of a query is the list of steps that the database takes."}
 ],
 "warmup": {
  "q": "An index has the columns `(customer_id, shop_id, paid_at)`. The table has 500,000 customers. A query asks for shop 1000 in December, and it names no customer. What does PostgreSQL do?",
  "options": ["It goes to shop 1000 in the index, because the shop is in it", "It reads the whole table, because the payments of this shop lie in all parts of the index",
              "It gives an error, because the first column is missing", "It sorts the index again by the shop"],
  "answer": 1,
  "why": "The index is sorted by the customer first. The 400 payments of the shop come from 400 customers, so they lie in 400 places. In the test, the plan was a scan of 222,272 pages. No error comes, and only the plan shows it."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "Your app gets slow after a release. First find the query: the extension `pg_stat_statements` has a line for each query, with its calls and its total time. Sort it by `total_exec_time`. Then ask for the plan of the first one with real values, from a large table. Look for `Rows Removed by Filter` and for many pages. In Java or Kotlin code, also look how the value is sent: `setLong` for a `bigint`, not `setBigDecimal`.",
 "mistake": "The usual mistake is an index with the right columns in the wrong order, such as `(paid_at, shop_id)` for one shop and one month. The plan says `Index Scan`, and it names both columns behind `Index Cond`. So it looks correct, but it reads 3,652 pages, and not 400. A table with few shops does not show it. Put the columns with `=` first, and judge an index by its pages.",
 "compare": {
  "title": "One statement, two orders of the same two columns",
  "a": {"label": "(paid_at, shop_id)", "lang": "text", "title": "the date first",
        "src": "Index Scan Backward using payments_day_shop\n  Index Cond: ((paid_at >= ...) AND\n    (paid_at < ...) AND (shop_id = 1000))\n  Index Searches: 1\n  Buffers: shared hit=3652\n\nreads 849,315 entries: all of December\nkeeps 400\n"},
  "b": {"label": "(shop_id, paid_at)", "lang": "text", "title": "the shop first",
        "src": "Bitmap Index Scan on payments_shop_idx\n  Index Cond: ((shop_id = 1000) AND\n    (paid_at >= ...) AND (paid_at < ...))\n  Index Searches: 1\n  Buffers: shared hit=5\n\nreads 400 entries: one shop, one month\nthen 395 pages of the table\n"},
  "note": "The two conditions name the same columns. Only the pages show the difference: 3,652 for the whole plan on the left, and 5 + 395 = 400 on the right."
 },
 "worked": {
  "title": "Choose an index for the open payments of one shop",
  "steps": [
   {"say": "Each shop sees its open payments, the oldest one first. Begin with the query, and mark the parts: two columns with `=`, one order, three columns to show.", "lang": "sql",
    "code": "SELECT payment_no, paid_at, amount FROM payments\nWHERE status = 'open' AND shop_id = 1000   -- two columns with =\nORDER BY paid_at;                          -- one order"},
   {"say": "Read the plan with the indexes that are there. PostgreSQL uses `payments_shop_idx` for the shop. But the status is not in this index, so it goes to the table for each of the 4,913 payments of the shop. It throws away 4,864 of them.", "lang": "text",
    "code": "Sort (actual time=100.571..100.573 rows=49.00 loops=1)\n  Sort Key: paid_at\n  Buffers: shared hit=232 read=4653\n  ->  Bitmap Heap Scan on payments\n          (... rows=49.00 loops=1)\n        Recheck Cond: (shop_id = 1000)\n        Filter: (status = 'open'::text)\n        Rows Removed by Filter: 4864"},
   {"say": "Choose the columns. The shop has `=`, so it comes first. The time is the order, so it comes next. The status always has the same value, so make it the condition of a partial index. The other two columns are only shown.", "lang": "sql",
    "code": "CREATE INDEX payments_shop_open_idx ON payments (shop_id, paid_at)\n    INCLUDE (payment_no, amount) WHERE status = 'open';"},
   {"say": "Read the plan again. No row is removed, and no `Sort` is left: 10 pages, and not 4,885. The new index is small, because only one of 100 payments is open.", "lang": "text",
    "code": "Index Only Scan using payments_shop_open_idx on payments\n    (actual time=0.005..0.012 rows=49.00 loops=1)\n  Index Cond: (shop_id = 1000)\n  Heap Fetches: 0\n  Buffers: shared hit=10\n\nsize of the index: 4864 kB"}
  ]
 },
 "lab": {
  "title": "Three indexes and one rewrite, checked by the plan",
  "minutes": 15,
  "needs": ["JDK 21", "Docker"],
  "files": [f"{lab}/main/resources/sfz/store/l07/merchant_month_index.sql", f"{lab}/main/resources/sfz/store/l07/payments_on_day.sql", f"{lab}/main/resources/sfz/store/l07/merchant_gross_index.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.store.l07.*'",
  "steps": [
   "With Docker running, run the tests from the `labs` folder. On the test Mac, 5 of the 7 tests failed.",
   "The lab has its own tables. A shop is called a merchant there, and the time of a payment is `created_at`. Read a failing test: it runs your file on 200,000 payments, and it prints the plan.",
   "Repair the order of the columns in `merchant_month_index.sql`: at most 40 pages, and no `Sort`.",
   "Write the condition of `payments_on_day.sql` again, so that an index on `created_at` can search it.",
   "Make `merchant_gross_index.sql` give an `Index Only Scan`. All 7 tests pass."
  ],
  "hints": [
   "The equal column first: `ON payments (merchant_id, created_at)`. Compare `Buffers` of the failing plan before and after.",
   "Use a range with an open end: `created_at >= timestamptz '2026-03-12 00:00+00' AND created_at < timestamptz '2026-03-13 00:00+00'`.",
   "The query reads `merchant_id`, `created_at`, `status` and `amount_minor`. Keep the first two in the order, and add `INCLUDE (status, amount_minor)`."
  ],
  "done_when": "All 7 tests in `IndexesTest` pass."
 },
 "drill": {
  "title": "Choose the index from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the query `payments_on_day` for 12 March, so that an index on `created_at` can search it. Then write the index that answers the monthly statement of a merchant with an `Index Only Scan`. Compare your text with the answer.",
  "answer": {"lang": "sql", "title": "reference answers", "src": sql(SOL + "payments_on_day.sql") + "\n" + sql(SOL + "merchant_gross_index.sql")}
 },
 "recap": [
  "Read a plan from the step furthest to the right, and go up. Each step gives its rows to the step above.",
  "Look at four numbers: rows, loops, removed rows and pages. Rows and removed rows count for one loop, so multiply them.",
  "Put the columns with `=` first, and then the range. The shop first needs 400 pages, and the date first needs 3,652.",
  "`INCLUDE` saves the trips to the table, and a partial index holds only the rows that you ask for.",
  "An index is ignored when its first column is missing, or a function hides the column. It is also ignored for the end of a value, and for half of the table."
 ],
 "quiz": [
  {"q": "A plan shows `Index Scan`, both columns of the query behind `Index Cond`, and `Buffers: shared hit=3652` for 400 rows. What does it tell you?",
   "options": ["The index is the best one, because all columns are in the condition", "The index works, but its order of columns makes the query read a long piece",
               "The index is not used", "The table needs `VACUUM`, because 3,652 pages are not clean"],
   "answer": 1,
   "why": "400 rows lie on at most 400 pages. All others are pages of the index with entries that do not fit. With the equal column first, the same statement needed 400 pages, and only 5 of them were index pages."},
  {"q": "A step shows `rows=133.33 loops=3` and `Rows Removed by Filter: 3333200`. How many rows did it read?",
   "options": ["3,333,333", "133", "About 10,000,000", "400"],
   "answer": 2,
   "why": "Both numbers are averages for one loop. So 3 x 133.33 = 400 rows come out, and 3 x 3,333,200 = 9,999,600 rows are thrown away. Together, this is the whole table."},
  {"q": "An `Index Only Scan` shows `Heap Fetches: 4000`. What is the most likely cause?",
   "options": ["A column is missing in the index", "Many rows changed, and `VACUUM` did not clean up after that",
               "The table has no primary key", "The index has the wrong order of columns"],
   "answer": 1,
   "why": "The index does not know if everybody can see a row version. So PostgreSQL goes to the table for each page that is not in the visibility map. `VACUUM` puts the page into this map, and a change takes it out."},
  {"q": "A Java service sends the number of a payment with `setBigDecimal`. The column `payment_no` is a `bigint` with an index. What happens?",
   "options": ["PostgreSQL uses the index, because the value is the same", "The query stops with an error",
               "PostgreSQL changes the type of the column in each row, and reads the whole table", "The driver changes the value to a `bigint` first"],
   "answer": 2,
   "why": "To compare a `bigint` with a `numeric`, PostgreSQL changes the `bigint`. This is the column. So the plan shows `Filter: ((payment_no)::numeric = ...)`, and it reads 222,272 pages and not 4."},
  {"q": "Why does a search through a second index in InnoDB go down two trees?",
   "options": ["InnoDB has two copies of each table", "The second index holds the primary key, and the row is in the leaves of the primary key",
               "InnoDB has no second index", "The second tree says which rows everybody can see"],
   "answer": 1,
   "why": "The table of InnoDB is a tree that is sorted by the primary key. An entry of another index holds this key. So the search goes down the second index, and then down the tree of the table.",
   "from": "store-04"}
 ],
 "terms": [
  {"term": "Plan", "plain": "The list of steps that the database takes for a query. `EXPLAIN` shows it."},
  {"term": "Seq Scan", "plain": "To read each page of a table and test each row (sequential scan)."},
  {"term": "Index Cond", "plain": "A condition that is tested on the entries of an index. The piece that is read is small only if the column order fits."},
  {"term": "Filter", "plain": "A condition that is tested after a row is read. The rows that fail are counted as removed."},
  {"term": "Buffers", "plain": "The count of 8 KB pages that a step used, with all steps below it."},
  {"term": "Covering index", "plain": "An index that holds all columns of a query, often with `INCLUDE`. The table is not read."},
  {"term": "Partial index", "plain": "An index with a `WHERE` condition. It holds only the rows that fit."},
  {"term": "Visibility map", "plain": "A small list beside a table: the pages whose rows everybody can see."}
 ],
 "explain_back": {
  "prompt": "A colleague made the index `(paid_at, shop_id)` for the statement of one shop and one month. The plan says `Index Scan`, and both columns are behind `Index Cond`. Explain why the statement still reads thousands of pages, and which index you suggest.",
  "answer": "The index is sorted by the time first. So December is one long piece with the payments of all shops, mixed. The database reads the whole piece, 849,315 entries, and keeps the 400 of this shop. This needs 3,652 pages. An index on `(shop_id, paid_at)` puts all payments of one shop side by side, in the order of the time. December is one short piece there, on 5 pages of the index. Then 395 pages of the table follow, or none, if `INCLUDE (amount)` puts the amount into the index. The condition looks the same in both plans, so compare the pages."
 },
 "deeper": {
  "minutes": 8,
  "body": "PostgreSQL chooses a plan by a guess of its work. With the normal settings, one page that is read in order counts as 1. One page out of order counts as 4 (`random_page_cost`). For the slow statement, the scan had the smaller guess: about 296,000, and 325,000 for the whole index.\n\nOn the test Mac, the real times were the other way around. The scan took 2.6 s, with a disk of 500 MB in a second. With the scan switched off, the statement took 0.3 s. But the operating system can still have the index in its own memory in such a run.\n\nMany teams set `random_page_cost = 1.1` for a disk with no moving parts. With this setting, PostgreSQL chose the index for the slow statement by itself, and it read all of it: 49,677 pages. So on your server, this fault can look like an `Index Scan`. The pages show it in both cases.\n\nThe guess of the number of rows comes from a sample that `ANALYZE` takes. When `EXPLAIN` guesses 10 rows and 10,000 come, the plan can be bad. The lesson on query optimization builds this up.\n\nA tree can search for equal values, ranges and the start of a text. It cannot find a word in the middle of a text, or the nearest shop on a map. The lesson on indexes for text, time and vectors has the indexes for such questions."
 },
 "sources": [
  {"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html"},
  {"title": "PostgreSQL 18: Multicolumn indexes", "url": PG + "indexes-multicolumn.html"},
  {"title": "PostgreSQL 18: Index-only scans and covering indexes", "url": PG + "indexes-index-only-scans.html"},
  {"title": "PostgreSQL 18: Partial indexes", "url": PG + "indexes-partial.html"},
  {"title": "MySQL 8.4: Clustered and secondary indexes", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html"}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/store-07.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
