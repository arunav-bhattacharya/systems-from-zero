# found-04 Describing load: the home timeline (format 2)

Generator: `brief/gen/found04.py`. Record: `content/lessons/found-04.json`. Old record (format 1): 4 sections of 516 to
702 words, an opening and a closing, a stepper with SVG frames, an aside (payments), flashcards.

## What changed

- 5 parts, 1,601 words of prose (317, 311, 334, 319, 320). Each part starts with the answer and ends with one
  "Next action:" line.
- The old last section had two concepts (the celebrity with the hybrid, and the heavy follower). It is now part 4
  (index 3) and part 5 (index 4). Part 3 (index 2) keeps the subject of the video `home-timeline`: fan-out on write.
- Headings: "when it's read" is now "when it is read" (no contraction); the old last heading is split in two.
- The old aside (a hot shop balance in payments) is now `in_your_world` and the last quiz question.
- New keys: `format`, `before` (found-01, found-02), `analogy`, `in_your_world`, `mistake`, one figure per part,
  `compare` as a table. Removed: `opening`, `closing`, `flashcards`, the stepper, the aside.
- The try boxes show the lab code as excerpts read from the lab files (`FanOutOnRead`, the `FanOutOnWrite` contract,
  `celebrityThreshold`, `lossFactor`), and the demo output of each run.
- No lab code, test, demo or solution changed. The lab task is the same in 5 steps and 3 hints.
- Minutes: 60, an estimate: 1,601 words at 130 a minute (12), try boxes (17), lab (15), quiz 5, drill 4, video 4.4.
  Total 58, rounded to 60.

## Analogy

The mail room of a large office, the picture of the old video: one pile per sender = fan-out on read (the list of the
author); one pigeonhole per person = fan-out on write (the ready-made timeline, a materialized view); a table by the
door = the hybrid merge of celebrity posts at read time; the clerks who take letters from one queue in order = the
fan-out workers. It breaks at lossy fan-out. Why: a daily scene, its things do what the system does, and it keeps the
video valid. The clerks agree with the course picture "a post office clerk = one worker that serves a queue one item
at a time" (Redis): a big job holds up the queue in both. For later lessons: pigeonhole = a precomputed per-user view.
The names Ana, Ben, Eli and Cleo are the names of the video; "Ben" is also a cashier in JVM Workbench (another course).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Load parameters | The mean account has 50.8 followers, and the largest has 67,725 | Chart (bars, log scale) | Q1: five measured numbers of one spread to compare |
| 2 Fan-out on read | A read costs one lookup for each account that the reader follows | Sequence | Q4: Cleo, the app and the posts table in turns; the read waits for each lookup. Q1 to Q3 no |
| 3 Fan-out on write | Fan-out on write moves the work from each read to each post | Compare | Q3: one post and one read in two designs; the arrows show where the work goes |
| 4 Celebrity, hybrid | The hybrid above 25,000 followers meets the deadline of 5 seconds, and fan-out on write misses it | Chart (bars) | Q1: four measured delivery times |
| 5 Heavy follower | A user who follows 4,000 accounts gets half of the timeline writes | Chart (bars) | Q1: five values of the rule to compare |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs found-04`: 0 problems; light and dark,
wide and phone looked at. Fig 3 first had two arrows that ended on one point; moved apart.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-found-03/runs4/`. The demo counts and does not time
(fixed seed 42), so the text has no timing.

| Fact | Result | Command |
|---|---|---|
| Stubs: 9 tests, 9 fail with `NotImplementedError` | 9 completed, 9 failed | `./gradlew :sim:test --tests 'sfz.found.l04.*'` |
| Solutions pass | 9 passed, BUILD SUCCESSFUL | `./gradlew :sim:solutionTest --tests 'sfz.found.l04.*'` |
| 100,000 users, 5,079,000 edges, mean 50.8, p50 21, p99 457, p99.9 2,733, max 67,725, follows max 4,000 | as in the text | `TimelineCostDemoKt` |
| rows: on read 1.0/50.8/4,000/3,048/0.0 s; on write 50.8/67,725/111/13.5 s; hybrid > 25,000 48.3/23,691/3.1/6/235/4.7 s, 5 accounts | as in the text | same |
| hybrid > 2,000: 41.0, 1,978, 10.4, 157, 663, 0.4 s, 157 accounts | as in the text | `-Pargs='2000 60'` |
| 0.5 reads: 26, 51, 50 | as in the text | `-Pargs='25000 0.5'` |
| hybrid > 1,000,000: 50.4 writes, 110, 0 accounts | as in the text | `-Pargs='1000000 60'` |

Arithmetic in the text (shown there): 2,000 x 2 KB, 2,000 x 50 MB, 500,000,000 / 86,400, 2,000,000 x 200,
5,800 x 200, 400 M / 1.16 M = 345, 0.99^200 = 0.13, 31 M / 1 M x 3.5 s = 108 s, 67,725 / 5,000, 5,000 x 5,
100 M / 1.2 M, 2,000 / follows.

## Facts from sources read now (no run)

- High Scalability (2013, a summary of the 2012 talk of Raffi Krikorian): 5K/s average, 7K/s daily peak, >12K/s
  during large events; 300K QPS for timelines; Redis home timeline of at most 800 entries; each tweet on 3 machines;
  goal 5 seconds; 3.5 s at p50 to deliver to 1 million; 31 million followers; up to 5 minutes at p99; merge the
  largest accounts at read time; search (Earlybird) computed on the read path, a tweet on one machine.
- Jaz, Bluesky (February 2025): about 32 million users; ScyllaDB; about 600 µs per timeline write, up to 15 ms at p99;
  `min(reasonable_limit/num_follows, 1)` with 2,000 as the example limit; 5 to 10 minutes before, under 10 seconds
  after; p99 of a full fan-out reduced by over 96%; an estimate of 1.2 s for 1,000 timelines; the Redis sorted set
  loaded every 30 seconds.

## Changed or dropped facts

- "12,000 posts a second during big events, 5,000 average": the source says 5K/s average, 7K/s daily peak, and more
  than 12K/s in large events. The text now gives the three numbers.
- Dropped, with no source read now (the pages answered 403 or were paywalled): the record of 143,199 posts in one
  second (August 2013, Castle in the Sky); the X "For You" timeline (about 1,500 candidates, Home Mixer, 2023); the
  attribution of the round-number model to Designing Data-Intensive Applications. The model stays as "a model with
  round numbers", with its arithmetic.
- "Bluesky timelines were split into hundreds of shards" and "copying to 2,000,000 followers takes about 20 minutes"
  (old deeper): dropped (the first not checked, the second an old derivation).

## The video `home-timeline` (section 2)

The spoken numbers of the 2012 design agree with the source (300,000 reads, about 5,000 posts, 5 seconds, 3.5 seconds
to a million, 31 million, up to 5 minutes, 108 seconds). Lines that the new lesson no longer supports with a source:

- "If 150,000 posts land in one second, the letters wait in a queue ... catch up over the next few minutes." (no
  source; the new text has no burst number).
- "With 2 million refreshes a second ... 400 million lookups a second" and "5,800 posts a second ... 1.16 million
  writes": the lesson keeps them as a model with round numbers, not as a fact of a real app.
- "Twitter ran this design in 2012" is supported; "about 5,000 new posts" is the daily average of the source.

## Not tested

- The page build and the page pictures (no build run). No stage written.
