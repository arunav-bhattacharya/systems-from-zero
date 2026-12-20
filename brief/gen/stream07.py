"""Lesson stream-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/stream07.py

The running example: a job that counts the payments of each card from two Kafka logs, with the model of the lab
(labs/sim/src/main/kotlin/sfz/stream/l07/Dataflow.kt): two sources, a counter, a sink, a crash at 160 ms of pretend time.
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, the plain-Kotlin model of the
lab) or from a source that the text names. The runs are listed in brief/retrofit/stream-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
SIM = "labs/sim/src"
FLINK = "https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/concepts/stateful-stream-processing/"
SPARK = "https://spark.apache.org/docs/latest/streaming/index.html"
CL = "https://www.microsoft.com/en-us/research/publication/distributed-snapshots-determining-global-states-distributed-system/"
ABS = "https://arxiv.org/abs/1506.08603"
MEI = "https://www.vldb.org/pvldb/vol18/p4846-mei.pdf"
KIP129 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-129%3A+Streams+Exactly-Once+Semantics"
KCFG = "https://kafka.apache.org/44/streams/developer-guide/config-streams/"


def demo(name):
    p = f"{SIM}/demo/kotlin/sfz/stream/l07/demo/{name}.kt"
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(p), "file": p,
            "run": f"./gradlew :sim:demo -Pmain=sfz.stream.l07.demo.{name}Kt"}


# ------------------------------------------------------------------ part 1
S0 = """After a crash, a stream job must bring back three things that agree: its input position, its state, and the output that the world saw. A batch job only runs again. The box shows the difference in 3 minutes.

A batch job reads a fixed pile of input. If it dies halfway, you throw away its half-written output and run it again. Some records ran twice, but each effect shows once. That is the useful meaning of exactly-once: effectively once.

A stream job has no end to wait for. Its input is a log, such as a Kafka topic, and its position is an offset. Its state is what it keeps between records, here a count for each card.

`MicroBatchDemo` crashes two versions of a job that writes one row for each payment:

1. Record at a time: write each row at once, and commit the offset after each 100 payments. It dies after the row of payment 950. It starts again at offset 900, and writes rows 900 to 950 a second time.
2. Micro-batches: keep the rows of a batch of 100 offsets in memory. At the end of the batch, save the rows and the end offset together. A crash in the batch loses only memory, and the batch runs again.

On the test Mac, the first version wrote 1,051 rows for 1,000 payments, with 51 duplicates. The second wrote 1,000 rows, with 0 duplicates.

The price of micro-batches is the wait. A row waits for the end of its batch: 50.5 ms on average with batches of 100 ms of pretend time. The Spark docs say that its default micro-batch engine reaches end-to-end latencies "as low as 100 milliseconds". A count over 5 minutes also spans many batches, so the state must still go from batch to batch.

Next action: run `MicroBatchDemo`, and write the number of duplicates that you expect first."""


def crash(batch):
    def draw(s, x, y):
        s.card(x + 4, y + 10, 152, 46, "commit at 900", "stone", sub="last saved offset")
        s.card(x + 164, y + 10, 152, 46, "crash at 950", "stone", sub="after row 950")
        s.line(x + 80, y + 58, x + 112, y + 82, "ln", True)
        s.line(x + 240, y + 58, x + 208, y + 82, "ln", True)
        s.line(x + 160, y + 134, x + 160, y + 144, "ln", True)
        if batch:
            s.card(x + 60, y + 86, 200, 46, "rows 900 to 950", "butter", sub="in memory, lost")
            s.card(x + 60, y + 148, 200, 46, "batch runs again", "mint", sub="1,000 rows, 0 twice")
        else:
            s.card(x + 60, y + 86, 200, 46, "rows 900 to 950", "lilac", sub="already in the table")
            s.card(x + 60, y + 148, 200, 46, "written again", "acc", sub="1,051 rows, 51 twice")
    return draw


L0 = ("Two versions of one crash at payment 950, after a commit at offset 900. Record at a time: rows 900 to 950 are already "
      "in the table and are written again, 1,051 rows. Micro-batches: rows 900 to 950 are only in memory, are lost, and the "
      "batch runs again, 1,000 rows.")
V0 = [("Record at a time", crash(False)), ("Micro-batch", crash(True))]
FIG0 = figure(
    "The same crash writes 51 rows twice, or none",
    "One crash after payment 950, with the last commit at offset 900, in the two versions of `MicroBatchDemo`.",
    compare(L0, 200, *V0), compare(L0, 200, *V0, wide=False),
    "Run of `MicroBatchDemo` on the test Mac: 1,051 rows and 1,000 rows for 1,000 payments.")

# ------------------------------------------------------------------ part 2 (the video "barrier-snapshots" sits here)
S1 = """Flink saves a consistent snapshot of a running job with barriers: markers that the sources put into the stream. No operator stops. A saved snapshot is a checkpoint.

A Flink job is a chain of operators. Here, two sources read two Kafka logs of payments, a counter keeps the count of each card, and a sink writes the results out. A channel between two operators keeps records in the order they were sent.

A snapshot is consistent when each record in the saved state comes before the saved offsets, and none after them. Then a restore loads the state, rewinds each source to its offset, and counts each record once.

Chandy and Lamport (1985) showed how to take such a snapshot with markers and no stop. The Flink docs say that its method "is inspired by the standard Chandy-Lamport algorithm". It works in four steps:

1. The coordinator tells each source to start checkpoint n. Each source saves its offset and sends barrier n.
2. "Barriers never overtake records", say the docs. So barrier n splits each stream into before and after.
3. An operator with two inputs aligns. When barrier n arrives on one input, it stops reading that input until barrier n arrives on the other.
4. Then it saves its state and sends barrier n on. The checkpoint is complete when each sink acknowledges it.

`SnapshotDemo` runs the lab model: two sources of 50 records, a checkpoint each 20 ms of pretend time, a crash at 160 ms. On the test Mac, each checkpoint obeyed one rule: records counted equals the sum of the offsets. Checkpoint 1 had offsets `[4, 5]` and 9 records. Checkpoint 2 had `[9, 7]` and 16. The job crashed, restarted from checkpoint 2, and ended with `100 updates written, 0 duplicates` and the true counts.

Checkpoint 3 is missing from the output. It was not complete at the crash, so it did not count.

Next action: run `SnapshotDemo`, and check the rule on each line."""


def fig1(wide):
    return sequence(
        "Sequence with four parties. Source A sends barrier 1 after offset 4, and the counter blocks input A. Source B sends "
        "its last records and barrier 1 after offset 5. The counter saves its state, 9 records, and sends barrier 1 to the sink.",
        [(("Source A", "Src A"), "peach"), (("Source B", "Src B"), "peach"), ("Counter", "mint"), ("Sink", "sky")],
        [("call", 0, 2, ("barrier 1, offset 4", "barrier 1")), ("note", 2, ("block input A", "block A"), "stone"),
         ("call", 1, 2, ("records up to offset 5", "records")), ("call", 1, 2, ("barrier 1, offset 5", "barrier 1")),
         ("note", 2, ("save state: 9 records", "save: 9"), "acc", ("4 + 5 offsets", "4 + 5")),
         ("call", 2, 3, ("barrier 1", "barrier 1"))], wide=wide)


FIG1 = figure(
    "The counter waits for both barriers, then saves",
    "Checkpoint 1 of `SnapshotDemo`, from the top to the bottom. The saved count equals the sum of the offsets.",
    fig1(True), fig1(False),
    "Run of `SnapshotDemo` on the test Mac: checkpoint 1 had offsets `[4, 5]` and 9 records counted.")

# ------------------------------------------------------------------ part 3
S2 = """Alignment makes the snapshot correct, and it costs a wait. Skip it, and some records count twice after a restore. An unaligned checkpoint keeps the snapshot correct with no wait, and it saves more data.

While the counter waits for barrier n on the slow input, the fast input is blocked, and its records wait in the channel. `AlignmentDemo` runs the job with 30 seeds, so the two inputs take turns in 30 orders, each with a crash at 160 ms. On the test Mac, each run with alignment was blocked 68.5 ms of pretend time on average.

In a real job, a slow operator makes records wait in front of it, and the operators before it slow down: backpressure. A barrier then waits behind those records, so a checkpoint can last for minutes. The Flink docs say that alignment can take hours on some paths.

The first way around the wait is to skip alignment. The docs say: "When the alignment is skipped, an operator keeps processing all inputs." The state then holds records from after the barrier of the fast input, but the saved offset is before them. A restore counts them again. On the test Mac, with alignment off, 152 of 178 snapshots were inconsistent, and 23 of 30 crashed runs counted too high.

The second way is the unaligned checkpoint. The barrier overtakes the records that wait in the channel, and the docs say that this data "becomes part of the operator state". A restore replays those saved records first, so the state stays exactly-once. The docs also warn that it adds I/O pressure.

One default catches people: "By default, checkpointing is disabled." A Flink job with no checkpoint interval restarts with empty state, and each count starts at zero.

Next action: run `AlignmentDemo`, and write if you expect each snapshot with alignment off to be wrong."""


def align(unaligned):
    def draw(s, x, y):
        s.card(x + 4, y + 10, 152, 46, "input A", "peach", sub="barrier first")
        s.card(x + 164, y + 10, 152, 46, "input B", "peach", sub="barrier not yet")
        s.line(x + 80, y + 58, x + 80, y + 82, "ln", True)
        s.line(x + 240, y + 58, x + 240, y + 82, "ln", True)
        s.line(x + 80, y + 134, x + 108, y + 146, "ln", True)
        s.line(x + 240, y + 134, x + 212, y + 146, "ln", True)
        if unaligned:
            s.card(x + 4, y + 86, 152, 46, "A read on", "mint", sub="no wait")
            s.card(x + 164, y + 86, 152, 46, "barrier jumps", "stone", sub="past the queue")
            s.card(x + 60, y + 150, 200, 46, "state + records", "acc", sub="waiting records saved")
        else:
            s.card(x + 4, y + 86, 152, 46, "A blocked", "stone", sub="records wait")
            s.card(x + 164, y + 86, 152, 46, "B read on", "mint", sub="up to its barrier")
            s.card(x + 60, y + 150, 200, 46, "state only", "lilac", sub="nothing in flight")
    return draw


L2 = ("Two versions of one checkpoint at a counter with two inputs. Aligned: input A is blocked until the barrier of input B "
      "arrives, and the snapshot holds the state only. Unaligned: the barrier jumps past the waiting records, input A is read "
      "on, and the snapshot holds the state plus the waiting records.")
V2 = [("Aligned", align(False)), ("Unaligned", align(True))]
FIG2 = figure(
    "Unaligned checkpoints save the waiting records",
    "What one counter with two inputs does at barrier n, and what goes into the snapshot.",
    compare(L2, 200, *V2), compare(L2, 200, *V2, wide=False),
    "From the Flink 2.3 docs on stateful stream processing. The lab model runs aligned and at-least-once modes only.")

# ------------------------------------------------------------------ part 4
S3 = """A consistent snapshot makes the state exactly-once, not the output. Use an idempotent sink or a transactional sink, and move each side effect, such as an email, behind the sink.

Between checkpoint n and the crash, the sink already wrote updates to the world. After the restore, the job reads those records again and writes their updates again. `SinkDemo` runs four setups, 30 crashed runs each, 3,000 records in all. On the test Mac:

- Aligned, a sink that appends each update: 3,318 updates, 318 duplicates, correct counts.
- Aligned, a transactional sink: 3,000 updates, 0 duplicates.
- No alignment, append: 460 duplicates, and 23 runs with wrong counts.
- No alignment, transactional: 75 duplicates, and 23 runs with wrong counts.

An idempotent sink makes the second write harmless. It writes the row of a card by its key, so a replayed count writes the same value again. That needs a deterministic replay: the same records in the same order.

A transactional sink makes the output part of the checkpoint, with the two-phase commit of the lesson on atomic commit. It writes into an open transaction. At barrier n it prepares and acknowledges. When the checkpoint completes, it commits. A reader with `read_committed` sees each result only after its checkpoint, so each result waits up to one checkpoint interval.

Kafka Streams has no barriers. KIP-129 puts its output, its state changes and its input offsets into one Kafka transaction, as the lesson "Kafka Streams: tables, state and windows" showed.

Now the emails. The counter emails the cardholder when a count reaches 10, and 90 emails were due. Each setup sent 135 or 150. A side effect inside the job runs again on each replay. Write "email this cardholder" as an output record, and let another program send it with an idempotency key.

Next action: run `SinkDemo`, and find the row with 0 duplicates and correct counts."""

SINK = [("aligned, transactional", 0, "0", "mint"), ("no alignment, transactional", 75, "75", "stone"),
        ("aligned, append", 318, "318", "stone"), ("no alignment, append", 460, "460", "stone")]
L3 = ("Bars of duplicate updates in 30 crashed runs of 3,000 records: aligned with a transactional sink 0; no alignment with a "
      "transactional sink 75; aligned with an append sink 318; no alignment with an append sink 460.")
FIG3 = figure(
    "Only alignment and a transactional sink gave 0",
    "Duplicate updates that the outside world got, in 30 crashed runs of 3,000 records for each setup.",
    bars(SINK, 500, L3, 0), bars(SINK, 500, L3, 0, wide=False),
    "Run of `SinkDemo` on the test Mac. Each of the four setups sent 135 or 150 emails, and 90 were due.")

# ------------------------------------------------------------------ part 5
S4 = """A correct restart can still be slow. Each engine must get its state back first, and the time depends on where the state lives.

Kafka Streams keeps its state in RocksDB on the local disk, and each change also goes to a compacted changelog topic. A task that moves to an empty disk replays its changelog before it handles a record. In the lesson "Kafka Streams: tables, state and windows", a store of 10 accounts restored 1,000 records on the test Mac. A standby replica (`num.standby.replicas`) keeps a warm copy on another instance, so a failover replays only the last records.

Flink 1.x also keeps large state in RocksDB on local disk. At each checkpoint, it copies the state to durable storage. A recovery, or a change of the number of machines, downloads it back.

Flink 2.0 keeps the main copy of the state remote. The paper of Mei and others (PVLDB, 2025) says that Flink 2.0 "relies on a remote distributed file system (DFS) for primary state storage". Local disks are a cache. Against Flink 1.20, the authors report up to 94% shorter checkpoints, up to 49 times faster recovery, and up to 50% lower cost. Those are their numbers on their workloads, not runs here.

State of a short window needs none of this. If a job keeps the last 5 minutes, 5 minutes of input rebuild it.

Each repair in this lesson replays input. So it works only inside the engine, and only while the log still holds the input. An email cannot be unsent.

The box below is a calculation on paper. Its numbers are an example, not a measurement.

Next action: do the box, and write the restore time of one task."""

# ------------------------------------------------------------------ the record
DRILL = """fun canTake(input: Int) = !aligned || !seen[input]        // aligned: block an input once its barrier arrived

fun onItem(input: Int, item: Item): List<Item> = when (item) {
    is Record -> listOf(process(item))                     // normal work
    is Barrier -> {
        seen[input] = true
        if (seen.all { it }) {                              // barrier n on each input
            snapshot(item.id, state)                        // state = the records before the barriers
            seen.fill(false)
            listOf(item)                                    // send one barrier on
        } else emptyList()                                  // wait for the other input
    }
    else -> error("unexpected $item")
}

// No alignment: canTake is always true, so a snapshot can hold records from after the barrier
// of the fast input; a restore counts them again.
// Unaligned: the barrier overtakes the waiting records, which go into the snapshot and are
// replayed first on restore.
"""

L = {
 "id": "stream-07",
 "format": 2,
 "title": "Fault tolerance in stream processing: checkpoints and exactly-once",
 "minutes": 60,
 "goal": "By the end, you can say what exactly-once promises after a crash, and take a barrier snapshot in the lab model. You can also say which outputs a restart repeats and how to stop that, and where the state of each engine lives.",
 "before": [
  {"id": "msg-07", "idea": "A consumer that commits its offset after it handles records reads them again after a crash: at-least-once."},
  {"id": "txn-07", "idea": "Two-phase commit prepares each participant, then commits each one after one durable decision."},
  {"id": "stream-05", "idea": "Kafka Streams keeps a table in a local store and writes each change to a compacted changelog topic."}
 ],
 "warmup": {
  "q": "A counting job uses aligned checkpoints and a transactional sink. It emails a cardholder when a count reaches 10. In 30 runs, each with a crash, 90 emails were due. How many went out?",
  "options": ["90, because the job is exactly-once", "Fewer than 90, because the crash lost some",
              "135, because a replay sent some again", "0, because the sink held them until a commit"],
  "answer": 2,
  "why": "On the test Mac, `SinkDemo` sent 135 emails with alignment and a transactional sink. The state and the sink output were exactly-once, but the email runs inside the counter, and it ran again on each replay."
 },
 "sections": [
  {"h": "A stream job restarts in agreement", "body": S0, "figure": FIG0,
   "refs": [{"title": "Spark 4.3 Structured Streaming programming guide", "url": SPARK, "kind": "docs"}],
   "try": {"title": "Crash two versions of one job", "minutes": 3,
    "steps": ["Read `MicroBatchDemo`. It is plain Kotlin on a pretend clock, so it needs only the JDK.",
              "Write how many rows the record-at-a-time version writes twice. It commits at 900 and dies after row 950.",
              "From the `labs` folder, run the demo with the command of the box."],
    "code": demo("MicroBatchDemo"),
    "expect": "```text\nrecord at a time: 1051 rows for 1000 payments, 51 duplicates, a row is visible right after its payment\ncrash in the batch [900, 1000): 51 rows in memory are lost; rerun the batch from offset 900\nmicro-batches:    1000 rows for 1000 payments, 0 duplicates, a row is visible 50.5 ms after its payment on average\n```"}},
  {"h": "Barriers take a snapshot in flight", "body": S1, "figure": FIG1,
   "refs": [{"title": "Flink 2.3: stateful stream processing, checkpoints and barriers", "url": FLINK, "kind": "docs"},
            {"title": "Chandy and Lamport: Distributed Snapshots (ACM TOCS, 1985)", "url": CL, "kind": "read"},
            {"title": "Carbone and others: Lightweight Asynchronous Snapshots for Distributed Dataflows (2015)", "url": ABS, "kind": "read"}],
   "try": {"title": "Read the checkpoints of a crash", "minutes": 4,
    "steps": ["Run `SnapshotDemo` with the command of the box.",
              "On each line, add the two offsets, and compare the sum with the last column.",
              "Find why checkpoint 4 has the same offsets as checkpoint 2."],
    "code": demo("SnapshotDemo"),
    "expect": "```text\ncheckpoint  source offsets  counter state                          records counted\n1           [4, 5]          {card-1=2, card-2=4, card-3=3}         9\n2           [9, 7]          {card-1=3, card-2=7, card-3=6}         16\n4           [9, 7]          {card-1=3, card-2=7, card-3=6}         16\n5           [14, 12]        {card-1=5, card-2=11, card-3=10}       26\n6           [28, 32]        {card-1=10, card-2=25, card-3=25}      60\n7           [50, 50]        {card-1=17, card-2=42, card-3=41}      100\ncrashed at 160 ms; restarted from checkpoint 2\nfinished at 424 ms: 100 updates written, 0 duplicates\nfinal counts {card-1=17, card-2=42, card-3=41}, truth {card-1=17, card-2=42, card-3=41}\n```\n\nThe job restarted from checkpoint 2, so checkpoint 4 is the first one after the restore. Two runs gave the same output."}},
  {"h": "Alignment: a wait, or a double count", "body": S2, "figure": FIG2,
   "refs": [{"title": "Flink 2.3: checkpoint modes and unaligned checkpoints", "url": FLINK, "kind": "docs"}],
   "try": {"title": "Turn alignment off", "minutes": 3,
    "steps": ["Read `AlignmentDemo`. It runs 30 seeds with alignment on, and 30 with it off.",
              "Write if each snapshot with alignment off is wrong, and if each crashed run counts too high.",
              "Run the demo with the command of the box."],
    "code": demo("AlignmentDemo"),
    "expect": "```text\nalignment  snapshots  inconsistent  runs overcounting  blocked ms per run\non         195        0             0 of 30            68.5\noff        178        152           23 of 30           0.0\n```\n\nNot each snapshot and not each run: some seeds take turns so that no record passes a barrier."}},
  {"h": "Exactly-once stops at the sink", "body": S3, "figure": FIG3,
   "refs": [{"title": "KIP-129: Streams Exactly-Once Semantics", "url": KIP129, "kind": "read"}],
   "try": {"title": "Four setups, one crash", "minutes": 4,
    "steps": ["Read `SinkDemo`. It runs alignment on and off with an append sink and a transactional sink.",
              "Write which setup has 0 duplicates and correct counts, and if any setup sends 90 emails.",
              "Run the demo with the command of the box."],
    "code": demo("SinkDemo"),
    "expect": "```text\nalignment  sink           updates written  duplicates  runs with wrong counts  emails sent\non         append         3318 (of 3000)   318         0 of 30                 135\non         transactional  3000 (of 3000)   0           0 of 30                 135\noff        append         3460 (of 3000)   460         23 of 30                150\noff        transactional  3075 (of 3000)   75          23 of 30                150\n(30 runs: 3,000 records, and 90 emails would be one per card per run)\n```"}},
  {"h": "Where the state lives sets the restart", "body": S4,
   "no_figure": "Three engines with the same three properties are a table: see the compare block of the lesson. No relation between them needs a drawing.",
   "refs": [{"title": "Mei and others: Disaggregated State Management in Apache Flink 2.0 (PVLDB 18, 2025)", "url": MEI, "kind": "read"},
            {"title": "Kafka 4.4 Streams configuration: num.standby.replicas", "url": KCFG, "kind": "docs"}],
   "try": {"title": "Size a restart on paper", "minutes": 3,
    "steps": ["Take an example task with 40 GB of state. Its changelog restores at 100 MB a second. Write the restore time.",
              "Add a standby that lags by 2 seconds, with 6,000 updates a second. Write the records that a failover replays.",
              "Write what the standby costs in disk and in reads on the brokers."],
    "expect": "40 GB at 100 MB a second is 400 seconds, almost 7 minutes, and the payments of that task wait. With the standby, the new owner replays about 2 seconds of updates: about 12,000 records. The standby costs a second copy of the 40 GB and a second reader of the changelog. These are example numbers for the calculation."}}
 ],
 "analogy": "Picture a clerk who counts the payments of each card from two café notebooks onto the whiteboard, with a bookmark in each notebook. A photo of the board with the two bookmarks is a checkpoint. To take it with no stop, the manager puts a coloured slip into each notebook. When the clerk reaches the slip in notebook A, she stops reading A until she reaches the slip in notebook B. Then the photo and the two bookmarks describe the same moment.\n\nThe picture breaks at the email. A letter that the clerk sends to a cardholder leaves the café, and no photo calls it back.",
 "in_your_world": "You meet this in each stream job that keeps counts, sums or windows: fraud rules, limits, dashboards of payments. Check that checkpoints are on and that the interval fits your latency. Look for calls inside the job to a mail service, a bank or a database that is not the sink. Each one repeats after a restore, so give it an idempotency key or move it to an outbox topic.",
 "mistake": "The usual mistake is to read exactly-once as a promise about each effect of the job. The engine promises it for its state and for a sink that takes part in the checkpoint. An email, an HTTP call or a write to another database inside the job runs again after each restore. Write the request as an output record, and let one consumer act on it with an idempotency key.",
 "compare": {
  "title": "Where the state lives, and what a restart reads",
  "head": ["Engine", "Main copy of the state", "What a restart reads"],
  "rows": [["Kafka Streams", "RocksDB on local disk, with a compacted changelog topic", "The changelog, or only its tail with a standby"],
           ["Flink 1.x", "RocksDB on local disk, copied to durable storage at each checkpoint", "The full checkpoint, downloaded back"],
           ["Flink 2.0 (ForSt)", "A remote distributed file system, with local disks as a cache", "Little: the main copy is already remote"]],
  "note": "Kafka Streams: Kafka 4.4 docs and the run of the lesson on Kafka Streams. Flink: the paper of Mei and others (PVLDB 18, 2025). Not measured here."
 },
 "worked": {
  "title": "Check a snapshot for consistency",
  "steps": [
   {"say": "Write the rule of the lab model: in a consistent snapshot, the records counted equal the sum of the source offsets.", "lang": "text",
    "code": "records counted == offset A + offset B"},
   {"say": "Check two snapshots of `SnapshotDemo`. Both obey the rule.", "lang": "text",
    "code": "checkpoint 1: [4, 5]  -> 9 records    4 + 5 = 9    consistent\ncheckpoint 2: [9, 7]  -> 16 records   9 + 7 = 16   consistent"},
   {"say": "Now take an example snapshot with alignment off. The counter read two records of input A after its barrier, so the count is 2 too high. A restore rewinds A to 9 and counts the two again.", "lang": "text",
    "code": "offsets [9, 7]  -> 18 records   9 + 7 = 16   two records counted twice after a restore"}
  ]
 },
 "lab": {
  "title": "Barrier snapshots, a crash and a restore",
  "minutes": 15,
  "needs": [],
  "files": [f"{SIM}/main/kotlin/sfz/stream/l07/Checkpointing.kt", f"{SIM}/main/kotlin/sfz/stream/l07/Dataflow.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.stream.l07.*'",
  "steps": [
   "Read `Dataflow.kt`, which is complete. Find where the job starts a checkpoint, completes one, and what a crash keeps.",
   "From the `labs` folder, run the tests. On the test Mac, all 9 failed on the `TODO`s in `Checkpointing.kt`.",
   "Write `CountingTask.canTake` and `onItem`: count a record, and save the snapshot when barrier n is in on each input.",
   "Write `TransactionalSink`: a barrier prepares the open transaction, and `onCheckpointComplete(id)` makes it visible.",
   "Run the tests until all 9 pass. Find the test that shows exactly-once state with duplicate output."
  ],
  "hints": [
   "`canTake` is one line: `!aligned || !seen[input]`.",
   "Save the snapshot before you return the barrier, and clear `seen` so the next checkpoint starts again.",
   "`prepared` is a sorted map from checkpoint id to updates. On completion, append each entry up to `id` and remove it."
  ],
  "done_when": "All 9 tests in `CheckpointingTest` pass."
 },
 "drill": {
  "title": "Barrier alignment from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write how an operator with two inputs handles a record, the first barrier n and the second barrier n. Then write one line each for the change with no alignment and with unaligned checkpoints.",
  "answer": {"lang": "kotlin", "src": DRILL}
 },
 "recap": [
  "A crash repeats the work since the last commit: 51 rows twice at a time, none with micro-batches, which make each row wait.",
  "Barriers split each stream, and an operator with two inputs waits for both before it saves, so the count equals the sum of the offsets.",
  "Skipping alignment made 152 of 178 snapshots wrong, and an unaligned checkpoint stays correct by saving the waiting records.",
  "The output needs a transactional or idempotent sink, and a side effect inside the job, such as an email, runs again on replay.",
  "The restart time follows where the state lives: a changelog, a downloaded checkpoint, or a remote main copy in Flink 2.0."
 ],
 "quiz": [
  {"q": "A record-at-a-time job commits its offset after each 100 payments and writes each row at once. It dies after the row of payment 950. How many rows does the table get for 1,000 payments?",
   "options": ["1,000, because the restart skips written rows", "950, because the crash lost 50",
               "1,051, because rows 900 to 950 come again", "1,100, because the last batch of 100 comes again"],
   "answer": 2,
   "why": "The last commit was at offset 900, so the job reads 900 to 999 again. Rows 900 to 950 were already written. On the test Mac, `MicroBatchDemo` gave 1,051 rows with 51 duplicates.",
   "from": "msg-07"},
  {"q": "A checkpoint saved the source offsets 9 and 7. How many records does the saved count of the counter hold, if the snapshot is consistent?",
   "options": ["16, the sum of the offsets", "9, the larger offset", "7, the smaller offset", "Any number, because the counter runs on"],
   "answer": 0,
   "why": "Alignment makes the counter save its state when barrier n arrived on each input, so it holds exactly the records before the two offsets. Checkpoint 2 of `SnapshotDemo` had `[9, 7]` and 16 records."},
  {"q": "A Flink job has heavy backpressure, and its aligned checkpoints time out. Which change keeps exactly-once state and makes checkpoints finish?",
   "options": ["Switch to at-least-once mode", "Turn on unaligned checkpoints",
               "Turn off checkpoints", "Make the checkpoint interval shorter"],
   "answer": 1,
   "why": "An unaligned checkpoint lets the barrier overtake the waiting records and saves them in the snapshot, so it does not wait behind them. At-least-once mode also stops the wait, but some records count twice after a restore: 23 of 30 runs in `AlignmentDemo`."},
  {"q": "A job with aligned checkpoints and a transactional Kafka sink calls the HTTP API of a bank for each card that reaches 10 payments. What happens after a crash?",
   "options": ["The call is aborted with the transaction", "The call waits for the checkpoint",
               "The bank refuses the second call", "The call can run a second time"],
   "answer": 3,
   "why": "The checkpoint covers the state and the sink. The call goes out from inside the job, and the replay after the restore makes it again. In `SinkDemo`, the emails were 135 with this setup, and 90 were due."},
  {"q": "Why does a Flink 2.0 job with the ForSt state backend restore faster than a Flink 1.x job with large RocksDB state?",
   "options": ["It keeps no state", "Its main copy of the state is remote, so a restore downloads little",
               "It replays the input instead of the state", "It skips checkpoints"],
   "answer": 1,
   "why": "The paper of Mei and others says that Flink 2.0 keeps the primary state on a remote file system, with local disks as a cache. The authors report up to 49 times faster recovery against Flink 1.20, on their workloads."}
 ],
 "terms": [
  {"term": "Effectively once", "plain": "The effect of each record shows once, also when the engine processes the record more than once."},
  {"term": "Micro-batch", "plain": "A small slice of the stream handled as one batch, whose output and end offset are saved together."},
  {"term": "Checkpoint", "plain": "A saved, consistent copy of the state of each operator and the offset of each source."},
  {"term": "Barrier", "plain": "A marker that a source puts into its stream, to split it into before and after a checkpoint."},
  {"term": "Alignment", "plain": "An operator blocks an input whose barrier came first, until the barrier arrives on each input."},
  {"term": "Unaligned checkpoint", "plain": "A checkpoint where the barrier overtakes the waiting records, which go into the snapshot."},
  {"term": "Transactional sink", "plain": "A sink that makes the output of a checkpoint visible only when the checkpoint is complete."},
  {"term": "Side effect", "plain": "An action of the job on the world that does not go through the sink, such as an email."}
 ],
 "explain_back": {
  "prompt": "A product manager reads \"exactly-once\" in the docs of the stream engine and asks why a customer got two fraud emails. Explain what the engine promised and what you change.",
  "answer": "The engine promises that each payment counts once in its state and in the output of a sink that takes part in the checkpoint. After a crash, it restores the last checkpoint and reads the payments since then a second time. The email goes out from inside the job, so the replay sends it again. I change the job to write an email request as an output record, and a separate sender acts on each request once, with an idempotency key."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the paper of Carbone and others (2015) for asynchronous barrier snapshotting. It shows how Flink handles cycles in the dataflow, which the lab model does not have.\n\nThe paper of Mei and others on Flink 2.0 explains the asynchronous execution of ForSt. The job works on other records while it waits for a slow remote read.\n\nThe lesson \"Streaming in Spark: Structured Streaming and watermarks\" opens the micro-batch engine of Spark, with its checkpoint folder and its sinks."
 },
 "sources": [
  {"title": "Flink 2.3: stateful stream processing", "url": FLINK},
  {"title": "Chandy and Lamport: Distributed Snapshots (1985)", "url": CL},
  {"title": "Carbone and others: Lightweight Asynchronous Snapshots for Distributed Dataflows (2015)", "url": ABS},
  {"title": "Mei and others: Disaggregated State Management in Apache Flink 2.0 (PVLDB 18, 2025)", "url": MEI},
  {"title": "Spark 4.3 Structured Streaming programming guide", "url": SPARK}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/stream07_stage.py)
from stream07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/stream-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
