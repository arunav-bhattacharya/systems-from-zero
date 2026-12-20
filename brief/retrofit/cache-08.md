# cache-08 Rate limiting and idempotency keys (format 2)

Generator: `brief/gen/cache08.py`. Record: `content/lessons/cache-08.json`. Old record (format 1): book voice, opening and
closing, 5 sections, a stepper, flashcards. Pairs track: each Java sample has its Kotlin twin.

## What changed

- 5 parts, 1,875 words of prose. Same 5 subjects in the same order. Part 3 (index 2) keeps the subject of the video
  `token-bucket`.
- New keys: `format`, `before` (cache-02, cache-05), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper of part 4, the inline Java/Kotlin fences of part 1.
- Analogy: the coffee counter with slips on a rail (found-03; the slip number is already the idempotency key in enc-04,
  model-03, sql-09). Added to it: a tally card per customer card binned each minute (fixed window) and a jar of 10
  tokens on the counter (token bucket, the picture of the video). The book shop by post of the old text is out.
- Compare: `fixed` and `slidingWithoutScript` of `WindowDemo` (Java, Kotlin). Drill: the `SLIDING` script and
  `sliding` of `WindowDemo`. Worked: the `TOKEN_BUCKET` script of `TokenBucketDemo.kt`, cut by the generator. The old
  hand-written `ChargeHandler` compare and fixed-window drill (never compiled) are out.
- Minutes: 60, an estimate: 1,875 words at 130 a minute (14), try boxes (15), lab 5 steps (15), quiz 5, drill 5, video
  about 5.
- Lab change: the demos read `REDIS_PORT` (see cache-07 note). No test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Counter with deadline | A crash after INCR leaves the key with no TTL | Compare | Q3: the first attempt of a minute in two versions (two commands with a crash, one command); the end state differs |
| 2 Sliding window | A fixed window let in 10 attempts in 1.4 seconds | Compare | Q3: the same ten attempts against two kinds of window. Q1 no: two numbers only (10, 5) |
| 3 Token bucket, GCRA | The jar allows a burst of 10, then 2 a second | Flow | Q5: one bucket changes state (full, burst, steady, full again). Q1 no: the three counts are all 10, nothing to compare |
| 4 Idempotency key | The retry finds the claim, so it does not charge | Sequence | Q4: two attempts, Redis and the bank in turns; the retry during the charge is the point |
| 5 Fingerprint, owner | The claim holds a state, a hash and an owner | Anatomy | Q2: one value (`P|h-4f1c|t-1`) and its parts |

No isometric scene: Q6 is not the first yes for any part. figshot: 0 problems (after fixing three OFFCENTRE). Wide and
phone, light and dark looked at.

## Measured on the test Mac (Apple M2 Max, Redis 8.10.3, compose project cache-08 on 127.0.0.1:55741)

| Fact | Result |
|---|---|
| Box 1 | 0, 1, TTL -1, 2, 3, TTL -1, 1, script 1, TTL 60, 1, INCREX [1,1] .. [5,1], [5,0], TTL 60 |
| Box 4 | 0, (nil), "P|h-4f1c|t-1", PTTL 30000, OK, the DONE value, TTL 86400 |
| Box 5 | 0, (nil), 1, (nil), (nil) for the late IFEQ, OK, the DONE value with h-4f1c |
| `WindowDemo` Java ×6, Kotlin ×3 | fixed 10 of 10 and sliding 5 of 10 each run; script 5 of 32 each run; ZCARD then ZADD 5, 6, 9, 13, 13, 15, 17, 17, 22 |
| `TokenBucketDemo` Java, Kotlin | both: 10, 10 of 20, 10; GCRA the same; bucket PTTL 4973 / 4974 ms, GCRA 4995 ms |
| Lab stubs | 14 tests completed, 14 failed |
| Lab solution | SlidingWindowLimiterTest 7/7, IdempotencyStoreTest 7/7 |

## Sourced, not run (read now)

- Cloudflare blog (2017): 50/min example, 42 × 45/60 + 18 = 49.5; 400 million requests, 270,000 sources, 0.003% wrong.
- Brandur Leach, "Rate limiting, cells, and GCRA": the name, ATM origin, TAT.
- Stripe docs: saves status code and body of the first request; removes keys after at least 24 hours; compares parameters.
- IETF draft: now version 09 (old text: 08), still an Internet-Draft; 409 for a request in progress, 422 for a reused key with another payload.
- Redis docs: INCREX since 8.8.0 (BYINT, UBOUND, EX, ENX, two-element reply); SET IFEQ since 8.4.0; SET GET returns the old value or nil.

## Changed or removed claims

| Claim | Now |
|---|---|
| IETF draft "at version 08" | Version 09 (read now) |
| `SET ... NX GET` "allowed since Redis 7.0" | No version given: the SET page read now does not state when NX and GET were first allowed together |
| Race of 32 threads "anywhere from 5 to 18" | 5 to 22 in nine runs |
| Cloudflare "6% off the real rate on average" | Dropped for length (the source has it) |
| Resilience4j, Kafka offset as key, Redis Cluster note, INCREX for the counter (old deeper) | Shortened; Resilience4j and the Cluster note are out (not read or run now) |
| A limit in Redis costs "about 0.2 ms on the lab laptop" | Not measured now; out |
| The bank takes 120 ms, the client waits 100 ms | Kept as the example of the story; not a measurement (the text does not call it one) |

## Spoken lines of the old video `token-bucket` now wrong or unsupported

1. "Picture a jar of tokens on a counter, like tokens for an arcade." The lesson places the jar on the coffee counter; the arcade is not wrong, only another scene.
2. "The trick is a lazy shopkeeper." Not in the lesson; not wrong.
3. "A program empties its jar, then stays quiet for 2 seconds, and sends 10 requests at once ... Four." Not run; it follows from the script, but no demo prints it.

No spoken number disagrees with the runs: 10, 10 of 20, 10 after 5 quiet seconds, the TTL of 5 seconds, GCRA agrees on each request.

## Checks

- `python3 site/validate.py content/lessons/cache-08.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cache-08`: 0 problems.

## Not tested

- The half-done stub counts between lab steps.
- The site build.
