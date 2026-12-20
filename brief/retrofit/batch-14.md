# batch-14 What batch output is for: ETL, ML features and serving data (format 2)

Generator: `brief/gen/batch14.py`. Record: `content/lessons/batch-14.json`. No stage.

## What changed

- 5 parts, 1,759 words (376, 353, 356, 348, 326). The old part 1 (point-in-time join) is now two parts: the leak with
  the demo (index 1, where the video `point-in-time` sits) and the two times on each row (index 2). Bulk load and the
  pointer swap follow at index 3 and 4.
- New keys: `format`, `before` (batch-13, batch-11), `analogy`, `in_your_world`, `worked` (the lab solution's join),
  `drill`, `explain_back`, `deeper`, a figure per part. Removed: the stepper, `opening`, `closing`, flashcards.
- Analogy: the photo of the café whiteboard, put in the album when printed (the course picture of a snapshot: a
  state at a moment; the print time is `computedAt`). The swap part reuses the deploy `releases/` folder with the
  `current` link of batch-11, the same idea. The railway timetable is gone.
- Lab: same task, same 8 tests; 5 steps, 3 hints. No test, solution or demo changed.
- Minutes: 55, an estimate (1,759 words at 130 a minute, try boxes 12, lab 15, quiz 5, drill 4, video 3).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 ETL/ELT | ELT loads raw data, then transforms it inside | Compare (two flows) | Q3: the same path in two plans |
| 2 Leak | The leaky data promised 98%; the till got 62% | Chart (bars) | Q1: three recall numbers |
| 3 Two times | At 01:00 the 2 Nov row does not exist yet | Anatomy | Q2: one card's history and its rows; the pick is the point. The table in the text gives the values |
| 4 Bulk load | Writing in place lets a reader see two runs | Compare | Q3: what one reader sees under the two plans |
| 5 Swap | A failed build leaves CURRENT on v1 | Sequence | Q4: job, `CURRENT`, reader in turns over three nights; the order is the point |

No isometric scene: Q6 is not the first yes for any part. figshot: 0 problems; light and dark looked at.

## Measured facts (test Mac, Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-11/b14/`.

| Fact | Result | Command |
|---|---|---|
| Solution passes 8 tests | PointInTimeTest 4, ServingStoreTest 4, 0 failures | `:sim:solutionTest --tests 'sfz.batch.l14.*'` |
| Stubs fail | `8 tests completed, 8 failed` | `:sim:test --tests 'sfz.batch.l14.*'` |
| 150,000 labels, 2,378 fraud, 155,000 rows; leaks 150,000 vs 0; 98%/16%, 62%/31%, live 62%/31% | fixed seed | `PointInTimeDemo` |
| Three nights, v2 400 lines, CURRENT=v1 score 17, v3 score 0, rollback 17 | fixed | `SwapDemo` |
| In place: 259, 256, 289 ms; mixed reads 8 of 10, 7 of 9, 9 of 11; one read 576/424; file 23.0 MB in 83, 81, 70 ms; switch 594, 895, 628 µs | three runs | `BulkLoadDemo` x3 |
| DuckDB 2.0.0 `ASOF JOIN ... AND paid_at >= as_of` gave the 01:00 payment the row written at 02:00 (value 1) | one run, JDK 25, jar `duckdb_jdbc-2.0.0.1` of labs/bigdata | scratch `AsofDemo.java` |

Changed numbers: in place 226 ms → 256 to 289 ms; file 67 ms → 70 to 83 ms; switch 720 µs → 594 to 895 µs; the
example read 568/432 → 576/424 (timing of two threads).

## Facts with a source and no run

| Fact | Source |
|---|---|
| Survey: 86% use out-of-date data, 62% wait for engineers | Lakehouse paper, CIDR 2021 (PDF read) |
| `ref()` builds the dependency graph and runs models in order; table, view, incremental, ephemeral, materialized view; tests unique, not_null, accepted_values, relationships; dbt works next to ingestion tools | dbt docs (introduction, ref, materializations, data tests) |
| Feast scans back to the TTL, relative to each label; constrains event time by default; `filter_by_created_timestamp=True` | Feast docs |
| SstFileWriter strictly increasing keys; IngestExternalFile copy or link, global sequence number, flush on overlap, lowest level that fits | RocksDB wiki |
| RocksDB `CURRENT` points to the latest manifest | RocksDB wiki, MANIFEST |
| rename replaces an existing target; new stays visible during the rename | POSIX.1-2024 rename |
| Aliases API: several actions in one atomic operation | Elasticsearch docs, Aliases |
| Index: five to ten MapReduce passes over more than 20 TB | MapReduce paper, section 6.1 |

## Removed claims

| Claim | Reason |
|---|---|
| dbt-core 1.12 current; Fivetran, Airbyte, Kafka Connect as loaders | No source read |
| Reverse ETL; Druid and Pinot for dashboards | Cut, no source |
| Spark 4.3 added `ASOF JOIN` | No source read (labs use Spark 4.1) |
| Elasticsearch, Pinot, Druid, Venice, ClickHouse load from Kafka; Pinot segments built in Spark; TiDB Lightning | No source read |
| A round trip costs 1 to 2 ms | Not measured: the text says "assumed, not measured" |
| DDIA "human fault tolerance" | Book not read in this session |
| ETL appliances | No source read |

## Spoken lines of the old video `point-in-time`

No line is wrong by fact: 98, 62, 150,000, 5,000 cards, 2,378 agree with the run.

1. The railway timetable lines ("the timetable that was on the board that Tuesday", "a notice pinned to the board on Friday"): the lesson now uses the photo album.
2. "DuckDB, a small database, has an ASOF JOIN": true, and the lesson adds that it checks one time only.
3. The quick check "half past one on 14 October ... the 13 October row: 1" uses the video's own story, not the lab history; it agrees with the rule.

## Checks

- `python3 site/validate.py content/lessons/batch-14.json`: 0 errors.
- `figshot.cjs batch-14`: 0 problems.

## Not tested

- dbt, Feast, RocksDB ingest and the Elasticsearch alias swap (sources only).
- A bulk load into a real database over a network.
