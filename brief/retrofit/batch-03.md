# batch-03 HDFS and MapReduce: the ideas that survived (format 2)

Generator: `brief/gen/batch03.py`. Record: `content/lessons/batch-03.json`. No stage. Old record: format 1, 5 sections,
opening, closing, aside, stepper, flashcards.

## What changed

- 5 parts in the old order (304, 319, 271, 267, 318 words). Part 2 (index 1) keeps the subject of the video
  `mapreduce`: map, hash partition, shuffle, reduce, and the re-run after a lost machine.
- The library picture is gone from the text. The analogy is the shoebox of receipts with one tray for each shop
  (sql-04), now at three branches; the owner branch of a shop = the reducer of a key; a note "shop 17: 12" = combiner.
- `before`: batch-02, batch-01. Removed: opening, closing, aside on skew (now one sentence in Go deeper), stepper, flashcards.
- Part 4 reads the Spark plan as a code block plus a table, and has `no_figure` (the brief: plans are code, not drawings).
- No lab code, test or solution changed. Lab: 11 tests, 5 steps (was 6), 3 hints.
- Minutes: 55, an estimate: 1,479 words of parts (11), try boxes 13, lab 15, quiz 5, drill 5, video 5.8.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 HDFS | A 300 MB file is three blocks: three tasks | Anatomy | Q2: one file and its parts (blocks). Q1 no: sizes are not compared. The replica placement (Q6) comes later in the order and stays in the text |
| 2 Map/shuffle/reduce | Each approved goes to reducer 1 | Sequence | Q4: three map tasks and one reducer talk in turns, and the order (pairs arrive, then sort and reduce) is the point; the brief names "a shuffle between map and reduce" as a sequence |
| 3 Combiner | Unique payment ids gain nothing from a combiner | Chart (bars) | Q1: four record counts. The accent is on the unique-key bar, because the 100-record bar is too thin to carry an accent |
| 4 Spark plan | none | no_figure | The plan is code and the mapping is a table |
| 5 Object storage | On S3, the rename copies one file at a time | Compare | Q3: the same commit in two versions (HDFS one atomic rename, S3A copy of each object) |

No isometric scene (Q6 never first). `figshot.cjs batch-03`: 0 problems after one fix (phone anatomy was 20 units off
centre). Looked at light and dark, wide and phone; the HDFS panel of figure 5 first had one arrow only, redrawn with
three arrows so the two panels show the same objects.

## Measured facts (test Mac Apple M2 Max; Spark 4.1.4 local mode, JDK 21 toolchain)

Raw: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-01/{sol03,demo03}.txt`.

| Fact | Result |
|---|---|
| Solution tests | MapReduceTest 9, SparkWordCountTest 2: 11 tests, 0 failures; stubs: 11 completed, 11 failed |
| SplitsDemo | 300 MB file (300,000,002 bytes): 3 partitions at 128m, 9 at 32m |
| Trace | map lines, reducers r0/r1/r2, 9 records 108 bytes, output declined=2 approved=5 refunded=2 (as old) |
| Trace with combiner | 7 records 84 bytes; status 1,000,000 -> 100 records; payment id 1,000,000 -> 1,000,000 |
| SparkWordCountDemo plan | as in the text (same as old, ids `#6`, `plan_id=15`) |
| Block sizes in figure 1 | 128 MiB, 128 MiB, 31,564,546 bytes (30.1 MiB) computed from the file size |
| Java hash of approved/declined/refunded mod 3 and mod 4 | 1/0/2 and 3/2/3 (Python re-implementation of String.hashCode) |

## Lines with a source and no run

| Fact | Source |
|---|---|
| NameNode/DataNode roles, block report, user data never through the NameNode, 128 MB typical block, placement (local, then two nodes in one remote rack) | HDFS Architecture guide (stable) |
| 3 copies by default | hdfs-default.xml `dfs.replication` 3 |
| maxPartitionBytes 128 MB | Spark 4.3.0 tuning docs |
| MapReduce 2004; master, map/reduce, partition rule; 200 of 1,746 workers killed, 933 s, 5% over normal; backup tasks: 44% longer without | MapReduce paper, sections 3.6, 5.3, 5.4 (pdftotext); the `&`-rule is Hadoop's HashPartitioner, as in the lab KDoc |
| `polygenelubricants` hash = Int.MIN_VALUE | asserted by `MapReduceTest`, which passed |
| Shuffle writes many intermediate files on disk | Spark RDD Programming Guide, Performance Impact |
| From 2015, S3/ADLS/GCS started replacing HDFS (durability, low cost) | Lakehouse paper, CIDR 2021 (pdftotext) |
| ListObjectsV2 returns at most 1,000 keys | S3 API reference |
| S3A directory rename: copies each object, time in proportion to the files, not atomic, can fail partway | Hadoop-AWS (S3A) guide |
| S3 strong read-after-write and list consistency, Dec 1 2020 | AWS announcement |
| S3 Express One Zone `RenameObject`, atomic, June 18 2025 | AWS announcement |
| RDD paper NSDI 2012, lineage | title and venue from the old lesson's link; the idea is in the Spark guide quote above. Not re-read |

## Removed claims

| Claim | Reason |
|---|---|
| A 2004 machine had two 160 GB disks; network 100 Mb/s or 1 Gb/s; data locality because the network was scarce | Cut for length (the paper confirms them) |
| GFS 64 MB chunks, about 100 bytes per file of metadata; GFS deeper section (227 machines, 155 TB, 60 MB) | GFS paper not read now |
| 1 TB through a 1 Gb/s link takes over two hours | Arithmetic, cut for length |
| One Amazon machine reads S3 at up to 100 Gb/s | Not read now |
| Delta Lake paper: LIST tens to hundreds of ms, a million objects in about 100 s, 100-200 ms first byte | Not read now |
| S3 conditional writes 2024 (If-None-Match Aug, If-Match Nov), Express appends, S3 Tables Dec 2024, Classmethod rename test, Snowflake paper | Not read now |
| Spark speculation defaults (100 ms, 0.9 quantile, 1.5/3x multiplier) | Not read now; Go deeper names only `spark.speculation` |
| "Nobody should start a new project by writing MapReduce jobs"; Hadoop lives on as S3A | Opinion; cut |
| Kafka picks a partition by a hash of the key (old table) | Not checked; cut |

## Spoken lines of the old video that the new text no longer supports

Video `mapreduce` (`videos/captions/MapReduce.vtt`):

1. "Picture a city library on the night of its yearly count." and each later library line ("forty branches", "owner branch", "a lost note is just written again from the books"). The lesson uses the receipts at three branches now.
2. "One terabyte, through a link that moves 125 megabytes a second, takes over two hours." Not in the new text (true arithmetic).
3. "on a machine with two to four gigabytes" Not in the new text (the paper says 2-4 GB).
4. "With four, approved goes to reducer three, not one." Not in the text; the Java hash gives 3 for mod 4, so it is correct.

No spoken number is wrong: 9 pairs, reducers 0/1/2, approved=5, 200 of 1,746, 933 vs 891 s, 5% all agree.

## Not tested

- The site build. The `Math.abs` remark and the KDoc rules were read, not run separately (the tests cover them).
