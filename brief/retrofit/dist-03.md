# dist-03 Clocks you can't trust: wall clocks, monotonic clocks and NTP (format 2)

Generator: `brief/gen/dist03.py`. Record: `content/lessons/dist-03.json`. Old record (format 1): 4 sections, an opening
and a closing, an LWW stepper, a sawtooth SVG, flashcards. No stage (the task said: no stage lines).

## What changed

- 6 parts, 1,675 words of prose (318, 312, 245, 254, 277, 269). The old section 3 (LWW) is two parts: the trace that
  drops the refund, and the loss against the skew with the fixes. The old section 4 is two parts: commit wait, and
  "a clock bound is a promise" (the measured price and the checks).
- Part 3 (index 2) keeps the subject of the video `clock-skew`: the refund that came second and the clock that threw
  it away. The old section index of the video was 2, and it stays 2.
- Analogy: the two tills that stamp receipts, the picture of the video (a receipt is already the course's picture of a
  payment row). Commit wait is the till that prints its latest time and holds the receipt.
- New: `format`, `before` (repl-08, dist-02), `analogy`, `in_your_world`, `mistake`, one figure per part.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the sawtooth SVG.
- New try box in part 5: commit wait by hand. Worked example: the error bound by hand (lab test values).
  Drill answer: `writeWithCommitWait`, read from the solution file.
- Lab: same task and files, 5 steps, 3 hints. Step 3 now says "13 pass" (measured). No lab code, test or solution changed.
- Minutes: 60, an estimate: 1,675 words at 130 a minute (13), try boxes (19), lab 5 steps (15), quiz 5, drill 5,
  video 5.2. Total 62, rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Two clocks for two jobs | A step back of 1 s makes an 18 ms trip -982 ms | Compare | Q3: the same round trip timed two ways; the drawing shows the step that only the wall clock has. Q1 no (two numbers), Q2 no |
| 2 Clocks drift | With no sync, two clocks part by 23 s a day | Chart (bars) | Q1: four skews for four sync intervals |
| 3 LWW drops the refund | The refund gets an OK and is dropped | Sequence | Q4: pod-a, store and pod-b in turns; the read before the refund and the order of the stamps are the point (the clock skew between two nodes) |
| 4 A small skew loses many writes | 20 ms of skew lost 13.8% of confirmed writes | Chart (bars) | Q1: six loss rates |
| 5 Commit wait | Commit wait: the OK comes, then the wait | Sequence | Q4: pod-b, its clock and the store; the order stamp, write, OK, wait is the rule |
| 6 A clock bound is a promise | A bound that lies waits 11 ms and loses 71 | Chart (bars) | Q1: four waits with their losses |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs dist-03`: 0 problems. Light and dark,
wide and phone, looked at. In figure 2 the bars for 16 ms and 7 ms are too short to see; the caption says so.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-dist-01/d3/`.

| Fact in the text | Command |
|---|---|
| `currentTimeMillis` step 1 ms, `nanoTime` step 41 ns; wall-clock trip -982 ms, nanoTime 18 ms; `IllegalArgumentException: Random range is empty: [0, -982).` (three runs, the same lines except `nanoTime now`) | `./gradlew -q :sim:demo -Pmain=sfz.dist.l03.demo.WallClockDemoKt` |
| Skew: never 23,328 ms, hourly 970, 64 s 16, 30 s 7; the bound sawtooth 1 to 6 ms, 7 ms at 119.999 s | `DriftDemoKt` |
| The LWW trace (stamps .002, 09:59:59.993, .014, .005); `-Pargs='5'` loses nothing; loss 0, 0, 4.2, 13.8, 42.8, 50.0, 50.0% | `LwwDemoKt`, `-Pargs='5'` |
| Commit wait: 0 lost with honest bounds; pod-b waits 3.0, 9.0, 15.0, 41.0, 501.0 ms; the lying bound: 71 lost, 11.0 ms; pod-a 3.0 ms | `CommitWaitDemoKt` |
| Same boot id in two containers; `date: cannot set date: Operation not permitted`; uptime 3673.11 to 90073.11 in a time namespace, wall clock 14:53:54 both | the four commands of the box, with `docker compose -p dist-03 -f env/labbox.yml`, then `down -v` |
| Reference answer: 16 tests, 0 failures (ClockTest 8, LastWriteWinsTest 8) | `./gradlew -q :sim:solutionTest --tests 'sfz.dist.l03.*'` |
| Stubs: 16 failed; after exercise 1: ClockTest 8 pass; after exercises 1 and 2: 13 pass | `./gradlew :sim:test ...` with the solution parts copied into the stub, then the stub restored (diff clean) |

The simulations are seeded and in virtual time. `WallClockDemo` sleeps for real; three runs gave the same 18 ms.

Facts from sources read in this session:

| Fact | Source |
|---|---|
| `nanoTime` "can only be used to measure elapsed time", arbitrary origin, one JVM; `currentTimeMillis` since 1 January 1970 UTC | JDK 25 `java.lang.System` |
| Cloudflare 1 January 2017: RTT from `time.Now()` went negative, `rand.Int63n` panics, about 0.2% of DNS queries at the peak | Cloudflare blog |
| Go 1.9 tracks monotonic time in each `Time`, so durations are safe across wall-clock changes | Go 1.9 release notes |
| ε a sawtooth of about 1 to 7 ms, 4 ms most of the time; poll 30 s; drift 200 µs/s; commit timestamp no less than `TT.now().latest`; wait until `TT.after(s)`; expected wait at least 2ε | Spanner, OSDI 2012 (`pdftotext`) |
| 285 acknowledged writes lost, rate 0.2824579, with QUORUM and a perfect lock | Kingsbury, Call me maybe: Cassandra |
| The 4.x driver generates a client timestamp by default (`AtomicTimestampGenerator`) | DataStax Java driver 4.17 docs |
| ClockBound gives earliest and latest with the true time between; bound = offset + root dispersion + root delay / 2 | aws/clock-bound README |
| Time namespaces virtualize MONOTONIC and BOOTTIME, not REALTIME | man7 time_namespaces(7) |
| CockroachDB `--max-offset` default 500ms; servers crash when observed offsets exceed it | CockroachDB docs, cockroach start |
| AWS smears leap seconds over NTP; the PTP hardware clock does not; do not mix them; CGPM 2022: leap seconds abandoned by or before 2035 | AWS EC2 docs, "Precision clock and time synchronization" |

## Changed facts against the old lesson

- Kingsbury 2013: the old text said "The timestamps, not the lock's order, decided which write survived". The post does
  not name the cause, so the new text says that ("Not measured ... the post does not name the cause").
- Leap seconds: the old text said that the CGPM "reportedly" voted in October 2026 to stop them from 20 May 2027. No
  official source was found; the AWS docs cite the CGPM 2022 resolution (by or before 2035). The new text gives 2035.
- CockroachDB: the old text gave 250 ms for new multi-region clusters and a shutdown rule at 80% of the offset with half
  of the nodes. The docs page read now gives only the 500 ms default and the crash; the rest is out.
- AWS: the old numbers (under 100 µs over NTP, under 40 µs with the PTP clock, about 1 ms before) are out: the AWS blog
  page did not load in this session, and the docs page gives no number.

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| NTP over the internet: tens of ms typical; 10 to 20 ms errors ordinary | No source read |
| chrony `makestep 1 3`; sub-microsecond with hardware stamps | No source read |
| Google VM live migration can jump the clock up to 5 s; Reddit 2012 leap-second outage | No source read |
| YugabyteDB with ClockBound and its 500 ms limit | No source read |
| `CLOCK_BOOTTIME`, `CLOCK_TAI`, the vDSO | Cut for length (not needed to act) |
| Hybrid logical clocks, leap smearing detail (Go deeper) | Not read; the lesson on logical clocks covers ordering |

## Spoken lines of the old video

Video `clock-skew` (`videos/captions/ClockSkew.vtt`). The trace numbers (two, seven before, fourteen, five; five and
seven of skew; four, fourteen percent and half) agree with the new runs. Lines the new text no longer supports:

1. "The stamps, not the lock, decided which write survived." The Jepsen post does not say so.
2. "And over the internet, clock errors of ten to twenty milliseconds are ordinary." No source read.
3. "But right means within a few milliseconds, sometimes more." No source read; not wrong in spirit.

## Checks

- `python3 site/validate.py content/lessons/dist-03.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs dist-03 <scratch>`: 0 problems.

## Not tested

- The `nanoTime` step on Linux (the text says only that it can be smaller elsewhere).
- Spanner, ClockBound, CockroachDB (sources only).
- The page in the site build.
