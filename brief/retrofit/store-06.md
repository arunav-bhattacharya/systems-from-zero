# store-06 Write-ahead logging and crash recovery (format 2)

Generator: `brief/gen/store06.py`. Record: `content/lessons/store-06.json`. No stage.

## What changed

- 4 parts, 1,199 words of prose (290, 294, 298, 317), the same four subjects and order as the old sections.
  Part 3 (index 2) keeps the subject of the video `wal-recovery`: replay from the checkpoint, page LSN, losers.
- Running example: the refund of 25.00 between accounts 42 and 17042 (pages 0 and 132), and the 29-byte log of the lab.
- Removed: opening, closing, flashcards, the stepper, the rollback-journal "version 2" story, the café whiteboard
  paragraph in the body (now in `analogy`). New: `before` (store-03, store-02), `analogy`, `in_your_world`, `mistake`.
- Lab: same files and 11 tests, now 5 steps and 3 hints (the fourth hint, on `nextTxId`, is in the KDoc). The drill
  answer is read from the solution (`Database.kt` lines 130 to 158). No lab code, test or solution changed.
- Minutes: 55, an estimate: prose 9.2, try boxes 18, lab 15, quiz 5, drill 5, video 5.1 (57.3, rounded).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A commit writes the log | COMMIT forces the log; the pages wait in memory | Sequence | Q4: session, buffer pool, WAL and table file in turns; the order (pages in memory, log forced, COMMIT, pages later) is the point. The brief names the WAL write as a sequence |
| 2 Two rules | A page LSN is the end of its last record | Anatomy | Q2: one piece of data, the log of one refund, and its parts (three records with LSNs and sizes), with the page LSNs that point to record ends. Q1 no |
| 3 Recovery | Recovery starts at the redo point | Sequence | Q4: recovery, pg_control, WAL and pages in turns; the order (redo point, read, apply if lower, stop at the invalid record) matters. The brief names crash replay as a sequence |
| 4 Torn pages | The first change after a checkpoint logs the page | Chart (bars) | Q1: three measured byte counts to compare |

No isometric scene: Q6 is never the first "yes". `figshot.cjs store-06`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, PostgreSQL 18.7 in Docker)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-store-05/` (`b12.out`, `b3.out`, `b4.out`).
Runs in `docker compose -p store-06 ... -f port6.yml` (port 55725), `down -v` after.

| Fact | Result | Old text |
|---|---|---|
| Settings: `checkpoint_timeout` 300s, `max_wal_size` 1024MB, `wal_writer_delay` 200ms, `checkpoint_completion_target` 0.9, `data_checksums` on, `full_page_writes` on, `synchronous_commit` on, `fsync` on | `pg_settings` | from docs |
| Box 1: ctid (0,42), (132,14); 0 dirty after CHECKPOINT; pages 0 and 132 dirty after COMMIT; in memory 0/24F7400; file `0224e3d0`, after CHECKPOINT `024f7400` | as in the text | LSNs 0/24B8130, 0220f0a0 |
| Box 2: 200 bytes, two HOT_UPDATE of 80 bytes and a COMMIT of 34, page LSNs 0/25F3648 and 0/25F3698, flush 0/25F36C0 | as in the text | other LSNs, same relation |
| Box 3: redo_lsn 0/24FE8B8, `redo starts at 0/24FE8B8`, `invalid record length at 0/26987A0`, slot 130 by xid 868, `aborted`, 100000 and 777 | as in the text | same xids, other LSNs |
| Box 4, three runs: 120 pages; 200 records fpi 120 901,640 B; 319 records 21,418 B; lz4 439 records fpi 120 302,231 to 302,900 B | as in the text | lz4 303,033 |
| Solution tests | 11 tests, 0 failures | |
| Stubs | 11 tests completed, 11 failed | |
| Record size 29 bytes | `LogRecord.SIZE = 29` in `Wal.kt` | |

The terminal 1 of box 3 was a psql held open by a pipe with `sleep 60`; the terminal 2 commands ran as written.

## Facts from sources read in this session

| Fact | Source |
|---|---|
| Risk window three times `wal_writer_delay`; data loss, not corruption | PG 18 wal-async-commit |
| `fsync = off`: unrecoverable data corruption after a power failure | PG 18 runtime-config-wal |
| `wal_compression` lz4 and zstd; added in PG 15 | PG 18 runtime-config-wal, PG 15 release notes |
| Data checksums on by default for new clusters | PG 18 initdb page |
| Full page saved at the first change after a checkpoint | PG 18 wal-internals |
| Doublewrite: pages first to the buffer, one large sequential chunk, one fsync, good copy at recovery | MySQL 8.4 doublewrite page |
| ARIES: analysis, redo, undo; repeats history; TODS 1992 | ARIES PDF (pdftotext, "repeats history") and Wikipedia |
| SQLite WAL since 3.7.0, autocheckpoint at 1,000 pages, default rollback journal | sqlite.org/wal.html |

## Dropped

- "fsync about 4 ms on a laptop" (old cross-reference, no run).
- `full_page_writes` off on ZFS: the PG 18 page does not say this (the agent read it); the advice now is only the measured cost.
- `XLogFlush` in the buffer manager, Oracle LGWR/DBWR, Cassandra `commitlog_sync` periodic 10 s, `commit_delay`
  microseconds (no source read now). `commit_delay` 0 and `commit_siblings` 5 were measured but are not in the text.
- InnoDB and Oracle follow ARIES (no source read now).

## Video `wal-recovery` (section 2)

No spoken number is wrong ("about 200 bytes", "every 5 minutes, or after about a gigabyte", the lab LSNs 116 and 290
match). One picture conflicts: the video calls a checkpoint "a photo of the whiteboard", and the course uses a photo
for a snapshot (MVCC). The lesson analogy uses a tick in the notebook. The owner decides if the video stays.

## Analogy

The café whiteboard of stock counts and the notebook by the door (the course picture of a log), with a tick in the
notebook for a checkpoint. It is the picture of the video, without the photo.

## Not tested

The page (no build). The lab steps that count passing tests between steps.
