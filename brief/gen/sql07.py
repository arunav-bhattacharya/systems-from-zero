"""Lesson sql-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql07.py

The running examples: the statement of the company account 900 (four entries at 09:00 on 2 January), the 7-day sales
line of March, the largest and smallest payment of Volt Electronics (merchant 4), and the logins of Elena Petrova
(customer 5) and Jonas Weber (customer 10). The data is the course database `course` (labs/env/postgres.yml, PostgreSQL
18.7) and, for one streak, the schema `big` (labs/env/seed/load-big.sql). Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs are listed in
brief/retrofit/sql-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, flow, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"

# ------------------------------------------------------------------ part 1
S0 = """End the `ORDER BY` of a running total with a unique column. With ties, the default frame adds all tied rows in one step, and the balance jumps.

Account 900 is the company account in `ledger_entries`. Each customer deposit writes a minus on it. Its statement starts with four entries at exactly 09:00 on 2 January:

```text
 entry_id | amount_minor |       created_at       | balance
----------+--------------+------------------------+---------
        2 |      -100000 | 2026-01-02 09:00:00+00 | -350000
        4 |       -80000 | 2026-01-02 09:00:00+00 | -350000
        6 |       -30000 | 2026-01-02 09:00:00+00 | -350000
        8 |      -140000 | 2026-01-02 09:00:00+00 | -350000
```

The balance is `sum(amount_minor) OVER (ORDER BY created_at)`. The first line must show -100000, and it shows -350000, the balance after all four.

A window function reads a frame: the rows that it looks at for the current row. With an `ORDER BY` and no frame clause, the PostgreSQL docs give the default frame: `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. RANGE measures by the sort value, here the time. Rows with the same sort value are peers, and in RANGE mode the frame of a row ends at its last peer. So each of the four entries reads all four. On the test Mac, `count(*)` over the same window printed 4 on the first line.

Two changes fix it:

1. Add a unique column to the order: `ORDER BY created_at, entry_id`. Then no row has a peer, and the frame ends at the current row.
2. Count rows: `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. This stops the jump, but PostgreSQL still chooses the order of the four tied rows.

Use the first change, and write the second as well, so that the next reader sees what you meant. On the test Mac, both gave -100000, -180000, -210000 and -350000.

A check of the last balance never finds this bug. The last line of each batch is correct.

Next action: run the box, and read the column `rows_seen` on the first line."""


def frame_fig(default):
    def draw(s, x, y):
        rows = [("entry 2", "09:00"), ("entry 4", "09:00"), ("entry 6", "09:00"), ("entry 8", "09:00"), ("entry 16", "10 Jan")]
        for i, (e, t) in enumerate(rows):
            s.card(x + 38, y + i * 36, 136, 30, f"{e}, {t}", "lilac", "lbl sm")
        h = 4 * 36 - 6 if default else 30
        s.rect(x + 182, y, 10, h, "card acc" if default else "card mint", 3)
        s.text(x + 202, y + h / 2 + 4, "frame of 2", "cap", "start")
        s.text(x + 160, y + 194, "-350000 on entry 2" if default else "-100000 on entry 2", "cap mute")
    return draw


L0 = ("Two versions of the frame of entry 2 on the statement of account 900. With ORDER BY created_at and the default "
      "RANGE frame, the frame of entry 2 covers entries 2, 4, 6 and 8, its peers at 09:00, so the sum is -350000. "
      "With ORDER BY created_at, entry_id, the frame of entry 2 is entry 2 alone, so the sum is -100000.")
V0 = [("ORDER BY created_at", frame_fig(True)), ("ORDER BY created_at, entry_id", frame_fig(False))]
FIG0 = figure(
    "With tied times, the default frame of entry 2 takes in all four peers",
    "The first rows of the statement of account 900. The bar marks the rows that the sum reads for entry 2.",
    compare(L0, 200, *V0), compare(L0, 200, *V0, wide=False),
    "On the test Mac, `count(*)` over the default frame printed 4 for entry 2. The default frame is from the PostgreSQL 18 docs of window function calls.")

TRY0 = psql("psql, database course", """
SELECT entry_id, amount_minor, created_at,
       sum(amount_minor) OVER (ORDER BY created_at) AS default_frame,
       sum(amount_minor) OVER (ORDER BY created_at
                               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS rows_frame,
       sum(amount_minor) OVER (ORDER BY created_at, entry_id) AS tiebreak,
       count(*) OVER (ORDER BY created_at) AS rows_seen
FROM ledger_entries
WHERE account_id = 900
ORDER BY created_at, entry_id
LIMIT 7;
""")

# ------------------------------------------------------------------ part 2
S1 = """Measure a moving window in days with `RANGE BETWEEN interval '6 days' PRECEDING AND CURRENT ROW`. `ROWS BETWEEN 6 PRECEDING` counts rows, and six rows back is not six days back.

The company wants a 7-day sales line for March: each day with sales, plus the six days before it. A CTE folds the succeeded payments into one row for each day. In the small data, March has sales on 7 days: the 1st, 4th, 8th, 12th, 15th, 25th and 31st.

A frame clause has a unit, a start and an end:

```text
{ ROWS | RANGE | GROUPS } BETWEEN start AND end
start, end:  UNBOUNDED PRECEDING | n PRECEDING | CURRENT ROW | n FOLLOWING | UNBOUNDED FOLLOWING
```

- `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` takes the current row and six rows before it. On the test Mac, 31 March showed 211132: all 7 rows, the full month.
- `RANGE BETWEEN interval '6 days' PRECEDING AND CURRENT ROW` takes each row whose day is at most six days before. On 31 March that is the 25th and the 31st: 53325. On 8 March it is the 4th and the 8th: 36810.
- `GROUPS BETWEEN 1 PRECEDING AND CURRENT ROW` counts sets of peers: the day of the current row and the day with sales before it. Payments 17 and 18 are both on 12 March, so both showed 92997.

A RANGE with a distance needs exactly one `ORDER BY` column. You must be able to subtract from it: a number, or a date with an interval.

For an average for each calendar day, the days with no sales need rows too. `generate_series` makes one row for each day, and a LEFT JOIN keeps the empty days.

One trap comes from the order of a query. WHERE runs before the window. If WHERE keeps only March, the first days of March cannot reach back into February. Read six days more, compute the window, and keep March in the query around it. The lab tests this with a February payment.

Next action: run the first query of the box, and compare the two columns on 31 March."""

DAYS = [1, 4, 8, 12, 15, 25, 31]


def days_fig(range_mode):
    def draw(s, x, y):
        X = lambda d: x + 20 + (d - 1) * 9.4
        s.line(x + 14, y + 40, x + 306, y + 40, "axis")
        for d in DAYS:
            s.rect(X(d) - 5, y + 35, 10, 10, "card lilac", 2)
            s.text(X(d), y + 26, str(d), "cap")
        lo = 25 if range_mode else 1
        s.rect(X(lo) - 7, y + 58, X(31) - X(lo) + 14, 14, "card acc" if range_mode else "card stone", 3)
        s.text(x + 160, y + 98, "2 rows: 53325" if range_mode else "7 rows: 211132", "lbl")
        s.text(x + 160, y + 118, "25 to 31 March" if range_mode else "1 to 31 March", "cap mute")
    return draw


L1 = ("Two versions of the frame of 31 March on a line of March days with sales: 1, 4, 8, 12, 15, 25 and 31. "
      "ROWS 6 PRECEDING reaches back seven rows, to 1 March, and sums 211132. RANGE interval 6 days PRECEDING "
      "reaches back to 25 March, and sums 53325.")
V1 = [("ROWS BETWEEN 6 PRECEDING", days_fig(False)), ("RANGE BETWEEN '6 days' PRECEDING", days_fig(True))]
FIG1 = figure(
    "Six rows back reaches 1 March; six days back reaches 25 March",
    "The March days with sales, on a line by date. The bar marks the frame of 31 March.",
    compare(L1, 126, *V1), compare(L1, 126, *V1, wide=False),
    "On the test Mac: `last_7_rows` 211132 and `last_7_days` 53325 on 31 March.")

TRY1 = psql("psql, database course", """
WITH daily AS (
    SELECT (created_at AT TIME ZONE 'UTC')::date AS day, sum(amount_minor) AS volume
    FROM payments
    WHERE status = 'succeeded'
      AND created_at >= '2026-03-01' AND created_at < '2026-04-01'
    GROUP BY 1
)
SELECT day, volume,
       sum(volume) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS last_7_rows,
       sum(volume) OVER (ORDER BY day RANGE BETWEEN interval '6 days' PRECEDING AND CURRENT ROW) AS last_7_days
FROM daily
ORDER BY day;

SELECT payment_id, (created_at AT TIME ZONE 'UTC')::date AS day, amount_minor,
       sum(amount_minor) OVER (ORDER BY (created_at AT TIME ZONE 'UTC')::date
                               GROUPS BETWEEN 1 PRECEDING AND CURRENT ROW) AS this_and_prev_day
FROM payments
WHERE status = 'succeeded' AND merchant_id = 4
ORDER BY created_at;
""")

# ------------------------------------------------------------------ part 3
S2 = """Give `last_value` the full partition with `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`, or use `min` with no `ORDER BY`. With the default frame, `last_value` returns the current row.

The fraud team wants each payment next to the largest and the smallest payment of its merchant. Sort each merchant from the largest down. Then `first_value` must be the largest, and `last_value` the smallest:

```sql
SELECT merchant_id, payment_id, amount_minor,
       first_value(amount_minor) OVER w AS largest,
       last_value(amount_minor)  OVER w AS smallest
FROM payments
WHERE status = 'succeeded'
WINDOW w AS (PARTITION BY merchant_id ORDER BY amount_minor DESC);
```

On the test Mac, `first_value` was correct on each row. `last_value` showed the amount of the row itself: 129900 next to 129900, 75000 next to 75000. At Metro Transit it showed 550 for the ride of 5.50 and 275 for the rides of 2.75. That looks correct, for the wrong reason.

The frame explains it.

The window has an `ORDER BY` and no frame clause, so it gets the default frame. That frame ends at the last peer of the current row. So its last row is the current row, or a peer of it. The three rides of 275 are peers, so they show 275. `first_value` works only because the default frame starts at the start. The PostgreSQL 18 docs warn that the default frame "is likely to give unhelpful results" for `last_value` and `nth_value`.

Three fixes work:

1. `last_value` with `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`. On the test Mac, it showed 18999 on each row of Volt.
2. `first_value` with the order reversed.
3. `min(amount_minor) OVER (PARTITION BY merchant_id)` with no `ORDER BY`, so the frame is the full partition.

`nth_value(x, 2)` has the same trap. On the first row of Volt it gave NULL, because the frame held one row.

Not each window function reads the frame. The PostgreSQL 18 docs name aggregates, `first_value`, `last_value` and `nth_value`. On the test Mac, `lag` and `rank` with a one-row frame gave the same results as with no frame clause.

Next action: run the box, and compare `smallest_wrong` with `smallest` for merchant 4."""


def last_fig(full):
    def draw(s, x, y):
        vals = ["129900", "75000", "54999", "23450", "18999"]
        for i, v in enumerate(vals):
            s.card(x + 57, y + i * 34, 120, 28, v, "lilac" if i != 1 else "sky", "lbl sm")
        h = (5 * 34 - 6) if full else (2 * 34 - 6)
        s.rect(x + 185, y, 10, h, "card acc" if not full else "card mint", 3)
        s.text(x + 203, y + 40, "frame of", "cap", "start")
        s.text(x + 203, y + 56, "75000", "cap", "start")
        s.text(x + 160, y + 190, "last_value: 75000" if not full else "last_value: 18999", "cap mute")
    return draw


L2 = ("Two versions of the frame of the payment of 75000 at Volt Electronics, sorted from the largest down. The default "
      "frame covers 129900 and 75000, so last_value gives 75000, the row itself. The frame from UNBOUNDED PRECEDING to "
      "UNBOUNDED FOLLOWING covers the full merchant, so last_value gives the smallest amount, 18999.")
V2 = [("Default frame", last_fig(False)), ("ROWS ... UNBOUNDED FOLLOWING", last_fig(True))]
FIG2 = figure(
    "The default frame ends at the current row, so last_value returns the row itself",
    "The succeeded payments of Volt Electronics, largest first (two rows of 18999 not shown). The bar marks the frame of the payment of 75000.",
    compare(L2, 200, *V2), compare(L2, 200, *V2, wide=False),
    "On the test Mac: `smallest_wrong` 75000 and `smallest` 18999 on the row of payment 31.")

TRY2 = psql("psql, database course", """
SELECT merchant_id, payment_id, amount_minor,
       first_value(amount_minor) OVER w AS largest,
       last_value(amount_minor)  OVER w AS smallest_wrong,
       last_value(amount_minor)  OVER (w ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS smallest
FROM payments
WHERE status = 'succeeded' AND merchant_id IN (3, 4)
WINDOW w AS (PARTITION BY merchant_id ORDER BY amount_minor DESC)
ORDER BY merchant_id, amount_minor DESC, payment_id;
""")

# ------------------------------------------------------------------ part 4 (the video "gaps-islands" sits here)
S3 = """Number the rows two times with `row_number()` and subtract: the difference is the same along a run of equal values. That finds three failed logins in a row.

The security team wants to lock an account after three failed logins in a row. `login_events` has one row for each attempt: the customer, `occurred_at` and `success`. Elena Petrova (customer 5) had two successes, then six failures in two minutes from 203.0.113.7, an address that she never used, then her own success:

```text
success:  t  t  f  f  f  f  f  f  t
```

A run of equal values with no other value between them is an island. The places where the value changes are the gaps. Elena has three islands.

Why not GROUP BY? `GROUP BY customer_id, success` puts Elena's three successes in one group, but they are two islands. Jonas Weber (customer 10) failed two times in April and two times in June, with a success after each pair. On the test Mac, GROUP BY counted 4 failures for him. A rule of 3 locks him out, but he never failed three times in a row.

The trick:

1. Number all logins of each customer in time order: `row_number() OVER (PARTITION BY customer_id ORDER BY occurred_at, event_id)`.
2. Number them again for each outcome: add `success` to the `PARTITION BY`.
3. Subtract. Inside an island, the two numbers go up together, so the difference stays the same.

On the test Mac, Elena's failures had overall numbers 3 to 8 and failure numbers 1 to 6: the difference was 2 on all six. Her first two successes got 0, and her last success got 6. The difference is the island id. Group by customer, outcome and island id, and each island is one row with a count. Elena got one island of 6 failures. Jonas got two islands of 2.

Two details matter. Number all logins first, and keep only the failures after the numbering. If WHERE removes the successes first, Jonas's four failures are next to each other, and they become one island. An island id is unique only inside one customer and one outcome, so group by the outcome too.

Next action: run the first query of the box, and check the island column for Elena."""


def isl_fig(islands):
    def draw(s, x, y):
        seq = ["f", "f", "t", "f", "f", "t"]
        for i, v in enumerate(seq):
            s.card(x + 25 + i * 47, y, 36, 34, v, "mint" if v == "t" else "peach")
        if islands:
            for a in (0, 3):
                s.rect(x + 25 + a * 47, y + 46, 83, 10, "card acc" if a == 0 else "card butter", 3)
                s.text(x + 25 + a * 47 + 41, y + 74, "island 0, 2 f" if a == 0 else "island 1, 2 f", "cap")
            s.text(x + 160, y + 104, "no run of 3: not locked", "lbl")
        else:
            for a in (0, 1, 3, 4):
                s.line(x + 43 + a * 47, y + 38, x + 160, y + 62, "ln-b")
            s.card(x + 90, y + 66, 140, 28, "f: count 4", "butter")
            s.text(x + 160, y + 116, "4 failures: locked out", "lbl")
    return draw


L3 = ("Two versions of Jonas's six logins: fail, fail, success, fail, fail, success. GROUP BY puts the four failures "
      "in one group with a count of 4, and a rule of 3 locks him out. The island method finds two islands of 2 "
      "failures, so no run of 3 exists.")
V3 = [("GROUP BY customer, success", isl_fig(False)), ("Islands: number twice, subtract", isl_fig(True))]
FIG3 = figure(
    "GROUP BY counts Jonas's 4 failures; the islands are two runs of 2",
    "The six logins of Jonas Weber in time order. f is a failed login, t a success.",
    compare(L3, 124, *V3), compare(L3, 124, *V3, wide=False),
    "On the test Mac: GROUP BY gave customer 10 one row with 4 failures; the island query gave islands 0 and 1 with 2 each.")

TRY3 = psql("psql, database course", """
SELECT event_id, occurred_at, success,
       row_number() OVER (ORDER BY occurred_at, event_id) AS n_all,
       row_number() OVER (PARTITION BY success ORDER BY occurred_at, event_id) AS n_same,
       row_number() OVER (ORDER BY occurred_at, event_id)
     - row_number() OVER (PARTITION BY success ORDER BY occurred_at, event_id) AS island
FROM login_events
WHERE customer_id = 5
ORDER BY occurred_at, event_id;

WITH numbered AS (
    SELECT customer_id, event_id, occurred_at, success,
           row_number() OVER (PARTITION BY customer_id ORDER BY occurred_at, event_id)
         - row_number() OVER (PARTITION BY customer_id, success ORDER BY occurred_at, event_id) AS island
    FROM login_events
)
SELECT customer_id, island, count(*) AS failures,
       min(occurred_at) AS first_at, max(occurred_at) AS last_at
FROM numbered
WHERE NOT success
GROUP BY customer_id, island
ORDER BY customer_id, first_at;

SELECT customer_id, count(*) AS failures
FROM login_events
WHERE NOT success
GROUP BY customer_id
ORDER BY customer_id;
""")

# ------------------------------------------------------------------ part 5
S4 = """When the gap is a time, mark each row that starts a new island with `lag`. Then number the islands with a running sum of the marks.

A login session is a burst of logins less than 10 minutes apart. The two counters cannot find it, because the gap is a time, not a change of value. Build it in two steps:

1. Mark the start. A login starts a session if more than 10 minutes passed since the login before it, or if no login was before it. `lag(occurred_at)` reads the time of the row before.
2. Number the sessions. A running `sum` of the marks adds 1 at each start, so each row up to the next start has the same number.

```sql
WITH flagged AS (
    SELECT customer_id, event_id, occurred_at,
           CASE WHEN occurred_at - lag(occurred_at) OVER w <= interval '10 minutes'
                THEN 0 ELSE 1 END AS starts_session
    FROM login_events
    WINDOW w AS (PARTITION BY customer_id ORDER BY occurred_at, event_id)
)
SELECT customer_id, event_id, occurred_at,
       sum(starts_session) OVER (PARTITION BY customer_id ORDER BY occurred_at, event_id) AS session
FROM flagged;
```

The first login has no row before it, so `lag` gives NULL. The comparison is then NULL, not true, so CASE goes to ELSE and starts a session.

On the test Mac, Elena got three sessions: 20 January, 19:40 on 6 March, and the burst from 19:52. Her own success at 19:58 came 4 minutes 20 seconds after the last failure, so it joined that session. With a 2-minute rule, it started a fourth.

Why two levels? A window function cannot read the result of another window function at the same level. On the test Mac, `sum(lag(amount_minor) OVER (...)) OVER (...)` failed with `window function calls cannot be nested`.

For whole days, the counter trick works on dates. Number the days with sales, and subtract the number from the date: `day - row_number() OVER (ORDER BY day)::int`. On days in a row, the result stays the same date. On the large data set, merchant 1000 had sales on 160 days. Its longest streak was 6 days, 6 to 11 May.

Next action: run the sessions query, then change `10 minutes` to `2 minutes` and run it again."""


def fig4(wide):
    return flow("Flow in four stages: the logins in time order; a mark of 1 where the gap to the row before is more than "
                "10 minutes, from lag; a running sum of the marks, which is the session number; and a GROUP BY on that number.",
                [("logins", ("in time order", "each customer, in time order"), "peach"),
                 (("lag: 0 or 1", "lag: a mark of 0 or 1"), ("1 if gap > 10 min", "1 if the gap is over 10 minutes"), "lilac"),
                 (("running sum", "running sum of the marks"), ("= session number", "the session number"), "acc"),
                 ("GROUP BY", ("one row a session", "one row for each session"), "sky")], wide=wide)


FIG4 = figure(
    "A mark at each long gap, then a running sum, gives each session its number",
    "The two levels of the sessions query, from left to right.",
    fig4(True), fig4(False),
    "On the test Mac, Elena's logins got sessions 1, 2 and 3 with a 10-minute rule, and 1 to 4 with a 2-minute rule.")

TRY4 = psql("psql, database course", """
WITH flagged AS (
    SELECT customer_id, event_id, occurred_at, success,
           CASE WHEN occurred_at - lag(occurred_at) OVER (PARTITION BY customer_id ORDER BY occurred_at, event_id)
                     <= interval '10 minutes'
                THEN 0 ELSE 1 END AS starts_session
    FROM login_events
    WHERE customer_id = 5
)
SELECT event_id, occurred_at, success, starts_session,
       sum(starts_session) OVER (PARTITION BY customer_id ORDER BY occurred_at, event_id) AS session
FROM flagged
ORDER BY occurred_at;

SET search_path = big, public;
WITH active_days AS (
    SELECT DISTINCT (created_at AT TIME ZONE 'UTC')::date AS day
    FROM payments
    WHERE merchant_id = 1000 AND status = 'succeeded'
), streaks AS (
    SELECT day, day - row_number() OVER (ORDER BY day)::int AS streak
    FROM active_days
)
SELECT min(day) AS first_day, max(day) AS last_day, count(*) AS days
FROM streaks
GROUP BY streak
ORDER BY days DESC, first_day
LIMIT 5;
SELECT count(*) AS active_days FROM (SELECT DISTINCT (created_at AT TIME ZONE 'UTC')::date FROM payments WHERE merchant_id = 1000 AND status = 'succeeded') d;
RESET search_path;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-07",
 "format": 2,
 "title": "Window frames and gaps-and-islands",
 "minutes": 65,
 "goal": "By the end, you can say which rows a window function reads for each row, and choose them by rows, by days or by peers. You can fix a running total that jumps on ties and a `last_value` that returns the row itself. You can find runs such as three failed logins in a row.",
 "before": [
  {"id": "sql-06", "idea": "A window function computes a value over the related rows and keeps each row. `ORDER BY` in a `sum` window gives a running total."},
  {"id": "sql-05", "idea": "A CTE names one step of a query, and the query around it can filter on the result of that step."}
 ],
 "warmup": {
  "q": "Account 900 has four entries at exactly 09:00 on 2 January: -100000, -80000, -30000 and -140000. The balance is `sum(amount_minor) OVER (ORDER BY created_at)`. What does it show on the first of the four lines?",
  "options": ["-100000, the first amount alone", "-350000, the sum of all four",
              "NULL, because the order of the four is not known", "A value that changes from run to run"],
  "answer": 1,
  "why": "The default frame is RANGE from the start to the current row. In RANGE mode it takes in each peer: each row with the same time. So each of the four lines reads all four. On the test Mac it printed -350000 on all four lines. A value that changes between runs is what ROWS with no tiebreak can give."
 },
 "sections": [
  {"h": "The default frame takes in ties", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Window function calls (frame clause)", "url": PG + "sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS", "kind": "docs"}],
   "try": {"title": "Watch a running total jump", "minutes": 4,
    "steps": [f"From the `labs` folder, start PostgreSQL: `{UP}`.",
              f"Open psql: `{PSQL}`. Run the query of the box.",
              "Compare the three balance columns on the first four rows.",
              "Remove `entry_id` from the `tiebreak` column, and run it again."],
    "code": TRY0,
    "expect": "```text\n entry_id | amount_minor |       created_at       | default_frame | rows_frame | tiebreak | rows_seen\n----------+--------------+------------------------+---------------+------------+----------+-----------\n        2 |      -100000 | 2026-01-02 09:00:00+00 |       -350000 |    -100000 |  -100000 |         4\n        4 |       -80000 | 2026-01-02 09:00:00+00 |       -350000 |    -180000 |  -180000 |         4\n        6 |       -30000 | 2026-01-02 09:00:00+00 |       -350000 |    -210000 |  -210000 |         4\n        8 |      -140000 | 2026-01-02 09:00:00+00 |       -350000 |    -350000 |  -350000 |         4\n       16 |       -50000 | 2026-01-10 09:00:00+00 |       -405000 |    -400000 |  -400000 |         6\n       18 |        -5000 | 2026-01-10 09:00:00+00 |       -405000 |    -405000 |  -405000 |         6\n       24 |       -60000 | 2026-01-15 09:00:00+00 |       -465000 |    -465000 |  -465000 |         7\n(7 rows)\n```\n\nWithout `entry_id`, the `tiebreak` column is the same as `default_frame`. Your `rows_frame` for entries 2 to 8 can come in another order."}},
  {"h": "Seven rows or seven days: ROWS, RANGE and GROUPS", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Window function calls (frame clause)", "url": PG + "sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS", "kind": "docs"}],
   "try": {"title": "Seven rows or seven days", "minutes": 4,
    "steps": ["Run the first query. Compare `last_7_rows` and `last_7_days` on 8 March and on 31 March.",
              "Change `interval '6 days'` to `interval '3 days'`. Guess the value on 8 March, then run it.",
              "Run the second query: GROUPS over the payments of merchant 4. Find payments 17 and 18."],
    "code": TRY1,
    "expect": "```text\n    day     | volume | last_7_rows | last_7_days\n------------+--------+-------------+-------------\n 2026-03-01 |  64000 |       64000 |       64000\n 2026-03-04 |   5310 |       69310 |       69310\n 2026-03-08 |  31500 |      100810 |       36810\n 2026-03-12 |  37998 |      138808 |       69498\n 2026-03-15 |  18999 |      157807 |       56997\n 2026-03-25 |   1325 |      159132 |        1325\n 2026-03-31 |  52000 |      211132 |       53325\n(7 rows)\n```\n\nWith 3 days, 8 March shows 31500: 5 to 8 March holds only the 8th. In the GROUPS query, payments 17 and 18 both show 92997: the two payments of 12 March plus 7 February (54999)."}},
  {"h": "last_value and where the frame ends", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Window functions (reference)", "url": PG + "functions-window.html", "kind": "docs"}],
   "try": {"title": "The last value that is not", "minutes": 3,
    "steps": ["Run the query. Compare `smallest_wrong` and `smallest` for merchant 4.",
              "Find the rides of 275 at merchant 3 in `smallest_wrong`.",
              "Replace `smallest_wrong` with `min(amount_minor) OVER (PARTITION BY merchant_id)`, and run it."],
    "code": TRY2,
    "expect": "```text\n merchant_id | payment_id | amount_minor | largest | smallest_wrong | smallest\n-------------+------------+--------------+---------+----------------+----------\n           3 |         32 |          550 |     550 |            550 |      275\n           3 |          4 |          275 |     550 |            275 |      275\n           3 |          9 |          275 |     550 |            275 |      275\n           3 |         26 |          275 |     550 |            275 |      275\n           4 |          3 |       129900 |  129900 |         129900 |    18999\n           4 |         31 |        75000 |  129900 |          75000 |    18999\n           4 |          8 |        54999 |  129900 |          54999 |    18999\n           4 |         28 |        23450 |  129900 |          23450 |    18999\n           4 |         17 |        18999 |  129900 |          18999 |    18999\n           4 |         18 |        18999 |  129900 |          18999 |    18999\n           4 |         19 |        18999 |  129900 |          18999 |    18999\n(11 rows)\n```\n\n`min` with no ORDER BY reads the full partition: 275 and 18999 on each row of its merchant."}},
  {"h": "Three failed logins in a row: number twice and subtract", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Window functions (reference)", "url": PG + "functions-window.html", "kind": "docs"}],
   "try": {"title": "Number twice, subtract, group", "minutes": 4,
    "steps": ["Run the first query, and read the column `island` for Elena.",
              "Run the second: each failure island of each customer. Count the islands of Jonas (10).",
              "Run the third, the GROUP BY. Find the row that a rule of 3 locks out by mistake."],
    "code": TRY3,
    "expect": "Elena's islands are 0, 2 and 6, and the failures have 2. The failure islands:\n\n```text\n customer_id | island | failures |        first_at        |        last_at\n-------------+--------+----------+------------------------+------------------------\n           5 |      2 |        6 | 2026-03-06 19:52:00+00 | 2026-03-06 19:53:40+00\n           6 |      0 |        1 | 2026-01-22 11:58:00+00 | 2026-01-22 11:58:00+00\n          10 |      0 |        2 | 2026-04-19 12:10:00+00 | 2026-04-19 12:11:00+00\n          10 |      1 |        2 | 2026-06-08 07:30:00+00 | 2026-06-08 07:30:40+00\n(4 rows)\n```\n\nThe GROUP BY gives customer 10 one row with 4 failures."}},
  {"h": "Sessions and streaks: gaps measured in time", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Set returning functions (generate_series)", "url": PG + "functions-srf.html", "kind": "docs"}],
   "try": {"title": "Sessions and streaks", "minutes": 5,
    "steps": ["Run the sessions query for Elena. Find the login that starts each session.",
              "Change `interval '10 minutes'` to `interval '2 minutes'`, and run it again.",
              f"Load the large data set if you have not yet: `{PSQL} -f /seed/load-big.sql`. Then run the streak query."],
    "code": TRY4,
    "expect": "```text\n event_id |      occurred_at       | success | starts_session | session\n----------+------------------------+---------+----------------+---------\n        4 | 2026-01-20 22:00:00+00 | t       |              1 |       1\n       10 | 2026-03-06 19:40:00+00 | t       |              1 |       2\n       11 | 2026-03-06 19:52:00+00 | f       |              1 |       3\n       12 | 2026-03-06 19:52:20+00 | f       |              0 |       3\n       ...\n       16 | 2026-03-06 19:53:40+00 | f       |              0 |       3\n       17 | 2026-03-06 19:58:00+00 | t       |              0 |       3\n(9 rows)\n```\n\nWith 2 minutes, event 17 gets `starts_session` 1 and session 4. The five longest streaks of merchant 1000:\n\n```text\n first_day  |  last_day  | days\n------------+------------+------\n 2026-05-06 | 2026-05-11 |    6\n 2026-06-27 | 2026-07-01 |    5\n 2026-01-21 | 2026-01-24 |    4\n 2026-04-14 | 2026-04-17 |    4\n 2026-04-19 | 2026-04-22 |    4\n(5 rows)\n```\n\nThe last query reports 160 days with sales. The load script makes the same rows on each run."}}
 ],
 "analogy": "Picture your bank statement again, with its balance column. Put a ruler under one line. Cover the lines that you do not want with a sheet of paper. The lines that you still see are the frame of that line.\n\nThe default frame shows each line from the top down to the current line, plus each line with the same time. So four lines of 09:00 all show one balance. A frame of 7 days shows the lines of the 7 days before, however many lines that is. A run of declined lines in a row is an island.\n\nThe picture breaks at speed. You add the visible lines again for each line, but PostgreSQL adds the row that enters the frame and subtracts the row that leaves.",
 "in_your_world": "You meet frames in each dashboard with a 7-day moving average, and in each statement with a running balance. A Grafana panel over a table with missing days gets the rows-or-days bug of this lesson. Islands are in each rule that says \"in a row\": three declined payments, five failed health checks, days in a row with sales. In Kotlin, the same job is one loop with a counter. The counter starts a new group when the value changes or the gap is too big.",
 "mistake": "The usual mistake is a running total with `ORDER BY created_at` alone. Rows with the same time are peers, the default RANGE frame takes them all in, and the balance jumps by a full batch. The last line of each batch is correct, so a check of the final balance does not see it. End the `ORDER BY` with a unique column, such as `entry_id`, and write `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.",
 "worked": {
  "title": "From failure streaks to how long each attack lasted",
  "steps": [
   {"say": "Start from the island numbering over all customers and both outcomes. The success islands are needed: the one after a failure island says when the customer got in again.", "lang": "sql",
    "code": "WITH numbered AS (\n    SELECT customer_id, event_id, occurred_at, success,\n           row_number() OVER (PARTITION BY customer_id ORDER BY occurred_at, event_id)\n         - row_number() OVER (PARTITION BY customer_id, success ORDER BY occurred_at, event_id) AS island\n    FROM login_events\n),"},
   {"say": "Fold each island into one row. Group by `success` too, because island ids repeat across outcomes. A window over the grouped rows, `lead(min(occurred_at))`, gives the start of the next island of the customer.", "lang": "sql",
    "code": "islands AS (\n    SELECT customer_id, success, count(*) AS attempts,\n           min(occurred_at) AS first_at, max(occurred_at) AS last_at,\n           lead(min(occurred_at)) OVER (PARTITION BY customer_id\n                                        ORDER BY min(occurred_at)) AS next_island_at\n    FROM numbered\n    GROUP BY customer_id, success, island\n)"},
   {"say": "Keep the failure islands of 3 or more, one level up. Inside `islands`, the filter removes the success islands before `lead` sees them.", "lang": "sql",
    "code": "SELECT customer_id, attempts, first_at, last_at, next_island_at,\n       next_island_at - first_at AS until_next_success\nFROM islands\nWHERE NOT success AND attempts >= 3\nORDER BY customer_id, first_at;"},
   {"say": "On the test Mac, one streak came back: Elena's 6 failures, and her own success 6 minutes after the first one. Jonas's islands of 2 are not in the result.", "lang": "text",
    "code": " customer_id | attempts |        first_at        |        last_at         |     next_island_at     | until_next_success\n-------------+----------+------------------------+------------------------+------------------------+--------------------\n           5 |        6 | 2026-03-06 19:52:00+00 | 2026-03-06 19:53:40+00 | 2026-03-06 19:58:00+00 | 00:06:00\n(1 row)"}
  ]
 },
 "lab": {
  "title": "A statement with ties, a 7-day line with gaps, and failure streaks",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l07/clearing_statement.sql",
            f"{lab}/main/resources/sfz/sql/l07/seven_day_volume.sql",
            f"{lab}/main/resources/sfz/sql/l07/failed_login_streaks.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts PostgreSQL 18 with the course data. On the test Mac, all 6 tests failed.",
   "Fix `clearing_statement.sql`: each line must show the balance just after that entry.",
   "Fix `seven_day_volume.sql`: sum the last seven days, not the last seven rows, and reach back into February.",
   "Fix `failed_login_streaks.sql`: find runs of three or more failures in a row, not failures in total.",
   "Run the tests until all 6 pass. Each exercise has a second test that adds rows first, so an answer typed by hand fails."
  ],
  "hints": [
   "`sum(amount_minor) OVER (ORDER BY created_at, entry_id)`: with a unique order, no row has a peer.",
   "`RANGE BETWEEN interval '6 days' PRECEDING AND CURRENT ROW` over the day. Read payments from 23 February in the CTE, and keep March outside.",
   "Compute the island id over all logins in a CTE. Then `WHERE NOT success GROUP BY customer_id, island HAVING count(*) >= 3`."
  ],
  "done_when": "All 6 tests in `WindowFramesTest` pass."
 },
 "drill": {
  "title": "The islands of one customer",
  "minutes": 5,
  "prompt": "Close the lab. Write one query that lists each island of the logins of Jonas (customer 10), successes and failures. Show the outcome, the number of attempts and the first and last time, in time order. On the test Mac, the answer has 4 rows: f 2, t 1, f 2, t 1. Then compare your query with the answer.",
  "answer": {"lang": "sql", "title": "jonas_islands.sql",
             "src": "SELECT success, count(*) AS attempts, min(occurred_at) AS first_at, max(occurred_at) AS last_at\nFROM (SELECT occurred_at, success,\n             row_number() OVER (ORDER BY occurred_at, event_id)\n           - row_number() OVER (PARTITION BY success ORDER BY occurred_at, event_id) AS island\n      FROM login_events\n      WHERE customer_id = 10) AS numbered\nGROUP BY success, island\nORDER BY first_at;\n"}
 },
 "recap": [
  "The default frame is RANGE up to the current row and its peers, so tied rows show one total. A unique ORDER BY fixes it.",
  "ROWS counts rows, RANGE measures by the sort value, and GROUPS counts sets of peers: six rows back is not six days back.",
  "The default frame ends at the current row, so `last_value` needs a full frame, or use `min` or a reversed `first_value`.",
  "Two `row_number()` calls, one for all rows and one for each value, have a constant difference along an island.",
  "When the gap is a time, mark each start with `lag` and number the islands with a running sum of the marks."
 ],
 "quiz": [
  {"q": "`count(*) OVER (ORDER BY day)` shows 3, 3, 3 on the three payments of one day. Which change makes it count 1, 2, 3 in the same order on each run?",
   "options": ["Add `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`", "Add `PARTITION BY day`",
               "Add `payment_id` to the ORDER BY of the window", "Write the default RANGE frame out in full"],
   "answer": 2,
   "why": "With a unique order, no row has a peer, so the default frame ends at the current row, and the ids fix the order. ROWS alone also counts 1, 2, 3, but PostgreSQL chooses which payment gets which number. PARTITION BY day keeps the tie inside the day."},
  {"q": "Daily sales exist for 1, 2, 3, 7 and 8 June. On which days do `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` and `RANGE BETWEEN interval '2 days' PRECEDING AND CURRENT ROW` give different sums?",
   "options": ["Only on 3 June", "On 7 and 8 June", "Only on 1 June", "On none of the days"],
   "answer": 1,
   "why": "Up to 3 June the days are in a row, so two rows back is two days back. On 7 June, ROWS takes the 2nd, 3rd and 7th, and RANGE takes 5 to 7 June: only the 7th. On 8 June, ROWS takes the 3rd, 7th and 8th, and RANGE only the 7th and 8th."},
  {"q": "`last_value(created_at) OVER (PARTITION BY card_id ORDER BY created_at)` must show the latest payment time of each card on each row. What does it show?",
   "options": ["The time of the row itself, or of its last peer", "The latest time of the card, on each row",
               "NULL except on the last row of the card", "The first payment time of the card"],
   "answer": 0,
   "why": "The default frame ends at the last peer of the current row. So the last row of the frame is the current row or a peer. On the test Mac, the same window gave 75000 next to 75000. Use `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`, or `max(created_at) OVER (PARTITION BY card_id)`."},
  {"q": "You compute the island id with two `row_number()` calls, but you add `WHERE NOT success` to the same query. What happens to Jonas, who failed two times, got in, and failed two times again?",
   "options": ["Each failure becomes its own island", "PostgreSQL rejects the query",
               "The result stays correct: two islands of 2", "His four failures become one island of 4"],
   "answer": 3,
   "why": "WHERE runs before the window, so the successes are gone before the numbering. The two counters then go up together on each failure, and the difference is 0 for all four. Number all logins first, and keep the failures one level up.",
   "from": "sql-06"},
  {"q": "A query needs a session number: a running sum of marks that come from `lag`. Someone writes `sum(CASE WHEN occurred_at - lag(occurred_at) OVER w > interval '10 minutes' THEN 1 ELSE 0 END) OVER w`. What happens?",
   "options": ["It works, because the two windows are the same", "It fails: window function calls cannot be nested",
               "It returns NULL for each row", "It counts each login as a new session"],
   "answer": 1,
   "why": "A window function cannot take the result of another window function at the same level. On the test Mac, such a query failed with `window function calls cannot be nested`. Compute the marks in a CTE, and sum them in the query around it."}
 ],
 "terms": [
  {"term": "Frame", "plain": "The rows of the partition that a window function reads for the current row."},
  {"term": "ROWS mode", "plain": "A frame measured in rows: `6 PRECEDING` is six rows back."},
  {"term": "RANGE mode", "plain": "A frame measured by the sort value: `interval '6 days' PRECEDING` is six days back; a row takes in all its peers."},
  {"term": "GROUPS mode", "plain": "A frame measured in sets of peers: `1 PRECEDING` is the set of tied rows before."},
  {"term": "Peers", "plain": "Rows that tie on the ORDER BY of the window."},
  {"term": "Default frame", "plain": "With an ORDER BY and no frame clause: RANGE from the start of the partition to the last peer of the current row."},
  {"term": "Island and gap", "plain": "An island is a run of adjacent rows with one value; a gap is where the value changes or the time jumps."}
 ],
 "explain_back": {
  "prompt": "A screen shows a running total of deposits that sometimes jumps by two deposits at once. Its \"balance at month end\" column, written with `last_value`, repeats the balance of each row. Explain both bugs with the word frame, and fix them.",
  "answer": "Both bugs come from the default frame: RANGE from the start to the current row, which in RANGE mode takes in each peer, each row with the same sort value. Two deposits with the same time are peers, so the running total of each one already holds the other. The fix is a unique ORDER BY, such as the time and then the id, with ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW. `last_value` returns the last row of the frame, and the default frame ends at the current row. To get the last balance of the month, give it PARTITION BY month and ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING."
 },
 "deeper": {
  "minutes": 8,
  "body": "A frame can leave rows out with `EXCLUDE CURRENT ROW`, `EXCLUDE GROUP`, `EXCLUDE TIES` or `EXCLUDE NO OTHERS` (the default). `avg(amount_minor) OVER (PARTITION BY merchant_id ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING EXCLUDE CURRENT ROW)` is the average of the other payments of the merchant. On the test Mac, payment 3 of Volt (129900) got 35074, while the average with itself is 48621. A large payment then does not pull up the average that it is compared with.\n\nFor `sum`, `count` and `avg`, PostgreSQL can keep a running result and subtract the row that leaves a moving frame. The PostgreSQL 18 docs of user-defined aggregates call this moving-aggregate mode, and it needs an inverse transition function. On the test Mac, `pg_aggregate.aggminvtransfn` named one for `sum`, `count` and `avg` of bigint, and none for `min` and `max`.\n\nThe SQL standard has row pattern recognition (`MATCH_RECOGNIZE`) for patterns richer than a run of one value. The PostgreSQL 18 list of unsupported features names it (R010 and R020). On the test Mac, a `MATCH_RECOGNIZE` query failed with a syntax error. So the methods of this lesson are what you use in its place."
 },
 "sources": [
  {"title": "PostgreSQL 18: Window function calls (frame clause, peers)", "url": PG + "sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS"},
  {"title": "PostgreSQL 18: Window functions", "url": PG + "functions-window.html"},
  {"title": "PostgreSQL 18: SELECT (WINDOW clause)", "url": PG + "sql-select.html"},
  {"title": "PostgreSQL 18: User-defined aggregates, moving-aggregate mode", "url": PG + "xaggr.html"},
  {"title": "PostgreSQL 18: Unsupported features of the SQL standard", "url": PG + "unsupported-features-sql-standard.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/sql07_stage.py)
from sql07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
