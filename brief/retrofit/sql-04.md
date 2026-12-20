# sql-04 Aggregation: GROUP BY, FILTER, ROLLUP and GROUPING SETS (format 2)

Generator: `brief/gen/sql04.py`. Record: `content/lessons/sql-04.json`. Old record (format 1, copy in scratch
`w-sql-01/old/sql-04.json`): 5 sections in book voice, two steppers, an aside, flashcards, 40 minutes.

## What changed

- 5 parts, 1,528 words of prose (320, 292, 289, 318, 309). Same five subjects and order; part 1 (index 0) keeps the
  subject of the video `group-by-rollup`.
- The basics (what a table, SQL, psql and Docker are) are gone: the reader is an experienced backend engineer.
- New keys: `format`, `before` (sql-03, sql-01), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the two steppers, the aside on GroupAggregate and HashAggregate.
- Part 4 now shows the `coalesce` trap with a measured run (one payment with no channel added in a transaction); the old
  text described it only.
- The worked example is now the failed-count report with a total line (the old drill answer, measured); the drill is a
  short HAVING query over `merchants`. The old worked example (a Volt statement with UNION ALL) is out.
- No lab code, test or solution changed. Same task (3 files, 6 tests) in 5 steps and 3 hints.
- Minutes: 60, an estimate: 1,528 words at 130 a minute (11.8), try boxes (20), lab 5 steps (15), quiz 5, drill 4,
  video 3.8. Total 59.6, rounded to 60.

## Analogy

A shoebox of receipts sorted into one envelope for each shop, with the total on the front. Why: the picture of the video
`group-by-rollup` and of the old lesson, a daily scene whose things do what GROUP BY does (no receipt, no envelope). It
breaks at the join: two photocopies of one receipt in the envelope. Envelopes are not the pigeonholes of the found-04
mail room; the text uses no mail room. The video also says "like posting a whole filing cabinet": the course uses a
filing cabinet drawer for the undo log, so that line clashes with the course pictures.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 GROUP BY | Ten March payments become four lines, one for each merchant | Flow | Q5: one set of rows goes through stages (rows, WHERE, GROUP BY, fold). Q1 no: the four totals are in a table in the text |
| 2 WHERE and HAVING | HAVING keeps the three months whose volume is over 100,000 | Chart (bars) | Q1: six measured volumes against one limit |
| 3 FILTER | WHERE drops the merchants with no failure, and FILTER keeps them with a 0 | Compare | Q3: the same count in two versions; the drawing shows 3 lines against 6 |
| 4 ROLLUP | coalesce labels the real NULL group as a subtotal, and GROUPING does not | Compare | Q3: the same three result lines with two labelling versions |
| 5 Double count | Two refunds make two rows of payment 5, so the hotel total grows by 48000 | Compare | Q3: the same payment through two versions of the query (join then sum, fold then join). Q4 no: one party |

No isometric scene: question 6 is never the first yes. `figshot.cjs sql-04`: 0 problems (an OFFCENTRE of the part 3
figure was fixed); light sheet looked at, wide and phone. The dark sheet was drawn by figshot but not opened.

## Measured facts

Test Mac: Apple M2 Max, PostgreSQL 18.7, project `sql-04`, port 55704. Raw output: scratch `w-sql-01/s4/a.out`, `b.out`
(queries `a.sql`, `b.sql`).

| Fact | Result |
|---|---|
| Succeeded: 30, 720455; by status: failed 5/99520, pending 2/7700, succeeded 30/720455; by merchant: 6 lines (1, 2, 3, 4, 5, 7) | as in the text |
| `column "payments.status" must appear in the GROUP BY clause or be used in an aggregate function` | as in the text |
| March: 10 payments, 15 failed, 20 pending; succeeded groups 1 (1, 5310), 4 (3, 56997), 5 (3, 147500), 7 (1, 1325) | as in the text |
| `aggregate functions are not allowed in WHERE`; HAVING count > 5: merchants 1 (7), 4 (7), 5 (6) | as in the text |
| Monthly volumes 184315, 65344, 211132, 128880, 83909, 46875; HAVING > 100000 keeps 01, 03, 04; `column "volume" does not exist` | as in the text |
| Payment 23: 2026-04-01 00:00 UTC is 2026-03-31 20:00 in America/New_York | as in the text |
| FILTER: 6 lines; WHERE failed: 3 lines (2, 4, 7); channel pivot (merchant 1: 3, 0, 1, 4, 8; merchant 5: web 6) | as in the text |
| Merchant 4: `pct_int` 12, `failed_pct` 12.5; merchant 2: 50, 50.0; `SELECT 1/0`: `division by zero`; `1 / nullif(0, 0)`: NULL | as in the text |
| LEFT JOIN from merchants: `count(*)` 1 and `count(p.payment_id)` 0 for merchants 6 and 8 | as in the text |
| ROLLUP: 11 lines, US subtotal 14 and 38804, total 30 and 720455; CUBE: 17 lines (9 combinations, 3, 4, 1) | as in the text |
| No payment of the seed has a NULL channel; with one added (8, 4, 5000, 2026-05-10): coalesce gives `all` 1/5000 and `all` 13/264664 in Q2; GROUPING gives ∅ and `all` | as in the text |
| Join then sum: merchant 5 7 rows, 383500; DISTINCT: 335500, merchant 3 825 (of 1375), merchant 4 302348 (of 340346); fold then join: 6, 335500, 18000 | as in the text |
| Payment 5 = 48000, merchant 5; refunds 3 and 4 on payment 5: 12000 and 6000; Metro Transit amounts 275, 275, 275, 550 | as in the text |
| Worked: merchants 2, 4, 7 and `all` 30, 720455, 5 | as in the text |
| Drill: US, 3 | as in the text |
| Lab: solution 6 of 6 pass; stubs 6 of 6 fail | `solutionTest` and `test` of `sfz.sql.l04.*` |

Source (no run): `ROLLUP (a, (b, c))` from the PostgreSQL 18 docs of GROUPING SETS, marked "Not measured here".

## Removed claims

| Claim | Reason |
|---|---|
| FILTER came in PostgreSQL 9.4 (2014); ROLLUP and CUBE in 9.5 | No source read in this session |
| PostgreSQL accepts an alias in GROUP BY, "which Oracle added only recently" | The PostgreSQL half is measured and kept; the Oracle half has no source |
| ROLLUP on the large data set: MixedAggregate, 309.7 ms, against UNION ALL | Not measured in this session; Go deeper now covers CUBE on the course data |
| GroupAggregate and HashAggregate aside | Not measured; cut for length |
| A payment at 23:30 New York time is 03:30 UTC the next day | Replaced by payment 23, measured |

## Spoken lines of the old video

Video `group-by-rollup` (`videos/captions/GroupByRollup.vtt`). No number is wrong: the ten March payments, payments 15
and 20, 8 rows, 4 lines, merchant 5 three payments and 147,500, merchant 4 three and 56,997, 30 and 720,455, and the
error text all agree with the runs. Lines that the text does not give:

1. "That's like posting a whole filing cabinet to someone, to ask for one total." A filing cabinet drawer is the undo log
   picture of the course.
2. "With a million, you'd ship a million rows out to work out 2,500 numbers." Not in the text (no run).

## Checks

- `python3 site/validate.py content/lessons/sql-04.json`: 0 errors, 1 warning (info line).
- `figshot.cjs sql-04`: 0 problems.
- `./gradlew -q :sql:solutionTest --tests 'sfz.sql.l04.*'`: 6 tests, 0 failures.

## Not tested

- The dark sheet of the figures (drawn, not opened).
- The try boxes as typed in an interactive psql (they ran as one file with `psql -f -`).
