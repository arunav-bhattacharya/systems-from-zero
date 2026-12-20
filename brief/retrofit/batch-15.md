# batch-15 Choosing an engine: DuckDB, Spark, Trino and friends (format 2)

Generator: `brief/gen/batch15.py`. Record: `content/lessons/batch-15.json`. No stage. No video.

## What changed

- 5 parts, 1,635 words (384, 383, 203, 326, 339). The old order stays: sizing, DuckDB against Spark, other engines,
  the whole design. The old part 2 is split: one Iceberg table read by two engines (part 3), and Trino and
  ClickHouse (part 4, with a route table).
- New keys: `format`, `before` (batch-01, batch-05), `analogy`, `in_your_world`, `worked` (route the dashboard, with the
  lab's `choose` code), `drill`, `explain_back`, `deeper`. The `compare` box (DuckDB SQL vs Spark code) stays, now
  copied from the lab solution `SameQuery.kt`.
- Analogy: a courier company (bike, vans, lorries), the old moving picture, kept: no course picture covers "the size
  of the vehicle by the size of the load". The clerk (one thread) is not used.
- Lab: same task, same 11 tests; 5 steps, 3 hints (was 4). No test, solution changed. Demo change: `DemoEngines.kt`
  writes to `build/l15` (was `build/l12`, shared with the batch-12 demos); comments only otherwise.
- Minutes: 50, an estimate (1,635 words at 130 a minute, try boxes 15, lab 15, quiz 5, drill 4).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Sizing | The finance report reads 7.3 GB of a 4 TB table | Flow | Q5: one quantity through stages (4 TB, 110 GB, 7.3 GB, seconds). Q1 no: the point is the steps, not a comparison |
| 2 DuckDB vs Spark | Spark's best run took 13 times DuckDB's | Chart (bars) | Q1: four times to compare |
| 3 One table | DuckDB reads Spark's next commit with no copy | Sequence | Q4: Spark, the table and DuckDB in turns; the order of commits and reads is the point |
| 4 Trino, ClickHouse | no figure | - | Four engines by route and reason: a table in the text |
| 5 Small questions | Cold, a $700 laptop beat two cloud machines | Chart (bars) | Q1: three totals from the source |

No isometric scene: Q6 is not the first yes. figshot: 0 problems; light and dark looked at.

## Measured facts (test Mac, Apple M2 Max, 12 cores, 32 GiB; DuckDB JDBC 2.0.0.1, Spark 4.1.4, JDK 21)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-11/b15/`.

| Fact | Result | Command |
|---|---|---|
| Solution passes 11 tests | EngineChoiceTest 8, SameQueryTest 3 | `:bigdata:solutionTest --tests 'sfz.batch.l15.*'` |
| Stubs fail | `11 tests completed, 11 failed` | `:bigdata:test --tests 'sfz.batch.l15.*'` |
| 50 MB; 1 thread 83/81/81 ms = 606/617/615 MB/s; 12 threads 18/12/12 ms = 2.8/4.0/4.3 GB/s | three runs | `LaptopNumbersDemo` x3 |
| Five workloads: 7.3, 133.3, 21.9, 5.1, 2,000 GB; laptop 1.7 to 2.7, 31 to 48, 206 to 318, 1.2 to 1.9, 471 to 726 s; cloud 4.9, 88.9, 584.5, 3.4, 1,333.3 s | the cloud column uses 1.5 GB/s, an assumption in the demo code | same |
| 106 MB in 8 files; DuckDB 42 to 47 ms first, 26 to 32 ms after; Spark 3,652 to 3,837 ms first, 413 to 450 ms best, session 1,485 to 1,597 ms; 140 identical rows; ratio 15x, 17x, 13x | three runs | `SameQueryDemo` x3 |
| Spark and DuckDB 800,000 / 100,031,813,901, then 1,200,000 / 150,159,692,959; snapshots [1] then [1, 2] | one run | `TwoEnginesOneTableDemo` |

Changed numbers: per core 357 → 606 to 617 MB/s; all cores 2.3 → 2.8 to 4.3 GB/s; DuckDB 127 to 177 ms → 26 to 47 ms;
Spark best 1,385 ms → 413 to 450 ms; session 3,659 → about 1,500 ms; ratio 11x → 13 to 17x. The old runs came from a busy
machine.

## Facts with a source and no run

| Fact | Source |
|---|---|
| "the vast majority of customers had less than a terabyte"; 90% of queries under 100 MB; founding engineer of BigQuery; graphs "hand-drawn based on memory" | Tigani, Big Data is Dead |
| MacBook Neo $700, 8 GB; ClickBench 100M rows, 14 GB, 43 queries; cold totals 59.73 / 145.08 / 169.67 s; hot 54.27 / 4.35 s; TPC-DS SF300 79 min, 80 GB spill; disk 1.5 GB/s vs 3 to 6 | DuckDB blog, 11 March 2026 |
| DuckDB 2.0: 21 October 2026, LTS to at least October 2027, async Parquet reads on object storage, `CONNECT` | DuckDB 2.0 announcement |
| Trino 484; REST catalog properties | Trino docs, metastores |
| Without fault tolerance a query fails; `retry-policy` QUERY/TASK; TASK needs an exchange manager | Trino docs, fault-tolerant execution |
| MergeTree parts sorted by primary key, merged in the background | ClickHouse docs |

## Removed claims

| Claim | Reason |
|---|---|
| Spark 4.3 `singleTaskExecution`; Gluten and Velox; Comet on DataFusion | No source read |
| Polars 2.0/2.1 spill at 80%; pandas 3.0/3.1 copy-on-write and strings; DataFusion | No source read (the Polars page read did not say it) |
| Trino passes data in memory with no shuffle files; Trino needs Java 25; joins with PostgreSQL and Kafka | No source read |
| ClickHouse reads Kafka and Iceberg | No source read |
| Flink and Spark real-time mode | Cut: other tracks |
| A big cloud machine reads S3 at about 1.5 GB/s | No source; the demo keeps it as an assumption, and the text says so |
| Kafka, CDC, Polaris, Airflow assets in the design | Cut to a design list with no product facts |

## Video

None for this lesson.

## Checks

- `python3 site/validate.py content/lessons/batch-15.json`: 0 errors.
- `figshot.cjs batch-15`: 0 problems.

## Not tested

- Trino and ClickHouse (docs only), and a REST catalog with DuckDB.
- Reads from S3 or a cold disk: all timings are from files in the page cache.
