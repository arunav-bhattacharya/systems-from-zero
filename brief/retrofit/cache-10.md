# cache-10 Redis Cluster and production operations (format 2)

Generator: `brief/gen/cache10.py`. Record: `content/lessons/cache-10.json`. Old record (format 1): book voice, opening and
closing, 5 sections, flashcards. Pairs track: each Java sample has its Kotlin twin.

## What changed

- 5 parts, 1,540 words of prose. Same 5 subjects in the same order, shorter headings. Part 2 (index 1) keeps the
  subject of the video `cluster-slots` (MOVED).
- New keys: `format`, `before` (cache-02, cache-07, cache-09), `analogy`, `in_your_world`, `mistake`, one figure for
  each part. Removed: `opening`, `closing`, `flashcards`.
- Analogy: the coat rail of the lesson on joins (coat rail = hash table, a known picture), with 16,384 hooks and three
  clerks; a family on one hook = hash tag. Same cloakroom as the video, so the video picture still fits.
- Compare: the routing loop of `ClusterDemo` (Jedis, Lettuce), cut by the generator. The old `ClusterWrites`
  compare (never run now) is out.
- Drill: Kotlin `hashTag`/`slot` cut from the lab solution `ClusterRouter.kt`. The Java twin is in the generator; it
  was compiled and run with `java Slot.java` and gave 10890, 10890, 2924, 10890 for the four drill keys, 9055 for
  `payment:42` and 12739 for `123456789`.
- Worked: the transfer script on the cluster, with outputs from a run now (CROSSSLOT, slot 5094 for both tagged keys,
  `(integer) 1`, 7000 and 3000). The old Java/Kotlin code step is out; the last step is text.
- Minutes: 60, an estimate: 1,540 words at 130 a minute (12), try boxes (19), lab 5 steps (15), quiz 5, drill 4,
  video about 5.

## Lab change (demo only)

`ClusterDemo.java` and `ClusterDemo.kt` read `CLUSTER_PORT` (default 7001; the second node is the next port), as the
other demos read `REDIS_PORT`. With the default, the output is the same as before. No test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Slots | A fourth server moved 75% of keys, or only 25% | Chart (bars) | Q1: two measured shares to compare |
| 2 MOVED | The wrong node answers MOVED and fetches nothing | Sequence | Q4: client and nodes in turns; the redirect and the second trip are the point (brief asks a sequence here) |
| 3 Hash tags | Two slots are refused; one tag runs as one step | Compare | Q3: the same MSET in two versions with different results |
| 4 Slow command | A GET waited behind KEYS, not behind SCAN | Chart (bars) | Q1: slowest GET 89 to 98 ms against 1 to 3 ms |
| 5 Big and hot keys | One key used 78% of the command time | Chart (bars) | Q1: command time of the hot key, the next key and all keys |

No isometric scene: Q6 is not the first yes for any part. figshot: 0 problems. Wide and phone, light and dark looked at.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3)

The cluster ran as compose project cache-10 with env/redis-cluster.yml plus an override in scratch that moves the
nodes to ports 55743-55745 (cluster bus via `--cluster-port` 25743-25745, because port + 10,000 passes 65,535). The
lesson text shows 7001-7003, the ports of the unchanged file; slots and output are the same apart from the port.
The single Redis ran as project cache-10 on 127.0.0.1:55743 after the cluster was down. All removed with `down -v`.

| Fact | Result |
|---|---|
| Box 1 | cluster_state:ok, slots_assigned 16384, known_nodes 3, size 3; KEYSLOT 9055, 13182, 12739; SHARDS 0-5460, 5461-10922, 10923-16383 |
| Box 2 | `(error) MOVED 9055 127.0.0.1:<node 2>`; `-c` redirect lines for 9055 and 13182, `(nil)` |
| ClusterDemo Java and Kotlin | identical 8 lines (slots 9055, 13182, 10890, 10890; MSET OK; raw MSET CROSSSLOT; tagged MSET OK) |
| Box 3 | CROSSSLOT; slot 10890; ASK 9055 to node 3; MOVED back without ASKING; migration completed, write_pause_ms 0 |
| Atomic migration ×3 | slot 10890 with 1,002 keys: 2, 2, 4 ms (end_time − start_time), pause 0 |
| hash mod N | Python, CRC16 (crc_hqx), payment:1..1,000,000: 75.0% moved from 3 to 4; slots with a fourth node taking 4,098 slots: 25.0% |
| LatencyDemo 3 Java + 3 Kotlin | KEYS 91 to 102 ms, slowest GET 89 to 98 ms; SCAN 1,000 calls 547 to 609 ms, slowest GET 1 to 3 ms; slow log KEYS 88,925 to 97,766 µs |
| SLOWLOG GET 2 | two clean-up EVALs, 63,796 and 75,713 µs |
| CONFIG GET | slowlog-log-slower-than 10000, slowlog-max-len 128, latency-monitor-threshold 0, active-defrag-ignore-bytes 104857600 |
| intrinsic-latency 5 ×3 | worst 1214x, 16467x, 4121x of 37 ns: about 0.05 to 0.61 ms |
| Big/hot key box | HLEN 200000; MEMORY USAGE 9634717; HOTKEYS total 5198 µs, profile 4080 µs, next 9 µs; net 4250000 of 5150000; --bigkeys 200000 fields; --memkeys 9634717 bytes |
| Fragmentation | 500,000 × 100 B: used 81 MB, RSS 110 MB; after deleting each second key used 44 MB, RSS 110 MB, ratio 2.50; activedefrag yes: no change in 40 s; ignore-bytes 10mb: allocator_frag_ratio 2.04 to 1.30 in 20 s, RSS unchanged |
| Lab stubs | 17 tests completed, 17 failed |
| Lab solution | ClusterRouterTest 11/11, DiagnosticsTest 6/6 |

## Sourced, not run (read now)

- Cluster spec: HASH_SLOT = CRC16 mod 16384, XMODEM, `123456789` gives 31C3; hash tag rule; bus port = data port +
  10000 or `cluster-port`; only database 0; acknowledged writes can be lost, minority side after NODE_TIMEOUT.
- Latency docs: KEYS a common cause, use SCAN; intrinsic latency measures time the kernel does not run the process.
- HOTKEYS docs: since 8.6.0; CPU time and network bytes per key.
- Redis licenses page: ≤7.2 BSD-3-Clause, 7.4 RSALv2 or SSPLv1, ≥8.0 adds AGPLv3.
- valkey.io: BSD, backed by the Linux Foundation, latest release 9.2.2 (page read now).

## Changed or removed claims

| Old claim | Now |
|---|---|
| KEYS 138 to 343 ms, GET waited 134 to 294 ms; SCAN 0.8 to 2 s (13 s once), GET 10 to 27 ms; slow log 133,736 / 145,531 µs | KEYS 91 to 102 ms, GET 89 to 98 ms; SCAN 547 to 609 ms, GET 1 to 3 ms; 88,925 to 97,766 µs |
| Clean-up EVALs 122,344 and 138,812 µs | 63,796 and 75,713 µs |
| Intrinsic latency worst about 50 ms (549284x) | 0.05 to 0.61 ms |
| Atomic migration 1,001 keys in 31 ms; the box 61 ms | 1,002 keys in 2 to 4 ms |
| HOTKEYS profile 35,266 of 42,732 µs (83%); benchmark 24,875 requests/s p50 0.911 ms | 4,080 of 5,198 µs (78%); 256,410 requests/s p50 0.103 ms (not in the text) |
| Fragmentation: 85 MB used, RSS 101 MB, ratio 2.04 after deletes; defrag gave RSS 70 MB, ratio 1.42 in 20 s | 81/110 MB, 44/110 MB, ratio 2.50; default defrag did nothing (100 MB ignore-bytes); lowered threshold cut allocator_frag_ratio to 1.30, RSS unchanged |
| Valkey "now at 9.1", "from Redis 7.2.4", Amazon and Google | 9.2.2 shown on valkey.io; the fork version and backers are not on the page, so out |
| Valkey 9.0 numbered databases and own slot migration; Lettuce 7 reloads on redirects; Jedis multi() throws; READONLY replicas; CLUSTER SLOT-STATS; sharded pub/sub | Out: not read or run now |

## Spoken lines of the old video `cluster-slots`

No spoken number disagrees with the runs: slots 9055 and 13182, MOVED from node 1, the lab announcing 127.0.0.1, both
demos printing slot 9055 on node 2. Two lines are a story, not a measurement: "It has grown to 40 GB and 300,000
commands a second" (the scenario; the new text does not use it) and "how many come back MOVED?" (two in three for a
uniform hash; not measured now).

## Checks

- `python3 site/validate.py content/lessons/cache-10.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cache-10`: 0 problems.

## Not tested

- The unchanged `env/redis-cluster.yml` on ports 7001-7003 (the runs used the port-shifted copy).
- `latency-monitor-threshold`, `LATENCY DOCTOR`, `INFO commandstats`; a cluster with replicas and a failover.
- The site build.
