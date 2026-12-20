"""Lesson sql-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql09.py

The running example: the payments of the course database `course` (labs/env/postgres.yml, PostgreSQL 18.7), each with
a fraud document in `metadata`, the idempotency key `payment_uid`, and the summary table `merchant_month_totals`.
The large data set (schema `big`, 1,000,000 payments, 478 planted near-copies) serves the GIN part. Each number and
each output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The
runs are listed in brief/retrofit/sql-09.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def sql(path):
    """An SQL file of the lab, read from disk, with its comment lines left out."""
    lines = read(path).splitlines()
    body = "\n".join(l for l in lines if not l.lstrip().startswith("--")).strip() + "\n"
    return {"lang": "sql", "title": path.rsplit("/", 1)[1], "src": body, "file": path}


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"
UID = "'019f1d1f-0500-7000-8000-0000000a0001'"
ROW = f"VALUES ({UID}, 1, 1, 4200, 'pending', '2026-07-01 10:00+00')"
COLS = "INSERT INTO payments (payment_uid, card_id, merchant_id, amount_minor, status, created_at)"

# ------------------------------------------------------------------ part 1
S0 = """Store the fraud result in a `jsonb` column, read a field with `->` or `->>`, and cast a number before you compare it.

Each payment of the lab gets a fraud check. The check gives a score from 0 to 100 and the names of the rules that fired, and the fraud team adds new fields often. So the column `metadata` keeps the answer as one JSON document:

```json
{"channel": "web", "risk": {"score": 91, "rules": ["velocity"]}}
```

The type `jsonb` parses the text when you store it. It refuses text that is not valid JSON, and it keeps a tree of keys and values. The older type `json` keeps the exact text, with each space and each repeated key. On the test Mac, `jsonb` gave back `{"a": 3, "b": 1}` for the input `{"b": 1, "a": 2, "a": 3}`: the keys in its own order, and the last `a` only.

Two operators go into the tree:

- `->` takes a key and returns `jsonb`. `metadata -> 'risk' -> 'score'` is the JSON number 91.
- `->>` takes a key and returns `text`. `metadata -> 'risk' ->> 'score'` is the text `'91'`.

The difference shows when you compare. Text compares character by character, so `'8' > '50'` is true. The lab data has 37 payments, and 8 of them score more than 50. On the test Mac, the text comparison counted 14: six scores from 6 to 9 came in too. With a cast, `(metadata -> 'risk' ->> 'score')::int > 50`, the count was 8. No error came in either case.

To ask what a document holds, use containment, `@>`. `metadata @> '{"risk": {"rules": ["velocity"]}}'` is true when the document has a `risk` object whose `rules` array holds `"velocity"`. It returned payments 3, 15 and 18. A search with `LIKE '%velocity%'` gives the same 3 rows today, and it also matches a rule named `velocity_hourly` tomorrow.

Next action: run the box, and compare the two counts."""


def path_wide():
    s = Svg(700, 150, "The expression metadata -> 'risk' ->> 'score' in three parts: the jsonb column metadata, the "
                      "operator -> 'risk' that returns the risk object as jsonb, and the operator ->> 'score' that "
                      "returns the score as the text '91'.")
    s.text(350, 18, "metadata -> 'risk' ->> 'score'", "cap mute")
    x = 60
    for i, (t, hue, w, a, b) in enumerate([("metadata", "lilac", 150, "the column", "jsonb: the document"),
                                           ("-> 'risk'", "stone", 160, "one step in", "jsonb: the risk object"),
                                           ("->> 'score'", "acc", 170, "the last step", "text: '91'")]):
        s.card(x, 34, w, 44, t, hue, "code")
        s.text(x + w / 2, 104, a, "lbl")
        s.text(x + w / 2, 124, b, "cap sm mute")
        x += w + 40
    return s.svg()


def path_phone():
    s = Svg(340, 196, "The expression metadata -> 'risk' ->> 'score' in three parts: the jsonb column, the step that "
                      "returns the risk object as jsonb, and the last step that returns the text '91'.")
    s.text(170, 16, "metadata -> 'risk' ->> 'score'", "cap mute")
    for i, (t, hue, a, b) in enumerate([("metadata", "lilac", "the column", "jsonb: the document"),
                                        ("-> 'risk'", "stone", "one step in", "jsonb: risk object"),
                                        ("->> 'score'", "acc", "the last step", "text: '91'")]):
        y = 28 + i * 56
        s.card(32, y, 140, 44, t, hue, "code")
        s.text(186, y + 19, a, "lbl", "start")
        s.text(186, y + 36, b, "cap sm mute", "start")
    return s.svg()


FIG0 = figure(
    "The last arrow decides the type, and ->> gives text",
    "The parts of one expression on payment 3, from left to right.",
    path_wide(), path_phone(),
    "`pg_typeof` on the test Mac printed `jsonb` for `-> 'score'` and `text` for `->> 'score'`. Compare the text form only after a cast.")

TRY0 = psql("psql, database course", r"""
SELECT payment_id, metadata FROM payments WHERE payment_id IN (3, 8, 18);

SELECT metadata -> 'risk' -> 'score'  AS arrow,
       metadata -> 'risk' ->> 'score' AS double_arrow,
       pg_typeof(metadata -> 'risk' -> 'score')  AS arrow_type,
       pg_typeof(metadata -> 'risk' ->> 'score') AS double_arrow_type
FROM payments WHERE payment_id = 3;

SELECT count(*) FILTER (WHERE metadata -> 'risk' ->> 'score' > '50')      AS compared_as_text,
       count(*) FILTER (WHERE (metadata -> 'risk' ->> 'score')::int > 50) AS compared_as_int
FROM payments;

SELECT payment_id FROM payments
WHERE metadata @> '{"risk": {"rules": ["velocity"]}}'
ORDER BY payment_id;

SELECT '{"b": 1, "a": 2, "a": 3}'::json AS as_json, '{"b": 1, "a": 2, "a": 3}'::jsonb AS as_jsonb;
SELECT '{"channel": "web", "risk": {"score": 91'::jsonb;
""")

# ------------------------------------------------------------------ part 2
S1 = """Put a GIN index on the `jsonb` column, and ask with `@>`. Then PostgreSQL reads only the pages that hold a match.

The large data set has 1,000,000 payments in the schema `big`. The loader planted 478 near-copies, each with `"injected_dup": true` in its document. With no index, `metadata @> '{"injected_dup": true}'` is a sequential scan: PostgreSQL reads each 8 KB page of the table and tests each row. On the test Mac, that was 23,818 pages (186 MB) for 478 rows, in 35 to 41 ms over three runs.

A B-tree index keeps whole values in order. It cannot answer "contains this key somewhere inside". A GIN index (generalized inverted index) works like the index at the back of a book. For each key and each value in any document, it keeps the list of rows that contain it. For `@>`, PostgreSQL looks up each key and value of the small document, keeps the rows that are on each list, and reads only those.

With `CREATE INDEX ... USING gin (metadata)`, the same query read 17 pages: 3 of the index and the 14 table pages of the 478 rows. It took 0.14 to 0.16 ms. The index was 8856 kB. The plan says `Bitmap Index Scan`, then `Bitmap Heap Scan` with a `Recheck Cond`, because the index does not keep how the keys nest.

The index has two limits:

1. It serves the `jsonb` operators, such as `@>`, `?` and `@?`. The question `metadata ->> 'injected_dup' = 'true'` means the same thing, and it still read all 23,818 pages, because `->>` makes text that the index does not hold.
2. It helps when it lets PostgreSQL read less. The rule `velocity` fired on 50,188 payments, spread over 21,036 of the 23,818 pages. Through the index, the count took 46 to 49 ms. With bitmap scans off, the sequential scan took 62 to 66 ms. The gain was small, because the index path still read 88% of the pages.

The times change with the load of the computer. The page counts stay the same.

Next action: run the box, and read the `Buffers` line of each plan."""

FIG1 = figure(
    "With a GIN index, the same question reads 17 pages, not 23,818",
    "Pages that each plan read to find the 478 planted payments, one bar for each query.",
    bars([("Seq Scan, @>", 23818, "23,818", "stone"), ("GIN index, @>", 17, "17", "lilac"),
          ("Seq Scan, ->>", 23818, "23,818", "stone")], 23818,
         "Bar chart: the containment query without an index read 23,818 pages, with the GIN index 17 pages, and the "
         "same question written with ->> read 23,818 pages although the index existed.", 1),
    bars([("Seq Scan, @>", 23818, "23,818", "stone"), ("GIN index, @>", 17, "17", "lilac"),
          ("Seq Scan, ->>", 23818, "23,818", "stone")], 23818,
         "Bar chart: 23,818 pages without the index, 17 with it, and 23,818 for the ->> form.", 1, wide=False),
    "From the `Buffers` lines of `EXPLAIN (ANALYZE)` on the test Mac, PostgreSQL 18.7, three runs with the same counts.")

TRY1 = psql("psql, database course", r"""
SET search_path = big, public;
EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, card_id, amount_minor FROM payments
WHERE metadata @> '{"injected_dup": true}';

CREATE INDEX payments_metadata_gin ON payments USING gin (metadata);

EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, card_id, amount_minor FROM payments
WHERE metadata @> '{"injected_dup": true}';

EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, card_id, amount_minor FROM payments
WHERE metadata ->> 'injected_dup' = 'true';

SELECT pg_size_pretty(pg_relation_size('payments_metadata_gin')) AS gin_index,
       pg_size_pretty(pg_relation_size('payments')) AS payments_table;
DROP INDEX payments_metadata_gin;
RESET search_path;
""")

# ------------------------------------------------------------------ part 3 (the video "upsert-race" sits here)
S2 = """Let the unique index decide if a message is new: write `INSERT ... ON CONFLICT (payment_uid) DO NOTHING`, not a SELECT and then an INSERT.

A card network delivers each payment message at least once. A sender that gets no reply sends the message again, so the same message can arrive two times, on two workers, at the same moment. Each message carries `payment_uid`, an idempotency key: the same payment always has the same uid.

The plain plan checks first:

```kotlin
if (payments.findByUid(msg.uid) == null) {     // both workers: not found
    payments.insert(msg)                       // both workers: insert
}
```

The box runs this plan in two psql sessions, A and B. On the test Mac, the two SELECTs each counted 0, because A had not committed yet. Then the two sessions inserted. A's row went into the unique index on `payment_uid` at once, marked as A's row, which is not committed yet. B's insert found that entry, and it waited for A. When A committed, B failed:

```text
ERROR:  duplicate key value violates unique constraint "payments_payment_uid_key"
```

The SQLSTATE was 23505. So the data stayed correct, and only because the column is `UNIQUE`. With no unique index, the table holds the payment two times.

The error is still a problem. An error ends the transaction, so a worker that stores 500 messages in one transaction loses all 500 to one repeat.

`ON CONFLICT (payment_uid) DO NOTHING` puts the decision in the insert. The insert asks the unique index and writes in one step. In the second half of the box, B again waited for A, about 1.5 seconds. Then B returned 0 rows and `INSERT 0 0`, with no error. With `RETURNING payment_id`, one row back means a new payment, and no row means a repeat.

A check in a separate statement can be out of date when you act on it. The unique index sees the uncommitted row too.

Next action: run the box in two terminals, and watch B wait."""

def fig2(wide):
    return sequence(
        "Sequence with three parties: worker A and worker B each count the payments with the uid and get 0. A inserts. "
        "B inserts, and the unique index makes B wait for A. A commits, and B gets the error 23505.",
        [(("Worker A", "A"), "sky"), (("payments, unique uid", "payments"), "lilac"), (("Worker B", "B"), "sky")],
        [("call", 0, 1, "SELECT count"), ("reply", 1, 0, "0"),
         ("call", 2, 1, "SELECT count"), ("reply", 1, 2, "0"),
         ("call", 0, 1, "INSERT"), ("call", 2, 1, "INSERT"),
         ("note", 1, ("B waits for A", "B waits"), "butter"),
         ("call", 0, 1, "COMMIT"), ("reply*", 1, 2, ("ERROR 23505", "23505"))], wide=wide)


FIG2 = figure(
    "Both checks find 0, and the unique index stops the second insert",
    "The statements of part 1 of the box, from the top to the bottom.",
    fig2(True), fig2(False),
    "Run of the box on the test Mac. With `ON CONFLICT DO NOTHING`, the last line is `INSERT 0 0` and no error.")

TRY2 = psql("psql, two sessions on database course", f"""
-- part 1: check, then insert
-- A
BEGIN;
SELECT count(*) FROM payments WHERE payment_uid = {UID};
-- B
BEGIN;
SELECT count(*) FROM payments WHERE payment_uid = {UID};
-- A
{COLS}
{ROW};
-- B (it waits)
{COLS}
{ROW};
-- A
COMMIT;
-- B
\\echo :SQLSTATE
ROLLBACK;
-- A: remove the payment again
DELETE FROM payments WHERE payment_uid = {UID};

-- part 2: let the unique index decide
-- A
BEGIN;
{COLS}
{ROW}
ON CONFLICT (payment_uid) DO NOTHING
RETURNING payment_id;
-- B (it waits)
{COLS}
{ROW}
ON CONFLICT (payment_uid) DO NOTHING
RETURNING payment_id;
-- A
COMMIT;
SELECT payment_id, status FROM payments WHERE payment_uid = {UID};
DELETE FROM payments WHERE payment_uid = {UID};
""")

# ------------------------------------------------------------------ part 4
S3 = """When the second message carries news, write `ON CONFLICT ... DO UPDATE` with a `WHERE` that lets the row move forward only.

A card payment comes in two messages with the same uid. The first one says `pending`: the bank holds the money. The second one says `succeeded` or `failed`. Payment 20 of the lab data has the status `pending`. Its second message must update the row:

```sql
INSERT INTO payments AS p (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019d0ab9-28c0-7014-8000-000000000014', 3, 1, 7425, 'succeeded', '2026-03-20 10:10+00')
ON CONFLICT (payment_uid) DO UPDATE
SET status = EXCLUDED.status
WHERE p.status = 'pending' AND EXCLUDED.status <> 'pending'
RETURNING p.payment_id, old.status AS old_status, new.status AS new_status;
```

`EXCLUDED` is the row that the INSERT proposed. An insert that becomes an update is an upsert.

The `WHERE` is the guard. Messages can arrive late and out of order. In the box, a late `pending` with no guard moved payment 20 from `succeeded` back to `pending`. With the guard, only a pending row moves, and only to a final status. A repeat of the capture returned 0 rows.

`RETURNING old.status, new.status` is new in PostgreSQL 18. For an insert, `old` is NULL. For an update, the two have values. For a skipped row, no row comes back. So one statement tells the worker what it did.

Three rules from the box:

1. The conflict target `(payment_uid)` needs a unique index or a `UNIQUE` constraint on that column.
2. One statement cannot change one row two times. A batch with the uid of payment 20 two times failed with `ON CONFLICT DO UPDATE command cannot affect row a second time`.
3. Each insert that PostgreSQL tries takes a number from the sequence of `payment_id`, also when it ends in a conflict. On the test Mac, the new payment of the box got id 45, not 38. So ids have gaps.

The PostgreSQL docs promise an insert or an update "even under high concurrency". The next part shows what MERGE promises.

Next action: run the box one statement at a time, and predict each result first."""

FIG3 = figure(
    "The guard lets payment 20 move forward only",
    "Three messages with the uid of payment 20, from left to right, and what the upsert with the WHERE did.",
    flow("Flow in three stages: the pending row of payment 20; the capture message with succeeded, where the WHERE is "
         "true and the row is updated; a late pending message, where the WHERE is false and nothing changes.",
         [("pending", "the stored row", "lilac"), ("capture: succeeded", "WHERE true: updated", "acc"),
          ("late: pending", "WHERE false: no change", "stone")]),
    flow("Flow in three stages: pending, then the capture updates the row, then a late pending changes nothing.",
         [("pending", "the stored row", "lilac"), ("capture: succeeded", "WHERE true: updated", "acc"),
          ("late: pending", "WHERE false: no change", "stone")], wide=False),
    "Statements 1 and 2 of the box on the test Mac. Without the WHERE, statement 3 moved the row back to `pending`.")

TRY3 = psql("psql, database course", r"""
\pset null '∅'
BEGIN;
-- 1. the capture for payment 20, which is pending
INSERT INTO payments AS p (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019d0ab9-28c0-7014-8000-000000000014', 3, 1, 7425, 'succeeded', '2026-03-20 10:10+00')
ON CONFLICT (payment_uid) DO UPDATE
SET status = EXCLUDED.status
WHERE p.status = 'pending' AND EXCLUDED.status <> 'pending'
RETURNING p.payment_id, old.status AS old_status, new.status AS new_status;

-- 2. the same capture again
INSERT INTO payments AS p (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019d0ab9-28c0-7014-8000-000000000014', 3, 1, 7425, 'succeeded', '2026-03-20 10:10+00')
ON CONFLICT (payment_uid) DO UPDATE
SET status = EXCLUDED.status
WHERE p.status = 'pending' AND EXCLUDED.status <> 'pending'
RETURNING p.payment_id, old.status AS old_status, new.status AS new_status;

-- 3. a late 'pending' for the same payment, without the WHERE guard
INSERT INTO payments AS p (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019d0ab9-28c0-7014-8000-000000000014', 3, 1, 7425, 'pending', '2026-03-20 10:10+00')
ON CONFLICT (payment_uid) DO UPDATE
SET status = EXCLUDED.status
RETURNING p.payment_id, old.status AS old_status, new.status AS new_status;

-- 4. a payment that nobody saw before
INSERT INTO payments AS p (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019f1d1f-0500-7000-8000-0000000a0001', 1, 1, 4200, 'pending', '2026-07-01 10:00+00')
ON CONFLICT (payment_uid) DO UPDATE
SET status = EXCLUDED.status
WHERE p.status = 'pending' AND EXCLUDED.status <> 'pending'
RETURNING p.payment_id, old.status AS old_status, new.status AS new_status;

-- 5. one batch with payment 20 two times
INSERT INTO payments AS p (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019d0ab9-28c0-7014-8000-000000000014', 3, 1, 7425, 'succeeded', '2026-03-20 10:10+00'),
       ('019d0ab9-28c0-7014-8000-000000000014', 3, 1, 7425, 'failed',    '2026-03-20 10:10+00')
ON CONFLICT (payment_uid) DO UPDATE
SET status = EXCLUDED.status;
ROLLBACK;
""")

# ------------------------------------------------------------------ part 5
S4 = """Sync a summary table from a query with one `MERGE`. It inserts the missing rows, updates the wrong rows and deletes the rows that are gone.

The app keeps `merchant_month_totals`: one row for each shop and month, with the sum of its succeeded payments in cents (`gross_minor`) and their count. A nightly job computes the totals again and corrects the table. ON CONFLICT can insert and update, but it cannot delete. MERGE can do all three:

```sql
MERGE INTO merchant_month_totals AS t
USING (SELECT merchant_id, date '2026-02-01' AS month,
              sum(amount_minor) AS gross_minor, count(*) AS payment_count
       FROM payments
       WHERE status = 'succeeded' AND created_at >= '2026-02-01' AND created_at < '2026-03-01'
       GROUP BY merchant_id) AS s
ON t.merchant_id = s.merchant_id AND t.month = s.month
WHEN MATCHED AND (t.gross_minor, t.payment_count) IS DISTINCT FROM (s.gross_minor, s.payment_count) THEN
    UPDATE SET gross_minor = s.gross_minor, payment_count = s.payment_count
WHEN NOT MATCHED THEN
    INSERT VALUES (s.merchant_id, s.month, s.gross_minor, s.payment_count)
WHEN NOT MATCHED BY SOURCE AND t.month = date '2026-02-01' THEN
    DELETE;
```

The query after `USING` is the source: the February totals, one row for each shop. MERGE joins the target to the source on the `ON` condition and puts each row in one class:

- MATCHED: in the target and in the source.
- NOT MATCHED: in the source only.
- NOT MATCHED BY SOURCE: in the target only. This class came in PostgreSQL 17.

The first `WHEN` whose class and condition fit decides the action. A matched row whose numbers are already right fits no clause, so MERGE leaves it alone.

In the box, the MERGE updated shop 1 from 6120 to 8620, deleted shop 2 (its payment failed later) and inserted shop 3 with 275. Shops 4 and 7 were right, so they did not change.

Look at the condition on the DELETE. The source holds February only, so each January row is also NOT MATCHED BY SOURCE. Without `AND t.month = ...`, the second MERGE of the box deleted the two January rows. `RETURNING merge_action()` shows the action of each row.

Next action: run the box, and predict the rows that the second MERGE deletes."""


def merge_wide():
    s = Svg(700, 300, "Target rows on the left, source rows in the middle, and the action on the right. Shop 1 is in "
                      "both and different: UPDATE. Shops 4 and 7 are in both and equal: no change. Shop 3 is in the "
                      "source only: INSERT. Shop 2 is in the target only: DELETE. The January rows of shops 1 and 4 "
                      "are in the target only too: DELETE, if the month test is missing.")
    s.text(120, 20, "target: the table", "cap mute")
    s.text(390, 20, "source: February", "cap mute")
    s.text(600, 20, "action", "cap mute")
    rows = [("shop 1, Feb: 6120", "shop 1, Feb: 8620", "UPDATE", "lilac"),
            ("shops 4, 7, Feb", "shops 4, 7, Feb", "equal: no change", "lilac"),
            (None, "shop 3, Feb: 275", "INSERT", None),
            ("shop 2, Feb: 3400", None, "DELETE", "lilac"),
            ("shops 1, 4, Jan", None, "DELETE if no month test", "acc")]
    for i, (t, src, act, hue) in enumerate(rows):
        y = 34 + i * 52
        if t:
            s.card(20, y, 200, 40, t, hue)
        if src:
            s.card(290, y, 200, 40, src, "peach")
        if t and src:
            s.line(224, y + 20, 286, y + 20, "ln-b")
        s.text(598, y + 25, act, "cap")
    return s.svg()


def merge_phone():
    s = Svg(340, 420, "Five rows of the MERGE. Shop 1 in both and different: UPDATE. Shops 4 and 7 equal: no change. "
                      "Shop 3 in the source only: INSERT. Shop 2 in the target only: DELETE. The January rows in the "
                      "target only: DELETE, if the month test is missing.")
    s.text(90, 16, "target", "cap mute")
    s.text(255, 16, "source", "cap mute")
    rows = [("shop 1, Feb: 6120", "shop 1: 8620", "UPDATE", "lilac"),
            ("shops 4, 7, Feb", "shops 4, 7", "equal: no change", "lilac"),
            (None, "shop 3: 275", "INSERT", None),
            ("shop 2, Feb: 3400", None, "DELETE", "lilac"),
            ("shops 1, 4, Jan", None, "DELETE if no month test", "acc")]
    for i, (t, src, act, hue) in enumerate(rows):
        y = 26 + i * 78
        if t:
            s.card(6, y, 168, 38, t, hue)
        if src:
            s.card(194, y, 140, 38, src, "peach")
        if t and src:
            s.line(176, y + 19, 192, y + 19, "ln-b")
        s.text(170, y + 60, act, "cap")
    return s.svg()


FIG4 = figure(
    "MERGE puts each row in a class, and January is in the third class too",
    "The rows of the first MERGE of the box. A dotted line joins a target row to its source row.",
    merge_wide(), merge_phone(),
    "The first MERGE of the box on the test Mac returned UPDATE 1, DELETE 2 and INSERT 3. The second MERGE, with no month test, deleted the two January rows.")

TRY4 = psql("psql, database course", r"""
\pset null '∅'
BEGIN;
CREATE TABLE merchant_month_totals (
    merchant_id    bigint NOT NULL REFERENCES merchants,
    month          date   NOT NULL,
    gross_minor    bigint NOT NULL,
    payment_count  int    NOT NULL,
    PRIMARY KEY (merchant_id, month)
);
INSERT INTO merchant_month_totals VALUES
    (1, '2026-01-01',   4250, 1), (4, '2026-01-01', 129900, 1),
    (1, '2026-02-01',   6120, 1),     -- payment 11 came after the last run
    (2, '2026-02-01',   3400, 1),     -- payment 10 failed later
    (4, '2026-02-01',  54999, 1),
    (7, '2026-02-01',   1450, 1);     -- merchant 3 has no February row yet

MERGE INTO merchant_month_totals AS t
USING (SELECT merchant_id, date '2026-02-01' AS month,
              sum(amount_minor) AS gross_minor, count(*) AS payment_count
       FROM payments
       WHERE status = 'succeeded'
         AND created_at >= '2026-02-01' AND created_at < '2026-03-01'
       GROUP BY merchant_id) AS s
ON t.merchant_id = s.merchant_id AND t.month = s.month
WHEN MATCHED AND (t.gross_minor, t.payment_count) IS DISTINCT FROM (s.gross_minor, s.payment_count) THEN
    UPDATE SET gross_minor = s.gross_minor, payment_count = s.payment_count
WHEN NOT MATCHED THEN
    INSERT (merchant_id, month, gross_minor, payment_count)
    VALUES (s.merchant_id, s.month, s.gross_minor, s.payment_count)
WHEN NOT MATCHED BY SOURCE AND t.month = date '2026-02-01' THEN
    DELETE
RETURNING merge_action() AS action, t.merchant_id, t.month,
          old.gross_minor AS old_gross, new.gross_minor AS new_gross;

SELECT * FROM merchant_month_totals ORDER BY month, merchant_id;

-- the same MERGE without "AND t.month = ..." on the DELETE branch
MERGE INTO merchant_month_totals AS t
USING (SELECT merchant_id, date '2026-02-01' AS month,
              sum(amount_minor) AS gross_minor, count(*) AS payment_count
       FROM payments
       WHERE status = 'succeeded'
         AND created_at >= '2026-02-01' AND created_at < '2026-03-01'
       GROUP BY merchant_id) AS s
ON t.merchant_id = s.merchant_id AND t.month = s.month
WHEN NOT MATCHED BY SOURCE THEN
    DELETE
RETURNING merge_action() AS action, t.merchant_id, t.month;
ROLLBACK;
""")

# ------------------------------------------------------------------ part 6
S5 = """Use MERGE for one job at a time, and use ON CONFLICT for messages that can arrive together. Two MERGEs of the same new key can fail with 23505.

MERGE puts each row in its class from the data that it can see when it starts. An uncommitted insert of another session is not visible, so the row is NOT MATCHED, and MERGE chooses INSERT. Nothing in MERGE then waits and looks again.

The box shows it with two sessions and the totals table. Each session merges the row of shop 3 for February, which is not in the table yet:

1. Session A runs the MERGE in an open transaction. It inserts the row: `MERGE 1`.
2. Session B runs the same MERGE. It also chooses INSERT, and its insert waits on the primary key for A.
3. A commits. On the test Mac, B then failed after 1.5 seconds with `duplicate key value violates unique constraint "merchant_month_totals_pkey"`, SQLSTATE 23505.

The second half of the box runs the same race with `INSERT ... ON CONFLICT (merchant_id, month) DO UPDATE`. B waited again for A. Then B took the update branch and printed `INSERT 0 1`, SQLSTATE 00000. The table held one row for shop 3, with 275.

The difference is the place of the decision. ON CONFLICT asks the unique index in the same step as the write, so it sees an uncommitted entry and waits for its result. MERGE decides before the write. The PostgreSQL docs of MERGE point to `INSERT ... ON CONFLICT` for this case, because it can run an UPDATE when a concurrent INSERT occurs.

So each tool has its writer:

- Messages from a queue, more than one worker: `INSERT ... ON CONFLICT`.
- A nightly job that syncs a table from a source, one run at a time: `MERGE`.
- A MERGE that two runs can start together: take a lock first, or catch 23505 and run the job again.

Next action: run the race in two terminals, and compare the two results of B."""


def race(merge):
    def draw(s, x, y):
        s.card(x + 10, y, 140, 34, "Session A", "sky")
        s.card(x + 170, y, 140, 34, "Session B", "sky")
        word = "MERGE: INSERT" if merge else "INSERT"
        s.text(x + 80, y + 58, word, "cap")
        s.text(x + 240, y + 80, word, "cap")
        s.text(x + 240, y + 100, "waits for A", "cap sm mute")
        s.text(x + 80, y + 124, "COMMIT", "cap")
        if merge:
            s.card(x + 170, y + 136, 140, 34, "ERROR 23505", "acc")
        else:
            s.card(x + 170, y + 136, 140, 34, "update: 1 row", "mint")
    return draw


L5 = ("Two versions of one race on the row of shop 3 for February. In both, session A inserts and session B waits for "
      "A, and then A commits. With MERGE, B fails with the error 23505. With INSERT ON CONFLICT, B takes the update "
      "branch and changes one row.")
FIG5 = figure(
    "Two MERGEs of a new key collide, and ON CONFLICT waits, then updates",
    "The same race in two versions, from the top to the bottom. The last card is the result of session B.",
    compare(L5, 180, ("MERGE", race(True)), ("INSERT ... ON CONFLICT", race(False))),
    compare(L5, 180, ("MERGE", race(True)), ("INSERT ... ON CONFLICT", race(False)), wide=False),
    "Runs of the box on the test Mac: B waited 1.5 seconds in each race, until A committed.")

MERGE_RACE = """MERGE INTO merchant_month_totals AS t
USING (VALUES (3, date '2026-02-01', 275, 1)) AS s (merchant_id, month, gross_minor, payment_count)
ON t.merchant_id = s.merchant_id AND t.month = s.month
WHEN MATCHED THEN
    UPDATE SET gross_minor = s.gross_minor, payment_count = s.payment_count
WHEN NOT MATCHED THEN
    INSERT VALUES (s.merchant_id, s.month, s.gross_minor, s.payment_count);"""
UPSERT_RACE = """INSERT INTO merchant_month_totals VALUES (3, date '2026-02-01', 275, 1)
ON CONFLICT (merchant_id, month) DO UPDATE
SET gross_minor = EXCLUDED.gross_minor, payment_count = EXCLUDED.payment_count;"""
TRY5 = psql("psql, two sessions on database course", f"""
-- A: a table that both sessions see
CREATE TABLE merchant_month_totals (
    merchant_id    bigint NOT NULL REFERENCES merchants,
    month          date   NOT NULL,
    gross_minor    bigint NOT NULL,
    payment_count  int    NOT NULL,
    PRIMARY KEY (merchant_id, month)
);

-- part 1: two MERGEs
-- A
BEGIN;
{MERGE_RACE}
-- B (it waits)
{MERGE_RACE}
-- A
COMMIT;
-- B
\\echo :SQLSTATE
-- A
DELETE FROM merchant_month_totals;

-- part 2: two upserts
-- A
BEGIN;
{UPSERT_RACE}
-- B (it waits)
{UPSERT_RACE}
-- A
COMMIT;
-- B
\\echo :SQLSTATE
SELECT * FROM merchant_month_totals;
DROP TABLE merchant_month_totals;
""")

INGEST_SOLUTION = f"{lab}/solution/resources/sfz/sql/l09/ingest_payment.sql"
TWO = f"From the `labs` folder, open psql in two terminals: `{PSQL}`. Call them A and B."

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-09",
 "format": 2,
 "title": "JSONB, upserts and MERGE",
 "minutes": 75,
 "goal": "By the end, you can query a JSON document with the right types and find it fast with a GIN index. You can also store a message that arrives twice exactly once, and sync a table of totals with one MERGE.",
 "before": [
  {"id": "found-03", "idea": "A client that gets no reply sends the request again, so the server can get one request two times."},
  {"id": "sql-01", "idea": "A `UNIQUE` constraint on an idempotency key lets the database reject a second copy of a payment."}
 ],
 "warmup": {
  "q": "Two sessions get the same payment message. Each runs `SELECT count(*) ... WHERE payment_uid = ?` in an open transaction, gets 0, and then runs a plain INSERT. `payment_uid` is `UNIQUE`. What occurs?",
  "options": ["The second SELECT waits for the first INSERT to commit, then sees the new row and skips its own insert",
              "The second INSERT waits for the first session, then fails with SQLSTATE 23505",
              "The two inserts succeed, because each check found 0",
              "PostgreSQL joins the two inserts into one row"],
  "answer": 1,
  "why": "On the test Mac, the two SELECTs counted 0, because a SELECT does not see an uncommitted row and does not wait for it. The unique index sees it. B's INSERT waited about 1.5 seconds, until A committed, and then failed with `duplicate key value violates unique constraint`, SQLSTATE 23505. Part 3 plays the race."
 },
 "sections": [
  {"h": "jsonb: a document with types inside", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: JSON types", "url": PG + "datatype-json.html", "kind": "docs"},
            {"title": "PostgreSQL 18: JSON functions and operators", "url": PG + "functions-json.html", "kind": "docs"}],
   "try": {"title": "Inside a document, and the text trap", "minutes": 4,
    "steps": [f"From the `labs` folder, start PostgreSQL 18: `{UP}`.",
              f"Open psql on the database `course`: `{PSQL}`.",
              "Run the box. Compare the two types, then the two counts.",
              "Read the error of the last statement: the document is cut off."],
    "code": TRY0,
    "expect": "```text\n arrow | double_arrow | arrow_type | double_arrow_type\n-------+--------------+------------+-------------------\n 91    | 91           | jsonb      | text\n\n compared_as_text | compared_as_int\n------------------+-----------------\n               14 |               8\n```\n\nThe containment query returns payments 3, 15 and 18. `json` gives back `{\"b\": 1, \"a\": 2, \"a\": 3}`, and `jsonb` gives `{\"a\": 3, \"b\": 1}`. The last statement fails:\n\n```text\nERROR:  invalid input syntax for type json\nDETAIL:  The input string ended unexpectedly.\n```"}},
  {"h": "A GIN index finds 478 documents out of a million", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: jsonb indexing", "url": PG + "datatype-json.html#JSON-INDEXING", "kind": "docs"},
            {"title": "PostgreSQL 18: GIN indexes", "url": PG + "gin.html", "kind": "docs"}],
   "try": {"title": "478 rows out of a million", "minutes": 5,
    "steps": ["Load the large data set, if it is not there: `docker compose -f env/postgres.yml exec db psql -U sfz -d course -f /seed/load-big.sql`. It takes under a minute.",
              f"Open psql: `{PSQL}`. Run the box. The index build takes about half a second.",
              "Compare the `Buffers` line of the three plans.",
              "The third query asks the same question as the second. Find why it reads each page."],
    "code": TRY1,
    "expect": "Trimmed, from one run on the test Mac:\n\n```text\n Gather (actual time=38.4..41.1 rows=478.00 loops=1)\n   Buffers: shared read=23818\n   ->  Parallel Seq Scan on payments\n         Filter: (metadata @> '{\"injected_dup\": true}'::jsonb)\n\n Bitmap Heap Scan on payments (actual time=0.032..0.115 rows=478.00 loops=1)\n   Recheck Cond: (metadata @> '{\"injected_dup\": true}'::jsonb)\n   Heap Blocks: exact=14\n   Buffers: shared hit=17\n   ->  Bitmap Index Scan on payments_metadata_gin\n\n Gather (actual time=27.0..29.5 rows=478.00 loops=1)\n   Buffers: shared hit=470 read=23348\n   ->  Parallel Seq Scan on payments\n         Filter: ((metadata ->> 'injected_dup'::text) = 'true'::text)\n```\n\nThe sizes are `8856 kB` for the index and `186 MB` for the table. Your times and the split of `hit` and `read` can be different. The page totals are the same."}},
  {"h": "Check, then insert: one message stored twice", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: INSERT, the ON CONFLICT clause", "url": PG + "sql-insert.html#SQL-ON-CONFLICT", "kind": "docs"}],
   "try": {"title": "Race two inserts", "minutes": 5,
    "steps": [TWO,
              "Run part 1, and change terminals at each comment. B's INSERT waits until A commits. Read what B prints.",
              "Run part 2 in the same way. Read what B's INSERT returns after A's COMMIT."],
    "code": TRY2,
    "expect": "In part 1, the two counts are 0, and B's INSERT waits. After A's COMMIT:\n\n```text\nERROR:  duplicate key value violates unique constraint \"payments_payment_uid_key\"\nDETAIL:  Key (payment_uid)=(019f1d1f-0500-7000-8000-0000000a0001) already exists.\n23505\n```\n\nIn part 2, A's INSERT returns one row, and B's INSERT waits. After A's COMMIT, B prints:\n\n```text\n payment_id\n------------\n(0 rows)\n\nINSERT 0 0\n```\n\nThe last SELECT shows one pending payment. On a new database, its `payment_id` was 40: part 1 took 38 and 39 from the sequence. Each part deletes the payment again."}},
  {"h": "ON CONFLICT DO UPDATE: a guard for late messages", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: INSERT, the ON CONFLICT clause", "url": PG + "sql-insert.html#SQL-ON-CONFLICT", "kind": "docs"},
            {"title": "PostgreSQL 18 release notes: RETURNING old and new", "url": PG + "release-18.html", "kind": "docs"}],
   "try": {"title": "Capture, repeat, late message, new payment", "minutes": 4,
    "steps": [f"Open psql: `{PSQL}`. The first line makes psql print NULL as ∅.",
              "Run the box one statement at a time. Predict each result first.",
              "Statement 5 fails on purpose. The ROLLBACK at the end undoes the full box."],
    "code": TRY3,
    "expect": "```text\n payment_id | old_status | new_status\n------------+------------+------------\n         20 | pending    | succeeded\n(1 row)\n\n payment_id | old_status | new_status\n------------+------------+------------\n(0 rows)\n\n payment_id | old_status | new_status\n------------+------------+------------\n         20 | succeeded  | pending\n(1 row)\n\n payment_id | old_status | new_status\n------------+------------+------------\n         45 | ∅          | pending\n(1 row)\n\nERROR:  ON CONFLICT DO UPDATE command cannot affect row a second time\n```\n\nStatement 3 has no guard, so a late message moved a finished payment back. The id 45 is from a new database after the box of part 3: statements 1 to 3 also took numbers from the sequence. Your id can be different."}},
  {"h": "MERGE: insert, update and delete in one statement", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: MERGE", "url": PG + "sql-merge.html", "kind": "docs"}],
   "try": {"title": "Sync the February totals", "minutes": 5,
    "steps": [f"Open psql: `{PSQL}`.",
              "Run the box up to the SELECT. Read the three actions and the six rows.",
              "Write the rows that you expect the second MERGE to delete. Then run it."],
    "code": TRY4,
    "expect": "```text\n action | merchant_id |   month    | old_gross | new_gross\n--------+-------------+------------+-----------+-----------\n UPDATE |           1 | 2026-02-01 |      6120 |      8620\n DELETE |           2 | 2026-02-01 |      3400 |         ∅\n INSERT |           3 | 2026-02-01 |         ∅ |       275\n(3 rows)\n\nMERGE 3\n```\n\nThe SELECT shows the two January rows and four February rows. The second MERGE returns `DELETE | 1 | 2026-01-01` and `DELETE | 4 | 2026-01-01`, then `MERGE 2`. The ROLLBACK removes the table again."}},
  {"h": "MERGE in a race, and where ON CONFLICT wins", "body": S5, "figure": FIG5,
   "refs": [{"title": "PostgreSQL 18: MERGE (Notes)", "url": PG + "sql-merge.html", "kind": "docs"},
            {"title": "PostgreSQL 18: INSERT, the ON CONFLICT clause", "url": PG + "sql-insert.html#SQL-ON-CONFLICT", "kind": "docs"}],
   "try": {"title": "Race two MERGEs, then two upserts", "minutes": 5,
    "steps": [TWO,
              "In A, create the table. Run part 1, and change terminals at each comment. Read what B prints.",
              "Run part 2 in the same way. Compare the result of B with part 1."],
    "code": TRY5,
    "expect": "Part 1, in B after A's COMMIT:\n\n```text\nERROR:  duplicate key value violates unique constraint \"merchant_month_totals_pkey\"\nDETAIL:  Key (merchant_id, month)=(3, 2026-02-01) already exists.\n23505\n```\n\nPart 2, in B after A's COMMIT: `INSERT 0 1`, then `00000`. The SELECT shows one row: `3 | 2026-02-01 | 275 | 1`."}}
 ],
 "analogy": "Picture the coffee counter again, with its rail of order slips. A customer who hears nothing orders again, so slip 17 comes in two times. Two baristas each look along the rail for slip 17, see none yet, and each make the latte: one coffee, paid two times.\n\nNow give the rail one hook for each order number. The second slip 17 finds the hook taken, and that barista waits to see if the first slip stays. If it stays, the barista throws the copy away. The hook is the unique index, the order number is `payment_uid`, and the barista who throws the copy away is `ON CONFLICT DO NOTHING`.\n\nThe picture breaks on speed. One rail serves one barista at a time. PostgreSQL lets inserts of different uids go through together, and only inserts of the same uid wait for each other.",
 "in_your_world": "You meet each tool of this lesson in a payments service. A Kafka consumer or an SQS worker gets each message at least once. So its insert needs `ON CONFLICT` on the idempotency key, and it commits to the database before it acknowledges the batch. A provider webhook that sends `payment.succeeded` after `payment.pending` needs the forward-only guard. A nightly job that rebuilds a reporting table is a MERGE. A fraud or risk payload that changes shape each month is a `jsonb` column with a GIN index.",
 "mistake": "The usual mistake is a SELECT before the INSERT in the application, \"to be safe\". Each test passes, because a test sends one message at a time. In production, two workers check at the same moment, and with no unique index the payment is stored two times. With the index, one worker gets 23505 and its full batch rolls back. The fix is one statement: `INSERT ... ON CONFLICT (payment_uid) DO NOTHING RETURNING payment_id`, and no SELECT.",
 "compare": {
  "title": "Three ways to write a row that can already exist",
  "head": ["", "ON CONFLICT DO NOTHING", "ON CONFLICT DO UPDATE ... WHERE", "MERGE"],
  "rows": [["Inserts a new row", "Yes", "Yes", "Yes"],
           ["Updates an existing row", "No", "Yes, if the WHERE is true", "Yes"],
           ["Deletes a row", "No", "No", "Yes, NOT MATCHED BY SOURCE"],
           ["Two sessions, same new key", "B waits, then skips", "B waits, then updates", "B waits, then fails with 23505"],
           ["Use it for", "Repeated messages", "Messages that carry news", "One sync job at a time"]],
  "note": "Each line comes from a box of this lesson on the test Mac, PostgreSQL 18.7."
 },
 "worked": {
  "title": "Store a batch of messages with repeats in one statement",
  "steps": [
   {"say": "A worker reads a batch of messages into the temporary table `inbound`. The batch has the uid of payment 20 two times (pending, then succeeded) and a new uid two times. The plain upsert fails, because one statement cannot change one row two times.", "lang": "text",
    "code": "INSERT ... SELECT * FROM inbound ON CONFLICT (payment_uid) DO UPDATE ...\nERROR:  ON CONFLICT DO UPDATE command cannot affect row a second time\nHINT:  Ensure that no rows proposed for insertion within the same command have duplicate constrained values."},
   {"say": "Keep one message for each uid with `DISTINCT ON`, the tool of the lesson on LATERAL joins and top-N per group. The sort puts a final status before `pending`, because `false` sorts before `true`.", "lang": "sql",
    "code": "INSERT INTO payments AS p (payment_uid, card_id, merchant_id, amount_minor, status, created_at)\nSELECT DISTINCT ON (payment_uid) *\nFROM inbound\nORDER BY payment_uid, status = 'pending'\nON CONFLICT (payment_uid) DO UPDATE SET status = EXCLUDED.status\nWHERE p.status = 'pending' AND EXCLUDED.status <> 'pending'\nRETURNING p.payment_id, old.status AS old_status, new.status AS new_status;"},
   {"say": "Read the result. On the test Mac, payment 20 moved from pending to succeeded, and the new uid became one new payment. The two repeats left no trace.", "lang": "text",
    "code": " payment_id | old_status | new_status\n------------+------------+------------\n         20 | pending    | succeeded\n         53 | ∅          | pending\n(2 rows)\n\nINSERT 0 2"},
   {"say": "Commit to the database first, and acknowledge the batch to the queue second. If the worker dies between the two, the queue sends the batch again, and each message in it hits ON CONFLICT and changes nothing.", "lang": "kotlin",
    "code": "conn.commit()             // the payments are durable\nconsumer.commitSync()     // only now: the batch is done\n// a crash between the two lines: the batch comes back, and the upsert skips each row"}
  ]
 },
 "lab": {
  "title": "The fraud list, a safe ingest and the monthly MERGE",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l09/risky_payments.sql",
            f"{lab}/main/resources/sfz/sql/l09/ingest_payment.sql",
            f"{lab}/main/resources/sfz/sql/l09/settle_month.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 7 of the 8 tests failed. The test that passed sends one message two times, one after the other.",
   "Fix `risky_payments.sql`: compare the score as a number, and find the rule `velocity` with containment.",
   "Rewrite `ingest_payment.sql` as one `INSERT ... ON CONFLICT` with the forward-only guard. One test runs it in two sessions at the same moment.",
   "Fix `settle_month.sql`: change only the March rows that are wrong, missing or gone, and no other month.",
   "Run the tests until all 8 pass. Each exercise has a second test that adds rows first, such as a rule named `velocity_hourly`."
  ],
  "hints": [
   "A document with no score gives NULL for the cast. NULL is not `>= 50`, and it is not an error.",
   "Return `p.payment_id, old.status AS old_status, new.status AS new_status`. A skipped row returns nothing.",
   "Add an `IS DISTINCT FROM` test to `WHEN MATCHED`, and `AND t.month = date '2026-03-01'` to `WHEN NOT MATCHED BY SOURCE`."
  ],
  "done_when": "All 8 tests in `JsonbUpsertMergeTest` pass."
 },
 "drill": {
  "title": "The ingest statement, from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write the statement that stores the messages of the table `inbound`. A new uid is inserted, and a final status moves a pending payment. A repeat and a late `pending` change nothing. The statement returns one row for each change. Then compare it with the answer.",
  "answer": sql(INGEST_SOLUTION)
 },
 "recap": [
  "`->>` returns text and text compares character by character, so cast a number before you compare it, and ask with `@>`.",
  "A GIN index on a `jsonb` column serves `@>`, and it read 17 pages in place of 23,818 for 478 rows.",
  "A SELECT before an INSERT can be out of date, and `ON CONFLICT DO NOTHING` lets the unique index decide.",
  "`ON CONFLICT DO UPDATE` with a `WHERE` guard moves a payment forward only, and `RETURNING old, new` says what changed.",
  "MERGE inserts, updates and deletes from one source, and the DELETE branch needs its own month test.",
  "Two MERGEs of the same new key fail with 23505, so messages that can arrive together go through ON CONFLICT."
 ],
 "quiz": [
  {"q": "A fraud report uses `WHERE metadata -> 'risk' ->> 'score' >= '70'`. On the lab data, 4 payments score 70 or more. How many rows does the report return?",
   "options": ["4, the same rows as a numeric test", "6, because the scores 8 and 9 come in too",
               "37, because each text sorts after a number", "None: text and a number cannot be compared"],
   "answer": 1,
   "why": "On the test Mac, it returned 6: payments 3, 15, 18 and 31, and also 2 (score 8) and 21 (score 9). `->>` returns text, and `'8'` sorts after `'7'`. A cast, `(metadata -> 'risk' ->> 'score')::int >= 70`, returned 4. So did the jsonb form, `metadata -> 'risk' -> 'score' >= '70'`."},
  {"q": "The table has a GIN index on `metadata`. Which condition can the index serve?",
   "options": ["`metadata ->> 'channel' = 'pos'`", "`(metadata -> 'risk' ->> 'score')::int > 90`",
               "`metadata::text LIKE '%pos%'`", "`metadata @> '{\"channel\": \"pos\"}'`"],
   "answer": 3,
   "why": "A GIN index on a `jsonb` column serves the `jsonb` operators, such as `@>`, `?` and `@?`. The other three turn the column into text or a number first, and the index holds no entries for those. In the box, the `->>` form read all 23,818 pages while the index was there."},
  {"q": "Session A runs `INSERT ... ON CONFLICT (payment_uid) DO NOTHING RETURNING payment_id` for a new uid, and it does not commit yet. Session B runs the same statement. What does B see?",
   "options": ["B waits, and after A's COMMIT it returns 0 rows and no error", "B returns 0 rows at once, because the new row of A is already in the unique index",
               "B inserts a second row, because A did not commit", "B fails with a duplicate key error after A's COMMIT"],
   "answer": 0,
   "why": "B finds A's uncommitted entry in the unique index, so it waits for A. On the test Mac, it waited about 1.5 seconds. After the COMMIT, B took the DO NOTHING branch: `INSERT 0 0`. If A rolls back, B inserts the row. The duplicate key error is the result of a plain INSERT."},
  {"q": "A nightly MERGE syncs the March totals with `WHEN NOT MATCHED BY SOURCE THEN DELETE` and no other condition. The table holds January, February and March. What does it delete?",
   "options": ["The March rows with no March payments only", "Nothing, because NOT MATCHED BY SOURCE needs a condition on the month before it runs at all",
               "Each January and February row, and the March rows with no March payments", "The rows of shops with no payments at all"],
   "answer": 2,
   "why": "The source holds March only, so each January and February row has no partner and is NOT MATCHED BY SOURCE. In the box, the same MERGE for February deleted the two January rows. Add `AND t.month = date '2026-03-01'` to the clause."},
  {"q": "A batch has some uids more than once, and the upsert fails with \"cannot affect row a second time\". Which query keeps one row for each uid, the one that arrived last?",
   "options": ["`SELECT DISTINCT payment_uid, status, received_at FROM batch`",
               "`SELECT DISTINCT ON (payment_uid) * FROM batch ORDER BY payment_uid, received_at DESC`",
               "`SELECT payment_uid, max(status) AS status, max(received_at) AS received_at FROM batch GROUP BY payment_uid`",
               "`SELECT * FROM batch ORDER BY received_at DESC LIMIT 1`"],
   "answer": 1,
   "why": "`DISTINCT ON (payment_uid)` keeps the first row of each uid in the ORDER BY order, here the latest, as in the lesson on top-N per group. Plain DISTINCT keeps rows whose status differs. `max()` of each column mixes values of different rows. `LIMIT 1` keeps one row for the full batch.",
   "from": "sql-08"}
 ],
 "terms": [
  {"term": "jsonb", "plain": "The PostgreSQL type for a JSON document: checked when stored, and kept as a tree of keys and values."},
  {"term": "Containment (@>)", "plain": "The test of whether one JSON document holds another one, with the same nesting."},
  {"term": "GIN index", "plain": "An inverted index: for each key and value, the list of rows that contain it."},
  {"term": "Idempotency key", "plain": "A unique id that the sender puts on a request, so the receiver can tell a repeat from a new request."},
  {"term": "Upsert", "plain": "An insert that becomes an update when a row with the same key exists."},
  {"term": "EXCLUDED", "plain": "In ON CONFLICT DO UPDATE, the row that the INSERT proposed."},
  {"term": "MERGE", "plain": "A statement that joins a table to a source and inserts, updates or deletes each row by its class."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to replace `INSERT ... ON CONFLICT` in the payment consumer with MERGE, \"because MERGE is the SQL standard and can also delete\". Explain what changes when two copies of a message arrive at the same moment, and what you suggest.",
  "answer": "MERGE decides MATCHED or NOT MATCHED from the rows that it can see when it starts. An uncommitted insert of the other worker is not visible, so both MERGEs choose INSERT, and the second fails on the unique index with 23505. In our box, B waited for A and then failed. ON CONFLICT asks the unique index in the same step as the write, so B waits and then takes the DO NOTHING or DO UPDATE branch with no error. I suggest that the consumer keeps ON CONFLICT with the forward-only guard, and that MERGE stays in the nightly job that runs once at a time."
 },
 "deeper": {
  "minutes": 10,
  "body": "Before PostgreSQL 18, `RETURNING` had no `old`, and people told an insert from an update with `RETURNING (xmax = 0) AS inserted`. `xmax` is a system column that records the transaction that replaced a row, so a new row has 0 there. On the test Mac, an upsert of payment 20 and a new uid returned `f` and `t`. It works, but it uses an internal detail. On PostgreSQL 18, use `old`.\n\n`ON CONFLICT DO UPDATE` locks the row that it updates. So upserts of one key from many sessions wait in a line, one after the other. That is correct for a capture that races its own repeat. It also means that one busy key, such as a counter row that each request upserts, becomes a queue.\n\nPostgreSQL 17 added the SQL standard JSON functions. `JSON_TABLE` turns a document into rows with typed columns:\n\n```sql\nSELECT p.payment_id, r.rule\nFROM payments p,\n     JSON_TABLE(p.metadata, '$.risk.rules[*]' COLUMNS (rule text PATH '$')) AS r\nORDER BY p.payment_id;\n-- 3 velocity, 8 geo_mismatch, 15 velocity, 18 velocity, 31 geo_mismatch\n```\n\nThe jsonpath language in `'$.risk.rules[*]'` also works with `@?`: `metadata @? '$.risk.score ? (@ > 50)'` counted the same 8 payments as the cast, and a GIN index can serve it.\n\nA GIN index has a second operator class. `USING gin (metadata jsonb_path_ops)` was 4568 kB on the big table, about half of the default 8856 kB. It serves `@>`, `@?` and `@@`, and not the operators that ask if a key exists."
 },
 "sources": [
  {"title": "PostgreSQL 18: INSERT (ON CONFLICT)", "url": PG + "sql-insert.html"},
  {"title": "PostgreSQL 18: MERGE", "url": PG + "sql-merge.html"},
  {"title": "PostgreSQL 18: JSON types and jsonb indexing", "url": PG + "datatype-json.html"},
  {"title": "PostgreSQL 18: GIN indexes", "url": PG + "gin.html"},
  {"title": "PostgreSQL 18 release notes", "url": PG + "release-18.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/sql09_stage.py)
from sql09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
