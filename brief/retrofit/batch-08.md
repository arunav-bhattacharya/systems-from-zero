# batch-08 The optimizer, AQE, skew and caching (format 2)

Generator: `brief/gen/batch08.py`. Record: `content/lessons/batch-08.json`. No stage.
Test Mac: Apple M2 Max, Spark 4.1.4 local mode, JDK 21. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-06/b08/`.

## What changed

- 4 parts, as the old lesson, 1,399 words of prose. Part index 2 keeps the subject of the video `skew-aqe`.
- The old times (AqeDemo 10,458 / 4,765 ms, CacheDemo 2,733 / 10,974 ms ...) came from a very busy laptop. The new
  runs are about 25 to 30 times shorter: AqeDemo 325 to 406 / 200 to 300 ms; CacheDemo 361 to 367 / 87 to 117 ms. Text
  and figures use the new runs. The cheap result now gains a little from the cache (160 to 180 ms to 109 to 122 ms),
  and its fill (320 to 343 ms) still costs more than it saves.
- Dropped (no run, no source read now): the Databricks TPC-DS numbers for AQE (32 queries, 8 times); the Spark 4.3
  claims (shuffled hash join switch on by default, single-task mode); the Iceberg statistics line; Bloom runtime filters.
- The supermarket tills picture is gone (two tills are the course's picture for clocks and concurrent writers). The
  analogy is now the coffee counter with slips on a rail (work queue) for skew, and a sticky note (cache entry) for
  the cache.
- No lab code changed. Minutes: 55, an estimate (1,399 words = 11, tries 17, lab 15, quiz 5, drill 4, video 4.8).

## Figures

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 0 Catalyst | Catalyst moves each part of the filter to its table | Compare | Q1, Q2 no (the plan text itself is code in the try box); Q3: the same plan tree before and after the rules, the Filter sits at another place |
| 1 AQE | AQE switches to a broadcast after the map stages | Sequence | Q4: AQE in the driver, the map stages and the join stage in turns; the order (sizes known only after the map stages) is the point |
| 2 Skew | The busiest task drops from 346,023 to 86,635 rows | Chart | Q1: four measured counts, with the median as a mark (wide only; on the phone the mark crossed the labels, so the lead gives the median) |
| 3 cache() | A cache cuts the costly reports to a quarter | Chart | Q1: four measured times |

No isometric scene. `figshot.cjs batch-08`: 0 problems; light and dark looked at, wide and phone.

## Measured facts

| Fact | Result | Command |
|---|---|---|
| stubs: 9 of 11 fail; solutions 11/11 | `11 tests completed, 9 failed`; CacheTest 4, OptimizerTest 3, SkewTest 4, 0 failures | `:bigdata:test`, `:bigdata:solutionTest --tests 'sfz.batch.l08.*'` |
| OptimizerDemo plans, 100 rules tried, 6 changed the plan (names) | identical in 3 runs | OptimizerDemo |
| AqeDemo: estimate 3.9 MiB, 747 rows, AQE off 1 job, 8,657,004 bytes, 325 to 406 ms; AQE on 5 jobs [4, 4, 1, 4, 1], 8,656,999 bytes, 200 to 300 ms, final plan | 3 runs | AqeDemo |
| SkewDemo: 43,593 / 346,023; defaults unchanged; scaled 19 tasks, 86,635; salted 125,793 | identical in 3 runs | SkewDemo |
| CacheDemo: times above; 4,342,856 and 8,245,592 bytes in memory; 14,547,753 bytes of files | 3 runs | CacheDemo |
| skewedPartitionFactor 5.0, threshold 268435456b, cbo.enabled false, batchSize 10000, storageLevel after cache() memory and disk, dynamicPartitionPruning true | printed by Spark 4.1.4 | scratch config checks (deleted after the run) |

Sources read now: Spark 4.1 performance tuning (AQE since 3.2.0, skew join for sort-merge join, its two thresholds,
"not as efficient as planning a broadcast hash join in the first place", the in-memory columnar cache); Armbrust et al.
SIGMOD 2015 (rules by pattern matching, batches run to a fixed point), with `pdftotext`.

## Not tested

- `ANALYZE TABLE` and the cost-based optimizer (Go deeper) were not run.
- The worked example (61 million rows, 6 GB, 18 GB partition) is made up and says so.

## Old video `skew-aqe` (section 2)

No spoken number is wrong: 43,593, 346,023, eight times, 5 times the median and 256 MB, 4 pieces, 19 tasks, 86,635,
125,793 all match the new runs. Different from the lesson: the video's supermarket with 16 tills and a trolley; the
lesson now uses the coffee counter with slips (an office order of 40 coffees under one name).

## Analogy

The coffee counter with slips on a rail (the course's work queue): slips go to a barista by customer name, so one big
order is one hot key. A sticky note (the course's cache entry) for `cache()`. Both reused for the same idea.
