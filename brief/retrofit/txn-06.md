# txn-06 Serial execution: Redis MULTI, WATCH and Lua (format 2)

Generator: `brief/gen/txn06.py`. Record: `content/lessons/txn-06.json`. Old record (format 1): book voice, opening and
closing, 5 sections, a sim, a stepper, flashcards. Pairs lesson: each Java sample has its Kotlin twin.

## What changed

- 5 parts, 1,789 words of prose (372, 339, 364, 351, 363). Same 5 subjects in the same order. Part 3 (index 2) keeps
  the subject of the video `watch-multi`: MULTI/EXEC, WATCH, the card `balance:7`.
- New keys: `format`, `before` (cache-02, txn-02, txn-05), `analogy`, `in_your_world`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the sim of part 2, the stepper of part 3.
- Analogy: the post office clerk of cache-02 ("Inside an in-memory store"), the picture that the course already uses
  for the one Redis thread (rule 7). It replaces the café barista of the old text and of the video.
- Part 5: VoltDB and the 16 KB chunk claim are gone; the CROSSSLOT error and hash tags are now measured.
- Minutes: 65, an estimate: 1,789 words at 130 a minute (13.8), try boxes (19), lab 5 steps (15), quiz 5, drill 5,
  video `watch-multi` about 5.8.
- Lab change (not tests, not solutions): `PipelineDemo.java` and `PipelineDemo.kt` read the port from `REDIS_PORT`
  (default 6379, as before), so the demo could run against the writer's own port 55406. Try step 2 says so.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Serial execution | One waiting client got 24,600 SETs a second, and the same thread ran 2.2 million | Chart (bars) | Q1: four numbers to compare (redis-benchmark medians) |
| 2 Two commands | Both pods read 100, and the second SET erases the first debit | Sequence | Q4: two pods and Redis in turns; the order GET, GET, SET, SET is the bug. Q1 to Q3 no |
| 3 MULTI/EXEC, WATCH | A write after WATCH makes EXEC run nothing | Sequence | Q4: two terminals and Redis; the write between WATCH and EXEC is the point |
| 4 Lua script | One EVAL carries the decision, the keys and the amount | Anatomy | Q2: one piece of text (the EVAL command) and its parts (source, numkeys, KEYS, ARGV). Q1 no numbers |
| 5 Limits | 5,000 SETs took 1,639 ms one by one and 8.9 ms in one pipeline | Chart (bars) | Q1: three times to compare (PipelineDemo medians) |

Wide and phone, light and dark looked at: fine. figshot: 0 problems.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3, compose project txn-06 on 127.0.0.1:55406)

| Fact | Runs |
|---|---|
| `io_threads_active:0` | INFO, one run |
| redis-benchmark SET c=1 | 24,420 / 24,600 / 25,445 rps, p50 0.039 ms |
| SET c=50 | 229,358 / 233,645 / 224,467, p50 0.103 ms |
| SET c=50 -P 16 | 2,242,153 / 2,277,904 / 2,227,172, p50 0.295 to 0.303 ms |
| EVAL transfer c=50 | 216,920 / 230,415 / 207,684, p50 0.175 to 0.191 ms |
| Box 1 | "100", "100", OK, OK, "50"; DECRBY 70, 20, -10 |
| Box 2 | 7000 / ERR not an integer / 3000; ERR wrong number of arguments; EXECABORT; MGET 7000 3000; WATCH: "10000", 2000, (nil), "2000"; IFEQ (nil), OK; INCREX 1000, 0; "1000" |
| Box 3 | SHA 3ccbfe4f...; EVALSHA 1, 0; NOSCRIPT after SCRIPT FLUSH; FUNCTION LOAD "ledger"; FCALL 1; MGET 6000 4000 |
| PipelineDemo Java ×3 | one by one 1639.2 / 1765.6 / 1616.8 ms; Jedis pipeline 8.6 / 9.4 / 8.9; Lettuce async 192.6 / 174.4 / 159.8 |
| PipelineDemo Kotlin ×3 | 1602.1 / 1592.6 / 1692.2; 8.6 / 9.2 / 8.4; Lettuce coroutines 240.2 / 314.8 / 211.7 |
| One-node cluster (second redis-server inside the container, port 7406, not published) | `MSET acct:a 1 acct:b 2` CROSSSLOT; `MSET {acct}:a 1 {acct}:b 2` OK; KEYSLOT 15785, 3530, 3383, 3383 |
| Compare, worked, drill code | compiled and run with javac/kotlinc against Jedis 8.0.2: compare printed `7000 3000` in both; scripted debit of 30 from 20 returned false |

## Sourced, not run (read now)

- H-Store paper (VLDB 2007): about 200 records for the heaviest TPC-C transaction, under one millisecond, single-threaded
  sites, 70,416 vs 850 TPC-C transactions a second, a system with 2/3 of its time in logging.
- Redis transactions docs: no rollback (one quote), other clients never served in the middle, WATCH and expiry/eviction.
- Scripting docs: script blocks all server activity, cache lost at restart/failover/SCRIPT FLUSH, keys in KEYS for
  Cluster, pipelined commands can interleave with other clients, effects replication default since 5.0 and verbatim
  removed in 7.0, SCRIPT KILL only before a write. Functions docs: 7.0, saved and replicated.
- Pipelining docs: replies queued in memory, batches of about 10,000, no help for read-then-write.
- Cluster spec: 16,384 slots, CRC16(key) mod 16384, multi-key only in one slot, hash tags.

## Removed claims (no run, no source read now)

- VoltDB "about 1,000 cross-partition writes a second".
- Redis reads pipelined commands "in chunks of up to 16 KB".
- Lettuce "by default still sends each command as you make it" (connection detail).
- Old numbers 26,881, 1,848,428, 193,236 rps; 1,101 to 1,642 ms; Lettuce 147 to 159 ms (replaced by own runs).
- Deeper: script flags, `FCALL_RO`, frozen time in scripts, maxmemory checks (not read now).
- Worked step with a Jedis `increx` call (API not checked); replaced by the redis-cli INCREX lines that ran.

## Wrong lines of the old video `watch-multi`

- "Picture a café with one barista." and the barista lines after it ("She makes one drink at a time...", "A real barista
  would notice...", "Back to the café...", "She keeps a little list..."): the lesson now uses the post office clerk of
  cache-02 (rule 7).
- "Pod A watches again, reads 50, checks that 30 still fits, and writes 20." and the replay with 100/70/50 under WATCH:
  not run in that form; the box runs 10000, DECRBY 8000, EXEC (nil).
- "If fifty pods write the same card all day, it turns into musical chairs. Most attempts lose": no run or source.
- "After pod A's WATCH, pod B sets balance:7 to 100, the value it already had ... It answers nil": not run here.

## Checks

- `python3 site/validate.py content/lessons/txn-06.json`: OK, 0 errors, 1 warning (info).
- `node site/figshot.cjs txn-06 <scratch>`: 5 figures, 0 problems.
- `./gradlew :redis:solutionTest --tests 'sfz.txn.l06.*'`: 11 tests, 0 failures (WatchTransferTest 5, ScriptedLedgerTest 6). Stubs: 11 of 11 fail.

## Not tested

- The lab steps with a half-written stub; the cluster box of `env/redis-cluster.yml` (fixed ports 7001-7003, so a
  one-node cluster inside the txn-06 container was used); the site build.
