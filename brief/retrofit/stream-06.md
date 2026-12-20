# stream-06 Stream joins and complex event processing (format 2)

Generator: `brief/gen/stream06.py`. Record: `content/lessons/stream-06.json`. Old record (format 1): 5 sections, about
2,900 words of prose, an opening and a closing, an aside, a stepper, flashcards.

## What changed

- 5 parts, 1,585 words of prose (309, 349, 291, 319, 317), the same five subjects in the same order. Part index 1 keeps
  the subject of the video `stream-table-join` (the tier as it was, versioned table).
- Kotlin only (not a pairs lesson). The code of each try box is read from the demo files.
- Dropped (no run and no source read now): 3,000 authorizations a second and 190 billion records a year; 3,000 orders
  a second at 5 ms; "a lookup takes microseconds"; the made-up cashback rates; "versioned tables since Kafka 3.5" and
  "foreign-key join since 2.4" (the DSL docs read now give no version); Flink SQL temporal and processing-time joins;
  `MATCH_RECOGNIZE`; Esper; the Elasticsearch percolator (search on streams); 2 million customers at 50 bytes; the
  product rule formula of incremental view maintenance (kept as words: a change on either side meets the other side).
- Added from runs: the generated store names and the Kafka Streams 4.4 warning about them (deeper), the per-case
  output of each demo.
- Minutes: 60, an estimate: 1,585 words (12), try boxes (17), lab 5 steps (15), quiz 5, drill 5, video 4.8.
- Analogy: the café whiteboard (the plain table, the same picture as in stream-05 and store-12) against the notebook
  by the door with a dated line for each change (a log, here the versions of each key), and the receipt (the order, a
  payment row). The video uses a wall board and a logbook: the same idea.
- No lab code, test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 0 Window join | A later record closes the window of p-2 | Sequence | Q4: two input topics, the join and the output in turns; the order (capture first, then the record that closes the window) is the point |
| 1 Versioned table | A late order gets the tier of its own time | Sequence | Q4: the stream-table join; tier updates and the late order reach the join in a given order, and the answer depends on it |
| 2 Table-table join | One tier change updates each card of the account | Sequence | Q4: a change on the tiers side, the FK join and the view in turns; one input gives two outputs |
| 3 Co-partitioning | The same counts with librdkafka still miss 66.9% | Chart (bars) | Q1: four measured shares to compare |
| 4 CEP | Three declines, then an approval, is a match | Flow | Q5: one card changes state; Q4 no: no parties answer each other |

No isometric scene: question 6 is never the first "yes". `figshot.cjs stream-06`: 0 problems. Light and dark, wide and
phone looked at.

## Measured facts (test Mac: Apple M2 Max; kafka-streams 4.4 in TopologyTestDriver, no broker)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-stream-05/l06_*.txt`.

| Fact | Result | Command |
|---|---|---|
| Solution passes 11 tests | CoPartitioningTest 6/0, TierEnrichmentTest 5/0 | `./gradlew -q :kafka:solutionTest --tests 'sfz.stream.l06.*'` |
| Stubs: 10 of 11 fail | 11 tests completed, 10 failed | `./gradlew -q :kafka:test --tests 'sfz.stream.l06.*'` |
| WindowJoinDemo 7 lines, three generated join stores | as in the expect | `:kafka:demo -Pmain=sfz.stream.l06.demo.WindowJoinDemoKt` |
| TierJoinDemo A1, A2, B table | as in the expect | `...TierJoinDemoKt` |
| ViewJoinDemo 7 lines | as in the expect | `...ViewJoinDemoKt` |
| CoPartitionDemo 0.0%, 67.1%, 50.1%, 66.9% | as in the expect | `...CoPartitionDemoKt` |
| CepDemo: card-1 MATCH at 10:00:50, card-4 no match | 12 lines | `...CepDemoKt` |

The demos are deterministic (TopologyTestDriver, fixed input); each ran once.

Facts from sources read in this session:

| Fact | Source |
|---|---|
| Left results of a stream-stream join "are emitted after the specified grace period passed" | Kafka 4.4 Streams DSL |
| Versioned join: "the latest-by-timestamp record with timestamp less than or equal to the stream record timestamp"; older than history: inner drops, left joins null; `withGracePeriod` buffers the stream side | Kafka 4.4 Streams DSL |
| Kafka Streams verifies the partition counts, "cannot verify whether the partitioning strategy matches"; FK joins and GlobalKTable joins need no co-partitioning | Kafka 4.4 Streams DSL |
| librdkafka default partitioner `consistent_random`; `murmur2_random` is "Java Producer compatible" | librdkafka CONFIGURATION.md |
| FlinkCEP: `next()` strict contiguity, `followedBy()` relaxed, `within()`, late elements below the watermark, side output | FlinkCEP 2.3 docs |

Lines with a source and no run: the FlinkCEP facts (part 5, deeper); the GlobalKTable no-co-partitioning rule.

## Not tested

- FlinkCEP itself (no Flink in the labs); the pattern runs as a Kotlin state machine.
- A real broker with a librdkafka producer: the CRC32 placement is computed by `CoPartitionDemo`, as the lab test does.
- The start-up error of Kafka Streams on two partition counts (from the docs; the lab check `requireCoPartitioned` imitates it).

## Video stream-table-join: spoken lines that the new lesson no longer gives

- "Silver members get 2% of each purchase back, and gold members get 5%." (made-up rates, dropped).
- "At 3,000 orders a second and 5 ms a question, that's 15 questions waiting at every moment." (no run).
- "a lookup takes microseconds." (no run).
- "In Java and Kotlin, the change is the store" (the lesson is Kotlin only).
- Still correct: A1, A2, B results, the 7 days of history, the grace of 5 minutes, o-3 at 09:59 gets silver.
