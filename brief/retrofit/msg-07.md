# msg-07 Consumers: the poll loop, offsets and delivery guarantees (format 2)

Generator: `brief/gen/msg07.py`. Record: `content/lessons/msg-07.json`. Old record: format 1, 4 sections (2,759 words of
prose), a stepper, flashcards.

## What changed

- 5 parts, 1,554 words of prose (331, 314, 312, 291, 306).
- Part 3 (index 2) keeps the subject of the video `consumer-offsets`: commit before or after the work, what a restart repeats or loses.
- The old section 3 had two concepts (the order of commit and work; auto-commit with work on other threads): now parts 3 and 4.
  Part 4 has no try box: no demo of the lab hands work to another thread.
- The SQL block of the old section 4 (`processed_payments`, never run) is now one sentence of text, with no code.
- New: `format`, `before` (msg-01, msg-03, msg-06), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: stepper, flashcards. Pairs track: Java demos with Kotlin `alt`, java/kotlin `compare`.
- Minutes: 55, an estimate: 1,554 words (12) + try boxes (15) + lab (15) + quiz (5) + drill (4) + video (5).

## Analogy

The café notebook (the log), read by a clerk with a finger on the line (the position) and a bookmark (the committed offset);
each line carries the slip number of the coffee counter (the idempotency key). Each picture keeps the one idea it has in the
course. Breaks: a consumer of three partitions keeps three bookmarks and moves them in one commit.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Poll loop | The loop asks for records, and wakeup() ends it | Sequence | Q4: poll loop, leader and shutdown hook in turns; the order (fetch, process, wakeup, exception) matters. Q1 to Q3 no |
| 2 Position and committed offset | Poll moved the position to 46, the group saved 41 | Anatomy | Q2: one piece of data (partition 0 with five records) and its two marks. Q1 no (two numbers only) |
| 3 Commit before or after | Commit after the work, and a crash repeats pay-05 and 06 | Sequence | Q3 is also yes (two orders); the brief names "an offset commit before or after processing" as a sequence, and the point is the order of commit, crash and restart, so a sequence of the commit-after case; the commit-before result is in the caption, the text and the box |
| 4 Auto-commit | Auto-commit saves batch 1 while a worker still has it | Sequence | Q4: poll thread, worker and Kafka in turns; the commit comes before the worker ends |
| 5 Idempotency keys | With no key check, two repeats make 120.00, not 100.00 | Compare | Q3: the same consumer 2 in two versions; the drawing shows the two repeats and the balance |

No isometric scene: Q6 is never the first yes. `figshot.cjs msg-07`: 0 problems (one OFFCENTRE in the first draft of figure 5,
fixed). Light and dark looked at, wide and phone.

## Measured facts

Test Mac: Apple M2 Max, Docker engine 29.5.3, `apache/kafka:4.4.0`, kafka-clients 4.4.0. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-05/run07/`. Broker `docker compose -p msg-07 ...` with no host port,
demos in the broker's network namespace with the classes and classpath of `./gradlew :kafka:demo` (see msg-05.md).

| Fact | Result | Command |
|---|---|---|
| Solution tests | 9 tests, 0 failures (PaymentConsumerTest 8, CrashOnBrokerTest 1) | `./gradlew -q :kafka:solutionTest --tests 'sfz.msg.l07.*'` |
| Stubs | 9 of 9 fail | `./gradlew -q :kafka:test --tests 'sfz.msg.l07.*'` |
| CrashOnBrokerTest checks 8 repeats skipped and lag 0 | the assertion `duplicatesSkipped() == 8` passed | test source + run |
| PollLoopDemo run 1: 3 polls of 10, positions 10/0/0, 12/8/0, 12/9/9, then 7 empty polls; run 2 starts 22/9/9, ends 24/18/18 | as in the text | PollLoopDemoKt |
| describe: CURRENT-OFFSET 24, 18, 18, LAG 0, "has no active members"; reset to 0; next run 90 records in 9 polls, ends 36/27/27 | as in the text (the old KIP-848 notice did not print) | kafka-consumer-groups.sh, PollLoopDemoKt |
| CrashDemo after: committed 41, crash at pay-07, consumer 2 at 41, pay-05/06 skipped, 10 of 10, 100.00 | as in the text; Java twin also 100.00 | CrashDemoKt, CrashDemo |
| CrashDemo before: committed 56 (pay-10), 7 of 10, 70.00 | as in the text | CrashDemoKt before |
| CrashDemo after nodedupe: pay-05/06 applied again, 120.00 | as in the text | CrashDemoKt after nodedupe |
| Defaults: max.poll.records 500, fetch.min.bytes 1, fetch.max.wait.ms 500, enable.auto.commit true, auto.commit.interval.ms 5000, auto.offset.reset latest | `ConsumerConfig.configDef().defaultValues()` | Defaults.java |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| The consumer is not thread-safe; `wakeup()` is the exception and makes the blocked call throw WakeupException | Kafka 4.4 javadoc of KafkaConsumer |
| The committed offset is the offset of the next message that the application will read | same |
| Auto-commit is at-least-once only if all data of each poll is consumed before the next call or close; else records go missing | same |
| Store the offset with the result in one database transaction for exactly-once | same |
| Meaning of enable.auto.commit, max.poll.records, fetch.min.bytes, fetch.max.wait.ms | doc strings in kafka-clients 4.4.0 |

## Lines with a source and no run

- Auto-commit loses records when the work leaves the polling thread (part 4, figure 4, quiz 2): no demo.
- RabbitMQ automatic acknowledgement is at-most-once (part 3): from the lesson on queues, not run here.
- Exactly-once by storing offsets in the database (part 3, Go deeper).

## Removed claims

| Claim | Reason |
|---|---|
| 3,000 payments a second, 120 ms a bank answer, 8 a second | invented numbers, no run |
| RabbitMQ docs call automatic acknowledgement "unsafe" | no source read now |
| "The client is already fetching the next batch while your code works" | no source read now |
| The SQL of `processed_payments` | never run; one sentence keeps the idea |
| The KIP-848 notice of `kafka-consumer-groups.sh` | it did not print on the test Mac |
| Offsets 24, 29, 44, 49 of the old expected outputs | new runs: 41, 56, 61 |

## Lab

No change to tests, solutions, exercises or demos.

## Spoken lines of the old video `consumer-offsets` (section 2)

1. "Consumer 1 polls and gets offsets 0 to 4 ... Then it commits 5" and the later offsets 5 to 10: the demo of the lesson
   now shows offsets 41 to 46. The logic is the same; the numbers are not the ones of the text.
2. "At 11:02 the ledger crashes ... By Monday" and the Saturday story: invented story, not a fact of the text.
3. "No order of two writes to two systems makes them one step." The lesson now also gives the javadoc way (offset and result
   in one database transaction). Not wrong for two systems; the lesson says more.
4. The podcast question at the end uses another picture. The book and bookmark of the video match the lesson.
No line gives a wrong number for the default settings (five seconds, at-least-once condition).

## Checks

- `python3 site/validate.py content/lessons/msg-07.json`: 0 errors, 1 warning (info).
- `figshot.cjs msg-07`: 0 problems.

## Not tested

- Auto-commit with worker threads (no demo).
- The demos through Gradle on macOS against `localhost:9092`.
- The page in the site build.
