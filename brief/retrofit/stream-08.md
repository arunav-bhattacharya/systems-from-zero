# stream-08 Streaming in Spark: Structured Streaming and watermarks (format 2)

Generator: `brief/gen/stream08.py`. Record: `content/lessons/stream-08.json`. Old record (format 1): 5 sections, about
3,000 words of prose, minutes 40. No video.

## What changed

- 5 parts, 1,541 words of prose (302, 297, 310, 320, 312), the same five subjects in the same order.
- Minutes: 60, an estimate: prose 12, try boxes 19, lab 5 steps 15, quiz 5, drill 5.
- Analogy: the café whiteboard with one column for each 5 minutes (the state store), receipts from the café notebook a
  page at a time (micro-batch), a column wiped when receipts printed 10 minutes later come in (watermark). Replaces the
  teacher and homework piles of the old lesson (a new picture for an idea that the track already shows with the café).
- Lab hints cut from 4 to 3; steps rewritten to 5 short steps. No lab code, test or solution changed.
- Dropped (no run and no source read now): "200,000 shops x 288 windows = 57.6 million counts a day"; "1,440 snapshots a
  day, plus a small file per partition"; "the labs use Spark 4.1; 4.3 is the newest" (now: the labs use 4.1.4 from
  `labs/bigdata/build.gradle.kts`, the docs read are 4.3.0); "Iceberg records the query id" (the run shows only the
  epoch id in the snapshot summary); the made-up "99.9% within 6 minutes" of the worked example; the watch step of the
  worked example; the Flink 2.0 announcement and DDIA sources.
- Changed fact: the old text said the Iceberg sink is "idempotent" by docs; now it rests on the run (epoch 3 added rows
  once, replay skipped). The Iceberg docs read now do not state it.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 0 Micro-batch | By arrival time, the outage makes a spike of 45 | Chart (bars + mark) | Q1: six measured counts, with the event-time count as the reference mark |
| 1 Watermark | A late payment counts while its window is open | Sequence | Q4: order matters (watermark moves after a batch; closing a window with a late event), brief list |
| 2 Output modes | Only append writes the 10:00 window once | Chart (bars) | Q1: three measured counts to compare |
| 3 Exactly-once | A replayed batch doubles Parquet, not Iceberg | Sequence | Q4: offsets, write, missing commit, replay; the order is the mechanism |
| 4 Real-time mode | Real-time mode writes before it commits | Compare | Q3: one batch in two engines; the order of sink write and commit differs |

`figshot.cjs stream-08`: 0 problems. Light and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max; Gradle toolchain JDK 21; Spark 4.1.4, Iceberg 1.12.0, local mode)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-stream-05/l08_*.txt`.

| Fact | Result | Command (from `labs/`) |
|---|---|---|
| Solution passes 11 tests | AuthorizationCountsTest 5/0, WindowedCounterTest 6/0 | `./gradlew -q :bigdata:solutionTest --tests 'sfz.stream.l08.*'` |
| Stubs fail all 11 | 5 of 5 and 6 of 6 failed | `./gradlew -q :bigdata:test --tests 'sfz.stream.l08.*'` |
| EventTimeDemo: 15,15,0,0,45,15 by arrival; 15 each by event time | two runs, same | `./gradlew :bigdata:demo -Pmain=sfz.stream.l08.demo.EventTimeDemoKt` |
| WatermarkDemo: six batches as in the expect | two runs, same | `...WatermarkDemoKt` |
| OutputModesDemo: 10:00 window written 1/2/4 times; dropped 1/1/0 | two runs, same | `...OutputModesDemoKt` |
| ExactlyOnceDemo: 2/2 rows, then Iceberg 2, Parquet 4; epochs 0:+0..3:+2 | two runs, only `batchTimestampMs` differs | `...ExactlyOnceDemoKt` |

No timings in the text, so no timing runs. No Docker.

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| Micro-batch default, latencies "as low as 100 milliseconds" | Spark 4.3.0 guide, overview |
| Watermark rule, the one-direction guarantee, append/update needed for state cleanup, sinks table (file append exactly-once, Kafka and foreach at-least-once, foreachBatch depends), sliding and `session_window` | Spark 4.3.0, APIs on DataFrames and Datasets |
| Checkpointing records "the offset range of the data being processed in each trigger" | Spark 4.3.0, getting started, fault tolerance |
| Iceberg streaming writes: append and complete; trigger 1 minute or more; expire snapshots; compact | Iceberg 1.12.0 docs, Spark Structured Streaming |
| Real-time mode: since 4.1.0; long-running tasks per partition; "a few milliseconds"; trigger 5 min default, 5 s minimum, a checkpoint interval; update mode only; Kafka source; sinks Kafka, foreach, console, memory; no foreachBatch; 4.3.0 adds aggregations, dedup, JVM transformWithState; no stream-stream joins or session windows; cores = reader tasks + shuffle partitions; Kafka sink at-least-once, no exactly-once sink | Spark 4.3.0, real-time mode |

Lines with a source and no run: all of part 5, figure 5, quiz 5, the try box of part 5 (a paper calculation), the
compare table rows for Spark, the Iceberg output modes and maintenance advice.

## Not tested

- Real-time mode (labs use Spark 4.1.4 and have no Kafka); the Kafka source and sink of the worked example.
- A long-running query: the growth of state with no watermark (the mistake box) is from the docs rule, not a run.
- The `MERGE` in `foreachBatch` advice.

## Video

None for this lesson, so no spoken lines.
