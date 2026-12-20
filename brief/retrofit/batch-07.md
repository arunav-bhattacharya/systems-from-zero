# batch-07 The shuffle, partitioning and joins (format 2)

Generator: `brief/gen/batch07.py`. Record: `content/lessons/batch-07.json`. No stage.
Test Mac: Apple M2 Max, Spark 4.1.4 local mode, JDK 21. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-06/b07/`.

## What changed

- 5 parts, as the old lesson, 1,708 words of prose. Part index 4 keeps the subject of the video `shuffle-join`
  (sort-merge join or broadcast).
- The post office picture is gone: the post office clerk is the course's picture for one thread. The analogy is now
  receipts sorted into labelled trays (the picture of the lesson on GROUP BY for a group), and a photocopied price
  list for a broadcast.
- Part 1 (small blocks, push-based shuffle, shuffle services) has no run: each number is from the Magnet paper
  (read now, `pdftotext`) or the Spark 4.1 docs, and the text says "Not measured on the test Mac".
- Dropped (no run, no source read now): Celeborn top-level date and release 0.7.0, the users Alibaba, Shopee,
  Bilibili; BigQuery's shuffle tier; Spark 4.3 Real-time Mode pipelined shuffles; Apache Uniffle; "spot machines";
  "Spark isn't the first system to spend more on envelopes".
- No lab code changed. Minutes: 60, an estimate (1,708 words = 13, tries 18, lab 15, quiz 5, drill 4, video 5.2).

## Figures

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 0 What a shuffle writes and fetches | A reduce task fetches its block by its offsets | Sequence | Q4: map task, local disk, reduce task in turns; the order write, wait for all maps, fetch by offsets is the point (the brief's "shuffle between map and reduce") |
| 1 Small blocks, and two fixes | Push-based shuffle turns small reads into one | Compare | Q1 no (the text keeps two times, 4 hours and 5 minutes; block sizes are worked in the try); Q3: the same shuffle in two versions, the path to the reduce task differs |
| 2 Hash, range or round robin | none | Table | four operations with the same four properties: a table in the body, `no_figure` |
| 3 How many shuffle partitions | 2,000 reduce tasks take 16 times as long as 4 | Chart | Q1: four measured times |
| 4 Move both sides, or copy the small one | A broadcast moves 500 rows, and no payment | Compare | Q3: one join two ways; the drawing shows the payments through an Exchange or straight to the join |

No isometric scene: Q6 is never the first yes. `figshot.cjs batch-07`: 0 problems; light and dark looked at.

## Measured facts

| Fact | Result | Command |
|---|---|---|
| stubs fail 8/8, solutions pass 8/8 | `8 tests completed, 8 failed`; ShuffleTest 8 tests, 0 failures | `:bigdata:test`, `:bigdata:solutionTest --tests 'sfz.batch.l07.*'` |
| ShuffleFilesDemo: files, sizes, offsets, 13,680,787 bytes | identical in 3 runs | ShuffleFilesDemo |
| 911,018 and 780,557 bytes | arithmetic on the measured offsets | |
| PartitioningDemo plan lines, rows per partition, 2 jobs for orderBy, coalesce(2) stage of 2 tasks | identical in 3 runs | PartitioningDemo |
| ShufflePartitionsDemo: 4 p 53 to 67 ms, 200 p 207 to 246, 2,000 p 673 to 839, AQE 49 to 53; bytes 20,633 / 62,436 / 116,064 | 3 runs | ShufflePartitionsDemo |
| JoinDemo: sort-merge 167 to 233 ms and 1,001,000 records / 9,420,702 bytes; broadcast hint 59 to 62 ms, 2,000 records; shuffled hash 120 to 137 ms; default broadcast 87 to 112 ms | 3 runs | JoinDemo |
| advisoryPartitionSizeInBytes 67108864b, autoBroadcastJoinThreshold 10485760b | printed by Spark 4.1.4 | scratch config check (see batch-06 note) |

Sources read now: Magnet paper (VLDB 2020): block sizes for 150 GB / 1,000 maps, "only around 10s of KBs", around 15%
of resources wasted, four hours vs a little more than five minutes, nearly 30% faster jobs. Spark 4.1 config docs:
`spark.shuffle.push.enabled` false, since 3.2.0, "only supported for Spark on YARN with external shuffle service", not
suited for short jobs. Spark 4.1 Kubernetes docs: External Shuffle Service under Future Work. Celeborn home page:
"an intermediate data service" for shuffle and spilled data. Spark 4.1 RDD guide: shuffle cost. Spark 4.1 tuning:
AQE coalescing, "a large enough initial number", Storage Partition Join.

## Not tested

- Push-based shuffle, a remote shuffle service and Kubernetes: no run, sources only.
- The 500 GB / 7,800 partitions line and the worked example are arithmetic.

## Old video `shuffle-join` (section 4): lines now different

- "In the demo, it took 91 milliseconds, against 165 for the sort-merge join. About half." New runs: default
  broadcast 87 to 112 ms, sort-merge 167 to 233 ms. The "about half" still roughly holds; the exact 91 and 165 are
  not in the lesson.
- The post office picture (clerks, vans, photocopy of the district list): the lesson now uses receipt trays and a
  photocopied price list. Not a wrong fact.
- Other spoken facts (1,000,500 rows moved by the join, four stages, about 9.4 MB, 10 MB threshold, 2 GB to 100
  executors is 200 GB) agree with the new runs and text.

## Analogy

Receipts sorted into labelled trays, one tray per accountant: the course's picture for a group, here the same idea
(rows grouped by key). The photocopied one-page price list for a broadcast join. Nearest to the topic: a payment
row needs one value from a small table.
