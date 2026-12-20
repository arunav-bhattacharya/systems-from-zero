# sql-02 Designing a schema: normalization and constraints (format 2)

Generator: `brief/gen/sql02.py`. Record: `content/lessons/sql-02.json`. Old record (format 1, copy in scratch
`w-sql-01/old/sql-02.json`): 5 sections in book voice, a 6-frame stepper, an Oracle compare, flashcards, 40 minutes.

## What changed

- 6 parts, 1,940 words of prose (325, 352, 328, 291, 325, 319). The old section 3 had two concepts (the cost of a sum and
  the drift check); it is now part 3 (a copy for a measured read) and part 4 (a check that handles NULL).
- Part 1 (index 0) keeps the subject of the video `normalization`: repeated facts and the three anomalies.
- New keys: `format`, `before` (sql-01, found-01), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper of part 5, and the `compare` (Oracle commits around DDL: no
  source read in this session, so it went out).
- No lab code, test or solution changed. Same task (3 files, 11 tests) in 5 steps and 3 hints.
- Minutes: 65, an estimate: 1,940 words at 130 a minute (14.9), try boxes (23), lab 5 steps (15), quiz 5, drill 4,
  video 5.1. Total 67, rounded to 65.

## Analogy

A shared spreadsheet of orders where the phone number of the customer is typed on each row, fixed by a contacts sheet
and an id on each order. Why: a scene of daily backend work, nearest to a table; its rows and its lookup do what the
tables do. The video `normalization` uses a cafe order book and a barista. I did not reuse it: the coffee counter and
the barista stand for the work queue and retries (found-03), and a notebook stands for the write-ahead log. The owner
decides if the video picture stays; the page now has two pictures for normalization (video and analogy).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Anomalies | Four copies of one fact, and one of them already disagrees | Compare | Q3: the same four payments in two versions (flat, split); the drawing shows four descriptions or one. Q1, Q2 no |
| 2 Dependencies | The category description hangs at the end of a chain that starts at the payment | Anatomy | Q2: one row of data and its parts (columns) with their dependencies. Q1 no |
| 3 A copy on purpose | A stored balance answers about 1,800 times faster than the sum it copies | Chart (bars) | Q1: four measured times to compare. The table of ranges is also in the text |
| 4 Drift check | With no ledger rows, the plain check compares with NULL and never reports the drift | Compare | Q3: the same check in two versions (plain, coalesce). Q1, Q2 no |
| 5 Constraints | The same condition keeps a NULL fee out of a WHERE and lets it into a CHECK | Compare | Q3: one condition in two versions (filter, constraint) on the same three rows |
| 6 Ranges | UNIQUE stores two fees for June, and the temporal key refuses the second | Compare | Q3: the same two inserts against two versions of the table; the time line shows the overlap. Q4 no: the measured inserts are one session, not turns |

No isometric scene: question 6 is never the first yes. `figshot.cjs sql-02`: 0 problems; light and dark sheets looked at,
wide and phone.

## Measured facts

Test Mac: Apple M2 Max, PostgreSQL 18.7 (`postgres:18` of `labs/env/postgres.yml`), project `sql-02`, port 55702. Raw
output in scratch `w-sql-01/s2/` (`a.out`, `b.out`, `c.out`; queries `a.sql`, `b.sql`, `c.sql`).

| Fact | Result |
|---|---|
| `payments_export`: 10 rows, 10 columns; Volt on 4 rows; `Farid Hadad` (17) and `Farid Haddad` (18); 18 says `Electronic stores` | as in the text |
| Email test: 1 email, 2 names; merchant test: 0 rows; DISTINCT gives 5732 two times | as in the text |
| `export_mcc` insert: `duplicate key ... "export_mcc_pkey"`, `Key (mcc)=(5732)` | as in the text |
| `mcc_codes`: 7 rows, 5814 `Fast food restaurants`; 7011 on payments 13, 16, 22; Quick Bite 1 row | as in the text |
| Large data set: load 45.9 s (`time`), 3,398,021 ledger rows; account 42: 46 rows; clearing account 77501: 750,000 rows; balance of 42 = its sum (3342229) | as in the text |
| Sum of account 42, no index: 45.241, 43.203, 44.164 ms (Parallel Seq Scan) | 43.2 to 45.2 ms, median 44.2 |
| Same with index `ledger_acct`: 0.329, 0.048, 0.037 ms | 0.037 to 0.329, median 0.048 |
| Sum of 77501 with index: 42.063, 28.155, 28.411 ms (Bitmap Heap Scan) | 28.2 to 42.1, median 28.4 |
| `balance_minor` of 77501 by primary key: 0.127, 0.016, 0.011 ms | 0.011 to 0.127, median 0.016 |
| Drift box: 103 9086/10086, 112 0/∅, 900 -860000/-861000; `pg_typeof(sum(amount_minor))` = numeric | as in the text |
| fee_overrides: two NULL rows stored; 2000 refused by `fee_overrides_fee_bps_check`; `\d` after ROLLBACK: `Did not find any relation`; DELETE merchant 6 fails on `accounts_merchant_id_fkey`, account 306 | as in the text |
| `UNIQUE NULLS NOT DISTINCT` refuses a second NULL; plain UNIQUE takes 2 | as in the text |
| `0.1::float8 + 0.2::float8 = 0.3::float8` false; numeric true | as in the text |
| Refund insert fails CHECK with id 7; next insert gets 8 | as in the text |
| Merchant 1: 290 from 2025-06-01 to 2026-07-01, 250 after; merchant 6 inserts: third fails with SQLSTATE 23P01 on `merchant_fee_schedules_pkey` | as in the text |
| `UNIQUE (merchant_id, valid_from)` table: both periods stored, 2 fees for 15 June | as in the text |
| EXCLUDE refuses the overlap and accepts `empty`; the temporal key refuses `empty` (`empty WITHOUT OVERLAPS value found`) | as in the text |
| `pg_indexes`: the pkey is `USING gist`; `btree_gist` 1.8 installed | as in the text |
| Fee of merchant 4 at 2026-03-12 16:40: 280 | as in the text |
| `amount_major`: no keyword in the schema, `attgenerated` = `v`; `uuid_extract_timestamp` of payment 22 = created_at | as in the text (Go deeper) |
| Lab: solution 11 of 11 pass; stubs 7 of 11 fail | `solutionTest` and `test` of `sfz.sql.l02.*` |

Sources (no run): normal forms (Wikipedia, Database normalization); temporal foreign keys with `PERIOD`
(PostgreSQL 18 CREATE TABLE docs, marked "Not measured here" in Go deeper).

## Removed claims

| Claim | Reason |
|---|---|
| "A year of files would say it perhaps 50,000 times" | No run, no source |
| Oracle commits before and after each DDL; Flyway wraps each PostgreSQL migration | No source read in this session |
| PostgreSQL 15 added `NULLS NOT DISTINCT` | No source read; the behaviour is measured |
| `money` type depends on the locale setting | No run, no source |
| Times of "an Apple-silicon laptop" (42 ms, 0.3 ms, 0.015 ms) | Measured again: 43.2 to 45.2, 0.037 to 0.329, 0.011 to 0.127 ms |
| The 6-frame stepper of the temporal key | Replaced by the compare figure |

## Spoken lines of the old video

Video `normalization` (`videos/captions/Normalization.vtt`):

1. "A year of files would say it about 50,000 times." No source; not in the text.
2. "The payments keep only the shop's name, which points at its row." The course schema points with `merchant_id`; the
   text says numeric keys.
3. The cafe order book and the barista (whole video): the lesson uses a spreadsheet of orders, because the barista is the
   picture of the work queue in found-03.

Each data line (Volt 4 of 10, Farid 17 and 18, 5814, payment 21, 7011 on 13, 16 and 22) agrees with the runs.

## Checks

- `python3 site/validate.py content/lessons/sql-02.json`: 0 errors, 1 warning (info line).
- `figshot.cjs sql-02`: 0 problems.
- `./gradlew -q :sql:solutionTest --tests 'sfz.sql.l02.*'`: 11 tests, 0 failures.

## Not tested

- The check-then-act race of two sessions (part 6 names it and sends the reader to the lesson on write skew).
- The try box of part 3 as one interactive psql session (`\i /seed/load-big.sql` ran as `psql -f`).
