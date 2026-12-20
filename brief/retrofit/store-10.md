# store-10 Query optimization and cardinality estimates (format 2)

Generator: `brief/gen/store10.py`. Record: `content/lessons/store-10.json`. No stage.

## What changed

- 4 parts, same subjects and order as the old 4 sections (372, 396, 386, 409 words). Part index 3 keeps the subject of
  the video `join-order` (the join-order search with a wrong guess).
- New keys: `format`, `before` (store-09, store-07), `analogy` (the map app, the picture of the old lesson and of the
  video), `in_your_world`, `mistake`, one figure for each part. Removed: `opening`, `closing`, `flashcards`, the stepper
  of part 4 (replaced by the compare figure, from the lab test).
- Box 3 adds one EXPLAIN: `city = 'Amsterdam' AND country = 'JP'` (guessed 1,000, actual 0), the measured limit of
  dependency statistics.
- The drill answer is read from the solution `JoinOrder.kt` with `block()`. No lab code, test or solution changed.
- Dropped claims (no run, no source read now): System R and Selinger 1979; "300 times `default_statistics_target`"
  (the text gives the measured 30,000-row sample); the hash table that grows since PostgreSQL 9.5; the benchmark's
  commercial systems (15/25/36%), the "38% within 10%" and the 34%/41% cost-model numbers (the deeper notes keep only
  the qualitative finding); Oracle adaptive plans; learned estimators.
- Minutes: 60, an estimate: 1,563 words at 130 a minute (12), try boxes (19), lab 5 steps (15), quiz 5, drill 5,
  video 4.7. Rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Cost | A scan costs its pages plus its rows | Anatomy | Q2: one piece of data (`cost=0.00..18870.00`) and its three parts. Q1 no: the reader does not compare the parts |
| 2 Statistics | Equal rows per bucket: narrow where values crowd | Chart | Q1: five bucket widths to compare (800 to 48,799 cents) |
| 3 Correlation | Each extra condition divides the guess by 10 | Chart | Q1: four guesses (1,000, 100, 10, 1,000) against one real count |
| 4 Join order (video) | The guess picks the order with 4.6 times the work | Compare | Q3: the same query in two join orders; the drawing shows which join comes first and its real rows |

No isometric scene (no part has Q6 as its first yes). `figshot.cjs store-10`: 0 problems; light and dark, wide and phone looked at.

## Measured (test Mac: Apple M2 Max, PostgreSQL 18.7, compose project `store-10`, port 55729, `down -v` after)

| Fact | Result |
|---|---|
| `relpages` 6370, `reltuples` 1e+06; costs 16370.00 and 18870.00 | as in the text (two fresh runs) |
| `amount_cents > 50000` guess / real | 205,293 and 205,838 (two runs) / 206,290 |
| `ANALYZE VERBOSE` | 6370 of 6370 pages, 30000 rows in sample |
| min / max | 0 / 99997 |
| first / last bounds | {54,124,168,...} / {...,97239,99991}; fresh run {55,121,168,...} / {...,97557,99994} |
| `amount_cents < 1000` guess / real | 217,016 and 211,634 / 215,410 |
| MCV of `city` | 10 values, 0.1 each; guess 1,000, actual 1,000 |
| 2 and 3 conditions | rows=100 and rows=10, actual 1,000; with dependencies rows=1000; degrees all 1.000000 |
| Amsterdam AND JP with dependencies | rows=1000, actual 0 |
| `SHOW` | seq_page_cost 1, random_page_cost 4, cpu_tuple_cost 0.01, cpu_operator_cost 0.0025, default_statistics_target 100, geqo_threshold 12, join_collapse_limit 8 |
| Quintiles (figure 2) | `percentile_disc`: 0, 800, 6400, 21599, 51198, 99997 |
| Box 4 | nested loop: Buffers 102,339 hit + 833 read (later runs 103,172 hit); hash joins: 6,542 hit; times 69.3, 65.5, 63.5, 68.2 ms and 63.1, 62.3, 65.6 ms |
| Lab | solutionTest 13 tests, 0 failures; stubs 13 completed, 13 failed. The 1,020 / 20,020 / 102,000 / 22,000 numbers are asserted by `EstimatorTest` |

## Facts from sources read in this session (not measured)

- PostgreSQL 18 docs: statistics target default 100; functional dependencies apply only to equality and `IN` with
  constants; the non-MCV equality formula `(1 - sum(mcv_freqs))/(num_distinct - num_mcv)` (quiz 1); the histogram
  range example.
- Leis et al. (PVLDB 2015), read with pdftotext: 113 queries, 3 to 16 joins (average 8), 21 tables; PostgreSQL 16%, 32%,
  52% of guesses off by 10 times or more for 1, 2, 3 joins; PostgreSQL runtimes with its own guesses: 5.3% in [10,100)
  and 5.3% above 100 times slower (about 1 in 10); timeouts mostly from non-index nested loops on low guesses.
- PostgreSQL 19 release notes (released 2026-11-19): `pg_plan_advice` "to stabilize and control planner decisions",
  `pg_stash_advice` for per-query-id advice.
- The dependency formula `P(a) x (d + (1 - d) x P(b))` is given as the formula of the lab (`Selectivity.withDependency`),
  not as a quote of the PostgreSQL docs (the docs pages read do not state it).

## Spoken lines of `join-order` that the lesson no longer gives

- "IBM's System R, one of the first SQL databases, introduced it in 1979." (no source read; not in the text)
- No line has a wrong number: 6, 720, 3.6 million, 1,020, 20,020, 102,000, 22,000, 4.6 times, 103,172 and 6,542 pages,
  "about 1 in 10" and "up to 12 tables" agree with the runs and the paper.

## Not tested

- The commands with the default compose project and port 5432: the boxes ran in project `store-10` on port 55729.
- The page build.
