"""Lesson sql-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql06.py

The running example: the double charge of Farid Haddad (card 8, account 106): payments 17 and 18, 189.99 each at Volt
Electronics (merchant 4), 2 minutes 10 seconds apart, and the refund of payment 18. The data is the course database
`course` (labs/env/postgres.yml, PostgreSQL 18.7) and, for one plan, the schema `big` (labs/env/seed/load-big.sql).
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text
names. The runs are listed in brief/retrofit/sql-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, flow, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"

# ------------------------------------------------------------------ part 1 (the video "window-functions" sits here)
S0 = """Write `OVER (PARTITION BY ...)` after an aggregate, and PostgreSQL puts the result on each row and keeps each row. That is a window function.

Farid Haddad opens his bank app and sees 189.99 at Volt Electronics two times, two minutes apart: payments 17 and 18. Support wants to see each March payment next to the March total of its merchant, to find more cases like his.

`GROUP BY merchant_id` gives the totals, but it folds the rows. On the test Mac (Apple M2 Max, PostgreSQL 18.7 in Docker), the 8 succeeded March payments became 4 rows. With `payment_id` in the select list, the query failed:

```text
ERROR:  column "payments.payment_id" must appear in the GROUP BY clause or be used in an aggregate function
```

After the fold, one row stands for a whole merchant, so no single payment id exists. A window keeps the rows:

```sql
SELECT payment_id, merchant_id, amount_minor,
       sum(amount_minor) OVER (PARTITION BY merchant_id) AS merchant_total
FROM payments
WHERE status = 'succeeded'
  AND created_at >= '2026-03-01' AND created_at < '2026-04-01';
```

For each row, PostgreSQL reads a set of related rows, the window of the row. `PARTITION BY merchant_id` says which rows are related: the rows with the same merchant. Such a set is a partition. Payments 17, 18 and 19 are the partition of merchant 4, so each of them shows 56997. Eight rows go in, and eight rows come out.

Now that the total is on the row, you can divide by it. Each Volt payment is 33.3% of the March total of Volt. `OVER ()` with nothing inside makes the whole result one partition: each row then shows the month total, 211132.

What does it cost? PostgreSQL sorts the rows by the partition first, so that each partition is together. That sort is the main cost of a window, and the last part measures it.

Next action: run the box, and check that payments 17, 18 and 19 show one total."""


def keep(window):
    def draw(s, x, y):
        for i, t in enumerate(("payment 17", "payment 18", "payment 19")):
            s.card(x + 10, y + i * 52, 130, 40, t, "lilac", sub="18999")
        if window:
            for i in range(3):
                s.line(x + 144, y + 20 + i * 52, x + 176, y + 20 + i * 52, "ln", True)
                s.card(x + 180, y + i * 52, 130, 40, "56997", "acc" if i == 1 else "butter", sub="merchant_total")
            s.text(x + 160, y + 178, "3 rows in, 3 rows out", "cap mute")
        else:
            for i in range(3):
                s.line(x + 144, y + 20 + i * 52, x + 176, y + 70, "ln", True)
            s.card(x + 180, y + 50, 130, 40, "merchant 4", "butter", sub="56997")
            s.text(x + 160, y + 178, "3 rows in, 1 row out", "cap mute")
    return draw


L0 = ("Two versions of one total. GROUP BY folds payments 17, 18 and 19 into one row for merchant 4 with 56997. "
      "The window function keeps the three payments and writes 56997 next to each of them.")
V0 = [("GROUP BY merchant_id", keep(False)), ("sum(...) OVER (PARTITION BY ...)", keep(True))]
FIG0 = figure(
    "GROUP BY folds the rows of a merchant into one; a window keeps each row",
    "The three March payments of Volt Electronics (merchant 4), two ways. Amounts in cents.",
    compare(L0, 190, *V0), compare(L0, 190, *V0, wide=False),
    "On the test Mac, the GROUP BY returned 4 rows for March and the window returned 8.")

TRY0 = psql("psql, database course", """
SELECT payment_id, merchant_id, amount_minor,
       sum(amount_minor) OVER (PARTITION BY merchant_id) AS merchant_total,
       round(100.0 * amount_minor / sum(amount_minor) OVER (PARTITION BY merchant_id), 1) AS pct
FROM payments
WHERE status = 'succeeded'
  AND created_at >= '2026-03-01' AND created_at < '2026-04-01'
ORDER BY merchant_id, payment_id;

SELECT payment_id, merchant_id, amount_minor,
       sum(amount_minor) OVER () AS month_total
FROM payments
WHERE status = 'succeeded'
  AND created_at >= '2026-03-01' AND created_at < '2026-04-01'
ORDER BY merchant_id, payment_id;
""")

# ------------------------------------------------------------------ part 2
S1 = """Put `ORDER BY` inside `OVER`, and a ranking function gives each row its place. Choose the function by what it does with ties.

The fraud team wants each succeeded payment by size, the largest first:

```sql
SELECT payment_id, amount_minor,
       row_number() OVER (ORDER BY amount_minor DESC) AS row_number,
       rank()       OVER (ORDER BY amount_minor DESC) AS rank,
       dense_rank() OVER (ORDER BY amount_minor DESC) AS dense_rank
FROM payments
WHERE status = 'succeeded';
```

There is no `PARTITION BY`, so the 30 payments share one window. Payments 17, 18 and 19 all have 18999. Rows that sort as equal are peers. On the test Mac, the three functions gave this:

| payment | amount_minor | row_number | rank | dense_rank |
|---|---|---|---|---|
| 28 | 23450 | 10 | 10 | 10 |
| 17, 18, 19 | 18999 | 12, 13, 11 | 11, 11, 11 | 11, 11, 11 |
| 7 | 6120 | 14 | 14 | 12 |

- `row_number()` counts 1, 2, 3 and breaks the tie in the order that the rows reached the sort. In this run, payment 19 got 11. Nothing in SQL fixes that order.
- `rank()` gives peers one place and then skips, as a race does: three payments share 11th place, and the next one is 14th.
- `dense_rank()` gives peers one place and does not skip. 6120 is the 12th different amount.

Choose by the question. For exactly one row for each place, such as a page of results, use `row_number()`, and end its `ORDER BY` with a unique column: `ORDER BY amount_minor DESC, payment_id`. For places that ties share, use `rank()`. For the n-th largest different value, use `dense_rank()`.

Add `PARTITION BY`, and the count starts again in each partition. With `rank() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC)`, the ride of 5.50 is first at Metro Transit (merchant 3), and its three rides of 2.75 share second place.

Next action: run the first query of the box, and find payment 7 in the three columns."""

TRY1 = psql("psql, database course", """
SELECT payment_id, amount_minor,
       row_number() OVER (ORDER BY amount_minor DESC) AS row_number,
       rank()       OVER (ORDER BY amount_minor DESC) AS rank,
       dense_rank() OVER (ORDER BY amount_minor DESC) AS dense_rank
FROM payments
WHERE status = 'succeeded'
ORDER BY amount_minor DESC, payment_id
LIMIT 14;

SELECT merchant_id, payment_id, amount_minor,
       rank() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC) AS place
FROM payments
WHERE status = 'succeeded' AND merchant_id IN (3, 4)
ORDER BY merchant_id, place, payment_id;
""")

# ------------------------------------------------------------------ part 3
S2 = """Use `lag(x)` to read `x` from the row before the current row, in the order of the window. Then a duplicate charge is one row and the row before it.

Support wants each case like Farid's. That is a succeeded payment with the same card, merchant and amount as a payment up to 5 minutes before it.

A self-join can pair the rows, but it pairs each row with each match. Three equal charges in 5 minutes give three pairs: 1 and 2, 1 and 3, 2 and 3. You want two: each charge with the one just before it. `lag` gives exactly that:

```sql
SELECT payment_id, created_at,
       lag(payment_id) OVER w AS prev_id,
       created_at - lag(created_at) OVER w AS since_prev
FROM payments
WHERE status = 'succeeded'
WINDOW w AS (PARTITION BY card_id, merchant_id, amount_minor ORDER BY created_at);
```

`lead(x)` reads the row after. Both give NULL when there is no such row, and `lag(x, 2)` reads two rows back. The `WINDOW` clause names the window one time, so the functions share it with `OVER w`.

The partition is the meaning of "the same charge": one card, one merchant, one amount. In time order, the row before is the same charge, made earlier. On the test Mac, payment 18 had `prev_id` 17 and `since_prev` `00:02:10`. Each other payment of merchant 4 had NULL.

The partition is also where this query goes wrong. Leave out `card_id`, and the window means "same merchant, same amount". Payment 19 is a purchase of 189.99 by Chloe Martin with card 4, three days later. On the test Mac, it then got `prev_id` 18 and `since_prev` `3 days 04:17:50`. The 5-minute check saves you at Volt. At Metro Transit, where each ride is 2.75, two riders can tap in a minute apart, and the check does not save you.

Say the meaning of "the same thing" in words first. Then put exactly those columns in `PARTITION BY`.

Next action: run the two queries of the box, and find the row that changes."""


def lagfig(right):
    def draw(s, x, y):
        x -= 12
        rows = [("17", "card 8"), ("18", "card 8"), ("19", "card 4")]
        for i, (p, c) in enumerate(rows):
            s.card(x + 100, y + i * 56, 120, 40, "payment " + p, "lilac", sub=c)
        s.line(x + 96, y + 76, x + 60, y + 76, "ln-r")
        s.line(x + 60, y + 76, x + 60, y + 20, "ln-r")
        s.line(x + 60, y + 20, x + 92, y + 20, "ln-r", True)
        s.text(x + 52, y + 52, "lag", "cap mute", "end")
        if right:
            s.card(x + 236, y + 112, 76, 40, "NULL", "acc")
            s.line(x + 224, y + 132, x + 232, y + 132, "ln")
            s.text(x + 160, y + 182, "card 4 starts its own partition", "cap mute")
        else:
            s.line(x + 224, y + 132, x + 262, y + 132, "ln-r")
            s.line(x + 262, y + 132, x + 262, y + 76, "ln-r")
            s.line(x + 262, y + 76, x + 228, y + 76, "ln-r", True)
            s.text(x + 270, y + 108, "lag", "cap mute", "start")
            s.text(x + 160, y + 182, "19 points to 18: a false duplicate", "cap mute")
    return draw


L2 = ("Two versions of one window over payments 17, 18 and 19. Partitioned by merchant and amount only, lag of "
      "payment 19 points back to payment 18, a purchase on another card. Partitioned by card, merchant and amount, "
      "payment 18 points back to 17, and payment 19 starts its own partition and gets NULL.")
V2 = [("PARTITION BY merchant, amount", lagfig(False)), ("PARTITION BY card, merchant, amount", lagfig(True))]
FIG2 = figure(
    "With the card in the partition, only payment 18 has a row before it",
    "Three payments of 18999 at Volt Electronics, in time order. A dashed arrow is the value that `lag` reads.",
    compare(L2, 192, *V2), compare(L2, 192, *V2, wide=False),
    "On the test Mac, the window without `card_id` gave payment 19 the previous id 18, 3 days 04:17:50 earlier.")

TRY2 = psql("psql, database course", """
SELECT payment_id, card_id, amount_minor, created_at,
       lag(payment_id) OVER w AS prev_id,
       created_at - lag(created_at) OVER w AS since_prev
FROM payments
WHERE status = 'succeeded' AND merchant_id = 4
WINDOW w AS (PARTITION BY card_id, merchant_id, amount_minor ORDER BY created_at)
ORDER BY created_at;

SELECT payment_id, card_id, amount_minor, created_at,
       lag(payment_id) OVER w AS prev_id,
       created_at - lag(created_at) OVER w AS since_prev
FROM payments
WHERE status = 'succeeded' AND merchant_id = 4
WINDOW w AS (PARTITION BY merchant_id, amount_minor ORDER BY created_at)
ORDER BY created_at;
""")

# ------------------------------------------------------------------ part 4
S3 = """Add `ORDER BY` to the window of a `sum`, and each row gets the sum up to itself: a running total.

Farid's statement must show his balance after each line, so that he sees the double charge and the refund. The table `ledger_entries` has one row for each change of a balance: positive for money in, negative for money out. Farid's account is 106.

```sql
SELECT entry_id, entry_type, amount_minor, created_at,
       sum(amount_minor) OVER (ORDER BY created_at, entry_id) AS balance_minor
FROM ledger_entries
WHERE account_id = 106;
```

With no `ORDER BY`, the window of a row is its full partition, and each row shows the same total. On the test Mac, that printed 29281 on all 5 rows. With `ORDER BY`, the window runs from the first row up to the current row. PostgreSQL sorts one time and carries the sum from row to row: one addition for each row. A correlated subquery that adds the earlier entries again for each line does about n²/2 additions.

On the test Mac, the statement read 50000 after the deposit and 31001 after payment 17. It read 12002 after the double charge, 31001 after the refund, and 29281 after the last purchase. The last line is the stored balance `accounts.balance_minor`, 29281. That makes a cheap check that the stored copy and the entries agree.

For the statements of all accounts in one query, add `PARTITION BY account_id`. The running sum then starts again at each account. `count(*)`, `avg` and `max` work the same way: a running count, a running average, the largest so far.

End the `ORDER BY` of a running total with a unique column, as `entry_id` is here. The set of rows that the sum reads is the frame of the window. With `ORDER BY created_at` alone, the default frame takes in each row with the same `created_at`, so tied rows show one balance. The lesson "Window frames and gaps-and-islands" shows that on a real account.

Next action: run the box, and find the line of the double charge."""

FIG3 = figure(
    "The running balance drops to 12002 at the double charge, and the refund puts it back",
    "The balance of account 106 after each ledger entry, in cents, in time order.",
    bars([("deposit", 50000, "50000", "lilac"), ("payment 17", 31001, "31001", "lilac"),
          ("payment 18 (double)", 12002, "12002", "lilac"), ("refund of 18", 31001, "31001", "lilac"),
          ("payment 33", 29281, "29281", "lilac")], 50000,
         "Bars of the running balance of account 106: 50000 after the deposit, 31001 after payment 17, 12002 after "
         "the double charge, 31001 after the refund, 29281 after payment 33.", 2),
    bars([("deposit", 50000, "50000", "lilac"), ("payment 17", 31001, "31001", "lilac"),
          ("payment 18 (double)", 12002, "12002", "lilac"), ("refund of 18", 31001, "31001", "lilac"),
          ("payment 33", 29281, "29281", "lilac")], 50000,
         "Bars of the running balance of account 106, from 50000 down to 12002 at the double charge and back to 31001.",
         2, wide=False),
    "`sum(amount_minor) OVER (ORDER BY created_at, entry_id)` on the test Mac. The last value is `accounts.balance_minor`.")

TRY3 = psql("psql, database course", """
SELECT entry_id, entry_type, payment_id, amount_minor, created_at,
       sum(amount_minor) OVER (ORDER BY created_at, entry_id) AS balance_minor
FROM ledger_entries
WHERE account_id = 106
ORDER BY created_at, entry_id;

SELECT balance_minor FROM accounts WHERE account_id = 106;

SELECT entry_id, amount_minor,
       sum(amount_minor) OVER () AS balance_minor
FROM ledger_entries
WHERE account_id = 106
ORDER BY created_at, entry_id;
""")

# ------------------------------------------------------------------ part 5
S4 = """Compute the window in a subquery or a CTE, and filter on its result in the query around it. PostgreSQL does not allow a window function in WHERE.

To finish the duplicate finder, you keep only the rows with `since_prev` of 5 minutes or less. On the test Mac, a window function in WHERE failed:

```text
ERROR:  window functions are not allowed in WHERE
```

Why? The PostgreSQL 18 docs say that window functions run after grouping, aggregation and HAVING. They are part of the select list, which comes before DISTINCT, ORDER BY and LIMIT. While WHERE runs, no window result exists. So go one level up:

```sql
SELECT payment_id, card_id, created_at
FROM (SELECT payment_id, card_id, created_at,
             created_at - lag(created_at) OVER (
                 PARTITION BY card_id, merchant_id, amount_minor
                 ORDER BY created_at) AS since_prev
      FROM payments
      WHERE status = 'succeeded') AS s
WHERE since_prev <= interval '5 minutes';
```

On the test Mac, it returned one row: payment 18. The two WHERE clauses do different jobs. The inner one runs before the window and decides which rows it sees, so a failed attempt is never "the charge before". The outer one runs after the window. PostgreSQL 18 has no `QUALIFY` clause for this: on the test Mac, `QUALIFY` gave a syntax error.

The same order lets a window sit on top of a GROUP BY. Read `sum(sum(amount_minor)) OVER (ORDER BY month)` from the inside out. The inner `sum` is one value for each month group. The outer `sum` is a running total over the month rows. The last month showed 720455.

The price of a window is a sort of each row. The large data set has 1,000,478 payments at 2,500 merchants. A rank for each merchant sorted all rows and wrote 33,312 kB to disk. The sort did not fit in `work_mem` (4MB).

It took 684 to 695 ms in three runs. A GROUP BY on the same column took 71 to 75 ms. The times change with the load of the computer.

Next action: run the first query of the box, and read the error."""


def fig4(wide):
    return flow("Flow of the logical order of a SELECT: FROM and the inner WHERE, then GROUP BY and HAVING, then the "
                "window functions with the select list, then the outer query with its WHERE on the window result.",
                [("FROM, WHERE", ("rows to see", "chooses the rows the window sees"), "lilac"),
                 ("GROUP BY", ("and HAVING", "and HAVING: groups fold"), "lilac"),
                 (("OVER (...)", "window functions, select list"), ("window results", "the window results appear"), "acc"),
                 (("outer WHERE", "outer query: WHERE"), ("on the result", "filters on the window result"), "sky")],
                wide=wide)


FIG4 = figure(
    "Window functions run after WHERE, so the filter on them goes one level up",
    "The logical order of the steps of a query, from left to right.",
    fig4(True), fig4(False),
    "From the PostgreSQL 18 docs: SELECT, and section 7.2.5 on window function processing. On the test Mac, a window function in WHERE failed with `window functions are not allowed in WHERE`.")

TRY4 = psql("psql, database course", """
SELECT payment_id, merchant_id, amount_minor
FROM payments
WHERE status = 'succeeded'
  AND rank() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC) = 1;

SELECT merchant_id, payment_id, amount_minor
FROM (SELECT payment_id, merchant_id, amount_minor,
             rank() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC) AS place
      FROM payments
      WHERE status = 'succeeded') AS ranked
WHERE place = 1
ORDER BY merchant_id;

SELECT date_trunc('month', created_at)::date AS month,
       sum(amount_minor) AS volume,
       sum(sum(amount_minor)) OVER (ORDER BY date_trunc('month', created_at)) AS year_to_date
FROM payments
WHERE status = 'succeeded'
GROUP BY date_trunc('month', created_at)
ORDER BY month;

SET search_path = big, public;
EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
SELECT payment_id, merchant_id, amount_minor,
       rank() OVER (PARTITION BY merchant_id ORDER BY amount_minor DESC) AS place
FROM payments;
EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)
SELECT merchant_id, count(*), sum(amount_minor)
FROM payments
GROUP BY merchant_id;
RESET search_path;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-06",
 "format": 2,
 "title": "Window functions: ranking, LAG and running totals",
 "minutes": 60,
 "goal": "By the end, you can put a value from related rows on each row and keep each row. You can rank rows with ties, compare a row with the row before it, and build a running balance. You can filter on a window one level up.",
 "before": [
  {"id": "sql-04", "idea": "`GROUP BY` folds the rows of each group into one row, so the select list can show only grouped columns and aggregates."},
  {"id": "sql-05", "idea": "A derived table or a CTE computes a step first, and the query around it can filter on its columns."}
 ],
 "warmup": {
  "q": "30 payments succeeded, at 6 merchants. How many rows does `SELECT payment_id, sum(amount_minor) OVER (PARTITION BY merchant_id) FROM payments WHERE status = 'succeeded'` return?",
  "options": ["6, one for each merchant", "30, one for each payment", "1, the grand total", "None: payment_id is not in a GROUP BY"],
  "answer": 1,
  "why": "`OVER` makes `sum` a window function. PostgreSQL computes it for each row over the rows of the same merchant, and it keeps each row. The GROUP BY rule does not apply, because nothing is folded. On the test Mac, the March form of this query returned 8 rows for 8 payments."
 },
 "sections": [
  {"h": "A window adds a column and keeps each row", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Window functions (tutorial)", "url": PG + "tutorial-window.html", "kind": "docs"}],
   "try": {"title": "Totals next to the rows", "minutes": 4,
    "steps": [f"From the `labs` folder, start PostgreSQL: `{UP}`.",
              f"Open psql: `{PSQL}`.",
              "Run the first query. Check that the three payments of merchant 4 share one total.",
              "Guess the number on each row of the second query, then run it."],
    "code": TRY0,
    "expect": "The first query keeps all 8 rows:\n\n```text\n payment_id | merchant_id | amount_minor | merchant_total |  pct\n------------+-------------+--------------+----------------+-------\n         14 |           1 |         5310 |           5310 | 100.0\n         17 |           4 |        18999 |          56997 |  33.3\n         18 |           4 |        18999 |          56997 |  33.3\n         19 |           4 |        18999 |          56997 |  33.3\n         13 |           5 |        64000 |         147500 |  43.4\n         16 |           5 |        31500 |         147500 |  21.4\n         22 |           5 |        52000 |         147500 |  35.3\n         21 |           7 |         1325 |           1325 | 100.0\n(8 rows)\n```\n\nThe second query shows 211132 on all 8 rows: one partition for the full month."}},
  {"h": "Ranking: what row_number, rank and dense_rank do with ties", "body": S1,
   "no_figure": "The part compares three columns of numbers for five rows. That is a table, and the text gives it as a table.",
   "refs": [{"title": "PostgreSQL 18: Window functions (reference)", "url": PG + "functions-window.html", "kind": "docs"}],
   "try": {"title": "Three ways to number a tie", "minutes": 4,
    "steps": ["Run the first query. Find payments 17, 18 and 19, and compare the three columns.",
              "Look at the row after the tie: payment 7.",
              "Run the second query. Find the tie in merchant 3 and in merchant 4."],
    "code": TRY1,
    "expect": "Around the tie (your `row_number` for 17, 18 and 19 can come in another order):\n\n```text\n payment_id | amount_minor | row_number | rank | dense_rank\n------------+--------------+------------+------+------------\n         28 |        23450 |         10 |   10 |         10\n         17 |        18999 |         12 |   11 |         11\n         18 |        18999 |         13 |   11 |         11\n         19 |        18999 |         11 |   11 |         11\n          7 |         6120 |         14 |   14 |         12\n```\n\nIn the second query, merchant 3 has payment 32 first and 4, 9 and 26 at place 2. Merchant 4 has 17, 18 and 19 at place 5. The count starts again at 1 for merchant 4."}},
  {"h": "LAG reads the row before in the same partition", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Window functions (reference)", "url": PG + "functions-window.html", "kind": "docs"}],
   "try": {"title": "Find the double charge", "minutes": 4,
    "steps": ["Run the first query. Find the one row with a `prev_id`.",
              "Run the second query, whose window has no `card_id`. Find the row that changes.",
              "In the first query, change `lag` to `lead` in the two places. Run it again."],
    "code": TRY2,
    "expect": "With the card in the partition, only payment 18 has a row before it:\n\n```text\n payment_id | card_id | amount_minor |       created_at       | prev_id | since_prev\n------------+---------+--------------+------------------------+---------+------------\n         17 |       8 |        18999 | 2026-03-12 16:40:00+00 |         |\n         18 |       8 |        18999 | 2026-03-12 16:42:10+00 |      17 | 00:02:10\n         19 |       4 |        18999 | 2026-03-15 21:00:00+00 |         |\n```\n\nWithout `card_id`, payment 19 gets `prev_id` 18 and `since_prev` `3 days 04:17:50`. With `lead`, payment 17 points to 18, and its difference is `-00:02:10`. The rows of 3, 8, 28 and 31 are not shown."}},
  {"h": "A running total: ORDER BY inside the window", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Window function calls", "url": PG + "sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS", "kind": "docs"}],
   "try": {"title": "Farid's statement", "minutes": 3,
    "steps": ["Run the first query. Find the double charge and the refund in the balance.",
              "Compare the last balance with the stored balance of the second query.",
              "Run the third query, with no ORDER BY in the window. Read the balance column."],
    "code": TRY3,
    "expect": "```text\n entry_id | entry_type | payment_id | amount_minor |       created_at       | balance_minor\n----------+------------+------------+--------------+------------------------+---------------\n       15 | deposit    |            |        50000 | 2026-01-10 09:00:00+00 |         50000\n       57 | payment    |         17 |       -18999 | 2026-03-12 16:40:00+00 |         31001\n       59 | payment    |         18 |       -18999 | 2026-03-12 16:42:10+00 |         12002\n       62 | refund     |         18 |        18999 | 2026-03-13 10:00:00+00 |         31001\n       97 | payment    |         33 |        -1720 | 2026-05-28 12:40:00+00 |         29281\n(5 rows)\n```\n\nThe stored balance is 29281. With no ORDER BY, each row shows 29281: the window is the full partition."}},
  {"h": "Filter on a window one query level up", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: SELECT", "url": PG + "sql-select.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Window function processing", "url": PG + "queries-table-expressions.html#QUERIES-WINDOW", "kind": "docs"}],
   "try": {"title": "Filter a window one level up", "minutes": 5,
    "steps": ["Run the first query, and read the error.",
              "Run the second: the largest payment of each merchant. Count the merchants.",
              "Run the third: month totals with a running total over the groups.",
              f"Load the large data set if you have not yet: `{PSQL} -f /seed/load-big.sql`. Then run the two EXPLAINs."],
    "code": TRY4,
    "expect": "`ERROR:  window functions are not allowed in WHERE`. The second query returns 6 rows: 7 (6120), 25 (2275), 32 (550), 3 (129900), 23 (99000) and 33 (1720). Merchants 6 and 8 have no payments. The running total:\n\n```text\n   month    | volume | year_to_date\n------------+--------+--------------\n 2026-01-01 | 184315 |       184315\n 2026-02-01 |  65344 |       249659\n 2026-03-01 | 211132 |       460791\n 2026-04-01 | 128880 |       589671\n 2026-05-01 |  83909 |       673580\n 2026-06-01 |  46875 |       720455\n(6 rows)\n```\n\nOn the large data set (some lines left out):\n\n```text\n WindowAgg (actual time=383.105..651.665 rows=1000478.00 loops=1)\n   ->  Sort (actual time=383.082..444.707 rows=1000478.00 loops=1)\n         Sort Key: merchant_id, amount_minor DESC\n         Sort Method: external merge  Disk: 33312kB\n Execution Time: 684.010 ms\n\n Finalize GroupAggregate (actual time=68.352..71.227 rows=2500.00 loops=1)\n Execution Time: 71.315 ms\n```\n\nYour times can be different."}}
 ],
 "analogy": "Picture your bank statement. Each line keeps its own row: the date, the shop, the amount. The bank adds one column, the balance after the line, and it reads the lines before to write it. That is a window function with `ORDER BY`: each row stays, and it gets a value from related rows. The monthly summary page of the bank is GROUP BY: one line for each category, and the single payments are gone. The picture breaks at the partition: a statement is always one account in time order, and a window can partition and sort by any columns.",
 "in_your_world": "You meet window functions in each report that shows a row next to a total. Examples are a payout statement with a running balance and a fraud rule that compares a charge with the one before it. In application code, the same job is a loop over a sorted list with a variable that carries the sum. Moving it into SQL lets the database filter and page on the result. Look for `row_number()` with an `ORDER BY` that is not unique: its results can change between runs.",
 "mistake": "The usual mistake is a window whose `ORDER BY` has ties, used where each row needs one fixed number. `row_number() OVER (ORDER BY amount_minor DESC)` gave payments 17, 18 and 19 the numbers 12, 13 and 11 on the test Mac, and nothing fixes that order. A page or a report then changes between runs. End the `ORDER BY` with a unique column, such as `payment_id`. If ties must share a place, use `rank()`.",
 "worked": {
  "title": "Payments above the average of their merchant, in one pass",
  "steps": [
   {"say": "The lesson on subqueries answered this with a correlated subquery and with a join. A window puts the average of each merchant on each of its rows.", "lang": "sql",
    "code": "SELECT payment_id, merchant_id, amount_minor,\n       avg(amount_minor) OVER (PARTITION BY merchant_id) AS merchant_avg\nFROM payments\nWHERE status = 'succeeded'"},
   {"say": "The comparison needs the result of the window, so it goes one level up. One named window `m` holds the partition, and two more functions use it: the place in the merchant and the share of its money.", "lang": "sql",
    "code": "SELECT payment_id, merchant_id, amount_minor, round(merchant_avg) AS merchant_avg, place, pct\nFROM (SELECT payment_id, merchant_id, amount_minor,\n             avg(amount_minor) OVER m AS merchant_avg,\n             rank() OVER (m ORDER BY amount_minor DESC) AS place,\n             round(100.0 * amount_minor / sum(amount_minor) OVER m, 1) AS pct\n      FROM payments\n      WHERE status = 'succeeded'\n      WINDOW m AS (PARTITION BY merchant_id)) AS s\nWHERE amount_minor > merchant_avg\nORDER BY payment_id;"},
   {"say": "Check the result. On the test Mac it returned the same 12 payments as the subquery lesson, with the same rounded averages.", "lang": "text",
    "code": " payment_id | merchant_id | amount_minor | merchant_avg | place | pct\n------------+-------------+--------------+--------------+-------+------\n          3 |           4 |       129900 |        48621 |     1 | 38.2\n          7 |           1 |         6120 |         4705 |     1 | 18.6\n         ...\n         34 |           1 |         5875 |         4705 |     2 | 17.8\n(12 rows)"}
  ]
 },
 "lab": {
  "title": "A leaderboard with ties, a double-charge finder and a running total for each merchant",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l06/payment_places.sql",
            f"{lab}/main/resources/sfz/sql/l06/duplicate_charges.sql",
            f"{lab}/main/resources/sfz/sql/l06/merchant_running_volume.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts PostgreSQL 18 with the course data. On the test Mac, all 6 tests failed.",
   "Fix `payment_places.sql`: let tied payments share a place, and filter on the place one level up.",
   "Fix `duplicate_charges.sql`: put the meaning of \"the same charge\" in the partition, and keep only repeats within 5 minutes.",
   "Fix `merchant_running_volume.sql`: make the last column a running total that starts again for each merchant.",
   "Run the tests until all 6 pass. Each exercise has a second test that adds rows first, so an answer typed by hand fails."
  ],
  "hints": [
   "Shared places that skip are `rank()`. Put `WHERE place <= 12` in the query around it.",
   "Keep `status = 'succeeded'` in the inner WHERE, so that a failed attempt is never the row before. Filter on the time difference outside.",
   "`sum(sum(amount_minor)) OVER (PARTITION BY merchant_id ORDER BY date_trunc('month', created_at))`: the inner sum belongs to the GROUP BY."
  ],
  "done_when": "All 6 tests in `WindowFunctionsTest` pass."
 },
 "drill": {
  "title": "A statement with a low-balance warning",
  "minutes": 5,
  "prompt": "Close the lab. Write one query for the ledger entries of account 101 in time order, with the running balance and the amount of the entry before. Keep only the entries after which the balance is below 70,000. On the test Mac, the answer has 2 rows: entries 73 and 101. Then compare your query with the answer.",
  "answer": {"lang": "sql", "title": "low_balance.sql",
             "src": "SELECT entry_id, created_at, amount_minor, prev_amount, balance_minor\nFROM (SELECT entry_id, created_at, amount_minor,\n             lag(amount_minor) OVER w AS prev_amount,\n             sum(amount_minor) OVER w AS balance_minor\n      FROM ledger_entries\n      WHERE account_id = 101\n      WINDOW w AS (ORDER BY created_at, entry_id)) AS s\nWHERE balance_minor < 70000\nORDER BY created_at, entry_id;\n"}
 },
 "recap": [
  "A window function computes a value over the related rows of each row, and it keeps each row.",
  "`row_number()` breaks ties in no fixed order, `rank()` shares places and skips, and `dense_rank()` shares places with no gap.",
  "`lag` and `lead` read the row before or after in the same partition, and the partition is your meaning of \"the same thing\".",
  "`ORDER BY` inside the window of a `sum` gives a running total, and a unique last column keeps the lines apart.",
  "Window functions run after WHERE, so the filter on their result goes one level up, and each row goes through a sort."
 ],
 "quiz": [
  {"q": "Five payments failed. What does `SELECT payment_id, count(*) OVER () AS n FROM payments WHERE status = 'failed'` return?",
   "options": ["1 row with n = 5", "5 rows, each with n = 5", "5 rows with n = 1, 2, 3, 4 and 5", "An error, because count(*) needs a GROUP BY"],
   "answer": 1,
   "why": "`OVER ()` puts the five rows in one window with no order, so each row counts all five, and no row is folded. On the test Mac it printed 5 rows with n = 5. Numbers 1 to 5 need an `ORDER BY` in the window."},
  {"q": "Two merchants tie for the highest month. Which function, with `= 2` in the outer query, gives the merchant with the second-highest different amount?",
   "options": ["rank()", "row_number()", "dense_rank()", "ntile(2)"],
   "answer": 2,
   "why": "`dense_rank()` gives the tied pair 1 and the next amount 2. `rank()` gives the pair 1 and skips to 3, so no row has 2. `row_number()` gives one of the tied merchants 2, in no fixed order."},
  {"q": "Each card request writes a row to `auths(card_id, merchant_id, amount_minor, created_at)`. A retry is the same card, merchant and amount within 30 seconds. Which window does the `lag` need?",
   "options": ["PARTITION BY card_id, merchant_id, amount_minor ORDER BY created_at", "PARTITION BY card_id ORDER BY created_at",
               "PARTITION BY merchant_id, amount_minor ORDER BY created_at", "ORDER BY created_at, with no partition"],
   "answer": 0,
   "why": "The partition holds exactly the rows that count as the same: one card, one merchant, one amount. With the card alone, a coffee and then a ticket look like a retry. With no card, two customers who buy the same ticket look like one retry."},
  {"q": "You want only the ledger entries after which the running balance is below zero. Which query works in PostgreSQL 18?",
   "options": ["`WHERE sum(amount_minor) OVER (ORDER BY created_at, entry_id) < 0`", "`HAVING sum(amount_minor) OVER (ORDER BY created_at, entry_id) < 0`",
               "`QUALIFY sum(amount_minor) OVER (ORDER BY created_at, entry_id) < 0`", "The window in a subquery, and `WHERE balance < 0` outside it"],
   "answer": 3,
   "why": "Window functions run with the select list, after WHERE and HAVING, so the filter goes one level up. On the test Mac, a window in WHERE failed with `window functions are not allowed in WHERE`, and `QUALIFY` gave a syntax error."},
  {"q": "A report with GROUP BY shows a total for each merchant. The owner now wants each payment with the total of its merchant next to it. What do you change?",
   "options": ["Add payment_id to the GROUP BY", "Use sum(...) OVER (PARTITION BY merchant_id) and remove the GROUP BY",
               "Add a HAVING clause with the total", "Use DISTINCT ON (merchant_id)"],
   "answer": 1,
   "why": "GROUP BY folds the rows; with `payment_id` in the GROUP BY, each group is one payment, and the total is the amount itself. A window keeps each payment and writes the total of its partition next to it.",
   "from": "sql-04"}
 ],
 "terms": [
  {"term": "Window function", "plain": "A function computed for each row over a set of related rows, written with OVER; no row is folded."},
  {"term": "Window", "plain": "The set of rows that a window function reads for the current row."},
  {"term": "Partition", "plain": "The rows with the same PARTITION BY values; the window of a row stays inside its partition."},
  {"term": "Peers", "plain": "Rows that sort as equal in the order of the window, such as three payments of 18999."},
  {"term": "row_number, rank, dense_rank", "plain": "Places in the order of the window: a plain count, a shared place that skips, and a shared place with no gap."},
  {"term": "lag and lead", "plain": "Read a value from the row before or after the current row, in the same partition."},
  {"term": "Running total", "plain": "A sum over the rows from the start of the partition to the current row."},
  {"term": "WINDOW clause", "plain": "Names a window one time, so several functions share it with OVER and the name."}
 ],
 "explain_back": {
  "prompt": "A teammate wants the top spender in each country and writes `SELECT ... FROM customers_spend WHERE rank() OVER (PARTITION BY country_code ORDER BY spend_minor DESC) = 1`. Explain why PostgreSQL rejects it, how to fix it, and which function to use when two customers tie for first.",
  "answer": "PostgreSQL runs WHERE before the select list, and window functions belong to the select list, so no rank exists while WHERE runs. The query fails with \"window functions are not allowed in WHERE\". Compute the rank in a subquery or a CTE as a column `place`, and put `WHERE place = 1` outside. If both tied customers must show, use `rank()` or `dense_rank()`, which give both 1. If the report needs one customer for each country, use `row_number()` and end the ORDER BY with `customer_id`, so the same customer wins each time."
 },
 "deeper": {
  "minutes": 8,
  "body": "More window functions: `ntile(4)` splits each partition into four buckets of almost equal size. `percent_rank()` and `cume_dist()` give the place of a row as a fraction of its partition. `first_value`, `last_value` and `nth_value` read one row of the window, and the lesson on window frames shows why `last_value` surprises people. The PostgreSQL 18 reference of window functions lists each one.\n\nThe sort of a window can spill to disk. The plan of the last box said `Sort Method: external merge  Disk: 33312kB`, because `work_mem` was 4MB. `SET work_mem` for one session can keep such a sort in memory. Raise it for one query or one role, not for the full server. Each sort and each hash of each connection can use that much.\n\nThe lesson on LATERAL joins finds the top three of each merchant two ways. One form ranks each row; the other reads three rows for each merchant through an index."
 },
 "sources": [
  {"title": "PostgreSQL 18: Window functions (tutorial)", "url": PG + "tutorial-window.html"},
  {"title": "PostgreSQL 18: Window functions (reference)", "url": PG + "functions-window.html"},
  {"title": "PostgreSQL 18: Window function calls", "url": PG + "sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS"},
  {"title": "PostgreSQL 18: SELECT", "url": PG + "sql-select.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/sql06_stage.py)
from sql06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
