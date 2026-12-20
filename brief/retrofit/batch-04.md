# batch-04 Hive: SQL on files, partitions and the metastore (format 2)

Generator: `brief/gen/batch04.py`. Record: `content/lessons/batch-04.json`. No stage.

## What changed

- 4 parts in the old order (343, 278, 255, 379 words); titles shortened to 40 characters or fewer. Part 2 (index 1)
  keeps the subject of the video `hive-partitions`: one directory per day, pruning, the `created_at` trap.
- The library picture is gone. The analogy is the shoebox of receipts (batch-01, store-11), one box per day with the
  date on the lid; the list inside the cupboard door is the metastore.
- Oracle compare (not runnable here) replaced by PostgreSQL 18.7 in the lab container against the DuckDB lake.
- `before`: batch-03, batch-01. Removed: opening, aside, stepper, flashcards. Lab: 5 steps (was 6), 3 hints (was 4).
- Minutes: 50, an estimate: parts 9.7, tries 14, lab 15, quiz 5, drill 4, video 4.1.
- No lab code, test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Table | A table is a metastore entry plus a directory | Anatomy | Q2: one thing (a table) and its parts (entry fields, directory, files); accent on `location`, the link |
| 2 Pruning | Only a filter on dt skips directories | Compare | Q3: the same query in two versions; accent on the one directory opened |
| 3 Metastore | The engine asks the metastore before it lists files | Sequence | Q4: three parties in turns; order (metastore before storage) is the claim |
| 4 Breaks | 350 small files take about 8 times as long as 7 | Bars | Q1: six measured times; accent on the first 350-file run |

No isometric scene: Q6 (places) is never first; the parts are lookups and measured times. `figshot.cjs batch-04`:
0 problems. Looked at light and dark, wide and phone; fixed one arrow in figure 1 that pointed at empty space.

## Measured facts (test Mac Apple M2 Max; Spark 4.1.4 local[2], DuckDB JDBC 2.0.0.1, JDK 21)

Raw: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-01/{sol04,stub04,demo04,pg04}.txt`.

| Fact | Result |
|---|---|
| Solution tests | PaymentsLakeTest 5 tests, 0 failures; stubs 5 completed, 5 failed (`NotImplementedError` in `writeByDay`) |
| SchemaOnReadDemo | 2 files 2000 rows sum 99302700; 3 files 3000 / 148955400; 4th: `Could not convert string '12.50 EUR' to INT64` |
| PartitionPruningDemo | 8 files in 7 directories (11-04 has two, part-00000 and part-00001); dt filter 1/8; created_at all 8 |
| MetastoreDemo | 0 / 70000 / 7 / 0 / 10000 / 1 of 10 |
| SmallFilesDemo, 3 runs | 7 files 0.6 MB 2.1, 2.7, 1.5 ms; 350 files 0.8 MB 18.5, 18.1, 16.3 ms (ratio 6 to 12, mean about 8) |
| PostgreSQL 18.7 (`postgres:18`, project batch-04, port 56380, `down -v` after) | `ERROR:  invalid input syntax for type bigint: "12.50 EUR"`; count 0 |

## Lines with a source and no run

| Fact | Source |
|---|---|
| MapReduce programs "hard to maintain and reuse"; several thousand tables, over 700 TB; partitions as subdirectories, buckets as files; metastore in a relational database | Hive paper, VLDB 2009 (pdftotext) |
| DROP on external keeps files, on managed deletes (trash without PURGE) | Hive docs, managed vs external |
| HMS runs without Hive since 3.0; MySQL, PostgreSQL, ...; Derby for simple tests | Hive Metastore 3.0 administration |
| Table over existing data has no partitions until REPAIR TABLE; MSCK form | Spark SQL REPAIR TABLE reference |
| DuckDB pushes partition filters into file skipping; auto-detects; infers DATE | DuckDB 2.0 hive partitioning docs |
| ListObjectsV2 up to 1,000 keys | S3 API reference |
| S3A directory rename copies each object | Hadoop S3A guide (read for batch-03) |
| `ALTER TABLE ... SET LOCATION` as a re-run fix; 30,000 and 50,000 listing arithmetic; worked-example sizes | Arithmetic / standard HiveQL, not run. Worked-example sizes are given as an assumption ("Say a day is ...") |

## Removed claims

| Claim | Reason |
|---|---|
| Spark `PartitionFilters: []` means nothing pruned; worked step "check PartitionFilters" | Not run now |
| `INSERT OVERWRITE` deletes then moves, readers see an empty day; two jobs mix files | No source read now |
| Hive 1-3 EOL 2024, Hive 4.2.1 August 2026 | Source read (true), cut for length |
| Trino and DuckDB read Hive tables; Iceberg uses HMS as catalog; REST catalogs; Thrift port 9083 | Cut; only the HMS doc fact kept |
| Spark `bucketBy`/`saveAsTable`, storage-partitioned joins | Not read now |
| Oracle ORA-01722 example | Cannot run Oracle here; replaced by PostgreSQL run |
| A streaming job writes 1,440 files a day | Cut (quiz keeps its own arithmetic) |

## Spoken lines of the old video that the new text no longer supports

Video `hive-partitions` (`videos/captions/HivePartitions.vtt`):

1. The library lines: "A library with every book on one long shelf has the same problem.", "The library's old fix: one shelf per year, with the year on a label.", "The shelf is a folder. The label is the folder's name. And the books are the payments." The lesson now uses day boxes of receipts.
2. "The answer arrives twenty minutes later." No run or source; not in the new text.
3. "In Spark, an empty list of partition filters means nothing was skipped." Not run; dropped from the text.

Numbers that agree with the runs: one file of eight, all eight, 1,095 days, about a thousand folders, 500 million directories.

## Not tested

- The site build. Hive itself (the demos use Spark's catalog and DuckDB). S3 listing speed.
