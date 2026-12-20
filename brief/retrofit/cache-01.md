# cache-01 Why caches work: latency, locality and hit ratios (format 2)

Generator: `brief/gen/cache01.py`. Record: `content/lessons/cache-01.json`. Old record: format 1, 5 sections with an
opening, a closing, a stepper (LRU with three slots), an aside and flashcards.

## What changed

- 5 parts, 1,873 words of prose. Same order and subjects as before, so the video `hit-ratio` stays at section 2
  ("Count the misses, not the hits"). Short headings, each part starts with the answer and ends with "Next action:".
- The cache track is marked `"pairs"` in `content/course.json`, so the Java and Kotlin twins (`alt`) and the
  `compare` (LruMap in Java and Kotlin) stay. `LruCache.java` in the lab stays as it is.
- New keys: `format`, `before` (store-03, found-01, found-02), `analogy`, `in_your_world`, `mistake`, figures.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the aside "why is Redis faster than the database" (no run).
- Part 5 has a new try box: Redis 8.10.3 counts `keyspace_hits` and `keyspace_misses`, then `FLUSHALL` empties the cache.
- Lab: same files, 16 tests, 5 steps, 3 hints (old: 5 hints). No lab code, test or solution changed.
- Minutes: 60, an estimate: prose 14.4, try boxes 18, lab 15, quiz 5, drill 4, video 4.

## Analogy

The sticky note by the till (cache entry) in front of the café notebook of found-01 (the record). The cache track already
builds on it (cache-07: the note by the till that holds the name of a shop). The old picture, a barista's milk jug, was a
second café scene next to the coffee counter (work queue, retries), so it is gone.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Ladder | An SSD read costs about 750 RAM reads | Chart (bars, log scale) | Q1: six measured times to compare |
| 2 Skew | At α = 1, the top 1% of keys get 68% of requests | Chart (bars) | Q1: three shares to compare |
| 3 Misses | From 90% to 99% hits, the database does a tenth | Chart (bars) | Q1: database queries at three hit ratios |
| 4 Curve | Ten times the slots only halves the misses | Chart (bars) | Q1: miss ratio at four sizes |
| 5 Copies | none | no figure | The layers are a table |

No isometric scene: no part has a first "yes" on question 6 (things with a place). `figshot.cjs cache-01`: 0 problems,
light and dark looked at.

## Measured facts

Test Mac: Apple M2 Max, Docker engine 29.5.3, Redis 8.10.3 (`env/redis.yml`, project `cache-01`, port 55734, `down -v` after).

| Fact | Run |
|---|---|
| L1 1.8 to 2.0 ns, 4 MB 6.2 to 7.4 ns, RAM 114 to 126 ns, cached 4 KB read 0.7 to 0.8 µs, loopback 22 to 27 µs | `LatencyDemoKt` three times, `LatencyDemo` once |
| SSD 8 KB read with `F_NOCACHE`: 91.0 to 91.3 µs (three runs); about 750 RAM reads | a C program in scratch (store-13 runs) |
| Zipf shares, 217,407 keys touched, 69% once, 79,708 at α = 1.2 | `SkewDemo` and `SkewDemoKt` |
| LRU miss table, loop lines | `MissRatioDemo` and `MissRatioDemoKt` |
| Che's approximation 71.0, 49.4, 26.3, 8.2% | Python on the formula of the deeper part |
| Worked: 0.493, 0.334, 0.261, 0.187, 0.084, 50000; α 1.2 at 10,000: 0.082 | jshell on the solution classes |
| Try 3 in jshell: 6.285, 1.497, 0.182 | jshell |
| `keyspace_hits:2`, `keyspace_misses:1`, then 2 and 2 after `FLUSHALL` | try 5, as written |
| After a restart, the key stays and both counters start from 0; `save` is `3600 1 300 100 60 10000` | `restart`, `CONFIG GET save` |
| Lab: stubs 16 tests, 16 failed; solution 16 of 16 pass | `:redis:test` and `:redis:solutionTest --tests 'sfz.cache.l01.*'` |

The hit-ratio example (0.5 ms, 10 ms, 100,000 lookups a second; 0.3 ms and 120 ms in try 3) keeps round numbers, and the
text names them as inputs of the example, as the video does.

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| 153 clusters, about 700 billion requests, a week; 80% of workloads with R² above 0.8; most α from 1 to 2.5; median α 1.4 read-heavy, 0.9 write-heavy | Yang et al., OSDI 2020 (PDF text) |
| TAO serves more than one quadrillion queries a day | Meta Engineering, Cache made consistent |
| 6M RPS: about 60K cores without the cache, about 3K Redis cores at about 99.9% hits | Uber blog, CacheFront |

## Removed claims

| Claim | Reason |
|---|---|
| L1 holds 32 to 128 KB per core; SSD "tens of µs up to 0.1 ms" | No source read; the SSD rung is now a run |
| Data-centre round trip 0.1 to 0.5 ms; light in fibre 200,000 km/s; Amsterdam to New York 5,900 km, 60 ms, 70 to 150 ms | No run, no source read |
| Meta Memcache: 1 page view in 20 fetched 1,740 items or more (NSDI 2013) | Source not read |
| Mattson 1970, SHARDS (FAST 2015) | Sources not read; the stack-distance idea stays without names |
| DDIA 2nd edition chapter 1 counts caches as derived data | Book not read; the idea comes from found-01 |
| Old JDK output numbers (2.0, 8.1, 127.3 ns, 1.3 µs, 20.6 µs; 160 RAM reads) | Replaced by new runs (about 180 RAM reads) |

## Spoken lines of the video `hit-ratio` (section 2)

No line gives a wrong number: 1.45, 0.595 and 0.5095 ms, 10,000, 1,000 and 100 queries, 74%, five times fewer all match.
Lines that no longer match the lesson:

- "Picture a busy café. The barista makes a latte every thirty seconds ..." up to "Walking takes far longer than pouring."
- "Let's map the café. The jug is the cache ... The storeroom is the database." and "Ninety pour from the jug. Ten walk to
  the storeroom." The lesson now uses the sticky note by the till and the notebook in the back office.
- "Here are the two formulas as code, in Java and Kotlin." The lesson gives the formulas as text, not as code.

## Checks

- `python3 site/validate.py content/lessons/cache-01.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cache-01`: 0 problems.
- Lab solution tests: 16 of 16 pass.

## Not tested

- A real network round trip in a data centre, and a cache in front of a real PostgreSQL.
- `recordStats()` of Caffeine (named in the deeper part, not run).
- The site build and the page.
