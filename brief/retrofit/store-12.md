# store-12 Materialized views and data cubes (format 2)

Generator: `brief/gen/store12.py`. Record: `content/lessons/store-12.json`. No stage.

## What changed

- 5 parts, same subjects and order as the old 5 sections (380, 392, 387, 394, 400 words). Part index 2 keeps the
  subject of the video `view-maintenance` (delta rules, the MIN delete problem, the 90% batch).
- New keys: `format`, `before` (store-07, store-11), `analogy` (the café whiteboard of the old lesson and the video),
  `in_your_world`, `mistake`, figures. Removed: `opening`, `closing`, `flashcards`, the `aside` (cache), and the
  stepper of part 3 (replaced by the compare figure and the worked example, which keeps its four changes).
- Try SQL of boxes 1, 2 and 4 is the old SQL unchanged (checked byte for byte); box 3 is the lab demo.
- Drill answer read from the solution `MaterializedView.kt` with `block()`. No lab code, test or solution changed.
- Changed facts: times (table query 25 ms -> 23.6 to 24.7 ms; build 235 -> 181 to 193 ms; refresh 267/258 -> 181 to
  204 ms; concurrent 375 -> 282 to 292 ms). Snowflake AUTO now picks ADAPTIVE or FULL (old text: INCREMENTAL or FULL).
- Dropped claims (no run, no source read now): Kafka and CDC as sources of Materialize and RisingWave (the docs read
  name neither); Timely and Differential Dataflow; Oracle query rewrite; DDIA reference (replaced by RisingWave in
  sources); one renamed shop changes millions of rows.
- Minutes: 60, an estimate: 1,953 words at 130 a minute (15), try boxes (17), lab 5 steps (15), quiz 5, drill 4,
  video 4.9. Rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Store | The view answers from 14 pages, not 7,356 | Chart (bars) | Q1: two measured numbers to compare |
| 2 Refresh | Readers wait only for a plain refresh | Sequence | Order matters: who waits for which lock, and when the rows come back |
| 3 Deltas (video) | Only a delete of the minimum reads the table | Compare | Q3: the same view under two deletes, one that reads the table |
| 4 Cube | CUBE adds a total to each row and column | Anatomy (grid) | Q2: one result and its four grouping sets |
| 5 Products | none | `no_figure` | Docs only; the mechanism is figure 3 |

## Measured (test Mac: Apple M2 Max, PostgreSQL 18.7, JDK 25, compose project `store-12`, port 55731, `down -v` after)

| What | Result |
|---|---|
| Box 1 question from table | `Buffers: shared hit=7356`, 500 rows kept of 1,000,000; 23.668, 24.749, 23.662, 23.592 ms |
| Box 1 build | `SELECT 24000`; 184.8, 185.9, 193.5, 181.4 ms |
| Box 1 from view | `Buffers: shared hit=12 read=2`, 0.033 ms |
| Box 1 stale / refresh | 43 then 44 for shop 42 on 1 October; refresh 180.7 ms |
| Box 2 | error without unique index (text as in the old lesson); locks ShareLock, ExclusiveLock, AccessExclusiveLock / AccessShareLock, RowExclusiveLock, ExclusiveLock |
| Box 2 times | plain 182.4, 203.9, 188.0, 187.8 ms; concurrent 282.2, 291.6, 290.3, 287.9 ms |
| Box 4 cube | 390 rows; levels 240/48/60/12/20/4/5/1; totals identical to the old lesson |
| ViewDemo, 3 runs | identical output: 1,402 vs 20,200,500; batch 35,994 (498 rescans) vs 2,200 |
| Lab l12 solution | 10 tests, 0 failures, 0 errors |
| Lab l12 stubs | 10 of 10 failed |

## Facts from sources read in this session (not measured)

- PostgreSQL 18 REFRESH MATERIALIZED VIEW: CONCURRENTLY does not lock out selects; needs a UNIQUE index on column
  names covering all rows; plain refresh of many rows uses fewer resources; CONCURRENTLY may be faster for few rows.
- pg_ivm README and releases: 1.17 of 2026-10-18; PostgreSQL 13 to 19; `pgivm.create_immv`; AFTER triggers in the
  same transaction; count, sum, avg, min, max; min/max recomputed from base tables for affected groups; no window
  functions, HAVING, ORDER BY, UNION; pgbench 10M rows: 9.052 ms, 15.448 ms, REFRESH 20,575.721 ms; 3,224.741 ms
  without the index.
- Snowflake dynamic tables refresh: target lag controls refresh; INCREMENTAL, FULL, ADAPTIVE, AUTO (default, resolves
  once at creation to ADAPTIVE or FULL); incremental can be slower than full when much data changes; EXCEPT,
  INTERSECT, exact percentiles need FULL.
- Databricks: incremental only on serverless; cost analysis picks the cheaper each refresh.
- RisingWave: incrementally maintained views; Hummock, LSM-tree engine on object storage.
- Materialize: materialized views in durable storage, incrementally updated; indexes serve from memory.

## Spoken lines of `view-maintenance` that the lesson no longer gives

None is wrong: the four-change example and the demo numbers (1,402, 20 million, 35,994, 2,200) agree with the new
runs. Note: the video calls the sorted amounts "a tray of receipts in order"; the course uses a tray for a group
(rule 7). The lesson text does not use that picture.

## Analogy

The café whiteboard by the till, from the old lesson and the video. store-06 also has a café whiteboard (stock
counts rebuilt from the notebook). Both are a derived copy that the source of truth can rebuild, so the reuse is
for the same idea; the coordinator may judge otherwise.

## Not tested

The pg_ivm compare (the course image has no extension), Snowflake, Databricks, RisingWave and Materialize (no
accounts). The reader wait of a plain refresh was read from `pg_locks`, not from a second session that waited. The
page build (not allowed for writers).
