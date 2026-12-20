# stream-05 Kafka Streams: tables, state and windows (format 2)

Generator: `brief/gen/stream05.py`. Record: `content/lessons/stream-05.json`. Old record (format 1): 4 sections, about
2,800 words of prose, an opening and a closing, a stepper, flashcards. A pairs lesson: each Java sample has its Kotlin twin.

## What changed

- 5 parts, 1,505 words of prose (313, 301, 288, 315, 288). Each part starts with the answer and ends with one
  "Next action:" line.
- The old section 2 (state store and changelog, plus tasks, repartition and GlobalKTable) is now two parts: index 1
  (store, changelog, restore, standby) and index 2 (tasks, keys, repartition, GlobalKTable).
- Part index 1 keeps the subject of the video `ktable-state`: where a Kafka Streams table lives.
- New try box in part 3: change one line of `BalanceDemo` to `groupBy` and find the repartition topic (run in Java
  and in Kotlin, then the file was put back).
- Dropped (no run and no source read now): the made-up sizes (2 million accounts, 3,000 payments a second, 1.8 billion
  records, five hours of replay, 1 ms a database trip, 50 GB at 100 MB/s), "a read takes microseconds", the statement that
  Kafka 4.4 warns on generated store names, KIP-1071 (`group.protocol=streams`) and KIP-1034 (dead letter queue) with
  their release versions. The record cache default (10 MiB) is not in the text any more; the text says only that the demo
  turns the cache off.
- Minutes: 60, an estimate: 1,505 words at 130 a minute (12), try boxes (19), lab 4 steps (12), quiz 5, drill 5, video
  5.8. Rounded to 60.
- Analogy: the café whiteboard by the till with the tab of each regular (the incremental view of store-12) and the
  notebook by the door (the log that rebuilds the board, store-06). The same picture for the same ideas: a table kept
  up to date from events, and a log that brings it back. The old "box of cards in the safe" is gone, because a card index
  is the triple store of model-09.

## Lab changes

- `labs/kafka/src/demo/{java,kotlin}/sfz/stream/l05/demo/RestoreDemo.*`: the bootstrap address now comes from the
  environment variable `KAFKA_BOOTSTRAP`, default `localhost:9092`. The learner runs the demo as before. Reason: parallel
  writers cannot use the default port, so the runs here used `KAFKA_BOOTSTRAP=localhost:56340`.
- No test, no stub and no solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 0 Fold by key | Four payments are four events, and two rows | Compare | Q3: the same four payments in two versions (stream, table). Q1 no: two numbers only; Q2 no: not one text and its parts |
| 1 Store and changelog | After a lost disk, the task replays its changelog | Sequence | Q4: payments, task, store and changelog talk in turns, and the order (replay before the payments) is the point |
| 2 Keys and repartition | A new grouping key adds a trip through a topic | Compare | Q3: the same topology with `groupByKey` and with `groupBy`; the path differs (a topic in between) |
| 3 Stream time | A debit of acct-3 closes the window of acct-7 | Sequence | Q4: the window closes while a late event arrives; the order of debits 6, 7, 8 decides counted or dropped |
| 4 Exactly-once | Store, output and offsets commit as one | Sequence | Q4: the task writes to changelog, output and offsets, then commits; order matters (crash before the commit) |

No isometric scene: question 6 is never the first "yes". `figshot.cjs stream-05`: 0 problems. Light and dark looked at,
wide and phone.

## Measured facts (test Mac: Apple M2 Max; Kafka 4.4.0 in Docker, project `-p stream-05`, port 56340)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-stream-05/`.

| Fact in the text | Result | Command |
|---|---|---|
| Solution passes 13 tests | BalanceTopologyTest 6/0 failures, FraudRuleTest 7/0 | `./gradlew -q :kafka:solutionTest --tests 'sfz.stream.l05.*'` |
| Stubs fail all 13 | 13 tests completed, 13 failed | `./gradlew -q :kafka:test --tests 'sfz.stream.l05.*'` |
| BalanceDemo: 4 updates, store `acct-1=75.00, acct-2=50.00` | same in Java and Kotlin | `:kafka:demo -Pmain=...BalanceDemo(Kt)` |
| groupBy edit: `balances-repartition`, two sub-topologies, `acct=125.00` | same in Java and Kotlin | edit, run, file restored |
| WindowDemo 8 lines, `dropped-records-total = 1.0`, WARN `Skipping record for expired window` | same in Java and Kotlin | `:kafka:demo -Pmain=...WindowDemo(Kt)` |
| RestoreDemo: restored 0, then 1000; `cleanup.policy=compact`; 10 files; offsets 0 to 1000 | Kotlin 3 runs (4.9, 4.9, 6.9 s), Java 1 run | `KAFKA_BOOTSTRAP=localhost:56340 ./gradlew -q :kafka:demo ...RestoreDemoKt` |
| RestoreDemo eos: restored 1000, offsets 0 to 1001 (old lesson: 0 to 1003) | 3 Kotlin runs, each 1001; changelog end offset 1001 (`kafka-get-offsets.sh`) | `... -Pargs=eos` |
| `kafka-transactions.sh list`: one transactional id per program run, states Empty and CompleteCommit | as in the expect | with `--bootstrap-server localhost:56340` |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| Tasks are created from the input partitions; a changelog per store with compaction; restore replays the changelog before processing; standby replicas | Kafka 4.4 Streams architecture page |
| commit.interval.ms 30000, 100 with exactly-once; num.standby.replicas default 0, n standbys need n+1 instances; exactly-once needs three brokers by default | Kafka 4.4 Streams configuration page |
| The active segment is never compacted | Kafka 4.4 design page, log compaction |
| groupBy always repartitions; GlobalKTable gets all partitions; tumbling windows epoch-aligned, start inclusive, end exclusive; sliding windows both ends inclusive; suppress untilWindowCloses emits the final result | Kafka 4.4 Streams DSL page |
| At-least-once restart can give duplicates and incorrect results; output, changelog and offsets in one transaction | KIP-129 |

Lines with a source and no run: the at-least-once double count (part 5, quiz 4); the text says so. The three-broker default.

## Not tested

- The double count under at-least-once (needs a hard kill between commits; `TopologyTestDriver` never crashes).
- `num.standby.replicas`, `GlobalKTable`, `suppress`, sliding windows and interactive queries across instances: from
  docs only.
- The commands with the default port 9092 and the default compose project (parallel writers); the same commands ran
  with `-p stream-05` and port 56340.

## Video ktable-state: spoken lines that the new lesson no longer gives

- "Kafka ... hands our program every card payment, 3,000 a second." and "The program keeps 2 million balances in memory" (made-up sizes, dropped).
- "A week of payments is 1.8 billion records, about five hours of reading." (no run).
- "A read or a write takes microseconds." (no run).
- "50 GB, read at 100 MB a second, is more than 8 minutes" (no run).
- The analogy: "a box of cards ... a notebook in the office safe". The lesson now uses the whiteboard and the notebook by the door.
- Still correct: 1,000 records restored, compaction skips the active segment, standby replicas.
