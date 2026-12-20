# stream-07 Fault tolerance in stream processing: checkpoints and exactly-once (format 2)

Generator: `brief/gen/stream07.py`. Record: `content/lessons/stream-07.json`. Old record (format 1): 5 sections, about
2,700 words of prose, an opening and a closing, an aside, a stepper, flashcards.

## What changed

- 5 parts, 1,563 words of prose (316, 333, 311, 316, 287), the same five subjects in the same order. Part index 1 keeps
  the subject of the video `barrier-snapshots`.
- Part 5 has no figure: three engines with the same three properties are a table, now the `compare` block of the lesson.
- Dropped (no run and no source read now): the Segment numbers (0.6% repeats, 60 billion ids, 1.5 TB); the Confluent
  2017 throughput numbers (3%, 15 to 30%); "a ms of save at 10,000 payments a second" (old aside); "Flink 2.0, March
  2025" release date; the 50 GB at 100 MB/s restore (now an example calculation in the try box, marked as such); the
  outbox reference to lesson 2. Kept with a source: the Flink 2.0 numbers (94%, 49 times, 50%) from the paper read now.
- Analogy: a clerk counts from two café notebooks (two logs, each with a bookmark: the offset) onto the whiteboard (the
  state); a photo of the board with both bookmarks is the checkpoint (photo = snapshot, as in cache-09). The coloured
  slip is the barrier. The old shoebox picture of the video is the same idea with other objects.
- Minutes: 60, an estimate: 1,563 words (12), try boxes (17), lab 5 steps (15), quiz 5, drill 5, video 5.2.
- No lab code, test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 0 Restart | The same crash writes 51 rows twice, or none | Compare | Q3: one crash in two versions (record at a time, micro-batch); the path differs (rows in the table, rows in memory). Q1 no: two numbers |
| 1 Barriers | The counter waits for both barriers, then saves | Sequence | Q4: two sources, the counter and the sink in turns; the order (barrier A, block, barrier B, save) is the mechanism |
| 2 Alignment | An unaligned checkpoint saves the waiting records | Compare | Q3: one checkpoint in two versions; what is blocked and what goes into the snapshot differs. Q1 no: the measured numbers are two rows, in the text |
| 3 Sink | Only alignment and a transactional sink gave 0 | Chart (bars) | Q1: four measured duplicate counts to compare |
| 4 Where state lives | none | Table | Three engines with the same properties: the `compare` table. Q6 (place) could fit, but the claim is a comparison of three rows |

`figshot.cjs stream-07`: 0 problems. Light and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max; plain-Kotlin model of the lab, pretend clock)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-stream-05/l07_*.txt`.

| Fact | Result | Command |
|---|---|---|
| Solution passes 9 tests | CheckpointingTest 9/0 | `./gradlew -q :sim:solutionTest --tests 'sfz.stream.l07.*'` |
| Stubs fail all 9 | 9 tests completed, 9 failed | `./gradlew -q :sim:test --tests 'sfz.stream.l07.*'` |
| MicroBatchDemo: 1,051 rows, 51 duplicates; 1,000 rows; 50.5 ms | as in the expect | `:sim:demo -Pmain=sfz.stream.l07.demo.MicroBatchDemoKt` |
| SnapshotDemo: checkpoints 1, 2, 4 to 7; restart from 2; 100 updates, 0 duplicates | two runs, same output | `...SnapshotDemoKt` |
| AlignmentDemo: 195/0, 178/152, 23 of 30, 68.5 ms | two runs, same output | `...AlignmentDemoKt` |
| SinkDemo: 318, 0, 460, 75 duplicates; 135 and 150 emails of 90 | two runs, same output | `...SinkDemoKt` |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| Spark micro-batch default, latencies "as low as 100 milliseconds" | Spark 4.3.0 Structured Streaming guide |
| Inspired by Chandy-Lamport; barriers never overtake records; alignment with several inputs; skipping alignment keeps processing all inputs; unaligned checkpoints make in-flight data part of the state and add I/O pressure; alignment can take hours on some paths; checkpointing disabled by default | Flink 2.3 docs, stateful stream processing |
| Flink 2.0: remote DFS as primary state storage, local disks as cache; up to 94% shorter checkpoints, up to 49x faster recovery, up to 50% cost, against Flink 1.20 | Mei and others, PVLDB 18 (2025), abstract (pdftotext) |
| Kafka Streams puts output, state changes and offsets in one transaction | KIP-129 |

Lines with a source and no run: unaligned checkpoints (part 3, figure 3, quiz 3), the Flink 1.x and 2.0 restore model
(part 5, compare table, quiz 5), the default "checkpointing disabled".

## Not tested

- Flink itself (no Flink in the labs). The lab model has aligned and at-least-once modes, not unaligned checkpoints.
- The restore times of real engines; the try box of part 5 is a paper calculation with example numbers.

## Video barrier-snapshots: spoken lines that the new lesson no longer gives

- The shoebox and desk picture ("counting receipts from two shoeboxes", "a coloured card into each shoebox"): the lesson
  now uses two café notebooks, a whiteboard and a photo. The idea is the same.
- "each source writes down its offset, 7 and 7 ... The counter has counted exactly 14 records": the video uses its own
  numbers (7 and 7, 14, 17, 3). The demo of the lesson gives checkpoint 1 at `[4, 5]`, 9 records. Not wrong, but not in the lesson.
- Still correct: barriers never overtake records, alignment, the transactional sink commits on completion, the email
  cannot be called back, offsets 9 and 7 give 16.
