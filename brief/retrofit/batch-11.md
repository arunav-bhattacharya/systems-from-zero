# batch-11 Lakehouse tables with Apache Iceberg (format 2)

Generator: `brief/gen/batch11.py`. Record: `content/lessons/batch-11.json`. No stage (the task said: no stage).

## What changed

- 6 parts, 1,860 words of prose (333, 363, 320, 300, 219, 327). The old 4 sections became 6 parts: the old
  section 3 (commit, catalog and S3, time travel) is now three parts (commit race, where the pointer lives, time travel).
- Part index 1 keeps the subject of the video `iceberg-snapshots`: the metadata tree.
- New keys: `format`, `before` (batch-04, batch-05), `analogy`, `in_your_world`, `mistake`, one figure per part.
  Removed: the aside, the stepper of old section 3, `opening`, `closing`, flashcards.
- Analogy: a deploy folder with `releases/` and the `current` link. Chosen because it is a scene of backend work and
  its things do what Iceberg does: a release folder written in full (a snapshot), one link moved in one step (the
  pointer), old folders kept for a rollback (time travel). It breaks at the race (a deploy moves the link with no
  check). Not used by any other lesson (checked with `analogies.py`). The course picture "a photo = a snapshot" is
  not reused for another idea. The old lesson used a café menu board; the video still does.
- Lab: same task and same 8 tests; 5 steps (was 6), 3 hints (was 4).
- Lab code change: the demo folders. The demos of batch-11 wrote to `build/l09`, batch-12 to `build/l10` (also used by
  the batch-10 demo `DemoStar`) and batch-15 to `build/l12`. Now they write to `build/l11`, `build/l12` and `build/l15`,
  so no two lessons share a folder. Only path strings and comments changed. No test or solution changed.
- Minutes: 65, an estimate: 1,860 words at 130 a minute (14), try boxes (21), lab 5 steps (15), quiz 5, drill 4,
  video 4. Rounded to 65 by the generator.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Folder vs table | A folder reader sees tables that no write made | Compare | Q3: the same reader on two versions of a table; the drawing shows 9 counts against 4. Q1 no: the point is which counts exist, not their size. Q2 no |
| 2 Metadata tree | One pointer leads down four levels to the data | Anatomy | Q2: one piece of data (the metadata of one table) and its parts. Q1 no |
| 3 Commit race | Two writers race, and the loser builds again on v3 | Sequence | Q4: writer A, the pointer, writer B in turns; the order (A swaps first, B refused, B retries) is the point |
| 4 The catalog | A catalog holds the pointer that a folder cannot hold | Compare | Q3: one commit in two versions; the drawing shows where the swap happens (rename in a folder, or a pointer in a catalog). Q1, Q2 no |
| 5 Time travel | An old snapshot still reads its own 1,000 rows | Flow | Q5: one table goes through three states (snapshots). Q1 no: the row counts label the states. Q4 no: no parties talk |
| 6 Evolution | The file keeps id 4, so a rename changes no file | Anatomy | Q2: one data file schema and its fields matched to the table schema by id. Q3 was a candidate (before and after the rename), but Q2 comes first |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs batch-11`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, JDK 21 toolchain, Spark 4.1.4, Iceberg 1.12.0 from `labs/bigdata/build.gradle.kts`)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-11/b11/`.

| Fact | Result | Command |
|---|---|---|
| Solution passes all 8 tests | 8 tests, 0 failures (MetadataWalkTest 3, PaymentsTableTest 5) | `./gradlew -q :bigdata:solutionTest --tests 'sfz.batch.l11.*'` |
| Stubs fail all 8 (lab step 1) | `8 tests completed, 8 failed` | `./gradlew -q :bigdata:test --tests 'sfz.batch.l11.*'` |
| Folder reader counts, Iceberg reader counts | `[0, 1000, ..., 8000]` and `[0, 8000, 16000, 24000]`, three runs the same | `AtomicCommitDemo` x3 |
| Metadata tree: v1..v4, 3 manifest lists, 3 manifests, version-hint 4, format-version 2, spec `day` on source-id 6, `added_files 3` each, amount ranges 149..250,067 etc., rows 334/333/333 | as in the text | `MetadataTreeDemo` |
| Both writers from v2, A to v3, `CommitFailedException: Version 3 already exists`, B to v4; 2,000 / 1,000 / 1,000 rows | as in the text | `CommitDemo` |
| One-day filter plans 1 of 3 files; `amount_cents = 4`; 0 files rewritten; spec 0 3 files 3,000 rows, spec 1 12 files 1,000 rows; bucket folder; v3 `next-row-id 100`; `_row_id` | as in the text | `EvolutionDemo` |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| ListObjectsV2 returns up to 1,000 keys per request | AWS S3 API reference, ListObjectsV2 |
| Commit = atomic swap of the metadata file; optimistic concurrency; retry writes a new tree on the current state; basis for serializable isolation; readers use a consistent snapshot "without holding a lock"; work reused across retries | Iceberg docs, Reliability |
| File system tables: uuid file renamed to `v<V+1>.metadata.json`, retry on a failed rename, atomic rename on HDFS, the scheme deprecated, unsafe on object stores and local file systems, removed in v4 | Iceberg spec, "File System Tables" |
| Metastore tables: check-and-put of a pointer | Iceberg spec, "Metastore Tables" |
| Retry rules: appends always apply, replace checks files, schema changes check the schema | Iceberg spec, "Commit Conflict Resolution and Retry" |
| v4 allows relative locations | Iceberg spec, "File Locations in Metadata" |
| Add, drop, rename, widen, reorder are metadata changes; unique ids; name-based formats can un-delete a column; each partition layout plans files separately | Iceberg docs, Evolution |
| S3 If-Match conditional writes, posted 25 November 2024; the earlier If-None-Match launch linked from it (URL with 2024/08) | AWS What's New, November 2024 |

## Removed claims

| Claim | Reason |
|---|---|
| Iceberg 1.12.0 released September 2026; Spark 4.1.4 is the newest Spark that Iceberg 1.12 supports | No source read; the text names the versions of the lab build |
| A folder of 50,000 files takes 50 requests | Arithmetic from the 1,000-key limit; cut for length (the limit stays) |
| Delta Lake docs ask S3 writers to go through one Spark program or a DynamoDB lock table | No source read in this session |
| The 2021 lakehouse paper (old aside) | No source read; the aside is gone |
| v3 geometry/geography types and nanosecond timestamps | No source read; deeper keeps deletion vectors, VARIANT, default values, row lineage only as the old text did; not measured except row lineage |
| v4 draft "root manifest" | No source read; deeper keeps the spec fact about relative paths and the removed file system scheme |
| The worked example's history output (times and ids) | Not a run; the worked example now shows the queries only |

## Spoken lines of the old video `iceberg-snapshots` that the new text no longer gives

The video uses the café board picture ("a snapshot is a whole board, a manifest is a panel"). The lesson now uses the
deploy folder. No spoken line is wrong about Iceberg. The numbers it says (four metadata files, three manifests, two
reused, amounts 149 to 250,067 cents) match the new run. Lines that the text no longer gives:

1. "Picture a café changing its menu. The owner swaps the price cards on the wall one at a time." (old analogy)
2. "A table of a million files gets a new million-line list, for a change that adds ten." (illustration, no run)
3. "In café terms, a snapshot is a whole board, a manifest is a panel, and the data files are the price cards."

## Checks

- `python3 site/validate.py content/lessons/batch-11.json`: 0 errors, 1 warning (info line).
- `figshot.cjs batch-11`: 0 problems.

## Not tested

- The S3 conditional writes (no S3 in the lab).
- The lab steps 3 and 4 counts with a half-done stub (only all-stub and solution runs).
- The page in the site build.
