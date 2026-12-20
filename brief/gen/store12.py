"""Lesson store-12, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store12.py

The running example: 1,000,000 payments over 2,000 shops and 12 days (box 1), the view `daily_totals`, and the lab
demo labs/internals/src/demo/kotlin/sfz/store/l12/demo/ViewDemo.kt. Each number comes from a run on the test Mac
(Apple M2 Max, PostgreSQL 18.7 in the container of labs/env/postgres.yml, JDK 25) or from a source that the text
names. The runs are listed in brief/retrofit/store-12.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :internals:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def block(path, start):
    """A block of a lab file: the first line that starts with `start` (after its indent), to its closing brace."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith(start))
    pad = len(lines[i]) - len(lines[i].lstrip())
    j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith(" " * pad + "}") and len(lines[k]) - len(lines[k].lstrip()) == pad)
    return "\n".join(l[pad:] for l in lines[i:j + 1]) + "\n"


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


SOL = f"{lab}/solution/kotlin/sfz/store/l12/MaterializedView.kt"
DEMO = f"{lab}/demo/kotlin/sfz/store/l12/demo/ViewDemo.kt"
PG = "https://www.postgresql.org/docs/18/"
IVM = "https://github.com/sraoss/pg_ivm"
SNOW = "https://docs.snowflake.com/en/user-guide/dynamic-tables-refresh"
DBX = "https://docs.databricks.com/aws/en/optimizations/incremental-refresh"
RW = "https://docs.risingwave.com/reference/what-is-materialized-view"
MZ = "https://materialize.com/docs/concepts/views/"
PG_UP = "docker compose -f env/postgres.yml"

# ------------------------------------------------------------------ part 1
S0 = """Store the answer to a question that people ask again and again, and each read costs a few pages. That stored answer is a materialized view.

Each shop that takes card payments can open a page with its payments for each day: how many, and how much. The page asks PostgreSQL to group the payments of one shop by day.

In the box, `payments` has 1,000,000 rows over 2,000 shops and 12 days. On the test Mac, the question for shop 42 read all 7,356 pages of the table to keep 500 rows. It took 23.6 to 24.7 ms in four runs. An index on the shop cuts the pages. But the database still counts the same payments for each page load, all day.

So store the answer:

1. `CREATE MATERIALIZED VIEW daily_totals AS SELECT ...` runs the query one time and stores its rows in a real table.
2. You index that table and read it like any other.
3. `REFRESH MATERIALIZED VIEW daily_totals` runs the query again and replaces the rows.

On the test Mac, the build made 24,000 rows (2,000 shops times 12 days) in 181 to 193 ms over four runs. The same question then read 14 pages of the view and took 0.033 ms. A plain view (`CREATE VIEW`) stores nothing: PostgreSQL pastes its query into each statement that uses it.

A materialized view is a copy, as an index is a copy. An index copies rows in another order. A materialized view copies the result of a computation. Both make one kind of read cheap and cost work when the data changes.

The stored rows are a snapshot of one moment. The box inserts one payment for shop 42 on 1 October. The view still says 43 payments, not 44, until the refresh. Nothing tells the reader that the number is old. That is staleness. The rest of this lesson asks when to compute again, and how to change only what a new row changes.

Think of the whiteboard by the till of a café, with the takings of the day. The receipts are the table, the board is the view, and a full recount is a refresh.

Next action: run the box, and write how many pages you expect each question to read."""

def fig0(wide):
    return bars([("From the table", 7356, "7,356 pages", "stone"), ("From the view", 14, "14 pages", "mint")], 7600,
                "Bar chart of the pages read for the daily totals of shop 42: 7,356 from the table, 14 from the view.",
                1, wide=wide)

FIG0 = figure(
    "The view answers from 14 pages, not 7,356",
    "Pages read for the daily totals of shop 42, from `Buffers` in each plan.",
    fig0(True), fig0(False),
    "On the test Mac: 23.6 to 24.7 ms from the table, 0.033 ms from the view. The page counts are the same on each computer.")

TRY0 = psql("psql", r"""
DROP TABLE IF EXISTS payments CASCADE;
CREATE TABLE payments (id bigint PRIMARY KEY, merchant_id int, currency text,
                       amount_cents bigint, created_at timestamptz);
INSERT INTO payments
  SELECT g, 1 + (g * 7919) % 2000,
         (ARRAY['EUR','EUR','EUR','GBP','USD','SEK'])[1 + (g * 31) % 6],
         (g * 104729) % 100000,
         TIMESTAMPTZ '2026-10-01 00:00+00' + g * interval '1 second'
  FROM generate_series(1, 1000000::bigint) g;
VACUUM ANALYZE payments;
SET max_parallel_workers_per_gather = 0;

-- 1. the dashboard's question, straight from the table
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF)
SELECT (created_at AT TIME ZONE 'UTC')::date AS day, count(*) AS n, sum(amount_cents) AS sum_cents
FROM payments WHERE merchant_id = 42 GROUP BY 1 ORDER BY 1;

-- 2. store the answer for every merchant and day
\timing on
CREATE MATERIALIZED VIEW daily_totals AS
SELECT merchant_id, (created_at AT TIME ZONE 'UTC')::date AS day,
       count(*) AS n, sum(amount_cents) AS sum_cents
FROM payments GROUP BY 1, 2;
\timing off
CREATE INDEX ON daily_totals (merchant_id);
ANALYZE daily_totals;

-- 3. the same question, from the view
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF)
SELECT day, n, sum_cents FROM daily_totals WHERE merchant_id = 42 ORDER BY day;

-- 4. a new payment for merchant 42: the view doesn't see it until a refresh
INSERT INTO payments VALUES (1000001, 42, 'EUR', 99900, TIMESTAMPTZ '2026-10-01 12:00+00');
SELECT n, sum_cents FROM daily_totals WHERE merchant_id = 42 AND day = '2026-10-01';
\timing on
REFRESH MATERIALIZED VIEW daily_totals;
\timing off
SELECT n, sum_cents FROM daily_totals WHERE merchant_id = 42 AND day = '2026-10-01';
""")

# ------------------------------------------------------------------ part 2
S1 = """A refresh runs the full query each time, so its cost follows the size of the table, not the size of the change. A plain refresh also makes each reader of the view wait.

In the first box, one new payment made the refresh read all 1,000,001 payments and write all 24,000 rows. On the test Mac, a plain refresh took 181 to 204 ms in four runs, to change one number. Refresh each minute, and the database computes the same answer 1,440 times a day. Refresh each night, and the page can be one day old.

A plain refresh builds the new rows in a new file and swaps it in. While it runs, it holds an `ACCESS EXCLUSIVE` lock on the view, the strongest lock of PostgreSQL. Each `SELECT` on the view waits until the refresh ends. For a view that takes 20 minutes to compute, the page hangs for 20 minutes.

`REFRESH MATERIALIZED VIEW CONCURRENTLY` lets readers continue:

1. It computes the full new result into a temporary table.
2. It compares the new rows with the current rows.
3. It applies only the differences, under an `EXCLUSIVE` lock, which lets each `SELECT` run.

To match old rows with new rows, it needs a unique index on the view, on plain columns, with no `WHERE`. Without one, PostgreSQL refuses, and the box shows the error.

CONCURRENTLY does more work, not less: the full query, then the comparison. On the test Mac, with one payment changed, it took 282 to 292 ms in four runs, against 181 to 204 for the plain refresh. The PostgreSQL docs say that a plain refresh that changes many rows tends to use fewer resources. They also say that CONCURRENTLY may be faster when few rows change. Here, with one row changed, it was slower. It buys readers who never wait.

On the café board, a plain refresh turns the board to the wall during the recount. CONCURRENTLY counts on paper, then fixes the changed numbers.

So a full refresh hits two walls. The view is only as fresh as the last refresh, and each refresh pays for all the data. A refresh more often trades one wall for the other. The next part makes the work follow the change.

Next action: run the box, and write which lock you expect each refresh to hold."""

def fig1(wide):
    return sequence(
        "Sequence with three parties. A plain refresh takes the ACCESS EXCLUSIVE lock; a reader's SELECT waits until the "
        "refresh ends after 0.18 seconds. Then a concurrent refresh takes the EXCLUSIVE lock; a reader's SELECT gets the "
        "old rows at once, and the refresh ends after 0.29 seconds.",
        [("Reader", "sky"), (("daily_totals", "view"), "lilac"), ("Refresh", "mint")],
        [("call", 2, 1, ("plain: ACCESS EXCLUSIVE", "ACCESS EXCL.")),
         ("call", 0, 1, "SELECT"),
         ("note", 0, "waits", "stone"),
         ("reply", 2, 1, ("done after 0.18 s", "done, 0.18 s")),
         ("reply*", 1, 0, ("rows, after the wait", "rows, late")),
         ("call", 2, 1, ("CONCURRENTLY: EXCLUSIVE", "EXCLUSIVE")),
         ("call", 0, 1, "SELECT"),
         ("reply", 1, 0, ("old rows, at once", "old rows, now")),
         ("reply", 2, 1, ("done after 0.29 s", "done, 0.29 s"))],
        wide=wide)

FIG1 = figure(
    "Readers wait only for a plain refresh",
    "One reader and two refreshes of `daily_totals`, from the top to the bottom.",
    fig1(True), fig1(False),
    "Locks from `pg_locks` in the box. Times from four runs on the test Mac: 181 to 204 ms plain, 282 to 292 ms concurrent.")

TRY1 = psql("psql", r"""
-- 1. CONCURRENTLY needs a unique index to match old rows with new ones
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_totals;
CREATE UNIQUE INDEX daily_totals_key ON daily_totals (merchant_id, day);

-- 2. which lock does each kind of refresh hold while it runs?
BEGIN;
REFRESH MATERIALIZED VIEW daily_totals;
SELECT mode FROM pg_locks WHERE relation = 'daily_totals'::regclass AND granted;
ROLLBACK;
BEGIN;
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_totals;
SELECT mode FROM pg_locks WHERE relation = 'daily_totals'::regclass AND granted;
ROLLBACK;

-- 3. one changed payment, then each refresh, timed
UPDATE payments SET amount_cents = amount_cents + 100 WHERE id = 1000001;
\timing on
REFRESH MATERIALIZED VIEW daily_totals;
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_totals;
\timing off
""")

# ------------------------------------------------------------------ part 3 (the video "view-maintenance" sits here)
S2 = """Apply each change to the view as a small edit, and the work follows the change. A delete of a minimum is the case that breaks.

Take a view with the count, the sum and the smallest amount of each shop. A new payment changes only the row of its shop:

1. The count goes up by 1.
2. The sum goes up by the amount.
3. The minimum becomes the smaller of the old minimum and the amount.

Nothing in the table is read: the owner adds each sale to the board. The rule that turns a change of the input (a delta) into a change of the view is a delta rule. Incremental view maintenance (IVM) means a delta rule for each step of the query.

A delete mirrors an insert for count and sum: minus 1, minus the amount. When the count of a shop reaches 0, its row leaves the view. An average has no delta rule of its own, because one value cannot come out of an average without the count. So a maintained view stores sum and count, and divides on read.

MIN and MAX break the pattern. An insert compares. A delete of an amount above the minimum leaves the minimum. But a delete of the minimum itself leaves the view with no answer, because it never stored the next smallest amount. There are two ways out:

- Read the remaining payments of that shop again, through an index on the shop. pg_ivm, an extension for PostgreSQL, does this.
- Store more: each amount of each shop, sorted, with its count. Streaming databases take this way.

Joins are harder. In a view over `payments JOIN merchants`, a new payment needs its shop row, so the delta rule reads the other table through an index.

Deltas do not always win. The lab demo counts rows touched, so the numbers are the same on each computer. In the demo, 1,000 changes to 20,000 payments cost 1,402 rows as deltas, against 20,200,500 for a full refresh after each change. A batch that deleted 90% of the table cost 35,994 rows as deltas, with 498 rescans of a minimum. One full refresh at the end cost 2,200.

Next action: run the demo, and guess the winner of the 90% batch before you read it."""

def delpanel(min_case):
    def draw(s, x, y):
        s.card(x + 4, y, 312, 34, "shop 42: 1,250 and 300 left" if min_case else "shop 42: 1,250, 300, 150", "lilac")
        if min_case:
            s.card(x + 4, y + 46, 312, 46, "delete 150, the minimum", "stone", sub="the view has no next value")
            s.card(x + 4, y + 104, 312, 46, "read shop 42 again: min 300", "acc", sub="2 table rows, through an index")
        else:
            s.card(x + 4, y + 46, 312, 46, "delete 8,900: above the min", "stone", sub="count - 1, sum - 8,900")
            s.card(x + 4, y + 104, 312, 46, "min stays 150", "mint", sub="0 table rows read")
    return draw

def fig2(wide):
    return compare(
        "Two deletes for shop 42. Left: delete 8,900, above the minimum 150: count minus 1, sum minus 8,900, the minimum "
        "stays, and no table row is read. Right: delete 150, the minimum: the view has no next value, so it reads the 2 "
        "remaining rows of shop 42 through an index and finds 300.", 150,
        ("Delete above the min", delpanel(False)), ("Delete the min", delpanel(True)), wide=wide)

FIG2 = figure(
    "Only a delete of the minimum reads the table",
    "The view keeps count, sum and min for each shop. Two deletes for shop 42.",
    fig2(True), fig2(False),
    "The rules of `onDelete` in the lab. In the demo, 4 of 1,000 changes deleted a minimum, and the 90% batch made 498 rescans.")

# ------------------------------------------------------------------ part 4
S3 = """A data cube stores the totals for each combination of a few columns, with a total along each one. SQL writes it as `GROUP BY CUBE`, and a materialized view stores it.

A dimension is a column to group by: the day, the currency, the kind of shop. People want totals by each one, by each pair, by all three, and the grand total.

Picture the payments as a grid by day and currency, one cell for each pair. Add a total for each currency at the bottom, a total for each day at the right, and the grand total in the corner. That grid with its edges is a cube with two dimensions. Add a third column, and each face, edge and corner of the block holds totals.

`GROUP BY CUBE (day, currency, category)` asks for each grouping set of the three columns: each way to group by some of them. That makes 2 times 2 times 2 = 8 sets, from all three down to `()`, the grand total. A column that the set adds up shows as NULL. `GROUPING(day, currency, category)` gives a number whose bits say which columns are added up, so a real NULL and a total do not look the same.

On the test Mac, the box made 390 rows from the million payments:

1. 240 base cells: 12 days times 4 currencies times 5 kinds of shop.
2. 150 total cells: 48, 60 and 20 with one column added up, 12, 5 and 4 with two, and the grand total.

Each grouped question reads 1 to 4 rows. The SEK total from the cube, 8,333,300,000 cents, matches a scan of the table.

Cells multiply: 365 days, 2,000 shops and 4 currencies give up to 2.9 million base cells, and each new dimension multiplies again. A cube answers only questions about its dimensions. The share of money from payments over 500 euros needs the amount of each payment, and the cube added that into totals. So warehouses keep the raw rows, and use cubes to make common questions fast.

One new payment changes one cell at each of the 8 levels. Count and sum cells take the delta rules of the last part, and a minimum brings back its delete problem.

Next action: run the box, and write the number of cells at each level before you count."""

def cube(wide):
    W = 700 if wide else 340
    days, curs = ["1 Oct", "2 Oct", "3 Oct"], ["EUR", "GBP", "SEK"]
    lw = 60 if wide else 48
    cw = (W - lw - (44 if wide else 20) - 3 * 6) / 4 if not wide else (W - lw - 10 - 18 - 16) / 4
    s = Svg(W, 216, "A grid by day and currency. The inner 9 cells are the set (day, currency). A total column for each "
                    "day is the set (day). A total row for each currency is the set (currency). The corner is the grand "
                    "total, the set ().")
    head = curs + ["all"]
    for k, h in enumerate(head):
        s.text(lw + 10 + k * (cw + 6) + cw / 2, 18, h, "lbl")
    for r, d in enumerate(days + ["all"]):
        y = 30 + r * 46
        s.text(lw, y + 24, d, "lbl", "end")
        for k in range(4):
            last_r, last_c = r == 3, k == 3
            if last_r and last_c:
                txt, hue = "()", "acc"
            elif last_c:
                txt, hue = "(day)" if wide else "day", "sky"
            elif last_r:
                txt, hue = "(currency)" if wide else "cur", "sky"
            else:
                txt, hue = "(day, currency)" if wide else "d, c", "lilac"
            s.card(lw + 10 + k * (cw + 6), y, cw, 38, txt, hue)
    return s.svg()

FIG3 = figure(
    "CUBE adds a total to each row and column",
    "`GROUP BY CUBE (day, currency)`: four grouping sets in one result. Each cell names its set.",
    cube(True), cube(False),
    "Three days and three currencies for the drawing. The box has 12 days, 4 currencies and a third dimension: 390 rows.")

TRY3 = psql("psql", r"""
-- 1. a cube over three dimensions: day, currency and the merchant's category
CREATE MATERIALIZED VIEW sales_cube AS
SELECT (created_at AT TIME ZONE 'UTC')::date AS day, currency,
       (ARRAY['grocery','travel','fuel','online','retail'])[1 + merchant_id % 5] AS category,
       GROUPING((created_at AT TIME ZONE 'UTC')::date, currency,
                (ARRAY['grocery','travel','fuel','online','retail'])[1 + merchant_id % 5]) AS g,
       count(*) AS n, sum(amount_cents) AS sum_cents
FROM payments
GROUP BY CUBE (1, 2, 3);

-- 2. cells per level (g is a bitmask: 4 = day rolled up, 2 = currency, 1 = category)
SELECT g, count(*) AS cells FROM sales_cube GROUP BY g ORDER BY g;

-- 3. three questions, each one or a few rows of the cube
SELECT sum_cents FROM sales_cube WHERE g = 7;                                   -- grand total
SELECT currency, sum_cents FROM sales_cube WHERE g = 5 ORDER BY currency;       -- per currency, all days
SELECT n, sum_cents FROM sales_cube WHERE g = 2 AND day = '2026-10-05' AND category = 'travel';

-- 4. check one of them against the table
SELECT sum(amount_cents) FROM payments WHERE currency = 'SEK';
""")

# ------------------------------------------------------------------ part 5
S4 = """Each product that keeps views fresh chooses when to apply the deltas and which queries it can maintain. This part has no run; each fact comes from the docs of the product.

PostgreSQL 18 only computes the full answer again, with or without CONCURRENTLY.

The extension pg_ivm (version 1.17 of 18 October 2026, for PostgreSQL 13 to 19) adds views that maintain themselves. You make one with `pgivm.create_immv('name', 'SELECT ...')`. Triggers apply the deltas in the same transaction as the change. So the view is never stale, and each write to the table pays for it.

The extension handles joins, DISTINCT, and count, sum, avg, min and max. When a delete removes the min or max of a group, it computes that group again from the table, as the lab does. Window functions, HAVING, ORDER BY and UNION are among what it cannot maintain. Its README measures the trade on 10 million pgbench rows:

- An update with a plain materialized view: 9.052 ms.
- The same update with a view that maintains itself: 15.448 ms.
- `REFRESH MATERIALIZED VIEW`: 20,575.721 ms, about 20.6 s.

Cloud warehouses maintain views on a schedule. A Snowflake dynamic table is a query plus a target lag, which controls how often it refreshes. The docs give four modes:

1. INCREMENTAL reads only the data that changed since the last refresh.
2. FULL runs the full query again.
3. ADAPTIVE is incremental, but builds the table again when an incremental refresh costs much more.
4. AUTO, the default, picks ADAPTIVE or FULL one time, at creation, and does not look again.

The docs warn that incremental can be slower than full when a large part of the data changes: the crossover of the 90% batch. EXCEPT, INTERSECT and exact percentiles need FULL. Databricks refreshes its materialized views incrementally only on serverless compute. A cost analysis picks the cheaper of incremental and full for each refresh.

Streaming databases make IVM the whole product. RisingWave keeps its views current as data arrives, in Hummock, an LSM-tree store on object storage: the design of the lesson on LSM trees. Materialize keeps its materialized views in durable storage and serves indexes from memory. To keep a MIN under deletes, or a join, they keep state, and that state grows with the data.

Next action: name one total in your own work, and say which of these choices fits it."""

L = {
 "id": "store-12",
 "format": 2,
 "title": "Materialized views and data cubes",
 "minutes": 60,
 "goal": "By the end, you can say when a stored answer beats the query, and what a refresh costs. You can keep counts, sums and minimums right one change at a time, and say what a data cube answers.",
 "before": [
  {"id": "store-07", "idea": "An index is a copy of some columns in another order, so a lookup reads a few pages."},
  {"id": "store-11", "idea": "A column store scans one column fast, but it still reads all of it for each question."}
 ],
 "warmup": {
  "q": "A table keeps, for each shop, the count, the sum and the smallest of its payments. One payment is deleted. Which of the three can you correct without the other payments of the shop?",
  "options": ["All three: take the payment off each one", "Count and sum; the smallest too, unless the deleted payment was the smallest",
              "None: each delete means a full recount", "Only the count"],
  "answer": 1,
  "why": "The count goes down by 1 and the sum by the amount. The smallest stays when the deleted amount was larger. If the deleted payment was the smallest, nobody stored the next one, so the other payments must be read again."
 },
 "sections": [
  {"h": "Store the answer people keep asking for", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Materialized views", "url": PG + "rules-materializedviews.html", "kind": "docs"}],
   "try": {"title": "Store the answer, then watch it go stale", "minutes": 5,
    "steps": [f"From the `labs` folder, start PostgreSQL 18: `{PG_UP} up -d --wait`.",
              f"Open psql: `{PG_UP} exec db psql -U sfz`.",
              "Run the box. It makes 1,000,000 payments, asks the question, and builds the view.",
              "Before the insert, write what the view says for shop 42 after it and after the refresh."],
    "code": TRY0,
    "expect": "Shortened: the `Sort`, `I/O Timings` and `Planning` lines are left out.\n\n```text\n GroupAggregate (actual rows=12.00 loops=1)\n   Buffers: shared hit=7356\n         ->  Seq Scan on payments (actual rows=500.00 loops=1)\n               Filter: (merchant_id = 42)\n               Rows Removed by Filter: 999500\n Execution Time: 23.668 ms\n\nSELECT 24000\nTime: 184.820 ms\n\n Sort (actual rows=12.00 loops=1)\n   Buffers: shared hit=12 read=2\n   ->  Bitmap Heap Scan on daily_totals (actual rows=12.00 loops=1)\n         ->  Bitmap Index Scan on daily_totals_merchant_id_idx (actual rows=12.00 loops=1)\n Execution Time: 0.033 ms\n\nINSERT 0 1\n n  | sum_cents\n----+-----------\n 43 |   2182133\n\nREFRESH MATERIALIZED VIEW\nTime: 180.713 ms\n\n n  | sum_cents\n----+-----------\n 44 |   2282033\n```\n\nThe view said 43 after the insert: stale. The refresh computed all 24,000 rows again to change one. Times differ on each computer; page and row counts do not."}},
  {"h": "A refresh redoes all the work", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: REFRESH MATERIALIZED VIEW", "url": PG + "sql-refreshmaterializedview.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html", "kind": "docs"}],
   "try": {"title": "Two refreshes, two locks", "minutes": 4,
    "steps": ["In the same psql session, run the first two lines. Write the error that you expect first.",
              "Run part 2. Write which lock each refresh holds on the view, then read `pg_locks`.",
              "Run part 3. Guess which refresh is faster with one payment changed."],
    "code": TRY1,
    "expect": "Shortened: the `BEGIN` and `ROLLBACK` lines are left out.\n\n```text\nERROR:  cannot refresh materialized view \"public.daily_totals\" concurrently\nHINT:  Create a unique index with no WHERE clause on one or more columns of the materialized view.\nCREATE INDEX\n\n        mode\n---------------------\n ShareLock\n ExclusiveLock\n AccessExclusiveLock\n\n       mode\n------------------\n AccessShareLock\n RowExclusiveLock\n ExclusiveLock\n\nUPDATE 1\nREFRESH MATERIALIZED VIEW\nTime: 182.416 ms\nREFRESH MATERIALIZED VIEW\nTime: 282.182 ms\n```\n\nThe plain refresh holds `AccessExclusiveLock`, which blocks each reader. The concurrent one holds `ExclusiveLock`, which lets the `AccessShareLock` of readers through. It took longer: it ran the full query, then compared 24,000 old rows with 24,000 new rows."}},
  {"h": "Keep the answer right per change", "body": S2, "figure": FIG2,
   "refs": [{"title": "pg_ivm on GitHub: incremental view maintenance for PostgreSQL", "url": IVM, "kind": "docs"}],
   "try": {"title": "Count the work: deltas or refreshes", "minutes": 4,
    "steps": ["Read `ViewDemo.kt`. It applies 1,000 changes two ways, then deletes 90% of the table in one batch.",
              "Write the ratio of rows touched that you expect, and the winner of the batch.",
              "Run it from the `labs` folder with the command of the box. It needs no Docker."],
    "code": kt(DEMO, "sfz.store.l12.demo.ViewDemoKt"),
    "expect": "```text\nbase table: 20,000 payments over 200 merchants\n1,000 changes: 500 inserts, 500 deletes, 4 of them removed a merchant's minimum\n\nstrategy                            base rows read  view rows written\nfull recompute after every change       20,000,500            200,000\nincremental (delta rules)                      402              1,000\nincremental touched 1,402 rows: 0.007% of the recompute's 20,200,500\n\na batch deleting 18,000 payments (90% of the table):\n  incremental, one delta per change: 35,994 rows touched (498 min rescans)\n  one full recompute afterwards:     2,200 rows touched\n```\n\nThree runs on the test Mac gave the same output. Only 4 deletes read the table, about 100 rows each. In the batch, the minimum of each shop leaves again and again, so the view rescans shops 498 times."}},
  {"h": "A data cube stores each grouping", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: GROUPING SETS, CUBE and ROLLUP", "url": PG + "queries-table-expressions.html#QUERIES-GROUPING-SETS", "kind": "docs"}],
   "try": {"title": "Build a cube and read it", "minutes": 4,
    "steps": ["Write the number of cells that you expect at each level, and in total.",
              "Run the box in the same psql session. Compare the counts with your guess.",
              f"At the end of this lesson, stop and delete the database: `{PG_UP} down -v`."],
    "code": TRY3,
    "expect": "Shortened: the row-count lines are left out.\n\n```text\nSELECT 390\n g | cells\n---+-------\n 0 |   240\n 1 |    48\n 2 |    60\n 3 |    12\n 4 |    20\n 5 |     4\n 6 |     5\n 7 |     1\n\n  sum_cents\n-------------\n 49999600000\n\n currency |  sum_cents\n----------+-------------\n EUR      | 24999695271\n GBP      |  8333468243\n SEK      |  8333300000\n USD      |  8333136486\n\n   n   | sum_cents\n-------+-----------\n 17280 | 863963200\n\n    sum\n------------\n 8333300000\n```\n\nLevel 0 is 12 times 4 times 5 = 240 cells. The SEK total of the cube matches the scan. 17,280 travel payments on 5 October are one fifth of the 86,400 of that day."}},
  {"h": "Who keeps views fresh today", "body": S4,
   "no_figure": "Facts from the docs of five products, with no run. The mechanism is the delta rule of the figure above.",
   "refs": [{"title": "Snowflake: dynamic table refresh modes", "url": SNOW, "kind": "docs"},
            {"title": "Databricks: incremental refresh for materialized views", "url": DBX, "kind": "docs"},
            {"title": "RisingWave: what is a materialized view", "url": RW, "kind": "docs"},
            {"title": "Materialize: views, materialized views and indexes", "url": MZ, "kind": "docs"}]}
 ],
 "analogy": "Picture the whiteboard by the till of a café, with the takings of the day. A recount of all receipts to rewrite it is a refresh. The owner who adds each sale and takes off each refund is incremental maintenance. Then she adds a line, \"cheapest sale today: 1.20\", and that tea comes back for a refund. The takings are easy to fix. The cheapest sale is not, because the board never kept the second cheapest: the delete problem of MIN.",
 "in_your_world": "You meet materialized views behind each dashboard total and each \"updated 5 minutes ago\" line. In PostgreSQL, a nightly or hourly `REFRESH ... CONCURRENTLY` is the usual start. When the totals must be current, look at pg_ivm, or at a streaming view fed by the change log. Store sum and count, not averages, and show the time of the last refresh next to the numbers.",
 "mistake": "The usual mistake is to refresh more often each time somebody complains about old numbers. A plain refresh each minute of a query that takes 40 seconds leaves the page frozen most of the time. Use CONCURRENTLY so that readers do not wait. If the numbers must be fresher than the query time, maintain them by deltas.",
 "compare": {
  "title": "The same totals, refreshed on a schedule or kept by triggers",
  "a": {"label": "PostgreSQL 18: full refresh", "lang": "sql", "title": "a materialized view and a job",
        "src": "CREATE MATERIALIZED VIEW merchant_totals AS\nSELECT merchant_id, count(*) AS n, sum(amount_cents) AS sum_cents\nFROM payments GROUP BY merchant_id;\nCREATE UNIQUE INDEX ON merchant_totals (merchant_id);\n\n-- a job, every few minutes: reruns the whole query,\n-- then applies the differences while readers keep reading\nREFRESH MATERIALIZED VIEW CONCURRENTLY merchant_totals;"},
  "b": {"label": "pg_ivm: immediate maintenance", "lang": "sql", "title": "an IMMV",
        "src": "CREATE EXTENSION pg_ivm;\nSELECT pgivm.create_immv('merchant_totals_ivm',\n  'SELECT merchant_id, count(*) AS n, sum(amount_cents) AS sum_cents\n   FROM payments GROUP BY merchant_id');\n\n-- no job: triggers on payments apply each INSERT, UPDATE\n-- and DELETE to the view in the same transaction"},
  "note": "Both hold the same rows. The first is old between refreshes, and its cost grows with the table. The second is never old, and each write to `payments` pays for it. The pg_ivm side is not run here: the PostgreSQL image of the course does not include the extension. It follows the pg_ivm README."
 },
 "worked": {
  "title": "Keep a view right by hand with delta rules",
  "steps": [
   {"say": "The view keeps count, sum and minimum for each shop. Start from two shops.", "lang": "text",
    "code": "merchant  count  sum     min\nM-0042    3      10,450  300     payments 1,250, 300, 8,900\nM-0007    1      4,000   4,000"},
   {"say": "Insert payment 9 for M-0042, amount 150. Only the row of M-0042 changes, from the new row alone.", "lang": "text",
    "code": "count 3 + 1 = 4\nsum   10,450 + 150 = 10,600\nmin   min(300, 150) = 150\nwork: 0 table rows read, 1 view row written"},
   {"say": "Delete payment 3, amount 8,900. It is above the minimum, so the minimum stays.", "lang": "text",
    "code": "count 4 - 1 = 3\nsum   10,600 - 8,900 = 1,700\nmin   8,900 > 150: still 150\nwork: 0 table rows read, 1 view row written"},
   {"say": "Delete payment 9, amount 150: the minimum. The view reads the remaining rows of M-0042 through an index.", "lang": "text",
    "code": "count 3 - 1 = 2\nsum   1,700 - 150 = 1,550\nmin   150 was the min: rescan M-0042 -> 1,250 and 300 -> 300\nwork: 2 table rows read, 1 view row written"},
   {"say": "Delete payment 4, the only one of M-0007. Its count reaches 0, so its row leaves the view.", "lang": "text",
    "code": "M-0007: count 1 - 1 = 0 -> delete the view row\ntotal work for 4 changes: 2 table rows read, 4 view rows written"}
  ]
 },
 "lab": {
  "title": "Keep a view right with delta rules",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l12/MaterializedView.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l12.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 10 tests failed.",
   "Read `Payment`, `Totals`, `Work` and `PaymentTable`. Write `fullRecompute`: one `Totals` for each shop.",
   "Write `onInsert` in `IncrementalView`: count + 1, sum + amount, the smaller minimum, or a new row.",
   "Write `onDelete`: subtract, remove the row at count 0, and rescan the shop when its minimum leaves.",
   "Write `MinTracker`: a sorted map from each amount to its count. Run the tests until all 10 pass."
  ],
  "hints": [
   "Count `work.viewRowsWritten++` one time for each change, in both functions. The cost tests depend on it.",
   "`onDelete` runs after the table applied the delete, so `table.rowsOf(p.merchant, work)` gives the remaining rows. Check `t.count == 1L` first.",
   "`MinTracker`: `counts.merge(v, 1, Int::plus)` to add. To remove, store count - 1, or remove the key at count 1. `min` is `counts.firstKey()`."
  ],
  "done_when": "All 10 tests in `MaterializedViewTest` pass."
 },
 "drill": {
  "title": "Write onDelete from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `onDelete(p)` for a view of count, sum and min for each shop. It runs after the table applied the delete. Then say how many grouping sets `GROUP BY CUBE (a, b, c, d)` makes.",
  "answer": {"lang": "kotlin", "src": block(SOL, "fun onDelete(") + "\n// CUBE (a, b, c, d): 2 x 2 x 2 x 2 = 16 grouping sets, from (a, b, c, d) down to ().\n"}
 },
 "recap": [
  "A materialized view stores the result of a query: the shop question read 14 pages, not 7,356.",
  "A refresh runs the full query, so its cost follows the table. A plain refresh blocks readers; CONCURRENTLY does not, and costs more.",
  "Delta rules keep count and sum with no table read. A delete of the minimum needs the table or more stored state.",
  "Deltas win for few changes: 1,402 rows against 20 million. For a 90% batch, one full refresh won.",
  "A data cube stores all 2 to the n grouping sets of its dimensions, and answers nothing else.",
  "pg_ivm maintains views in the same transaction; Snowflake and Databricks refresh on a schedule; streaming databases keep state."
 ],
 "quiz": [
  {"q": "A view keeps the count, sum and average of each shop, one change at a time. Which of them does it store?",
   "options": ["All three, so a read needs no arithmetic", "Count and sum; the average is sum / count on read",
               "Only the average, the number on the page", "Sum and average; the count is sum / average"],
   "answer": 1,
   "why": "Count and sum each have a delta rule: an insert adds, a delete subtracts. An average has none, because a value cannot come out of it without the count. Sum / average fails when the average is 0."},
  {"q": "A page reads a view whose query takes 15 minutes. During each hourly plain refresh, the page hangs. What does `REFRESH MATERIALIZED VIEW CONCURRENTLY` change?",
   "options": ["The refresh takes about one minute, because it reads only changed rows", "Nothing, unless the view is also UNLOGGED",
               "Readers see the old rows during the refresh, which takes at least as long", "The view stays right between refreshes"],
   "answer": 2,
   "why": "CONCURRENTLY takes an EXCLUSIVE lock, which lets reads run. It still runs the full query, then compares old and new rows, so it costs more work. On the test Mac it took 282 to 292 ms against 181 to 204."},
  {"q": "A maintained view is `payments JOIN merchants ON m.id = p.merchant_id`. Each new payment needs its shop row. What keeps that delta cheap?",
   "options": ["An index on `merchants.id`, so each delta is one lookup", "More `work_mem`, so the join runs in memory",
               "A unique index on the view", "Nothing: a delta never reads other tables"],
   "answer": 0,
   "why": "The delta of a new payment is that payment joined with `merchants`. With a B+tree on the join key, that is a few page reads. Without it, each insert reads all of `merchants`. A unique index on the view is what CONCURRENTLY needs.",
   "from": "store-07"},
  {"q": "A view keeps `min(amount)` for each shop, one change at a time, with no extra state. Which change makes it read the table?",
   "options": ["An insert smaller than the current minimum", "The first payment of a new shop",
               "A delete above the minimum of the shop", "A delete of the minimum, while the shop has other payments"],
   "answer": 3,
   "why": "Inserts compare with the stored minimum. A larger delete cannot change it. A delete of the minimum leaves no next value in the view. In the lab demo, 4 of 1,000 changes did this."},
  {"q": "A view stores `GROUP BY CUBE (day, currency, category)` with count and sum. Which question can it not answer?",
   "options": ["Total SEK payments on 5 October, for all categories", "The share of money from payments over 500 euros",
               "The number of payments in each category", "The grand total"],
   "answer": 1,
   "why": "A cube answers questions about its dimensions. The amount of one payment is not a dimension: the cube added it into totals. That needs the raw rows."}
 ],
 "terms": [
  {"term": "Materialized view", "plain": "A stored query result that you index and read like a table."},
  {"term": "Staleness", "plain": "How far a view is behind its tables. Between refreshes, readers see old answers."},
  {"term": "Incremental view maintenance (IVM)", "plain": "Keeping a view right by applying each change, not by computing it again."},
  {"term": "Delta rule", "plain": "The rule that turns a change of an input row into a change of the view."},
  {"term": "Data cube", "plain": "Totals for each combination of a few dimensions, with a total along each one."},
  {"term": "Grouping set", "plain": "One way to group inside a GROUP BY. CUBE lists all 2 to the n of them."},
  {"term": "Target lag", "plain": "In Snowflake, the setting that controls how often a dynamic table refreshes."}
 ],
 "explain_back": {
  "prompt": "The owner of the shop page asks why its totals can be 10 minutes old, and why we do not refresh each second. Explain it in four or five sentences.",
  "answer": "The page reads a materialized view, so each load reads a few rows, not a million payments. A refresh runs the full query again: it reads each payment even if one changed, and a plain refresh also blocks readers. A refresh each second means the full table 86,400 times a day. Incremental maintenance applies each change to its shop row instead, so the work follows the change. Its hard cases are a deleted minimum, joins and big batches, so I would store sums and counts, and show the time of the last update."
 },
 "deeper": {
  "minutes": 10,
  "body": "A view with DISTINCT cannot delete a result row when one source row leaves, because another source row can give the same result. So pg_ivm keeps a hidden count for each result row and removes it at 0.\n\nThe pg_ivm README also measures its index: without an index on the view, the update took 3,224.741 ms in place of 15.448 ms.\n\nA materialized view that is 10 minutes old looks the same as a current one. Store the refresh time in the view or next to it, and show it with the numbers."
 },
 "sources": [
  {"title": "PostgreSQL 18: REFRESH MATERIALIZED VIEW", "url": PG + "sql-refreshmaterializedview.html"},
  {"title": "pg_ivm on GitHub", "url": IVM},
  {"title": "Snowflake: dynamic table refresh modes", "url": SNOW},
  {"title": "Databricks: incremental refresh for materialized views", "url": DBX},
  {"title": "RisingWave: what is a materialized view", "url": RW}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/store12_stage.py)
from store12_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-12.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
