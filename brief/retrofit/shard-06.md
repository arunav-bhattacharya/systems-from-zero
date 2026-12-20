# shard-06 Setting up and running a Cassandra cluster (format 2)

Generator: `brief/gen/shard06.py`. Record: `content/lessons/shard-06.json`. No stage.

## What changed

- 6 parts (was 5), 1,861 words of prose. The old section 4 (health) keeps repair, drain and snapshots; the old
  section 3 is split into the join (part 3, index 2, keeps the video `cassandra-join`) and cleanup with decommission
  (part 4). The second datacenter is part 6; its checklist is now the `compare` table.
- Cassandra 6.0 (TCM, CMS, the join log of 6.0-alpha2) is out of the parts: it was not run in this session. Go
  deeper names `labs/env/cassandra6.yml` and says that it was not run.
- New keys: `format`, `before` (shard-05, shard-03, repl-07), `analogy`, `in_your_world`, `mistake`. Removed:
  `opening`, `closing`, `flashcards`, the stepper.
- Lab: same file and 8 tests; no lab code, test or solution changed. `needs`: `JDK 21`.
- Minutes: 75, an estimate: prose 14, try boxes 29, lab 15, quiz 5, drill 5, video 5.6, worked 2.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A node | The data folder has four parts, one for each job | Anatomy | Q2: one thing (the data folder) and its parts. Q1 no: the sizes are not the point |
| 2 cassandra.yaml | (none) | no figure | Six settings with the same three properties: a table (the grid rule) |
| 3 Join | A new node waits 30 s, then streams each range | Sequence | Q4: new node, seed, old replicas in turns; the order (announce, sleep, stream, NORMAL) is the point |
| 4 Cleanup | Cleanup cuts each old node to its share | Chart (bars) | Q1: four measured partition counts |
| 5 Repair | Repair streams the ranges that a replica missed | Sequence | Q4: client, two replicas, the stopped replica; the order (missed write, 0 rows, repair, row) matters |
| 6 Second DC | A new datacenter reads 0 rows until its rebuild | Flow | Q5: one datacenter goes through stages. Q4 no: the text follows the state, not turns |

No isometric scene. `figshot.cjs shard-06`: 0 problems; light and dark looked at.

## Measured on the test Mac (Apple M2 Max), Cassandra 5.0.9

`docker compose -p shard-06 -f env/cassandra-cluster.yml` (no host ports), cass4 and cass5 with their profiles,
`--profile grow --profile dc2 down -v` at the end. Another writer ran a Cassandra cluster at the same time, so the
times include that load. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-shard-05/s06/`.

| Fact | Result |
|---|---|
| Start of the cluster | 3 min 30 s (one run) |
| Data folder: four parts; du 76K, 776K, 4.0K, 4.0K; two commit log files of 33554432 bytes | `ls`, `du`, `ls -l` |
| JVM flags -Xms320M -Xmx320M, CassandraDaemon; OpenJDK 17.0.21.1; `free -g` 7 GB total | `ps`, `java -version`, `free` |
| nodetool info: heap 83.87 / 320.00, generation 1797778592, key cache save 14400 s, bootstrap COMPLETED | `nodetool info` |
| cassandra.yaml 2,486 lines; the setting lines and their numbers; "is always wrong" at line 979 | `grep -n`, `wc -l` |
| describecluster keyspaces (system_auth SimpleStrategy RF 1) | `describecluster` |
| Ledger load 50,000 rows in about 27 s | `nosql-14-ledger.sh` |
| Join of cass4: up 15:01:10, first JOINING 15:01:17, sleep 30 s, NORMAL 15:02:19.9; UJ then UN; Owns 73.2/74.7/74.7/77.4%; streams 266.286, 291.702, 296.520 KiB; 47 `Bootstrap: range` lines for payments | `nodetool status`, logs |
| Old nodes 1.18 MiB before and after the join | `nodetool status` |
| Cleanup: 5,000 -> 3,700 / 3,725 / 3,886; each run 0.6 to 0.74 s; load 930 to 972 KiB a minute later | `tablestats`, `time` |
| Decommission 62.8 s; LEAVING sleep, hints stream, Announcing, DECOMMISSIONED; three nodes back at 100% | `time`, logs |
| tablestats lines; compactionstats; tpstats | box 5 |
| Drain: Announcing shutdown, DRAINED; replay 0 mutations in 19 ms; cass1 sees cass2 up 10.6 s after the shutdown | logs of cass2 and cass1 |
| Missed write: 0 rows at ONE on cass3 (entry 900004), then the row after `repair --full`; repair took 1.6 s (first run); preview 3 ranges, 22 sstables, 71.923 KiB | two runs (900001/900002 with the preview, then 900004 with the read before) |
| gc_grace_seconds 864000 on the table; max_hint_window 3h | `DESCRIBE TABLE`, `grep` |
| Snapshot: same inode 1969037 for the live and the snapshot Data.db; listsnapshots; backups/ gets nb-14 files; clearsnapshot leaves none | box 5 |
| dc2: cass5 up in 40 s, Owns 0.0%; ALTER warning; (0 rows) at LOCAL_ONE; rebuild 1.3 s, 396.397 + 446.623 + 401.513 KiB; the row after; Owns 100.0% in dc2 | box 6 |
| Lab: solution 8/8; stubs 5 of 8 fail | `solutionTest`, `test` |

From sources read now: production page (no SimpleStrategy in production; rack changes not supported);
repair page (incremental every 1-3 days, full every 1-3 weeks, each node every 7 days); backups page (snapshots and
incremental backups are hard links); topology page (cleanup after range movements); StorageService.shouldBootstrap
(a seed does not bootstrap).

The repair box combines two runs: the preview ran in the first run (entries 900001 and 900002, with a flush of each
node), and the read before the repair in the second (entry 900004, no flush). The box gives the second form.

## Removed claims

| Claim | Reason |
|---|---|
| "As of November 2026 the latest stable release is 5.0.9" and 6.0 alpha dates | dated status; not checked now |
| Heap default: half the RAM up to 31 GB; exit code 137 | not run; the text keeps that the script reads `free` (measured) |
| num_tokens 4 above 30 nodes, not 16 above 50 | not found in the 5.0 production page read now |
| Saved caches every 4 hours as "so a node does not start cold" | the 4 h is measured; the reason stays as the purpose of a key cache |
| 100 MB partition guideline; dropped messages detail of tpstats | no source read |
| Cassandra 6.0 TCM join log (epochs 4 to 8, half a second) | not run in this session |
| `auto_bootstrap` left on: rebuild refuses with "Discovered existing bootstrap data" | not run |
| decommission "7 SSTables to each" | the container was removed before the count was read |
| LOCAL_QUORUM saves a 70 ms round trip | no source; the text keeps "no round trip to the other region" |
| Java driver setting `basic.load-balancing-policy.local-datacenter` | no source read |

## Spoken lines of the video `cassandra-join` that the new text no longer supports

1. "50,000 ledger entries, 1.16 megabytes on each disk" and "Still 1.16 megabytes": now 1.18 MiB.
2. "So it copies 16 ranges from cass1, 16 from cass2 and 15 from cass3": the split by source was not counted in this run.
3. "cass1 went from 5,000 partitions to 3,729": now 3,700.
4. "the lab join took 90 seconds": now about 70 seconds.
5. "Next week you add cass5": a calendar word (rule 5).
The protocol lines (replaced replica, UJ, 30 s, cleanup) agree with the text.

## Checks

- `python3 site/validate.py content/lessons/shard-06.json`: 0 errors, 1 warning.
- `figshot.cjs shard-06`: 0 problems.

## Not tested

- Each box as one script in one run (see the repair box above); the commands ran in this session in pieces.
- The lab stubs filled in step by step.
- The page in the site build.
