# dist-02 Detecting failure: timeouts, heartbeats and gray failure (format 2)

Generator: `brief/gen/dist02.py`. Record: `content/lessons/dist-02.json`. Old record (format 1): 4 sections, an opening
and a closing, a SWIM stepper, a histogram SVG, flashcards. No stage (the task said: no stage lines).

## What changed

- 6 parts, 1,865 words of prose (332, 343, 281, 342, 305, 262). The old section 2 (phi, and the pause) is two parts:
  phi accrual, and "a pause looks like a crash". The old section 4 (gray failure) is two parts: gray failure with the
  fan-out formula, and shallow against deep health checks.
- Part 1 (index 0) keeps the subject of the video `failure-detection`: how long to wait, one fixed timeout on two links.
- The analogy stays the hiker who texts "all good" (the picture of the video). No earlier lesson of the course has a
  picture for a heartbeat, so this is a daily scene for a new idea, used for no other idea.
- New: `format`, `before` (dist-01, found-02), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the histogram (its gaps were not from a run).
- Worked example: phi by hand with the values of the lab test `phi follows the bell curve past the mean`.
  Drill answer: `phi`, read from the solution file.
- Lab: same task and files, 5 steps, 3 hints. Step 2 now says "5 pass" (measured). No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,865 words at 130 a minute (14), try boxes (20), lab 5 steps (15), quiz 5, drill 5,
  video 5.4. Total 64, rounded to 65.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A timeout trades speed for false alarms | Fast on the jittery link costs 15 false alarms | Chart (bars) | Q1: three detection times with their alarms |
| 2 Phi accrual | Phi: 1.6 s on a calm link, 3.4 s on a jittery one | Chart (bars) | Q1: four detection times, phi against fixed, two links |
| 3 A pause looks like a crash | A 4 s pause: each detector under 4 s suspects it | Chart (bars) | Q1: five times of suspicion while alive |
| 4 SWIM | SWIM checks through others before it suspects | Sequence | Q4: member A, helper C and target B in turns; ping, no ack, ping-req, suspicion, refutation in that order. Q1 to Q3 no |
| 5 Gray failure | Fan-out 100: 99.8% touch the gray switch | Chart (bars) | Q1: four chances for four fan-outs |
| 6 Shallow and deep checks | The shallow check stops before the stuck pool | Compare | Q3: the same check in two versions; the drawing shows where the path stops (program, or pool). Q1 no (the numbers are 10 of 10 and 0 of 10 only), Q2 no |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs dist-02`: 0 problems. Light and dark,
wide and phone, looked at; the arrows of figure 6 were made longer after the first look.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-dist-01/d2/`. The demos run in virtual time with a
fixed seed; each value matched the old lesson, so no time range applies.

| Fact in the text | Command |
|---|---|
| Calm: 1509, 3009, 6009, phi 8 1569, phi 12 1709 ms, no alarms; jittery: 15 alarms (1540 ms) and 2219 ms, 3719, 6719, phi 3449 and 3889 ms | `./gradlew -q :sim:demo -Pmain=sfz.dist.l02.demo.DetectorDemoKt` |
| Pause: calm 1/2500, 1/1000, 0, phi 8 1/2440 and 1999 ms, phi 12 1/2300 and 2239 ms; jittery 16/4070 and others as in the box | same, `-Pargs='pause'` |
| Fan-out table (4, 16, 64 switches) and the health check table (100%, 0% from 20 s to 50 s, shallow 10 of 10, deep 0 of 10) | `./gradlew -q :sim:demo -Pmain=sfz.dist.l02.demo.GrayDemoKt` |
| Reference answer: 17 tests, 0 failures (DetectorTest 7, ScenarioTest 7, GrayFailureTest 3); this includes 1,555 to 1,565 ms to phi 8 and phi 0.30, 6.54, 9.01 | `./gradlew -q :sim:solutionTest --tests 'sfz.dist.l02.*'` |
| Stubs: 17 tests, 17 failed | `./gradlew :sim:test --tests 'sfz.dist.l02.*'` |
| After exercise 1 alone: 5 pass (DetectorTest 1, ScenarioTest 4) | the solution lines of exercise 1 patched into a copy of the stub, then the stub restored (diff clean) |

Facts from sources read in this session (marked "Not measured" or named as a source in the text):

| Fact | Source |
|---|---|
| Elasticsearch split on about 1 start in 10; 3 s discovery; 15 s fixed it | Bailis and Kingsbury |
| SRTT moves by 1/8, RTTVAR by 1/4, RTO = SRTT + 4 RTTVAR | RFC 6298, section 2 |
| Phi = -log10(Plater), phi 1 is about 10%, phi 2 about 1%; a sampling window with sum and sum of squares; normal distribution | Hayashibara et al., JAIST IS-RR-2004-010 (`pdftotext`) |
| Cassandra: phi = silence / mean × 1/ln 10; drops gaps longer than the max interval (twice the gossip interval); no node marked down after a local pause over `max_local_pause_in_ms` = 5000; users "accustomed to the default of 8" | Cassandra 5.0 `FailureDetector.java`, `CassandraRelevantProperties.java` |
| SWIM: expected first-detection time and per-member load do not vary with group size; ping-req; suspicion; incarnation numbers | Das, Gupta, Motivala (`pdftotext`) |
| memberlist LAN: ProbeInterval 1 s, ProbeTimeout 500 ms, IndirectChecks 3, AwarenessMaxMultiplier 8 | memberlist `config.go` |
| Lifeguard: false alarms from slow processing at the accuser; more than 50x fewer false positives; dynamic suspicion timeout; buddy system | HashiCorp blog |
| Gray failure behind most cloud incidents; differential observability; the driver bug and host agent case; the formula 1 − ((n−1)/n)^m | Huang et al., HotOS 2017 (`pdftotext`) |
| Load balancers fail open when all servers fail; correlated dependency check failures | AWS Builders' Library, "Implementing health checks" |

## Changed facts against the old lesson

- None of the measured values changed.
- "Phi takes the last 1,000 gaps" is now the choice of the lab; the paper gives a window of fixed size.
- Akka (threshold 8, 12 in clouds, acceptable heartbeat pause), Chandra and Toueg, and Fail-Slow at Scale (101 reports)
  are out: not read in this session.
- The HashiCorp numbers "with no slower detection" stay only as "more than 50 times fewer false alarms".

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| At 2,000 payments a second, a 10-second timeout strands 20,000 | An example with made-up numbers; the text keeps the trade-off |
| Envoy does outlier detection | No source read; the text keeps "a proxy with outlier detection" |
| TigerBeetle injects slow disks | No source read |
| Akka uses the bell curve with threshold 8 | No source read |
| The SWIM stepper with five members | Replaced by a sequence of one period |

## Spoken lines of the old video

Video `failure-detection` (`videos/captions/FailureDetection.vtt`). Each measured number in it (15 false alarms,
1.8 seconds, 30 to 830 ms, three seconds, Elasticsearch one start in ten and fifteen seconds) agrees with the new runs
and sources. Lines that the new text no longer gives:

1. "Meanwhile payments keep arriving, two thousand a second, and nobody takes them." and "By the time it acts, twenty
   thousand payments are stranded." A made-up example, not in the new text. Not wrong as arithmetic.
2. "Two machines, one job: a whole machine's worth of payments, charged twice." The text says the double charge of the
   lesson on partial failure; same idea.

No line is wrong about a measured fact.

## Checks

- `python3 site/validate.py content/lessons/dist-02.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs dist-02 <scratch>`: 0 problems.

## Not tested

- SWIM, Lifeguard and memberlist (no run; sources only).
- Lab steps 3 and 4 alone (counts after exercise 2 only).
- The page in the site build.
