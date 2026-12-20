# sql-05 Subqueries and common table expressions (format 2)

Generator: `brief/gen/sql05.py`. Record: `content/lessons/sql-05.json`. Old record: format 1, 4 sections, book voice,
an opening and a closing, a stepper, flashcards, an Oracle compare.

## What changed

- 5 parts, 1,564 words of prose (309, 320, 232, 368, 335). Each starts with the action or the answer and ends with
  one "Next action:" line. No opening, closing, aside, stepper or flashcards.
- One running question: payments larger than usual (overall, then for their own merchant), on the course data and
  the large schema `big`.
- Part 2 (index 1) keeps the subject of the video `correlated-subquery`: the subquery that runs once per row.
- The old part 4 (inlined or materialized) is now two parts: part 4 (inline or materialize) and part 5 (the
  data-modifying WITH, before only a paragraph and Go deeper). Part 5 has a new measured race: the archive job loses
  job 2 between two statements at Read Committed.
- Analogy: the kitchen cook is gone. New picture: the N+1 calls of an order service to a pricing service, against
  one batch call. Reason: the reader meets N+1 in each ORM; the things do what the database does (one call per row,
  or one batch that returns a map, as the hash table of a join). No earlier lesson uses this picture for another idea.
- The Oracle compare is removed (no source read in this session). No `compare` block.
- Lab: same files, same 6 tests; steps and hints rewritten. No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,564 words at 130 a minute (12), try boxes (22), lab 5 steps (15), quiz 5, drill 5,
  video 4.8. Rounded to 65.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Three shapes | The shape of the answer decides where a subquery can go | Anatomy | Q2: one query text and its three subqueries. Q1 no: no numbers to compare |
| 2 Correlated | A correlated subquery reads the table again for each row; a join reads it once | Compare | Q3: the same question in two versions; the drawing shows one read per row against one pass and a hash table. Q1 no: two measured times; the 12 hours is an estimate, not a run |
| 3 WITH | WITH writes each step once and in reading order | Compare | Q3: the same query nested and with WITH; the drawing shows nesting against a chain where `volume` feeds two steps |
| 4 Inline or materialize | Materialized, one lookup through a CTE took 205 ms; inlined, 0.02 ms | Chart (bars) | Q1: four measured times to compare |
| 5 Data-modifying WITH | Between two statements, a worker marks job 2 done, and the DELETE loses it | Sequence | Q4: two sessions and the table in turns; the order (INSERT, worker commit, DELETE) is the bug |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs sql-05`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, PostgreSQL 18.7 in `docker compose -p sql-05`, port 55705)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-05/` (`s05a.out`, `s05c.out`, `my_b.*.txt`,
`my_d.*.txt`, `try4.out`, `myloadbig.txt`).

| Fact | Result |
|---|---|
| Overall succeeded average; payments above it | 24015.17; 9 rows, 3 (129900) to 16 (31500) |
| IN list of amex cards; `=` form; empty scalar | 4, 10, 19, 30; `more than one row returned by a subquery used as an expression`; ∅ |
| InitPlan plan; SubPlan plan on small data | as in the text |
| Correlated, small data | loops=30, 37 rows each (1,110), 12 rows returned |
| Trap `merchant_id = merchant_id` | 9 rows (InitPlan) in place of 12 |
| `load-big.sql` | 47 s, schema 808 MB, 1,000,478 payments, 930,826 succeeded |
| 20 rows with the SubPlan (6 runs) | 0.92 to 1.02 s; Aggregate 45 to 49 ms, loops=19 |
| Join version (6 runs) | 259 to 284 ms |
| Estimate for all rows | 930,826 x 45 to 49 ms = 11.6 to 12.7 h: "about 12 hours" (computed, not run) |
| Inlined CTE lookup (6 runs) / MATERIALIZED | 0.016 to 0.2 ms (0.2 first run after the reload) / 194 to 215 ms, 30904kB on disk |
| Self-join of a CTE: default / NOT MATERIALIZED (3 runs) | 297 to 303 ms / 0.036 to 0.052 ms |
| Share of money; CTE plan | 6 rows, 47.2% and 46.6%; `CTE volume`, 2 `CTE Scan on volume` |
| `big` CTE | merchants 4 and 5 |
| Race, two statements | `INSERT 0 2`, `DELETE 3`, job 2 in neither table |
| Race, data-modifying WITH | archives 1 and 4, job 2 stays `done` |
| Race at Repeatable Read | `INSERT 0 2`, `DELETE 2`, job 2 stays |
| Snapshot rule | main query counted 8, `d` 2, later count 6 |
| Box 5 as written (two sessions), reset | as in expect; job 2 back as `queued` |
| NOT EXISTS plan | `Hash Right Anti Join` |
| Worked example | 6 rows both ways; EXCEPT ALL both ways: 0 rows |
| Drill answer | 13 rows, payment 5 to 35 |
| `5 > ALL (empty)`, `5 > (SELECT max ... empty)` | t, NULL |
| Lab | solutionTest: 6 tests, 0 failures. Stubs: 6 tests completed, 6 failed |

The `jobs` table was put back with the seed rows after each race.

Facts from sources read in this session: the inline rule (non-recursive, no side effects, used once),
`MATERIALIZED`/`NOT MATERIALIZED` and the risk of double work; data-modifying WITH runs once and to completion, one
snapshot, RETURNING is the only channel, the same row twice is not predictable (PostgreSQL 18 docs, queries-with).
Before 12 each CTE was materialized (PostgreSQL 12 release notes). Semi/anti join rewrite: measured plan, not a doc.

## Removed claims

| Claim | Reason |
|---|---|
| 51 ms per run, 1.1 s for 20 rows, 13 hours, 282 ms, 0.24 ms, 214 ms, 318 ms, 0.08 ms | Old numbers; replaced by new runs |
| The derived table needed an alias until version 16 | No source read; the text says to give it a name |
| Oracle WITH holds queries only; Oracle chooses inline view or temp table | No source read in this session |
| "About 650 MB", "about a minute" for the load | Replaced by 808 MB and 47 s |
| Kitchen analogy (sauce, stock) | Replaced by the N+1 picture |
| Row subquery `(card_id, amount_minor) = ...` gives 17 and 18 | Not run; Go deeper keeps the form with no result |

## Spoken lines of the old video `correlated-subquery` that the text no longer supports

1. "At that pace, it would need about 13 hours." Now about 12 hours.
2. "That's about 51 milliseconds a run." Now 45 to 49 ms.
3. "For the first 20 payments, 1.1 seconds." Now 0.92 to 1.02 s.
4. "For all 930,826 succeeded payments, about 13 hours." / "So, why 13 hours?" Now about 12.
5. "it answers for all 930,826 payments in 282 milliseconds." Now 259 to 284 ms (282 is inside the range, so not wrong).
6. The kitchen lines ("a cook told: for each guest...") are not wrong, but the lesson analogy is now the N+1 calls.

The lines 30 runs, 1,110 rows, 4704.86, 1935, 48620.86 and 48621 match the runs.

## Checks

- `python3 site/validate.py content/lessons/sql-05.json`: 0 errors, 1 warning (the info line).
- `figshot.cjs sql-05`: 0 problems.

## Not tested

- The page in the site build (not run). The default compose project and port of the text (I used `-p sql-05`).
- The large `DROP SCHEMA big CASCADE` step of box 4 (kept the schema while measuring).
