# repl-04 PostgreSQL replication, backups and failover (format 2)

Generator: `brief/gen/repl04.py`. Record: `content/lessons/repl-04.json`. Old record (format 1): 5 sections, book
voice, opening, closing, flashcards. No stage (not asked).

## What changed

- 6 parts, 2,029 words of prose (315, 357, 340, 305, 367, 345). The old part 2 (commit waits and slots) is now two
  parts: "What COMMIT waits for" and "A slot keeps WAL for a standby". Index 0 keeps the video `pg-replication`.
  The other parts keep their subjects and order.
- New keys: `format`, `before` (store-06, repl-01), `analogy`, `in_your_world`, one figure per part, `compare` (what
  each copy saves you from). Removed: `opening`, `closing`, `flashcards`.
- Lab: same files, same 27 tests; 5 steps, 3 hints (was 4+ hints). No lab code, test or solution changed.
- Minutes: 80, an estimate: prose 15.6, six try boxes 36, lab 15, guess and quiz 6, drill 4, video 5.5.

## Analogy

The whiteboard and the notebook by the door of store-06 (board = data pages, notebook = WAL). A second branch board
rebuilt from lines phoned over = standby; a note "keep the pages from line 5" = slot; a photo of the board
(photo = snapshot, so base backup) plus notebook lines = PITR. Breaks: the branch board copies each wipe at once.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Standby | The WAL reached the standby; the rows did not | Sequence | Q4: three processes in turns; log shipping (brief) |
| 2 COMMIT | A synchronous commit waits for a dead standby | Sequence | Q4: app, primary, standby; the order of wait and cancel is the point |
| 3 Slot | The slot of a stopped standby kept 92 MB of WAL | Chart (bars) | Q1: three sizes to compare (64, 144, 92 MB) |
| 4 Hot standby | Replay waits 5 s, then cancels the report | Sequence | Q4: report, replay, primary in turns |
| 5 Failover | Two primaries both gave out refund id 40 | Sequence | Q4: failover and split brain (brief) |
| 6 PITR | Recovery stops just before the DELETE | Sequence | Q4: primary, archive, restore in time order |

No isometric scene: Q6 is never the first "yes"; the subject is order in time, not places. `figshot.cjs repl-04`:
0 problems. Wide and phone, light and dark, looked at.

## Measured facts (test Mac: Apple M2 Max; PostgreSQL 18.7 in `env/postgres-ha.yml`, project `-p repl-04`)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-repl-01/run/r04-*`.

| Fact | Result |
|---|---|
| Solution tests | `./gradlew -q :sql:solutionTest --tests 'sfz.repl.l04.*'`: 13 + 14 = 27, 0 failures |
| Stubs | `:sql:test`: 27 tests completed, 27 failed |
| Standby processes and config | walsender, walreceiver, startup; `primary_conninfo`, `primary_slot_name = 'standby1'`, `standby.signal` |
| Box 1 | `streaming`, `async`; INSERT on standby: `cannot execute INSERT in a read-only transaction`; paused: sent = flush `0/40BFB10`, replay `0/408FBA8`, 196,456 bytes; count 7, then 1,007 one second after resume |
| Commit latency (pgbench, 500 commits, 3 runs each) | local 0.221/0.203/0.225 ms; remote_write 0.259/0.219/0.243; on 0.394/0.370/0.323; remote_apply 0.355/0.346/0.374 |
| Sync standby down | INSERT waited 24,022.628 ms past `statement_timeout = 5s` until `pg_cancel_backend`; warning text as in the text; row count 1; `SET LOCAL synchronous_commit = local` COMMIT 0.819 ms |
| Slot | before 0 bytes, 5 files 64 MB; after 1,000,000-row table and CHECKPOINT 92 MB held, 10 files 144 MB |
| Defaults | `max_slot_wal_keep_size` -1, `idle_replication_slot_timeout` 0, `data_checksums` on |
| Idle timeout 10 s | after 12 s, CHECKPOINT: `lost`, `idle_timeout`; standby: `can no longer access replication slot "standby1"` |
| Hot standby conflict (`max_standby_streaming_delay=5s` in standby-start.sh) | four runs: 7.537, 7.243, 7.189, 7.492 s (the last one exactly as the box gives it, count 2,006); `confl_snapshot` 1 |
| Failover | refund 7 replicated, refund 8 lost; `pg_promote()` t; `selected new timeline ID: 2`; next id 40 on both copies; old primary `pg_is_in_recovery()` f |
| PITR | base backup 40,754 kB; `DELETE 8`; `pg_switch_wal` 0/5007F08; stops before commit of transaction 852, 1.004 s after target; count 8, refund 7 present, not in recovery; dump 1,223 bytes; `COPY 8` |

Sources read in this session: PG 18 hot-standby (cancel, feedback bloat, `pg_stat_database_conflicts`), app-pgrewind
(checksums default or `wal_log_hints`), functions-sequence (gaps after a crash), app-pgcombinebackup, warm-standby
(sync levels, "never completed"); Patroni dynamic configuration (`ttl` 30, `loop_wait` 10); pgJDBC use
(`targetServerType`, host list).

## Changed facts against the old lesson

- Commit: old "about 1.6 ms local, 6 to 7 ms waiting for the standby" → now 0.20–0.23 ms and 0.32–0.39 ms.
- Sync hang: old "28 seconds" was the time of that run's cancel; now 24 s (the cancel time is chosen by the reader).
- PITR: old transaction 865 and 8 fee rules → now 852 and 8.
- Old "214 ms promote": not stated now (one run only).

## Removed claims (no run and no source read now)

| Claim | Reason |
|---|---|
| Promote time in ms | Timed once; rule asks for three |
| "add a millisecond for another building, 70 ms Virginia to Frankfurt" | Not measured |
| `ANY 1` / `FIRST 1` syntax details beyond `ANY 1 (s1, s2)` | Kept only `ANY 1`, which is in the warm-standby page read |
| Raft, etcd majority details; RDS and Cloud SQL feature lists | Not read now; `in_your_world` names them only as products |
| "PostgreSQL 17 added incremental backups" | Release notes not read; text says the 18 docs describe them |
| pgBackRest, Barman, WAL-G features | Named only, not read |
| Oracle Data Guard source | Not read; removed |

## Spoken lines of the old video `pg-replication` (videos/captions/PgReplication.vtt)

1. "Write and flush lag were 2 and 7 milliseconds." Not measured now (the run read positions, not lag times).
2. "replay is 196,512 bytes behind, about 192 KB" → wrong in detail: now 196,456 bytes. The count 7 and 1,007 match.
3. "the same major version, the 18 in 18.1" → the containers run 18.7; the major version idea is still right.
4. "requested WAL segment has already been removed" → not run now (the env always uses a slot).
5. "With the standby stopped and that timeout at 10 seconds, the next checkpoint gave up on the slot." Confirmed.
6. The café notebook with a photocopy in another town: the text uses the store-06 whiteboard and notebook. Same idea.

## Not tested

- The boxes with the plain `docker compose -f env/postgres-ha.yml` (run with `-p repl-04` and `-T`).
- Part 2 box: run in two halves (slot, then idle timeout on fresh servers), as its steps say.
- The page in the site build.
