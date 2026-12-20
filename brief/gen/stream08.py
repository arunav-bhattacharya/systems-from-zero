"""Lesson stream-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/stream08.py

The running example: a fraud rule that counts the card payments (authorizations) of each merchant in 5-minute windows of
event time, in Spark Structured Streaming (labs/bigdata, Spark 4.1.4, Iceberg 1.12.0, local mode, no Kafka).
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, JDK 21) or from a source that
the text names. The runs are listed in brief/retrofit/stream-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
BD = "labs/bigdata/src"
GUIDE = "https://spark.apache.org/docs/latest/streaming/index.html"
START = "https://spark.apache.org/docs/latest/streaming/getting-started.html"
APIS = "https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html"
RTM = "https://spark.apache.org/docs/latest/streaming/real-time-mode.html"
ICE = "https://iceberg.apache.org/docs/latest/spark-structured-streaming/"


def demo(name):
    p = f"{BD}/demo/kotlin/sfz/stream/l08/demo/{name}.kt"
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(p), "file": p,
            "run": f"./gradlew :bigdata:demo -Pmain=sfz.stream.l08.demo.{name}Kt"}


# ------------------------------------------------------------------ part 1
S0 = """Spark Structured Streaming runs your query as small batch jobs, one for each slice of new input. You write the count as a batch `groupBy`, and Spark keeps the running totals between batches.

The lessons "Time in streams: event time, windows and watermarks" and "Fault tolerance in stream processing: checkpoints and exactly-once" gave the ideas. This lesson runs them in Spark 4.1.4, the version of the labs, in local mode on one Mac.

The query reads like a batch query on a DataFrame, a table of rows with named columns:

```kotlin
events.groupBy(window(col("event_time"), "5 minutes"), col("merchant_id")).count()
```

Spark reads the stream as a table that grows. At each trigger, it asks the source for the rows since the last batch: with Kafka, the new offsets. It runs the plan on those rows only, and adds the result to its state store: one running count for each window and merchant. The Spark guide calls this the micro-batch engine, with end-to-end latencies "as low as 100 milliseconds".

The column in the `window` matters. `EventTimeDemo` makes 30 minutes of payments for merchant 7, one each 20 seconds. The counting program is down from 10:10 to 10:20, and then reads the backlog in about a minute. On the test Mac:

- By `arrival_time`, the windows 10:10 and 10:15 have 0 payments, and 10:20 has 45. The rule "more than 30 in 5 minutes" fires.
- By `event_time`, each window has 15 payments, and the rule does not fire.

Other window shapes use the same functions. `window(col, "10 minutes", "5 minutes")` gives sliding windows, and `session_window(col, "5 minutes")` gives one window for each burst of activity.

One question is still open: when is a window finished? Until Spark knows, it keeps each count in state.

Next action: run `EventTimeDemo`, and write the counts of the 10:20 window first."""

ARR = [("10:00", 15, "15", "stone"), ("10:05", 15, "15", "stone"), ("10:10", 0, "0", "stone"),
       ("10:15", 0, "0", "stone"), ("10:20", 45, "45", "stone"), ("10:25", 15, "15", "stone")]
L0 = ("Bars of payments counted by arrival time in six 5-minute windows: 10:00 15, 10:05 15, 10:10 0, 10:15 0, 10:20 45, "
      "10:25 15. A dashed mark at 15 shows the count of each window by event time.")
FIG0 = figure(
    "By arrival time, the outage makes a spike of 45",
    "Payments of merchant 7 in each 5-minute window, counted by arrival time. The dashed mark is the count by event time.",
    bars(ARR, 45, L0, 4, ref=(15, "by event time: 15")), bars(ARR, 45, L0, 4, wide=False, ref=(15, "by event time: 15")),
    "Run of `EventTimeDemo` on the test Mac, Spark 4.1.4 in local mode.")

# ------------------------------------------------------------------ part 2
S1 = """A watermark tells Spark when a window is finished. It is the newest event time seen so far, minus a delay that you choose. Put it on the event-time column, before the count:

```kotlin
events.withWatermark("event_time", "10 minutes")
    .groupBy(window(col("event_time"), "5 minutes"), col("merchant_id"))
    .count()
```

After each micro-batch, Spark takes the newest event time and subtracts the delay. The watermark never moves back. When it reaches the end of a window, Spark writes the final count and deletes the window from state.

`WatermarkDemo` feeds six micro-batches into this count, with a delay of 10 minutes. On the test Mac:

1. Batch 2 sends 10:14. The watermark moves from 09:56 to 10:04.
2. Batch 3 sends 10:03, which is 11 minutes behind the newest payment. It is counted, because its window ends at 10:05, after 10:04.
3. Batch 4 sends 10:21. The watermark moves to 10:11 and closes two windows: `[10:00, 10:05) = 3` and `[10:05, 10:10) = 1`.
4. Batch 5 sends 10:04 and 10:08. Their windows are gone, so both are dropped.

So Spark judges a late payment by the end of its window, not by its age. The guide gives a guarantee in one direction only. Data less late than the delay is always counted. Later data is not sure to be dropped.

The watermark moves only when new payments arrive. If the stream goes quiet, the last windows wait.

The delay is a trade. A longer delay counts more late payments, keeps more windows in state and writes each count later. Choose it from the measured gap between arrival and event time. Then watch `numRowsDroppedByWatermark` in the progress report of each batch: the demo reads its "dropped so far" from it.

Next action: run `WatermarkDemo`, and write if batch 3 counts 10:03 before you read it."""


def fig1(wide):
    return sequence(
        "Sequence with four parties. The input sends 10:14, and the watermark moves to 10:04. The input sends 10:03, and the "
        "state counts it in the window 10:00 to 10:05. The input sends 10:21, the watermark moves to 10:11, and the state writes "
        "the windows 10:00 equals 3 and 10:05 equals 1 to the sink. The input sends 10:04, and Spark drops it.",
        [("Input", "peach"), (("Watermark", "Mark"), "stone"), ("State", "mint"), ("Sink", "sky")],
        [("call", 0, 1, ("batch 2: 10:14", "10:14")), ("note", 1, ("now 10:04", "10:04"), "stone"),
         ("call", 0, 2, ("batch 3: 10:03, 11 min late", "10:03")),
         ("note", 2, ("counted", "counted"), "mint", ("window ends 10:05", "ends 10:05")),
         ("call", 0, 1, ("batch 4: 10:21", "10:21")), ("note", 1, ("now 10:11", "10:11"), "stone"),
         ("call*", 2, 3, ("10:00 = 3, 10:05 = 1", "3 and 1")),
         ("call", 0, 2, ("batch 5: 10:04", "10:04")), ("note", 2, ("dropped", "dropped"), "stone", ("window gone", "gone"))],
        wide=wide)


FIG1 = figure(
    "A late payment counts while its window is open",
    "Four micro-batches of `WatermarkDemo`, from the top to the bottom, with a delay of 10 minutes.",
    fig1(True), fig1(False),
    "Run of `WatermarkDemo` on the test Mac, Spark 4.1.4. Two runs gave the same output.")

# ------------------------------------------------------------------ part 3
S2 = """The output mode says which rows of the result each micro-batch gives to the sink. Use append for a table that is written once, and update for a store that takes upserts.

- Append writes a row once, when it can no longer change. For a windowed count, that is when the watermark closes the window. It needs a watermark, and the price is the wait.
- Update writes each row that changed in this batch. A fraud check sees a count of 2 at once, and a count of 3 when a late payment comes. The sink must overwrite by key.
- Complete writes the whole result after each batch. It is for small results, such as a top 10. Spark keeps each window in state, because the next batch writes it again.

`OutputModesDemo` feeds the same four batches to the three modes. On the test Mac, the 10:00 window went out one time in append mode, two times in update mode and four times in complete mode. In the last batch, a late payment for 10:04 arrived when the watermark was 10:11. Append and update dropped it. Complete counted it, so its 10:00 window became 3, because complete mode never removes a window from state.

The sink must agree with the mode. The Spark guide lists the file sink for append only, with exactly-once. The Iceberg docs list append and complete for its streaming writes. The Kafka sink and `foreach` take all three modes, at-least-once. For `foreachBatch`, the guide says that the guarantee depends on your code.

For the fraud check, use update mode into a store keyed by merchant and window. For the table that analysts read later, use append mode into Iceberg. The lesson "Lakehouse tables with Apache Iceberg" opens that table format.

Next action: run `OutputModesDemo`, and write which mode writes after batch 1 first."""

MODES = [("append", 1, "1", "stone"), ("update", 2, "2", "stone"), ("complete", 4, "4", "stone")]
L2 = ("Bars of how many times the 10:00 window went to the sink in four batches: append 1, update 2, complete 4.")
FIG2 = figure(
    "Only append writes the 10:00 window once",
    "Times that the window from 10:00 to 10:05 went to the sink, in four micro-batches, for each output mode.",
    bars(MODES, 4, L2, 0), bars(MODES, 4, L2, 0, wide=False),
    "Run of `OutputModesDemo` on the test Mac, Spark 4.1.4. Append and update dropped one late payment; complete dropped 0.")

# ------------------------------------------------------------------ part 4
S3 = """End-to-end exactly-once in Spark needs three parts: a source that replays, a checkpoint folder, and a sink that ignores a batch it already has. Without the third part, a crash writes a batch twice.

The Spark guide says that the engine records "the offset range of the data being processed in each trigger". The checkpoint folder holds this record:

1. Before a batch runs, Spark writes its offset ranges to `offsets/<batch id>`.
2. After the sink wrote the batch, Spark writes `commits/<batch id>`.
3. The `state/` folder keeps the versions of the state store.

On a restart, Spark finds the last batch with an offsets file and no commits file. It runs that batch again with the same offsets and state, so it makes the same rows.

`ExactlyOnceDemo` writes one count with two queries. One writes to Iceberg. The other uses `foreachBatch` to append to a plain Parquet folder and ignores the batch id. The demo stops both, deletes `commits/3` in each checkpoint, and starts them again. On the test Mac:

- Before the crash, both sinks had 2 rows. Batch 3 had no new payments: Spark ran it to move the watermark.
- After the restart, Spark ran batch 3 again. The Iceberg table still had 2 rows. The Parquet folder had 4.
- The Iceberg snapshots carry the batch id in `spark.sql.streaming.epochId`, and only epoch 3 added rows.

`offsets/3` also stores `batchWatermarkMs`, so the replay closes the same windows.

In your own `foreachBatch`, use the batch id: a `MERGE` keyed by window, or the batch id stored with the rows. A plain append is at-least-once, and so is the Kafka sink.

Each batch into Iceberg is one commit. The Iceberg docs advise a trigger interval of 1 minute or more, and regular compaction and snapshot expiry, as in "Row-level changes, compaction and catalogs".

Next action: run `ExactlyOnceDemo`, and write the rows of each sink after the restart first."""


def fig3(wide):
    return sequence(
        "Sequence with four parties. Spark writes offsets 3 to the checkpoint. It writes batch 3 to Iceberg and to Parquet. "
        "It crashes before commits 3. On restart it runs batch 3 again. Iceberg sees epoch 3 and skips it, 2 rows. Parquet "
        "appends again, 4 rows.",
        [("Spark", "mint"), (("Checkpoint", "Ckpt"), "stone"), ("Iceberg", "sky"), (("Parquet", "Files"), "lilac")],
        [("call", 0, 1, ("write offsets/3", "offsets/3")), ("call", 0, 2, ("batch 3: 2 rows", "2 rows")),
         ("call", 0, 3, ("batch 3: 2 rows", "2 rows")),
         ("note", 1, ("no commits/3", "no commit"), "stone", ("crash", "crash")),
         ("reply", 1, 0, ("run batch 3 again", "again")), ("call", 0, 2, ("batch 3 again", "again")),
         ("note", 2, ("epoch 3: skip", "skip"), "mint", ("2 rows", "2 rows")),
         ("call", 0, 3, ("batch 3 again", "again")),
         ("note", 3, ("appended: 4 rows", "4 rows"), "acc", ("2 twice", "2 twice"))],
        wide=wide)


FIG3 = figure(
    "A replayed batch doubles Parquet, not Iceberg",
    "The crash of `ExactlyOnceDemo`, from the top to the bottom: `commits/3` is gone, and both queries run batch 3 again.",
    fig3(True), fig3(False),
    "Run of `ExactlyOnceDemo` on the test Mac, Spark 4.1.4 and Iceberg 1.12.0. Only the batch time stamp changed between two runs.")

# ------------------------------------------------------------------ part 5
S4 = """Real-time mode removes the floor of a micro-batch, and its Kafka sink is at-least-once. The labs have no Kafka and use Spark 4.1.4, so this part comes from the Spark 4.3.0 docs, with no run here.

The docs say that real-time mode came in Spark 4.1.0. It starts "long-running tasks", one for each input partition, that handle records as they arrive. The latency drops "from the ~100 ms micro-batch floor" to the time to process and ship one record, "often a few milliseconds".

```kotlin
counts.writeStream()
    .format("kafka")
    .outputMode("update")                       // the only mode real-time mode accepts
    .trigger(Trigger.RealTime("5 minutes"))     // a checkpoint interval, not a latency target
    .option("checkpointLocation", "/checkpoints/fraud-rt")
    .start()
```

A batch still exists. It lasts 5 minutes by default, and 5 seconds at least. At its end, Spark commits offsets and state. The sink writes during the batch, so a failure replays the batch from its start and writes its output again. The docs say that processing is exactly-once, the built-in Kafka sink is at-least-once, and no exactly-once sink ships yet. A reader of the alerts must drop repeats, for example by merchant and window.

The fine print from the docs:

- The source must be Kafka. The sinks are Kafka, `foreach`, the console and memory: no `foreachBatch`, so no Iceberg.
- Spark 4.3.0 added aggregations, deduplication and `transformWithState` for Java and Scala. Stream-stream joins and session windows are not supported.
- A stateful query needs a core for each source partition plus each shuffle partition, all the time.

Choose by what you run already. Kafka Streams fits a program that lives on Kafka. Flink fits when streaming is the product. Spark fits a team that runs it for batch work and writes to lakehouse tables.

The box below is a calculation on paper with the sizing rule of the docs.

Next action: do the box, and write the cores of the query."""


def mode(rt):
    def draw(s, x, y):
        if rt:
            s.card(x + 40, y + 6, 240, 46, "long-running tasks", "mint", sub="one per partition")
            s.card(x + 40, y + 70, 240, 46, "sink writes each record", "sky", sub="a few ms, say the docs")
            s.card(x + 40, y + 134, 240, 46, "commit after 5 minutes", "acc", sub="a failure writes again")
        else:
            s.card(x + 40, y + 6, 240, 46, "new tasks each batch", "mint", sub="plan and start each time")
            s.card(x + 40, y + 70, 240, 46, "sink writes the batch", "sky", sub="about 100 ms and up")
            s.card(x + 40, y + 134, 240, 46, "commit after the sink", "stone", sub="a crash runs the batch again")
        s.line(x + 160, y + 54, x + 160, y + 66, "ln", True)
        s.line(x + 160, y + 118, x + 160, y + 130, "ln", True)
    return draw


L4 = ("Two versions of one Spark query. Micro-batch: new tasks each batch, the sink writes the batch, the commit comes after "
      "the sink, so a crash runs the batch again. Real-time mode: long-running tasks, one per partition, the sink writes each record, "
      "the commit comes after 5 minutes, so a failure writes the output again.")
V4 = [("Micro-batch", mode(False)), ("Real-time mode", mode(True))]
FIG4 = figure(
    "Real-time mode writes before it commits",
    "The order of work in one batch, in the default micro-batch engine and in real-time mode.",
    compare(L4, 186, *V4), compare(L4, 186, *V4, wide=False),
    "From the Spark 4.3.0 docs on real-time mode. Not run here: the labs use Spark 4.1.4 with no Kafka.")

# ------------------------------------------------------------------ the record
DRILL = """events
    .withWatermark("event_time", "15 minutes")        // the column of the window, before groupBy
    .groupBy(window(col("event_time"), "5 minutes"), col("merchant_id"))
    .count()
    .writeStream()
    .format("iceberg")
    .outputMode("append")                            // each window once, when it is final
    .option("checkpointLocation", "/checkpoints/velocity")
    .toTable("lake.fraud.velocity")

// newest event 11:40, so the watermark is 11:25 from the next batch on.
// 11:24 is in [11:20, 11:25), which ends at 11:25: closed, dropped.
// 11:26 is in [11:25, 11:30), which ends after 11:25: still open, counted.
"""

L = {
 "id": "stream-08",
 "format": 2,
 "title": "Streaming in Spark: Structured Streaming and watermarks",
 "minutes": 60,
 "goal": "By the end, you can write a watermarked windowed count in Spark and say which late payments it drops. You can also pick an output mode for a sink, and say what makes the path from Kafka to Iceberg exactly-once. Last, you can say what real-time mode gives up.",
 "before": [
  {"id": "stream-04", "idea": "A watermark says how far event time has come, and a window closes when the watermark passes its end."},
  {"id": "stream-07", "idea": "A micro-batch saves its output and its end offset together, so a crash in the batch only runs it again."},
  {"id": "stream-05", "idea": "Kafka Streams keeps running counts in a local state store, and each window closes after its grace period."}
 ],
 "warmup": {
  "q": "A count has 5-minute windows and a watermark delay of 10 minutes. The newest payment is from 10:14. A payment from 10:03 arrives now. What does Spark do with it?",
  "options": ["It drops it, because it is 11 minutes late", "It counts it in the window 10:00 to 10:05",
              "It counts it in the window 10:10 to 10:15", "It stops the query with an error"],
  "answer": 1,
  "why": "The watermark is 10:14 minus 10 minutes: 10:04. The window of 10:03 ends at 10:05, after the watermark, so it is still open. Batch 3 of `WatermarkDemo` shows this on the test Mac."
 },
 "sections": [
  {"h": "Spark runs the query on each micro-batch", "body": S0, "figure": FIG0,
   "refs": [{"title": "Spark 4.3 Structured Streaming programming guide", "url": GUIDE, "kind": "docs"},
            {"title": "Spark 4.3: window operations on event time", "url": APIS, "kind": "docs"}],
   "try": {"title": "Count a backlog two ways", "minutes": 3,
    "steps": ["Read `EventTimeDemo`. The counting program is down from 10:10 to 10:20, and then reads the backlog.",
              "Write the counts of the 10:10 and 10:20 windows, by arrival time and by event time.",
              "From the `labs` folder, run the demo with the command of the box."],
    "code": demo("EventTimeDemo"),
    "expect": "```text\nwindow   by arrival time   by event time\n10:00            15                15\n10:05            15                15\n10:10             0                15\n10:15             0                15\n10:20            45                15\n10:25            15                15\nevents: 90; rule \"more than 30 in 5 minutes\" fires on arrival time: [10:20], on event time: []\n```\n\nThe count by event time is only as good as the time stamps: a terminal with a wrong clock breaks it."}},
  {"h": "A watermark closes each window", "body": S1, "figure": FIG1,
   "refs": [{"title": "Spark 4.3: handling late data and watermarking", "url": APIS, "kind": "docs"}],
   "try": {"title": "Watch the watermark close windows", "minutes": 4,
    "steps": ["Read `WatermarkDemo`. It feeds six micro-batches from a `MemoryStream`, an input that the demo fills.",
              "Write if batch 3 counts 10:03, and what batch 5 does with its two payments.",
              "Run the demo with the command of the box."],
    "code": demo("WatermarkDemo"),
    "expect": "```text\nbatch 1: sent 10:01 10:02 10:06\n   watermark none -> 09:56; append wrote nothing; windows in state: 2; dropped so far: 0\nbatch 2: sent 10:14\n   watermark 09:56 -> 10:04; append wrote nothing; windows in state: 3; dropped so far: 0\nbatch 3: sent 10:03\n   watermark 10:04 -> 10:04; append wrote nothing; windows in state: 3; dropped so far: 0\nbatch 4: sent 10:21\n   watermark 10:04 -> 10:11; append wrote [10:00, 10:05) = 3, [10:05, 10:10) = 1; windows in state: 2; dropped so far: 0\nbatch 5: sent 10:04 10:08\n   watermark 10:11 -> 10:11; append wrote nothing; windows in state: 2; dropped so far: 2\nbatch 6: sent 10:13\n   watermark 10:11 -> 10:11; append wrote nothing; windows in state: 2; dropped so far: 2\n```\n\n`[10:00, 10:05)` is the window from 10:00 up to 10:05, without 10:05. The count 3 of that window includes the late 10:03."}},
  {"h": "The output mode says what the sink gets", "body": S2, "figure": FIG2,
   "refs": [{"title": "Spark 4.3: output modes and output sinks", "url": APIS, "kind": "docs"},
            {"title": "Iceberg 1.12: Spark Structured Streaming", "url": ICE, "kind": "docs"}],
   "try": {"title": "One stream, three output modes", "minutes": 4,
    "steps": ["Read `OutputModesDemo`. It runs one windowed count in append, update and complete mode, with the same batches.",
              "Write which mode writes after batch 1, and which writes the 10:00 window more than once.",
              "Run the demo with the command of the box."],
    "code": demo("OutputModesDemo"),
    "expect": "```text\nbatch 1: sent 10:01 10:06; watermark after it 09:56\n   append   writes nothing\n   update   writes 10:00=1 10:05=1\n   complete writes 10:00=1 10:05=1\nbatch 2: sent 10:02 10:14; watermark after it 10:04\n   append   writes nothing\n   update   writes 10:00=2 10:10=1\n   complete writes 10:00=2 10:05=1 10:10=1\nbatch 3: sent 10:21; watermark after it 10:11\n   append   writes 10:00=2 10:05=1\n   update   writes 10:20=1\n   complete writes 10:00=2 10:05=1 10:10=1 10:20=1\nbatch 4: sent 10:23 10:04; watermark after it 10:13\n   append   writes nothing\n   update   writes 10:20=2\n   complete writes 10:00=3 10:05=1 10:10=1 10:20=2\nlate events dropped by append mode: 1\nlate events dropped by update mode: 1\nlate events dropped by complete mode: 0\n```\n\nIn batch 4, 10:04 meets the watermark 10:11 of batch 3. The 10:23 of the same batch moves it to 10:13 only after the batch."}},
  {"h": "Exactly-once needs an idempotent sink", "body": S3, "figure": FIG3,
   "refs": [{"title": "Spark 4.3: fault tolerance semantics", "url": START, "kind": "docs"},
            {"title": "Iceberg 1.12: maintenance for streaming tables", "url": ICE, "kind": "docs"}],
   "try": {"title": "Crash between write and commit", "minutes": 5,
    "steps": ["Read `ExactlyOnceDemo`. It deletes the newest `commits/` file in two checkpoints, then restarts both queries.",
              "Write the rows in the Iceberg table and in the Parquet folder after the restart.",
              "Run the demo with the command of the box, and find `batchWatermarkMs` in `offsets/3`."],
    "code": demo("ExactlyOnceDemo"),
    "expect": "```text\nbefore the crash: Iceberg table 2 rows, Parquet folder 2 rows\ncheckpoint: offsets [0, 1, 2, 3], commits [0, 1, 2, 3], state/ holds 16 delta files\noffsets/3 starts with: {\"batchWatermarkMs\":1794046260000,\"batchTimestampMs\":1797790984676}\ndeleted commits/3 in both checkpoints; restarting\nafter the restart, Spark ran batch 3 again: Iceberg table 2 rows, Parquet folder 4 rows\nIceberg snapshots by epoch: 0:+0, 1:+0, 2:+0, 3:+2\n```\n\n`batchTimestampMs` is the clock of your run, so it is different. The watermark lets the replay close the same windows."}},
  {"h": "Real-time mode trades the sink for speed", "body": S4, "figure": FIG4,
   "refs": [{"title": "Spark 4.3: real-time mode", "url": RTM, "kind": "docs"}],
   "try": {"title": "Size a real-time query on paper", "minutes": 3,
    "steps": ["A fraud query reads a topic with 24 partitions and counts with `spark.sql.shuffle.partitions=8`. Write its cores.",
              "It runs with `Trigger.RealTime(\"2 minutes\")` and fails 90 seconds into a batch. Write which alerts can come twice.",
              "Write what you change in the reader of the alerts."],
    "expect": "At least 32 cores: 24 reader tasks and 8 tasks after the shuffle, all running at once. After the failure, Spark replays the batch from its committed offsets, so the alerts of those 90 seconds can come again. Make the reader drop repeats by merchant and window. A shorter trigger makes the replay smaller, but the sink stays at-least-once."}}
 ],
 "analogy": "Picture the café whiteboard with one column for each 5 minutes of the day. A clerk takes the receipts from the café notebook one page at a time: a micro-batch. She adds each one to the column of its printed time. She wipes the column of 10:00 to 10:05 only when receipts printed after 10:15 come in: the watermark, 10 minutes behind. A receipt for a wiped column goes in the bin.\n\nThe picture breaks at the wall clock. The clerk never looks at it. A quiet afternoon leaves the last columns on the board.",
 "in_your_world": "You meet this in each Spark job that reads Kafka into a lakehouse: fraud counts, metrics of payments, cleaned events for analysts. Check that `withWatermark` uses the column of the window, and that the rows in state level off in the progress report. Check that each `foreachBatch` uses the batch id. A plain append in it writes a replayed batch twice.",
 "mistake": "The usual mistake is a windowed count with no watermark, or with the watermark on another column or after the count. In tests it runs. In production, update or complete mode keeps each window of each merchant in state until the executors run out of memory. Append mode refuses to start. Call `withWatermark` on the event-time column of the window, before the `groupBy`, and watch `numRowsDroppedByWatermark`.",
 "compare": {
  "title": "Four stream engines of this track",
  "head": ["Engine", "Unit of work", "Event time moves on by", "Exactly-once into Kafka"],
  "rows": [["Kafka Streams", "One record, in your own program", "Stream time minus a grace period", "Yes, with `exactly_once_v2`"],
           ["Flink", "One record", "Watermarks", "Yes, with a transactional sink"],
           ["Spark micro-batch", "One batch, 100 ms and more", "A watermark for each batch", "No: the Kafka sink is at-least-once"],
           ["Spark real-time mode", "One record, in long-running tasks", "A watermark", "No: the Kafka sink is at-least-once"]],
  "note": "Kafka Streams and Flink: the lessons on Kafka Streams and on fault tolerance. Spark: the Spark 4.3.0 docs; real-time mode is not run here."
 },
 "worked": {
  "title": "From a Kafka topic to an Iceberg table of counts",
  "steps": [
   {"say": "Read the topic, and turn the value of each message from JSON into columns. Keep the time of the payment as the event time. `startingOffsets` applies only to the first run; after that, the checkpoint decides.", "lang": "kotlin",
    "code": "val raw = spark.readStream()\n    .format(\"kafka\")\n    .option(\"kafka.bootstrap.servers\", \"kafka:9092\")\n    .option(\"subscribe\", \"card-authorizations\")\n    .option(\"startingOffsets\", \"earliest\")\n    .load()\nval events = raw.select(from_json(col(\"value\").cast(\"string\"), AUTH_SCHEMA).alias(\"a\"))\n    .select(col(\"a.merchant_id\"), col(\"a.authorized_at\").alias(\"event_time\"))"},
   {"say": "Count by event time, with the watermark on the same column, before the count. Choose the delay from the measured gap between arrival and event time.", "lang": "kotlin",
    "code": "val counts = events\n    .withWatermark(\"event_time\", \"10 minutes\")\n    .groupBy(window(col(\"event_time\"), \"5 minutes\"), col(\"merchant_id\"))\n    .count()\n    .select(col(\"window.start\").alias(\"window_start\"), col(\"window.end\").alias(\"window_end\"),\n        col(\"merchant_id\"), col(\"count\").alias(\"authorizations\"))"},
   {"say": "Write each final window once, into Iceberg. A trigger of 1 minute makes one commit a minute, as the Iceberg docs advise.", "lang": "kotlin",
    "code": "val query = counts.writeStream()\n    .format(\"iceberg\")\n    .outputMode(\"append\")\n    .trigger(Trigger.ProcessingTime(\"1 minute\"))\n    .option(\"checkpointLocation\", \"/checkpoints/fraud-velocity\")\n    .toTable(\"lake.fraud.velocity_5m\")"}
  ]
 },
 "lab": {
  "title": "Model the watermark, then check it against Spark",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{BD}/main/kotlin/sfz/stream/l08/WindowedCounter.kt", f"{BD}/main/kotlin/sfz/stream/l08/AuthorizationCounts.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.stream.l08.*'",
  "steps": [
   "From the `labs` folder, run the tests. On the test Mac, all 11 failed on the `TODO`s.",
   "Write `WindowedCounter.windowOf` and `open`: round a time down to its 5-minute window, and list the open windows.",
   "Write `batch`: drop by the old watermark, count the rest, move the watermark, and emit the closed windows.",
   "Write `AuthorizationCounts.perWindow` and `start`: the watermark, the window, the count, append mode into Iceberg.",
   "Run the tests until all 11 pass. Read the replay test, and find the part that stops duplicate rows."
  ],
  "hints": [
   "Window start: `Instant.ofEpochMilli(ms - Math.floorMod(ms, size.toMillis()))`. A `TreeMap<Instant, Long>` keyed by window start is the state.",
   "Keep the newest event time across batches in a field. Check each payment against the watermark from before the batch, then move it.",
   "`select(col(\"window.start\").alias(\"window_start\"), col(\"window.end\").alias(\"window_end\"), ...)` splits the window."
  ],
  "done_when": "All 11 tests in `WindowedCounterTest` and `AuthorizationCountsTest` pass."
 },
 "drill": {
  "title": "A watermarked count from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the query that counts payments per `merchant_id` in 5-minute windows, accepts payments 15 minutes late, and appends final windows to `lake.fraud.velocity`. Then: the newest payment is 11:40. Is 11:24 counted? And 11:26?",
  "answer": {"lang": "kotlin", "src": DRILL}
 },
 "recap": [
  "Spark runs the query on each micro-batch of new offsets and keeps running counts in its state store.",
  "Count by event time: by arrival time, an outage of 10 minutes made a false spike of 45.",
  "The watermark is the newest event time minus the delay, and a late payment counts while its window is open.",
  "Append writes each window once, update writes each change, and complete keeps each window in state.",
  "A replayed batch doubled a plain Parquet sink and left Iceberg at 2 rows; real-time mode has an at-least-once Kafka sink."
 ],
 "quiz": [
  {"q": "A consumer reads a backlog after an outage from 10:10 to 10:20. Which count of the 10:20 window shows what happened?",
   "options": ["The count by arrival time, because it is newer", "The count by event time, because it uses the time of each payment",
               "Both are the same after the backlog", "Neither, because the backlog is lost"],
   "answer": 1,
   "why": "By arrival time, `EventTimeDemo` put 45 payments in the 10:20 window and 0 in two windows. By event time, each window had 15, as the payments came.",
   "from": "stream-04"},
  {"q": "The delay is 10 minutes, and the watermark is 10:11. A payment from 10:08 arrives. What happens?",
   "options": ["It is counted in the window 10:05 to 10:10", "It is counted in the window 10:10 to 10:15",
               "It is dropped, because its window ended at 10:10", "Spark waits 10 minutes for it"],
   "answer": 2,
   "why": "Its window ends at 10:10, at or before the watermark, so the window is written and gone. Batch 5 of `WatermarkDemo` dropped 10:08 this way."},
  {"q": "A fraud check needs each new count of a window at once, in a key-value store. Which output mode fits?",
   "options": ["Append", "Update", "Complete", "Any mode, with a file sink"],
   "answer": 1,
   "why": "Update writes each row that changed in the batch, and the store overwrites by key. Append waits until the window closes. Complete writes each window again after each batch."},
  {"q": "A query writes with `foreachBatch` and a plain append to Parquet. It crashes after the write and before `commits/3`. What does the restart do?",
   "options": ["It skips batch 3", "It writes batch 3 again, so its rows come twice",
               "It loses batch 3", "It refuses to start"],
   "answer": 1,
   "why": "Spark runs the last batch with no commits file again. In `ExactlyOnceDemo`, the Parquet folder went from 2 rows to 4, and the Iceberg table stayed at 2."},
  {"q": "Why do the alerts of a real-time query into Kafka come twice after a failure?",
   "options": ["Real-time mode has no state", "The sink writes during the batch, and the offsets are committed at its end",
               "Kafka loses the offsets", "The watermark moves back"],
   "answer": 1,
   "why": "The Spark docs say that the Kafka sink is at-least-once. A failure replays the batch from its committed offsets, and the output of that batch goes out again."}
 ],
 "terms": [
  {"term": "Micro-batch", "plain": "One run of the query on the new input since the last run."},
  {"term": "State store", "plain": "The running results that Spark keeps between batches, such as a count for each window."},
  {"term": "Watermark", "plain": "The newest event time seen so far, minus a chosen delay. Windows that end before it are final."},
  {"term": "Output mode", "plain": "The rule for which result rows each batch gives to the sink: append, update or complete."},
  {"term": "Checkpoint folder", "plain": "The folder of offsets, commits and state versions that lets a query restart where it stopped."},
  {"term": "Real-time mode", "plain": "A Spark trigger with long-running tasks that handle each record as it arrives."}
 ],
 "explain_back": {
  "prompt": "A colleague asks why the fraud table in Iceberg shows each window only about 10 minutes late, and never changes it later. Explain.",
  "answer": "The query counts in append mode with a watermark 10 minutes behind the newest payment. Spark writes a window only when the watermark passes its end, so the count is final, and it writes it once. A payment that comes after that is dropped, and the progress report counts it in numRowsDroppedByWatermark. For earlier counts that change, we use update mode into a store that overwrites by key."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the real-time mode page of the Spark docs for its limits and its sizing rule.\n\nThe lesson \"The Spark execution model\" opens the driver, the executors and the tasks that each micro-batch runs.\n\nThe lesson \"Row-level changes, compaction and catalogs\" shows the compaction and the snapshot expiry that a streaming table needs."
 },
 "sources": [
  {"title": "Spark 4.3 Structured Streaming programming guide", "url": GUIDE},
  {"title": "Spark 4.3: APIs on DataFrames and Datasets (windows, watermarks, output modes, sinks)", "url": APIS},
  {"title": "Spark 4.3: real-time mode", "url": RTM},
  {"title": "Iceberg 1.12: Spark Structured Streaming", "url": ICE}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/stream08_stage.py)
from stream08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/stream-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
