# cache-04 Bitmaps, HyperLogLog, geo and the Redis 8 built-ins (format 2)

Generator: `brief/gen/cache04.py`. Record: `content/lessons/cache-04.json`. Old record (format 1): book voice, opening and
closing, 4 sections, a stepper, flashcards. Pairs track.

## What changed

- 4 parts (the old count; the four subjects of the title), 1,222 words of prose (293, 284, 310, 335). Part 2 (index 1)
  keeps the subject of the video `hyperloglog`.
- New keys: `format`, `before` (cache-03, cache-02), one figure per part, `analogy`, `in_your_world`, `mistake`.
  Removed: `opening`, `closing`, `flashcards`, the stepper of part 2.
- Analogy: the fair with coin flips of the old lesson and of the video. Not used for another idea in the course, a daily
  scene, and the mechanism itself (runs of zeros). Kept so that the video picture stays right.
- New measured facts: set of 1M ids 37,277,582 B vs bitmap 131,094 B; SETBIT at 800,000,000 takes 16.6 to 18.4 ms and
  makes 100,000,001 B; offset 4294967296 error; HLL estimates at 1,000 / 1M / 10M; shared leading geohash bits; Bloom
  false positive rate 503 in 1M at 0.1%, 0 false negatives; a default (auto-created) filter: 14 sub-filters, 9,735 in 1M.
- Minutes: 55, an estimate: 1,222 words (9.4), try boxes 17, lab 15, quiz 5, drill 5, video 5.1.
- No lab code, test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Bitmap | Card 42 is bit 42, in the sixth byte | Anatomy | Q2: one piece of data (the 6-byte string of day 1) and its parts. Q1 no: the size comparison is two numbers, in the text |
| 2 HyperLogLog | 14 bits pick the register, the zeros give the rank | Anatomy | Q2: one 64-bit hash and its parts. The text explains a mechanism, so the error numbers stay in the text |
| 3 Geo | Nearer terminals share more leading bits | Chart (bars) | Q1: four numbers (shared bits) against distance |
| 4 Bloom and built-ins | A 0 from the filter skips the database | Sequence | Q4: fraud check, filter, database in turns; the database is asked only after a 1 |

No isometric scene: Q6 is not the first yes in any part. figshot 0 problems; light and dark, wide and phone looked at.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3, compose project cache-04 on 127.0.0.1:55737)

| Fact | Run |
|---|---|
| Box 1 output (0,0,1,2,...,13,1,13,3,13,1,6,0,125000,string) | one run |
| 1M-member set 37,277,582 B; bitmap of 1M bits 131,094 B (MEMORY USAGE) | one run |
| SETBIT big 800000000 1: slow log 16,815 / 16,625 / 18,351 µs; STRLEN 100000001 | three runs |
| SETBIT big 4294967296 1: ERR bit offset is not an integer or out of range | one run |
| Box 2 output (1, 0, 3, 27, 1, 101058, 100000, 12304, 14364, 4361843, HYLL, string) | one run |
| HLL 1,000 -> 1,005 (1,908 B); 10,000 -> 9,987 (12,304 B); 1M -> 992,165; 10M -> 10,073,827 | one run each (deterministic hash) |
| Box 3 output; ZRANGE WITHSCORES; GEODIST from t-dam 0.8054 / 4.0601 / 11.2373 / 35.0466 km; shared leading bits 26 / 23 / 19 / 16 (python on the scores) | one run |
| Box 4 output; MODULE LIST bf, search, timeseries, vectorset, ReJSON | one run |
| BF.RESERVE 0.001 1000000, 1M adds, 1M other checks: 503 false positives; 999,948 inserted; 0 false negatives | one run |
| Auto-created filter (BF.ADD defaults), 1M adds: 14 filters, 990,219 inserted, 9,735 false positives in 1M | one run |
| Compare, worked, drill code: javac / kotlinc against Jedis 8.0.2, run on 55737 (true false; hour 1, day 2 for a card in two hours plus one more) | one run |
| Lab: solutionTest 13 tests 0 failures (7 + 6); test (stubs) 13 of 13 failed | one run |

## Sourced, not run (read now)

- HyperLogLog: up to 12 KB, standard error 0.81%, encoded as a string: Redis docs, HyperLogLog.
- Geo: bits interleaved into a 52-bit integer, 1 + 8 areas per search, Haversine, error up to 0.5%, latitude limits
  ±85.05112878: Redis docs, GEOADD.
- Bloom: 14.378 bits per item and 10 hash functions at 0.1%; formulas; sub-filter stacking: Redis docs, Bloom filter.
- Redis 8.0 brings the Query Engine, JSON, time series, five probabilistic types and a beta vector set: 8.0.0 release notes.

## Removed claims (no run and no source read now)

- BITOP DIFF, DIFF1, ANDOR, ONE "added in 8.2" (DIFF ran on 8.10.3; the version of origin is not stated now).
- Redis 8.12 roaring bitmaps "a test release in November 2026".
- Redis 8.8 Array type preview; Cuckoo, Count-min, Top-k, t-digest by name (only the "five probabilistic types" line stays).
- Ertl's estimator since Redis 4.0; `hll-sparse-max-bytes` 3,000 default.
- The deeper table of TinyHyperLogLog errors for 16 to 16,384 registers (no demo in the lab to run it).
- Old "a set of a million card ids took about 30 MB" (now 37 MB).

## Wrong lines of the old video `hyperloglog`

None of its numbers is wrong: 4.4 MB (4,361,843 B), 101,058, 1.06%, 14,364 B, 12,288 B, 16,384 registers, 0.81% were
measured or read again. The fair and coin picture is still the analogy. Two lines are not in the new text:

- "But there are 20,000 shops, counted every hour." (not in the text; harmless)
- "It's the laziest head count ever taken, and it works." (a joke; harmless)

## Checks

- `python3 site/validate.py content/lessons/cache-04.json`: 0 errors, 1 warning (the info line).
- `node site/figshot.cjs cache-04`: 0 problems.

## Not tested

- The page in the site build. The second Jedis `bfReserve` call (the compare note's ERR item exists) was seen only from
  redis-cli.
