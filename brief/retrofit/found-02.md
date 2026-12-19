# found-02 Latency, percentiles and the tail (format 2)

Generator: `brief/gen/found02.py`. Record: `content/lessons/found-02.json`. No stage (left out, as the task says).

## What changed

- 5 parts, 1,886 words of prose (396, 322, 365, 404, 399), the same five subjects in the same order. Each part starts
  with the action or the answer and ends with one "Next action:" line. No opening, closing, aside, stepper, flashcards.
- Part 4 (index 3) keeps the subject of the video `tail-fanout`: fan-out, the tail and hedged requests.
- New keys: `format`, `before` (found-01), `analogy`, `in_your_world`, `mistake`, one figure for each part; quiz 5 has
  `from: found-01`.
- The old `compare` (two hand-written Kotlin load loops, not lab code, never run) is out.
- Try box of part 2: the old step "change `15` to `9` and run again" is out (it needs an edit of the demo, and that run
  was not made). The new step reads the p50 of pod 9.
- The demo outputs in the text are read in the generator from the runs (the `OUT` table); a check compared each one
  with the scratch output.
- The lab task keeps its files and its 19 tests, in 5 steps and 3 hints (was 4).
- No lab code, test, demo or solution changed.
- Minutes: 65, an estimate: 1,886 words at 130 a minute (14.5), try boxes 20, lab 5 steps (15), quiz and guess 6,
  drill 5, video 5.1 (`tail-fanout`, 5 min 5 s). Total 65.6, rounded to 65.

## Analogy

A post office with one clerk: customers come in at random, most wait a little, and when the clerk is busy almost all the
time a few wait very long while the average still looks fine. Why: the course already uses the post office clerk for one
thread that serves requests one at a time (Redis). The queueing model of part 1 is exactly one worker that serves one
request at a time, so it is the same picture for the same idea, and the Redis lesson can reuse it. It breaks where a
program has hidden queues, and where a closed load tester stops coming in while the clerk is slow (customers do not).
Part 4 keeps one sentence with the tray of 100 sandwiches that goes out with the last sandwich: the picture of the
`tail-fanout` video, for fan-out only.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Work, waiting and a busy worker | The work stays 10 ms, and the mean response time goes from 20 ms to 903 ms | Chart (bars) | Q1: five measured means to compare (50% to 99% busy) |
| 2 Percentiles | The average of ten p99s says 113 ms, and the p99 of all requests is 900 ms | Chart (bars) | Q1: four numbers of the same requests (true p99, average of p99s, mean, p50) |
| 3 Coordinated omission | During the freeze, the closed tester sends nothing, and its late requests look fast | Sequence | Q1 no (the key numbers are two p99s, in the text), Q2 and Q3 no, Q4 yes: tester, server and customers in turns; the order (freeze, no sends, late sends timed late) is the bug |
| 4 Fan-out and the tail | With 100 leaves, 63% of screens wait for one slow leaf | Chart (bars) | Q1: four measured shares (1, 10, 100, 1,000 leaves) |
| 5 Targets and error budgets | Each extra nine cuts the error budget of a month by ten times | Chart (bars) | Q1: three budgets to compare (99.9%, 99.99%, 99.999%). The alert rules are a table in the text (4 rows of the same fields) |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs found-02`: 0 problems. Light and dark,
wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-found-01/run2/`. Each demo is a seeded simulation on a
simulated clock: two runs each gave the same output, so a third timing run adds nothing (no wall-clock time is reported).

| Fact in the text | Result | Command |
|---|---|---|
| Solution passes all 19 tests | 19 tests (LogHistogramTest 7, LyingLoadTestTest 5, FanOutTest 7), 0 failures | `./gradlew :sim:solutionTest --tests 'sfz.found.l02.*'` |
| Stubs fail all 19 (lab step 1) | 19 tests completed, 19 failed | `./gradlew :sim:test --tests 'sfz.found.l02.*'` |
| Means 20/50/99/196/903 ms, p99 92 to 3,880 ms, Little's law columns, 54 ms with fixed work | as in the text, two equal runs | QueueDemo |
| Average of ten p99s 113 ms, true p99 900 ms, mean 32, p50 19, pod 9 p50 20 | as in the text, two equal runs | PercentileDemo |
| Closed p99 6.23 ms quiet, 9.02 ms frozen, 1.28 s from the plan and open, max 1.40 s, p90 0.18 s | as in the text, two equal runs | LyingLoadTestDemo |
| Slow screens 1.1/9.5/63.2/100.0%; hedge p50 23, p99 30 ms, 1.0% extra; shared slowness 1000 ms | as in the text, two equal runs | FanOutDemo |
| 1,101 buckets for 1 µs to one hour | computed from `LogHistogram.kt` (gamma = 1.01/0.99) with Python | |
| Mean 107.8 of the ten values; 0.99^100 = 0.366; 1 - 0.995^20 = 9.5%; budgets 43.2 min, 4.32 min, 26 s; try box 5 (3,110,400,000; 1,555,200; 21.6 min; burn 60; 43,200; 2.8%; 14.4 min; 36 min); worked example ranks 9,900, 1,980, 11,880; drill (9.6%, 63.4%, 0.0001, 100 ms, 48) | Python on the test Mac (`run2/arith.py`) | |

No fact changed from the old lesson: the old numbers came from the same seeded demos and agree. One correction: the old
drill said "about 10%" for 10 leaves; the text now gives 9.6%.

## Facts with a source and no run (the text says "Not measured")

| Fact | Source, read in this session |
|---|---|
| Amazon states its SLAs at the p99.9; a target on the mean or median misses the customers with the most data | Dynamo paper (SOSP 2007), section 2.2 |
| wrk2 on a real server with a 1.4 s pause: corrected p99 1.27 s, uncorrected 6.04 ms; wrk2 times from the planned send; HdrHistogram can correct for a known interval | wrk2 README (raw from GitHub) |
| 63% at fan-out 100; Google service: 10 ms one leaf, 140 ms all leaves, both p99; hedge after the p95 adds about 5%; BigTable p99.9 1,800 to 74 ms with 2% more requests; tied requests | Dean and Barroso, The Tail at Scale (CACM 2013), PDF via `pdftotext` |
| SLI, SLO, SLA definitions; no consequence means an SLO; Chubby planned outage | Google SRE book, "Service Level Objectives" |
| Alert table (14.4/1 h/5 min/2%, 6/6 h/30 min/5%, 1/3 d/6 h/10%); burn rate; 144 alerts a day; burn 1,000 empties the budget in about 43 min | Google SRE Workbook, "Alerting on SLOs" |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| The bank spends 20 ms of a 120 ms round trip | Made-up example with no run |
| Little's law "holds however the times are spread" | Not run beyond the demo; cut |
| The maximum aside ("one request can be a fluke") | Cut for length; the habit "read the max next to the p99" stays |
| HdrHistogram and DDSketch details, Datadog, 185 KB, t-digest, Masson and others (VLDB 2019) | No source read in this session |
| Prometheus summaries, native histograms, the p95 220 ms against 295 ms example | No source read in this session |
| Marc Brooker on percentiles as a warning light; M/M/1 details | No source read in this session |
| A fan-out of 2,000 with 1 in 10,000 slow gives almost 1 in 5 | Sourced (Tail at Scale), cut for length |
| Train company promise; targets with a shape; separate targets for bulk work | No source, or cut for length |
| Virtual threads in the old open-loop sample (Java 21) | The sample is out |

## Spoken lines of the old video `tail-fanout` that the new text does not support

(`web/video/tail-fanout.vtt`)

1. "Let's send out ten trays and watch." / "Six of the ten were late." No run gives ten trays; the text gives 63.2% of
   many screens from FanOutDemo.
2. "Here's the odd part.", "That's called...": contractions only; the facts are right.

Each other number of the video (63 in 100, 0.37, 5 to 15 ms, 15 ms hedge, 23 ms, 99 in 100 within 30 ms, 1 in 100 got a
copy, wait as long as 95 in 100, 1 in 10,000 for a leaf, about 1 in 10 with 10 leaves) agrees with the demo or the paper.
No line names a key or a date.

## Checks

- `python3 site/validate.py content/lessons/found-02.json`: 0 errors, 1 warning (the info line of lessoncheck).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs found-02 <scratch>`: 0 problems.
- Lab: solution 19 of 19 pass; stubs 19 of 19 fail.

## Not tested

- The counts per lab step after a half-done stub (step 2 says the 7 tests of `LogHistogramTest` pass; from the test
  file, not from a run with a half-done stub).
- The page in the site build (not run, as the task says).
- No real load test, real fan-out or real SLO alert: all from simulations, arithmetic and the sources above.
