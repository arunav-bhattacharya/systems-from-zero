# cons-02 Linearizability: one copy, one timeline (format 2)

Generator: `brief/gen/cons02.py`. Record: `content/lessons/cons-02.json`. Old record (format 1): 5 sections of 490 to
580 words, an opening and a closing, a stepper, flashcards.

## What changed

- 5 parts, 1,846 words of prose (382, 346, 359, 389, 370). Each part starts with the answer and ends with one
  "Next action:" line. No stage.
- One running example: the payment status (1, 2) and the four services of `CheckerDemo`.
- Part index 0 keeps the subject of the video `linearizability`: what linearizable demands.
- New keys: `format`, `before` (cons-01, repl-07, dist-05), `analogy`, `in_your_world`, `mistake`, a figure for each
  part. Removed: `opening`, `closing`, `flashcards`, the stepper (its history is now the table of part 1 and figure 1).
- Part 3 (jobs) has no try box (one part can skip it).
- The drill answer is now read from the solution (`checkKey` of `Checker.kt`); the old drill was hand-typed code.
- No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,846 words at 130 a minute (14), try boxes (13), lab 4 steps (12), quiz 5, drill 5,
  video 5.1. Rounded to 55.
- Analogy: the café notebook copied at branches (the course picture for replication), with a text from a friend as the
  second channel. The old video uses a station departure board; the lesson does not.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 One copy, one instant | Fraud saw 2 at 30 ms, so email at 40 must see 2 | Anatomy | Q2: one piece of data (the history) and its parts (four bars on one axis). Q1 no (no numbers to compare), Q3 no, Q4 no (no messages between the parties) |
| 2 Checking | Each extra client makes the search 2 to 4 times longer | Chart | Q1: six measured step counts |
| 3 Jobs that need it | The message arrives before the change reaches the follower | Sequence | Q4: checkout, leader, follower and payout service in turns; the order (message before change) is the point |
| 4 Which replication gives it | Follower reads fail 424 histories of 1,000 | Chart | Q1: four measured counts. The quorum race (a sequence) comes later in the order, and the text gives it in words |
| 5 What it costs | Both writes wait in buffers, so both reads see 0 | Sequence | Q4: two cores and memory in turns; the order (both reads before both writes land) is the point. The etcd numbers are a table in the text (a source, two pairs) |

No isometric scene: Q6 is never the first "yes". `figshot.cjs cons-02`: 0 problems. Light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, JDK 25.0.5, Gradle 9.8.2; raw output in w-cons-01/run2)

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes 18 tests | 18 tests, 0 failures (10 + 2 + 6) | `./gradlew -q :sim:solutionTest --tests 'sfz.cons.l02.*'` |
| Stubs fail 18 tests | 18 tests completed, 18 failed | `./gradlew -q :sim:test --tests 'sfz.cons.l02.*'` |
| `CheckerDemo`: no after 7 steps, yes after 6, the prefix | As in the text | box 1 |
| `CheckerDemo -Pargs=cost`: 31 to 17,117 steps; 25,454 and > 5,000,000 without the cache | As in the text (fixed seeds) | box 2 |
| `QuorumDemo`: 0, 424, 20, 0 of 1,000; 21.0, 21.2, 15.3, 30.7 ms; seed 5 lines | As in the text (seeded) | box 4 |
| `StoreBufferDemo`: plain 1,029,110, 725,153, 1,875,577 of 5,000,000; volatile 0, 0, 0 | Three runs | box 5 |

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| Definition, 1990, locality, sequential consistency is not local | Herlihy and Wing, TOPLAS 12(3) 1990, `pdftotext` of the PDF |
| Wing and Gong search; Lowe's cache of (placed set, state) | Lowe, "Testing for linearizability" (search result summary and a secondary source; the full algorithm section was not read) |
| Checking linearizability is NP-complete (1997) | Gibbons and Korach, SIAM J. Computing 26(4), abstract |
| Porcupine: split by key, 1,000 to 10,000 times faster than Knossos on Jepsen data, used by etcd robustness tests | Porcupine README |
| ABD write-back read, 1995 | Attiya, Bar-Noy, Dolev (TM-423 and lecture notes, from a search; the paper was not opened) |
| etcd read benchmark: 1,353 / 2,909 and 141,578 / 185,758 reads a second, 0.7 / 0.3 and 5.5 / 2.2 ms, etcd 3.2.0, 3 GCE machines | etcd v3.5 docs, op-guide/performance |
| Volatile actions in one total order consistent with program order (17.4.4); race-free programs appear sequentially consistent (17.4.5) | JLS SE 25, chapter 17 |

One explanation has no source read now: the two causes of "both read 0" (a store buffer, or the JIT moves the read).
The text and the figure caption say it is a model of one cause; the count itself is measured.

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| Attiya and Welch (1994): a linearizable operation waits at least the delay uncertainty | No source read |
| Knossos runs two searches; struggles past a few hundred operations | No source read |
| Lincheck 3.7, `@Operation`, model-checking mode | No source read |
| Cassandra waits for the write-back on a `QUORUM` read, orders by client timestamps; LWT runs Paxos; Riak does not wait | No source read |
| HotSpot on x86: a locked instruction after each volatile write | Not on this machine (ARM) and no source read |
| A CPU wait is tens of nanoseconds; across an ocean about 70 ms | No run, no source |
| Message arrives in 5 ms, follower 40 ms behind | Made-up numbers; the example has no times now |
| Failover loses confirmed writes (old section 4) | Kept out: it is the subject of repl-01 |

## Spoken lines of the old video (`linearizability`, section 0)

No line is wrong against the new text. The video uses a station departure board as its picture; the lesson uses the
café notebook at branches. The numbers of the video (60 ms write, the bars 5 to 15, 20 to 30, 40 to 50) are the history
of `CheckerDemo`, as in the text.

## Checks

- `python3 site/validate.py content/lessons/cons-02.json`: 0 errors, 1 warning (the info line).
- `figshot.cjs cons-02`: 0 problems.

## Not tested

- The page in the site build. The etcd benchmark (source only; no etcd file in `labs/env`).
- Which tests pass after lab step 3 alone.
