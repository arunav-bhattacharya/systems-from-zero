"""Lesson sql-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql05.py

The running example: the course database `course` (labs/env/postgres.yml, PostgreSQL 18.7), with 37 payments at
6 merchants that have payments, and the large schema `big` (labs/env/seed/load-big.sql: 1,000,478 payments, 2,500
merchants). The question of the lesson: which payments are larger than the average of their own merchant? Each
number and each output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text
names. The runs are listed in brief/retrofit/sql-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def sql(path):
    """An SQL file of the lab, read from disk, with its comment header left out."""
    lines = read(path).splitlines()
    body = "\n".join(l for l in lines if not l.lstrip().startswith("--")).strip() + "\n"
    return {"lang": "sql", "title": path.rsplit("/", 1)[1], "src": body, "file": path}


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"

# ------------------------------------------------------------------ part 1
S0 = """Put a query in parentheses where a value, a list or a table goes, and PostgreSQL uses its answer there. That query is a subquery. The shape of its answer decides where it can go.

The question of this lesson comes from the fraud team: which payments are larger than usual? The first form compares each succeeded payment with the average of all succeeded payments. From your service, that takes two trips: one for the average, and one with the number in it. One query does it:

```sql
SELECT payment_id, merchant_id, amount_minor
FROM payments
WHERE status = 'succeeded'
  AND amount_minor > (SELECT avg(amount_minor) FROM payments WHERE status = 'succeeded');
```

The test Mac is an Apple M2 Max with PostgreSQL 18.7 in Docker. There the average was 24015.17, and 9 payments were above it.

The three shapes:

1. One column and at most one row is a scalar subquery: one value. It goes where a value goes, in WHERE or in the select list.
2. One column and many rows is a list. It goes after `IN`, `= ANY` or `<> ALL`, or inside `EXISTS`.
3. Many columns and many rows is a table. It goes in FROM, as a derived table. Give it a name with `AS`.

The one-row rule of a scalar subquery is checked at run time, on the rows of that day. On the test Mac, `card_id = (SELECT card_id FROM cards WHERE brand = 'amex')` failed with `more than one row returned by a subquery used as an expression`: two cards are amex. A scalar subquery that finds no row gives NULL, not an error. So a query that passes on test data can fail in production the day a customer gets a second card.

None of these subqueries names a column of the outer query. PostgreSQL runs each one one time, before it needs the value. `EXPLAIN` calls such a subquery an InitPlan.

Next action: run the box, and find the InitPlan in the last plan."""


def anatomy(wide):
    if wide:
        s = Svg(700, 206, "Anatomy of one query with three subqueries. The derived table in FROM is a table: many "
                          "columns and rows. The IN list in WHERE is a list: one column. The comparison with an "
                          "average is a scalar subquery: one value, and it fails at run time if it finds two rows.")
        blocks = [("FROM (SELECT * FROM payments", "      WHERE status = 'succeeded') AS p",
                   "a table", "in FROM: a derived table", "lilac"),
                  ("WHERE p.card_id IN (SELECT card_id", "      FROM cards WHERE brand = 'amex')",
                   "a list", "after IN, = ANY, EXISTS", "lilac"),
                  ("  AND p.amount_minor > (SELECT avg(", "      amount_minor) FROM payments ...)",
                   "one value", "two rows: a run-time error", "acc")]
        s.text(16, 26, "SELECT p.payment_id, p.amount_minor", "code", "start")
        for i, (l1, l2, name, sub, hue) in enumerate(blocks):
            y = 44 + i * 56
            s.text(16, y + 16, l1, "code", "start")
            s.text(16, y + 36, l2, "code", "start")
            s.line(362, y + 22, 400, y + 22, "ln-b")
            s.card(406, y + 1, 284, 44, name, hue, sub=sub)
        return s.svg()
    s = Svg(340, 330, "Anatomy of one query with three subqueries: a derived table in FROM, a list after IN, and a "
                      "scalar subquery that gives one value and fails at run time if it finds two rows.")
    blocks = [("FROM (SELECT * FROM payments", "  WHERE status = ...) AS p", "a table", "in FROM", "lilac"),
              ("WHERE p.card_id IN (SELECT", "  card_id FROM cards ...)", "a list", "after IN or EXISTS", "lilac"),
              ("AND p.amount_minor > (SELECT", "  avg(amount_minor) ...)", "one value", "two rows: error", "acc")]
    s.text(50, 22, "SELECT p.payment_id, ...", "code", "start")
    for i, (l1, l2, name, sub, hue) in enumerate(blocks):
        y = 36 + i * 98
        s.text(50, y + 16, l1, "code", "start")
        s.text(50, y + 34, l2, "code", "start")
        s.card(50, y + 44, 240, 42, name, hue, sub=sub)
    return s.svg()


FIG0 = figure(
    "The shape of the answer decides where a subquery can go",
    "One query of the box, with its three subqueries. A card names the shape of each answer.",
    anatomy(True), anatomy(False),
    "On the test Mac this query returned payments 19 and 30. The `=` form of the list failed with `more than one row returned by a subquery used as an expression`.")

TRY0 = psql("psql, database course", r"""
\pset null '∅'
SELECT payment_id, merchant_id, amount_minor
FROM payments
WHERE status = 'succeeded'
  AND amount_minor > (SELECT avg(amount_minor) FROM payments WHERE status = 'succeeded')
ORDER BY amount_minor DESC;

SELECT payment_id, card_id, amount_minor
FROM payments
WHERE card_id IN (SELECT card_id FROM cards WHERE brand = 'amex')
ORDER BY payment_id;

SELECT payment_id FROM payments WHERE card_id = (SELECT card_id FROM cards WHERE brand = 'amex');

SELECT (SELECT card_id FROM cards WHERE pan_last4 = '0000') AS card;

EXPLAIN (COSTS OFF)
SELECT payment_id FROM payments
WHERE amount_minor > (SELECT avg(amount_minor) FROM payments WHERE status = 'succeeded');
""")

# ------------------------------------------------------------------ part 2 (the video "correlated-subquery" sits here)
S1 = """A subquery that names a column of the outer row runs again for each outer row. Compute its answer one time for each key, and join.

The fraud team wants more. A payment of 5.50 is small for Volt Electronics, which sells laptops, and large for Metro Transit. So the question becomes "larger than the average of its own merchant":

```sql
SELECT p.payment_id, p.merchant_id, p.amount_minor
FROM payments p
WHERE p.status = 'succeeded'
  AND p.amount_minor > (SELECT avg(p2.amount_minor)
                        FROM payments p2
                        WHERE p2.status = 'succeeded'
                          AND p2.merchant_id = p.merchant_id);
```

`p.merchant_id` belongs to the outer query, so the subquery is correlated. `EXPLAIN` calls it a SubPlan, and `loops` counts its runs. On the 37 payments of the test Mac, it ran 30 times, one time for each succeeded payment. It read 1,110 rows to find 6 averages.

Is that a problem? On the large data set, it is. Each run reads all 1,000,478 payments to find one merchant. On the test Mac, the first 20 payments took 0.92 to 1.02 seconds in three runs, at 45 to 49 ms a run. For all 930,826 succeeded payments, that is about 12 hours. The times change with the load of the computer.

The join version computes the 2,500 averages in one pass with `GROUP BY`, puts them in a hash table, and reads each payment one time. It answered for all 930,826 payments in 259 to 284 ms.

PostgreSQL rewrites some correlated subqueries for you. `EXISTS`, `NOT EXISTS` and `IN` become semi joins and anti joins: the joins lesson showed `Hash Anti Join` with no SubPlan. PostgreSQL 18 does not rewrite a subquery that computes an aggregate, such as `avg`.

A name finds the nearest table that has the column. Write `merchant_id = merchant_id` with no alias, and both names find the inner `payments`. The condition is true for each row, and the query compares each payment with the overall average again. On the test Mac, it returned 9 rows in place of 12, with no error.

Next action: run the first EXPLAIN of the box, and find `p.merchant_id` inside the SubPlan."""


def per_row(join):
    def draw(s, x, y):
        for i, t in enumerate(("row 1", "row 2", "row 3")):
            s.card(x + 20 + i * 100, y, 80, 34, t, "sky")
        if join:
            s.card(x + 60, y + 66, 200, 44, "2,500 averages", "acc", sub="hash table, built once")
            for i in range(3):
                s.line(x + 60 + i * 100, y + 38, x + 60 + i * 100 + (40 - 40 * i) * 0.6, y + 62, "ln", True)
            s.line(x + 160, y + 140, x + 160, y + 114, "ln", True)
            s.text(x + 172, y + 131, "one pass", "cap mute", "start")
        else:
            for i in (0, 2):
                s.line(x + 60 + i * 100, y + 38, x + 60 + i * 100, y + 140, "ln", True)
            s.line(x + 160, y + 38, x + 160, y + 78, "ln")
            s.line(x + 160, y + 102, x + 160, y + 140, "ln", True)
            s.text(x + 160, y + 94, "one full read per row", "cap mute")
        s.card(x + 10, y + 144, 300, 44, "payments", "lilac", sub="1,000,478 rows")
    return draw


L1 = ("Two versions of one question. With a correlated subquery, each outer row starts its own full read of the "
      "payments table. With a join, one pass builds a hash table of 2,500 merchant averages, and each row looks up "
      "its merchant there.")
V1 = [("Correlated: a SubPlan", per_row(False)), ("Join: averages once", per_row(True))]
FIG1 = figure(
    "A correlated subquery reads the table again for each row; a join reads it once",
    "The work of one query, two ways. A card is a row of the outer query, the hash table or the table.",
    compare(L1, 196, *V1), compare(L1, 196, *V1, wide=False),
    "Test Mac, large data set: 20 rows took 0.92 to 1.02 s with the SubPlan. The join took 259 to 284 ms for 930,826 rows.")

TRY1 = psql("psql, database course", """
EXPLAIN (COSTS OFF)
SELECT p.payment_id FROM payments p
WHERE p.status = 'succeeded'
  AND p.amount_minor > (SELECT avg(p2.amount_minor) FROM payments p2
                        WHERE p2.status = 'succeeded' AND p2.merchant_id = p.merchant_id);

SET search_path = big, public;

EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
SELECT p.payment_id, p.merchant_id, p.amount_minor
FROM payments p
WHERE p.payment_id <= 20
  AND p.status = 'succeeded'
  AND p.amount_minor > (SELECT avg(p2.amount_minor) FROM payments p2
                        WHERE p2.status = 'succeeded' AND p2.merchant_id = p.merchant_id);

EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
SELECT p.payment_id, p.merchant_id, p.amount_minor
FROM payments p
JOIN (SELECT merchant_id, avg(amount_minor) AS avg_minor
      FROM payments WHERE status = 'succeeded' GROUP BY merchant_id) a
  ON a.merchant_id = p.merchant_id
WHERE p.status = 'succeeded' AND p.amount_minor > a.avg_minor;
""")

# ------------------------------------------------------------------ part 3
S2 = """Name each step of a long query with `WITH name AS (query)`, and the query reads from the top to the bottom. Such a named step is a common table expression (CTE).

The next question is the share of each merchant in the succeeded money. With subqueries, it nests:

```sql
SELECT v.merchant_id, v.volume,
       round(100.0 * v.volume / (SELECT sum(amount_minor) FROM payments WHERE status = 'succeeded'), 1) AS pct
FROM (SELECT merchant_id, sum(amount_minor) AS volume
      FROM payments WHERE status = 'succeeded'
      GROUP BY merchant_id) AS v;
```

You read it from the middle out. The two inner queries also say the same thing twice: succeeded payments, summed. A change to one of them must go into the other.

With CTEs, each step has a name, and a later step can use an earlier one:

```sql
WITH volume AS (
    SELECT merchant_id, sum(amount_minor) AS volume
    FROM payments
    WHERE status = 'succeeded'
    GROUP BY merchant_id
),
total AS (
    SELECT sum(volume) AS total FROM volume
)
SELECT v.merchant_id, v.volume, round(100.0 * v.volume / t.total, 1) AS pct
FROM volume v
CROSS JOIN total t;
```

`total` comes from `volume`, so the filter on `succeeded` is in one place only. `total` has one row, and the cross join puts it next to each merchant. On the test Mac, the two forms returned the same 6 rows. Volt Electronics (merchant 4) had 47.2% of the money, and Harbor Hotel (merchant 5) had 46.6%.

A CTE lives for one statement only. For a plain SELECT, it can ask nothing that a derived table cannot ask. It adds two things. A CTE can call itself with `WITH RECURSIVE`, for chains of rows. And a CTE can change data, as the last part of this lesson shows. It can also change the plan, and the next part measures that.

Next action: run the two queries of the box, and check that the rows are the same."""


def nest(cte):
    def draw(s, x, y):
        if cte:
            s.card(x + 110, y, 140, 44, "volume", "acc", sub="written once")
            s.card(x + 30, y + 74, 120, 40, "total", "lilac")
            s.card(x + 110, y + 144, 140, 44, "main SELECT", "sky")
            s.line(x + 150, y + 48, x + 110, y + 70, "ln", True)
            s.line(x + 90, y + 118, x + 132, y + 140, "ln", True)
            s.line(x + 210, y + 48, x + 210, y + 140, "ln", True)
            s.text(x + 222, y + 98, "used twice", "cap mute", "start")
        else:
            s.rect(x + 10, y, 300, 188, "card stone")
            s.text(x + 160, y + 22, "outer SELECT", "lbl")
            s.card(x + 26, y + 44, 268, 44, "FROM ( ... ) AS v", "lilac", sub="succeeded, summed per merchant")
            s.card(x + 26, y + 110, 268, 44, "( SELECT sum ... )", "lilac", sub="succeeded, summed again")
            s.text(x + 160, y + 176, "read from the middle out", "cap mute")
    return draw


L2 = ("Two versions of one query. Nested, the derived table and the scalar subquery sit inside the outer SELECT and "
      "repeat the same filter. With WITH, the step volume is written once, total reads it, and the main SELECT reads "
      "volume and total.")
V2 = [("Nested subqueries", nest(False)), ("WITH: named steps", nest(True))]
FIG2 = figure(
    "WITH writes each step once and in reading order",
    "The share-of-money query, two ways. A card is one query step; an arrow points to the step that uses it.",
    compare(L2, 196, *V2), compare(L2, 196, *V2, wide=False),
    "Both forms returned the same 6 rows on the test Mac. The PostgreSQL 18 docs of WITH give the rules.")

TRY2 = psql("psql, database course", """
SET search_path = public;

SELECT v.merchant_id, v.volume,
       round(100.0 * v.volume / (SELECT sum(amount_minor) FROM payments WHERE status = 'succeeded'), 1) AS pct
FROM (SELECT merchant_id, sum(amount_minor) AS volume
      FROM payments WHERE status = 'succeeded' GROUP BY merchant_id) AS v
ORDER BY v.volume DESC;

WITH volume AS (
    SELECT merchant_id, sum(amount_minor) AS volume
    FROM payments
    WHERE status = 'succeeded'
    GROUP BY merchant_id
),
total AS (
    SELECT sum(volume) AS total FROM volume
)
SELECT v.merchant_id, v.volume, round(100.0 * v.volume / t.total, 1) AS pct
FROM volume v
CROSS JOIN total t
ORDER BY v.volume DESC;
""")

# ------------------------------------------------------------------ part 4
S3 = """PostgreSQL 18 pastes a CTE into the main query when the CTE is used one time, is not recursive and has no side effects. Such a CTE costs nothing. A CTE that the query uses two or more times is computed one time and stored: it is materialized.

To paste is to inline: the planner plans the CTE and the main query together, as one query. Then a condition of the main query can reach an index inside the CTE. The PostgreSQL 12 release notes say that before version 12, each CTE was materialized. Old advice calls a CTE an "optimization fence" for that reason. That advice is out of date.

The keyword `MATERIALIZED` still asks for the old way. On the large data set, the test Mac looked up one payment through a CTE of the succeeded payments:

- Inlined (the default): one `Index Scan using payments_pkey`, 0.016 to 0.2 ms in four runs.
- `MATERIALIZED`: a read of all payments, 930,826 rows stored, 30,904 kB on disk, and then a filter. That took 194 to 215 ms.

A CTE that the query uses two times is materialized by default, and that hides the conditions of the main query from it. A self-join of the same CTE, with the same lookup, took 297 to 303 ms. With `NOT MATERIALIZED`, which forces the paste, it took 0.036 to 0.052 ms. The PostgreSQL 18 docs give the risk of that keyword: the CTE can run two times. That pays when each use needs only a small part of the CTE.

Write neither keyword by default. Read the plan first. A `CTE Scan` that removes almost all of its rows, as `Rows Removed by Filter: 930825` does, is the sign that the condition did not reach the CTE. Use `MATERIALIZED` for a CTE that is costly and used many times, or that calls a function such as `random()` that must run one time.

In the share-of-money query, `volume` is used two times, and the plan shows its own `CTE volume` step. `total` is used one time, and it has no step of its own.

Next action: run the EXPLAIN of the box, and count the `CTE Scan on volume` lines."""

FIG3 = figure(
    "Materialized, one lookup through a CTE took 205 ms; inlined, 0.02 ms",
    "Execution time of one payment lookup through a CTE, in milliseconds, on 1,000,478 payments. The two lower bars are too short to see.",
    bars([("Used twice: stored", 300, "300 ms", "stone"), ("MATERIALIZED", 205, "205 ms", "stone"),
          ("Used twice, NOT MAT.", 0.04, "0.04 ms", "mint"), ("Used once: inlined", 0.02, "0.02 ms", "mint")],
         300, "Bars of the time of one lookup. Used twice and stored: 300 ms. MATERIALIZED: 205 ms. Used twice with "
              "NOT MATERIALIZED: 0.04 ms. Used once and inlined: 0.02 ms.", 1),
    bars([("Used twice: stored", 300, "300 ms", "stone"), ("MATERIALIZED", 205, "205 ms", "stone"),
          ("Twice, NOT MAT.", 0.04, "0.04 ms", "mint"), ("Once: inlined", 0.02, "0.02 ms", "mint")],
         300, "Bars of the time of one lookup: 300 ms and 205 ms when the CTE is stored, 0.04 ms and 0.02 ms when "
              "it is inlined.", 1, wide=False),
    "Middle runs of three on the test Mac. Ranges: 297 to 303, 194 to 215, 0.036 to 0.052, 0.016 to 0.2 ms. The times change with the load of the computer.")

TRY3 = psql("psql, database course", """
SET search_path = public;
EXPLAIN (COSTS OFF)
WITH volume AS (
    SELECT merchant_id, sum(amount_minor) AS volume
    FROM payments WHERE status = 'succeeded' GROUP BY merchant_id
),
total AS (SELECT sum(volume) AS total FROM volume)
SELECT v.merchant_id, v.volume, round(100.0 * v.volume / t.total, 1) AS pct
FROM volume v CROSS JOIN total t;

SET search_path = big, public;
EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
WITH succeeded AS (
    SELECT payment_id, merchant_id, amount_minor FROM payments WHERE status = 'succeeded'
)
SELECT * FROM succeeded WHERE payment_id = 424242;

EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
WITH succeeded AS MATERIALIZED (
    SELECT payment_id, merchant_id, amount_minor FROM payments WHERE status = 'succeeded'
)
SELECT * FROM succeeded WHERE payment_id = 424242;
""")

# ------------------------------------------------------------------ part 5
S4 = """Move rows from one table to another with one statement: a `DELETE ... RETURNING` inside `WITH`, and an `INSERT` that reads its rows. Two statements can lose a row between them.

The course database has a table `jobs`, a queue of background tasks. Jobs 1 and 4 are `done`. A nightly job moves the done jobs to `jobs_archive`. The plain way takes two statements in one transaction:

```sql
BEGIN;
INSERT INTO jobs_archive SELECT * FROM jobs WHERE status = 'done';
DELETE FROM jobs WHERE status = 'done';
COMMIT;
```

At the default isolation level, Read Committed, each statement takes a new snapshot of the data. On the test Mac, a worker in a second session set job 2 to `done` and committed between the two statements. The INSERT copied 2 rows. The DELETE removed 3 rows. Job 2 was in neither table at the end.

One statement has one snapshot:

```sql
WITH moved AS (
    DELETE FROM jobs WHERE status = 'done' RETURNING *
)
INSERT INTO jobs_archive SELECT * FROM moved;
```

The rows that the DELETE removes are the rows that the INSERT gets. In the same race, it moved jobs 1 and 4, and job 2 stayed in `jobs` as `done` for the next run. The PostgreSQL 18 docs give three rules:

1. A data-modifying statement in `WITH` runs one time and to the end, also when nothing reads its rows.
2. All parts of the statement use the same snapshot, so they do not see the changes of each other. `RETURNING` is the only way to pass changed rows on.
3. Do not change the same row two times in one statement. Only one change takes place, and you cannot reliably tell which.

Rule 2 surprises people. On the test Mac, `WITH d AS (DELETE FROM jobs WHERE status = 'done' RETURNING job_id) SELECT (SELECT count(*) FROM jobs), (SELECT count(*) FROM d)` printed 8 and 2. The main query still saw the 8 jobs from before the DELETE.

The transaction lessons give another fix: Repeatable Read keeps one snapshot for the full transaction. On the test Mac, the two statements then moved jobs 1 and 4 only. The CTE needs no change of level.

Next action: open two terminals, and run the race of the box."""


def fig4(wide):
    return sequence(
        "Sequence with three parties: the archive job copies the done jobs 1 and 4 into the archive. The worker sets "
        "job 2 to done and commits. The archive job then deletes each done job: 1, 2 and 4. Job 2 is deleted and never archived.",
        [(("Archive job", "Archive"), "sky"), (("jobs table", "jobs"), "lilac"), ("Worker", "mint")],
        [("call", 0, 1, ("INSERT ... WHERE done", "INSERT done")), ("reply", 1, 0, ("copies jobs 1, 4", "1, 4")),
         ("call", 2, 1, ("job 2 = done, COMMIT", "job 2 done")),
         ("call", 0, 1, ("DELETE ... WHERE done", "DELETE done")),
         ("note", 1, ("deletes 1, 2, 4", "deletes 1, 2, 4"), "acc", ("job 2 is never archived", "2 not archived"))],
        wide=wide)


FIG4 = figure(
    "Between two statements, a worker marks job 2 done, and the DELETE loses it",
    "The statements of two sessions, from the top to the bottom, at Read Committed.",
    fig4(True), fig4(False),
    "Run on the test Mac: `INSERT 0 2`, then `DELETE 3`. The data-modifying WITH moved jobs 1 and 4, and job 2 stayed.")

TRY4 = psql("two psql sessions, database course", """
-- terminal 1: the plain way, one statement at a time
SET search_path = public;
CREATE TABLE jobs_archive (LIKE jobs);
BEGIN;
INSERT INTO jobs_archive SELECT * FROM jobs WHERE status = 'done';
-- terminal 2: the worker, now
UPDATE jobs SET status = 'done' WHERE job_id = 2;
-- terminal 1 again
DELETE FROM jobs WHERE status = 'done';
COMMIT;
SELECT job_id FROM jobs_archive ORDER BY job_id;
SELECT job_id, status FROM jobs ORDER BY job_id;

-- terminal 1: put the jobs back
INSERT INTO jobs SELECT * FROM jobs_archive;
INSERT INTO jobs (job_id, kind, payload, status, run_after)
VALUES (2, 'fraud_review', '{"payment_id": 31}', 'queued', '2026-05-16 16:00+00');
TRUNCATE jobs_archive;

-- terminal 1: one statement
WITH moved AS (
    DELETE FROM jobs WHERE status = 'done' RETURNING *
)
INSERT INTO jobs_archive SELECT * FROM moved;
SELECT job_id FROM jobs_archive ORDER BY job_id;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-05",
 "format": 2,
 "title": "Subqueries and common table expressions",
 "minutes": 65,
 "goal": "By the end, you can put a subquery where a value, a list or a table goes. You can find a correlated subquery in a plan and rewrite it as a join. You can also predict whether PostgreSQL inlines or materializes a CTE, and move rows with one data-modifying WITH.",
 "before": [
  {"id": "sql-03", "idea": "A hash join builds a hash table from one side and reads the other side one time, and PostgreSQL runs `NOT EXISTS` as an anti join."},
  {"id": "sql-04", "idea": "`GROUP BY` folds the rows of each group into one row, so one pass gives one average for each merchant."}
 ],
 "warmup": {
  "q": "The large data set has 1,000,478 payments and an index on `payment_id`. What does PostgreSQL 18 do with `WITH s AS (SELECT * FROM payments WHERE status = 'succeeded') SELECT * FROM s WHERE payment_id = 424242`?",
  "options": ["It stores all succeeded payments first, and then it searches the copy",
              "It looks up 424242 in the index, as if the CTE were not there",
              "It fails, because a filter cannot reach inside a CTE",
              "It runs the CTE again for each row of the main query"],
  "answer": 1,
  "why": "The CTE is used one time, is not recursive and changes nothing, so PostgreSQL 18 inlines it. On the test Mac, the plan was one `Index Scan using payments_pkey`, at 0.016 to 0.2 ms. With `MATERIALIZED`, the same query stored 930,826 rows and took 194 to 215 ms. Part 4 measures both."
 },
 "sections": [
  {"h": "A subquery is a value, a list or a table", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Subquery expressions", "url": PG + "functions-subquery.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Scalar subqueries", "url": PG + "sql-expressions.html#SQL-SYNTAX-SCALAR-SUBQUERIES", "kind": "docs"}],
   "try": {"title": "Three shapes of subquery", "minutes": 4,
    "steps": [f"From the `labs` folder, start PostgreSQL: `{UP}`.",
              f"Open psql: `{PSQL}`.",
              "Run the first two queries: one value, then a list.",
              "Run the `=` query and read the error. Then run the last two queries."],
    "code": TRY0,
    "expect": "The first query returns 9 payments, from 3 (129900) down to 16 (31500). The IN query returns payments 4, 10, 19 and 30. The `=` query fails:\n\n```text\nERROR:  more than one row returned by a subquery used as an expression\n```\n\nThe empty subquery returns one row with ∅. The plan:\n\n```text\n Seq Scan on payments\n   Filter: ((amount_minor)::numeric > (InitPlan 1).col1)\n   InitPlan 1\n     ->  Aggregate\n           ->  Seq Scan on payments payments_1\n                 Filter: (status = 'succeeded'::text)\n```"}},
  {"h": "A correlated subquery runs again for each outer row", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"}],
   "try": {"title": "Watch a SubPlan run once for each row", "minutes": 6,
    "steps": ["Run the first EXPLAIN on the small data. Find `SubPlan 1` and `p.merchant_id` in it.",
              f"In a second terminal, load the large data set one time: `{PSQL} -f /seed/load-big.sql`.",
              "Run the rest of the box. The 20-row query runs the SubPlan; the join answers for each row.",
              "Compare the two lines `Execution Time`."],
    "code": TRY1,
    "expect": "The load took 47 seconds on the test Mac and made the schema `big`, 808 MB. Then the 20-row query:\n\n```text\n Index Scan using payments_pkey on payments p (actual time=218.985..939.682 rows=6.00 loops=1)\n   Index Cond: (payment_id <= 20)\n   Filter: ((status = 'succeeded'::text) AND ((amount_minor)::numeric > (SubPlan 1)))\n   Rows Removed by Filter: 14\n   SubPlan 1\n     ->  Aggregate (actual time=45.982..45.982 rows=1.00 loops=19)\n           ->  Seq Scan on payments p2 (actual time=0.013..45.874 rows=1943.32 loops=19)\n                 Filter: ((status = 'succeeded'::text) AND (merchant_id = p.merchant_id))\n                 Rows Removed by Filter: 998535\n Execution Time: 947.893 ms\n```\n\nThe join starts with `Hash Join` and ends with an `Execution Time` of about 270 ms. Your times can be different. Some lines are left out."}},
  {"h": "WITH names each step of a query", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: WITH queries", "url": PG + "queries-with.html", "kind": "docs"}],
   "try": {"title": "Name the steps", "minutes": 3,
    "steps": ["Run the nested query and the CTE query of the box.",
              "Check that the two results are the same.",
              "Add a CTE `big` with the merchants above a tenth of `total`. Guess the rows, then run it."],
    "code": TRY2,
    "expect": "The two queries return:\n\n```text\n merchant_id | volume | pct\n-------------+--------+------\n           4 | 340346 | 47.2\n           5 | 335500 | 46.6\n           1 |  32934 |  4.6\n           2 |   5805 |  0.8\n           7 |   4495 |  0.6\n           3 |   1375 |  0.2\n(6 rows)\n```\n\nWith the CTE `big`, merchants 4 and 5 are left."}},
  {"h": "Inlined or materialized: how PostgreSQL runs a CTE", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: WITH queries, CTE materialization", "url": PG + "queries-with.html#QUERIES-WITH-CTE-MATERIALIZATION", "kind": "docs"},
            {"title": "PostgreSQL 12 release notes", "url": "https://www.postgresql.org/docs/release/12.0/", "kind": "docs"}],
   "try": {"title": "Inlined or materialized?", "minutes": 4,
    "steps": ["Run the first EXPLAIN. Find the step `CTE volume` and the scans that read it.",
              "Run the two EXPLAIN ANALYZE statements. They differ in one keyword.",
              "Free the 808 MB with `DROP SCHEMA big CASCADE;`, or keep it for the window lessons."],
    "code": TRY3,
    "expect": "The first plan has `CTE volume` and two `CTE Scan on volume` lines. `total` has no step of its own: it is an `Aggregate` over one of the scans. The inlined CTE is one index lookup:\n\n```text\n Index Scan using payments_pkey on payments (actual time=0.034..0.034 rows=1.00 loops=1)\n   Index Cond: (payment_id = 424242)\n   Filter: (status = 'succeeded'::text)\n Execution Time: 0.020 ms\n```\n\nThe materialized one stores the copy first:\n\n```text\n CTE Scan on succeeded (actual time=86.386..203.574 rows=1.00 loops=1)\n   Filter: (payment_id = 424242)\n   Rows Removed by Filter: 930825\n   Storage: Disk  Maximum Storage: 30904kB\n   CTE succeeded\n     ->  Seq Scan on payments (actual time=0.017..85.462 rows=930826.00 loops=1)\n Execution Time: 205.078 ms\n```\n\nSome lines are left out. Your times can be different."}},
  {"h": "Move rows in one statement with a data-modifying WITH", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Data-modifying statements in WITH", "url": PG + "queries-with.html#QUERIES-WITH-MODIFYING", "kind": "docs"}],
   "try": {"title": "Lose a job between two statements", "minutes": 5,
    "steps": ["Open psql in two terminals. In terminal 1, run the lines up to the INSERT.",
              "In terminal 2, run the UPDATE of the worker.",
              "In terminal 1, run the DELETE, COMMIT and the two SELECTs. Find job 2.",
              "Put the jobs back, and run the one-statement move."],
    "code": TRY4,
    "expect": "The INSERT prints `INSERT 0 2`, and the DELETE prints `DELETE 3`. The archive holds jobs 1 and 4. `jobs` holds 3, 5, 6, 7 and 8: job 2 is gone. After the reset, the one-statement move prints `INSERT 0 2` and archives jobs 1 and 4. Job 2 is back as `queued`."}}
 ],
 "analogy": "Picture an order service that prices a cart. The slow version calls the pricing service one time for each line of the cart: the N+1 calls of an ORM. The fast version sends one batch call with all product ids, and it gets a map of prices back. A correlated subquery is the first version inside the database: one run for each outer row. The join is the batch call: one pass builds a hash table of averages. The picture breaks at `EXISTS` and `IN`: PostgreSQL turns those into joins for you, and no service merges your calls.",
 "in_your_world": "You meet a correlated subquery in a JPA `@Formula` and in a report with a subquery in the select list. Run `EXPLAIN (ANALYZE)` on the slow one, and look for `SubPlan` with a high `loops`. A CTE in a migration or a cleanup job is safe for speed in PostgreSQL 12 and later, unless a plan says otherwise. The archive job of this lesson is a common cron job, and one data-modifying WITH removes its race.",
 "mistake": "The usual mistake is a correlated subquery with no alias on the inner columns: `WHERE merchant_id = merchant_id`. Both names find the inner table, the condition is true for each row, and each payment is compared with the overall average. PostgreSQL gives no error. On the test Mac, the lab trap returned 9 rows in place of 12. Put an alias in front of each column of a subquery. Then run the subquery alone: a correlated one cannot run alone.",
 "worked": {
  "title": "Rewrite a per-row subquery as a join, and prove that nothing changed",
  "steps": [
   {"say": "The fraud team flags payments whose risk score is more than 30 points above the average score of their card. The first form is a correlated subquery. On the test Mac it returned 6 payments.", "lang": "sql",
    "code": "SELECT p.payment_id, p.card_id, (p.metadata->'risk'->>'score')::int AS score\nFROM payments p\nWHERE (p.metadata->'risk'->>'score')::int >\n      (SELECT avg((p2.metadata->'risk'->>'score')::int) + 30\n       FROM payments p2\n       WHERE p2.card_id = p.card_id)\nORDER BY p.payment_id;\n-- payments 8, 15, 18, 23, 31 and 36"},
   {"say": "Read the plan. `SubPlan 1` with `p2.card_id = p.card_id` means one full read of `payments` for each outer row.", "lang": "text",
    "code": " Seq Scan on payments p\n   Filter: (((((metadata -> 'risk'::text) ->> 'score'::text))::integer)::numeric > (SubPlan 1))\n   SubPlan 1\n     ->  Aggregate\n           ->  Seq Scan on payments p2\n                 Filter: (card_id = p.card_id)"},
   {"say": "Compute the averages for each card one time in a CTE, and join each payment to its card. The extra column shows the average of each comparison.", "lang": "sql",
    "code": "WITH card_risk AS (\n    SELECT card_id, avg((metadata->'risk'->>'score')::int) AS avg_score\n    FROM payments\n    GROUP BY card_id\n)\nSELECT p.payment_id, p.card_id,\n       (p.metadata->'risk'->>'score')::int AS score,\n       round(c.avg_score, 1) AS card_avg\nFROM payments p\nJOIN card_risk c ON c.card_id = p.card_id\nWHERE (p.metadata->'risk'->>'score')::int > c.avg_score + 30\nORDER BY p.payment_id;\n-- 8 (67, 30.7), 15 (88, 52.0), 18 (79, 35.3), 23 (52, 16.4), 31 (72, 40.5), 36 (61, 17.0)"},
   {"say": "Prove that the two forms agree. `EXCEPT ALL` gives the rows of one query that the other lacks. Run it in both directions. On the test Mac it returned 0 rows.", "lang": "sql",
    "code": "WITH old AS (...the correlated query...),\n     new AS (...the join...)\n(SELECT * FROM old EXCEPT ALL SELECT * FROM new)\nUNION ALL\n(SELECT * FROM new EXCEPT ALL SELECT * FROM old);\n-- (0 rows)"}
  ]
 },
 "lab": {
  "title": "A subquery that only looks correlated, an average of the wrong thing, and a chain of CTEs",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l05/above_merchant_average.sql",
            f"{lab}/main/resources/sfz/sql/l05/above_average_spenders.sql",
            f"{lab}/main/resources/sfz/sql/l05/monthly_active_customers.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts PostgreSQL 18 with the course data. On the test Mac, all 6 tests failed.",
   "Fix `above_merchant_average.sql`: put an alias in front of each `merchant_id`, or join to the averages of each merchant.",
   "Fix `above_average_spenders.sql`: compute the spend of each customer in a CTE, and use it two times.",
   "Write `monthly_active_customers.sql` as a chain of CTEs: customer and month, first month, then the counts.",
   "Run the tests until all 6 pass. Each exercise has a second test that adds rows first, so an answer typed by hand fails."
  ],
  "hints": [
   "Run the subquery of `above_merchant_average.sql` alone in psql. It returns one number, 24015.17. A correlated subquery cannot run alone.",
   "\"The average customer spend\" needs one row for each customer before `avg`.",
   "A payment leads to its customer through `cards` and `accounts`. Text such as `'2026-03'` sorts in time order, so `min(month)` is the first month."
  ],
  "done_when": "All 6 tests in `SubqueriesTest` pass."
 },
 "drill": {
  "title": "Above the average of the card",
  "minutes": 5,
  "prompt": "Close the lab. Write one query that lists each succeeded payment whose amount is above the average succeeded amount of its card. Compute the averages one time, in a CTE, and join. On the test Mac, the answer has 13 rows, from payment 5 to payment 35. Then compare your query with the answer.",
  "answer": {"lang": "sql", "title": "above_card_average.sql",
             "src": "WITH card_avg AS (\n    SELECT card_id, avg(amount_minor) AS avg_minor\n    FROM payments WHERE status = 'succeeded'\n    GROUP BY card_id\n)\nSELECT p.payment_id, p.card_id, p.amount_minor, round(c.avg_minor) AS card_avg\nFROM payments p\nJOIN card_avg c ON c.card_id = p.card_id\nWHERE p.status = 'succeeded' AND p.amount_minor > c.avg_minor\nORDER BY p.payment_id;\n"}
 },
 "recap": [
  "A subquery goes where its shape fits: one value, a list or a table, and a scalar subquery with two rows fails at run time.",
  "A correlated subquery runs again for each outer row, so compute the answer one time for each key and join.",
  "WITH names each step of a query, so the query reads from the top to the bottom and says each thing once.",
  "PostgreSQL 18 inlines a plain CTE that is used one time and materializes a CTE that is used two or more times.",
  "A data-modifying WITH moves rows in one statement with one snapshot, so no row is lost between two statements."
 ],
 "quiz": [
  {"q": "A report shows each customer with `(SELECT c.pan_last4 FROM cards c JOIN accounts a ON a.account_id = c.account_id WHERE a.customer_id = cu.customer_id)`. It passed each test. In production it fails with \"more than one row returned by a subquery used as an expression\". Why?",
   "options": ["A customer has no card, and an empty subquery is an error", "PostgreSQL does not allow a subquery in the select list",
               "A customer has two cards, and a scalar subquery gives one row at most", "The subquery needs DISTINCT to remove duplicates"],
   "answer": 2,
   "why": "The one-row rule is checked at run time, on the rows that exist. The test data had one card for each customer. An empty subquery gives NULL, not an error. DISTINCT does not help, because two cards have different digits. Choose which card you want, and say it in the WHERE."},
  {"q": "EXPLAIN ANALYZE shows `SubPlan 1` under a filter, and its Seq Scan has `loops=930826`. What is the best next step?",
   "options": ["Rewrite it as a join to rows grouped one time for each key", "Add MATERIALIZED to a CTE in the query",
               "Raise work_mem so that each sort has more memory", "Nothing, because PostgreSQL keeps the answer of each loop"],
   "answer": 0,
   "why": "Each loop is one run of the subquery for one outer row, here a full read of the table. A join to the aggregate of each key makes it two passes. PostgreSQL does not keep the answer of a SubPlan from one row to the next, and more memory does not change the number of runs."},
  {"q": "A query uses `NOT EXISTS (SELECT 1 FROM payments p WHERE p.merchant_id = m.merchant_id)` to find merchants with no payments. Does it run once for each merchant?",
   "options": ["Yes, because each correlated subquery is a SubPlan", "Yes, unless the query adds MATERIALIZED",
               "No, because the subquery is not correlated", "No, PostgreSQL runs it as an anti join"],
   "answer": 3,
   "why": "PostgreSQL rewrites `EXISTS` and `NOT EXISTS` into semi joins and anti joins. On the test Mac, the plan was a `Hash Right Anti Join` with no SubPlan. The subquery is correlated, but the planner turns it into one join.",
   "from": "sql-03"},
  {"q": "A CTE `recent` has no keyword, and the main query joins it to itself. A filter on one id in the main query is slow. What is the likely cause?",
   "options": ["The CTE is used two times, so it is materialized, and the filter cannot reach its index",
               "A CTE always runs one time for each row of the main query",
               "CTEs cannot use indexes in PostgreSQL 18",
               "The self-join makes PostgreSQL inline the CTE two times"],
   "answer": 0,
   "why": "A CTE that the query uses two or more times is materialized by default. On the test Mac, such a self-join took 297 to 303 ms. With `NOT MATERIALIZED` it took 0.036 to 0.052 ms, because the filter reached the index."},
  {"q": "A cleanup runs `WITH d AS (DELETE FROM jobs WHERE status = 'done' RETURNING job_id) SELECT count(*) FROM jobs`. The table had 8 jobs, and 2 were done. What does the SELECT print?",
   "options": ["6, because the DELETE runs first", "8, because the main query sees the snapshot from before the DELETE",
               "2, because the SELECT reads the rows of d", "0, because the DELETE has no reader and does not run"],
   "answer": 1,
   "why": "All parts of the statement use one snapshot, so the main query does not see the DELETE. On the test Mac it printed 8, and a later SELECT printed 6. The DELETE runs to the end also when nothing reads `d`. `RETURNING` is the only way to pass the changed rows on."}
 ],
 "terms": [
  {"term": "Subquery", "plain": "A SELECT in parentheses inside another query, used as a value, a list or a table."},
  {"term": "Scalar subquery", "plain": "A subquery that returns one column and one row at most, used where a value goes."},
  {"term": "Derived table", "plain": "A subquery in FROM; the rest of the query uses it as a table."},
  {"term": "Correlated subquery", "plain": "A subquery that names a column of the outer row, so it runs again for each outer row."},
  {"term": "InitPlan and SubPlan", "plain": "The names in EXPLAIN for a subquery that runs one time, and for one that runs for each outer row."},
  {"term": "Common table expression (CTE)", "plain": "A named subquery in WITH, before the main query, for one statement only."},
  {"term": "Inlining", "plain": "The planner pastes the CTE into the main query and plans the two together."},
  {"term": "Materialization", "plain": "PostgreSQL computes the CTE one time and stores its rows for each use."}
 ],
 "explain_back": {
  "prompt": "A teammate writes each merchant with its average payment as `SELECT m.*, (SELECT avg(p.amount_minor) FROM payments p WHERE p.merchant_id = m.merchant_id) FROM merchants m`. It is fast with 8 merchants. Explain how PostgreSQL runs it, when it is slow, and what you write in its place.",
  "answer": "The subquery names `m.merchant_id`, so it is correlated, and PostgreSQL runs it as a SubPlan one time for each merchant. With no index on `payments.merchant_id`, each run reads all payments, so the cost is merchants times payments: about 2,500 full reads on the large data set. PostgreSQL does not rewrite a subquery with an aggregate. I compute the averages one time with `GROUP BY merchant_id` in a CTE, and LEFT JOIN the merchants to it, so a merchant with no payments still gets a row with NULL."
 },
 "deeper": {
  "minutes": 8,
  "body": "A row subquery returns one row with several columns, and it compares them in one step. `WHERE (card_id, amount_minor) = (SELECT card_id, amount_minor FROM payments WHERE payment_id = 17)` finds the payments with the card and the amount of payment 17. The lesson on LATERAL joins and keyset pagination uses the same row comparison with `<` to read the next page.\n\n`ALL` with an empty list is a trap. On the test Mac, `5 > ALL (an empty subquery)` was true, because no element fails. `5 > (SELECT max(...) FROM an empty set)` was NULL, because `max` of nothing is NULL. The two look the same, and they differ exactly when the subquery finds nothing.\n\n`WITH RECURSIVE` lets a CTE read its own rows, one level at a time. The PostgreSQL 18 docs of WITH queries show the form, with `UNION ALL` and a stop condition. The track \"Data models beyond tables\" uses it."
 },
 "sources": [
  {"title": "PostgreSQL 18: WITH queries (common table expressions)", "url": PG + "queries-with.html"},
  {"title": "PostgreSQL 18: Subquery expressions", "url": PG + "functions-subquery.html"},
  {"title": "PostgreSQL 18: Value expressions (scalar subqueries)", "url": PG + "sql-expressions.html"},
  {"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html"},
  {"title": "PostgreSQL 12 release notes", "url": "https://www.postgresql.org/docs/release/12.0/"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/sql05_stage.py)
from sql05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
