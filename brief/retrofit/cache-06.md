# cache-06 Caching patterns and stampedes (format 2)

Generator: `brief/gen/cache06.py`. Record: `content/lessons/cache-06.json`. Old record (format 1): opening and closing,
5 sections, a stepper and a simulator, flashcards. Pairs track.

## What changed

- 5 parts, the old subjects and order, short headings. 1,577 words of prose (294, 334, 281, 332, 336). Part 4 (index 3),
  "A hundred misses at once: the stampede", keeps the video `cache-stampede`.
- New keys: `format`, `before` (cache-05, cache-01), one figure per part, `analogy`, `in_your_world`, `mistake`.
  Removed: `opening`, `closing`, `flashcards`, the stepper and the race simulator (the next lesson takes the race apart).
- Analogy: the café notebook and the sticky note by the till (notebook = database, sticky note = cache entry), the same
  picture as cache-07, which follows. The old bakery is dropped: it is not one of the known pictures, and cache-07 already
  uses the notebook for the same cache.
- Part 2 has no try box (as before). Minutes: 55, an estimate: reading 12.1, try boxes 14, lab 15, quiz 5, drill 5,
  video 5.7.
- Demos `CacheAsideDemo` and `StampedeDemo` read `REDIS_PORT` (done with cache-05; default 6379 unchanged). No test or
  solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Cache-aside | One miss loads the row, then reads hit | Sequence | Q4: app, Redis and database in turns; the brief names the cache-aside read |
| 2 Patterns | Two SETs can swap, two deletes cannot | Compare | Q3: the same two commits with SET or with DEL. The pattern table is a table, not a figure |
| 3 Jitter | Jitter cut the busiest minute from 10,000 to 879 | Chart (bars) | Q1: keys per minute, flat vs jitter |
| 4 Stampede | One pod loads, the others wait for Redis | Sequence | Q4: two pods, Redis and the database; the order (NX first) is the point. The brief names the stampede |
| 5 XFetch | XFetch cut a refresh from 31 recomputes to 3 | Chart (bars) | Q1: recomputes per refresh for four rules |

No isometric scene: Q1, Q3 or Q4 comes first in each part. figshot 0 problems; light and dark, wide and phone looked at.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3, compose project cache-06 on 127.0.0.1:55739)

| Fact | Run |
|---|---|
| CacheAsideDemo Java two runs, Kotlin one run: miss 132.57 / 137.56 / 133.32 ms, hits 0.49 to 1.79 ms, TTL 3600 | three runs |
| Box 3 output: flat all in minute 60; jitter minutes 54 to 65, 794 to 879 a minute; marker, TTL 60, nil | one run |
| StampedeDemo Java three runs, Kotlin one: 100 / 1 / 4 / 1 calls; 212 to 240 ms | four runs |
| XFetchDemo Java and Kotlin: same output (30.8, 16,790, 1,679; 2.7, 188, 9.0 s; 1.6, 164, 25.3 s) | two runs |
| Scratch copy of XFetchDemo with beta 0.5: 6.8 (max 34), 288 missed, 403 an hour, 2.4 s early | one run |
| COMMAND DOCS DELEX since 8.4.0; DELEX IFEQ with the wrong token 0, with the right one 1 | one run |
| Hit-ratio arithmetic from the measured 0.6 ms hit and 133 ms miss: 7.2 ms at 95%, 1.9 ms at 99% | arithmetic |
| Lab: solutionTest 15 tests 0 failures (6 SingleFlight, 2 JitteredTtl, 7 MerchantCache). Stubs: 15 of 15 failed | one run |

## Sourced, not run (read now)

- Read-through via CacheStore, write-through `put` waits for the store, write-behind delay, coalescing, reordering, cache
  as system of record, refresh-ahead factor 0.5 with expiry 60 s: Oracle Coherence 14.1.2 docs, Caching Data Sources.
- XFetch rule, 50-minute fixed window, ln 10,000 ≈ 9.2, expected stampede ≈ 2.4, optimality: Vattani, Chierichetti,
  Lowenstein, PVLDB 8(8), 2015.
- "With a pool of 20 connections, 80 queries wait" is arithmetic on an assumed pool, not a run (the pretend database has no pool).

## Removed claims (no run and no source read now)

- Caffeine `LoadingCache`, `refreshAfterWrite` and `Cache.get(key, loader)`.
- Coherence "cannot make the two writes succeed or fail together" as worded (the docs say it for stores on separate servers).
- Old hit-ratio example (0.3 ms hit, 120 ms miss, 6.3 / 1.5 ms); replaced with measured numbers.
- Go deeper: client-side caching with RESP3 and Jedis `cacheConfig`; Meta memcache stale reads; the paper's week-long replay.
- Old beta 0.5 line ("288" recomputes per hour was not printed; it is the missed reads; per hour is 403).

## Wrong lines of the old video `cache-stampede` (part index 3, 340.1 s)

No fact is wrong: 100 calls, 1 with single-flight, 4 with 4 pods, 1 with the lock, about 210 ms (now 212 to 224 ms), NX,
PX 2000, 10 ms polls. The picture is now the café notebook, not the bakery. If the course wants one picture, voice again:

- "Picture a bakery with a shelf of bread by the door."
- "This is a cache stampede, also called a thundering herd: a hundred customers walking to the back of the bakery for the same loaf."
- "A hundred customers, one loaf, and a baker who gets to sit down."
- "Here the bakery picture breaks."
- "Next, we'll bake the next loaf a little before the shelf runs out."

## Checks

- `python3 site/validate.py content/lessons/cache-06.json`: 0 errors, 1 warning (info).
- `node site/figshot.cjs cache-06`: 0 problems.

## Not tested

- The page in the site build. The compare code (a simplified `MerchantCache.get`) and the worked lock snippets were not
  compiled on their own; the same calls ran inside the lab solution and `StampedeDemo`.
