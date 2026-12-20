"""Lesson sql-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql04.py

The running example: the 37 payments of the course database `course` (labs/env/postgres.yml, PostgreSQL 18.7), the
ten payments of March, the monthly volumes, the failed payments of merchants 2, 4 and 7, and payment 5 of Harbor Hotel
with its two refunds. Each number and each output comes from a run on the test Mac; the runs are listed in
brief/retrofit/sql-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, flow, compare, figure

lab = "labs/sql/src"


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"

# ------------------------------------------------------------------ part 1 (the video "group-by-rollup" sits here)
S0 = """Let the database add up the rows where they live, with `GROUP BY`. It sorts the rows into groups by a key, then folds each group into one line.

An aggregate function takes many values and returns one: `count(*)`, `sum`, `avg`, `min`, `max`. Alone, it folds each row that the query sees into one row. On the test Mac, `SELECT count(*), sum(amount_minor) FROM payments WHERE status = 'succeeded'` returned 30 and 720455.

Each merchant wants its own total. Eight queries, one for each merchant, cost eight round trips. Fetching each row into the service and adding there ships each row out of the database. `GROUP BY merchant_id` makes one group for each value of `merchant_id`, and runs each aggregate on each group. Each group becomes one line.

Take the ten payments of March. `WHERE status = 'succeeded'` dropped payment 15 (failed) and payment 20 (pending). The 8 rows left made 4 groups:

| merchant_id | count | sum |
|---|---|---|
| 1 | 1 | 5310 |
| 4 | 3 | 56997 |
| 5 | 3 | 147500 |
| 7 | 1 | 1325 |

Three rules follow from the picture of groups:

1. One line stands for a whole group, so the select list can hold only the key and aggregates. `SELECT merchant_id, status, count(*) ... GROUP BY merchant_id` failed with `column "payments.status" must appear in the GROUP BY clause or be used in an aggregate function`. Grouped by a primary key, such as `m.merchant_id`, a query can also show `m.name`, because the key decides it.
2. A group exists only when a row has its key. Merchants 6 and 8 have no payments, so over all payments the query returned 6 lines, not 8.
3. Aggregates skip NULL, and `sum` over no rows is NULL, as the lesson on NULL showed.

Next action: run the box, and predict the number of lines of each query."""


def fold(wide):
    return flow("Flow of the March payments: 10 rows of March, WHERE keeps the 8 succeeded rows, GROUP BY makes 4 groups by "
                "merchant, and the aggregates fold each group into one of 4 lines.",
                [("10 rows", "March", "lilac"), ("WHERE", ("8 rows left", "keeps 8 succeeded rows"), "stone"),
                 ("GROUP BY", ("4 groups", "4 groups, one for each merchant"), "acc"),
                 ("count, sum", ("4 lines", "fold each group to 1 line"), "stone")], wide=wide)


FIG0 = figure(
    "Ten March payments become four lines, one for each merchant",
    "The rows of March through each step of the grouped query, from left to right.",
    fold(True), fold(False),
    "Counted on the test Mac: payment 15 failed and payment 20 has the status pending, so WHERE drops them before any group exists.")

TRY0 = psql("psql, database course", """
SELECT status, count(*), sum(amount_minor)
FROM payments
GROUP BY status
ORDER BY status;

SELECT merchant_id, count(*) AS payments, sum(amount_minor) AS volume
FROM payments
WHERE status = 'succeeded'
GROUP BY merchant_id
ORDER BY merchant_id;

SELECT merchant_id, status, count(*) FROM payments GROUP BY merchant_id;
""")

# ------------------------------------------------------------------ part 2
S1 = """Filter rows with `WHERE` and groups with `HAVING`. WHERE runs before the groups exist, so it cannot test an aggregate.

The fraud team wants the merchants with more than five succeeded payments. The first try failed on the test Mac:

```postgresql
SELECT merchant_id, count(*) FROM payments WHERE count(*) > 5 GROUP BY merchant_id;
ERROR:  aggregate functions are not allowed in WHERE
```

The logical order of the lesson on NULL explains it: FROM, WHERE, GROUP BY, HAVING, the select list, ORDER BY, LIMIT. WHERE looks at one row at a time, and no count exists yet. HAVING is the same kind of filter, one step later, on the folded lines:

```sql
SELECT merchant_id, count(*) AS payments
FROM payments
WHERE status = 'succeeded'      -- rows, before the groups
GROUP BY merchant_id
HAVING count(*) > 5             -- groups, after the fold
ORDER BY merchant_id;
```

It returned merchants 1 (7 payments), 4 (7) and 5 (6). A condition on single rows, such as `status = 'succeeded'`, belongs in WHERE, so PostgreSQL drops those rows before it groups them.

HAVING runs before the select list, so `HAVING volume > 100000` failed with `column "volume" does not exist`. Write the aggregate again: `HAVING sum(amount_minor) > 100000`. PostgreSQL accepted the alias `month` in `GROUP BY month`.

You can group by an expression. `to_char(created_at, 'YYYY-MM')` gives the month as text in the session time zone, `Etc/UTC` in the course container. That choice moves money between months. Payment 23 is at 00:00 on 1 April in UTC, and `AT TIME ZONE 'America/New_York'` gave 20:00 on 31 March. A report in New York time counts it in March. Write the zone that the business means into the query.

Next action: run the box, and predict which months pass the HAVING."""

FIG1 = figure(
    "HAVING keeps the three months whose volume is over 100,000",
    "The volume of the succeeded payments of each month, in cents. The dashed line is the HAVING limit.",
    bars([("2026-01", 184315, "184,315", "lilac"), ("2026-02", 65344, "65,344", "stone"), ("2026-03", 211132, "211,132", "lilac"),
          ("2026-04", 128880, "128,880", "lilac"), ("2026-05", 83909, "83,909", "stone"), ("2026-06", 46875, "46,875", "stone")],
         220000, "Bars: the monthly volume is 184,315 in January, 65,344 in February, 211,132 in March, 128,880 in April, "
         "83,909 in May and 46,875 in June. The limit is 100,000, so January, March and April pass.", 2,
         ref=(100000, "HAVING > 100,000")),
    bars([("2026-01", 184315, "184,315", "lilac"), ("2026-02", 65344, "65,344", "stone"), ("2026-03", 211132, "211,132", "lilac"),
          ("2026-04", 128880, "128,880", "lilac"), ("2026-05", 83909, "83,909", "stone"), ("2026-06", 46875, "46,875", "stone")],
         220000, "Bars of the monthly volume against a limit of 100,000: January, March and April pass.", 2, wide=False,
         ref=(100000, "> 100,000")),
    "Monthly sums on the test Mac. The query with `HAVING sum(amount_minor) > 100000` returned 2026-01, 2026-03 and 2026-04.")

TRY1 = psql("psql, database course", """
SELECT merchant_id, count(*) FROM payments WHERE count(*) > 5 GROUP BY merchant_id;

SELECT merchant_id, count(*) AS payments
FROM payments
WHERE status = 'succeeded'
GROUP BY merchant_id
HAVING count(*) > 5
ORDER BY merchant_id;

SELECT to_char(created_at, 'YYYY-MM') AS month, count(*) AS payments, sum(amount_minor) AS volume
FROM payments
WHERE status = 'succeeded'
GROUP BY month
HAVING sum(amount_minor) > 100000
ORDER BY month;
""")

# ------------------------------------------------------------------ part 3
S2 = """Put a condition on one aggregate with `FILTER`, and keep the group. A condition in WHERE removes the rows from each aggregate, and a group that loses all its rows disappears.

The fraud team wants one line for each merchant, with its succeeded and failed counts side by side. `GROUP BY merchant_id, status` has the numbers, but in rows: merchant 2 gets two lines. Turning values of rows into columns is a pivot:

```sql
SELECT merchant_id,
       count(*) FILTER (WHERE status = 'succeeded') AS succeeded,
       count(*) FILTER (WHERE status = 'failed')    AS failed,
       count(*)                                     AS total
FROM payments
GROUP BY merchant_id;
```

Each group is read one time, and the three counts keep different rows of it. On the test Mac it returned 6 lines, and merchant 1 showed 0 failed. Compare `WHERE status = 'failed' GROUP BY merchant_id`: it returned 3 lines, merchants 2, 4 and 7. Without FILTER, `sum(CASE WHEN status = 'failed' THEN 1 ELSE 0 END)` gives the same numbers.

Rates bring two traps:

1. `count(*) FILTER (WHERE status = 'failed') * 100 / count(*)` divides integers. For merchant 4, 1 failed of 8, it gave 12, not 12.5. Write `100.0 *`, and `round(..., 1)` gave 12.5.
2. A merchant with no payments puts 0 under the fraction. `SELECT 1/0` failed with `division by zero`. `nullif(x, 0)` gives NULL for 0, and a division by NULL gives NULL.

The lab adds a `LEFT JOIN` from merchants, as the lesson on joins showed. A merchant with no payments then gets one row with NULLs. `count(*)` counts that row: merchants 6 and 8 showed 1. `count(p.payment_id)` skips the NULL and showed 0.

Next action: run the box, and compute the failure rate of merchant 4 by hand first."""


def lines(filt):
    def draw(s, x, y):
        rows = [("1", 0), ("2", 3), ("3", 0), ("4", 1), ("5", 0), ("7", 1)]
        for i, (mid, f) in enumerate(rows):
            col, r = i % 2, i // 2
            cx, cy = x + 10 + col * 156, y + r * 40
            if filt:
                hue = "acc" if mid == "1" else ("lilac" if f else "mint")
                s.card(cx, cy, 144, 32, f"{mid}: {f} failed", hue)

        if not filt:
            for r, (mid, f) in enumerate([x_ for x_ in rows if x_[1]]):
                s.card(x + 10, y + r * 40, 300, 32, f"merchant {mid}: {f} failed", "lilac")
    return draw


L2 = ("Two versions of the failed count for each merchant. With WHERE status = 'failed', only merchants 2, 4 and 7 have a "
      "line. With FILTER, all 6 merchants with payments have a line, and merchants 1, 3 and 5 show 0 failed.")
V2 = [("WHERE status = 'failed': 3 lines", lines(False)), ("count(*) FILTER (...): 6 lines", lines(True))]
FIG2 = figure(
    "WHERE drops the merchants with no failure, and FILTER keeps them with a 0",
    "One card for each line of the result: the merchant id and its failed count.",
    compare(L2, 114, *V2), compare(L2, 114, *V2, wide=False),
    "Both queries ran on the test Mac over the 37 payments. Merchants 6 and 8 have no payments, so neither query shows them.")

TRY2 = psql("psql, database course", """
SELECT merchant_id,
       count(*) FILTER (WHERE metadata->>'channel' = 'web')     AS web,
       count(*) FILTER (WHERE metadata->>'channel' = 'ios')     AS ios,
       count(*) FILTER (WHERE metadata->>'channel' = 'android') AS android,
       count(*) FILTER (WHERE metadata->>'channel' = 'pos')     AS pos,
       count(*)                                                AS total
FROM payments
GROUP BY merchant_id
ORDER BY merchant_id;

SELECT merchant_id,
       count(*) AS total,
       count(*) FILTER (WHERE status = 'failed') AS failed,
       count(*) FILTER (WHERE status = 'failed') * 100 / count(*) AS pct_int,
       round(100.0 * count(*) FILTER (WHERE status = 'failed') / count(*), 1) AS failed_pct
FROM payments
GROUP BY merchant_id
ORDER BY merchant_id;
""")

# ------------------------------------------------------------------ part 4
S3 = """Add subtotal and total lines with `ROLLUP`, and label them with `GROUPING()`, not with `coalesce`. Both a rolled-up line and a real NULL key show NULL, and only `GROUPING()` can tell them apart.

The report wants the volume of each merchant, a subtotal for each country and a grand total. Three queries glued with `UNION ALL` repeat the FROM and the WHERE three times. Each part groups by a different set of keys, and SQL calls each set a grouping set:

```sql
GROUP BY GROUPING SETS ((m.country_code, m.name), (m.country_code), ())
```

`()` is the empty set, one group of all rows: the grand total. A ladder where each set drops the last key is so common that it has a short form, `ROLLUP (m.country_code, m.name)`. `CUBE (a, b)` gives each combination: `(a, b)`, `(a)`, `(b)` and `()`. On the test Mac, the ROLLUP of the succeeded payments returned 11 lines: 6 merchants, 4 country subtotals and the grand total of 720455. The CUBE of status and channel returned 17 lines.

In a subtotal line, a key that the set leaves out shows NULL. The US subtotal, 38804, has NULL as its merchant name, because it stands for three merchants. Now the trap. A payment with no channel has a NULL key in its own normal line. In the box, one such payment was added to the second quarter. With `coalesce(channel, 'all')`, the quarter showed two lines labelled `all`: the real NULL group (1 payment, 5000) and the subtotal (13 payments, 264664).

`GROUPING(col)` returns 1 when the line rolled `col` up, and 0 when the line holds a real value there, NULL included. `CASE WHEN GROUPING(...) = 1 THEN 'all' ELSE ... END` labelled only the subtotal. Sort with it too: `ORDER BY ..., GROUPING(channel), channel` puts each subtotal after its own lines.

Next action: run the box, and find the two lines labelled `all` in the second quarter."""


def labels(grouping):
    def draw(s, x, y):
        rows = [("web", "5", "lilac"), ("no channel", "1", "lilac"), ("subtotal", "13", "lilac")]
        for i, (what, n, _) in enumerate(rows):
            yy = y + i * 42
            s.card(x + 10, yy, 130, 32, f"{what}: {n}", "stone")
            s.line(x + 144, yy + 16, x + 176, yy + 16, "ln", True)
            if what == "web":
                lab_, hue = "web", "lilac"
            elif what == "no channel":
                lab_, hue = ("∅", "lilac") if grouping else ("all", "acc")
            else:
                lab_, hue = "all", "lilac"
            s.card(x + 180, yy, 130, 32, lab_, hue)
    return draw


L3 = ("Two versions of the channel label in the second quarter. With coalesce, the payment with no channel and the "
      "subtotal of 13 payments are both labelled all. With GROUPING, the payment with no channel keeps NULL, and only the "
      "subtotal is labelled all.")
V3 = [("coalesce(channel, 'all')", labels(False)), ("CASE WHEN GROUPING(...) = 1", labels(True))]
FIG3 = figure(
    "coalesce labels the real NULL group as a subtotal, and GROUPING does not",
    "Three lines of the second quarter (group: count of payments) and the label that each version gives.",
    compare(L3, 118, *V3), compare(L3, 118, *V3, wide=False),
    "From the box on the test Mac, with one payment with no channel added inside a transaction.")

TRY3 = psql("psql, database course", """
\\pset null '∅'
SELECT m.country_code, m.name, count(*) AS payments, sum(p.amount_minor) AS volume
FROM payments p JOIN merchants m ON m.merchant_id = p.merchant_id
WHERE p.status = 'succeeded'
GROUP BY ROLLUP (m.country_code, m.name)
ORDER BY m.country_code, m.name;

BEGIN;
INSERT INTO payments (card_id, merchant_id, amount_minor, status, created_at)
VALUES (8, 4, 5000, 'succeeded', '2026-05-10 12:00+00');
SELECT to_char(created_at, 'YYYY-"Q"Q') AS quarter,
       coalesce(metadata->>'channel', 'all') AS channel, count(*), sum(amount_minor)
FROM payments WHERE status = 'succeeded' AND created_at >= '2026-04-01'
GROUP BY ROLLUP (to_char(created_at, 'YYYY-"Q"Q'), metadata->>'channel')
ORDER BY 1, 2;
ROLLBACK;
""")

# ------------------------------------------------------------------ part 5
S4 = """Fold the child rows to one row for each parent before you join them. If not, the join repeats the parent, and the sum counts it two times. GROUP BY folds the rows that it gets, and it cannot see that two rows are one payment.

Each refund is a row in `refunds` with its `payment_id`. A payment can have many refunds, so payments and refunds are one to many. This query shows the payments of each merchant with their refunds:

```sql
SELECT p.merchant_id, count(*) AS rows, sum(p.amount_minor) AS paid, sum(r.amount_minor) AS refunded
FROM payments p
LEFT JOIN refunds r ON r.payment_id = p.payment_id
WHERE p.status = 'succeeded'
GROUP BY p.merchant_id;
```

On the test Mac, Harbor Hotel, merchant 5, showed 7 rows and `paid` 383500. It has 6 succeeded payments with a sum of 335500. Payment 5 (48000) has two refunds, 12000 and 6000, so the join made two rows for it, as the lesson on joins showed. Its amount went into the sum two times. No error came, and five of the six merchants were right.

The fix folds the refunds first, in a subquery in FROM:

```sql
LEFT JOIN (SELECT payment_id, sum(amount_minor) AS refunded
           FROM refunds GROUP BY payment_id) r ON r.payment_id = p.payment_id
```

The subquery returns one row at most for each payment, so the join cannot repeat one. Harbor Hotel then showed 6 payments, 335500 paid and 18000 refunded.

`sum(DISTINCT p.amount_minor)` is no fix. It adds each different value one time. It gave 335500 for Harbor Hotel by luck. It gave 825 in place of 1375 for Metro Transit (275, 275, 275 and 550), and 302348 in place of 340346 for Volt Electronics. `count(DISTINCT p.payment_id)` is safe, because each id is unique. Sums need the fold first.

Next action: run the box, and compare `paid` with `paid_distinct` for merchants 3, 4 and 5."""


def double(fixed):
    def draw(s, x, y):
        s.card(x + 60, y, 200, 34, "payment 5: 48000", "peach")
        s.line(x + 160, y + 38, x + 160, y + 54, "ln", True)
        if fixed:
            s.card(x + 10, y + 58, 300, 34, "1 row: refunds folded to 18000", "stone")
            s.line(x + 160, y + 96, x + 160, y + 112, "ln", True)
            s.card(x + 60, y + 116, 200, 34, "paid: 335500", "acc")
        else:
            s.card(x + 10, y + 58, 145, 34, "row: 12000", "stone")
            s.card(x + 165, y + 58, 145, 34, "row: 6000", "stone")
            s.line(x + 160, y + 96, x + 160, y + 112, "ln", True)
            s.card(x + 60, y + 116, 200, 34, "paid: 383500", "lilac")
    return draw


L4 = ("Two versions of the Harbor Hotel total. Join then sum: payment 5 of 48000 joins its two refunds, makes two rows, and "
      "the paid sum is 383500. Fold then join: the refunds of payment 5 fold to one row of 18000, and the paid sum is 335500.")
V4 = [("Join, then sum", double(False)), ("Fold the refunds, then join", double(True))]
FIG4 = figure(
    "Two refunds make two rows of payment 5, so the hotel total grows by 48000",
    "Payment 5 through each version of the query, from the top to the bottom, and the paid sum of merchant 5.",
    compare(L4, 150, *V4), compare(L4, 150, *V4, wide=False),
    "Both sums from the box on the test Mac. 383500 minus 335500 is 48000, the amount of payment 5.")

TRY4 = psql("psql, database course", """
SELECT p.merchant_id, count(*) AS rows,
       sum(p.amount_minor) AS paid, sum(DISTINCT p.amount_minor) AS paid_distinct
FROM payments p
LEFT JOIN refunds r ON r.payment_id = p.payment_id
WHERE p.status = 'succeeded'
GROUP BY p.merchant_id
ORDER BY p.merchant_id;

SELECT p.merchant_id, count(*) AS payments, sum(p.amount_minor) AS paid,
       coalesce(sum(r.refunded), 0) AS refunded
FROM payments p
LEFT JOIN (SELECT payment_id, sum(amount_minor) AS refunded
           FROM refunds GROUP BY payment_id) r ON r.payment_id = p.payment_id
WHERE p.status = 'succeeded'
GROUP BY p.merchant_id
ORDER BY p.merchant_id;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-04",
 "format": 2,
 "title": "Aggregation: GROUP BY, FILTER, ROLLUP and GROUPING SETS",
 "minutes": 60,
 "goal": "By the end, you can fold rows into one line for each group and choose WHERE, HAVING or FILTER for a condition. You can also add subtotals with ROLLUP and find the join that counts a payment two times.",
 "before": [
  {"id": "sql-03", "idea": "A join returns one row for each pair that matches, so a parent comes back once for each child."},
  {"id": "sql-01", "idea": "A SELECT runs in the logical order FROM, WHERE, the select list, ORDER BY, and aggregates skip NULL."}
 ],
 "warmup": {
  "q": "Eight merchants use the app, and six of them have at least one payment. How many lines does `SELECT merchant_id, count(*) FROM payments GROUP BY merchant_id` return?",
  "options": ["8, with 0 for the two merchants with no payments", "6", "37, one for each payment", "1, because `count(*)` counts the whole table"],
  "answer": 1,
  "why": "On the test Mac, it returned 6 lines. GROUP BY makes a group for each value that it finds in the rows of `payments`, and merchants 6 and 8 have no row there. To list all 8 with a 0, start from `merchants` and use a `LEFT JOIN` with `count(p.payment_id)`, as part 3 shows."
 },
 "sections": [
  {"h": "One line per shop: GROUP BY sorts rows into piles and folds each pile", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Table expressions (GROUP BY and HAVING)", "url": PG + "queries-table-expressions.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Aggregate functions", "url": PG + "functions-aggregate.html", "kind": "docs"}],
   "try": {"title": "Fold the payments into groups", "minutes": 3,
    "steps": [f"From the `labs` folder, start PostgreSQL 18 with `{UP}`, and open psql with `{PSQL}`.",
              "Predict the number of lines of the first two queries, then run them.",
              "Run the third query, and read the error. Merchant 2 has payments with the status succeeded and failed: which status goes on its line?"],
    "code": TRY0,
    "expect": "The first query returns 3 lines: failed 5 and 99520, pending 2 and 7700, succeeded 30 and 720455. The second returns 6 lines, not 8:\n\n```text\n merchant_id | payments | volume\n-------------+----------+--------\n           1 |        7 |  32934\n           2 |        3 |   5805\n           3 |        4 |   1375\n           4 |        7 | 340346\n           5 |        6 | 335500\n           7 |        3 |   4495\n```\n\nThe third fails with `column \"payments.status\" must appear in the GROUP BY clause or be used in an aggregate function`."}},
  {"h": "Filtering before and after the fold: WHERE and HAVING", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: SELECT (the HAVING clause)", "url": PG + "sql-select.html", "kind": "docs"}],
   "try": {"title": "Filter rows, then filter groups", "minutes": 4,
    "steps": ["Run the first query, and read the error.",
              "Predict which merchants pass the HAVING, then run the second query.",
              "Run the monthly query. Then change its HAVING to `HAVING volume > 100000`, and run it again."],
    "code": TRY1,
    "expect": "The first query fails with `ERROR:  aggregate functions are not allowed in WHERE`. The second returns merchants 1 (7), 4 (7) and 5 (6). The monthly query keeps 3 of the 6 months:\n\n```text\n  month  | payments | volume\n---------+----------+--------\n 2026-01 |        5 | 184315\n 2026-03 |        8 | 211132\n 2026-04 |        5 | 128880\n```\n\n`HAVING volume > 100000` fails with `ERROR:  column \"volume\" does not exist`."}},
  {"h": "Two counts side by side: FILTER folds only the rows it names", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Aggregate expressions (FILTER)", "url": PG + "sql-expressions.html", "kind": "docs"}],
   "try": {"title": "Turn channels into columns", "minutes": 4,
    "steps": ["Run the pivot. `metadata->>'channel'` reads the channel of a payment. Check that the four channel columns add up to `total` on each line.",
              "Compute the failure rate of merchant 4 by hand: 1 failed payment of 8.",
              "Run the second query, and compare `pct_int` with `failed_pct` for merchant 4."],
    "code": TRY2,
    "expect": "The pivot has 6 lines. Merchant 1 shows web 3, ios 0, android 1, pos 4, total 8. Merchant 5 shows web 6 and total 6. In the second query, merchant 4 has `pct_int` 12 and `failed_pct` 12.5, and merchant 2 has 50 and 50.0."}},
  {"h": "Subtotals and a grand total in one query: ROLLUP and GROUPING SETS", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: GROUPING SETS, CUBE and ROLLUP", "url": PG + "queries-table-expressions.html#QUERIES-GROUPING-SETS", "kind": "docs"}],
   "try": {"title": "Subtotals with ROLLUP", "minutes": 5,
    "steps": ["Run the first query. Find the four country subtotals and the grand total.",
              "Run the transaction up to its SELECT. It adds one payment with no channel.",
              "Find the two lines labelled `all` in the second quarter, then run `ROLLBACK`."],
    "code": TRY3,
    "expect": "The ROLLUP returns 11 lines. The US subtotal is 14 payments and 38804, and the last line is ∅, ∅, 30, 720455. In the second query, the second quarter has two `all` lines:\n\n```text\n quarter | channel | count |  sum\n---------+---------+-------+--------\n 2026-Q2 | all     |     1 |   5000\n 2026-Q2 | all     |    13 | 264664\n```\n\nThe first is the payment with no channel, and the second is the subtotal."}},
  {"h": "The payment counted twice: joining before you add up", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Table expressions (subqueries in FROM)", "url": PG + "queries-table-expressions.html", "kind": "docs"}],
   "try": {"title": "Count a payment two times, then stop", "minutes": 4,
    "steps": ["Run the first query. Compare `paid` and `paid_distinct` for merchants 3, 4 and 5.",
              "Run the second query, which folds the refunds first. Which merchant has a `payments` count that differs from its `rows`?",
              "Leave psql with `\\q`, and stop the database with `docker compose -f env/postgres.yml down`."],
    "code": TRY4,
    "expect": "Merchant 5 shows `paid` 383500 and `paid_distinct` 335500, merchant 3 shows 1375 and 825, and merchant 4 shows 340346 and 302348. The second query gives merchant 5 6 payments, 335500 paid and 18000 refunded, where the first query had 7 rows."}}
 ],
 "analogy": "Picture a shoebox of paper receipts after a day of sales. You sort them into one tray for each shop, count the receipts in each tray, and write the total on the label of the tray. Each receipt is a row, each tray is a group, the shop is the key, and the total on the label is the aggregate. A shop with no receipts gets no tray. This is the picture of the video of part 1.\n\nThe picture breaks at the join of part 5. The join puts two photocopies of one receipt into the tray, one for each refund. A person sees the copy. GROUP BY adds it.",
 "in_your_world": "You meet this in each dashboard query and each report endpoint. A count of orders that joins order items or shipments first counts items, not orders. A success rate computed in SQL needs `100.0 *` and `nullif`, or a merchant with no traffic crashes the report. A monthly report must name its time zone. A total line built with `coalesce` mixes real NULL keys with the total.",
 "mistake": "The usual mistake is a sum over a join to a one-to-many table. The query runs, five totals are right, and one total grows with no error. The fix is to fold the child table to one row for each key in a subquery, then join. `sum(DISTINCT ...)` is not a fix: it merges two real payments with the same amount.",
 "worked": {
  "title": "One report: failed counts per merchant with a total line",
  "steps": [
   {"say": "The fraud team wants, for each merchant with at least one failure, the succeeded count, the succeeded volume and the failed count. Use FILTER, because each column reads different rows of the same group.", "lang": "sql",
    "code": "SELECT merchant_id,\n       count(*) FILTER (WHERE status = 'succeeded')          AS succeeded,\n       sum(amount_minor) FILTER (WHERE status = 'succeeded') AS volume,\n       count(*) FILTER (WHERE status = 'failed')             AS failed\nFROM payments\nGROUP BY merchant_id;"},
   {"say": "Keep only the merchants with a failure. That is a test on a group, so it goes in HAVING. Add the grand total with ROLLUP, and label it with GROUPING.", "lang": "sql",
    "code": "SELECT CASE WHEN GROUPING(merchant_id) = 1 THEN 'all' ELSE merchant_id::text END AS merchant,\n       count(*) FILTER (WHERE status = 'succeeded')          AS succeeded,\n       sum(amount_minor) FILTER (WHERE status = 'succeeded') AS volume,\n       count(*) FILTER (WHERE status = 'failed')             AS failed\nFROM payments\nGROUP BY ROLLUP (merchant_id)\nHAVING count(*) FILTER (WHERE status = 'failed') > 0\nORDER BY GROUPING(merchant_id), merchant_id;"},
   {"say": "On the test Mac it returned merchants 2, 4 and 7, then the `all` line with the totals of each merchant. A `WHERE status = 'failed'` in place of FILTER removes the succeeded rows from each aggregate, so `succeeded` and `volume` lose their values.", "lang": "text",
    "code": " merchant | succeeded | volume | failed\n----------+-----------+--------+--------\n 2        |         3 |   5805 |      3\n 4        |         7 | 340346 |      1\n 7        |         3 |   4495 |      1\n all      |        30 | 720455 |      5"}
  ]
 },
 "lab": {
  "title": "A status pivot, a rollup with correct labels, and a sum that counts once",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l04/merchant_status_report.sql",
            f"{lab}/main/resources/sfz/sql/l04/quarterly_channel_rollup.sql",
            f"{lab}/main/resources/sfz/sql/l04/customer_net_spend.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 6 failed. Each failure prints the expected rows next to yours.",
   "In `merchant_status_report.sql`, list all 8 merchants with a count for each status and a failure percentage. Check merchant 4: 12.5.",
   "In `quarterly_channel_rollup.sql`, add quarter subtotals and a grand total with ROLLUP, and label them `all` with `GROUPING()`.",
   "`customer_net_spend.sql` joins the refunds and then adds up, so payment 5 counts two times. Fold the refunds first.",
   "Run the tests until all 6 pass. Each exercise has a second test that adds rows first."
  ],
  "hints": [
   "For a merchant with no payments, the `LEFT JOIN` makes one row of NULLs: count a column of `payments`, not `*`.",
   "A payment with no channel must keep a NULL channel. `coalesce` cannot tell its NULL from a subtotal; `GROUPING()` can.",
   "Fold `refunds` by `payment_id` in a subquery, then join it with a `LEFT JOIN` and `coalesce(..., 0)`."
  ],
  "done_when": "All 6 tests in `AggregationTest` pass."
 },
 "drill": {
  "title": "A grouped report from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write one query over `merchants` that lists each country with more than one merchant, and its count. On the test Mac the answer is one line: US, 3. Then compare with the answer.",
  "answer": {"lang": "sql", "title": "countries.sql",
             "src": "SELECT country_code, count(*)\nFROM merchants\nGROUP BY country_code\nHAVING count(*) > 1\nORDER BY country_code;\n"}
 },
 "recap": [
  "`GROUP BY` sorts rows into groups by a key and folds each group into one line: 10 March payments became 4 lines.",
  "`WHERE` filters rows before the groups, and `HAVING` filters the folded lines after them.",
  "`FILTER` puts a condition on one aggregate and keeps the group, where `WHERE` drops the group.",
  "`ROLLUP` adds subtotals and a total, and `GROUPING()` tells a rolled-up NULL from a real one.",
  "A join to many children repeats the parent, so fold the children first: Harbor Hotel was 383500 and is 335500."
 ],
 "quiz": [
  {"q": "`SELECT country_code, count(*) FROM merchants WHERE count(*) > 1 GROUP BY country_code` fails. What is the fix?",
   "options": ["Move the condition to `HAVING count(*) > 1`", "Add `count(*)` to the GROUP BY",
               "Write `WHERE count > 1`", "Add DISTINCT to the SELECT"],
   "answer": 0,
   "why": "WHERE runs on single rows, before any group exists. On the test Mac it failed with `aggregate functions are not allowed in WHERE`. HAVING runs on the folded lines."},
  {"q": "Merchants 2, 4 and 7 have payments with the status failed, and 6 merchants have payments. How many lines does `SELECT merchant_id, count(*) FROM payments WHERE status = 'failed' GROUP BY merchant_id` return?",
   "options": ["6, with 0 for the merchants with no failure", "8", "3", "5, one for each failed payment"],
   "answer": 2,
   "why": "WHERE removes the other rows before the grouping, so only merchants 2, 4 and 7 start a group. `count(*) FILTER (WHERE status = 'failed')` keeps the 6 merchants and shows 0."},
  {"q": "A report joins `payments` to `refunds` with a `LEFT JOIN` and sums `p.amount_minor` for each merchant. Payment 5 has two refunds. What occurs?",
   "options": ["The join fails, because a payment has two matches", "Payment 5 counts one time, because GROUP BY removes copies",
               "Payment 5 counts two times, and its merchant total is too high", "Payment 5 drops out"],
   "answer": 2,
   "why": "The join returns one row for each pair that matches, so payment 5 comes back two times. On the test Mac, Harbor Hotel showed 383500 in place of 335500.",
   "from": "sql-03"},
  {"q": "A ROLLUP report labels the total lines with `coalesce(channel, 'all')`. One payment has no channel. What does the report show?",
   "options": ["An error on the NULL channel", "Two lines labelled `all` in its quarter",
               "The payment is left out of the subtotal", "Nothing different"],
   "answer": 1,
   "why": "The real NULL group and the subtotal both show NULL as the channel, and `coalesce` labels both. On the test Mac, the second quarter showed `all` for 1 payment and for 13. `GROUPING()` labels only the rolled-up line."},
  {"q": "`count(*) FILTER (WHERE status = 'failed') * 100 / count(*)` gives 12 for 1 failed payment of 8. Why?",
   "options": ["FILTER rounds down", "The division of two integers drops the fraction",
               "count(*) skips NULL rows", "PostgreSQL rounds percentages to integers"],
   "answer": 1,
   "why": "Both sides are integers, so the result is an integer. `round(100.0 * ... / count(*), 1)` gave 12.5 on the test Mac."}
 ],
 "terms": [
  {"term": "Aggregate function", "plain": "A function that takes many values and returns one: count, sum, avg, min, max."},
  {"term": "Group", "plain": "The rows that have the same value of the GROUP BY key; each group becomes one line."},
  {"term": "HAVING", "plain": "A filter on the folded lines, after GROUP BY."},
  {"term": "FILTER", "plain": "A condition on one aggregate: it reads only the rows that pass."},
  {"term": "Grouping set", "plain": "One set of keys to group by; GROUPING SETS lists several in one query."},
  {"term": "ROLLUP", "plain": "Grouping sets that drop the last key one at a time, down to the grand total."},
  {"term": "GROUPING()", "plain": "1 when the line rolled the column up, 0 when the line holds a real value there."}
 ],
 "explain_back": {
  "prompt": "A teammate sees 383500 for Harbor Hotel in a report that joins payments to refunds, and 335500 in a plain sum of its payments. Explain the difference, and give the fix.",
  "answer": "Payment 5 of Harbor Hotel has two refunds. The `LEFT JOIN` returns one row for each refund, so payment 5 comes back two times, and its 48000 goes into the sum two times: 335500 plus 48000 is 383500. GROUP BY cannot see that the two rows are one payment. Fold the refunds by `payment_id` in a subquery first, so each payment has one row at most, then join and sum. `sum(DISTINCT ...)` is not a fix, because two real payments can have the same amount."
 },
 "deeper": {
  "minutes": 5,
  "body": "`CUBE (status, channel)` gives the totals across and down a grid. On the test Mac it returned 17 lines over the 37 payments. They are the 9 combinations that occur, a subtotal for each status (3) and each channel (4), and the grand total. The CUBE lines with ∅ in both columns are the grand total, so label them with `GROUPING()` as in part 4.\n\nThe PostgreSQL 18 docs of GROUPING SETS also describe `ROLLUP (a, (b, c))`, where `(b, c)` acts as one key. Not measured here."
 },
 "sources": [
  {"title": "PostgreSQL 18: Table expressions (GROUP BY, HAVING, GROUPING SETS)", "url": PG + "queries-table-expressions.html"},
  {"title": "PostgreSQL 18: Aggregate functions", "url": PG + "functions-aggregate.html"},
  {"title": "PostgreSQL 18: Aggregate expressions (FILTER)", "url": PG + "sql-expressions.html"},
  {"title": "PostgreSQL 18: SELECT", "url": PG + "sql-select.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/sql04_stage.py), added by another agent
from sql04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
