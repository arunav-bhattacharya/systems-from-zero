# model-05 Wide-column stores with Cassandra (format 2)

Generator: `brief/gen/model05.py`. Record: `content/lessons/model-05.json`. Old record: format 1, 4 sections, opening,
closing, flashcards, one stepper.

## What changed

- 6 parts, 1,942 words of prose (376, 345, 308, 299, 328, 286). The old section 3 (tombstones) is two parts: the
  delete as a write (zombies, TTL) and the tombstone storm. The old section 4 is two parts: ALLOW FILTERING with SAI,
  and the LWT.
- Part index 0 keeps the subject of the video `wide-column` (partition key, clustering columns, token, query rules).
- New keys: `format`, `before` (model-02, model-01), `analogy`, `in_your_world`, `mistake`, a figure or `no_figure`
  for each part. Removed: `opening`, `closing`, `flashcards`, the stepper.
- Analogy: the statement of one bank account (a partition), a correction is a new dated line, a cancel is a "void"
  line (a tombstone). Why: the reader works with payments and ledgers, and a ledger never erases a line, which is the
  write path of Cassandra. The old picture, a drawer of slips, is out: the course uses a filing cabinet drawer for
  the undo log. The commit log reuses the notebook of the write-ahead log.
- Lab: no change to tests or solutions. The demo `TombstoneDemo.kt` keeps the change of the earlier writer: the
  environment variable `CASSANDRA_PORT` picks the port (default 9042), so a writer can run it on a private port.
  The lesson text does not use the variable.
- Lab steps no longer say "ten tests pass now" after step 4 (not checked with a half-done stub).
- Minutes: 65, an estimate: 1,942 words (15), try boxes (22), lab 5 steps (15), quiz 5, drill 5, video 4.6.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Partitions | The partition key finds the rows, and the clustering columns sort them | Anatomy | Q2: one piece of text (the PRIMARY KEY line) and its parts. Q1 no: no numbers to compare |
| 2 Write path | An update adds a piece in a new file, and compaction merges the pieces | Flow | Q5: one write goes through stages (log and memtable, flush, compaction). Q1 to Q4 no |
| 3 Tombstones | With a tombstone, repair copies the delete; with an erase, it copies the row back | Compare | Q3: one delete in two versions; the arrows go the other way. Q4 later in the order |
| 4 Tombstone storm | A read that starts after the last paid id steps over no tombstone | Compare | Q3: the same read in two versions (from the start, after the last id). Q1 no: two counts |
| 5 ALLOW FILTERING, SAI | none | no_figure | The traces are code and the box prints them; a drawing repeats the trace lines (a query plan is code) |
| 6 LWT | The second claim of one key gets False and the id of the winner | Sequence | Q4: two retries and the replicas in turns, and the order decides the winner |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs model-05`: 0 problems; light and dark looked at.

## Measured on the test Mac (Apple M2 Max), Cassandra 5.0.9 (env/cassandra.yml), Docker

All boxes were run in order, one time each, on a fresh project `-p model-05` with port 55716 (`down -v` before and
after). Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-model-05/run/`.

| Fact | Result |
|---|---|
| `up -d --wait` | 59 s |
| token of A-1001; order of rows; the two refusals of box 1 | as in the text (same as the old lesson) |
| WRITETIME of status and amount | 1797750046304590 and 1797750044632252 (1.67 s apart; old lesson: about 21 s) |
| SSTables nb-1, nb-2 (status cell only), nb-3 after compact | as in the text |
| delete of pay-81655: `Read 4 live rows and 1 tombstone cells`; sstabledump `del=deletedAt=...` | as in the text |
| TTL 10: `ttl 10`, then 0 rows and `Read 0 live rows and 1 tombstone cells` | as in the text (new) |
| `gc_grace_seconds = 864000`, default compaction SizeTiered (DESCRIBE TABLE) | as in the text |
| `tombstone_warn_threshold: 1000`, `tombstone_failure_threshold: 100000` (cassandra.yaml in the image) | as in the text |
| TombstoneDemo, 3 runs: 10 live rows and 1990 tombstone cells; 6259, 4537, 3951 microseconds | text says 4.0 to 6.3 ms |
| TombstoneDemo `-Pargs=101000`: `read failed ...`; server log `Scanned over 100001 tombstones ... query aborted`; 9.4 s | as in the text |
| read with `payout_id > 1989`: `Read 10 live rows and 0 tombstone cells` | as in the text (old lesson: 3 live rows on 1,200 tombstones) |
| ALLOW FILTERING trace: 17 ranges, seq scan across 2 sstables, `Read 6 live rows and 1 tombstone cells` | old lesson: 1 sstable, 7 live rows, 0 tombstones (old order of boxes) |
| SAI trace: 17 ranges, read using index, `Read 2 live rows and 0 tombstone cells` | as in the text |
| LWT: True, then False with pay-81723; plain inserts of idem-c400: no error, read gives pay-81799 | as in the text |
| worked example table: two rows with `ttl(status)` 604800 | as in the text |
| Lab: solutionTest 12 tests, 0 failures; test (stubs) 12 of 12 failed | as in the text |

## Facts with a source and no run (read in this session)

| Fact | Source |
|---|---|
| Partition guideline: fewer than 100,000 values and less than 100 MB | Cassandra 5.0 docs, data-modeling/intro |
| ALLOW FILTERING "explicitly executes a full scan"; IF NOT EXISTS "non-negligible performance cost, because Paxos is used" | Cassandra 5.0 docs, cql/dml |
| UCS "recommended for most workloads" | Cassandra 5.0 docs, compaction/ucs |
| A node down longer than gc_grace_seconds repairs deleted data back; zombie | Cassandra 5.0 docs, compaction/tombstones |
| The erase-and-repair picture of part 3 (three replicas) | same docs; the lab has one node |
| Java driver 4.19 stamps statements with the client clock | `reference.conf` of java-driver-core 4.19.4 in the Gradle cache: `class = AtomicTimestampGenerator` |

Dropped (no run, no source read now): "Cassandra was built at Facebook for inbox search"; the 40,000-a-day,
6 MB, 432,000-a-day and 18,000-rows sizing; the Bloom filter paragraph; the Stonebraker and Pavlo 2024 survey;
ScyllaDB licence date; the SAI query time (one run 1,191 µs, one run 10,525 µs: too different to state).

## Video `wide-column` (part 0): spoken lines that the new lesson no longer gives

- "the Cassandra docs advise under 100,000 rows and 100 megabytes": the docs say values, not rows.
- "Add the day: 40,000 payments a day, about 6 megabytes", "5 a second: 432,000 rows", "One drawer per hour gives
  18,000", "a week of history is now 168 drawers": not measured, not in the new lesson.
- The picture "a drawer of payment slips for each account": the course now uses a drawer for the undo log; the
  lesson uses an account statement.
Each other line (token, order, slice, the refusals, "Deep drawer would have been a better name" aside) agrees.

## Not tested

The Paxos cost of an LWT (one node), repair and zombies on a real cluster, compaction strategies other than the
default, the clock skew of the quiz (the generator was read, not run).
