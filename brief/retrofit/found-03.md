# found-03 Faults, failures and the people who run systems (format 2)

Generator: `brief/gen/found03.py`. Record: `content/lessons/found-03.json`. Old record (format 1): 5 sections of 480 to
670 words, an opening and a closing, a 7-frame text stepper, an aside, flashcards.

## What changed

- 6 parts, 1,994 words of prose (316, 346, 369, 331, 312, 320). Each part starts with the answer and ends with one
  "Next action:" line. No contractions, no modals, no dashes.
- The old section "Retry storms" had two concepts (the storm, and the fixes). It is now two parts: part 4 (index 3, the
  storm) and part 5 (index 4, the fixes). Part 4 keeps index 3 and the subject of the video `retry-storm`.
- Running example: the payments company of the course (the nightly payout job with `m-bikes`, the payment server with
  800 requests a second against a capacity of 1,000).
- New keys: `format`, `before` (found-01, found-02), `analogy`, `in_your_world`, `mistake`, one figure for each part,
  `compare` as a table of the five retry rules. Removed: `opening`, `closing`, `flashcards`, the stepper, the aside.
- The try box of part 4 runs only the plain retry rule (`-Pargs=retry`); part 5 runs `budget` and `shed`.
- No lab code, test, demo or solution changed. The lab task is the same task in 5 steps and 3 hints.
- Minutes: 65, an estimate: 1,994 words at 130 a minute (15), try boxes (23), lab 5 steps (15), quiz 5, drill 4,
  video 5.0. Total 67, rounded to 65.

## Analogy

The coffee counter: the barista works through order slips on a rail; a customer who waits 3 minutes orders again; the
barista is the server, the rail its queue, 3 minutes the timeout, the new order a retry, binning old slips is dropping
expired work. Why: it is the picture of the video `retry-storm`, a daily scene, and its things do what the system does
(a rail of order tickets is the queue in the object table of LESSON2). Kept apart from the post office clerk (Redis,
one thread): the barista stands for a server under overload with its queue. For later lessons: barista + order rail =
a server and its request queue; a reorder = a retry.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Faults and failures | The same dead disk is a failure with one copy and a fault with two | Compare | Q3: one design in two versions (no copy, a copy); the drawing shows where the payment goes. Q1, Q2 no |
| 2 Hardware | A week of repair makes a fleet of pairs about 7 times as likely to lose data | Chart (bars) | Q1: four measured chances to compare (0.51%, 3.53%, 17.34%, 73.65%) |
| 3 Software faults | A disk fault stops one copy, and a bad settings file stops every copy | Compare | Q3: the same three servers in two versions; the arrows of one file reach each server. Q1, Q2 no |
| 4 Retry storm | Each answer reaches a client that already gave up | Sequence | Q4: client and server in turns; the order (timeout, retry, late answer) is the mechanism. Q1 no: the text explains a mechanism, its numbers are on the drawing |
| 5 The fixes | Only dropping expired work brings goodput back the moment the trigger ends | Chart (bars) | Q1: five recovery seconds to compare |
| 6 Changes and people | One wrong input started a restart that nobody had run for years | Flow | Q5: one event goes through four stages (input, removal, restart, recovery). Q4 no: one actor |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs found-03`: 0 problems; light and dark,
wide and phone looked at. Fig 5 first had a dashed "trigger ends" mark that crossed the phone labels; removed, the lead
gives t = 15 s.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-found-03/runs/`. The demos count and do not time, so
no timing is in the text; each was run once (output is the same on each run).

| Fact | Result | Command |
|---|---|---|
| Stubs: 14 tests, 10 fail with `NotImplementedError` | 14 completed, 10 failed | `./gradlew :sim:test --tests 'sfz.found.l03.*'` |
| Solutions pass | 14 passed, BUILD SUCCESSFUL | `./gradlew :sim:solutionTest --tests 'sfz.found.l03.*'` |
| 15.2%, 136 a year, 1.37e-02, 1.03e-06, 5.78e-11, 0.51%, 3.53%, check 400 vs 385 | as in the text | `DiskOddsDemoKt` |
| AFR 0.08: 3.81e-05, 17.34%, 73.65% | as in the text | same, `AFR = 0.08` set for one run, then restored |
| Error handlers: OK 4 of 5, OK (1 warnings) 4 of 5, OK 5 of 5, FAILED 4 of 5 | as in the text | `ErrorHandlerDemoKt` |
| Storm rows, 111,557 queued, recovered never / t=24 / never / t=34 / t=15, 3,207 and 3,228 attempts (backoff), 2,377 queued at t=14 (budget) | as in the text | `RetryStormDemoKt`, all and `-Pargs=retry|budget|shed|backoff` |
| Worked example numbers (1.563e-6, 1.17e-10, 0.0051, 7.19e-6, 5.78e-11, about 1 in 18,000) | Python, same formula | `python3 -c ...` |

## Facts from sources read now (no run)

- Backblaze 2025: AFR 1.36%, 344,196 drives. Q2 2026: AFR 1.73%; 10 TB Seagate at 9.33%, about 8.5 years; 1,498
  failures in the quarter (deeper).
- DRAM Errors in the Wild (2009): about a third of machines with a memory error a year; 1.3% uncorrectable a year.
- Cores that don't count (HotOS 2021): a few mercurial cores per several thousand machines.
- Google Cloud 12 June 2025, AWS 19-20 October 2025 (DynamoDB errors 11:48 PM to 2:40 AM PDT; EC2 full 1:50 PM),
  Cloudflare 18 November 2025 (file doubled, limit, every five minutes, not an attack): their incident reports.
- Yuan et al. OSDI 2014: 198 failures, 5 systems with Redis, 92%, 35% trivial, 58%.
- Gray failure (HotOS 2017): differential observability; the VM network driver bug with heartbeats via a host agent.
- Bronson et al. HotOS 2021: definition, goodput. Huang et al. OSDI 2022: 22 failures, 11 organizations, at least 4 of
  15 major AWS outages, retries sustain more than 50%.
- AWS S3 summary 2017: playbook, wrong input, index and placement, not restarted for many years, 9:37 AM to 1:54 PM PST,
  the two tool fixes.
- Google SRE book: roughly 70% of outages from changes; the three practices.
- Principles of Chaos; Chaos Monkey terminates instances in production.

## Changed or dropped facts

- "Meta, Google and Alibaba report about 1 in 1,000 processors with silent corruption": not in the Meta paper (it
  gives no such rate); Google gives "a few per several thousand machines". The text uses the Google wording.
- Dropped, with no run and no source read now: Oppenheimer et al. 2003 (operator error
  leads, hardware 10 to 25%; the PDF had no text layer), the UK Post Office Horizon case, the 2012 leap second, the HPE
  SSD 32,768-hour bug, the Aurora 6-copy design, gRPC `retryThrottling`, Bainbridge 1983, the gray-failure
  "more switches" case, the DDIA attribution of the three fault kinds.
- Google incident duration: not given in the text (the report gives 3 hours in the mini report and 10:51 to 18:18 in
  the status header).

## The video `retry-storm` (section 3)

Each spoken number agrees with the new runs (800, 1,000, 400, 200 ms, 4 attempts, 80 in a fifth of a second, 3,200,
111,557, recovered at 24 s and 34 s, 880, 15 s). No spoken line is wrong. The video says "a minute in" for t = 59 s.

## Not tested

- The page build and the page pictures (no build run). No stage written.
- A Gradle build of a learner on another JDK.
