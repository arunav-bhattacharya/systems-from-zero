# batch-12 Row-level changes, compaction and catalogs (format 2)

Generator: `brief/gen/batch12.py`. Record: `content/lessons/batch-12.json`. No stage.

## What changed

- 6 parts, 1,949 words of prose (321, 305, 333, 360, 308, 325). The old section 0 (COW, MOR, deletion vectors) is now
  two parts: the write modes (index 0, the subject of the video `iceberg-deletes`) and the kinds of delete files.
  Old sections 1 to 4 keep their subjects (compaction, clean-up, catalogs, other formats). REST catalogs moved into the
  catalog part.
- New keys: `format`, `before` (batch-11, batch-05), `analogy`, `in_your_world`, `mistake`, a figure or a
  `no_figure` for each part. Removed: the stepper, `opening`, `closing`, flashcards. The `compare` (Iceberg and Delta file
  trees) stays, rewritten to the facts of the Delta protocol.
- Analogy: the printed price list of a shop, with a stapled correction sheet. Reprint = copy-on-write, a correction
  sheet = merge-on-read, a clean reprint after ten sheets = compaction, old lists in a drawer = old snapshots. Chosen
  because a printed list, like a Parquet file, cannot change, and the cost of sheets falls on the reader. The old video
  uses a notebook in ink, but the notebook is the course picture of a log, so it is not reused for a data file. The
  word "slip" is also kept out (the coffee-counter slip is a work queue item).
- Lab: same task, same 7 tests; 5 steps, 3 hints (was 4). No test or solution changed. The demo folder moved from
  `build/l10` to `build/l12` (see batch-11.md); the try box and its `sqlite3` path say `bigdata/build/l12/catalog.db`.
- Minutes: 60, an estimate: 1,949 words at 130 a minute (15), try boxes (18), lab (15), quiz 5, drill 4, video 4.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Write modes | Copy-on-write wrote 3.1 MB to change 30 rows | Chart (bars) | Q1: three numbers to compare (3.1 MB, 12.3 KB, 8.7 KB) |
| 2 Delete files | A position delete names a file and a row | Anatomy | Q2: one file (a position delete file) and its parts (file_path, pos). Q1 no |
| 3 Compaction | Compaction turned 15 files and 12 deletes into 1 | Compare | Q3: one day of the table before and after. Q1 no: the counts label two states. Q2 no |
| 4 Expire, orphans | The cut-off keeps the file of a job that runs now | Sequence | Q4: running job, folder, cleanup in turns; the order (file written, cleanup refused, cleanup with a day cut-off) matters |
| 5 Catalog | The second UPDATE matches no row, so B fails | Sequence | Q4: writer A, the catalog row, writer B; the order of the two UPDATEs is the point |
| 6 Other formats | no figure | - | The record `compare` shows Iceberg and Delta as two file trees; the other facts are single facts of three products, a drawing repeats the compare |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs batch-12`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max; Spark 4.1.4, Iceberg 1.12.0)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-11/b12/`.

| Fact | Result | Command |
|---|---|---|
| Solution passes 7 tests | PaymentCorrectionsTest 4, TableMaintenanceTest 3, 0 failures (the first run failed because the results folder vanished during the run, likely another writer; the second run passed) | `:bigdata:solutionTest --tests 'sfz.batch.l12.*'` |
| Stubs fail 7 | `7 tests completed, 7 failed` | `:bigdata:test --tests 'sfz.batch.l12.*'` |
| COW 3.1 MB, 299,970 rows copied; MOR v2 6.4 KB + 5.9 KB; MOR v3 7.3 KB + 1.4 KB, 3 DVs; reader opens 6+3 and 6+1; positions 0, 1000, 2000 | same in three runs | `RowLevelDemo` x3 |
| 15 snapshots, 15 data files of 44.4 KB, 12 deletes, 15 tasks; 666.1 KB rewritten into 1; 2 `replace`; counts 59,940 / 60 | same in three runs; new file 632.9, 633.8, 645.0 KB | `CompactionDemo` x3 |
| 18 files on disk, 3 live; first snapshot 1000 rows; expiry deleted 15 data files, 5 manifests, 5 manifest lists; 3 left; `Cannot find snapshot with ID ...`; `interval less than 24 hours`; 00099 removed, 00100 kept | as in the text | `CleanupDemo` |
| Catalog row 00000 to 00003; `CommitFailedException: Cannot commit: stale table metadata`; 2,000 rows; sqlite3 row | as in the text; sqlite3 3.54.0 | `CatalogDemo`, `sqlite3 -line ...` |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| `write.merge/update/delete.mode` default `copy-on-write`; target file size 512 MB | Iceberg docs, Configuration |
| bin-pack default, `min-input-files` 5, target 512 MB, `delete-file-threshold` default 2147483647, `partial-progress.enabled`, `remove-dangling-deletes`; `expire_snapshots` default 5 days, `retain_last` 1; `remove_orphan_files` default 3 days; purposes of `rewrite_position_delete_files`, `rewrite_manifests` | Iceberg docs, Spark procedures |
| Position deletes (file, pos from 0), deprecated in v3; equality deletes use field ids, not allowed in v4; DV bitmap in Puffin; at most one DV per data file in a snapshot, writers merge | Iceberg spec |
| The JDBC commit `UPDATE iceberg_tables ... AND metadata_location = ?` | Iceberg 1.12.0 runtime jar, `org/apache/iceberg/jdbc/JdbcUtil.class` (strings read with Python) |
| REST: `GET`/`POST /v1/{prefix}/namespaces/{namespace}/tables/{table}`, requirements and updates, 409 = CommitFailedException, `X-Iceberg-Access-Delegation` | Iceberg REST OpenAPI yaml (main) |
| Delta: commit files zero-padded to 20 digits in `_delta_log/`, add/remove actions, checkpoints, version ratified at most once, deletion vectors | Delta PROTOCOL.md |
| Hudi: COW writes new base files; MOR writes log files merged at query time or in compaction | Hudi docs, Table types |
| DuckLake: catalog database with transactions and primary keys; data in Parquet; 1.1 needs DuckDB 2.0.0+ | DuckLake docs and spec introduction |

## Removed claims

| Claim | Reason |
|---|---|
| Hive: 350 small files about ten times slower than 7 | Measured in another lesson, not in this session |
| Polaris a top-level project since 2026; Unity Catalog serves REST since 0.7 | No source read; the text names them as REST servers only |
| Delta 4.4.1 (October 2026), Hudi 1.2.1, DuckLake 1.0 in April 2026 | No source read (DuckLake 1.1 and DuckDB 2.0.0 stay, from the docs) |
| Delta S3 docs ask for a single writer or a DynamoDB lock table; UniForm | No source read |
| Hudi index from key to file | The page read does not say it |
| DuckLake: PostgreSQL manages thousands of commits a second; one commit covers several tables; PostgreSQL, SQLite, DuckDB as catalog | No source read for these |
| Tagging a snapshot so expiry skips it | Cut for length |

## Spoken lines of the old video `iceberg-deletes` that the new text does not support

1. "The same 30 refunds wrote 6.4 KB of new rows and 7.4 KB of delete files." The delete files are now 5.9 KB (three runs).
2. "About 14 KB, instead of 3.1 MB." Now 12.3 KB.
3. "In the demo, all three vectors fit in one 1.7 KB file." Now 1.4 KB.
4. "After five batches, each day has 5 small data files and 5 delete files, and every read opens 33 files." Not measured.
5. The notebook in ink and "pin a slip" picture: the lesson now uses a printed price list (the notebook is the log of the course).

## Checks

- `python3 site/validate.py content/lessons/batch-12.json`: 0 errors, 1 warning (info line).
- `figshot.cjs batch-12`: 0 problems.

## Not tested

- A REST catalog server, Delta, Hudi and DuckLake (no run; sources only).
- Lab step counts with a half-done stub.
