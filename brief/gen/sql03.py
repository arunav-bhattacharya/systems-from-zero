"""Lesson sql-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql03.py

The running example: the course database `course` (labs/env/postgres.yml, PostgreSQL 18.7): card 8 and its four
payments, the eight merchants and their June payments, Kofi (customer 11) with no account, and the 9 accounts with a
NULL `customer_id`. The join timings come from the large data set (`/seed/load-big.sql`, schema `big`). Each number and
each output comes from a run on the test Mac; the runs are listed in brief/retrofit/sql-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/sql/src"


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"

# ------------------------------------------------------------------ part 1
S0 = """Count the matches before you run a join: it returns one row for each pair of rows that match, no more and no less. Payment 17 holds `card_id 8` and `merchant_id 4`. The names live in other tables, as the lesson on schema design put them, so you follow the keys back.

The meaning of a join is a nested loop. For each row on the left, look at each row on the right, and keep the pairs that make the condition true:

```kotlin
for (p in payments)
    for (m in merchants)
        if (p.merchantId == m.merchantId) emit(p, m)
```

The database can run it another way, as part 4 shows, but the result must be the result of this loop. Take the `if` away, and you get a cross join: on the test Mac, `payments CROSS JOIN merchants` gave 296 rows, 37 payments times 8 merchants. Put the `if` back as `ON`, and you get an inner join, `JOIN ... ON`. It gave 37 rows.

Why exactly 37? Each payment has one merchant, because `merchant_id` is `NOT NULL` and a foreign key. Turn it around, and a merchant appears once for each of its payments. For card 8, the join returned 4 rows, and Volt Electronics came back two times, next to payments 17 and 18. A join copies a right row for each left row that it matches. That is how the flat file of the lesson on schema design came to repeat each detail.

Joins chain. From payments to cards, to accounts, to customers, each `JOIN ... ON` follows a foreign key to the primary key that it points to. So each step finds one row, and payment 17 stays one row: `Farid Haddad`, `Volt Electronics`, 18999. Leave out one `ON`, and that step turns into a cross join, with a result that is wrong and large.

Next action: predict the two counts of the box, then run it."""


def pairs(wide):
    lab_ = ("The join of the four payments of card 8 with the merchants. Payment 6 matches Blue Fern Cafe, payments 17 and "
            "18 both match Volt Electronics, and payment 33 matches Quick Bite. Volt Electronics appears in two result rows.")
    W = 700 if wide else 340
    lw, rw = (150, 200) if wide else (120, 170)
    lx, rx = (90, 700 - 90 - 200) if wide else (10, 340 - 10 - 170)
    s = Svg(W, 186, lab_)
    s.text(lx + lw / 2, 16, "payments of card 8" if wide else "card 8", "cap mute")
    s.text(rx + rw / 2, 16, "merchants", "cap mute")
    ys = [26, 66, 106, 146]
    for y, t in zip(ys, ["payment 6", "payment 17", "payment 18", "payment 33"]):
        s.card(lx, y, lw, 32, t, "peach")
    rows = {"Blue Fern Cafe": 26, "Volt Electronics": 86, "Quick Bite": 146}
    for t, y in rows.items():
        s.card(rx, y, rw, 32, t, "acc" if t.startswith("Volt") else "lilac")
    for y, t in zip(ys, ["Blue Fern Cafe", "Volt Electronics", "Volt Electronics", "Quick Bite"]):
        s.line(lx + lw + 4, y + 16, rx - 6, rows[t] + 16, "ln", True)
    return s.svg()


FIG0 = figure(
    "Two payments match Volt, so Volt comes back two times",
    "The four payments of card 8 and the merchant that each one matches. Each arrow is one result row.",
    pairs(True), pairs(False),
    "The inner join on the test Mac returned 4 rows for card 8. The 37 payments give 37 rows, one for each match.")

TRY0 = psql("psql, database course", """
SELECT count(*) FROM payments CROSS JOIN merchants;
SELECT count(*) FROM payments p JOIN merchants m ON m.merchant_id = p.merchant_id;

SELECT p.payment_id, cu.full_name AS customer, m.name AS merchant, p.amount_minor
FROM payments p
JOIN cards c      ON c.card_id = p.card_id
JOIN accounts a   ON a.account_id = c.account_id
JOIN customers cu ON cu.customer_id = a.customer_id
JOIN merchants m  ON m.merchant_id = p.merchant_id
WHERE p.payment_id = 17;
""")

# ------------------------------------------------------------------ part 2
S1 = """Put a condition on the right table of a `LEFT JOIN` into `ON`. In `WHERE`, it turns the outer join back into an inner join, with no error.

The finance team wants each merchant with its June payments. An inner join answers for four merchants and leaves out the other four, because their inner loop found no match. Change one rule of the loop. When the inner loop finds nothing, emit the left row one time, with NULL in each right column. That is a left outer join, `LEFT JOIN`. On the test Mac, with the June condition in `ON`, it returned 8 rows, and merchants 4, 6, 7 and 8 had ∅ as `payment_id`.

Now move the June condition from `ON` to `WHERE`. The same query returned 4 rows. The logical order of the lesson on NULL explains it. FROM, with its joins, runs first, and WHERE runs after it.

- `ON` is part of the join. It decides which payments count as a match, and a merchant with no match still gets its NULL row.
- `WHERE` runs on the finished rows. For a NULL row, `p.created_at >= '2026-06-01'` is unknown, and WHERE keeps only true.

A condition on the left table, such as `m.country_code = 'US'`, belongs in `WHERE`. `RIGHT JOIN` keeps the unmatched rows of the right table, and `FULL JOIN` keeps them from both sides.

A join can also use one table two times. `customers.referred_by` points to another row of `customers`, so `customers c JOIN customers r ON r.customer_id = c.referred_by` pairs each customer with the customer who invited them. That is a self join. On the test Mac, 4 of those invitations crossed a border. The customers with no referrer did not appear, because `r.customer_id = NULL` never matches.

Next action: run the box, and predict the row count of the second query."""


def outer(where):
    def draw(s, x, y):
        rows = [("1", "34"), ("2", "36"), ("3", "37"), ("4", "∅"), ("5", "35"), ("6", "∅"), ("7", "∅"), ("8", "∅")]
        for i, (mid, pid) in enumerate(rows):
            col, r = i % 2, i // 2
            cx, cy = x + 10 + col * 156, y + r * 40
            gone = where and pid == "∅"
            hue = "stone" if gone else "lilac"
            if where and mid == "4":
                hue = "acc"
            s.card(cx, cy, 144, 32, f"{mid}: {'dropped' if gone else pid}", hue)
    return draw


L1 = ("Two versions of the LEFT JOIN of merchants with their June payments. With the June condition in ON, all 8 merchants "
      "stay, and merchants 4, 6, 7 and 8 have NULL as the payment. With the condition in WHERE, merchants 4, 6, 7 and 8 are "
      "dropped, and 4 rows remain.")
V1 = [("June condition in ON: 8 rows", outer(False)), ("June condition in WHERE: 4 rows", outer(True))]
FIG1 = figure(
    "The June condition in WHERE drops the four merchants that the LEFT JOIN kept",
    "Each card is one merchant id and its June payment id, or ∅ when it has none.",
    compare(L1, 154, *V1), compare(L1, 154, *V1, wide=False),
    "Both queries ran on the test Mac. In WHERE, `NULL >= '2026-06-01'` is unknown, so the NULL rows go.")

TRY1 = psql("psql, database course", """
\\pset null '∅'
SELECT m.merchant_id, m.name, p.payment_id
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.merchant_id
  AND p.created_at >= '2026-06-01' AND p.created_at < '2026-07-01'
ORDER BY m.merchant_id, p.payment_id;

SELECT m.merchant_id, m.name, p.payment_id
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.merchant_id
WHERE p.created_at >= '2026-06-01' AND p.created_at < '2026-07-01'
ORDER BY m.merchant_id, p.payment_id;

SELECT c.customer_id, c.country_code, r.customer_id AS referrer_id, r.country_code AS referrer_country
FROM customers c
JOIN customers r ON r.customer_id = c.referred_by
WHERE c.country_code <> r.country_code
ORDER BY c.customer_id;
""")

# ------------------------------------------------------------------ part 3
S2 = """Ask "does a match exist?" with `EXISTS`, and "does no match exist?" with `NOT EXISTS`. Do not write the second question as `NOT IN` over a column that can be NULL: one NULL empties the result.

Which customers have a card? The inner join of customers, accounts and cards returned 14 rows for 11 customers, because customers 2, 4 and 9 have two cards each. `SELECT DISTINCT` hides the copies, but the question was about customers, not cards. A semi join answers it: emit the left row when the first match comes, and stop looking. SQL writes it as `EXISTS`:

```sql
SELECT cu.customer_id, cu.full_name
FROM customers cu
WHERE EXISTS (SELECT 1 FROM accounts a JOIN cards c ON c.account_id = a.account_id
              WHERE a.customer_id = cu.customer_id);
```

The subquery names `cu` of the outer query, so it is a correlated subquery. It gave 11 rows, each customer one time.

The opposite question is an anti join: emit the left row only when no match exists. Which customer has no account? On the test Mac:

1. `WHERE NOT EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = cu.customer_id)` returned Kofi Mensah, customer 11.
2. `LEFT JOIN accounts a ON ... WHERE a.account_id IS NULL` also returned Kofi. Test a column that is never NULL in a real row, such as the primary key.
3. `WHERE customer_id NOT IN (SELECT customer_id FROM accounts)` returned 0 rows.

Why 0?

`accounts` has 23 rows, and only 14 have a `customer_id`. The other 9 belong to merchants and to the company. `11 NOT IN (list)` means `11 <> 1 AND 11 <> 2 AND ...`, and the list includes `11 <> NULL`, which is unknown. True and unknown give unknown, and WHERE drops Kofi. `NOT EXISTS` asks another question: is there a row where the condition is true? A NULL row never makes it true, so the answer for Kofi is a clear no.

`NOT IN` with a short list of fixed values, such as `status NOT IN ('failed', 'pending')`, is safe when the column itself is `NOT NULL`.

Next action: run the box, and predict the row count of each of the three anti joins."""


def anti(nin):
    def draw(s, x, y):
        s.card(x + 40, y, 240, 34, "Kofi, customer 11", "peach")
        s.line(x + 160, y + 38, x + 160, y + 54, "ln", True)
        s.card(x + 10, y + 58, 300, 34, "11 <> NULL: unknown" if nin else "a row with customer_id = 11?", "stone")
        s.line(x + 160, y + 96, x + 160, y + 112, "ln", True)
        if nin:
            s.card(x + 40, y + 116, 240, 34, "unknown: Kofi dropped", "acc")
        else:
            s.card(x + 40, y + 116, 240, 34, "no row: Kofi kept", "mint")
    return draw


L2 = ("Two versions of the anti join for Kofi, customer 11. With NOT EXISTS, PostgreSQL asks if a row with customer_id 11 "
      "exists, finds none, and keeps Kofi. With NOT IN, the list includes NULL, 11 <> NULL is unknown, and Kofi is dropped.")
V2 = [("NOT EXISTS", anti(False)), ("NOT IN (list with 9 NULLs)", anti(True))]
FIG2 = figure(
    "One NULL in the NOT IN list makes the test unknown, so Kofi disappears",
    "One customer through the two anti joins, from the top to the bottom.",
    compare(L2, 152, *V2), compare(L2, 152, *V2, wide=False),
    "On the test Mac, NOT EXISTS returned customer 11 and NOT IN returned 0 rows. 9 of 23 accounts have a NULL customer_id.")

TRY2 = psql("psql, database course", """
SELECT cu.customer_id, cu.full_name
FROM customers cu
WHERE NOT EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = cu.customer_id);

SELECT cu.customer_id, cu.full_name
FROM customers cu
LEFT JOIN accounts a ON a.customer_id = cu.customer_id
WHERE a.account_id IS NULL;

SELECT customer_id, full_name
FROM customers
WHERE customer_id NOT IN (SELECT customer_id FROM accounts);

SELECT count(*) AS accounts, count(customer_id) AS with_customer FROM accounts;
""")

# ------------------------------------------------------------------ part 4 (the video "hash-join" sits here)
S3 = """Read the join node in `EXPLAIN` to see how PostgreSQL found the pairs. The loop of part 1 gives the meaning of a join, but as a method it is slow, and the planner picks a faster one.

The large data set of the course (`/seed/load-big.sql`, schema `big`) has 1,000,478 payments and 2,500 merchants. With each faster method switched off, the plain loop joined them in 16.5 to 17.3 s on the test Mac. Its join filter rejected 625,447,966 pairs. The planner has three better methods:

1. Nested loop with an index. For each payment, look up the merchant in `merchants_pkey`, the B-tree of the primary key. With a `Memoize` cache in front of it, that took 168.9 to 173.3 ms.
2. Hash join. Read the 2,500 merchants into a hash table of 130 kB, keyed on `merchant_id`. Then each payment looks in one bucket only. That took 110.4 to 111.1 ms on one core, and 49.8 to 50.7 ms with 2 parallel workers.
3. Merge join. When both inputs come sorted by the join key, walk the two lists side by side.

The times are `EXPLAIN (ANALYZE, TIMING OFF)`, three runs each, and they change with the load of the computer. A hash join needs an `=` in the condition. Its hash table must fit in `work_mem`, which was 4 MB in the course container. If not, PostgreSQL splits the work into batches on disk.

Semi and anti joins use the same machinery. On the small course data, `NOT EXISTS` ran as a `Hash Anti Join`. `NOT IN` ran as no join at all: a scan of customers with the filter `NOT (ANY (customer_id = (hashed SubPlan 1).col1))`. It cannot be an anti join, because of the NULL rule of part 3.

The planner chooses from its estimates of each cost, and `EXPLAIN` shows the choice. The lesson on indexes and EXPLAIN shows how the plan changes when a table grows.

Next action: run the box, and find the join node of each plan."""

FIG3 = figure(
    "The plain loop takes 17 s, and each method of the planner takes under 0.2 s",
    "The median of three runs of each join method, in milliseconds, on the large data set.",
    bars([("plain nested loop", 17242, "17,242 ms", "stone"), ("loop with index", 172.9, "172.9 ms", "stone"),
          ("hash join, 1 core", 110.7, "110.7 ms", "mint"), ("hash join, 2 workers", 50.4, "50.4 ms", "mint")], 17242,
         "Bars: the plain nested loop takes 17,242 ms, the nested loop with an index 172.9 ms, the hash join on one core "
         "110.7 ms, and the hash join with two workers 50.4 ms.", 0),
    bars([("plain nested loop", 17242, "17,242", "stone"), ("loop with index", 172.9, "172.9", "stone"),
          ("hash join, 1 core", 110.7, "110.7", "mint"), ("hash join, 2 workers", 50.4, "50.4", "mint")], 17242,
         "Bars in milliseconds: 17,242, 172.9, 110.7 and 50.4.", 0, wide=False),
    "`EXPLAIN (ANALYZE, TIMING OFF)` on the test Mac, PostgreSQL 18.7. 17,242 ms against 110.7 ms is about 156 times.")

TRY3 = psql("psql, database course", """
EXPLAIN (COSTS OFF)
SELECT p.payment_id, m.name FROM payments p JOIN merchants m ON m.merchant_id = p.merchant_id;

EXPLAIN (COSTS OFF)
SELECT cu.customer_id FROM customers cu
WHERE NOT EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = cu.customer_id);

EXPLAIN (COSTS OFF)
SELECT customer_id FROM customers
WHERE customer_id NOT IN (SELECT customer_id FROM accounts);
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-03",
 "format": 2,
 "title": "Joins, including semi and anti joins",
 "minutes": 55,
 "goal": "By the end, you can predict how many rows a join returns and keep the unmatched rows of an outer join. You can also write semi and anti joins that survive NULL, and read the join method in EXPLAIN.",
 "before": [
  {"id": "sql-02", "idea": "Each fact sits in one table, and other tables point to it by its primary key."},
  {"id": "sql-01", "idea": "A comparison with NULL is unknown, and WHERE keeps only true."}
 ],
 "warmup": {
  "q": "`accounts.customer_id` is NULL for the 9 accounts of merchants and of the company. Customer 11, Kofi, has no account. How many rows does `SELECT * FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM accounts)` return?",
  "options": ["1: customer 11", "0", "9: one for each NULL", "None: the query fails on the NULL values"],
  "answer": 1,
  "why": "On the test Mac, it returned 0 rows, with no error. For Kofi, the test includes `11 <> NULL`, which is unknown, so the whole test is unknown and WHERE drops him. `NOT EXISTS` returns customer 11."
 },
 "sections": [
  {"h": "A join pairs rows that match", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18 tutorial: Joins between tables", "url": PG + "tutorial-join.html", "kind": "docs"}],
   "try": {"title": "Count the pairs", "minutes": 3,
    "steps": [f"From the `labs` folder, start PostgreSQL 18 with `{UP}`, and open psql with `{PSQL}`.",
              "Predict the two counts: each pair, then only the pairs that match.",
              "Run the box, and read who paid whom in payment 17."],
    "code": TRY0,
    "expect": "The counts are 296 and 37. The chain returns one row:\n\n```text\n payment_id |   customer   |     merchant     | amount_minor\n------------+--------------+------------------+--------------\n         17 | Farid Haddad | Volt Electronics |        18999\n```"}},
  {"h": "Outer joins keep the rows that found no partner", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Table expressions (joined tables)", "url": PG + "queries-table-expressions.html", "kind": "docs"}],
   "try": {"title": "Turn a LEFT JOIN into an inner join by accident", "minutes": 4,
    "steps": ["Run the first query, with the June condition in `ON`, and count the rows.",
              "Predict the count of the second query, then run it.",
              "Run the self join. Which customers were invited from another country?"],
    "code": TRY1,
    "expect": "The first query returns 8 rows, the second 4 (merchants 1, 2, 3 and 5). The self join returns 4 rows:\n\n```text\n customer_id | country_code | referrer_id | referrer_country\n-------------+--------------+-------------+------------------\n           3 | FR           |           1 | IN\n           5 | DE           |           1 | IN\n           6 | GB           |           3 | FR\n          12 | DE           |           7 | SG\n```"}},
  {"h": "EXISTS and NOT EXISTS ask whether a match exists", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Subquery expressions", "url": PG + "functions-subquery.html", "kind": "docs"}],
   "try": {"title": "Find the customer with no account, three ways", "minutes": 4,
    "steps": ["Predict the row count of each of the three anti joins.",
              "Run them, one at a time.",
              "Run the last count. The difference is the number of NULLs that break `NOT IN`."],
    "code": TRY2,
    "expect": "The first two return `11 | Kofi Mensah`. The `NOT IN` query returns `(0 rows)`. The counts are 23 and 14, so 9 accounts have a NULL `customer_id`. With `WHERE customer_id IS NOT NULL` in the subquery, `NOT IN` also returned Kofi on the test Mac, but only while someone keeps that filter."}},
  {"h": "How PostgreSQL finds the pairs without trying them all", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Planner method configuration", "url": PG + "runtime-config-query.html", "kind": "docs"}],
   "try": {"title": "Read the join method in EXPLAIN", "minutes": 4,
    "steps": ["Run the three plans. `COSTS OFF` hides the estimates, so the shape is easier to read.",
              "In each plan, find the join node and the input under the `Hash` node.",
              "Compare the `NOT EXISTS` plan with the `NOT IN` plan. Leave psql with `\\q`, and stop the database with `docker compose -f env/postgres.yml down`."],
    "code": TRY3,
    "expect": "The first plan is a `Hash Join`, with merchants under `Hash`: the build side. The second is a join too:\n\n```text\n Hash Anti Join\n   Hash Cond: (cu.customer_id = a.customer_id)\n   ->  Seq Scan on customers cu\n   ->  Hash\n         ->  Seq Scan on accounts a\n```\n\nThe third is a `Seq Scan on customers` with `Filter: (NOT (ANY (customer_id = (hashed SubPlan 1).col1)))`: no join."}}
 ],
 "analogy": "Picture the cloakroom of a party. Each guest is a row on the left, and each coat, with its ticket number, is a row on the right. The list of coats with the names of their owners is an inner join. A guest with two coats is on it two times, and a guest with no coat is not on it. The guest list with a coat column, blank for a guest with no coat, is a `LEFT JOIN`. \"Who brought a coat?\" is `EXISTS`, and it names each guest one time.\n\nA smart clerk hangs the coats on rails by the last digit of the ticket. Then each guest sends the clerk to one rail: the build and the probe of a hash join. The picture breaks at the smudged ticket. A clerk who cannot read one ticket still knows that it is not Kofi's coat, but `NOT IN` says \"unknown\" for Kofi and drops him.",
 "in_your_world": "You meet joins in each repository method that loads an entity with its children. A list endpoint that joins orders to their items and then counts orders counts items. A \"users with no orders\" report written as `NOT IN (SELECT user_id FROM orders)` returns nothing on the day that one order has a NULL `user_id`. An ORM can put a filter on a child table into `WHERE` of an outer join, and then the parents with no children drop out.",
 "mistake": "The usual mistake is a filter on the right table of a `LEFT JOIN` in `WHERE`. The query runs, the outer join turns into an inner join, and the rows with no match vanish with no error. Put that filter in `ON`. The second mistake is an anti join with `NOT IN` over a nullable column; write `NOT EXISTS`.",
 "worked": {
  "title": "Customers with no succeeded payment from April to June",
  "steps": [
   {"say": "The marketing team wants the customers who completed no payment in April, May and June 2026. That is an anti join. Write the chain of joins inside `NOT EXISTS`, and tie it to the outer row.", "lang": "sql",
    "code": "SELECT cu.customer_id, cu.full_name\nFROM customers cu\nWHERE NOT EXISTS (\n    SELECT 1\n    FROM accounts a\n    JOIN cards c    ON c.account_id = a.account_id\n    JOIN payments p ON p.card_id = c.card_id\n    WHERE a.customer_id = cu.customer_id\n      AND p.status = 'succeeded'\n      AND p.created_at >= '2026-04-01' AND p.created_at < '2026-07-01'\n)\nORDER BY cu.customer_id;"},
   {"say": "On the test Mac it returned five customers, each for a different reason. Kofi (11) has no account, and Lena (12) has an account but no card. Hugo, Ivy and Jonas have cards, but no succeeded payment in the range.", "lang": "text",
    "code": " customer_id |  full_name\n-------------+-------------\n           8 | Hugo Silva\n           9 | Ivy Chen\n          10 | Jonas Weber\n          11 | Kofi Mensah\n          12 | Lena Novak"},
   {"say": "Check the answer from the other side. On the test Mac, plain joins with `DISTINCT` found 8 customers who paid. 13 minus 8 leaves the 5 of the anti join.", "lang": "sql",
    "code": "SELECT DISTINCT a.customer_id\nFROM payments p\nJOIN cards c    ON c.card_id = p.card_id\nJOIN accounts a ON a.account_id = c.account_id\nWHERE p.status = 'succeeded'\n  AND p.created_at >= '2026-04-01' AND p.created_at < '2026-07-01';\n-- 1, 2, 3, 4, 5, 6, 7, 13"}
  ]
 },
 "lab": {
  "title": "An anti join, an outer join and a semi join, checked against the course data",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l03/never_referred_anyone.sql",
            f"{lab}/main/resources/sfz/sql/l03/merchant_failed_payments.sql",
            f"{lab}/main/resources/sfz/sql/l03/merchants_with_refunds.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 6 failed. Each file holds a query that runs and looks right.",
   "`never_referred_anyone.sql` uses `NOT IN` and returns nothing. Write it as an anti join with `NOT EXISTS`.",
   "`merchant_failed_payments.sql` uses a `LEFT JOIN` and still loses merchants. Move the condition to its place.",
   "`merchants_with_refunds.sql` repeats merchants. Write it as a semi join with `EXISTS`, with no `DISTINCT`.",
   "Run the tests until all 6 pass. Each exercise has a second test that adds rows first."
  ],
  "hints": [
   "`SELECT count(*), count(referred_by) FROM customers` tells you if the `NOT IN` list has NULLs.",
   "A condition in `ON` decides what counts as a match. A condition in `WHERE` runs on the finished rows, the NULL rows included.",
   "The EXISTS subquery joins refunds to their payments, and one condition ties a payment to the outer merchant."
  ],
  "done_when": "All 6 tests in `JoinsTest` pass."
 },
 "drill": {
  "title": "The four join shapes from memory",
  "minutes": 5,
  "prompt": "Over `customers cu`, `accounts a` and `cards c`, write four queries. Inner: each card with its owner (14 rows on the test Mac). Left: each customer with their cards (16 rows). Semi: customers with a card, one time each (11 rows). Anti: customers with no card (2 rows). Then compare with the answer.",
  "answer": {"lang": "sql", "title": "join_shapes.sql",
             "src": "-- inner\nSELECT c.card_id, cu.full_name\nFROM cards c JOIN accounts a   ON a.account_id = c.account_id\n             JOIN customers cu ON cu.customer_id = a.customer_id;\n\n-- left\nSELECT cu.full_name, c.card_id\nFROM customers cu\nLEFT JOIN (accounts a JOIN cards c ON c.account_id = a.account_id)\n       ON a.customer_id = cu.customer_id;\n\n-- semi\nSELECT cu.full_name FROM customers cu\nWHERE EXISTS (SELECT 1 FROM accounts a JOIN cards c ON c.account_id = a.account_id\n              WHERE a.customer_id = cu.customer_id);\n\n-- anti: Kofi Mensah and Lena Novak\nSELECT cu.full_name FROM customers cu\nWHERE NOT EXISTS (SELECT 1 FROM accounts a JOIN cards c ON c.account_id = a.account_id\n                  WHERE a.customer_id = cu.customer_id);\n"}
 },
 "recap": [
  "A join returns one row for each pair that matches, so count the matches first: 37 payments give 37 rows with their merchants.",
  "A filter on the right table of a `LEFT JOIN` goes in `ON`; in `WHERE` it drops the NULL rows, 8 rows became 4.",
  "`EXISTS` and `NOT EXISTS` ask if a match exists, and one NULL in a `NOT IN` list empties the result.",
  "The loop gives the meaning, and the planner picks the method: the hash join took 110.7 ms where the plain loop took 17,242 ms."
 ],
 "quiz": [
  {"q": "There are 37 payments. Payment 5 has two refunds, four other payments have one each, and the rest have none. How many rows does `payments p LEFT JOIN refunds r ON r.payment_id = p.payment_id` return?",
   "options": ["37", "38", "43", "6"],
   "answer": 1,
   "why": "Each payment appears once for each matching refund, or once with NULLs. Payment 5 matches two times, so it adds one row: 38, as on the test Mac."},
  {"q": "`SELECT * FROM merchants WHERE merchant_id NOT IN (SELECT merchant_id FROM accounts)` returns 0 rows, but some merchants have no account. What is the best fix?",
   "options": ["Add DISTINCT to the subquery", "Write `<> ALL` in place of NOT IN",
               "Write `WHERE NOT EXISTS (SELECT 1 FROM accounts a WHERE a.merchant_id = merchants.merchant_id)`",
               "Wrap the column in coalesce(merchant_id, 0)"],
   "answer": 2,
   "why": "`accounts.merchant_id` is NULL for customer accounts, and one NULL makes each NOT IN test unknown. A NULL row never makes the NOT EXISTS condition true. `<> ALL` is the same test as NOT IN.",
   "from": "sql-01"},
  {"q": "A query has `FROM merchants m LEFT JOIN payments p ON p.merchant_id = m.merchant_id WHERE p.status = 'failed'`. What does it return?",
   "options": ["Each merchant, with NULLs where it has no failed payment", "Each merchant one time",
               "Only merchants with failed payments, one row for each failed payment", "An error: WHERE cannot name the right table"],
   "answer": 2,
   "why": "WHERE runs after the join, and the NULL rows fail `p.status = 'failed'`, so the LEFT JOIN acts as an inner join. Put the condition in ON to keep each merchant. That is exercise 2 of the lab."},
  {"q": "Which customers have at least one card, each one time? Customers 2, 4 and 9 have two cards each.",
   "options": ["An inner join of customers, accounts and cards", "A LEFT JOIN with `WHERE c.card_id IS NULL`",
               "`WHERE EXISTS` with a subquery on accounts and cards", "`WHERE customer_id NOT IN` the card owners"],
   "answer": 2,
   "why": "EXISTS is a semi join: it emits the customer at the first match. The inner join gave 14 rows for 11 customers on the test Mac; EXISTS gave 11."},
  {"q": "On the large data set, what did the hash join of payments and merchants put into memory?",
   "options": ["All 1,000,478 payments", "The 2,500 merchants, in 130 kB", "Both tables, sorted", "Nothing: it reads an index"],
   "answer": 1,
   "why": "A hash join builds its table from the smaller input, then reads the larger one one time. `EXPLAIN ANALYZE` showed `Buckets: 4096  Batches: 1  Memory Usage: 130kB` for the 2,500 merchants."}
 ],
 "terms": [
  {"term": "Inner join", "plain": "The pairs of rows that make the ON condition true, one result row for each pair."},
  {"term": "Left outer join", "plain": "An inner join, plus each left row with no match, with NULL in the right columns."},
  {"term": "Self join", "plain": "A join of a table with itself, under two aliases."},
  {"term": "Semi join", "plain": "Each left row that has at least one match, one time: `EXISTS`."},
  {"term": "Anti join", "plain": "Each left row that has no match: `NOT EXISTS`."},
  {"term": "Correlated subquery", "plain": "A subquery that names a column of the outer query."},
  {"term": "Hash join", "plain": "A join that builds a hash table from the smaller input and probes it with each row of the larger one."}
 ],
 "explain_back": {
  "prompt": "A teammate wrote `WHERE customer_id NOT IN (SELECT customer_id FROM accounts)` and got no rows, although Kofi has no account. Explain why, and give the fix.",
  "answer": "Nine accounts belong to merchants and to the company, so their `customer_id` is NULL. `11 NOT IN (list)` means 11 is not equal to each value, and that includes `11 <> NULL`, which is unknown. True and unknown give unknown, and WHERE keeps only true, so Kofi drops out with no error. `NOT EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = cu.customer_id)` asks if a row with a true condition exists. NULL rows never match, so Kofi comes back."
 },
 "deeper": {
  "minutes": 6,
  "body": "Joins copy rows, and an aggregate adds up the rows that it gets. Merchant 5, Harbor Hotel, has 6 succeeded payments with a sum of 335,500 cents. Join the refunds to show them next to the payments, then add up: on the test Mac, `sum(p.amount_minor)` gave 383,500 over 7 rows. Payment 5 has two refunds, so the join returns it two times, and its amount counts two times. The lesson on aggregation builds the fix: add up each child table first, then join.\n\n`JOIN ... USING (merchant_id)` is a short form of `ON a.merchant_id = b.merchant_id` that also merges the two columns. `NATURAL JOIN` joins on each column with the same name, so it breaks when someone adds a `created_at` column to both tables. The lesson on LATERAL joins shows a join whose right side reads the current left row."
 },
 "sources": [
  {"title": "PostgreSQL 18: Table expressions (joined tables)", "url": PG + "queries-table-expressions.html"},
  {"title": "PostgreSQL 18: Subquery expressions", "url": PG + "functions-subquery.html"},
  {"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html"},
  {"title": "PostgreSQL 18: Planner method configuration", "url": PG + "runtime-config-query.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/sql03_stage.py), added by another agent
from sql03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
