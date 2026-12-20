# store-05 LSM trees, SSTables and Bloom filters (format 2)

Generator: `brief/gen/store05.py`. Record: `content/lessons/store-05.json`. No stage (left out, as the brief asks).

## What changed

- 5 parts, 1,608 words of prose (309, 290, 321, 344, 344). Each starts with the action or the answer and ends with
  one "Next action:" line. Old record: format 1 with an opening, a closing, a stepper, flashcards.
- Part 2 (index 1) keeps the subject of the video `lsm-tree`: memtable, flush, SSTables, the read newest first, the
  tombstone, the sparse index.
- One running example: the payment `auth:2` (PENDING, then CAPTURED), the keys of the lab and the video.
- New keys: `format`, `before` (store-04, store-01), `analogy`, `in_your_world`, `mistake`, a figure or `no_figure`
  for each part. Removed: `opening`, `closing`, `flashcards`, the stepper.
- Lab: same files, same 13 tests, now 5 steps and 3 hints. The drill answer is read from the solution
  (`LsmStore.kt` lines 69 to 117). No lab code, test or solution changed.
- Minutes: 60, an estimate: prose 12.4, try boxes 17, lab 15, quiz 5, drill 5, video 5.2.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Random keys cost a page each | Random keys dirty a leaf page for each insert | Compare | Q3: one index in two versions (ordered, random keys); the arrows go to one leaf or to each leaf. Q1 no: two numbers only. Q2 no |
| 2 Read the newest file first | The newest file that knows the key answers | Sequence | Q4: the read, the memtable and two SSTables in turns; the order (memtable, newest, stop) is the point |
| 3 A Bloom filter skips most files | 10 bits for each key give about 1% false positives | Chart (bars) | Q1: six measured rates to compare |
| 4 Compaction merges files | Tiered compaction writes less, and reads more files | Compare | Q3: one store in two versions (leveled, tiered); the drawing shows one run per level against many files. Q1 no: no measured numbers |
| 5 When an LSM tree wins | none | none | A list of four sourced results and a rule; no relation between things to draw. The compare box shows the two write paths |

No isometric scene: Q6 is not the first "yes" for any part. `figshot.cjs store-05`: 0 problems; light and dark, wide
and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-store-05/` (`t1.out`, `c1.out`, `c2.out`, `bloom.out`).
Runs in `docker compose -p store-05 -f env/<file>.yml -f port.yml` (port 55724), `down -v` after.

| Fact | Result | Command |
|---|---|---|
| PostgreSQL version | 18.7 | `select version()` |
| Box 1, three runs: v7 105 dirtied, 1,553,069 WAL bytes, fpi 3; v4 dirtied 4,238 / 4,280 / 4,319, bytes 26.55 / 26.28 / 26.61 MB, fpi 4,151 to 4,216 | as in the text (old: 4,278, 26.5 MB) | psql box 1 |
| Index size after the runs | 4,801 to 4,912 pages (v4), 3,891 (v7) | `pg_relation_size` |
| Box 2 (Cassandra 5.0.9): SSTable count 0 then 1, memtable 1000 then 0, the 8 files of `nb-1`, the two traces | same as the old text, plus a new line `Old SSTable count: 0` | cqlsh / nodetool box |
| Filter file of 1,000 keys | 1,264 bytes (`nb-1-big-Filter.db`) | `ls -l` |
| `bloom_filter_fp_chance = 0.01`, STCS with `min_threshold 4`, `gc_grace_seconds = 864000` | from `DESCRIBE TABLE` | cqlsh |
| Box 4: tombstone in `nb-3`, still in `nb-4` after `nodetool compact`, SELECT 0 rows | as in the text | box 4 |
| `BloomDemo` table, three runs | identical; 10 bits 0.81% (formula 0.82%) | demo |
| `BloomDemo -Pargs=1000000` | 10 bits 0.82%, filters 10 times bigger | demo |
| Solution tests | 13 tests, 0 failures (BloomFilterTest 3, LsmTest 10) | `solutionTest --tests 'sfz.store.l05.*'` |
| Stubs | 13 tests completed, 13 failed | `:internals:test` |
| 63 index entries, one read for each get | asserted by `LsmTest` (passed) | test |
| Worked example: 9.59 and 14.38 bits, 240 MB and 359 MB | Python arithmetic | `python3` |

## Facts from sources read in this session

| Fact | Source |
|---|---|
| RocksDB memtable 64 MB default, skip list default | RocksDB wiki MemTable |
| Leveled default, L0 trigger 4, target file 64 MB, multiplier 10 | `options.h`, `advanced_options.h`, Tuning Guide |
| Leveled write amplification "often larger than 10" | RocksDB wiki Leveled Compaction |
| 9.9 bits 1%, 15.5 bits 0.1% | RocksDB wiki RocksDB Bloom Filter |
| BlobDB `enable_blob_files`, `min_blob_size` | RocksDB wiki BlobDB |
| UCS recommended for most workloads; T4 and L10; default T4 | Cassandra 5.0 UCS page (read with curl) |
| "zombie" | Cassandra 5.0 tombstones page |
| MyRocks: Aug 2017, 62.3%, 75%, less than half the servers, 25 to 30% fragmentation, 8 KB slot | Matsunobu et al. PDF (pdftotext) |
| WiscKey 2.5x to 111x load, 1.6x to 14x lookups | WiscKey PDF (pdftotext) |
| RUM conjecture wording | EDBT 2016 PDF (pdftotext) |
| LSM tree, O'Neil et al. 1996 | MyRocks paper reference list |


## Dropped (no run and no source read now)

- The UCS cost arithmetic (L10 3 levels, T4 5 levels, 27 against 5 writes, 15 against 3 reads): the formula was
  not found in the text read.
- Bigtable 2006 named the SSTable; Pebble and CockroachDB; ScyllaDB in the text body (kept only in "in your world").
- Cassandra 5.0 "still the default" for size-tiered: replaced by the measured `DESCRIBE TABLE`.
- Burton Bloom, 1970 (no source read now).
- RocksDB 4 KB block size (verified, but no longer needed in the text).

## Video `lsm-tree` (section 1)

No spoken fact is wrong against the new text. One picture differs: the video says "a tray on her desk" for the
memtable, and the course uses a labelled tray for a group (sql-04). The lesson analogy says "one pile on the desk".
The owner decides if the video stays.

## Analogy

A clerk with forms, a sorted pile on the desk (memtable) and bound booklets on a shelf, newest in front (SSTables).
It is the picture of the video of this part, so the reader meets one picture; "tray" became "pile" to keep the
tray for groups. The B+tree is named with the supermarket walk of store-04 (a walk to the right shelf for each item), not a
drawer, because the drawer is the undo log of txn-04.

## Not tested

The page itself (no site build, as the brief says). Lab steps 3 to 5 counts of passing tests come from the test
names, not from runs of partial answers.
