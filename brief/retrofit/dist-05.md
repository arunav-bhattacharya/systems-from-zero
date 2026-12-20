# dist-05 Leases, locks and fencing tokens (format 2)

Generator: `brief/gen/dist05.py`. Record: `content/lessons/dist-05.json`. Old record (format 1): 5 sections, about 2,750
words of prose, a sim, a stepper, an aside, opening, closing, flashcards. A pairs lesson (Java and Kotlin): kept.

## What changed

- 5 parts, 1,760 words of prose (332, 337, 357, 393, 341), same order and subjects as the old 5 sections. Part 4 (index 3)
  keeps the subject of the video `fencing-tokens`.
- Running example kept: the job `settle` on `pod-a`, `pod-b`, `pod-c`, `lock:settle`, `batch-118`, tokens 33 and 34.
- New keys: `format`, `before` (dist-04, cache-02), `analogy`, `in_your_world`, `mistake`, one figure per part.
  Removed: `opening`, `closing`, `flashcards`, the aside, the sim (GET-compare-DEL race; now the compare figure of part 2)
  and the stepper (now the sequence of part 4).
- Part 5 got a try box on paper (three jobs). The other four boxes keep the redis-cli and demo steps.
- Lab change (demo only): `WatchdogDemo.java` and `WatchdogDemo.kt` read `REDIS_PORT` (default 6379, as before, same
  form as the cache demos), so the demo could run on the scratch port. No test or solution changed.
- Minutes: 60, an estimate: 1,760 words at 130 a minute (14), try boxes (16), lab 4 steps (12), quiz 5, drill 4,
  video 5.1. Rounded to 60.

## Analogy

Anna and Ben with one paper tally and one pen (the course picture for a value and its lock). The pen is lent for 10
minutes (lease); a second pen goes to Ben while Anna is on the phone; numbers on the pens with a rule on the tally are the
fencing token. Chosen because the lock is the same idea as the pen everywhere else. The deli-ticket picture of the old
text and video is not used: a number on a slip is already the idempotency key of the coffee counter.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Redis lock and deadline | A's late DEL freed the lock of B, and C got in | Sequence | Q4: A, Redis, B, C in turns; the order (lease ends, B sets, A deletes, C sets) is the bug. Q1-Q3 no |
| 2 Release own lock | Two commands leave a gap, and one script does not | Compare | Q3: the same release in two versions; the drawing shows where the DEL lands (B's key, or nothing) |
| 3 Watchdog | The watchdog kept the lease alive; 2 s did not | Chart (line) | Q1: 14 measured PTTL values over time, two series |
| 4 Fencing tokens | The store refuses token 33 after it accepted 34 | Sequence | Q4: A, Redis, B, store in turns; the refusal depends on the order of the two writes |
| 5 Redlock | A failover can give one lock to two clients | Sequence | Q4: client A, primary, replica, client B; the crash before the copy is the point |

No isometric scene: question 6 is never the first yes. `figshot.cjs dist-05`: 0 problems; light and dark looked at
(wide and phone).

## Measured facts (test Mac: Apple M2 Max, Docker 29.5.3, Redis 8.10.3 from env/redis.yml, project `dist-05`, port 56000, `down -v` after)

Raw output in `/private/tmp/claude-501/s/683815132202/scratchpad/w-dist-05/run/`.

| Fact | Result |
|---|---|
| Box 1 | DEL 0, OK, nil, PTTL 9843, -2 after the wait, OK, DEL of A = 1, OK, `pod-c` |
| Box 2 | DEL 1 (leftover), OK, script 0, `tok-b-6f1e`, DELEX 0 then 1, OK, extend OK, PTTL 29908, extend with A's token nil |
| Box 4 | DEL 0, OK, INCR 33, 34, write B 1, write A 0, hash fence 34, content `B: 4210 payouts` |
| WatchdogDemo Java x3, Kotlin x1 | watchdog PTTL ranges: 1981..2497, 2477..2998, 2476..2987, 2473..2992; fixed 2 s: 1494/991/482, 1498/996/486, 1492/980/474, 1490/980/477 then -2; RFencedLock tokens 1,2 / 3,4 / 5,6 / 7,8 |
| Lab, reference answer | 13 tests, 0 failures (RedisLockTest 9, PayoutLedgerTest 4) |
| Lab, stubs | 13 tests completed, 13 failed |

Facts from sources read in this session (Not measured):

| Fact | Source |
|---|---|
| 20 bytes from /dev/urandom; release script; failover race; Redlock N=5, majority 3, validity rule; "implement fencing tokens"; read Kleppmann and antirez; Redis does not use a monotonic clock for TTL | Redis docs, Distributed locks with Redis |
| DELEX and SET IFEQ since 8.4.0; SET IFEQ false returns null | Redis docs, DELEX and SET |
| lockWatchdogTimeout default 30 s; watchdog extends while the instance is alive; RedLock deprecated, superseded by RLock and RFencedLock, safety contested; RFencedLock methods and the store rule | Redisson docs |
| etcd 3.4.3: 1-3 s TTLs failed mutual exclusion in healthy clusters; about 18% of acknowledged updates lost with 5 clients, 2 s TTLs, pauses every 5 s; advice: fencing token such as the lock key revision | Jepsen etcd 3.4.3 |
| Efficiency vs correctness; tokens 33, 34; Redlock has no fencing; bounded delay, pauses, clock error | Kleppmann 2016 |
| Clocks count at about the same speed; agreed on monotonic time | antirez 2016 |
| etcd: one increasing revision per change | etcd API guarantees |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| The etcd lock bug "fixed after 3.4.3" | Jepsen says fixed on master; no release named. Cut |
| ZooKeeper zxid as a token | The ZooKeeper page did not load (404); cut. ZooKeeper locks as leases kept as general text |
| "A second check cuts late writes about 14 times" (from dist-04) | Not measured in this session; cut |
| A UUID has 122 random bits | Kept only in the lab comment; not in the text |
| Chubby lock-delay of up to a minute | No source read; Go deeper keeps only the sequencer idea (no number) |
| antirez on the random token for check-and-set; pauses after step 3 | Shortened; the clock-rate point and the monotonic clock stay |
| Redisson watchdog off with a fixed lease | Redisson docs do not say it; the text gives the measured result of `lock(2, SECONDS)` only |

## Spoken lines of the old video `fencing-tokens` (videos/captions/FencingTokens.vtt)

No line is wrong about the protocol, and no line names a key or a date. Lines the new text no longer supports:

1. "Picture the deli counter at a supermarket. You pull a ticket: 33." and the lines of the deli picture after it: the
   lesson now uses the pen of Anna and Ben.
2. "Then A's program freezes, for fifteen seconds" The text says "more than 10 seconds" (the box waits 10 s).
3. "That's why the numbers are safer in etcd or ZooKeeper ... both already keep a number like this." The text keeps etcd
   (revision); ZooKeeper's zxid has no source read now.

## Checks

- `python3 site/validate.py content/lessons/dist-05.json`: 0 errors, 1 warning (the info line).
- `figshot.cjs dist-05`: 0 problems.
- `./gradlew :redis:solutionTest --tests 'sfz.dist.l05.*'`: 13 passed.

## Not tested

- Which tests pass after lab steps 2 and 3 alone (the text gives no count).
- The Java and Kotlin snippets of the compare, worked example and drill were not compiled (taken from the old lesson;
  the drill matches the solution's scripts).
- Redlock and the failover race: no run (sources only).
