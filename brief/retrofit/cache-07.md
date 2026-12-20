# cache-07 Keeping a cache honest: invalidation, leases and consistency (format 2)

Generator: `brief/gen/cache07.py`. Record: `content/lessons/cache-07.json`. Old record (format 1): book voice, opening and
closing, 5 sections, a stepper, an aside, flashcards. Pairs track (cache): each Java sample has its Kotlin twin.

## What changed

- 5 parts, 1,825 words of prose (320, 371, 380, 355, 399). Same 5 subjects in the same order. Part 2 (index 1) keeps the
  subject of the video `stale-set`.
- New keys: `format`, `before` (cache-06, cache-02), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper of part 2, the aside.
- Analogy: the café notebook and the sticky note of found-01 (notebook = the record, sticky note = the cache entry; the
  cache track builds on it). The stale set is a late note, a lease is your initials on the empty place, which the
  manager rubs out, a tombstone a blank note with only the line number. It replaces the shop window and tickets of the old
  text and of the video.
- Part 5 has no try box (the validator allows one part without).
- Compare and drill: the lease cache of `StaleSetDemo.java` and `StaleSetDemo.kt` (lab code that ran), cut by the
  generator. The old hand-written Kotlin twin of `LeasedMerchantCache.get` (never compiled) is out.
- Minutes: 55, an estimate: 1,825 words at 130 a minute (14), try boxes (12), lab 4 steps (12), quiz 5, drill 5, video
  `stale-set` about 5.3.
- Lab change (no test, no solution): the demos of cache-07 to cache-10 (`StaleSetDemo`, `TokenBucketDemo`, `WindowDemo`,
  `SnapshotDemo`, `LatencyDemo`, Java and Kotlin) read the port from `REDIS_PORT` (default 6379, as before), the
  same change as txn-06. The try step of part 2 says so.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Delete, do not update | Two SETs can land out of order; two DELs cannot | Compare | Q3: the same race of two writers in two versions (SET on save, DEL on save); the drawing shows where each ends. Q1, Q2 no |
| 2 Stale set | The fill of reader A lands after the DEL | Sequence | Q4: reader A, writer, Redis, database in turns; the order (read, commit, DEL, late SET) is the race |
| 3 Lease | The DEL takes the lease, so the late fill fails | Sequence | Q4: reader A, writer, Redis; the DEL between the lease and the fill is the point. Not Q3: one version shown |
| 4 Versions | A tombstone keeps v2, so the old fill fails | Compare | Q3: the same late fill against a plain DEL and a tombstone (races 3 and 4) |
| 5 Crash, CDC, TTL | The CDC reader sends the DEL that the crash lost | Sequence | Q4: app, database, CDC reader, Redis; the order commit, crash, log read, DEL matters |

No isometric scene: Q6 is not the first yes for any part. figshot: 0 problems. Wide and phone, light and dark looked at.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3, compose project cache-07 on 127.0.0.1:55740)

| Fact | Result |
|---|---|
| Box 1 | OK, OK, "Fietsen Utrecht", (integer) 1, (integer) 0, (nil) |
| Box 3 (lease) | 0, OK, (nil), 1, 0, (nil), OK, 1, "Velo Utrecht", 0 (first DEL 0 after box 1) |
| Box 4 (tombstone) | 1, 1, ver 2, 0, 1, ver 2 name Velo Utrecht, 1, 1, "Fietsen Utrecht" (first DEL 1 after box 3) |
| `StaleSetDemo` Java ×3, Kotlin ×1 | identical output each run: race 1 `DEL: 0 keys deleted`, B stale with 3600 s; race 2 `1 keys deleted`, A refused, B fresh; race 3 stored v1, stale; race 4 refused (seen v2), fresh |
| Lab stubs | `./gradlew :redis:test --tests 'sfz.cache.l07.*'`: 11 tests completed, 11 failed |
| Lab solution | `solutionTest`: LeasedMerchantCacheTest 8/8, StaleSetRaceTest 3/3, 0 failures |

From the test code, not a run: the third test of `StaleSetRaceTest` uses the lease cache (lab step 4).

## Sourced, not run (read now)

- Memcache paper (NSDI 2013, pdftotext): deletes because idempotent (sec. 3); lease = 64-bit token bound to the key,
  delete invalidates it, "stale set" named; one token per key every 10 s; peak 17K/s to 1.3K/s; load-link/store-conditional;
  mcsqueal on each database, reads committed SQL, broadcasts deletes; 4% of deletes invalidate data; stale values.
- Meta "Cache made consistent" (2022): x=42/x=43 race and "indefinitely"; TAO more than one quadrillion queries a day;
  Polaris acts as a client, rechecks at 1, 5, 10 minutes; six nines to ten nines; metadata @version 4 bug found in under
  30 minutes.
- Uber CacheFront post (2024): over 40M requests a second on Docstore (built on MySQL); Lua script with EVAL writes only
  if the timestamp is newer; Flux tails the binlog, consistent within seconds; 99.99% consistent; default TTL 5 minutes.
- Redis scripting docs: a script runs as one command (txn-06 read it; the claim is in the docs page linked).

## Removed claims (no run, no source read now)

| Claim | Reason |
|---|---|
| DDIA calls it a dual write | Book not read now; the text defines the term itself |
| "About one cache write in a million was still wrong five minutes later" (Meta) | The post gives six nines and ten nines; "one in a million within five minutes" is not its wording |
| Uber "within seconds" kept; Uber compare mode gives 99.99% | The post does not tie 99.99% to compare mode; text says "99.99% consistent" only |
| Memcache two-second hold-off, remote markers, Redis client-side caching and Jedis, `SET IFEQ` (old deeper) | Not read or not run now |
| Old Java worked step 4 (never compiled) | Out; the worked example is the Lua scripts of box 4 |

## Spoken lines of the old video `stale-set` now wrong or unsupported

1. "Picture a shop window. The prices live on a list in the back office ..." (and each later window, tag, clerk and
   ticket line): the lesson now uses the café notebook and the sticky note.
2. "When Meta measured its own cache, about one write in a million was still wrong five minutes later." No such figure
   in the source.
3. "until you serve a quadrillion reads a day": the post says queries.
4. "The rule from the last lesson is simple": the course names lessons by title, not by "last".
5. "Before a clerk copies a price, he takes a numbered ticket from the office": a lease is now initials on the board.

No line is wrong about the protocol, the commands or the demo output.

## Checks

- `python3 site/validate.py content/lessons/cache-07.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cache-07`: 0 problems.

## Not tested

- The page in the site build (not run, as the task says).
- The half-done stub counts of lab steps 2 and 3.
- The Uber and Meta numbers (sources only).
