# derive-02 Unbundling the database: dataflow apps and streaming databases (format 2)

Generator: `brief/gen/derive02.py`. Record: `content/lessons/derive-02.json`. No stage. No video for this lesson in
`content/videos.json`. Old record (format 1): 4 sections of 530 to 610 words, opening, closing, steppers, flashcards.

## What changed

- 5 parts, 1,575 words of prose (326, 302, 313, 308, 326). The old section 2 (federation, unbundling, derivation
  code, the stream-table join) is now two parts: unbundling and federation (index 1), derivation code and the
  stream-table join (index 2). The old section 3 is the push part (index 3); the old section 4 is the streaming
  database part (index 4).
- One running example: the payments company; the lab's balances view with its diffs and offsets.
- New: `before` (derive-01, store-12, cons-01), `analogy`, `in_your_world`, `mistake`; the box of part 3 reads the lab's
  `Dataflow.kt`; the worked example follows one transfer to the screen; the drill is `readAfter` and `releaseParked`.
- Lab: same files, same 13 tests, 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,575 words at 130 a minute (12), try boxes (19), lab 5 steps (15), quiz 5, drill 4.
  Total 55.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 An index is a copy | The build adds the rows written during it | Sequence | Q4: writer, table, index build and index in turns; the order (snapshot, inserts, second scan) is the claim |
| 2 Unbundling and federation | Federation joins reads; a log syncs writes | Compare | Q3: the same three stores in two versions; the drawing shows the direction and kind of the arrows (reads into a query, writes out of a log) |
| 3 Derivation, stream-table join | Each payment joins a local copy of risk | Sequence | Q4: risk service, risk log, scorer and payments log; the order (change applied, then the payment) decides which row the join sees |
| 4 Push | Push sends the fewest messages and is freshest | Chart (bars) | Q1: four designs and their messages a second, with staleness as the value text |
| 5 Streaming databases, own write | The read waits until the view has its offset | Sequence | Q4: app, log and view in turns; the read is parked until the poll that applies its offset |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs derive-02`: 0 problems. Light and dark,
wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-derive-01/` (`cic*`, `d02-*`).

| Fact in the text | Result | Command |
|---|---|---|
| CIC phases: scanning table, sorting live tuples, loading tuples in tree, index validation: scanning index, sorting tuples, scanning table; loading phase tuples_total 3,000,021 | as in the text | the psql box of part 1, PostgreSQL 18.7, `docker compose -p derive-02 -f env/postgres.yml -f port.yml` (port 56540) |
| Three builds 2.7, 2.9, 3.5 s; 135, 136, 131 rows written during the builds; plan `Index Only Scan`; by_index = by_table_scan (2,350, 2,600, 2,850) | as in the text | same; the before/after max ids and counts of the box |
| 2,000 / 400 / 66 / 50 messages a second; unchanged 97.5%, 88.2%, 46.9%, 0.0%; stale p50 0.64, 2.67, 15.12, 0.15 s | as in the text | `./gradlew -q :sim:demo -Pmain=sfz.derive.l02.demo.PushVsPollDemoKt` |
| 45 / 331 / 781 of 1,000 stale; with the wait 0 stale, p50 0 / 0 / 63 ms, p99 5 / 37 / 183 ms | as in the text | `...StaleReadDemoKt` |
| Lab stubs: 13 of 13 fail; solutions: 13 pass | as in the text | `:sim:test` and `:sim:solutionTest --tests 'sfz.derive.l02.*'` |
| `Balances.apply` gives `Diff(7, acc-01, -4500)`, `Diff(7, acc-02, 4500)`; a repeated diff is applied once and ignored once | asserted by `DataflowTest` and `PushTest`, which pass with the reference answer | solutionTest |

The container ran under project `derive-02` and was removed with `down -v`.

Facts from sources read in this session (not measured: the labs have no streaming database):

| Fact | Source |
|---|---|
| Talk at Strange Loop 2014; Kafka log as source of truth; stream processors keep caches, indexes, views; cache invalidation moves out of application code; update logic in a separate job | Kleppmann, transcript of 4 March 2015 |
| `SUBSCRIBE` gives a snapshot then changes; `mz_timestamp`, `mz_diff`; an update is a -1 and a +1 | Materialize docs, SUBSCRIBE |
| `CREATE SUBSCRIPTION ... FROM table or view`, cursor and `FETCH`; `op` values Insert, Delete, UpdateDelete, UpdateInsert | RisingWave docs, subscriptions |
| DBSP, Budiu, Chajed, McSherry, Ryzhyk, Tannen, PVLDB 16(7) 2023; 4 operators; Z-sets are tables with integer weights, which can be negative | the paper (`pdftotext` of the PDF) |
| `postgres_fdw` makes a remote table look local | PostgreSQL 18 docs (link), not run |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| Versions Materialize v26.49.1, RisingWave v3.1.1, Feldera v0.379.0, Zero 1.11.4, ElectricSQL 1.5.28, Convex 1.49.0 | No source read now; dated status |
| Feldera and "best paper at VLDB 2023"; RisingWave on an LSM tree in cloud storage | No source read |
| The risk call takes 20 ms, 120 ms at p99 | No run, no source |
| Convex updates each client at one moment; logging reads as events | No source read; cut for length |
| The `CREATE MATERIALIZED VIEW merchant_takings` sample for Materialize | Not run; the text gives the documented columns only |
| "If one product does everything you need, use the one product" (bold rule) | Kept as plain text, not bold |
| Basics (what PostgreSQL, Docker, psql are) | The reader is an experienced backend engineer |

## Spoken lines of an old video

None: `content/videos.json` has no video for derive-02.

## Checks

- `python3 site/validate.py content/lessons/derive-02.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs derive-02 <scratch>`: 0 problems.
- Lab: solution tests 13 of 13 pass.

## Not tested

- The streaming databases (Materialize, RisingWave, Feldera): no container in `labs/env`.
- `postgres_fdw` and Trino: not run.
- The page in the site build (not run, as the task says).
