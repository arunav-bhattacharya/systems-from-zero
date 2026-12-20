# batch-01 Why big data systems exist, and when you don't need one (format 2)

Generator: `brief/gen/batch01.py`. Record: `content/lessons/batch-01.json`. No stage (not asked). Old record: format 1,
4 sections (about 2,700 words of prose), an opening, a closing, an aside, a stepper, flashcards.

## What changed

- 5 parts (268, 312, 280, 316, 305 words of prose). The old section 2 had two concepts (more readers, and the costs of
  machines), so it is two parts now: threads (measured) and machines (startup, stragglers, blocks).
- One running example: the 10 million payments of `PaymentFiles` (846 MB CSV, 393 MB Parquet).
- The coin-jar picture is gone. The analogy is the shoebox of receipts of store-11 (row store; strips in binders =
  column store), the same picture for the same idea; friends who take stacks = more readers.
- New keys: `format`, `before` (found-05, store-11), `analogy`, `in_your_world`, `mistake`, a figure or `no_figure`
  for each part. Removed: `opening`, `closing`, `aside`, the stepper, `flashcards`.
- No lab code, test or solution changed. Lab: same 9 tests, 5 steps, 3 hints.
- Minutes: 50, an estimate: 1,481 words of parts at 130 a minute (11), try boxes 14, lab 15, quiz 5, drill 5.
- No video belongs to this lesson (`content/videos.json`), so no spoken line to list.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Full scan | The slowest stage sets the speed of the scan | Flow | Q5: the bytes go through three stages (cache, memory, core). Q1 no: one measured speed, three runs of one number. Q4 no: nobody answers |
| 2 Threads | 12 threads scan about 5 times as fast as one | Chart (bars) | Q1: five speedups to compare |
| 3 Machines | Past 100 machines, startup is most of the job | Chart (bars) | Q1: five times to compare. The coordinator/worker order (Q4) is not the point of the text; the numbers are |
| 4 Fewer bytes | Two Parquet columns read 48 MB; the CSV, 1 GB | Chart (bars) | Q1: three measured byte counts. Q3 (row vs column) comes later; the compare block of the record shows the two layouts |
| 5 How big is big | none | no_figure | Three facts from one source and a list of cases with no order or relation |

No isometric scene: Q6 is never the first yes. `figshot.cjs batch-01`: 0 problems; light and dark, wide and phone
looked at. One fix after the look: the dashed startup mark of figure 3 crossed the row names on the phone; removed.

## Measured facts (test Mac: Apple M2 Max, 12 cores = 8 performance + 4 efficiency (`sysctl hw.perflevel*`), 32 GB; JDK 21 toolchain; DuckDB JDBC 2.0.0.1)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-01/demo01.txt`.

| Fact | Result | Command |
|---|---|---|
| Solution passes | 9 tests, 0 failures | `./gradlew -q :bigdata:solutionTest --tests 'sfz.batch.l01.*'` |
| Stubs fail | 9 tests completed, 9 failed | `./gradlew -q :bigdata:test --tests 'sfz.batch.l01.*'` |
| Files | CSV 846,132,887 B, Parquet 392,737,229 B; first CSV lines as in the text | `ls -l`, `head -4` |
| One core (ScanDemo x3) | 1.46 / 1.28 / 1.43 s = 581 / 661 / 592 MB/s; 1 TB 29 / 25 / 28 min (old: 0.7 GB/s, 24 min) | demo |
| Threads (x3) | 1: 1.34-1.39 s; 2: 1.7-1.9x; 4: 2.9-3.6x; 8: 4.1-4.8x; 12: 4.9-5.1x | demo |
| Bytes read (x3) | CSV 878 MB / 1.0 GB / 1.0 GB in 0.29-0.39 s; Parquet all 390.7 MB, 0.20-0.23 s; Parquet 2 cols 47.7 MB, 16-22 ms | demo |
| 1 TB numbers of part 3 and the worked example | 2,060 / 260.25 / 80.13 / 62.15 / 60.27 s; 74.0 s; 15.4 GB; 5.13 s; drill 670 s | the formula of `clusterSeconds` in Python; lab tests assert 7,451 blocks, 20.13 s, 34 machines, 30 GB |

## Lines with a source and no run (read in this session)

| Fact | Source |
|---|---|
| ~1,800 machines, grep through ~1 TB in ~150 s with about a minute of startup; bad disk 30 MB/s to 1 MB/s; sort 44% longer without backup tasks; machine failures are common | MapReduce paper, OSDI 2004, sections 3, 3.6, 5.1, 5.2 (pdftotext) |
| HDFS `dfs.blocksize` 134217728 | hdfs-default.xml (stable docs) |
| Spark `spark.sql.files.maxPartitionBytes` 128 MB | Spark 4.3.0 docs, performance tuning (the lab uses Spark 4.1.4; the setting exists since 2.0.0) |
| Tigani: most customers < 1 TB; 90% of queries < 100 MB for customers > $1,000/yr; very few TB queries | motherduck.com "Big Data is Dead" |

## Removed claims

| Claim | Reason |
|---|---|
| Table of HDD 200 MB/s, SATA 500, NVMe 3 GB/s, 10 Gb/s link | No run, no source read; 500 MB/s and 3 GB/s stay only as stated assumptions of the examples and the lab |
| One core reads CSV at 0.7 GB/s | Re-measured: 581-661 MB/s |
| MapReduce machines: 2 CPUs, 2-4 GB, 100 Mb/s or 1 Gb/s | Source checked but cut for length |
| AWS machine with 1,920 vCPUs and 32 TiB (Dec 2024); Tigani's 1-core-to-64-core instance growth | Aside removed; not read now |
| Spark 4.3 `spark.sql.optimizer.singleTaskExecution.enabled` | Not checked; cut |
| DuckDB 2.0 async reads for object storage | Not checked; Go deeper says it generally |
| GFS: broken parts are the normal state | Replaced by the MapReduce paper line on failures |
| COST paper details | Now in found-05; `before` points there |
| Track map (lessons 3-8, 9-12, ...) | Calendar-like and not needed |

## Not tested

- The page in the site build (not run, by the task).
- The time of the first write of the two files (the demo's message says about 10 s; not timed).
