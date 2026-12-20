"""Lesson sql-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql01.py

The running example: the course database `course` (labs/env/postgres.yml, PostgreSQL 18.7), with 13 customers,
8 merchants and 37 payments. The customer Kofi Mensah (11) has no referrer, Asha Rao (1) referred Chloe (3) and
Elena (5), and payment 17 is the purchase of card 8 at Volt Electronics. Each number and each output in the text
comes from a run on the test Mac or from a source that the text names. The runs are listed in brief/retrofit/sql-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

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
S0 = """Ask for the rows that you want, and let PostgreSQL find them. That split is the core of the relational model: the data sits in tables, and a query names the result, not the steps.

In the relational model, a table is a relation: a collection of rows with the same named, typed columns. Each row states one fact. Row 17 of `payments` says that card 8 paid merchant 4, Volt Electronics, 189.99 on 12 March 2026 at 16:40 UTC. The amount is in cents, in the column `amount_minor`, so sums of integers stay exact.

The database `course` is a small card-payments company: `customers`, `accounts`, `cards`, `merchants` and `payments`. On the test Mac (Apple M2 Max, PostgreSQL 18.7 in Docker), it holds 13 customers, 8 merchants and 37 payments. The lab tests load the same schema and the same rows.

This query has no loop, no file name and no index name:

```postgresql
SELECT payment_id, card_id, merchant_id, amount_minor, status, created_at
FROM payments
WHERE payment_id = 17;
```

The planner, the part of PostgreSQL that decides how to run a query, chooses the path. `EXPLAIN` shows its choice. On the test Mac, the 37 payments fit in one 8 KB page, and the planner chose `Seq Scan on payments`, with a cost of 1.46. With `enable_seqscan = off`, the same query ran as `Index Scan using payments_pkey`, with a cost of 8.16. The cost is in planner units, not in milliseconds. The planner took the cheaper path, and the SQL text stayed the same.

That is the contract of SQL. You state the result, and the database can change the path when the data grows, when an index comes or goes, or after an upgrade. Your code does not change. The price is that the path is not in your code. When a query is slow, you read the path with `EXPLAIN`, as the lessons on indexes do.

Next action: run the box, and compare the two plans."""


def plan(index):
    def draw(s, x, y):
        s.card(x + 40, y, 240, 40, "WHERE payment_id = 17", "sky")
        if index:
            s.line(x + 160, y + 44, x + 160, y + 68, "ln", True)
            s.card(x + 60, y + 72, 200, 46, "payments_pkey", "acc", sub="Index Scan, cost 8.16")
            s.line(x + 160, y + 122, x + 160, y + 142, "ln", True)
            s.card(x + 60, y + 146, 200, 46, "payments", "lilac", sub="reads row 17")
        else:
            s.line(x + 160, y + 44, x + 160, y + 142, "ln", True)
            s.text(x + 172, y + 98, "reads each row", "cap mute", "start")
            s.card(x + 60, y + 146, 200, 46, "payments", "lilac", sub="Seq Scan, cost 1.46")
    return draw


L0 = ("Two versions of one query. In the default plan, the query reads the table payments from start to end, a Seq Scan "
      "with a cost of 1.46. With enable_seqscan off, the same query goes through the index payments_pkey to row 17, an "
      "Index Scan with a cost of 8.16.")
V0 = [("Default: Seq Scan", plan(False)), ("enable_seqscan = off", plan(True))]
FIG0 = figure(
    "One query, two paths: the planner picks the cheaper one",
    "The plan of the same SELECT, from `EXPLAIN`. A card is the query, an index or the table.",
    compare(L0, 196, *V0), compare(L0, 196, *V0, wide=False),
    "`EXPLAIN` on the test Mac, PostgreSQL 18.7, 37 payments in one page. The costs are planner units.")

TRY0 = psql("psql, database course", """
SELECT payment_id, card_id, merchant_id, amount_minor, status, created_at
FROM payments
WHERE payment_id = 17;

EXPLAIN SELECT payment_id, amount_minor FROM payments WHERE payment_id = 17;
SET enable_seqscan = off;
EXPLAIN SELECT payment_id, amount_minor FROM payments WHERE payment_id = 17;
RESET enable_seqscan;
""")

# ------------------------------------------------------------------ part 2
S1 = """Write `ORDER BY` in each query whose order matters, and end it with a unique column. With no `ORDER BY`, the PostgreSQL docs say that rows come back "in whatever order the system finds fastest to produce", and that order changes.

A relation in mathematics is a set: no row two times, and no first row. A SQL table is a bag. It can hold the same row two times, and so can a result. On the test Mac, `SELECT country_code FROM customers WHERE created_at < '2026-01-01'` returned 5 rows, with `US` two times. `SELECT DISTINCT` returned 4 rows in the order US, FR, IN, DE. That order is not sorted, and it is not the order of the rows in the table.

Why does the order change? PostgreSQL stores a table in pages of 8 KB, and a sequential scan reads them from the first to the last. An `UPDATE` does not change a row in place. It writes a new version of the row in free space, and the old version stays for readers that still need it. The lesson on MVCC explains why.

The box shows it. Before the update, `LIMIT 3` returned customers 1, 2 and 3. Then `UPDATE customers SET full_name = full_name WHERE customer_id = 1` ran. It changes no value. After it, the same query returned 2, 3 and 4. The system column `ctid` gives the place of a row version: customer 1 moved from `(0,1)` to `(0,14)`, the end of page 0.

A test that expects the three oldest customers from `LIMIT 3` can pass for months and then fail after one update. Ties break the same way. Payments 17, 18 and 19 have the same amount, so `ORDER BY amount_minor DESC LIMIT 5` can give any of them the last place. Add `payment_id` to the sort, and the order is fixed.

Next action: run the box, and write the three ids that you expect after the update."""


def page(after):
    def draw(s, x, y):
        s.text(x + 160, y + 14, "page 0, in scan order", "cap mute")
        ids = ["2", "3", "4", "…", "13", "1"] if after else ["1", "2", "3", "4", "…", "13"]
        for i, t in enumerate(ids):
            cx = x + 20 + i * 48
            if t == "…":
                s.text(cx + 20, y + 51, t, "lbl")
            else:
                s.card(cx, y + 26, 40, 40, t, "acc" if after and t == "1" else "lilac")
        s.line(x + 20, y + 74, x + 132, y + 74, "axis")
        s.text(x + 76, y + 94, "LIMIT 3: 2, 3, 4" if after else "LIMIT 3: 1, 2, 3", "cap")
    return draw


L1 = ("Two versions of page 0 of customers. Before the update, the scan meets customers 1, 2, 3, 4 up to 13, and LIMIT 3 "
      "returns 1, 2 and 3. After an update of customer 1, its new version is at the end of the page, so the scan meets "
      "2, 3, 4 up to 13 and then 1, and LIMIT 3 returns 2, 3 and 4.")
V1 = [("Before the UPDATE", page(False)), ("After the UPDATE of customer 1", page(True))]
FIG1 = figure(
    "One UPDATE moves customer 1 to the end of the page, and LIMIT 3 skips it",
    "The row versions of `customers` in the order of a sequential scan. A card is one row version.",
    compare(L1, 104, *V1), compare(L1, 104, *V1, wide=False),
    "Read from `ctid` on the test Mac: customer 1 was at `(0,1)` and its new version at `(0,14)`. The box rolls back.")

TRY1 = psql("psql, database course", """
SELECT customer_id, full_name FROM customers LIMIT 3;
BEGIN;
UPDATE customers SET full_name = full_name WHERE customer_id = 1;
SELECT customer_id, full_name FROM customers LIMIT 3;
SELECT ctid, customer_id FROM customers ORDER BY ctid;
SELECT customer_id, full_name FROM customers ORDER BY customer_id LIMIT 3;
ROLLBACK;
""")

# ------------------------------------------------------------------ part 3
S2 = """Give each table a primary key, protect each other unique fact with `UNIQUE`, and point to other tables with foreign keys. Then the database decides when two rows are the same fact, and your code does not have to.

Payments 17 and 18 have the same card, merchant and amount, 2 minutes and 10 seconds apart. Is that one purchase or two? The data alone cannot say. A key is a rule for all future rows, not a pattern in the rows of today.

- A candidate key is a set of columns that never repeats, with no column to spare. `payment_id` is one. `(payment_id, status)` also never repeats, but `status` adds nothing.
- The primary key is the candidate key that you choose as the main name of a row. The docs say that PostgreSQL then marks its columns `NOT NULL` and builds a unique B-tree index: here `payments_pkey`.
- A surrogate key has no meaning outside the database. `payment_id` is an identity column: PostgreSQL takes the next number from a sequence.
- A foreign key says that a value must exist as a key of another table. `payments.card_id REFERENCES cards` stops a payment for card 99.

A surrogate key alone does not stop a retry. A card reader sends a payment, the reply is lost, and the reader sends the payment again. The server inserts a second row with a new `payment_id`, and the card pays two times. That is the customer at the coffee counter who orders again, from the lesson on faults.

The fix is a second candidate key that the client makes. `payment_uid` is a UUID that the reader makes one time and sends with each attempt: an idempotency key. Its `UNIQUE` constraint rejects the second insert. On the test Mac, the retry failed with `duplicate key value violates unique constraint "payments_payment_uid_key"`. The insert for card 99 failed with `violates foreign key constraint "payments_card_id_fkey"`. Neither insert wrote a row.

The default of `payment_uid` is `uuidv7()`. The PostgreSQL 18 docs call it a time-ordered UUID: its first bits are the time in milliseconds.

Next action: run the box, and read the name of the constraint in each error."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: the card reader sends a payment with its uid to the payment service, which inserts "
        "row 17 into payments. The reply to the reader is lost. The reader sends the same payment with the same uid again. "
        "The service inserts again, and payments rejects it: duplicate key in payments_payment_uid_key.",
        [(("Card reader", "Reader"), "peach"), (("Payment service", "Service"), "sky"), ("payments", "lilac")],
        [("call", 0, 1, ("pay, uid …0011", "pay, …0011")), ("call", 1, 2, "INSERT"), ("reply", 2, 1, ("row 17 stored", "row 17")),
         ("note", 1, ("the reply to the reader is lost", "reply lost"), "stone"),
         ("call", 0, 1, ("retry, same uid …0011", "retry, …0011")), ("call", 1, 2, "INSERT"),
         ("reply*", 2, 1, ("duplicate key: payments_payment_uid_key", "duplicate key"))], wide=wide)


FIG2 = figure(
    "The retry carries the same uid, so the UNIQUE key stops the second payment",
    "The messages of one payment and its retry, from the top to the bottom.",
    fig2(True), fig2(False),
    "The error is the output of the box on the test Mac. With only `payment_id`, the retry gets a new id and is stored.")

TRY2 = psql("psql, database course", """
SELECT payment_id, card_id, merchant_id, amount_minor, created_at
FROM payments WHERE card_id = 8 AND merchant_id = 4 ORDER BY payment_id;

INSERT INTO payments (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019ce2eb-5700-7011-8000-000000000011', 8, 4, 18999, 'succeeded', now());

INSERT INTO payments (card_id, merchant_id, amount_minor, status, created_at)
VALUES (99, 4, 18999, 'succeeded', now());

\\d payments
""")

# ------------------------------------------------------------------ part 4 (the video "null-logic" sits here)
S3 = """Read NULL as "unknown", and write `IS DISTINCT FROM` when NULL must count as a value. A plain `<>` drops each NULL row, with no error.

Customer 11, Kofi Mensah, joined with no invitation, so his `referred_by` is NULL. A 0 fails the foreign key, because no customer 0 exists. A magic -1 makes each query remember what -1 means.

SQL compares a NULL with three-valued logic: true, false or unknown. The docs say that an ordinary comparison with NULL gives NULL, and NULL here means unknown. On the test Mac, with `\\pset null '∅'`, this query showed the rules:

```postgresql
SELECT NULL = NULL AS "null = null", NULL <> 1 AS "null <> 1", NULL IS NULL AS "is null",
       NULL IS DISTINCT FROM 1 AS "distinct from 1", true OR NULL AS "true or null",
       false AND NULL AS "false and null", NOT NULL::boolean AS "not null";
 null = null | null <> 1 | is null | distinct from 1 | true or null | false and null | not null
-------------+-----------+---------+-----------------+--------------+----------------+----------
 ∅           | ∅         | t       | t               | t            | f              | ∅
```

`IS NULL` and `IS DISTINCT FROM` always answer true or false. With `OR` and `AND`, a known side can decide alone. `NOT` of unknown stays unknown.

Now the rule that bites: WHERE keeps a row only when its condition is true. For `referred_by <> 1`, the 13 customers split in three groups: 6 true, 2 false (Asha referred Chloe and Elena), and 5 unknown. So the query returned 6 rows. You wanted the customers that Asha did not refer, and that is 11. `referred_by IS DISTINCT FROM 1` returned 11.

Kotlin and Java engineers fall into this trap, because there `null == null` is true. SQL writes that equality as `IS NOT DISTINCT FROM`. If a column must never be empty, declare it `NOT NULL`, and the question goes away.

Aggregates skip NULL. `count(*)` counts rows: 13. `count(referred_by)` counts values: 8. Merchant 6 has no payments, and its `sum(amount_minor)` printed ∅ while `count(*)` printed 0. `coalesce(sum(amount_minor), 0)` printed 0.

Next action: before you run the box, write t, f or ∅ for each of its five columns."""

FIG3 = figure(
    "WHERE referred_by <> 1 keeps 6 rows, and the 5 NULL rows fall out with no error",
    "The 13 customers by the value of `referred_by <> 1`. WHERE keeps only the true rows.",
    bars([("true: kept", 6, "6 rows", "mint"), ("false: dropped", 2, "2 rows", "stone"),
          ("unknown: dropped", 5, "5 rows", "stone")], 13,
         "Bars: 6 customers give true and stay, 2 give false and drop, 5 have NULL, give unknown and drop. Of 13 customers, "
         "the query returns 6.", 2, ref=(13, "13 customers")),
    bars([("true: kept", 6, "6", "mint"), ("false: dropped", 2, "2", "stone"),
          ("unknown: dropped", 5, "5", "stone")], 13,
         "Bars: 6 true and kept, 2 false and dropped, 5 unknown and dropped, of 13 customers.", 2, wide=False,
         ref=(13, "13 customers")),
    "Counted on the test Mac. `IS DISTINCT FROM 1` makes the 5 unknown rows true, and the query returns 11.")

TRY3 = psql("psql, database course", """
\\pset null '∅'
SELECT 2 > NULL                       AS a,
       NULL OR false                  AS b,
       NOT (NULL = 1)                 AS c,
       NULL IS NOT DISTINCT FROM NULL AS d,
       (NULL = 1) IS NULL             AS e;

SELECT count(*) FROM customers WHERE referred_by <> 1;
SELECT count(*) FROM customers WHERE referred_by IS DISTINCT FROM 1;
SELECT sum(amount_minor), count(*) FROM payments WHERE merchant_id = 6;
""")

# ------------------------------------------------------------------ part 5
S4 = """Read a SELECT in its logical order: FROM, WHERE, GROUP BY, HAVING, the select list, DISTINCT, ORDER BY, LIMIT. A name that the select list makes does not exist yet in WHERE.

On the test Mac, this query failed:

```postgresql
SELECT payment_id, round(amount_minor / 100.0, 2) AS amount
FROM payments
WHERE amount > 500;
ERROR:  column "amount" does not exist
```

`AS amount` names a column in the select list, and WHERE runs before it. ORDER BY runs after the select list, so `ORDER BY amount DESC` works. The docs give the same rule: an output name works in ORDER BY and GROUP BY, not in WHERE or HAVING. In WHERE, write the expression or the column: `WHERE amount_minor > 50000` returned 7 payments, the largest first, payment 3 with 1299.00.

The planner can do the real work in another order, for example through an index. It promises only the result of the logical order.

Two bugs live in WHERE and ORDER BY:

1. Time ranges. `created_at` is a `timestamptz`: one instant, stored in UTC. `BETWEEN a AND b` includes both ends. On the test Mac, `BETWEEN '2026-03-31' AND '2026-04-01'` returned payment 22, at 23:59:59.5 on 31 March, and payment 23, at 00:00 on 1 April. Payment 23 belongs to April. The half-open range `created_at >= '2026-03-31' AND created_at < '2026-04-01'` returned payment 22 only.
2. Ties. Payments 17, 18 and 19 have 18999 each. Sort by `amount_minor DESC, payment_id`, and the order is fixed. To keep each tied row, `FETCH FIRST 2 ROWS WITH TIES` returned 4 rows: 15, then 17, 18 and 19.

A date with no time is midnight in the session time zone. The course container uses `Etc/UTC`. On a server with another `TimeZone`, the same text names another instant, so write the zone in application SQL: `'2026-04-01 00:00+00'`.

`CASE` also lives in the select list. The first true branch wins. With no `ELSE`, the other rows get NULL: payment 14 got ∅ from `CASE WHEN amount_minor >= 50000 THEN 'large' END`.

Next action: run the box, and say which of payments 22 and 23 each query returns."""


def fig4(wide):
    return flow("Flow in five stages of one query: FROM gives the rows of payments, WHERE keeps the true rows, the select "
                "list computes the columns and names amount, ORDER BY can sort by amount, and LIMIT cuts the result.",
                [("FROM", "the rows", "lilac"), ("WHERE", "keeps true", "stone"),
                 ("SELECT", ("names amount", "computes and names amount"), "acc"),
                 ("ORDER BY", ("sorts", "can sort by amount"), "stone"), ("LIMIT", ("cuts", "cuts the result"), "stone")],
                wide=wide)


FIG4 = figure(
    "WHERE runs before SELECT names amount, so only ORDER BY can use the name",
    "The logical order of the clauses of one query, from left to right.",
    fig4(True), fig4(False),
    "From the PostgreSQL 18 docs of SELECT. GROUP BY, HAVING and DISTINCT sit between these stages when a query has them.")

TRY4 = psql("psql, database course", """
SELECT payment_id, created_at, amount_minor
FROM payments
WHERE created_at BETWEEN '2026-03-31' AND '2026-04-01'
ORDER BY created_at;

SELECT payment_id, created_at, amount_minor
FROM payments
WHERE created_at >= '2026-03-31' AND created_at < '2026-04-01'
ORDER BY created_at;

SELECT payment_id, amount_minor FROM payments
WHERE merchant_id = 4 AND created_at >= '2026-03-01' AND created_at < '2026-04-01'
ORDER BY amount_minor DESC
FETCH FIRST 2 ROWS WITH TIES;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-01",
 "format": 2,
 "title": "The relational model, keys and NULL",
 "minutes": 60,
 "goal": "By the end, you can choose the keys of a table and predict what NULL does to a filter and a count. You can also write a one-table query with a correct time range and order.",
 "before": [
  {"id": "found-01", "idea": "The system of record holds the facts, and other data is derived from it."},
  {"id": "found-03", "idea": "A client that gets no reply sends the request again, so the server can get one request two times."}
 ],
 "warmup": {
  "q": "The table `customers` has 13 rows. Asha (customer 1) referred 2 customers, other customers referred 6, and 5 have NULL in `referred_by`. How many rows does `SELECT * FROM customers WHERE referred_by <> 1` return?",
  "options": ["11", "6", "13", "None: the query fails on the NULL values"],
  "answer": 1,
  "why": "On the test Mac, it returned 6. For the 5 NULL rows, `NULL <> 1` is unknown, and WHERE keeps only rows where the condition is true. No error and no warning came. `referred_by IS DISTINCT FROM 1` returns the 11 that the English question means."
 },
 "sections": [
  {"h": "A table holds facts, and a query says what, not how", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"}],
   "try": {"title": "Read the plan of one query", "minutes": 3,
    "steps": [f"From the `labs` folder, start PostgreSQL 18: `{UP}`.",
              f"Open psql on the database `course`: `{PSQL}`.",
              "Run the box, one statement at a time.",
              "Compare the first line of the two plans."],
    "code": TRY0,
    "expect": "The SELECT returns one row: card 8, merchant 4, 18999, `succeeded`, `2026-03-12 16:40:00+00`. The two plans:\n\n```text\n Seq Scan on payments  (cost=0.00..1.46 rows=1 width=16)\n   Filter: (payment_id = 17)\n\n Index Scan using payments_pkey on payments  (cost=0.14..8.16 rows=1 width=16)\n   Index Cond: (payment_id = 17)\n```\n\nThe costs are from the test Mac. On a table of one page, a read of the full page is cheaper than a walk through the index."}},
  {"h": "A table is a bag of rows, and it has no order", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: SELECT (the ORDER BY clause)", "url": PG + "sql-select.html", "kind": "docs"}],
   "try": {"title": "Watch a row move", "minutes": 4,
    "steps": ["Run the first `SELECT`, and write the three ids.",
              "Write the three ids that you expect after an update that changes no value.",
              "Run the rest, one statement at a time. `ROLLBACK` undoes the update."],
    "code": TRY1,
    "expect": "Before the update: 1, 2 and 3. After it, the same query returns 2, 3 and 4:\n\n```text\n customer_id |  full_name\n-------------+--------------\n           2 | Ben Carter\n           3 | Chloe Martin\n           4 | Daniel Kim\n```\n\nThe `ctid` query lists `(0,2)` to `(0,13)` for customers 2 to 13, and `(0,14)` for customer 1. The query with `ORDER BY customer_id` returns 1, 2 and 3."}},
  {"h": "Keys decide when two rows are the same fact", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Constraints", "url": PG + "ddl-constraints.html", "kind": "docs"},
            {"title": "PostgreSQL 18: UUID functions", "url": PG + "functions-uuid.html", "kind": "docs"}],
   "try": {"title": "Break the keys on purpose", "minutes": 3,
    "steps": ["Run the first SELECT: payments 17 and 18 look the same.",
              "Payment 17 has the uid of the first INSERT. Write what you expect from a retry with that uid.",
              "Run the two inserts and `\\d payments`. Find each constraint of the errors in the list."],
    "code": TRY2,
    "expect": "The two inserts fail, and neither writes a row:\n\n```text\nERROR:  duplicate key value violates unique constraint \"payments_payment_uid_key\"\nDETAIL:  Key (payment_uid)=(019ce2eb-5700-7011-8000-000000000011) already exists.\nERROR:  insert or update on table \"payments\" violates foreign key constraint \"payments_card_id_fkey\"\nDETAIL:  Key (card_id)=(99) is not present in table \"cards\".\n```\n\n`\\d payments` lists `payments_pkey` (PRIMARY KEY), `payments_payment_uid_key` (UNIQUE) and the two foreign keys. The second insert gave no uid, so `uuidv7()` made a new one, and the card failed the check."}},
  {"h": "NULL means unknown, and WHERE keeps only true", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Comparison functions and operators", "url": PG + "functions-comparison.html", "kind": "docs"}],
   "try": {"title": "Predict five answers, then count", "minutes": 5,
    "steps": ["Write t, f or ∅ for each of the five columns of the first query.",
              "Run it, and compare it with your guesses.",
              "Run the two counts. The difference is the number of NULL rows.",
              "Run the last query. Merchant 6 has no payments."],
    "code": TRY3,
    "expect": "```text\n a | b | c | d | e\n---+---+---+---+---\n ∅ | ∅ | ∅ | t | t\n```\n\n`b` is unknown, because `false` cannot decide an OR. `d` is true: two NULLs are not distinct. `e` is true, because the comparison itself gave NULL. The counts are 6 and 11. The last query prints ∅ for the sum and 0 for the count."}},
  {"h": "A SELECT runs in a different order than you write it", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: SELECT", "url": PG + "sql-select.html", "kind": "docs"}],
   "try": {"title": "Lose a payment with BETWEEN", "minutes": 4,
    "steps": ["Payment 22 is at 23:59:59.5 on 31 March, and payment 23 at 00:00 on 1 April. Write what each range returns.",
              "Run the first two queries, and compare.",
              "Run the third query, and count the rows: you asked for 2.",
              "Leave psql with `\\q`. Stop the database with `docker compose -f env/postgres.yml down`."],
    "code": TRY4,
    "expect": "BETWEEN returns the two payments:\n\n```text\n payment_id |        created_at        | amount_minor\n------------+--------------------------+--------------\n         22 | 2026-03-31 23:59:59.5+00 |        52000\n         23 | 2026-04-01 00:00:00+00   |        99000\n```\n\nThe half-open range returns payment 22 only. The last query returns 4 rows: 15 (89900), then 17, 18 and 19, which tie at 18999."}}
 ],
 "analogy": "Picture NULL as a sealed envelope, as the video of this part does. On some sign-up forms, the field \"Invited by\" is a sealed envelope: a name can be inside, but nobody can read it.\n\nYou ask a clerk for the forms that Asha did not invite. A form that says Ben goes on the yes pile, and a form that says Asha goes on the no pile. For a sealed envelope the clerk cannot say yes or no, so the form goes on neither pile. WHERE takes only the yes pile.\n\nThe picture breaks at GROUP BY: SQL puts all the envelopes in one group, as if they held the same name. On the test Mac, `GROUP BY referred_by` gave one group of 5 for NULL.",
 "in_your_world": "You meet keys in each payment API. An `Idempotency-Key` header is safe only with a `UNIQUE` constraint behind it. Two copies of a retry can reach two servers at the same time. In a Kotlin repository, a method that reads the \"first three\" rows with no sort is the `LIMIT 3` bug of this lesson. A filter such as `status <> 'failed'` on a nullable column silently drops the NULL rows, so read the column definition before you trust a count.",
 "mistake": "The usual mistake is `WHERE col <> value` on a column that can be NULL. The query runs, returns rows, and loses each NULL row with no error, so a report is too low. The fix is `col IS DISTINCT FROM value`, or `NOT NULL` on the column when an empty value has no meaning. Check with `count(*) - count(col)`: that is the number of rows at risk.",
 "worked": {
  "title": "Run WHERE referred_by <> 1 by hand on six customers",
  "steps": [
   {"say": "Write the value of `referred_by` for customers 1 to 6, from the course data.", "lang": "text",
    "code": "customer  referred_by\n1         NULL\n2         NULL\n3         1\n4         2\n5         1\n6         3"},
   {"say": "Compute `referred_by <> 1` for each row. A comparison with NULL is unknown. WHERE keeps only true.", "lang": "text",
    "code": "1   NULL <> 1  unknown  dropped\n2   NULL <> 1  unknown  dropped\n3   1 <> 1     false    dropped\n4   2 <> 1     true     kept\n5   1 <> 1     false    dropped\n6   3 <> 1     true     kept"},
   {"say": "Compute `referred_by IS DISTINCT FROM 1`. NULL counts as a value, so customers 1 and 2 come back. The test Mac printed the same t, f and ∅ for the first test.", "lang": "text",
    "code": "1   NULL IS DISTINCT FROM 1  true   kept\n2   NULL IS DISTINCT FROM 1  true   kept\n3   1 IS DISTINCT FROM 1     false  dropped\n4   true  kept    5   false  dropped    6   true  kept\nkept: 4 of 6, in place of 2 of 6"}
  ]
 },
 "lab": {
  "title": "Three one-table queries, checked against the course data",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l01/not_referred_by_asha.sql",
            f"{lab}/main/resources/sfz/sql/l01/customer_counts.sql",
            f"{lab}/main/resources/sfz/sql/l01/march_top_payments.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts PostgreSQL 18 with the course data. On the test Mac, all 6 tests failed.",
   "Fix the WHERE clause of `not_referred_by_asha.sql`, so that the customers with no referrer stay in the result.",
   "In `customer_counts.sql`, give each of the four columns the right kind of count. Keep one SELECT with no WHERE.",
   "Write `march_top_payments.sql`: the five largest succeeded payments of March 2026, ties by `payment_id`, with a `band` from a CASE.",
   "Run the tests until all 6 pass. Each exercise has a second test that adds rows first, so an answer typed by hand fails."
  ],
  "hints": [
   "In psql, `\\pset null '∅'` and `SELECT customer_id, referred_by FROM customers ORDER BY 1;` show the NULL rows.",
   "`count(DISTINCT col)` skips NULL, as `count(col)` does. `count(*) - count(col)` is the number of NULLs.",
   "Three payments are on the edges of March: 13 (00:00 on 1 March), 22 (23:59:59.5 on 31 March) and 23 (00:00 on 1 April)."
  ],
  "done_when": "All 6 tests in `KeysAndNullTest` pass."
 },
 "drill": {
  "title": "Customers not referred by Ben",
  "minutes": 3,
  "prompt": "Close the lab. Ben Carter is customer 2. Write one query that lists the id of each customer that Ben did not refer, the customers with no referrer included, in id order. On the test Mac, the answer has 12 rows: each id but 4. Then compare your query with the answer.",
  "answer": {"lang": "sql", "title": "not_referred_by_ben.sql",
             "src": "SELECT customer_id\nFROM customers\nWHERE referred_by IS DISTINCT FROM 2\nORDER BY customer_id;\n"}
 },
 "recap": [
  "A query names the rows that you want, and the planner chooses the path, as `EXPLAIN` shows.",
  "A table is a bag with no order, so each query whose order matters needs `ORDER BY` with a unique column at the end.",
  "A primary key, a `UNIQUE` idempotency key and foreign keys let the database reject a retry and a row that points nowhere.",
  "A comparison with NULL is unknown, WHERE keeps only true, and `IS DISTINCT FROM` treats NULL as a value.",
  "WHERE runs before the select list, so filter on columns, and write time ranges half-open."
 ],
 "quiz": [
  {"q": "A test reads `SELECT * FROM customers LIMIT 3` and expects customers 1, 2 and 3. It passed for months. After a data fix that updated customer 1, it fails. What is the fix?",
   "options": ["Run VACUUM FULL before the test", "Add ORDER BY customer_id to the query",
               "Add an index on customer_id", "Insert the rows again in id order"],
   "answer": 1,
   "why": "With no ORDER BY, PostgreSQL returns rows in the order that is fastest for it. The update wrote a new version of customer 1 at the end of the page, so the scan met it last. Only ORDER BY makes the order part of the result."},
  {"q": "A card reader gets no reply and sends the same payment again. The table `payments` has only the identity key `payment_id`. What occurs?",
   "options": ["PostgreSQL rejects the copy, because the rows are equal", "The second insert waits for the first one",
               "PostgreSQL stores a second row, and the card pays two times", "The foreign key on card_id rejects the copy"],
   "answer": 2,
   "why": "The identity column gives the copy a new number, so no constraint sees a duplicate. A uid that the reader makes one time, with a UNIQUE constraint, stops the second row. On the test Mac, the retry failed on `payments_payment_uid_key`.",
   "from": "found-03"},
  {"q": "A report counts merchants with `SELECT count(*) FROM merchants_report WHERE region <> 'EU'`. 40 rows have NULL in `region`. What does the report miss?",
   "options": ["Nothing: NULL is not equal to 'EU', so the 40 rows count", "The 40 NULL rows, because `NULL <> 'EU'` is unknown",
               "The query fails, because `<>` does not take NULL", "Only the rows where `region` is an empty string"],
   "answer": 1,
   "why": "An ordinary comparison with NULL gives NULL, which means unknown, and WHERE keeps only true. Write `region IS DISTINCT FROM 'EU'` to count them."},
  {"q": "A query has `round(amount_minor / 100.0, 2) AS amount` in its select list. Which clause can use the name `amount`?",
   "options": ["ORDER BY amount DESC", "WHERE amount > 500", "HAVING amount > 500", "None: an alias is only a label"],
   "answer": 0,
   "why": "ORDER BY runs after the select list, so the name exists there. WHERE and HAVING run before it, and the docs say that there you write the expression. On the test Mac, `WHERE amount > 500` failed with `column \"amount\" does not exist`."},
  {"q": "A job sums the payments of March with `created_at BETWEEN '2026-03-01' AND '2026-04-01'`. What is wrong?",
   "options": ["BETWEEN skips the first instant of March", "Nothing: BETWEEN stops before its second value",
               "It counts a payment at exactly 00:00 on 1 April", "BETWEEN does not work on timestamptz"],
   "answer": 2,
   "why": "BETWEEN includes both ends. On the test Mac, payment 23 at 00:00 on 1 April came back. A half-open range, `>= '2026-03-01' AND < '2026-04-01'`, keeps each month apart."}
 ],
 "terms": [
  {"term": "Relation", "plain": "A table: rows with the same named, typed columns, where each row states one fact."},
  {"term": "Planner", "plain": "The part of PostgreSQL that chooses how to run a query; `EXPLAIN` shows its plan."},
  {"term": "Candidate key", "plain": "A set of columns that never repeats, with no column to spare."},
  {"term": "Primary key", "plain": "The candidate key that names a row; it is NOT NULL and has a unique index."},
  {"term": "Foreign key", "plain": "A column whose value must exist as a key of another table."},
  {"term": "Idempotency key", "plain": "An id that the client makes one time and sends with each attempt, so a retry does not act two times."},
  {"term": "NULL", "plain": "The marker for no value; a comparison with it gives unknown."},
  {"term": "Half-open range", "plain": "A range that includes its start and excludes its end: `>= a AND < b`."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"`WHERE referred_by <> 1` gives every customer that Asha did not refer.\" Explain why the query returns 6 of 13, and give two fixes.",
  "answer": "Five customers have NULL in `referred_by`. For them, `NULL <> 1` is unknown, not true, and WHERE keeps only true rows, so they drop out with no error. Two customers have 1, and they drop out correctly. To keep the NULL rows, write `referred_by IS DISTINCT FROM 1`, or `referred_by <> 1 OR referred_by IS NULL`. Both return 11."
 },
 "deeper": {
  "minutes": 8,
  "body": "NULL in a UNIQUE constraint. The PostgreSQL 18 docs say that two NULLs are not equal in a unique check, so a UNIQUE column can hold many NULLs. Add `NULLS NOT DISTINCT` to allow one NULL only. The docs also say that other databases behave differently here, so test it when you port a schema.\n\nThe rules of `IS DISTINCT FROM` are in the docs of the comparison operators. For two NULLs it gives false, and for one NULL it gives true.\n\nThe docs of `uuidv7()` give the layout: a UNIX time in milliseconds, a part below the millisecond, and random bits."
 },
 "sources": [
  {"title": "PostgreSQL 18: SELECT", "url": PG + "sql-select.html"},
  {"title": "PostgreSQL 18: Constraints", "url": PG + "ddl-constraints.html"},
  {"title": "PostgreSQL 18: Comparison functions and operators", "url": PG + "functions-comparison.html"},
  {"title": "PostgreSQL 18: UUID functions", "url": PG + "functions-uuid.html"},
  {"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/sql01_stage.py), added by another agent
from sql01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
