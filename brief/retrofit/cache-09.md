# cache-09 Persistence and replication (format 2)

Generator: `brief/gen/cache09.py`. Record: `content/lessons/cache-09.json`. Old record (format 1): book voice, opening and
closing, 5 sections, flashcards. Pairs track: each Java sample has its Kotlin twin.

## What changed

- 5 parts, 1,651 words of prose. Same 5 subjects in the same order, shorter headings. Part 2 (index 1) keeps the
  subject of the video `rdb-aof` (fork and copy-on-write).
- New keys: `format`, `before` (cache-08, os-07, os-09), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`.
- Analogy: the café whiteboard and notebook of store-06 (board = memory, notebook = the log), the photo for the
  snapshot, the recipe binder of os-07 for copy-on-write, and a second café with a bookmark for the replica and its
  offset. All known pictures; same picture for the same idea as in the earlier lessons.
- Compare: the `SAVE` and `BGSAVE` block of `SnapshotDemo` (Java, Kotlin), cut by the generator. The old
  `WaitForReplica` compare (Jedis pipeline, Lettuce coroutines) is out: never run now.
- Drill: Kotlin `psync` cut from the lab solution `ReplicationBacklog.kt`. The Java twin is written in the generator
  (the lab has no Java psync); it was compiled and run with `java Psync.java` (JDK on the test Mac) against six cases
  and gave the same answers as the Kotlin logic.
- Worked: now text only (failures to settings, primary settings, backlog size, Sentinel lines). The old steps with
  `RedisSentinelClient`, Lettuce Sentinel URI and `WAITAOF` code are out: never run now.
- Minutes: 60, an estimate: 1,651 words at 130 a minute (13), try boxes (18), lab 5 steps (15), quiz 5, drill 5, video
  about 5.
- Lab: no test or solution changed. `SnapshotDemo` (Java, Kotlin) reads `REDIS_PORT` (see the cache-07 note).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 What a restart forgets | The kill erased the SET that no snapshot held | Compare | Q3: one kill in two versions (no snapshot, after BGSAVE); the end state differs |
| 2 Fork and copy-on-write | An update waits for SAVE, not for BGSAVE | Chart (bars) | Q1: two measured numbers to compare (slowest update 398 to 482 ms against 2 to 20 ms) |
| 3 Log and disk | Waiting for the disk cut writes to one seventh | Chart (bars) | Q1: replies in 3 s, 84,849 against 12,328. The appendfsync table stays a table in the text |
| 4 Replica catches up | A short gap gets bytes, a long gap a snapshot | Sequence | Q4: replica and primary in turns; the order of break, PSYNC and answer is the point |
| 5 WAIT and Sentinel | Sentinel moved the primary 5 s after it froze | Sequence | Q4: the failover in time order (pause, sdown, odown, promote, switch, client asks) |

No isometric scene: Q6 is not the first yes for any part (the servers matter by their order of messages, not by
place). figshot: 0 problems. Wide and phone, light and dark looked at.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3)

Compose project cache-09 on 127.0.0.1:55742 for env/redis.yml; project cache-09-ha for env/redis-ha.yml (no host
ports); container sfz-aof for the log box. All removed with `down -v` / `rm -f`.

| Fact | Result |
|---|---|
| Box 1 | `CONFIG GET save` 3600 1 300 100 60 10000; `rdb_changes_since_last_save:1`, `aof_enabled:0`; GET after kill (nil); after BGSAVE and kill "approved"; log `Done loading RDB, keys loaded: 1, keys expired: 0.` |
| `SnapshotDemo` 3 Java + 3 Kotlin | 95 MB; SAVE 401 to 486 ms, 5 to 8 updates, slowest 398 to 482 ms; BGSAVE 492 to 504 ms, 726 to 1,183 updates, slowest 2 to 20 ms; fork 0.9 to 1.2 ms; COW 9.0 to 11.9 MB |
| Log box, everysec ×3 | last reply = counter: 97,554, 84,849, 84,812 |
| no log, no save | 84,681 replies, counter empty after restart |
| always ×3 | 12,328/12,329, 12,162/12,163, 13,126/13,127 (counter one above last reply) |
| Log folder | base 89 B, incr 3,609,521 B; after BGREWRITEAOF base 117 B, incr 0; manifest lines as in the expect |
| Defaults (CONFIG GET) | repl-diskless-sync yes, auto-aof-rewrite-min-size 67108864, percentage 100, appendfsync everysec |
| Replication box | offset=14 at start, backlog 1048576, READONLY error; short break: partial, 4412 bytes from offset 479; long break: lack of backlog (request 6475), full resync; sync_full:2, ok:1, err:1 |
| WAIT | replica frozen: `(integer) 0` in 1.05 s, GET "approved"; WAIT from a new redis-cli process (no write on it): 1 at once (0.08 to 0.13 s) in 2 runs |
| Failover ×3 | first +sdown 3.85, 3.26, 3.44 s after pause; +switch-master 5.11, 4.65, 4.64 s; quorum 3/2 and 2/2 seen; get-master-addr answered replica 6379; old primary role:slave master_host:replica; new primary master_replid2 = old ID |
| Lab stubs | 17 tests completed, 17 failed |
| Lab solution | CrashProbeTest 8/8, ReplicationBacklogTest 9/9 |

## Sourced, not run (read now)

- Persistence docs: snapshot = fork, temp file, replace (atomic rename(2)); fork can stop clients "for some
  milliseconds or even for one second" on a big dataset and slow CPU; appendfsync loss (always, everysec 1 s, no:
  Linux about 30 s); multi part AOF since 7.0; BACKUP family since 8.10; truncated AOF handling; persistence off plus
  auto restart wipes replicas.
- Replication docs: async by default; ID + offset name one version; PSYNC, full resync when the backlog or history
  does not match; secondary ID after promotion; WAIT does not give strong consistency; replicas do not expire keys
  and report expired keys as missing for reads; min-replicas-to-write.
- WAIT docs: counts writes of the current connection; since 3.0.0.
- Sentinel docs: quorum detects, a majority authorizes the failover; at least three Sentinels; acknowledged writes
  can be lost.

## Changed or removed claims

| Old claim | Now |
|---|---|
| 1,000,000 payments 83 MB, SAVE 2,065 ms, a GET 200 ms in waited 1,761 ms | 95 MB; SAVE 401 to 486 ms; slowest update 398 to 482 ms (the 200 ms GET probe is not in the demo) |
| Fork of 83 MB 6 to 31 ms; 1.2 to 8.4 ms; COW 3.1 to 16.8 MB / 27 MB | 0.9 to 1.2 ms; COW 9.0 to 11.9 MB |
| Fork 10 to 25 ms per GB (docs table), 239 ms/GB on Xen, 24 GB = 48 MB page table | Out of the text; the latency page (read later for cache-10) confirms the numbers. Replaced by the persistence docs warning |
| AOF box 8,894 answered; always 1,826; incr file 329,101 B; base after rewrite 115 B | 84,812 to 97,554; always 12,162 to 13,126; 3,609,521 B; 117 B |
| Partial resync sent 4,808 bytes from offset 875 | 4,412 bytes from 479 |
| WAIT 1 1000 took 1.01 s | 1.05 s |
| Failover about 4 s after the pause | 4.6 to 5.1 s in three runs |
| Jepsen 2013: 1,126 of 1,998 writes lost (56%) | Out: Jepsen post not read now |
| Lettuce has no WAITAOF; WAITAOF since 7.2 | Out: not read or run now |
| 1,000,000 keys load in about 1.5 s | Out: not measured now |
| `repl-diskless-sync yes` default since 7.0 | Kept as the value CONFIG GET printed; the version claim is out |

## Spoken lines of the old video `rdb-aof` now wrong

1. "In the lab, a million payments, 83 megabytes, took 2,065 milliseconds to save." Now 95 MB and 401 to 486 ms.
2. "A client that asked for one key 200 milliseconds in waited 1,761 milliseconds for its answer." Not measured now; the slowest update waited 398 to 482 ms.
3. "With 25 gigabytes, that pause would last minutes." No run or source.
4. "In the lab, forking 83 megabytes took 6 to 31 milliseconds." Now 0.9 to 1.2 ms for 95 MB.
5. "A 24 gigabyte Redis ..." page table line (8 bytes per 4 KB page): no source read now.
6. The whiteboard photographer and "a waiter about to write on a panel first swaps in a fresh" panel: another picture than the lesson (recipe binder of os-07); not wrong.

## Checks

- `python3 site/validate.py content/lessons/cache-09.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cache-09`: 0 problems.

## Not tested

- A dead machine (power cut): the loss of about 1 second with everysec is from the docs only.
- appendfsync no; min-replicas-to-write; BACKUP; truncated AOF.
- The site build.
