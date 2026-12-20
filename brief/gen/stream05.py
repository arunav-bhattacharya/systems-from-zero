"""Lesson stream-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/stream05.py

The running example: the payments of a card company, keyed by account (`acct-1`, `acct-7`), folded into a table of
balances and counted in one-minute windows for a fraud alarm. Each number and each output in the text comes from a run
on the test Mac (Apple M2 Max, Kafka 4.4.0 in Docker, the kafka-streams 4.4 library) or from a source that the text
names. The runs are listed in brief/retrofit/stream-05.md. This lesson is a pairs lesson: each Java sample has its
Kotlin twin.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
K = "labs/kafka/src"
D = "https://kafka.apache.org/44/"
DSL = D + "streams/developer-guide/dsl-api/"
CFG = D + "streams/developer-guide/config-streams/"
ARCH = D + "streams/architecture/"
DESIGN = D + "design/design/"
KIP129 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-129%3A+Streams+Exactly-Once+Semantics"


def demo(name, args=None):
    """A Try-it demo in Java, with its Kotlin twin as `alt`, read from the lab files."""
    j, k = f"{K}/demo/java/sfz/stream/l05/demo/{name}.java", f"{K}/demo/kotlin/sfz/stream/l05/demo/{name}.kt"
    a = f" -Pargs={args}" if args else ""
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.stream.l05.demo.{name}{a}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :kafka:demo -Pmain=sfz.stream.l05.demo.{name}Kt{a}"}}


# ------------------------------------------------------------------ part 1
S0 = """Fold the stream of payments by account, and you get a table of balances. Kafka Streams does the fold for you, inside your own program. The box shows it in 3 minutes, with no Kafka running.

The payments app writes each card payment to the topic `payments`. The key is the account, and the value is the amount in cents. So `acct-1` with 10000 is a payment in of 100.00, and `acct-1` with -3000 is a debit of 30.00.

Kafka Streams is a library. You add it to your service, and it runs a loop for you: read the input topics, run your steps, write the output topics. You describe the steps as a topology: a graph from input topics to output topics.

Two types carry the model:

- A `KStream` is a stream of events. Two records with the key `acct-1` are two payments.
- A `KTable` is a table. Each record is the new value for its key, and it replaces the value before it.

`groupByKey` collects the records of each account. `aggregate` folds them into a table: start each account at 0, then add each payment. `toStream` turns each change of the table into a record again, for the topic `balances`. A table is a log folded down to one value per key, and the changes of a table are a log again.

The box runs `BalanceDemo` in `TopologyTestDriver`, a test tool that pushes records through a topology with no broker. On the test Mac, four payments for two accounts gave four records on `balances`, and the store held two rows: `acct-1=75.00` and `acct-2=50.00`.

Four updates for four payments is correct here, because the demo turns the record cache off. With the cache on, Kafka Streams can merge two updates of one key before it sends them.

Next action: run `BalanceDemo`, and count the output records before you read them."""


def fold(table):
    """The same four payments of the demo, as a stream (four events) or as a table (two rows)."""
    def draw(s, x, y):
        if table:
            s.card(x + 60, y + 30, 200, 44, "acct-1  75.00", "acc", sub="one row, last value")
            s.card(x + 60, y + 96, 200, 44, "acct-2  50.00", "lilac", sub="one row")
        else:
            for i, t in enumerate(["acct-1  +100.00", "acct-2  +50.00", "acct-1  -30.00", "acct-1  +5.00"]):
                s.card(x + 60, y + 4 + i * 40, 200, 32, t, "peach")
    return draw


L0 = ("Two versions of the same four payments. As a KStream: four events, acct-1 plus 100.00, acct-2 plus 50.00, "
      "acct-1 minus 30.00, acct-1 plus 5.00. As a KTable: two rows, acct-1 75.00 and acct-2 50.00.")
V0 = [("KStream: four events", fold(False)), ("KTable: two rows", fold(True))]
FIG0 = figure(
    "Four payments are four events, and two rows",
    "The four payments of `BalanceDemo`, read as a stream and read as a table.",
    compare(L0, 166, *V0), compare(L0, 166, *V0, wide=False),
    "Run of `BalanceDemo` on the test Mac: the store held `acct-1=75.00, acct-2=50.00` at the end.")

TRY0 = demo("BalanceDemo")

# ------------------------------------------------------------------ part 2 (the video "ktable-state" sits here)
S1 = """The table lives in a state store on the local disk of your service. Each write to it also goes to a changelog topic in Kafka. A lost disk costs time, not data.

The state store is RocksDB unless you choose another one. RocksDB is a key-value database that runs as a library inside your process. It keeps its files under the folder of `state.dir`. On the test Mac, `RestoreDemo` printed the folder `build/streams-state/balance-87011/0_0/rocksdb/balances`, with 10 files in it.

The changelog topic has the name `<application.id>-<store>-changelog`. The `application.id` is the name of your program, and it also names its consumer group. Kafka Streams creates the changelog with `cleanup.policy=compact`, and the demo read that setting back from the broker.

A task that finds no local store restores it first. It reads the changelog partition from the start into a new store. Only then does it read `payments` again, from its last committed offset. The Kafka docs describe this order in the page on the Streams architecture.

The box proves it on a real broker. Run 1 folds 1,000 payments for 10 accounts and stops. The demo deletes the local folder, and run 2 starts. On the test Mac, run 2 restored 1,000 records, not 10. The balances came back the same: `acct-0 = -3000` cents.

Why 1,000? Compaction keeps the last value of each key, but the Kafka docs say that "the active segment will not be compacted". This changelog is young, so each update is still in its active segment. The restore time grows with the changelog.

`num.standby.replicas` shortens that wait. A standby task on another instance reads the changelog all the time, so it keeps a warm copy. The default is 0, and n standbys need n + 1 instances.

Next action: start Kafka, and run `RestoreDemo` from the box."""


def fig1(wide):
    return sequence(
        "Sequence with four parties: a payment arrives at the task, the task writes acct-1 = 75.00 to the local store and "
        "the same value to the changelog topic. The disk is lost. The new task replays the changelog into a new store, "
        "and only then reads payments from its committed offset.",
        [(("payments", "payments"), "peach"), ("Task", "mint"), (("Local store", "Store"), "butter"),
         (("Changelog", "Log"), "lilac")],
        [("call", 0, 1, "acct-1 +5.00"), ("call", 1, 2, ("acct-1 = 75.00", "75.00")),
         ("call", 1, 3, ("acct-1 = 75.00", "75.00")), ("note", 2, "disk lost", "stone"),
         ("call*", 3, 2, ("replay from offset 0", "replay")),
         ("call", 1, 0, ("read from the committed offset", "read on"))], wide=wide)


FIG1 = figure(
    "Disk lost: the task replays the changelog",
    "The messages of one task, from the top to the bottom. The store is on local disk, and the changelog is in Kafka.",
    fig1(True), fig1(False),
    "The order of `RestoreDemo` run 2 on the test Mac: `restored 1000 records`, then the payments. Source: Kafka 4.4 docs, Streams architecture.")

KAFKA_UP = "docker compose -f env/kafka.yml up -d --wait"

# ------------------------------------------------------------------ part 3
S2 = """Key the input by the key that you add up on. Then each record of one account is in one partition, and one task sees them all.

Kafka Streams splits the work into tasks. The docs say that it "creates a fixed number of tasks based on the input stream partitions". Each task owns its input partition, its part of each store, and the same partition of each changelog. That is the `0_0` in the folder of the box above. Several instances of your program share the tasks, as a consumer group shares partitions.

`groupByKey` keeps the key that the payments app chose, so nothing moves. Now group by something else, for example the first four letters of the account. The docs say that `groupBy` "always causes data re-partitioning". Kafka Streams writes each record to an internal topic under the new key, and then reads it back in a second sub-topology.

On the test Mac, the box changed one line of `BalanceDemo`. The topology then had two sub-topologies and the topic `balances-repartition`. Each record now costs one more write and one more read through the broker.

A `KTable` is split like its topic, so a task holds only the rows of its own partition. A `GlobalKTable` is the other choice. The DSL docs say that each instance gets the rows of "all the partitions of the input topic". It fits a small table that each payment looks up, such as the categories of shops. The lesson "Stream joins and complex event processing" uses it.

The lab test `grouping by the existing key needs no repartition topic` checks your topology for this.

Next action: change the group line of `BalanceDemo` as the box says, and find the new topic."""


def keys(regroup):
    def draw(s, x, y):
        s.card(x + 10, y + 10, 140, 46, "payments", "peach", sub="keyed by account")
        s.card(x + 170, y + 10, 140, 46, "Task 0_0", "mint", sub="aggregate")
        if regroup:
            s.card(x + 70, y + 96, 180, 46, "repartition topic", "acc", sub="new key, via broker")
            s.line(x + 80, y + 60, x + 112, y + 92, "ln", True)
            s.line(x + 208, y + 92, x + 240, y + 62, "ln", True)
        else:
            s.line(x + 152, y + 33, x + 166, y + 33, "ln", True)
            s.card(x + 80, y + 96, 160, 46, "no extra topic", "stone", sub="same key, same task")
    return draw


L2 = ("Two versions of one topology. With groupByKey, the records go from payments straight to task 0_0. With groupBy on a "
      "new key, each record first goes to a repartition topic on the broker and then to the task.")
V2 = [("groupByKey()", keys(False)), ("groupBy(new key)", keys(True))]
FIG2 = figure(
    "A new grouping key adds a trip through a topic",
    "Where the records of one partition go before the aggregate. A card is a topic or a task.",
    compare(L2, 150, *V2), compare(L2, 150, *V2, wide=False),
    "From `topology.describe()` of `BalanceDemo` on the test Mac, before and after the change of one line.")

TRY2 = {"lang": "kotlin", "title": "BalanceDemo.kt, the group line",
        "src": "import org.apache.kafka.streams.kstream.Grouped\n\n"
               "// replace .groupByKey() with this line\n"
               "    .groupBy({ account, _ -> account.take(4) }, Grouped.with(Serdes.String(), Serdes.Long()))\n",
        "alt": {"lang": "java", "title": "BalanceDemo.java, the group line",
                "src": "import org.apache.kafka.streams.kstream.Grouped;\n\n"
                       "// replace .groupByKey() with this line\n"
                       "        .groupBy((account, amount) -> account.substring(0, 4), Grouped.with(Serdes.String(), Serdes.Long()))\n"}}

# ------------------------------------------------------------------ part 4
S3 = """A window stays open until stream time passes its end plus the grace period. Stream time is the largest timestamp that the task saw. Kafka Streams has no watermark object: stream time minus the grace does that job.

The company wants an alarm when one account has more than 3 debits in one minute. A stolen card is often used several times fast. So the rule counts debits per account in tumbling windows of one minute, with a grace of 30 seconds. The docs say a tumbling window is aligned to the epoch, with an inclusive start and an exclusive end.

The window from 10:00 to 10:01 takes records until stream time reaches 10:01:30. Then it closes. A later record for it is dropped and counted in the metric `dropped-records-total`.

The box pushes eight debits through the rule. On the test Mac:

1. Debits 1 to 4 of `acct-7` gave counts 1 to 4. Debit 4 raised `ALERT 4 debits in 2026-11-07T10:00:00Z/2026-11-07T10:01:00Z`.
2. Debit 5 of `acct-3` at 10:01:10 moved stream time to 10:01:10.
3. Debit 6 of `acct-7`, stamped 10:00:50, came late but inside the grace. It counted, and it raised a second alert with count 5.
4. Debit 7 of `acct-3` moved stream time to 10:01:45.
5. Debit 8 of `acct-7`, stamped 10:00:58, was dropped, and `dropped-records-total = 1.0`.

Look at step 4. A debit of `acct-3` closed the window of `acct-7`. Stream time belongs to the task, not to the key. A task that gets no records has a stream time that stops, so its last windows never close.

The count is a table, so it emits an update for each debit. `suppress(untilWindowCloses(...))` emits only the final count of each window, after the grace. That is too late to stop a stolen card.

Next action: run `WindowDemo`, and write counted or dropped for debits 6 and 8 before you read the output."""


def fig3(wide):
    return sequence(
        "Sequence with three parties. Debit 6 of acct-7 stamped 10:00:50 reaches the task at stream time 10:01:10, and the "
        "window 10:00 to 10:01 counts it: 5, with an alert. Debit 7 of acct-3 at 10:01:45 moves stream time past 10:01:30, "
        "and the window closes. Debit 8 of acct-7 stamped 10:00:58 arrives and is dropped.",
        [(("Debits in", "Debits"), "peach"), (("Task, stream time", "Task"), "mint"),
         (("Window 10:00 to 10:01", "Window"), "butter")],
        [("call", 0, 1, ("#6 acct-7 at 10:00:50", "#6 at 10:00:50")),
         ("note", 1, ("stream time 10:01:10", "10:01:10"), "stone"),
         ("call", 1, 2, ("count 5, alert", "count 5")),
         ("call", 0, 1, ("#7 acct-3 at 10:01:45", "#7 at 10:01:45")),
         ("note", 2, "closed", "stone", ("10:01:45 is past 10:01:30", "past 10:01:30")),
         ("call", 0, 1, ("#8 acct-7 at 10:00:58", "#8 at 10:00:58")),
         ("note", 1, "dropped", "acc", ("dropped-records-total 1", "metric 1"))], wide=wide)


FIG3 = figure(
    "A debit of acct-3 closes the window of acct-7",
    "Debits 6 to 8 of `WindowDemo`, from the top to the bottom. Window of one minute, grace of 30 seconds.",
    fig3(True), fig3(False),
    "Run of `WindowDemo` on the test Mac, Java and Kotlin: the same eight lines in each run.")

TRY3 = demo("WindowDemo")

# ------------------------------------------------------------------ part 5
S4 = """Set `processing.guarantee=exactly_once_v2` for a table of money. Then the store updates, the output records and the input offsets of one commit commit together, or not at all.

The default is `at_least_once`, and the task commits its offsets every 30 seconds (`commit.interval.ms`). Updates reach the changelog before that commit. KIP-129 gives the risk: after a failure, a restart "may result not only in duplicates but in incorrect results". Here, a restored store already has the updates of the lost seconds. The task then reads the same payments again from the old offset, and adds them a second time. This double count is from the KIP, not from a run here: `TopologyTestDriver` never crashes, so the tests cannot show it.

With `exactly_once_v2`, each stream thread writes through a transactional producer. KIP-129 lists what goes into one transaction: the output records, the changelog writes, and the new consumer offsets. A crash aborts the open transaction, and a restore reads only committed records. The commit interval drops to 100 ms. A program that reads `balances` needs `isolation.level=read_committed`.

The box runs `RestoreDemo` with `eos`. On the test Mac, run 2 restored the same 1,000 records, but from offsets 0 to 1001, not 0 to 1000. The extra offset is a commit marker of the transaction. `kafka-transactions.sh list` showed one transactional id for each run of the program.

The guarantee covers what the program writes to Kafka, and nothing else. A call to a bank from inside the topology can still run twice. The docs also say that exactly-once needs at least three brokers by default. The single broker of `env/kafka.yml` lowers the settings of the transaction log to 1.

Next action: run `RestoreDemo eos`, and compare the restore line with your first run."""


def fig4(wide):
    return sequence(
        "Sequence with four parties: the task sends the new balance to the changelog and to the balances topic, and the "
        "new input offset to the offsets topic, all inside one transaction. Then it commits the transaction, and a commit "
        "marker goes to each partition. A crash before the commit aborts all three writes.",
        [("Task", "mint"), (("Changelog", "Log"), "lilac"), (("balances", "balances"), "sky"),
         (("Offsets", "Offsets"), "stone")],
        [("note", 0, ("open transaction", "open txn"), "stone"),
         ("call", 0, 1, ("acct-0 = -3000", "-3000")), ("call", 0, 2, ("acct-0 = -3000", "-3000")),
         ("call", 0, 3, ("payments offset 1000", "offset")),
         ("note", 0, "commit", "acc", ("one marker in each partition", "marker in each")),
         ("note", 0, ("crash before commit: all aborted", "crash: all aborted"), "stone")], wide=wide)


FIG4 = figure(
    "Store, output and offsets commit as one",
    "The writes of one commit with `exactly_once_v2`, from the top to the bottom.",
    fig4(True), fig4(False),
    "The three writes come from KIP-129. The marker is measured: the eos changelog ended at offset 1001 after 1,000 updates.")

TRY4 = {"lang": "bash", "title": "from the labs folder",
        "src": "./gradlew :kafka:demo -Pmain=sfz.stream.l05.demo.RestoreDemo -Pargs=eos\n"
               "docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-transactions.sh --bootstrap-server localhost:9092 list\n"
               "docker compose -f env/kafka.yml down -v\n"}

# ------------------------------------------------------------------ the record
BAL_J = """StreamsBuilder builder = new StreamsBuilder();
builder.stream("payments", Consumed.with(Serdes.String(), Serdes.Long()))   // KStream: one record per payment
        .groupByKey()                                                        // already keyed by account
        .aggregate(() -> 0L, (account, amount, balance) -> balance + amount, // the fold: start at 0, add
                Materialized.<String, Long, KeyValueStore<Bytes, byte[]>>as("balances")
                        .withKeySerde(Serdes.String()).withValueSerde(Serdes.Long()))
        .toStream()                                                          // KTable -> its changes
        .to("balances", Produced.with(Serdes.String(), Serdes.Long()));"""
BAL_K = """val builder = StreamsBuilder()
builder.stream("payments", Consumed.with(Serdes.String(), Serdes.Long()))      // KStream: one record per payment
    .groupByKey()                                                           // already keyed by account
    .aggregate({ 0L }, { _, amount, balance -> balance + amount },          // the fold: start at 0, add
        Materialized.`as`<String, Long, KeyValueStore<Bytes, ByteArray>>("balances")
            .withKeySerde(Serdes.String()).withValueSerde(Serdes.Long()))
    .toStream()                                                             // KTable -> its changes
    .to("balances", Produced.with(Serdes.String(), Serdes.Long()))"""
DRILL_J = """builder.stream("payments", Consumed.with(Serdes.String(), Serdes.Long()))
        .filter((account, amount) -> amount < 0)                                      // debits only
        .groupByKey()
        .windowedBy(TimeWindows.ofSizeAndGrace(Duration.ofMinutes(1), Duration.ofSeconds(30)))
        .count()                                                                      // KTable<Windowed<String>, Long>
        .toStream((window, count) -> window.key())                                    // the plain account id
        .filter((account, count) -> count > 3)                                        // more than 3 a minute
        .to("fraud-alerts", Produced.with(Serdes.String(), Serdes.Long()));

// 10:00:59 at stream time 10:01:25: counted. The window [10:00, 10:01) stays open until 10:01:30.
// 10:00:10 at stream time 10:01:31: dropped, and counted in dropped-records-total."""
DRILL_K = """builder.stream("payments", Consumed.with(Serdes.String(), Serdes.Long()))
    .filter { _, amount -> amount < 0 }                                             // debits only
    .groupByKey()
    .windowedBy(TimeWindows.ofSizeAndGrace(Duration.ofMinutes(1), Duration.ofSeconds(30)))
    .count()                                                                        // KTable<Windowed<String>, Long>
    .toStream { window, _ -> window.key() }                                         // the plain account id
    .filter { _, count -> count > 3 }                                               // more than 3 a minute
    .to("fraud-alerts", Produced.with(Serdes.String(), Serdes.Long()))

// 10:00:59 at stream time 10:01:25: counted. The window [10:00, 10:01) stays open until 10:01:30.
// 10:00:10 at stream time 10:01:31: dropped, and counted in dropped-records-total."""

RESTORE_EXPECT = ("On the test Mac, in about 5 seconds:\n\n```text\nrun 1: restoring store 'balances' from balance-87011-balances-changelog-0, offsets 0 to 0\n"
                  "run 1: restored 0 records\nrun 1: 10 accounts in the store, acct-0 = -3000 cents, acct-1 = -1000 cents\n"
                  "changelog topic balance-87011-balances-changelog has cleanup.policy=compact\n"
                  "local store: build/streams-state/balance-87011/0_0/rocksdb/balances, 10 files\n"
                  "deleted build/streams-state/balance-87011: the local copy is gone\n"
                  "run 2: restoring store 'balances' from balance-87011-balances-changelog-0, offsets 0 to 1000\n"
                  "run 2: restored 1000 records\nrun 2: 10 accounts in the store, acct-0 = -3000 cents, acct-1 = -1000 cents\n```\n\n"
                  "Three Kotlin runs took 4.9 to 6.9 seconds, and the Java run printed the same lines. The number in the names "
                  "changes in each run. The time changes with the load of your computer.")

L = {
 "id": "stream-05",
 "format": 2,
 "title": "Kafka Streams: tables, state and windows",
 "minutes": 60,
 "goal": "By the end, you can fold a stream of payments into a Kafka Streams table, and bring the table back after a lost disk. You can also read when a window closes, and say why a table of money needs exactly_once_v2.",
 "before": [
  {"id": "msg-07", "idea": "A consumer commits its offset after it handles records, so after a crash it reads again from the last commit."},
  {"id": "msg-10", "idea": "A Kafka transaction makes output records and consumer offsets visible together, or not at all."},
  {"id": "stream-04", "idea": "A window closes when the watermark passes its end, and a record for a closed window is late."}
 ],
 "warmup": {
  "q": "A Kafka Streams program folds 1,000 payments for 10 accounts into a store, with its compacted changelog. Then its local store is deleted, and it starts again. How many changelog records does it restore?",
  "options": ["10, one for each account, because the changelog is compacted",
              "0, because it reads all 1,000 payments again",
              "1,000, one for each update",
              "20, because compaction keeps two values of each key"],
  "answer": 2,
  "why": "On the test Mac, `RestoreDemo` run 2 printed `restored 1000 records`. Compaction never touches the active segment, and a young changelog is all active segment. The restore reads the changelog, not the payments."
 },
 "sections": [
  {"h": "A table is a stream folded by key", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kafka 4.4 Streams DSL: KStream, KTable and aggregations", "url": DSL, "kind": "docs"}],
   "try": {"title": "Fold four payments into a table", "minutes": 3,
    "steps": ["Read `BalanceDemo` in the box. It needs no Kafka: `TopologyTestDriver` runs the topology inside the demo.",
              "Write how many records you expect on `balances`, and how many rows in the store.",
              "From the `labs` folder, run the demo with the command of the box."],
    "code": TRY0,
    "expect": "After the topology description:\n\n```text\npayment acct-1  +100.00  ->  balances: acct-1 = 100.00\npayment acct-2   +50.00  ->  balances: acct-2 = 50.00\npayment acct-1   -30.00  ->  balances: acct-1 = 70.00\npayment acct-1    +5.00  ->  balances: acct-1 = 75.00\nchangelog topic balance-demo-balances-changelog: acct-1=100.00, acct-2=50.00, acct-1=70.00, acct-1=75.00\nstore 'balances': acct-1=75.00, acct-2=50.00\n```\n\nFour records on `balances` and on the changelog, and two rows in the store. The Java and the Kotlin demo printed the same lines on the test Mac."}},
  {"h": "The store is local, the changelog is not", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kafka 4.4 Streams architecture: state and fault tolerance", "url": ARCH, "kind": "docs"},
            {"title": "Kafka 4.4 design: log compaction", "url": DESIGN, "kind": "docs"},
            {"title": "Kafka 4.4 Streams configuration", "url": CFG, "kind": "docs"}],
   "try": {"title": "Lose the store and get it back", "minutes": 5,
    "steps": [f"From the `labs` folder, start Kafka: `{KAFKA_UP}`.",
              "Write how many records run 2 will restore: 10, or 1,000.",
              "Run `RestoreDemo` with the command of the box. It runs the program two times and deletes the local folder between the runs."],
    "code": demo("RestoreDemo"),
    "expect": RESTORE_EXPECT}},
  {"h": "Key the input by what you add up", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kafka 4.4 Streams DSL: groupBy and repartitioning, GlobalKTable", "url": DSL, "kind": "docs"}],
   "try": {"title": "Make Kafka Streams repartition", "minutes": 3,
    "steps": ["In `BalanceDemo`, add the import of the box, and replace `.groupByKey()` with the line of the box.",
              "Run `BalanceDemo` again, and read the topology description at the top.",
              "Put `.groupByKey()` back, and delete the import."],
    "code": TRY2,
    "expect": "The description now has two sub-topologies:\n\n```text\n    Sink: balances-repartition-sink (topic: balances-repartition)\n      <-- balances-repartition-filter\n\n  Sub-topology: 1\n    Source: balances-repartition-source (topics: [balances-repartition])\n      --> KSTREAM-AGGREGATE-0000000002\n```\n\nEach account now has the key `acct`, so the store holds one row: `acct=125.00`. The Java and the Kotlin change printed the same lines on the test Mac."}},
  {"h": "Stream time closes a window", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4 Streams DSL: windowing", "url": DSL, "kind": "docs"}],
   "try": {"title": "Watch stream time close a window", "minutes": 4,
    "steps": ["Read the eight debits in `WindowDemo`. Debits 6 and 8 arrive late.",
              "For each of the two, write the stream time when it arrives, and counted or dropped.",
              "Run the demo with the command of the box, and compare."],
    "code": TRY3,
    "expect": "```text\n#  account  event time  stream time  window       count\n1  acct-7   10:00:05    10:00:05     10:00-10:01  1\n2  acct-7   10:00:20    10:00:20     10:00-10:01  2\n3  acct-7   10:00:40    10:00:40     10:00-10:01  3\n4  acct-7   10:00:55    10:00:55     10:00-10:01  4  ALERT 4 debits in 2026-11-07T10:00:00Z/2026-11-07T10:01:00Z\n5  acct-3   10:01:10    10:01:10     10:01-10:02  1\n6  acct-7   10:00:50    10:01:10     10:00-10:01  5  ALERT 5 debits in 2026-11-07T10:00:00Z/2026-11-07T10:01:00Z\n7  acct-3   10:01:45    10:01:45     10:01-10:02  2\n8  acct-7   10:00:58    10:01:45     10:00-10:01  5  dropped: the window closed at 10:01:30\ndropped-records-total = 1.0\n```\n\nBefore line 8, Kafka Streams also logs a warning: `Skipping record for expired window`."}},
  {"h": "Exactly-once for a table of money", "body": S4, "figure": FIG4,
   "refs": [{"title": "KIP-129: Streams Exactly-Once Semantics", "url": KIP129, "kind": "read"},
            {"title": "Kafka 4.4 Streams configuration: processing.guarantee, commit.interval.ms", "url": CFG, "kind": "docs"}],
   "try": {"title": "Run the balance program exactly-once", "minutes": 4,
    "steps": ["Keep Kafka from the box above. Run the first line of this box.",
              "Compare the restore line of run 2 with your first run.",
              "List the transactions with the second line. Then stop Kafka with the last line."],
    "code": TRY4,
    "expect": "```text\nrun 2: restoring store 'balances' from balance-22923-balances-changelog-0, offsets 0 to 1001\nrun 2: restored 1000 records\n\nTransactionalId                                       Coordinator  ProducerId  TransactionState\nbalance-22923-805d8940-1dde-4eb6-a1d9-5d1cabb54d5c-1  1            20          Empty\nbalance-22923-e91c9af4-49de-4b2e-93c1-a36988731114-1  1            19          CompleteCommit\n```\n\nThree runs on the test Mac each ended at offset 1001, and each run of the program left one transactional id. The list also shows the ids of earlier runs. Your names and ids are different."}}
 ],
 "analogy": "Picture the café whiteboard by the till, now with the tab of each regular. The owner adds each sale to the right tab: that is the fold into a table. Before she changes a tab, she writes the new total in the notebook by the door. If somebody wipes the board, she copies the totals back from the notebook.\n\nThe board is the state store, and the notebook is the changelog. The picture breaks at scale. Each task has its own part of the board. A young notebook still holds each old total, so the copy reads 1,000 lines for 10 tabs.",
 "in_your_world": "You meet this in each service that keeps a running total of events: balances, limits per card, counts for a fraud rule. Look for a `HashMap` that a consumer fills from a topic. It is empty after each restart. In a Kafka Streams service, list the topics that end in `-changelog` and `-repartition`: each one is a store or a regroup of your topology. For money, check that `processing.guarantee` is `exactly_once_v2`, and that each reader of the output uses `read_committed`.",
 "mistake": "The usual mistake is a fraud rule that waits for the final count of a window with `suppress(untilWindowCloses(...))`. The alert then comes after the window end plus the grace, at least 30 seconds after the fourth debit. A second mistake is a quiet partition: its stream time stops, so its last window never closes. Emit each update for alarms, and keep `suppress` for reports.",
 "compare": {
  "title": "The balance topology in Java and Kotlin",
  "java": {"title": "Java", "src": BAL_J},
  "kotlin": {"title": "Kotlin", "src": BAL_K},
  "note": "The same four calls. Java writes the store type in angle brackets in `Materialized.<String, Long, KeyValueStore<Bytes, byte[]>>as(...)`, because the compiler cannot infer it from the name alone. Kotlin puts `as` in backticks, because `as` is a keyword in Kotlin, and it passes lambdas where Java passes an `Initializer` and an `Aggregator`. On the test Mac, the two demos printed the same output."
 },
 "worked": {
  "title": "Decide counted or dropped for three late debits",
  "steps": [
   {"say": "Write the rule: windows of one minute, a grace of 30 seconds. The window from 10:00 to 10:01 closes when stream time reaches 10:01:30.",
    "lang": "java", "code": "TimeWindows.ofSizeAndGrace(Duration.ofMinutes(1), Duration.ofSeconds(30))",
    "alt_lang": "kotlin", "alt_code": "TimeWindows.ofSizeAndGrace(Duration.ofMinutes(1), Duration.ofSeconds(30))"},
   {"say": "Track stream time in arrival order. It is the largest timestamp so far, from any account of the task.", "lang": "text",
    "code": "arrival  account  stamp     stream time after\n1        acct-7   10:00:20  10:00:20\n2        acct-3   10:01:20  10:01:20\n3        acct-7   10:00:40  10:01:20\n4        acct-3   10:01:35  10:01:35\n5        acct-7   10:00:59  10:01:35"},
   {"say": "Decide each late debit by the stream time before it arrives. Arrival 3 comes at 10:01:20, before 10:01:30, so it counts. Arrival 5 comes at 10:01:35, so it is dropped.", "lang": "text",
    "code": "arrival 3  stamp 10:00:40  stream time 10:01:20 < 10:01:30  counted\narrival 5  stamp 10:00:59  stream time 10:01:35 > 10:01:30  dropped, dropped-records-total + 1"},
   {"say": "Check it against `WindowDemo`: debit 6 at stream time 10:01:10 counted, and debit 8 at stream time 10:01:45 was dropped. The wall clock plays no part.", "lang": "", "code": ""}
  ]
 },
 "lab": {
  "title": "Build a balance table and a windowed fraud rule",
  "minutes": 15,
  "needs": [],
  "files": [f"{K}/main/kotlin/sfz/stream/l05/BalanceTopology.kt", f"{K}/main/java/sfz/stream/l05/FraudRule.java"],
  "run": "./gradlew :kafka:test --tests 'sfz.stream.l05.*'",
  "steps": [
   "From the `labs` folder, run the tests. On the test Mac, all 13 failed. They need no Kafka: each test drives your topology in `TopologyTestDriver`.",
   "In `BalanceTopology.kt`, build the table: `PAYMENTS`, `groupByKey`, `aggregate` from 0 into `STORE`, each update to `BALANCES`.",
   "Also send each update below zero to `OVERDRAFTS`. Run the 6 tests of `BalanceTopologyTest`.",
   "In `FraudRule.java`, count debits in `TimeWindows.ofSizeAndGrace(window, grace)` into `STORE`, and send each count above `limit` to `ALERTS`. Run all 13 tests."
  ],
  "hints": [
   "In Java, `Materialized.<String, Long, WindowStore<Bytes, byte[]>>as(STORE)` names a windowed store. In Kotlin, `` Materialized.`as`<String, Long, KeyValueStore<Bytes, ByteArray>>(STORE) `` names the balance store.",
   "The key of a windowed count is a `Windowed<String>`: `w.key()` is the account, and `w.window().startTime()` prints `2026-11-07T10:00:00Z`.",
   "If a late-record test fails, check that you used `ofSizeAndGrace` and not `ofSizeWithNoGrace`."
  ],
  "done_when": "All 13 tests in `BalanceTopologyTest` and `FraudRuleTest` pass."
 },
 "drill": {
  "title": "The fraud window from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write a topology that counts debits per account in one-minute tumbling windows with 30 seconds of grace, and sends counts above 3 to `fraud-alerts`. Then answer: stream time is 10:01:25, and a debit stamped 10:00:59 arrives. Counted? A debit stamped 10:00:10 arrives at stream time 10:01:31. Counted?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "A `KStream` holds events and a `KTable` holds the last value of each key; four payments gave four updates and two rows.",
  "The table lives in a local RocksDB store with a compacted changelog, and a lost store came back from 1,000 changelog records.",
  "Key the input by what you add up, because `groupBy` on a new key sends each record through a repartition topic.",
  "A window closes when stream time passes its end plus the grace, and one account can close the window of another.",
  "At-least-once can count a payment twice after a crash; `exactly_once_v2` commits the store updates, the output and the offsets as one."
 ],
 "quiz": [
  {"q": "The changelog of the `balances` store is compacted, and the store holds 10 accounts. A new instance restores it and reads 1,000 records. Why?",
   "options": ["Compaction only removes keys with a null value", "The active segment is never compacted, and it holds all updates",
               "The restore also reads the `payments` topic again", "RocksDB needs each old value of a key to rebuild"],
   "answer": 1,
   "why": "The Kafka docs say that the active segment will not be compacted. A young changelog is one active segment, so it still holds each update. The restore reads only the changelog, and the last value of each key wins.",
   "from": "msg-03"},
  {"q": "A rule counts debits in one-minute windows with 30 seconds of grace. One task gets debits stamped 10:00:20, then 10:01:40 (another account), then 10:00:50. What happens to the last one?",
   "options": ["Counted, because it came 30 seconds after the first by the wall clock", "Counted, because each account has its own stream time",
               "Dropped, because stream time is 10:01:40, past 10:01:30", "Dropped, because a tumbling window refuses records out of order"],
   "answer": 2,
   "why": "Stream time is the largest timestamp of the task from any key: 10:01:40. The window from 10:00 to 10:01 closed at 10:01:30. In `WindowDemo`, a debit of `acct-3` closed the window of `acct-7` the same way."},
  {"q": "A topology runs `payments.groupBy((account, amount) -> shopOf(account)).count()`, and `payments` is keyed by account. What does Kafka Streams add?",
   "options": ["A repartition topic, so each shop meets in one task", "Nothing, because grouping happens inside each task",
               "A refusal to start, because the key changed", "A second store that keeps the counts in memory"],
   "answer": 0,
   "why": "The docs say that `groupBy` always repartitions. Each record goes through an internal topic under its new key, so all records of one shop reach one task. On the test Mac, the changed `BalanceDemo` showed the topic `balances-repartition` in a second sub-topology."},
  {"q": "A balance service runs with the default `at_least_once`. An instance dies 20 seconds after its last commit, and another instance takes its task. What is the risk?",
   "options": ["The balances of the 20 seconds are lost", "The store cannot restore, because the changelog is not committed",
               "Nothing, because the changelog is compacted", "The 20 seconds of payments are added a second time"],
   "answer": 3,
   "why": "The store updates reached the changelog before the offset commit. The new owner restores them, then reads the same payments again from the old offset. KIP-129 names this risk. `exactly_once_v2` puts the changelog writes and the offsets in one transaction."},
  {"q": "With `exactly_once_v2`, the topology calls the HTTP API of a bank for each payment. The instance crashes before its commit. What happens to the call?",
   "options": ["Kafka aborts the call with the transaction", "The call can run a second time after the restart",
               "The call runs only after the commit", "The transaction coordinator sends a refund"],
   "answer": 1,
   "why": "The transaction covers only writes to Kafka: output records, changelog writes and offsets. After the abort, the task reads the payment again and calls the bank again. Make the call idempotent with a key, or move it out of the topology."}
 ],
 "terms": [
  {"term": "Topology", "plain": "The graph of steps from input topics to output topics that you give to Kafka Streams."},
  {"term": "KStream and KTable", "plain": "A stream of events, and a table of the last value of each key."},
  {"term": "State store", "plain": "A key-value store on local disk, RocksDB by default, that holds a table or windows for one task."},
  {"term": "Changelog topic", "plain": "A compacted topic that gets each write to a state store, so a lost store can come back."},
  {"term": "Task", "plain": "The unit of work of Kafka Streams: one input partition with its part of each store."},
  {"term": "Repartition topic", "plain": "An internal topic that moves each record to the task of its new key after `groupBy`."},
  {"term": "Stream time", "plain": "The largest record timestamp that a task saw. It never goes back."},
  {"term": "Grace period", "plain": "How long, in stream time, a window still takes records after its end."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Kafka Streams keeps its numbers in memory, so a crash loses them. We keep the balances in a database instead.\" Explain where the numbers live, what a crash or a lost disk does, and what you set for balances.",
  "answer": "The numbers live in a RocksDB store on the local disk, one part for each task, and each write also goes to a compacted changelog topic in Kafka. After a crash or a lost disk, the next owner of the task restores the store from the changelog, and then reads the payments from the last committed offset. A lost disk costs restore time, not data: in the demo, 1,000 changelog records for 10 accounts. For balances I set `exactly_once_v2`, so the changelog writes, the output and the offsets commit together, and each reader uses `read_committed`."
 },
 "deeper": {
  "minutes": 10,
  "body": "Interactive queries read a store from outside the topology. `RestoreDemo` does it with `streams.store(StoreQueryParameters.fromNameAndType(...))`. Each instance holds only the keys of its own tasks. A service finds the instance of a key with `queryMetadataForKey`, and forwards the question.\n\nSliding windows make a window around each record, not on a fixed grid. The DSL docs say that both ends of a sliding window are inclusive. So \"more than 3 debits in any 60 seconds\" catches 10:00:50 and 10:01:05 together, which two tumbling windows split.\n\nThe lesson \"Fault tolerance in stream processing: checkpoints and exactly-once\" compares this design with the checkpoints of Flink."
 },
 "sources": [
  {"title": "Kafka 4.4 Streams DSL", "url": DSL},
  {"title": "Kafka 4.4 Streams architecture", "url": ARCH},
  {"title": "Kafka 4.4 Streams configuration", "url": CFG},
  {"title": "Kafka 4.4 design: log compaction", "url": DESIGN},
  {"title": "KIP-129: Streams Exactly-Once Semantics", "url": KIP129}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/stream05_stage.py)
from stream05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/stream-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
