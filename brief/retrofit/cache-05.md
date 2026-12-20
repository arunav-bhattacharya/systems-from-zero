# cache-05 Expiry, eviction and memory (format 2)

Generator: `brief/gen/cache05.py`. Record: `content/lessons/cache-05.json`. Old record (format 1): opening and closing,
5 sections, two steppers, flashcards. Pairs track.

## What changed

- 5 parts, the old subjects and order, short headings (40 characters or fewer). 1,489 words of prose (300, 305, 265, 331,
  288). Part 4 (index 3), "What to throw away: LRU, LFU, SIEVE", keeps the video `cache-eviction`.
- New keys: `format`, `before` (cache-02, cache-01), one figure per part, `analogy`, `in_your_world`, `mistake`.
  Removed: `opening`, `closing`, `flashcards`, both steppers. The double-charge story of the old opening is now `mistake`
  and `explain_back`.
- Analogy: the desk and shelf of store-03 (The buffer pool). Same idea: a small fast place, a full desk, which book goes
  back. Its paper tabs are already the clock sweep, the cousin of SIEVE. Added: a return-by slip = TTL.
- Minutes: 60, an estimate: reading 11.5, try boxes 22, lab 15, quiz 5, drill 4, video 4.5.
- Lab demos (allowed, needed for the scratch port): `ExpiryDemo`, `EvictionDemo` (Java and Kotlin) and the l06
  `CacheAsideDemo` and `StampedeDemo` now read `REDIS_PORT`. The defaults (6379, 6380) are the same, so the text for
  learners does not change. Same pattern as txn-06, cache-09 and cache-10. No test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 TTL | A plain SET drops the deadline, KEEPTTL keeps it | Compare | Q3: the same key after two versions of SET. Q1 no: TTL values are states, not quantities to compare |
| 2 Expiry | Expired keys stay in memory after the deadline | Chart (bars) | Q1: DBSIZE at six checks after the deadline |
| 3 noeviction | A full Redis refuses writes, serves reads | Sequence | Q4: app and Redis in turns. The check comes before each write, so the order matters |
| 4 Policies | A scan raises LRU misses, not SIEVE misses | Chart (bars) | Q1: six miss ratios |
| 5 Sampling | Random eviction lost a third of the hot keys | Chart (bars) | Q1: hot keys left under three policies |

No isometric scene: Q1, Q3 or Q4 comes first in each part. figshot 0 problems; light and dark, wide and phone looked at.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3, compose project cache-05 on 127.0.0.1:55738)

| Fact | Run |
|---|---|
| Box 1 output (86400, 86399999, -1, 86400, 60, 0, 1, 0, -1, -2, keys=2,expires=1) | one run |
| COMMAND DOCS: KEEPTTL 6.0.0; EXPIRE NX/XX/GT/LT 7.0.0; HEXPIRE 7.4.0. HEXPIRE/HTTL on one field: -1 and 60 | one run |
| CONFIG GET hz 10; maxmemory 0; maxmemory-samples 5; lfu-decay-time 1, lfu-log-factor 10; allkeys-lrm accepted | one run |
| ExpiryDemo Java 3 runs, Kotlin 1 run: writes 525 to 582 ms, 39 MB; first check after deadline: expired 1 (2 runs), 19,422 and 30,528 (2 runs) | four runs |
| Polling script (scratch Ex5.java): last of 500,000 keys gone 1,727 / 1,767 / 2,104 ms after deadline; then expired_keys_active 1,500,000, expired_time_cap_reached_count 198 | three runs |
| redis-small empty used_memory 1,478,752. noeviction: batch 3 OOM after 604 (Java) and 582 (Kotlin); stop at 4,218,880 B | two runs |
| Box 3 output; used_memory 4.01M vs rss 29.62M | one run |
| allkeys-lru hot 200/200 (three runs; cold 141,438,800,800 / 149,431,799,800 / 143,436,800,800); random hot 133/130/127; lfu hot 200, cold 502,515,499,664; volatile-lru OOM in batch 3, 0 evicted | 9 + 3 runs |
| OBJECT FREQ hot:1 6 and 7 (two LFU runs), cold 5; under LRU: ERR An LFU maxmemory policy is not selected; OBJECT IDLETIME hot:1 3 | one run each |
| PolicyDemo Java three runs and Kotlin one run: same table (FIFO/LRU/SIEVE 53.5/49.3/40.0, 29.8/26.1/21.6, with scans 32.2/29.0/21.6) | four runs |
| BLESS GET on 8.10.3: ERR unknown command | one run |
| Worked: 100,000 notes 166 B each by used_memory, MEMORY USAGE 126 (three runs); compare code Java and Kotlin: OK, null, TTL 86400; without keepTtl -1 | three runs |
| Lab: solutionTest 13 tests, 0 failures (7 SampledLru + 6 EvictionProbe). Stubs: 13 of 13 failed. A first solutionTest call failed with BUILD FAILED and wrote no results; the next call passed, cause not found | |

## Sourced, not run (read now)

- Absolute Unix ms deadlines, passive and active expiry, replicas wait for DEL: Redis docs, EXPIRE.
- 20 keys per batch, 10% stale repeat, 25% of a round, fast round 1 ms, active-expire-effort 1 to 10: `expire.c` 8.10.3.
- Pool of 16 (`evict.c`), 24-bit clock with 1 s resolution (`server.h`), LFU 8-bit counter and 16-bit minutes (`evict.c`), LFU_INIT_VAL 5.
- maxmemory 0 = no limit on 64-bit; big commands can pass the limit; replication/AOF buffers not counted; volatile = noeviction with no TTL; 10 samples near true LRU; LFU saturates at about a million hits; LRM from 8.6; BLESS from 8.12: Redis docs, Key eviction.
- 6,594 traces, one-hit wonders 26% and 72%, small queue 10%: S3-FIFO paper (SOSP 2023).
- SIEVE 13 to 18% fewer misses than LRU on Zipf, 2x throughput on 16 threads, NSDI 2024: SIEVE website.

## Removed claims (no run and no source read now)

- 500,000 keys reclaimed in "about 1.1 seconds", memory "40 MB to 2 MB" (now 1.7 to 2.1 s; memory at the last check 9 to 16 MB).
- OOM killer, exit code 137.
- Valkey 9.0 added HEXPIRE.
- S3-FIFO "lowest miss ratio on 10 of 14 groups" and "six times LRU" (both are in the paper, but left out for length).
- ARC and W-TinyLFU in Go deeper; the active-expire-effort 10 numbers (65 keys, 43%, 1%).
- "Every policy except volatile-lru evicts 1,050 to 1,150 keys" (now about 1,020 to 1,110).

## Wrong lines of the old video `cache-eviction` (part index 3, 268.9 s)

No line is wrong. Its lab numbers (21.6, 26.1, 32.2, 29.0; 6,594 traces, 26%, 72%; twice LRU speed on 16 threads) match
the new runs and sources. Its picture (a library shelf and a basement, a sticky dot per book) is close to the lesson's
desk-and-shelf picture but not the same words. Voice the opening again only if the course wants one picture:

- "Picture a library with full shelves. A new book arrives, and one book has to go down to the basement."
- "SIEVE, from 2024, keeps the books in arrival order, and gives each one a sticky dot."

## Checks

- `python3 site/validate.py content/lessons/cache-05.json`: 0 errors, 1 warning (info).
- `node site/figshot.cjs cache-05`: 0 problems.

## Not tested

- The page in the site build. The worked health-check Java code (the Kotlin twin compiled and ran). Kotlin EvictionDemo
  under the other policies (only noeviction).
