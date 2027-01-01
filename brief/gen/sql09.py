"""Lesson sql-09, the page of the film "One safe step in the database" (brief/FILM.md). Run: python3 brief/gen/sql09.py

The running example is the one of the film: the database `messages` (labs/env/postgres/messages.sql), with one payment message that comes two times.
The lab, the drill and the quiz use the course database `course`. Each output is from a run with PostgreSQL 18 on Linux, 31 December 2026
(brief/runs/sql-09), or from arithmetic, or from a source that the text names.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import sql09_figs as F
from sql09_parts import ANALOGY, sections
from sql09_stage import STAGE

lab = "labs/sql/src"
PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
DB = "docker compose -f env/postgres.yml exec db psql -U sfz -d "
INGEST_SOLUTION = f"{lab}/solution/resources/sfz/sql/l09/ingest_payment.sql"


def sql(path):
    """An SQL file of the lab, read from disk, with its comment lines left out."""
    lines = (ROOT / path).read_text().splitlines()
    return {"lang": "postgresql", "title": path.split("/")[-1], "src": "\n".join(l for l in lines if not l.lstrip().startswith("--")).strip() + "\n"}


def psql(src):
    return {"lang": "postgresql", "title": "psql, database messages", "src": src.strip() + "\n"}


M = """'{"uid": 77, "amount": 450}'"""
TWO = f"Open a second terminal in the `labs` folder, with `{DB}messages`. Call the first one A, and the second one B."
TRIES = {
 "make": {"title": "Make the database, and play one worker", "minutes": 4,
  "steps": [f"Open a terminal in the `labs` folder. Start PostgreSQL 18 with `{UP}`.", f"Open the SQL console with `{DB}course`.", "Run the box. The file makes one million documents, so it takes some seconds."],
  "code": psql(f"""
CREATE DATABASE messages;
\\c messages
\\i /seed/messages.sql
SELECT count(*) FROM messages_loose WHERE uid = 77;
INSERT INTO messages_loose (uid, body) VALUES (77, {M});
SELECT count(*) FROM messages_loose WHERE uid = 77;
"""),
  "expect": "```text\n count \n-------\n     0\n\nINSERT 0 1\n count \n-------\n     1\n```\n\nIf the message comes again now, the check sees one row and stops. With one worker, the check is good."},
 "doc": {"title": "Open a document, and find 500 of a million", "minutes": 5,
  "steps": ["The first query shows the two arrows, and the trap with text.", "The next query has no index. Then the box makes one, and asks again.", "Compare the first `Buffers` line of both plans."],
  "code": psql("""
SELECT body -> 'risk' AS a_part, body -> 'risk' ->> 'score' AS a_text, '91' > '100' AS as_text, 91 > 100 AS as_number
FROM inbox WHERE id = 10;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM inbox WHERE body @> '{"repeat": true}';
CREATE INDEX inbox_body ON inbox USING gin (body);
VACUUM ANALYZE inbox;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM inbox WHERE body @> '{"repeat": true}';
"""),
  "expect": "```text\n   Buffers: shared hit=13794\n   Buffers: shared hit=507\n         Index Cond: (body @> '{\"repeat\": true}'::jsonb)\n```\n\nThe important lines of the two plans. If your line has `hit` and also `read`, add the two numbers. As text, 91 is larger than 100 (`t`), and as a number it is not (`f`). The score of your document can be another number, and then the first two columns are different."},
 "race": {"title": "Two workers, one message", "minutes": 4,
  "steps": [TWO, "Type the lines one by one, in the order of their numbers. Each line says A or B.", "Count the rows at the end."],
  "code": psql(f"""
TRUNCATE messages_loose;
SELECT count(*) FROM messages_loose WHERE uid = 77;                     -- 1. in A
SELECT count(*) FROM messages_loose WHERE uid = 77;                     -- 2. in B
INSERT INTO messages_loose (uid, body) VALUES (77, {M});   -- 3. in A
INSERT INTO messages_loose (uid, body) VALUES (77, {M});   -- 4. in B
SELECT count(*), sum((body ->> 'amount')::int) AS paid FROM messages_loose;
"""),
  "expect": "```text\n count | paid \n-------+------\n     2 |  900\n```\n\nBoth looks gave 0, and both writes worked. No line gave an error."},
 "one": {"title": "The same with a unique rule", "minutes": 5,
  "steps": ["The first four lines need only A. The second `INSERT` fails, the third one gives zero rows, and `TRUNCATE` makes the table empty.", "For the last five lines, use A and B as the numbers say. Line 3 waits until you type line 4."],
  "code": psql(f"""
INSERT INTO messages VALUES (77, {M});
INSERT INTO messages VALUES (77, {M});
INSERT INTO messages VALUES (77, {M}) ON CONFLICT (uid) DO NOTHING;
TRUNCATE messages;
BEGIN;                                                                                -- 1. in A
INSERT INTO messages VALUES (77, {M}) ON CONFLICT (uid) DO NOTHING;   -- 2. in A
-- 3. in B: the same INSERT as in line 2
COMMIT;                                                                               -- 4. in A
SELECT count(*) FROM messages;                                                        -- 5. in A
"""),
  "expect": "```text\nINSERT 0 1\nERROR:  duplicate key value violates unique constraint \"messages_pkey\"\nDETAIL:  Key (uid)=(77) already exists.\nINSERT 0 0\n```\n\nIn B, line 3 shows nothing at first. At the `COMMIT` of A, it shows `INSERT 0 0`. The last count is 1."},
 "forward": {"title": "Open, paid, and a late open", "minutes": 3,
  "steps": ["Guess the answer of the third statement.", "Run the box."],
  "code": psql("""
INSERT INTO payments AS p VALUES (77, 'open', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status WHERE p.status = 'open';
INSERT INTO payments AS p VALUES (77, 'paid', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status WHERE p.status = 'open';
INSERT INTO payments AS p VALUES (77, 'open', 450) ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status WHERE p.status = 'open';
SELECT * FROM payments;
"""),
  "expect": "```text\nINSERT 0 1\nINSERT 0 1\nINSERT 0 0\n uid | status | amount \n-----+--------+--------\n  77 | paid   |    450\n```\n\nThe late message changes nothing."},
 "merge": {"title": "Make the totals right", "minutes": 4,
  "steps": ["Look at both tables first. Say for each shop what must happen.", "Run the `MERGE`, and compare its answer with your list.", "Close console B with `\\q`. Then run the last two lines, which remove the database."],
  "code": psql("""
SELECT shop, sum(amount) AS total FROM sales GROUP BY shop ORDER BY shop;
SELECT * FROM totals ORDER BY shop;
MERGE INTO totals t USING (SELECT shop, sum(amount) AS total FROM sales GROUP BY shop) s ON t.shop = s.shop
WHEN MATCHED AND t.total <> s.total THEN UPDATE SET total = s.total
WHEN NOT MATCHED THEN INSERT VALUES (s.shop, s.total)
WHEN NOT MATCHED BY SOURCE THEN DELETE
RETURNING merge_action(), t.shop, t.total;
\\c course
DROP DATABASE messages;
"""),
  "expect": "```text\n merge_action |     shop     | total \n--------------+--------------+-------\n UPDATE       | Blue Cafe    |  1350\n DELETE       | Old Shop     |   300\n INSERT       | Corner Bikes |  7000\n(3 rows)\n\nMERGE 3\n```\n\nThe rows can come in another order. Book Corner is not in the list, because its total was right."},
}
REFS = {
 "insert": [{"title": "PostgreSQL 18: INSERT (ON CONFLICT)", "url": PG + "sql-insert.html", "kind": "docs"}],
 "json": [{"title": "PostgreSQL 18: JSON types and jsonb indexing", "url": PG + "datatype-json.html", "kind": "docs"}, {"title": "PostgreSQL 18: GIN indexes", "url": PG + "gin.html", "kind": "docs"}],
 "iso": [{"title": "PostgreSQL 18: Transaction isolation, Read Committed", "url": PG + "transaction-iso.html", "kind": "docs"}],
 "merge": [{"title": "PostgreSQL 18: MERGE", "url": PG + "sql-merge.html", "kind": "docs"}],
}
FIGS = {"gin": F.GIN, "race": F.RACE, "one": F.ONE}

L = {
 "id": "sql-09",
 "format": 2,
 "title": "JSONB, upserts and MERGE",
 "film": "sql-09",
 "terminal": {"dir": "labs"},
 "minutes": 65,
 "lead": "One payment message comes two times, within some milliseconds. Two workers look at the same moment, both see nothing, and the customer pays two times for one coffee.",
 "goal": "By the end, you can store a message as a document and find it quickly. You can also make sure that a message that comes two times is stored one time, and make a table right with one `MERGE`.",
 "before": [
  {"id": "found-03", "idea": "A client that gets no answer sends the request again. So a server can get one request two times."},
  {"id": "sql-02", "idea": "A `UNIQUE` rule or a primary key lets the database reject a second row with the same value."}
 ],
 "warmup": {
  "q": "A program asks the database if message 77 is there. The answer is no, so it inserts the message. Two workers run this program, and both get message 77 at the same moment. The table has no unique rule. What is in the table?",
  "options": ["One row, because the second worker sees the first row", "One row, because the database stops a copy", "Two rows, and one worker gets an error", "Two rows, and nobody gets an error"],
  "answer": 3,
  "why": "Both workers can look before one of them writes. Then both see no row, and both insert. Without a unique rule, two equal rows are normal for a database, so no error comes."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "You meet this in each program that receives messages or calls: payments, orders, mails. In Spring Data, it looks like `findById` and then `save`. Search for this pair, and look for a unique rule in the table. Stripe sends each event with an id, and it can send an event more than one time. Use such an id to stop copies. For news about one payment, use the number of the payment.",
 "mistake": "The usual mistake is a check in the program: first `SELECT`, and then `INSERT` if nothing was there. All tests are green, because a test sends one message after the other. With two workers, the answer of the look can be old when the write comes. Make the number unique in the table, and write with `ON CONFLICT (uid) DO NOTHING`. Then read the number of rows.",
 "compare": {
  "title": "The same message from two workers",
  "a": {"label": "Look, then write: two rows", "lang": "postgresql", "title": "no unique rule",
        "src": "SELECT count(*) FROM messages_loose\nWHERE uid = 77;              -- A: 0, B: 0\n\nINSERT INTO messages_loose (uid, body)\nVALUES (77, '{...}');        -- A: 1 row, B: 1 row\n\n-- 2 rows, 900 cents\n"},
  "b": {"label": "One step: one row", "lang": "postgresql", "title": "uid is the primary key",
        "src": "INSERT INTO messages\nVALUES (77, '{...}')\nON CONFLICT (uid) DO NOTHING;\n\n-- A: INSERT 0 1\n-- B: waits for A, then INSERT 0 0\n-- 1 row, 450 cents\n"},
  "note": "The left side needs two trips to the database, and the right side needs one. Only the right side is safe with two workers."
 },
 "worked": {
  "title": "From two payments to one safe step",
  "steps": [
   {"say": "Find the copies first. Each number that is there more than one time is a customer who paid too much.", "lang": "postgresql",
    "code": "SELECT uid, count(*) FROM messages_loose\nGROUP BY uid HAVING count(*) > 1;\n-- 77 | 2"},
   {"say": "Give the rule to the table. `uid` comes from the sender, and it is the same in each copy.", "lang": "postgresql",
    "code": "CREATE TABLE messages (uid int PRIMARY KEY, body jsonb NOT NULL);"},
   {"say": "Write in one step. No `SELECT` comes before it.", "lang": "postgresql",
    "code": "INSERT INTO messages VALUES (77, '{\"uid\": 77, \"amount\": 450}')\nON CONFLICT (uid) DO NOTHING;"},
   {"say": "Read the number of rows in the program. Do the work only for a new message, in the same transaction as the `INSERT`. Answer the sender in both cases.", "lang": "text",
    "code": "INSERT 0 1  ->  new: book the payment, answer \"ok\"\nINSERT 0 0  ->  a copy: only answer \"ok\""}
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
   "Fix `risky_payments.sql`: compare the score as a number, and find the rule `velocity` with `@>`.",
   "Rewrite `ingest_payment.sql` as one `INSERT ... ON CONFLICT` with the `WHERE` condition that lets a status go only forward. One test runs it in two sessions at the same moment.",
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
  "A look before a write can be old when the write comes. Two workers can pass the same check.",
  "Make the number of the sender unique in the table, because only the database sees all workers.",
  "`ON CONFLICT (uid) DO NOTHING` inserts or does nothing in one step. Zero rows mean that the message was here before.",
  "`DO UPDATE` with a condition lets a status go only forward, also when messages come in the wrong order.",
  "`jsonb` stores a document as it is, and a GIN index finds it with `@>`. `MERGE` is for one job that works alone."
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
   "why": "A GIN index on a `jsonb` column serves the `jsonb` operators, such as `@>`, `?` and `@?`. The other three turn the column into text or a number first, and the index holds no entries for those. In our run, the `->>` form read all 13,794 blocks while the index was there."},
  {"q": "Session A runs `INSERT ... ON CONFLICT (payment_uid) DO NOTHING RETURNING payment_id` for a new uid, and it does not commit yet. Session B runs the same statement. What does B see?",
   "options": ["B waits, and after A's COMMIT it returns 0 rows and no error", "B returns 0 rows at once, because the new row of A is already in the unique index",
               "B inserts a second row, because A did not commit", "B fails with a duplicate key error after A's COMMIT"],
   "answer": 0,
   "why": "B finds A's uncommitted entry in the unique index, so it waits for A. In our run, it waited one second. After the COMMIT, B took the DO NOTHING branch: `INSERT 0 0`. If A rolls back, B inserts the row. The duplicate key error is the result of a plain INSERT."},
  {"q": "The source of a nightly MERGE has only the March payments. The MERGE has `WHEN NOT MATCHED BY SOURCE THEN DELETE` and no other condition. The table holds January, February and March. What does it delete?",
   "options": ["The March rows with no March payments only", "Nothing, because NOT MATCHED BY SOURCE needs a condition on the month before it runs at all",
               "Each January and February row, and the March rows with no March payments", "The rows of shops with no payments at all"],
   "answer": 2,
   "why": "The source holds March only, so each January and February row has no partner and is NOT MATCHED BY SOURCE. Add `AND t.month = date '2026-03-01'` to the clause."},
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
  {"term": "jsonb", "plain": "The column type of PostgreSQL for a document with names and values."},
  {"term": "GIN index", "plain": "An index for documents: for each field and value, the list of rows that have it."},
  {"term": "Race condition", "plain": "A fault that depends on which of two workers is first."},
  {"term": "ON CONFLICT", "plain": "The part of an `INSERT` that says what to do when a unique value is there already."},
  {"term": "Upsert", "plain": "One statement that inserts a new row, or updates the one that is there."},
  {"term": "EXCLUDED", "plain": "In `DO UPDATE`, the row that you wanted to insert."},
  {"term": "MERGE", "plain": "A statement that compares a table with a source, and inserts, updates or deletes rows."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to replace `INSERT ... ON CONFLICT` in the payment consumer with MERGE, \"because MERGE is the SQL standard and can also delete\". Explain what changes when two copies of a message arrive at the same moment, and what you suggest.",
  "answer": "MERGE decides MATCHED or NOT MATCHED from the rows that it can see when it starts. An uncommitted insert of the other worker is not visible, so both MERGEs choose INSERT, and the second fails on the unique index with 23505. In our run, B waited for A and then failed. ON CONFLICT asks the unique index in the same step as the write, so B waits and then takes the DO NOTHING or DO UPDATE branch with no error. I suggest that the consumer keeps ON CONFLICT with the forward-only guard, and that MERGE stays in the nightly job that runs once at a time."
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
L["stage"] = STAGE
dest = ROOT / "content/lessons/sql-09.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
