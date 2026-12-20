# store-01 Bytes, pages and durability: a log-structured store (format 2)

Generator: `brief/gen/store01.py`. Record: `content/lessons/store-01.json`. Old record: format 1, 4 sections, opening,
closing, aside, a stepper, flashcards, about 7,800 words.

## What changed

- 4 parts, 1,409 words of prose (315, 364, 357, 373). Each part starts with the action or the answer and ends with one
  "Next action:" line. The four subjects and their order stay: force, the log and the keydir, the torn tail, the merge.
- Part 2 (index 1) keeps the subject of the video `log-store`: append to a file, keep a map in memory.
- New keys: `format`, `before` (found-01, os-09), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `aside`, `flashcards`, the stepper of the old section 3.
- Try boxes: part 1 `FsyncDemo` (the `pg_test_fsync` step is gone), part 2 `pg_waldump`, part 3 `SIGKILL` and recovery.
  Part 4 has no try box (one part can skip it); its next action reads the merge test.
- Lab task: same files and 12 tests, now 5 steps and 3 hints. `needs`: JDK 21 (no Docker; the tests use temp files).
- No lab code, test or solution changed. `FsyncDemo.kt` was edited for the batch runs (10, 200) and restored from a copy.
- Analogy: the café notebook of found-01 (notebook = the log, the index at the back = the keydir), with the half
  line after the lights go out = the torn tail, and a new notebook = the merge. Same picture for the same idea as
  found-01; it is the nearest picture to an append-only log with an index.
- Minutes: 55, an estimate: 1,409 words at 130 a minute (11), try boxes 13, lab 5 steps (15), quiz 5, drill 4,
  video 5.3. Rounded to 55.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Force before you reply | The time follows the number of forces | Chart (bars) | Q1: five measured times to compare |
| 2 Append to a log, keep a map | The keydir points at the newest record only | Anatomy | Q2: one piece of data (the file with its records) and its parts, with the keydir that points into it. Q1 no (offsets are positions, not values to compare) |
| 3 A torn tail and the checksum | Three checks decide where the log ends | Flow | Q5: one record goes through three checks to "apply". Q2 no: the claim is the order of checks, not the layout. Q4 no: no parties talk |
| 4 Merge away the dead records | A merge keeps one record for each live key | Compare | Q3: the same file before and after the merge; the drawing shows what is gone |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs store-01`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, macOS 27.0.1, JDK 25.0.5, Docker 29.5.3, PostgreSQL 18.7)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-store-01/` (`fsync.txt`, `fsync-b.txt`, `wal.txt`, `kill.txt`).

| Fact in the text | Result | Command |
|---|---|---|
| write only / force each / force every 50 | 6.0 to 6.5 ms / 4,075 to 5,237 ms / 81 to 113 ms (three runs) | `./gradlew :internals:demo -Pmain=sfz.store.l01.demo.FsyncDemoKt` |
| force every 10 / every 200 | 410 to 480 ms / 25 to 32 ms (three runs each) | same, with `val batch` 10 and 200 |
| One INSERT appends 128 bytes: Heap 82, Transaction 34 | Third run 128; first two runs 8352 and 5320 (server records) | psql box of part 2 |
| Kill and recovery: count 1004 before and after; `redo starts`, `invalid record length ... got 0`, `redo done` | As in the text | commands of part 3 |
| `wal_writer_delay` | 200ms | `SHOW wal_writer_delay` |
| `getconf PAGESIZE` 16384 (Mac), 4096 (container); `block_size` 8192; `wal_sync_method` fdatasync | Measured; not in the new text | shell, psql |
| Merge test: 35,920 bytes before, 370 after, about 97 | Computed from the record layout of `LogFormat.kt` (20 + key + value), not printed by a run; the test asserts 370 | python |
| Solution tests | 12 tests, 0 failures | `./gradlew -q :internals:solutionTest --tests 'sfz.store.l01.*'` |
| Stubs | 12 tests, 12 failed | `./gradlew -q :internals:test --tests 'sfz.store.l01.*'` |

The runs used `docker compose -p store-01 -f env/postgres.yml -f <scratch>/port1.yml` (port 55720), then `down -v`.

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| `force(false)` = `fdatasync`, `force(true)` = `fsync` on Linux; macOS uses `fcntl(F_FULLFSYNC)` | OpenJDK source, `UnixFileDispatcherImpl.c` and `macosx/.../FileDispatcherImpl.c` |
| Bitcask: one active file, append only, keydir maps key to file, offset, size; a read needs at most one disk seek; delete is a tombstone; merge reads closed files; hint files hold key, position, size; Basho, Riak, 2010 | Sheehy and Smith, Bitcask paper (`pdftotext`) |
| Each WAL record has a CRC-32C checked in recovery; data pages have checksums by default; full page images | PostgreSQL 18 docs, wal-reliability |
| Asynchronous commit loses up to 3 x `wal_writer_delay`, no corruption | PostgreSQL 18 docs, wal-async-commit |

## Removed claims

| Claim | Reason |
|---|---|
| `pg_test_fsync` 12,000 to 13,000 calls a second in the VM | Not run in this session |
| 50 million keys need several gigabytes | No run, no source |
| RocksDB leveled compaction write amplification above 10 | No source read now; the LSM lesson covers it |
| Linux before 4.13 and fsync errors (2018), PostgreSQL PANIC | No source read now |
| InnoDB doublewrite buffer | No source read now |
| `invalid magic number` on another run | Not seen in this run |
| Basics (byte, file, kernel, system call, JVM) | The reader is an experienced backend engineer |

## Spoken lines of the old video that the new text no longer gives

Video `log-store` (`web/video/log-store.vtt`):

1. "At the front, she keeps a slip of paper that says which line holds each customer's latest entry." The lesson now uses the index at the back of the notebook (found-01). Not wrong about the system.
2. "The keydir holds every key in RAM: fifty million keys of 40 bytes, plus the map's own bookkeeping, is several gigabytes." No run and no source; removed from the text (quiz 4 keeps 200 million x 40 bytes = 8 GB of key bytes, arithmetic).

The other lines (offsets 0, 33, 66, 92, 100, 126, 134, the CAPTING overwrite, Bitcask, Basho, 2010) agree with the lab layout and the paper.

## Checks

- `python3 site/validate.py content/lessons/store-01.json`: 0 errors, 1 warning (info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs store-01 <scratch>`: 0 problems.

## Not tested

- The page in the site build (not run, as the task says). No stage (not asked).
- The worked example (113-byte file) is arithmetic on the layout, not a run.
- One `git diff --stat` on `FsyncDemo.kt` was run by mistake to check the restore (read only).
