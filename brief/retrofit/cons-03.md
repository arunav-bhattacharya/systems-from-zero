# cons-03 Total order broadcast and the many faces of consensus (format 2)

Generator: `brief/gen/cons03.py`. Record: `content/lessons/cons-03.json`. Old record (format 1): 5 sections, an opening
and a closing, a stepper, flashcards.

## What changed

- 5 parts, 1,868 words of prose (397, 320, 368, 386, 397). Each part starts with the answer and ends with one
  "Next action:" line. No stage.
- Two running examples, both from the lab demos: seat 12A raced by six clients (`LogDemo`), and payment `pay-77`,
  capture or void (`PaxosDemo`, the same example as the video).
- Part index 3 keeps the subject of the video `paxos` ("Two majorities always share someone").
- New keys: `format`, `before` (cons-02, txn-07, dist-07), `analogy`, `in_your_world`, `mistake`, a figure for each
  part. Removed: `opening`, `closing`, `flashcards`, the stepper (its Paxos run is now figure 4).
- Quiz question 4 is `from` txn-07 (two-phase commit blocks; consensus lets a group finish).
- The drill answer is read from the solution (`Acceptor` and `chooseValue` of `Paxos.kt`). The worked example reads
  `propose` from `LogRegister.kt`.
- No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,868 words at 130 a minute (14), try boxes (18), lab 5 steps (15), quiz 5, drill 5,
  video 5.7. Rounded to 65.
- Analogy: the café notebook copied at branches (the course picture for replication). The head clerk numbers lines (the
  sequencer); when the head clerk is gone, branch clerks must agree on line 8 (consensus). Each clerk keeps two notes,
  as the clerks of the video do. Not used: the club ballot (Byzantine faults) and the dinner plan by text (2PC).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Same commands, same order | c2 is number 1 in each log, so c2 wins everywhere | Sequence | Q4: clients, sequencer and replicas in turns; the order (c5 sent first, c2 numbered first) is the point |
| 2 Consensus in many disguises | Solve consensus once, and three problems follow | Map (flow without order) | Q5: four problems and the reductions between them; no numbers, no time order |
| 3 FLP | With a 20 ms timeout, 1 run of 1,000 decides | Chart | Q1: six measured counts (two of the eight lines left out: 60 and 120 ms with backoff, also 1,000) |
| 4 Paxos (video) | A2 is in both majorities, so P2 keeps capture | Sequence | Q4: proposers and acceptors in turns; the order (accept, crash, prepare, promise with the old value) is the proof |
| 5 What consensus costs | Each acceptor adds about 4 messages a decision | Chart | Q1: three measured means. The ZooKeeper numbers are a table in the text (a source, not a run) |

Each picture checked wide and phone, light and dark (`figshot`). Figure 2 had a label on a line; moved.

## Measured on the test Mac (Apple M2 Max, JDK 25.0.5, Gradle 9.8.2, Kotlin 2.4.10)

Each demo ran from `labs/`; the runs are seeded, and each output in the text is the output of that run.

- `LogDemoKt`: seed 3, c2 wins, order `c2 c5 c1 c3 c4 c6`; seed 7 (`-Pargs=7`), c3 wins. Both: 0 of 200 histories not
  linearizable through the log, 2 of 200 with reads that skip it.
- `PaxosDemoKt`: 500 of 500 decided in each setup; two values 0, 114, 36; rounds mean 7.8, 7.8, 7.7, max 43.
- `PaxosDemoKt -Pargs=timing`: 1, 97, 477, 1000, 1000, 1000, 1000, 1000 decided of 1,000; mean rounds 204.5 to 4.7; two
  values 0 in each line.
- `PaxosDemoKt -Pargs=cost`: 11.9 / 19.9 / 27.9 messages; 22.2 / 22.0 / 22.0 ms; phase 2 alone 6 / 10 / 14 messages,
  11.0 / 11.0 / 10.9 ms.
- `./gradlew -q :sim:solutionTest --tests 'sfz.cons.l03.*'`: LogRegisterTest 6, PaxosPropertyTest 3, PaxosTest 8,
  0 failures. With the stubs (`:sim:test`): 17 of 17 failed (the text says so in lab step 1).

## Facts from a source (read now, not run)

- Consensus: agreement, validity, termination; FLP 1985 (one crash, asynchronous: a failure-free run that never ends);
  Dwork, Lynch and Stockmeyer 1988 (eventual synchrony): Gilbert and Lynch, "Perspectives on the CAP Theorem" (2012).
- Majority overlap proof, highest-numbered value rule, leader election needs randomness or real time, noop commands:
  Lamport, "Paxos Made Simple" (2001).
- Chubby runs on Multi-Paxos, five replicas typical: Chandra et al., "Paxos Made Live" (2007).
- Consensus numbers (read/write 1, fetch-and-add 2, compare-and-swap no limit) and universality: Herlihy, TOPLAS 1991.
- ZooKeeper throughput, 3 to 13 servers (21k to 8k writes, 87k to 460k reads a second), local reads with no atomic
  broadcast, partition into ensembles, expected version on updates: Hunt et al., USENIX ATC 2010, Table 1.

## Removed claims (no run, no source read now)

- Jepsen 2025 on NATS JetStream (writes saved to disk every two minutes).
- The EPaxos history of part 5 and the leaderless variants.
- KRaft as Kafka's consensus (lesson cons-05 covers it; not sourced here).
- The old text's "rare enough to pass every test you write by hand" (opinion).

## Video `paxos`: spoken lines now wrong

None. Each count (0, 114, 36 of 500), "three survive one failure, five survive two", two round trips, and Chubby on
Multi-Paxos agree with the runs or the sources above. One line is not checked by a source read now: Lamport's first
telling as the parliament of a Greek island (the reference "The Part-Time Parliament", TOCS 1998, is cited in both
papers; its text was not read).

## Checks

- `python3 site/validate.py content/lessons/cons-03.json`: 0 errors, 1 info warning.
- `figshot cons-03`: 5 figures, 0 problems.

## Not tested

- The site build and the page (not run by writers).
- The paper try box of part 2 (`append` from compare-and-set): reasoning, not run; the text says so.
- Lab steps with a partial stub (only the full stub and the full solution ran).
- The ZooKeeper numbers (from the paper; no ZooKeeper cluster ran).
