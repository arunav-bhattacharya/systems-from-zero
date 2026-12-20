# batch-09 Spark 4 for JVM engineers: Connect, ANSI and VARIANT (format 2)

Generator: `brief/gen/batch09.py`. Record: `content/lessons/batch-09.json`. No stage, no video (none before).
Test Mac: Apple M2 Max, Spark 4.1.4 local mode, JDK 21. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-06/b09/`.

## What changed

- 4 parts as before (Connect, ANSI, VARIANT, Kotlin API), 1,301 words of prose (old: 2,419). Minutes: 50, an estimate.
- Lab change: `ConnectDemo.kt` used the fixed default port 15002. It now uses 56460, so the demo does not meet a
  Connect server that already runs. No test or solution changed.
- New numbers: server classpath 213 jars and folders (old 212); plan 1,527 bytes (old 1,661; the plan holds the
  absolute path); connect 554 to 732 ms (old 14,794 ms on a busy Mac); VARIANT query 185 to 193 ms vs text 303 to 417
  ms (old 4,101 vs 6,951 ms). Bytes on disk, ANSI results, Kotlin plans: the same as before.
- Dropped (no run, no source read now): the "near impossible" quote of the kotlin-spark-api README (not in the README
  now; the lesson keeps only its version table, Spark 3.3.2); Spark 4.1 VARIANT shredding GA and "on by default";
  Spark 4.3 `variant_set`/`variant_insert`; Spark 4.1 Connect JDBC driver and Spark 4.3 changes to it; Spark 4.2 pipe
  aggregates and `|`; Spark 4.3 ASOF JOIN and type 2 flows; Iceberg v3 VARIANT; `pyspark-client`. "40% less time" is now
  the measured ranges.
- The restaurant kitchen picture is gone. Analogy: the coffee counter with slips (an order slip = the plan), the
  sealed envelope (NULL) for Spark 3 casts, the labelled moving box of the encoding lessons for VARIANT.

## Figures

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 0 Connect | The client sends a plan, and the server checks it | Sequence | Q4: two parties in turns; when the names are checked (at the action, on the server) is the point |
| 1 ANSI | none | Table in the body | Q2: the same expressions in two modes is a table of results, not a drawing |
| 2 VARIANT | The variant file is 41% of the text file | Chart (bars) | Q1: two measured sizes |
| 3 Kotlin | Catalyst pushes an expression, not a lambda | Compare | Q3: the same plan in two versions; the Filter and the scan differ |

`figshot.cjs batch-09`: 3 figures, 0 problems; light and dark looked at, wide and phone.

## Measured facts

| Fact | Result | Command |
|---|---|---|
| stubs 7 of 7 fail; solutions AnsiTest 4, VariantTest 3 pass | `7 tests completed, 7 failed`; 0 failures | `:bigdata:test`, `:bigdata:solutionTest --tests 'sfz.batch.l09.*'` |
| ConnectDemo lines (213 / 57 jars, 1,527 bytes, errors, [0, 100, 200], 5 jobs 7 tasks) | 3 runs, same except connect time | ConnectDemo |
| AnsiDemo, all lines | identical in 3 runs | AnsiDemo |
| VariantDemo: 126 / 49 + 76 bytes, schema, 8,086,693 / 3,343,970 bytes, times | 3 runs | VariantDemo |
| KotlinApiDemo: 3 plans equal, pushed filters, `[]` for the lambda, 24,095,043 | 3 runs | KotlinApiDemo |

Sources read now (lines with a source and no run): Spark 4.1 Connect overview (Spark 3.4, unresolved logical plans,
gRPC and Arrow batches, REPL default port 15002, SparkContext and RDD not supported); Spark 4.0.0 release notes (ANSI by
default SPARK-44444, VARIANT SPARK-45827, pipe syntax SPARK-49555, "Full API compatibility for the Java client");
Spark 4.1 ANSI compliance (default true, Java/Scala behaviour when off, storeAssignmentPolicy); Parquet
VariantEncoding.md (metadata dictionary, field ids sorted by name, binary search, shredding); kotlin-spark-api README.

## Not tested

- A Connect server on another machine or behind a proxy; `SPARK_REMOTE`; session isolation (Go deeper, sourced only).
- Shredding (Go deeper, says not tested).
- The worked example (file names, 14 lines) is made up and says so.

## Old video

None.
