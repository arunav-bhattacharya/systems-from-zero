# sql-01 The relational model, keys and NULL (format 2)

Generator: `brief/gen/sql01.py`. Record: `content/lessons/sql-01.json`. Old record (format 1, copy in the scratch folder
`w-sql-01/old/sql-01.json`): 5 sections in book voice, an opening and a closing, flashcards, 40 minutes.

## What changed

- 5 parts, 1,734 words of prose (327, 326, 362, 367, 352). Each part starts with the action or the answer and ends with
  one "Next action:" line. The old part 1 (a list in memory, then a file, then "what a database is", what psql is) is
  now the relational model and the planner: the reader is an experienced backend engineer.
- Part 4 (index 3) keeps the subject of the video `null-logic`: NULL and WHERE.
- Running example: the course database `course` (13 customers, 8 merchants, 37 payments), Asha (1), Kofi (11),
  payments 17, 18, 19, 22, 23.
- New keys: `format`, `before` (found-01, found-03), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, `compare`.
- Part 3 ties keys to the retry of the lesson on faults (found-03, the customer who orders again): `payment_uid` is the
  idempotency key. The old text explained keys in "three tries"; the superkey term is gone.
- New measured facts: the two plans of `payment_id = 17` (Seq Scan cost 1.46; Index Scan cost 8.16 with
  `enable_seqscan = off`), the `ctid` move of customer 1 from `(0,1)` to `(0,14)`, `FETCH FIRST 2 ROWS WITH TIES` gives
  4 rows, `TimeZone` is `Etc/UTC`, the CASE with no ELSE gives NULL for payment 14.
- No lab code, test, demo or solution changed. Same lab task (3 files, 6 tests) in 5 steps and 3 hints.
- Minutes: 60, an estimate: 1,734 words at 130 a minute (13.3), try boxes (19), lab 5 steps (15), quiz 5, drill 3,
  video 4.3. Total 59.6, rounded to 60.

## Analogy

A sealed envelope in the field "Invited by" of a sign-up form, and a clerk who sorts the forms into a yes pile and a no
pile: a sealed envelope goes on neither pile, and WHERE takes only the yes pile. Why: the video `null-logic` of this part
uses the sealed envelope, so the page keeps one picture for NULL; the clerk with piles is a daily office scene whose
things do what WHERE does. It breaks at GROUP BY (one group of 5 for NULL, measured). No earlier picture of the course
stands for NULL, and none of the listed pictures is reused for another idea.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 What, not how | One query, two paths: the planner picks the cheaper one | Compare | Q3: the same query in two versions (default plan, `enable_seqscan = off`); the drawing shows the path through the index or not. Q1 no: two numbers only. Q2 no |
| 2 A bag with no order | One UPDATE moves customer 1 to the end of the page, and LIMIT 3 skips it | Compare | Q3: the same page before and after the update; the moved card is the difference. Q1, Q2 no |
| 3 Keys | The retry carries the same uid, so the UNIQUE key stops the second payment | Sequence | Q4: card reader, service and table in turns; the order (insert, reply lost, retry, reject) is the point. Q1 to Q3 no |
| 4 NULL | WHERE referred_by <> 1 keeps 6 rows, and the 5 NULL rows fall out with no error | Chart (bars) | Q1: three counts to compare (6, 2, 5 of 13) |
| 5 Logical order | WHERE runs before SELECT names amount, so only ORDER BY can use the name | Flow | Q5: one query goes through stages. Q4 no: one party |

No isometric scene: question 6 is never the first yes. `figshot.cjs sql-01`: 0 problems; light and dark pictures, wide and
phone, looked at.

## Measured facts

Test Mac: Apple M2 Max (`sysctl -n machdep.cpu.brand_string`), PostgreSQL 18.7 from `labs/env/postgres.yml`, run as
`docker compose -p sql-01 -f env/postgres.yml -f <scratch>/port1.yml` (port 55701). Raw output: scratch `w-sql-01/q1.out`,
`q1c.out` (queries `q1.sql`, `q1c.sql`). Each statement of the five boxes ran one time.

| Fact in the text | Result |
|---|---|
| 37 payments, 13 customers, 8 merchants; row 17 (card 8, merchant 4, 18999, `succeeded`, 2026-03-12 16:40:00+00) | as in the text |
| Plans: `Seq Scan on payments (cost=0.00..1.46 rows=1 width=16)`; with `enable_seqscan = off`, `Index Scan using payments_pkey ... cost=0.14..8.16` | as in the text |
| LIMIT 3 gives 1, 2, 3, then 2, 3, 4 after the no-op UPDATE; ctid `(0,2)`..`(0,13)`, customer 1 at `(0,14)`; ORDER BY gives 1, 2, 3 | as in the text |
| 5 countries before 2026 with US two times; DISTINCT gives US, FR, IN, DE | as in the text |
| Payments 17 and 18 (16:40:00 and 16:42:10) | as in the text |
| Duplicate key error on `payments_payment_uid_key`; FK error on `payments_card_id_fkey`; `\d payments` | as in the text |
| Three-valued logic row (∅ ∅ t t t f ∅), box row a..e (∅ ∅ ∅ t t) | as in the text |
| `referred_by <> 1`: 6; `IS DISTINCT FROM 1`: 11; split 2, 6, 5 | as in the text |
| `count(*)` 13, `count(referred_by)` 8, `count(DISTINCT referred_by)` 7; merchant 6 sum ∅ count 0; coalesce 0; GROUP BY one NULL group of 5 | as in the text |
| `column "amount" does not exist`; 7 payments over 50000, payment 3 = 1299.00 first | as in the text |
| BETWEEN gives 22 and 23; half-open gives 22; WITH TIES gives 15, 17, 18, 19 | as in the text |
| `SHOW TimeZone`: `Etc/UTC`; CASE: 13 `large`, 14 ∅ | as in the text |
| Drill: 12 ids, each but 4 | as in the text |
| Lab: solution tests 6 of 6 pass (`KeysAndNullTest`); stubs fail (29 tests of sql-01..04 run, 25 failed; lab step 1 says all 6 of sql-01 fail) | scratch `tr/TEST-sfz.sql.l01.KeysAndNullTest.xml`, `stubtest.log` |

Facts from sources read for this lesson (PostgreSQL 18 docs): the "whatever order the system finds fastest" quote
(sql-select), a primary key is NOT NULL with a unique B-tree index (ddl-constraints), an output name works in ORDER BY and
GROUP BY but not in WHERE or HAVING (sql-select), a comparison with NULL gives NULL (functions-comparison), `uuidv7()` is a
time-ordered UUID with the time in milliseconds first (functions-uuid), `NULLS NOT DISTINCT` and many NULLs in a UNIQUE
column (ddl-constraints, in Go deeper).

## Removed claims

| Claim | Reason |
|---|---|
| DISTINCT used a hash table, so its order is bucket order | Not measured (no EXPLAIN of the DISTINCT in this session); the text says only that the order is not sorted |
| `WITH TIES` came in PostgreSQL 13 | No source read; not needed |
| `uuidv7()` is new in PostgreSQL 18 | Kept out; the text cites the PG 18 docs for what it does |
| Basics: what a server, psql, a column and a row are; the file-then-database story | The reader is an experienced backend engineer |
| The barista who writes names on cups (logical order) | Replaced by the flow figure; the barista picture belongs to the retry queue of found-03 |

## Spoken lines of the old video

Video `null-logic` (`videos/captions/NullLogic.vtt`). No line is wrong against the new runs: 13 customers, 6 rows, 11, 8,
Kofi 11, Asha 1, `count(*)` 13, sum over no rows is NULL all match. Two lines are not in the new text:

1. "when SQL groups or sorts rows, it puts all the NULLs together": the text gives GROUP BY (measured), not ORDER BY.
2. "Honestly, NULL should have been called don't know.": an opinion, not in the text.

## Checks

- `python3 site/validate.py content/lessons/sql-01.json`: 0 errors, 1 warning (info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs sql-01 <scratch>`: 0 problems.
- `./gradlew -q :sql:solutionTest --tests 'sfz.sql.l01.*'`: 6 tests, 0 failures.

## Not tested

- The try boxes as the learner types them in an interactive psql (they ran as one file with `psql -f -`).
- The page in the site build (not run, as the task says).
