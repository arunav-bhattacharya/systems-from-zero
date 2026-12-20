# store-09 Query execution: iterators, joins and vectors (format 2)

Generator: `brief/gen/store09.py`. Record: `content/lessons/store-09.json`. No stage (not asked for this batch).

## What changed

- 5 parts, 1,797 words of prose (340, 307, 382, 397, 371). Same subjects and order as the old 5 sections. Part index 3
  keeps the subject of the video `volcano-vs-vector` (batches against one row at a time).
- New keys: `format`, `before` (store-07, store-04, sql-03), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper of part 1.
- Box 2 was wrong on PostgreSQL 18.7: with only hash join and memoize off, the 10-payment join became a Merge Join, not
  the index nested loop of the old expect. The box now also sets `enable_mergejoin = off`.
- The compare (Volcano `Filter` against `BatchFilter`) and the drill answer are read from the solution files with
  `block()` and `part()`, not typed. No lab code, test or solution changed.
- Old claims dropped (no run, no source read now): "PostgreSQL JIT since version 11"; HyPer compile "16 to 41 ms" and
  "1.5 to 2.6 s" across queries (the text now gives only query 1: 16 ms and 1,556 ms, from Table 2 of the paper);
  "49 cycles" kept out of the text (it is in the paper, not needed). The deeper notes on Prestissimo, Gluten, Comet and
  InfluxDB 3 are out (no source read).
- Minutes: 65, an estimate: 1,797 words at 130 a minute (14), try boxes (20), lab 5 steps (15), quiz 5, drill 5,
  video 4.8. Rounded to 65.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Pull | LIMIT stops the pull, so the scan reads 62 rows | Sequence | Q4: query, Limit, Filter, Scan call `next()` in turns, and the order (stop after row 62) is the point. Q1 no: two numbers only |
| 2 Nested loop | The inner side runs once for each outer row | Compare | Q3: the same join operator in two versions; the drawing shows the inner side: 1,000 full scans or 10 index lookups |
| 3 Hash join | The hash join reads all merchants before one payment | Sequence | Q4: Hash Join and its two inputs in turns; build before probe (the pipeline breaker) is the order that matters. The times (Q1) are in the text, not the claim |
| 4 Batches (video) | Batches cut the cost of each row about 7 times | Chart | Q1: three numbers to compare (6.16, 0.81, 0.25 ns for each row) |
| 5 Compiled | On a small query, the compile costs more than it saves | Chart | Q1: three numbers (7.8, 18.0, 72.6 ms) |

No isometric scene: no part has question 6 as its first yes. `figshot.cjs store-09`: 0 problems; light and dark,
wide and phone looked at.

## Measured (test Mac: Apple M2 Max, PostgreSQL 18.7 from `labs/env/postgres.yml`, JDK 25)

Runs in compose project `store-09` on port 55728, removed with `down -v`. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-store-09/`.

| Fact | Result |
|---|---|
| Box 1: LIMIT 5 | `Rows Removed by Filter: 57`, 5 rows (62 read); without limit 9999 rows, 90001 removed. First 5 matches: ids 20, 21, 41, 42, 62 |
| Box 2: index nested loop | inner `loops=10`, `Index Searches: 10` |
| Box 2: plain nested loop | `loops=1000`, `Rows Removed by Join Filter: 99900000`; 2805, 2405, 2505, 2543, 2196 ms (old lesson: 13,752 ms) |
| Box 3: hash join | `Buckets: 1024  Batches: 1  Memory Usage: 48kB`; 19.9, 18.3, 14.7, 14.0, 13.8 ms |
| Box 3: merge join | `external sort  Disk: 2552kB`; 33.4, 31.4, 28.7, 33.9, 28.8 ms |
| Box 3: refunds | 1663kB / Batches 1: 11.1, 10.3, 11.4, 10.0, 11.5 ms; 256kB: `Batches: 4  Memory Usage: 483kB`, 18.7, 18.1, 15.0, 15.1, 15.5 ms |
| Box 5: JIT | off 8.0, 7.4, 7.8, 7.8, 7.2 ms; on 20.4, 18.1, 18.0, 17.6, 17.3 ms; optimize+inline 64.3, 67.7, 73.4, 72.6, 54.8 ms, JIT Total 57.3 to 66.4 (and 48.3) ms |
| `SHOW` | `jit_above_cost` 100000, `work_mem` 4MB, `hash_mem_multiplier` 2, inline/optimize 500000 |
| `VectorDemo` (3 runs) | volcano 62.0, 61.3, 61.6 ms (6.13 to 6.20 ns/row); vectorized 8.2, 8.1, 8.0 ms; loop 2.5, 2.6, 2.5 ms (old lesson: 139.3, 18.8, 3.3) |
| Lab | solutionTest: 11 tests, 0 failures. Stubs (`:internals:test`): 11 completed, 11 failed |

Each box was run once more exactly as the record gives it (from the JSON) on a fresh volume: same counts.

## Facts from sources read in this session (not measured)

- PostgreSQL 18 docs, executor: "demand-pull pipeline". Planner: three join methods. JIT: expression evaluation and
  tuple deforming; defaults 100000 and 500000.
- PostgreSQL 19 release notes: "Change JIT to be disabled by default"; release date 2026-11-19.
- MonetDB/X100 (CIDR 2005), Table of TPC-H Q1 SF1 on AthlonMP: MySQL 4.1 26.6 s, hand-coded 0.22 s, X100 0.50 s;
  arithmetic under 10%; vector size: optimum about 1000, good from 128 to 8K, worse above 8K.
- Neumann (PVLDB 2011), TPC-CH Q1: HyPer+LLVM 35 ms (compile 16 ms), HyPer+C++ 142 ms (compile 1,556 ms),
  VectorWise 98, MonetDB 72, DB X 4221 ms.
- Kersten et al. (PVLDB 2018), summary: vectorized and compiled "quite similar" on OLAP; Tectorwise needs more
  instructions but hides memory stalls on join-heavy queries; SIMD helps only when the data is in cache.
- DuckDB 2.0 docs: STANDARD_VECTOR_SIZE 2048.

## Analogy

A partner API read page by page with a `next` cursor: you ask only when you need more (pull, LIMIT), page size 1 pays a
call for each item, page size 1,000 is a batch. It is a backend scene, nearest to the topic (per-call cost, pull).
Part 3 reuses the cloakroom clerk with coat rails of the lesson on joins (sql-03) for the hash join, the same idea.
The video `volcano-vs-vector` uses a bookshop friend and a crate for the same idea; the owner decides.

## Spoken lines of `volcano-vs-vector` that are now wrong

- "Written as one plain loop, the whole job takes 3.3 milliseconds." (now 2.5 ms)
- "Run the usual way ... it takes 139." / "So where do the other 136 milliseconds go?" (now 61.6 ms)
- "The query takes 139 milliseconds, about 14 nanoseconds a row." (now 6.2 ns)
- "The plain loop needs a third of a nanosecond a row." (now a quarter: 0.25 ns)
- "18.8 milliseconds, about 7 times faster than 139." (now 8.0 ms, about 7.6 times)

## Not tested

- `docker compose -f env/postgres.yml` with the default project and port 5432 (other writers): the boxes ran in project
  `store-09` on port 55728. `down -v` ran on that project.
- The page build (`site/build.py`) and the page pictures: not run (coordinator).
