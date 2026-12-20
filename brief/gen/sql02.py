"""Lesson sql-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql02.py

The running example: the partner bank's flat file `payments_export` (10 rows) in the course database `course`
(labs/env/postgres.yml, PostgreSQL 18.7), the balance copy `accounts.balance_minor`, and the fee periods of
`merchant_fee_schedules`. The timings come from the large data set (`/seed/load-big.sql`, schema `big`). Each number and
each output comes from a run on the test Mac; the runs are listed in brief/retrofit/sql-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def sql(path):
    """An SQL file of the lab, read from disk, with its comment lines left out."""
    lines = read(path).splitlines()
    body = "\n".join(l for l in lines if not l.lstrip().startswith("--")).strip() + "\n"
    return {"lang": "sql", "title": path.rsplit("/", 1)[1], "src": body, "file": path}


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"

# ------------------------------------------------------------------ part 1 (the video "normalization" sits here)
S0 = """Store each fact one time, and point to it from each row that needs it. A fact that sits on many rows drifts, and then the table says two things at once.

A partner bank sends a file of payments each night. The fast way to load it is to keep it as it comes. That is the table `payments_export`: one row for each payment, with each detail on each row. On the test Mac it has 10 rows and 10 columns:

```postgresql
SELECT payment_id, customer_name, merchant_name, mcc, mcc_description
FROM payments_export ORDER BY payment_id;
```

The `mcc` is the merchant category code, four digits that tell what kind of shop it is. Volt Electronics is category 5732, and the file says so on 4 of its 10 rows. The output already disagrees two times.

Payment 17 spells the name `Farid Hadad`, and payment 18 spells it `Farid Haddad`. Payment 18 also calls 5732 `Electronic stores`, where the other three rows say `Electronics stores`. Which is true? The table cannot tell you, because nothing keeps the copies equal.

Repetition does three kinds of damage:

1. Update anomaly: one change must reach each copy, and one missed row makes the table contradict itself. That is payment 18.
2. Insert anomaly: you cannot record a fact alone. Category 5814 means fast food, but the file has no place for it until a fast food payment comes.
3. Delete anomaly: one delete removes a second fact. Payment 21 is the only Quick Bite row. Delete it as fraud, and the file forgets that Quick Bite is a restaurant.

The fix is a table for each kind of thing, with a key. Each row that needs the fact holds a reference to that key. The course schema has `mcc_codes`: 7 categories, one row each, 5814 included. Deciding which facts get a table of their own is normalization.

Next action: run the box, and find the two disagreements with a query."""


def drift(split):
    def draw(s, x, y):
        if not split:
            rows = [("15", "Electronics stores", "lilac"), ("17", "Electronics stores", "lilac"),
                    ("18", "Electronic stores", "acc"), ("19", "Electronics stores", "lilac")]
            for i, (pid, d, hue) in enumerate(rows):
                s.card(x + 20, y + i * 40, 280, 32, f"{pid}  5732  {d}", hue)
        else:
            for i, pid in enumerate(["15", "17", "18", "19"]):
                s.card(x + 10, y + i * 40, 110, 32, f"{pid}  5732", "lilac")
                s.line(x + 124, y + i * 40 + 16, x + 168, y + 76, "ln-b")
            s.card(x + 172, y + 54, 140, 46, "mcc_codes", "lilac", sub="5732 Electronics")
    return draw


L0 = ("Two versions of the four Volt Electronics payments. In the flat file, each row carries the category 5732 and its "
      "description, and payment 18 says Electronic stores. In the split version, each payment holds only 5732, which "
      "points to one row of mcc_codes with one description.")
V0 = [("Flat file: 4 copies", drift(False)), ("Split: 1 copy", drift(True))]
FIG0 = figure(
    "Four copies of one fact, and one of them already disagrees",
    "The rows of the four Volt Electronics payments: payment id, category, description.",
    compare(L0, 156, *V0), compare(L0, 156, *V0, wide=False),
    "Rows of `payments_export` on the test Mac. The right panel is the course schema: `payments` points to `mcc_codes`.")

TRY0 = psql("psql, database course", """
SELECT customer_email, count(DISTINCT customer_name) AS names,
       min(customer_name), max(customer_name)
FROM payments_export
GROUP BY customer_email
HAVING count(DISTINCT customer_name) > 1;

SELECT merchant_name, count(DISTINCT mcc) AS codes
FROM payments_export
GROUP BY merchant_name
HAVING count(DISTINCT mcc) > 1;
""")

# ------------------------------------------------------------------ part 2
S1 = """Write down each rule of the form "X decides Y", and give each X that is not a key a table of its own. That rule is a functional dependency, written `X → Y`: two rows that agree on X also agree on Y.

You find a dependency from the meaning of the columns, not from the rows. "One email has one name" is a promise about all future rows. Then you test it on the data. Group by X, and look for a group with two values of Y. The box of the part before did that: `customer_email → customer_name` failed for `farid.haddad@example.com`, with 2 names.

The key of the file is `payment_id`. It decides each other column, because it names one payment. The trouble comes from three dependencies whose left side is not a key:

- `customer_email → customer_name`, a fact about a person
- `merchant_name → mcc`, a fact about a shop
- `mcc → mcc_description`, a fact about a category

Each one is stored again on each payment row. `payment_id → merchant_name → mcc → mcc_description` is a chain, and its far end repeats for each payment of each shop in the category.

The cut is mechanical. Move the columns of each such dependency into a new table, and make its left side the primary key. The payment row keeps a column that points there. Three cuts give customers, merchants and categories: the course schema, with numeric keys in place of names.

The normal forms name how far a table went:

1. First normal form: one value in each column, no `card1, card2` columns.
2. Second: no column depends on part of a key of several columns.
3. Third: no column depends on another column outside the key. The file fails here, through the chain.
4. Boyce-Codd: the left side of each dependency is a candidate key.

Aim for Boyce-Codd by default. The price is a join each time you read the facts together, and that is the subject of the lesson on joins.

Next action: run the box, and watch a primary key refuse the second spelling."""


def anatomy(wide):
    lab_ = ("The columns of one row of payments_export and their dependencies. payment_id decides merchant_name, "
            "customer_email, amount_minor and created_at. merchant_name decides mcc, mcc decides mcc_description, and "
            "customer_email decides customer_name.")
    if wide:
        s = Svg(700, 214, lab_)
        s.card(10, 88, 120, 38, "payment_id", "sky")
        s.card(190, 20, 150, 38, "merchant_name", "lilac")
        s.card(380, 20, 80, 38, "mcc", "lilac")
        s.card(500, 20, 170, 38, "mcc_description", "acc")
        s.card(190, 88, 150, 38, "customer_email", "lilac")
        s.card(400, 88, 150, 38, "customer_name", "lilac")
        s.card(190, 156, 230, 38, "amount_minor, created_at", "stone")
        s.line(134, 98, 186, 50, "ln", True)
        s.line(134, 107, 186, 107, "ln", True)
        s.line(134, 116, 186, 164, "ln", True)
        s.line(344, 39, 376, 39, "ln", True)
        s.line(464, 39, 496, 39, "ln", True)
        s.line(344, 107, 396, 107, "ln", True)
        return s.svg()
    s = Svg(340, 276, lab_)
    s.card(10, 6, 140, 40, "payment_id", "sky")
    s.line(154, 26, 186, 26, "ln", True)
    s.card(190, 4, 140, 44, "amount_minor", "stone", sub="created_at")
    s.line(80, 50, 80, 72, "ln", True)
    s.line(130, 50, 220, 72, "ln", True)
    s.card(5, 76, 160, 38, "merchant_name", "lilac")
    s.card(175, 76, 160, 38, "customer_email", "lilac")
    s.line(85, 118, 85, 140, "ln", True)
    s.line(255, 118, 255, 140, "ln", True)
    s.card(25, 144, 120, 38, "mcc", "lilac")
    s.card(175, 144, 160, 38, "customer_name", "lilac")
    s.line(85, 186, 85, 208, "ln", True)
    s.card(5, 212, 160, 38, "mcc_description", "acc")
    return s.svg()


FIG1 = figure(
    "The category description hangs at the end of a chain that starts at the payment",
    "The columns of one row of `payments_export`. An arrow X to Y means: X decides Y.",
    anatomy(True), anatomy(False),
    "Dependencies from the meaning of the columns. The box of part 1 tests the email one on the data.")

TRY1 = psql("psql, database course", """
SELECT DISTINCT mcc, mcc_description FROM payments_export ORDER BY mcc;

BEGIN;
CREATE TABLE export_mcc (mcc text PRIMARY KEY, description text NOT NULL);
INSERT INTO export_mcc SELECT DISTINCT mcc, mcc_description FROM payments_export;
ROLLBACK;
""")

# ------------------------------------------------------------------ part 3
S2 = """Keep a copy of a derived value only for a read that you measured, and write the copy in the same transaction as the source. Normalization says to store a fact one time and compute the rest. A balance is the sum of the ledger rows of its account, so in theory you add them up on each card tap.

How much does that sum cost? The large data set of the course (`/seed/load-big.sql`, 45 s to load on the test Mac) has 3,398,021 ledger rows. Account 42 has 46 of them. The company clearing account, which each deposit passes through, has 750,000. Times from `EXPLAIN ANALYZE`, three runs each:

| Read | Time on the test Mac |
|---|---|
| Sum of 46 rows, no index on `account_id` | 43.2 to 45.2 ms |
| Sum of 46 rows, with an index | 0.037 to 0.329 ms |
| Sum of 750,000 rows, with an index | 28.2 to 42.1 ms |
| Stored balance, by primary key | 0.011 to 0.127 ms |

The times change with the load of the computer. The order does not. An index fixes the small account. It cannot fix the clearing account, because the sum still reads 750,000 rows. One stored number is three orders of magnitude cheaper.

So the course schema keeps one copy on purpose: `accounts.balance_minor`. Storing a value that you can compute is denormalization. It moves the cost from the read to each write. It also brings back the update anomaly of part 1: each ledger row now needs two writes that must agree.

Three ways to keep them in step, best first:

1. Write the ledger row and the balance in one transaction.
2. Let a trigger in the database update the balance.
3. Update the balance from the app after the ledger commit. A crash between the two steps leaves them apart.

Next action: load the large data set, and time the two sums yourself."""

FIG2 = figure(
    "A stored balance answers about 1,800 times faster than the sum it copies",
    "The median of three runs of each read, in milliseconds, on the large data set.",
    bars([("sum, 46 rows, no index", 44.2, "44.2 ms", "stone"), ("sum, 750,000 rows", 28.4, "28.4 ms", "stone"),
          ("sum, 46 rows, index", 0.048, "0.048 ms", "stone"), ("stored balance", 0.016, "0.016 ms", "butter")], 46,
         "Bars: the sum of 46 rows with no index takes 44.2 ms, the sum of 750,000 rows with an index 28.4 ms, the sum "
         "of 46 rows with an index 0.048 ms, and the stored balance 0.016 ms.", 1),
    bars([("sum, 46 rows, no index", 44.2, "44.2", "stone"), ("sum, 750,000 rows", 28.4, "28.4", "stone"),
          ("sum, 46 rows, index", 0.048, "0.048", "stone"), ("stored balance", 0.016, "0.016", "butter")], 46,
         "Bars in milliseconds: 44.2, 28.4, 0.048 and 0.016.", 1, wide=False),
    "`EXPLAIN ANALYZE` execution times on the test Mac, PostgreSQL 18.7. 28.4 ms against 0.016 ms is about 1,800 times.")

TRY2 = psql("psql, database course", """
\\i /seed/load-big.sql
SET search_path = big, public;
EXPLAIN ANALYZE SELECT sum(amount_minor) FROM ledger_entries WHERE account_id = 42;
CREATE INDEX ledger_acct ON ledger_entries (account_id);
EXPLAIN ANALYZE SELECT sum(amount_minor) FROM ledger_entries WHERE account_id = 42;
EXPLAIN ANALYZE SELECT sum(amount_minor) FROM ledger_entries WHERE account_id = 77501;
EXPLAIN ANALYZE SELECT balance_minor FROM accounts WHERE account_id = 77501;
DROP SCHEMA big CASCADE;
""")

# ------------------------------------------------------------------ part 4
S3 = """Check each copy against its source on a schedule, and write the check so that a missing source counts as 0. A copy drifts when one writer skips a step, and nothing in the database stops that writer.

The check adds up the ledger again and compares each total with the stored balance. Accountants call it reconciliation. The box makes a drift on purpose. It posts a deposit of 10.00 to account 103, takes it from the clearing account 900, and does not touch `accounts`. On the test Mac the check query showed:

```text
 account_id | balance_minor | ledger
------------+---------------+---------
        103 |          9086 |   10086
        112 |             0 |       ∅
        900 |       -860000 | -861000
```

Accounts 103 and 900 drifted by 1000 cents, in opposite directions.

Look at account 112. It has no ledger rows, so its sum is NULL, not 0. That is the rule of the lesson on NULL: `sum` over no rows gives NULL. Now picture account 112 with a balance of 700 and still no rows. The check `balance_minor <> ledger` compares `700 <> NULL`. The result is unknown, WHERE keeps only true, and the check never reports it.

The fix is `coalesce(sum(...), 0)`: an account with no rows has a ledger of 0, and `700 <> 0` is true. That trap is exercise 3 of the lab, and its tests add exactly such an account.

One more detail of the output: `sum` of a `bigint` column returns `numeric` on the test Mac, so a total cannot overflow.

A copy outside the database, such as a cache in Redis, shares no transaction with the ledger. The track on caching starts from there.

Next action: run the box, and then write the check that reports account 112."""


def check(fixed):
    def draw(s, x, y):
        s.card(x + 40, y, 240, 36, "account 112: balance 700", "lilac")
        s.line(x + 160, y + 40, x + 160, y + 58, "ln", True)
        s.card(x + 40, y + 62, 240, 36, "700 <> 0" if fixed else "700 <> NULL", "stone")
        s.line(x + 160, y + 102, x + 160, y + 120, "ln", True)
        if fixed:
            s.card(x + 40, y + 124, 240, 36, "true: reported", "acc")
        else:
            s.card(x + 40, y + 124, 240, 36, "unknown: not reported", "stone")
    return draw


L3 = ("Two versions of the drift check for an account with a balance of 700 and no ledger rows. With the plain sum, the "
      "check compares 700 with NULL, the result is unknown, and the account is not reported. With coalesce, the check "
      "compares 700 with 0, the result is true, and the account is reported.")
V3 = [("balance <> sum(...)", check(False)), ("balance <> coalesce(sum(...), 0)", check(True))]
FIG3 = figure(
    "With no ledger rows, the plain check compares with NULL and never reports the drift",
    "One account in the two versions of the check, from the top to the bottom.",
    compare(L3, 164, *V3), compare(L3, 164, *V3, wide=False),
    "Account 112 has no ledger rows in the course data; the lab tests give it a balance of 700.")

TRY3 = psql("psql, database course", """
\\pset null '∅'
BEGIN;
INSERT INTO ledger_entries (journal_id, account_id, entry_type, amount_minor, created_at)
VALUES (3001, 103, 'deposit', 1000, now()), (3001, 900, 'deposit', -1000, now());

SELECT a.account_id, a.balance_minor,
       (SELECT sum(e.amount_minor) FROM ledger_entries e
        WHERE e.account_id = a.account_id) AS ledger
FROM accounts a
WHERE a.account_id IN (103, 112, 900)
ORDER BY a.account_id;
ROLLBACK;
""")

# ------------------------------------------------------------------ part 5
S4 = """Put each rule that must hold for all writers into the table, as a constraint. A check in the app holds only for the app. A repair script, a person in psql, a second service and a retry all write to the same table. None of them runs the code of the app.

The constraints of PostgreSQL, from the simplest:

1. `NOT NULL` refuses an empty value. Use it on most columns.
2. `CHECK (condition)` refuses a row when the condition is false. Only false: an unknown result passes.
3. `UNIQUE` refuses a second row with the same values. Two NULLs count as different, so many NULLs pass. On the test Mac, `UNIQUE NULLS NOT DISTINCT` refused the second NULL.
4. `PRIMARY KEY` is `UNIQUE` with `NOT NULL`.
5. `REFERENCES` is a foreign key. By default it also refuses to delete a row that another row points to.

Rule 2 is the one that bites. It is the mirror of WHERE from the lesson on NULL: WHERE keeps only true, and CHECK refuses only false. In the box, `CHECK (fee_bps BETWEEN 0 AND 1000)` accepted a row with a NULL fee and refused a fee of 2000. So put `NOT NULL` next to each CHECK whose column must have a value.

A CHECK sees one row. "The refunds of a payment never add up to more than the payment" needs other rows, so it needs a trigger or row locks.

Types are rules too. On the test Mac, `0.1::float8 + 0.2::float8 = 0.3::float8` gave false, and the same sum in `numeric` gave true. Keep money in `bigint` cents. Identity values leave gaps: a refund insert that failed its CHECK still used id 7, and the next insert got 8. An id is never a count.

In the box, the `DELETE` of merchant 6 failed, because account 306 points to it.

Next action: run the box, and say for each INSERT if the server accepts it."""


def gate(check_):
    def draw(s, x, y):
        rows = [("fee 250", "true", True), ("fee 2000", "false", False), ("fee NULL", "unknown", check_)]
        for i, (t, v, ok) in enumerate(rows):
            yy = y + i * 46
            s.card(x + 10, yy, 110, 36, t, "peach")
            s.line(x + 124, yy + 18, x + 156, yy + 18, "ln", True)
            hue = "acc" if (check_ and v == "unknown") else ("mint" if ok else "stone")
            s.card(x + 160, yy, 150, 36, f"{v}: {'kept' if ok else 'out'}" if not check_ else
                   f"{v}: {'stored' if ok else 'refused'}", hue)
    return draw


L4 = ("Two versions of one condition, fee_bps BETWEEN 0 AND 1000, on three rows. As a WHERE filter, the fee 250 is true "
      "and kept, the fee 2000 is false and out, and the NULL fee is unknown and out. As a CHECK constraint, the fee 250 "
      "is stored, the fee 2000 is refused, and the NULL fee is unknown and stored.")
V4 = [("WHERE keeps only true", gate(False)), ("CHECK refuses only false", gate(True))]
FIG4 = figure(
    "The same condition keeps a NULL fee out of a WHERE and lets it into a CHECK",
    "Three rows through `fee_bps BETWEEN 0 AND 1000`, as a filter and as a constraint.",
    compare(L4, 130, *V4), compare(L4, 130, *V4, wide=False),
    "The CHECK column is the output of the box on the test Mac. Add NOT NULL to refuse the empty fee.")

TRY4 = psql("psql, database course", """
\\pset null '∅'
BEGIN;
CREATE TABLE fee_overrides (
    merchant_id bigint REFERENCES merchants,
    fee_bps     int CHECK (fee_bps BETWEEN 0 AND 1000)
);
INSERT INTO fee_overrides VALUES (1, NULL), (NULL, 250);
SELECT * FROM fee_overrides;
INSERT INTO fee_overrides VALUES (1, 2000);
ROLLBACK;

DELETE FROM merchants WHERE merchant_id = 6;
""")

# ------------------------------------------------------------------ part 6
S5 = """Store a period as a range, and let a temporal key refuse two periods that overlap. A `UNIQUE` constraint compares for equality, and two periods that overlap are not equal.

The company charges each shop a fee in basis points, hundredths of a percent, and the fee changes over time. Merchant 1 paid 290 from 1 June 2025 to 1 July 2026, and 250 after it. A payment needs exactly one fee at its instant.

The first design has `valid_from` and `valid_to`, with `UNIQUE (merchant_id, valid_from)`. On the test Mac it accepted January to July and June to September for merchant 6. A query for 15 June then found 2 fees. A check in the app first ("is a period already there?") has a race. Two sessions check at the same time, both see nothing, and both insert. The lesson on write skew and phantoms runs that race.

PostgreSQL stores a period as a range type. `tstzrange '[2026-01-01,2026-07-01)'` includes the start and leaves out the end, the half-open range of the lesson on NULL. `&&` asks if two ranges overlap, and `@>` asks if a range contains an instant. PostgreSQL 18 adds temporal keys:

```sql
PRIMARY KEY (merchant_id, valid_during WITHOUT OVERLAPS)
```

For each merchant, no two ranges overlap.

The server checks it on each write. On the test Mac, `pg_indexes` shows its index as `USING gist`. In the box, the June to September insert failed with SQLSTATE `23P01`, `conflicting key value violates exclusion constraint "merchant_fee_schedules_pkey"`. Before version 18, write `EXCLUDE USING gist (merchant_id WITH =, valid_during WITH &&)`, with the extension `btree_gist`. On the test Mac both refused the overlap. One difference: the temporal key refused an empty range, and the EXCLUDE accepted it.

The fee of a payment is then one lookup: `WHERE merchant_id = 4 AND valid_during @> timestamptz '2026-03-12 16:40+00'` returned 280.

Next action: run the box, and predict which of the three inserts fails."""


def timeline(key):
    def draw(s, x, y):
        s.card(x + 20, y + 6, 150, 30, "Jan to Jul: 300", "lilac")
        s.card(x + 145, y + 44, 75, 30, "310", "acc" if key else "lilac")
        s.text(x + 182, y + 92, "Jun to Sep: refused" if key else "Jun to Sep: stored", "cap")
        s.line(x + 10, y + 100, x + 310, y + 100, "axis")
        for i, m in enumerate(["Jan", "Apr", "Jul", "Oct"]):
            s.text(x + 20 + i * 75, y + 116, m, "cap mute")
    return draw


L5 = ("Two versions of the fee periods of merchant 6. With UNIQUE on merchant and start day, January to July and June to "
      "September are both stored, and they overlap in June. With the temporal key WITHOUT OVERLAPS, the June to September "
      "insert is refused with SQLSTATE 23P01.")
V5 = [("UNIQUE (merchant_id, valid_from)", timeline(False)), ("WITHOUT OVERLAPS", timeline(True))]
FIG5 = figure(
    "UNIQUE stores two fees for June, and the temporal key refuses the second",
    "The fee periods of merchant 6 on a 2026 time line, after two inserts.",
    compare(L5, 124, *V5), compare(L5, 124, *V5, wide=False),
    "Both inserts ran on the test Mac, PostgreSQL 18.7. With UNIQUE, a query for 15 June found 2 fees.")

TRY5 = psql("psql, database course", """
SELECT * FROM merchant_fee_schedules WHERE merchant_id = 1 ORDER BY valid_during;

BEGIN;
INSERT INTO merchant_fee_schedules VALUES (6, '[2026-01-01,2026-07-01)', 300);
INSERT INTO merchant_fee_schedules VALUES (6, '[2026-07-01,)', 280);
INSERT INTO merchant_fee_schedules VALUES (6, '[2026-06-01,2026-09-01)', 310);
ROLLBACK;

\\d merchant_fee_schedules
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-02",
 "format": 2,
 "title": "Designing a schema: normalization and constraints",
 "minutes": 65,
 "goal": "By the end, you can split a flat table so that each fact is stored one time. You can keep one copy on purpose, with a check that works. You can also write constraints that refuse bad rows and overlapping periods.",
 "before": [
  {"id": "sql-01", "idea": "A comparison with NULL is unknown, WHERE keeps only true, and `sum` over no rows is NULL."},
  {"id": "found-01", "idea": "The system of record holds the facts, and other data is derived from it."}
 ],
 "warmup": {
  "q": "A table has `fee_bps int CHECK (fee_bps BETWEEN 0 AND 1000)`, and the column allows NULL. A program inserts a row with a NULL fee. What does PostgreSQL 18 do?",
  "options": ["It refuses the row: NULL is not between 0 and 1000", "It stores the row: the check is unknown, and a CHECK refuses only false",
              "It stores the row with the fee 0", "It refuses the row with a NOT NULL error"],
  "answer": 1,
  "why": "On the test Mac, the row with a NULL fee was stored, and a fee of 2000 was refused. `NULL BETWEEN 0 AND 1000` is unknown, and a CHECK refuses a row only when its condition is false. WHERE is the mirror: it keeps only true. To refuse the empty fee, add `NOT NULL`."
 },
 "sections": [
  {"h": "Repeated facts drift apart", "body": S0, "figure": FIG0,
   "refs": [{"title": "Database normalization (Wikipedia)", "url": "https://en.wikipedia.org/wiki/Database_normalization", "kind": "read"}],
   "try": {"title": "Find the disagreements", "minutes": 3,
    "steps": [f"From the `labs` folder, start PostgreSQL 18 with `{UP}`, and open psql with `{PSQL}`.",
              "Predict how many emails come back from the first query.",
              "Run the two queries. Does each shop name have one category code?"],
    "code": TRY0,
    "expect": "The first query returns one email with two names:\n\n```text\n      customer_email      | names |     min     |     max\n--------------------------+-------+-------------+--------------\n farid.haddad@example.com |     2 | Farid Hadad | Farid Haddad\n```\n\nThe second returns `(0 rows)`: in this file, each shop name has one code."}},
  {"h": "Functional dependencies show where to cut", "body": S1, "figure": FIG1,
   "refs": [{"title": "Database normalization (Wikipedia)", "url": "https://en.wikipedia.org/wiki/Database_normalization", "kind": "read"}],
   "try": {"title": "Turn a dependency into a key", "minutes": 3,
    "steps": ["Run the first query. If `mcc → mcc_description` holds, each `mcc` shows one time.",
              "Predict which statement of the transaction fails.",
              "Run it. `ROLLBACK` removes the new table, because DDL is part of the transaction in PostgreSQL."],
    "code": TRY1,
    "expect": "`5732` shows two times, with `Electronics stores` and `Electronic stores`. The `CREATE TABLE` works, and the `INSERT` fails:\n\n```text\nERROR:  duplicate key value violates unique constraint \"export_mcc_pkey\"\nDETAIL:  Key (mcc)=(5732) already exists.\n```\n\nThe key on `mcc` is the dependency as a rule: the second spelling has no place to go."}},
  {"h": "Keep a copy on purpose, and measure why", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"}],
   "try": {"title": "Time the sum and the stored copy", "minutes": 5,
    "steps": ["In psql, run the first line. On the test Mac the load took 45 s.",
              "Run the two plans for account 42, before and after the index. Compare the `Execution Time` lines.",
              "Run the last two plans, then drop the schema `big`."],
    "code": TRY2,
    "expect": "On the test Mac the four `Execution Time` lines were about 44 ms, 0.05 ms, 28 to 42 ms and 0.02 ms. The first plan is a `Parallel Seq Scan`, the second an `Index Scan using ledger_acct`, and the third a `Bitmap Heap Scan` that reads 750,000 rows. Your times change with your computer and its load."}},
  {"h": "A copy needs a check that handles NULL", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Aggregate functions", "url": PG + "functions-aggregate.html", "kind": "docs"}],
   "try": {"title": "Make the balance drift", "minutes": 4,
    "steps": ["Run the box up to the SELECT. The INSERT posts 10.00 to account 103 and does not touch `accounts`.",
              "Read the three rows. Which account does `balance_minor <> ledger` never report?",
              "Run `ROLLBACK`."],
    "code": TRY3,
    "expect": "```text\n account_id | balance_minor | ledger\n------------+---------------+---------\n        103 |          9086 |   10086\n        112 |             0 |       ∅\n        900 |       -860000 | -861000\n```\n\nAccount 112 has no ledger rows, so its sum is NULL. A check with `<>` gives unknown for it, whatever its balance is."}},
  {"h": "Constraints are rules the server checks on every write", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Constraints", "url": PG + "ddl-constraints.html", "kind": "docs"}],
   "try": {"title": "Watch the server say no", "minutes": 4,
    "steps": ["Before each INSERT, write: stored or refused.",
              "Run the transaction, one statement at a time, and compare.",
              "Run the `DELETE`. Merchant 6 has no payments. Why does it fail?"],
    "code": TRY4,
    "expect": "The two rows with NULL are stored: the CHECK is unknown for the first, and a NULL foreign key points to nothing. The fee of 2000 fails:\n\n```text\nERROR:  new row for relation \"fee_overrides\" violates check constraint \"fee_overrides_fee_bps_check\"\nDETAIL:  Failing row contains (1, 2000).\n```\n\nThe `DELETE` fails because account 306 points to merchant 6:\n\n```text\nERROR:  update or delete on table \"merchants\" violates foreign key constraint \"accounts_merchant_id_fkey\" on table \"accounts\"\nDETAIL:  Key (merchant_id)=(6) is still referenced from table \"accounts\".\n```"}},
  {"h": "Time ranges that must not overlap", "body": S5, "figure": FIG5,
   "refs": [{"title": "PostgreSQL 18: CREATE TABLE (WITHOUT OVERLAPS, EXCLUDE)", "url": PG + "sql-createtable.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Range types", "url": PG + "rangetypes.html", "kind": "docs"}],
   "try": {"title": "Insert three fee periods", "minutes": 4,
    "steps": ["Read the two periods of merchant 1. They touch at 1 July 2026.",
              "Predict which of the three inserts for merchant 6 fails, and run them.",
              "Run `\\d merchant_fee_schedules`, and find the key.",
              "Leave psql with `\\q`, and stop the database with `docker compose -f env/postgres.yml down`."],
    "code": TRY5,
    "expect": "The first two inserts print `INSERT 0 1`. They touch, and a half-open range does not overlap the next one. The third fails:\n\n```text\nERROR:  conflicting key value violates exclusion constraint \"merchant_fee_schedules_pkey\"\nDETAIL:  Key (merchant_id, valid_during)=(6, [\"2026-06-01 00:00:00+00\",\"2026-09-01 00:00:00+00\")) conflicts with existing key (merchant_id, valid_during)=(6, [\"2026-01-01 00:00:00+00\",\"2026-07-01 00:00:00+00\")).\n```\n\nThe error calls the key an exclusion constraint, because PostgreSQL builds it as one. `\\d` lists `\"merchant_fee_schedules_pkey\" PRIMARY KEY (merchant_id, valid_during WITHOUT OVERLAPS)`."}}
 ],
 "analogy": "Picture a shared spreadsheet of orders, where the sales team types the name and the phone number of the customer on each order row. A customer changes her number, and her number is on 200 rows. Someone changes 199 of them, and the sheet now says two things.\n\nThe fix is a second sheet of contacts, one row for each customer, and each order row holds only the contact id. The order sheet is `payments_export`, and the contacts sheet is `customers`. The picture breaks at the copy of part 3. A total of spend on each contact row is a copy again, and it needs a nightly count against the orders.",
 "in_your_world": "You meet this each time a service stores a value that another service owns. Examples are a customer name in an order, a balance next to a ledger, or a status cached in a second table. Each copy needs one writer that updates it in the same transaction, or a reconciliation job that reports drift. In a migration, a `NOT NULL` and a `CHECK` protect the table from each writer, the repair scripts included. A fee, a price or a rate limit with a valid period is a temporal key.",
 "mistake": "The usual mistake is a rule that lives only in the app: \"check that no period overlaps, then insert\". Two requests pass the check at the same time, and both insert. The fix is a constraint in the table: `PRIMARY KEY (id, period WITHOUT OVERLAPS)` on PostgreSQL 18, or `EXCLUDE USING gist` before it. A second mistake is a `CHECK` with no `NOT NULL`, which lets an empty value through.",
 "worked": {
  "title": "From the flat file to a table that guards one fact",
  "steps": [
   {"say": "Test the dependency `mcc → mcc_description` on the data. One group with two descriptions breaks it.", "lang": "sql",
    "code": "SELECT mcc, count(DISTINCT mcc_description) AS descriptions\nFROM payments_export\nGROUP BY mcc\nHAVING count(DISTINCT mcc_description) > 1;   -- 5732 | 2"},
   {"say": "Make the left side of the dependency the primary key of a new table. The CHECK says that a code has four digits.", "lang": "sql",
    "code": "CREATE TABLE export_mcc (\n    mcc          text PRIMARY KEY CHECK (mcc ~ '^[0-9]{4}$'),\n    description  text NOT NULL\n);"},
   {"say": "Load it. The key refuses the second spelling of 5732, so the load fails and does not pick one at random. On the test Mac: `duplicate key value violates unique constraint \"export_mcc_pkey\"`.", "lang": "sql",
    "code": "INSERT INTO export_mcc SELECT DISTINCT mcc, mcc_description FROM payments_export;"},
   {"say": "Choose the true spelling (the course table `mcc_codes` says `Electronics stores`), fix the file, and load again. From now on, a second spelling has no place to go.", "lang": "sql",
    "code": "UPDATE payments_export SET mcc_description = 'Electronics stores'\nWHERE mcc = '5732' AND mcc_description <> 'Electronics stores';\nINSERT INTO export_mcc SELECT DISTINCT mcc, mcc_description FROM payments_export;"}
  ]
 },
 "lab": {
  "title": "Test a dependency, build a table that refuses bad rows, catch a drifting copy",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l02/mcc_description_conflicts.sql",
            f"{lab}/main/resources/sfz/sql/l02/card_limits.sql",
            f"{lab}/main/resources/sfz/sql/l02/balance_drift.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 7 of the 11 failed. Each test rolls back, so your tables vanish after it.",
   "In `mcc_description_conflicts.sql`, list each `mcc` that has more than one description, with the count.",
   "In `card_limits.sql`, write a CREATE TABLE that refuses each bad row that the comment lists, overlapping periods included.",
   "In `balance_drift.sql`, fix the check so that it also reports an account with a balance and no ledger rows.",
   "Run the tests until all 11 pass. Try your table in psql first, between `BEGIN` and `ROLLBACK`."
  ],
  "hints": [
   "The overlap tests accept SQLSTATE 23P01 (exclusion) or 23505 (unique), so `WITHOUT OVERLAPS` and `EXCLUDE USING gist` both pass.",
   "A CHECK passes on NULL. The NULL test needs `NOT NULL` on all three columns.",
   "Compute the ledger sum with `coalesce(..., 0)` in a subquery, then compare in the outer query."
  ],
  "done_when": "All 11 tests in `SchemaDesignTest` pass."
 },
 "drill": {
  "title": "The fee table from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write the CREATE TABLE of `merchant_fee_schedules`: a merchant, a period and a fee from 0 to 1000 basis points. No merchant has two periods at the same instant, and no column is empty. Write the PostgreSQL 18 key, then the rule for PostgreSQL 17. Compare with the answer.",
  "answer": {"lang": "sql", "title": "merchant_fee_schedules.sql",
             "src": "CREATE TABLE merchant_fee_schedules (\n    merchant_id   bigint NOT NULL REFERENCES merchants,\n    valid_during  tstzrange NOT NULL,\n    fee_bps       int NOT NULL CHECK (fee_bps BETWEEN 0 AND 1000),\n    PRIMARY KEY (merchant_id, valid_during WITHOUT OVERLAPS)\n);\n\n-- PostgreSQL 17 (CREATE EXTENSION btree_gist first):\n--     EXCLUDE USING gist (merchant_id WITH =, valid_during WITH &&)\n"}
 },
 "recap": [
  "A fact on many rows drifts: the update, insert and delete anomalies all come from repetition.",
  "A dependency `X → Y` whose X is not a key gets its own table, with X as the primary key.",
  "A stored copy is for a read that you measured: one balance answered in 0.016 ms against 28.4 ms for its sum.",
  "A drift check needs `coalesce(sum(...), 0)`, because `sum` over no rows is NULL and `<>` with NULL is unknown.",
  "A constraint holds for each writer, and a CHECK refuses only false, so pair it with `NOT NULL`.",
  "`PRIMARY KEY (id, period WITHOUT OVERLAPS)` refuses overlapping periods, which `UNIQUE` cannot see."
 ],
 "quiz": [
  {"q": "A table `daily_payouts(payout_day, merchant_id, merchant_name, amount_minor)` has the key `(payout_day, merchant_id)`. `merchant_name` depends on `merchant_id` only. Which normal form does it break first?",
   "options": ["First normal form", "Second normal form", "Third normal form", "None, each column depends on the key"],
   "answer": 1,
   "why": "Second normal form forbids a column that depends on part of a key of several columns. `merchant_name` depends on `merchant_id`, half of the key, so each night repeats the name."},
  {"q": "Which constraint stops two fee periods of one merchant from overlapping?",
   "options": ["UNIQUE (merchant_id, valid_during)", "CHECK (lower(valid_during) < upper(valid_during))",
               "PRIMARY KEY (merchant_id, valid_during WITHOUT OVERLAPS)", "REFERENCES merchants"],
   "answer": 2,
   "why": "UNIQUE compares for equality, and a CHECK sees one row. On the test Mac, the temporal key refused the June to September period with SQLSTATE 23P01."},
  {"q": "A nightly check runs `WHERE a.balance_minor <> (SELECT sum(e.amount_minor) FROM ledger_entries e WHERE e.account_id = a.account_id)`. An account has a balance of 700 and no ledger rows. Does the check report it?",
   "options": ["No: the sum is NULL, `700 <> NULL` is unknown, and WHERE drops the row", "Yes: no rows sum to 0, and 700 is not 0",
               "No: a subquery with no rows raises an error", "Only when the planner reads accounts in id order"],
   "answer": 0,
   "why": "`sum` over no rows is NULL, a comparison with NULL is unknown, and WHERE keeps only true. `coalesce(sum(...), 0)` fixes it.",
   "from": "sql-01"},
  {"q": "On the large data set, a sum of 750,000 ledger rows took 28 to 42 ms, and the stored balance about 0.02 ms. What does the stored balance cost?",
   "options": ["Nothing, because PostgreSQL updates it", "Disk space only",
               "A second write on each posting, and a check that finds drift", "A full table scan on each read"],
   "answer": 2,
   "why": "A copy moves the cost from the read to each write. The ledger row and the balance must agree, so write them in one transaction and reconcile them."},
  {"q": "A refund insert fails its CHECK and uses identity value 7. What id does the next refund get?",
   "options": ["7, because the failed insert gave it back", "8, because a sequence never gives a value back",
               "6, the last stored id", "It depends on the isolation level"],
   "answer": 1,
   "why": "On the test Mac, the next insert got 8. Identity values have gaps, so an id is never a count."}
 ],
 "terms": [
  {"term": "Functional dependency", "plain": "X → Y: two rows that agree on X also agree on Y."},
  {"term": "Normalization", "plain": "Splitting tables so that each fact is stored one time, in a table keyed by what decides it."},
  {"term": "Update anomaly", "plain": "A fact on many rows, so one change must reach each row, and a missed row makes the table contradict itself."},
  {"term": "Denormalization", "plain": "Storing a value that you can compute, such as a balance, to make a read fast."},
  {"term": "Reconciliation", "plain": "A check that computes a value again from its source and compares it with the stored copy."},
  {"term": "Constraint", "plain": "A rule that the database checks on each write: NOT NULL, CHECK, UNIQUE, PRIMARY KEY, FOREIGN KEY, EXCLUDE."},
  {"term": "Range type", "plain": "A value with a start and an end, such as `tstzrange '[2026-01-01,2026-07-01)'`."},
  {"term": "Temporal key", "plain": "A PostgreSQL 18 key with `WITHOUT OVERLAPS`: no two rows with the same id have periods that overlap."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the course has a table `mcc_codes`, when the partner file already has the description on each row. Explain it with the data of the file, and say what the primary key of `mcc_codes` adds.",
  "answer": "The description depends on the category code, not on the payment, so the file repeats it on each payment of the category. The copies already disagree: 5732 is `Electronics stores` on three rows and `Electronic stores` on payment 18. The file also cannot record 5814 before a fast food payment, and a delete of payment 21 loses the category of Quick Bite. In `mcc_codes`, each category is one row. Its primary key turns the dependency into a rule: a second description for 5732 fails with a duplicate key error."
 },
 "deeper": {
  "minutes": 8,
  "body": "Two PostgreSQL 18 features of the course schema are worth a look.\n\nVirtual generated columns. `payments.amount_major` is `GENERATED ALWAYS AS (amount_minor / 100.0)`. The schema gives no keyword, and on the test Mac `pg_attribute.attgenerated` is `v`: virtual, computed at read time. So virtual is the default in PostgreSQL 18. `STORED` computes the value at write time. It is a copy that the database keeps in step, because no one can write to it.\n\nUUIDv7 keys. `payment_uid` defaults to `uuidv7()`. On the test Mac, `uuid_extract_timestamp(payment_uid)` for payment 22 gave `2026-03-31 23:59:59.5+00`, the same as `created_at`, because the seed builds the uids from it. So the time of a v7 id is visible to each person who sees the id.\n\nTemporal foreign keys. The CREATE TABLE docs also describe `FOREIGN KEY (..., PERIOD valid_during) REFERENCES ...`: the periods that a row points to must cover its full period. Not measured here."
 },
 "sources": [
  {"title": "PostgreSQL 18: Constraints", "url": PG + "ddl-constraints.html"},
  {"title": "PostgreSQL 18: CREATE TABLE", "url": PG + "sql-createtable.html"},
  {"title": "PostgreSQL 18: Range types", "url": PG + "rangetypes.html"},
  {"title": "PostgreSQL 18: Aggregate functions", "url": PG + "functions-aggregate.html"},
  {"title": "Database normalization (Wikipedia)", "url": "https://en.wikipedia.org/wiki/Database_normalization"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/sql02_stage.py), added by another agent
from sql02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
