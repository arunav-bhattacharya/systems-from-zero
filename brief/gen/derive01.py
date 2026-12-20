"""Lesson derive-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/derive01.py

The running example: the payments company of the course. One card payment is one row in PostgreSQL (the system of
record), and a search index, a cache, fraud features and a warehouse table are derived from it through a log. The
takings table v1 (`DailyGross`) moves to v2 (`DailyNet`) by a replay of the log. The data of the demos and the lab
(labs/sim/src/*/kotlin/sfz/derive/l01). Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/derive-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/derive/l01/demo/"
MARZ = "https://nathanmarz.com/blog/how-to-beat-the-cap-theorem.html"
KREPS = "https://www.oreilly.com/radar/questioning-the-lambda-architecture/"
PGLD = "https://www.postgresql.org/docs/18/logicaldecoding-example.html"
KCONF = "https://kafka.apache.org/documentation/#topicconfigs_retention.ms"

# ------------------------------------------------------------------ part 1
S0 = """Write each payment one time, to one system of record, and let each other store copy it from a log of changes. Then a store that is down falls behind, and no payment fails.

The example of this lesson is the payments company of this course. A card payment is one row in PostgreSQL. Within seconds, four more stores hold a copy:

1. A search index, for support staff who look up a card.
2. A cache with the balance of each shop, for the dashboard of the owner.
3. The fraud features: the spend of each card in the last hour.
4. A warehouse table, for finance.

PostgreSQL is the system of record: the place where a fact is written first, and the place that wins when two stores disagree. The four other stores hold derived data. You can delete a derived store and build it again from the record.

Why not let the payment code write all five? That is a dual write. The lesson "Two systems, one truth" showed its two faults. Two updates can reach two stores in different orders. A crash between two writes leaves one store without the change. No error tells you.

Change data capture (CDC) removes the second write. A CDC program reads each committed change from the write-ahead log of the database and appends it to a log, for example a Kafka topic. Each derived store has a consumer that applies the changes in log order. On the test Mac, PostgreSQL 18.7 with logical decoding (the plugin `test_decoding`) gave these lines for one payment that was captured and then refunded:

```text
BEGIN 857
table public.payments: INSERT: id[text]:'pay-77' merchant[text]:'m-cafe' cents[bigint]:4780 status[text]:'CAPTURED'
COMMIT 857
BEGIN 858
table public.payments: UPDATE: id[text]:'pay-77' merchant[text]:'m-cafe' cents[bigint]:4780 status[text]:'REFUNDED'
COMMIT 858
```

A transaction that rolled back gave no line. A second read of the slot gave 0 rows: the slot keeps its position, as a consumer keeps its offset.

The box below stops the search index for 3 minutes. With the log, all 30,000 payments go through, and search falls 9,000 records behind. With one all-or-nothing write to the five stores, 9,000 payments fail.

Next action: run the box, and write the number of failed payments that you expect for each design."""


def fig0(wide):
    return sequence(
        "Sequence with four parties: the payment code inserts pay-77 into PostgreSQL and commits. Change data capture appends "
        "the change to the log. The search consumer is down from minute 3 to minute 6. When it comes back, it reads 9,000 "
        "changes in log order, and it catches up 5 seconds later.",
        [(("Payment code", "Payment"), "sky"), (("PostgreSQL", "Postgres"), "lilac"), ("Log", "lilac"), ("Search", "mint")],
        [("call", 0, 1, ("INSERT pay-77, COMMIT", "INSERT, COMMIT")), ("reply", 1, 0, "committed"),
         ("call", 1, 2, ("CDC: next offset", "CDC")),
         ("note", 3, "down", "stone", ("minutes 3 to 6", "min 3 to 6")),
         ("call*", 2, 3, ("9,000 changes, in order", "9,000 behind")),
         ("note", 3, ("caught up 5 s later", "caught up"), "mint")], wide=wide)


FIG0 = figure(
    "Search copies the payment later, from the log",
    "The messages of one payment and of the search consumer, from the top to the bottom.",
    fig0(True), fig0(False),
    "Run of `ContainmentDemo` on the test Mac: 50 payments a second for 10 minutes, and the search index down for 3 minutes.")

# ------------------------------------------------------------------ part 2
S1 = """Give each copy the same start and the same changes in the same order, and each copy ends the same. A log gives that order cheaply. Past one partition, put the cause of an event into the event.

Order matters. Payment `pay-77` has a CAPTURED event and then a REFUNDED event. A consumer that applies them in the other order ends with a captured payment, and it stays wrong. The lesson on total order broadcast called this state machine replication: the same start, the same inputs, the same order and deterministic code.

A log gives each record one offset, and each consumer reads in offset order. One order for all events stops at four places:

1. Speed. One leader gives each offset. Past its speed, you split the topic into partitions, and order exists only inside one partition. The payment id as the key keeps the events of one payment in one partition.
2. Regions. Two leaders in two regions have no agreed order.
3. Teams. The disputes service and the payments service each have their own log.
4. Offline phones. An app that saves on the phone first sends its changes hours later.

The box shows case 3.

A support agent decides a dispute for the customer in the disputes service. Then the agent issues the refund in the payments service, 1 to 6 seconds later. A shop notifier reads both logs. A refund with no dispute decision counts as a refund of the shop itself, and the shop pays a fee of 15.00. The disputes log reaches the notifier through CDC, 0.1 to 2.5 seconds late. The payments log is 50 to 300 ms late.

On the test Mac, 76 of 1,000 refunds reached the notifier before their decision. The shops paid 1,140.00 of wrong fees.

The fix: the refund carries the offset of its decision, and the notifier holds the refund until it has read the disputes log that far. Then 0 refunds came early. The 76 held refunds waited 364 ms at the median and 1,255 ms at most. No library adds this field for you.

Next action: run the box, and guess the share of early refunds before you read it."""


def fig1(wide):
    return sequence(
        "Sequence with four parties: the agent writes the decision to the disputes log, and one second later the refund to "
        "the payments log. The payments log delivers the refund to the notifier 0.2 seconds late. The notifier finds no "
        "decision and charges a fee of 15.00 by mistake. The disputes log delivers the decision 2.4 seconds late.",
        [("Agent", "sky"), (("Disputes log", "Disputes"), "lilac"), (("Payments log", "Payments"), "lilac"), ("Notifier", "mint")],
        [("call", 0, 1, ("decision d-12", "decision")), ("call", 0, 2, ("refund, 1 s later", "refund")),
         ("call", 2, 3, ("refund, 0.2 s late", "0.2 s late")),
         ("note", 3, ("no decision yet", "no decision"), "acc", ("fee 15.00 by mistake", "fee 15.00")),
         ("call", 1, 3, ("decision, 2.4 s late", "2.4 s late"))], wide=wide)


FIG1 = figure(
    "The refund reaches the notifier before its cause",
    "The messages of one dispute and its refund, from the top to the bottom.",
    fig1(True), fig1(False),
    "Example times inside the ranges of `CausalityDemo`. On the test Mac, 76 of 1,000 refunds came before their decision.")

# ------------------------------------------------------------------ part 3
S2 = """Lambda computes each answer two times, in a batch layer and a speed layer, and adds the two at read time. Do not build it: the two code paths drift apart.

Nathan Marz described the design on 13 October 2011, in the post "How to beat the CAP theorem". It has four parts:

1. A master dataset: each event, kept and never changed.
2. A batch layer: it computes each view again from all the data, on Hadoop. The view is some hours old.
3. A speed layer: it covers only the last hours, with Storm and a read-write store such as Cassandra.
4. A query reads the batch view and the realtime view, and merges the two.

Two ideas of the post stay good. A bug cannot destroy input that never changes. And you fix a wrong answer when you compute it again: the next batch run replaces the errors of the speed layer.

The cost is two versions of each piece of logic, on two systems. Take one fraud feature: the spend of a card in the last 24 hours, in euros. The batch version is SQL in Spark, and the speed version is Kotlin in a stream job. The box gives the two versions:

- The SQL adds refunds into the spend, and the Kotlin skips them.
- The SQL converts with the rates of yesterday, and the Kotlin with live rates.
- The SQL filters on event time, and the Kotlin keeps what arrived in the last 24 hours.

At each batch run, the feature jumps for each card where the two disagree. No customer caused the jump.

Jay Kreps answered in "Questioning the Lambda Architecture" on 2 July 2014. In his words, to keep code in two distributed systems in step is "exactly as painful as it seems". He did not think that a better tool fixes it. Each bug fix and each change of format happens two times.

So keep one copy of the logic. The next part gives the way of Kreps to do that.

Next action: read the two versions in the box, and list each difference that you find."""


def layer(batch):
    rows = ([("payments, 24 h", "event time", "peach"), ("rates of yesterday", None, "lilac"),
             ("refunds added to spend", None, "lilac")] if batch else
            [("payments, 24 h", "arrival time", "peach"), ("live rates", None, "lilac"),
             ("refunds skipped", None, "acc")])

    def draw(s, x, y):
        for i, (t, sub, hue) in enumerate(rows):
            cy = y + i * 62
            s.card(x + 50, cy, 220, 46 if sub else 40, t, hue, sub=sub)
            if i:
                s.line(x + 160, cy - 15, x + 160, cy - 5, "ln", True)
    return draw


L2 = ("Two versions of one fraud feature, the spend of a card in 24 hours. The batch layer takes payments by event time, "
      "converts with the rates of yesterday and adds refunds into the spend. The speed layer takes payments by arrival "
      "time, converts with live rates and skips refunds.")
V2 = [("Batch layer: Spark SQL", layer(True)), ("Speed layer: Kotlin", layer(False))]
FIG2 = figure(
    "Two code paths give two answers for one card",
    "The steps of the feature in each layer, from the top to the bottom.",
    compare(L2, 172, *V2), compare(L2, 172, *V2, wide=False),
    "The two versions of the box. When the batch view replaces the speed view, each card with a refund jumps.")

LAMBDA_TRY = """-- batch layer, Spark SQL, runs at 02:00 and 14:00 UTC
SELECT card_id, sum(amount * r.eur) AS spend_24h
FROM lake.payments p
JOIN lake.fx_rates r ON r.currency = p.currency AND r.day = current_date - 1
WHERE p.status IN ('CAPTURED', 'REFUNDED')
  AND p.event_time >= current_timestamp - INTERVAL 24 HOURS
GROUP BY card_id;

// speed layer, a stream job: adds each payment when it arrives
fun onPayment(p: Payment) {
    if (p.status != "CAPTURED") return
    val eur = p.amount * liveRates.getValue(p.currency)
    spend.merge(p.cardId, eur, Double::plus)      // each entry expires 24 h after it arrived
}
"""

# ------------------------------------------------------------------ part 4 (the video "kappa-reprocessing" sits here)
S3 = """Keep one stream job and one codebase. To change the logic, replay the kept log into a new table, and move the readers when the new job has caught up. Kreps proposed this, and wrote that it can maybe be called the Kappa Architecture.

The four steps of his post:

1. Keep the input log for the full period that you want to compute again. To redo 30 days, keep 30 days.
2. Start a second copy of the job with the new code. It reads from the start of the log and writes to a new table.
3. When the new job has caught up, switch the application to the new table.
4. Stop the old job, and delete the old table.

Step 1 is a setting. On the test Mac, a new topic in Kafka 4.4.0 had `retention.ms=604800000`: 7 days. This command keeps 30 days:

```bash
docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-configs.sh --bootstrap-server localhost:9092 --alter --entity-type topics --entity-name payments --add-config retention.ms=2592000000
```

The replay has one trap: time. Event time is the time in the record, when the payment happened. Processing time is the clock of the job when it handles the record. Live, the two are less than a second apart, so a job that groups by processing time looks correct for months. In a replay, the job handles each record today.

The box replays 30 days of payments into two copies of v2. On the test Mac, the copy by processing time put 554,322.25 on day 30 and 0.00 on each day before. The copy by event time gave 19,684.20 for day 0 and 19,139.78 for day 1.

Size the replay before you start. v2 reads 400 records a minute while 5 new ones arrive, so it gains 395 a minute. The 6,000 records of history take 6,000 / 395 = 15.2 minutes, so 16 minutes. The run read 6,080 records in 16 minutes. A replay that reads slower than records arrive never catches up.

Next action: run the box, and write the day where you expect the processing-time copy to put the month."""

FIG3 = figure(
    "Processing time piles the month onto today",
    "Net takings of all shops, by day, after one replay of 30 days. The two copies of v2 read the same records.",
    bars([("Day 0, event time", 19684.20, "19,684.20", "mint"),
          ("Day 1, event time", 19139.78, "19,139.78", "mint"),
          ("Day 29, event time", 19785.49, "19,785.49", "mint"),
          ("Days 0 to 29, processing time", 0, "0.00", "stone"),
          ("Day 30, processing time", 554322.25, "554,322.25", "stone")], 554322.25,
         "Bar chart: by event time, day 0 has 19,684.20, day 1 19,139.78 and day 29 19,785.49. By processing time, days 0 "
         "to 29 have 0.00 and day 30 has 554,322.25.", 4),
    bars([("Day 0, event", 19684.20, "19,684.20", "mint"),
          ("Day 1, event", 19139.78, "19,139.78", "mint"),
          ("Day 29, event", 19785.49, "19,785.49", "mint"),
          ("Days 0 to 29, proc.", 0, "0.00", "stone"),
          ("Day 30, proc.", 554322.25, "554,322.25", "stone")], 554322.25,
         "Bar chart: by event time, each day has about 19,000. By processing time, day 30 has 554,322.25 and each day "
         "before has 0.00.", 4, wide=False),
    "Run of `ReplayDemo` on the test Mac, 400 records a minute. On day 30, the event-time copy has 6,846.18: today began at 09:00.")

# ------------------------------------------------------------------ part 5
S4 = """Build v2 next to v1, move the readers in stable shares, and keep v1 running until the last step. Then each step except the last one has a way back.

The lab table v1, `DailyGross`, holds the gross takings of each shop for each day, by processing time. Finance wants v2, `DailyNet`: refunds taken off, and each payment on the day that it happened. v1 drops the refunds, so you cannot compute v2 from v1. The log still has each refund, so v2 comes from the log.

The steps of the lab:

1. Start v2 at offset 0, into its own table. v1 keeps serving.
2. Move nobody while the lag of v2 is above 0. A table that replayed half the log is missing the recent days.
3. At lag 0, move a stable share of shops: 5%, then 25%, then 100%. A hash of the shop id gives each shop a bucket from 0 to 99. So a shop stays on one version.
4. Compare v1 and v2 for the moved shops. The only differences must be the refunds and the late uploads.
5. At 100%, stop v1 and drop its table. This step has no way back: after it, a rollback is a new replay.

A rollback before step 5 is one assignment: each reader goes back to v1. v1 never stopped, so its table is current.

Two costs stay. While both versions run, you pay for two jobs and two tables. And a replayed job must not repeat its side effects. If v1 also sent an email to each owner at a target, a replay of v2 sends a month of emails again. Keep side effects out of the job, or give each one an id, as the lesson "The end-to-end argument" does.

The lab checks the event-time fix with `ReplayPropertyTest`, a jqwik test. It replays 30 random worlds in random chunk sizes, and v2 must equal a batch computation of the same log in each world.

Next action: open `Migration.kt`, and read the comment above `shift`."""


def fig4(wide):
    return flow("Flow in five stages: replay v2 while v1 serves each reader; 5% of shops on v2; 25% on v2; 100% on v2, each "
                "with a rollback that is one switch; then retire v1, the step with no way back.",
                [(("Replay v2", "Replay v2 from offset 0"), ("v1 serves", "v1 serves each reader"), "lilac"),
                 ("5% on v2", ("way back", "rollback: one switch"), "mint"),
                 ("25% on v2", ("way back", "rollback: one switch"), "mint"),
                 ("100% on v2", ("way back", "rollback: one switch"), "mint"),
                 ("Retire v1", "no way back", "acc")], wide=wide)


FIG4 = figure(
    "Each step has a way back, except the last one",
    "The stages of the cutover from v1 to v2, from left to right.",
    fig4(True), fig4(False),
    "The rules of `Migration` in the lab: `shift` refuses while v2 has lag, and `rollback` refuses after `retireV1`.")

# ------------------------------------------------------------------ the record
L = {
 "id": "derive-01",
 "format": 2,
 "title": "Data integration: systems of record, lambda and kappa",
 "minutes": 60,
 "goal": "By the end, you can trace each copy of a payment back to one system of record, and say where one order of events stops. You can also change a derived table by a replay of the log, with a way back at each step.",
 "before": [
  {"id": "found-01", "idea": "A system of record holds the official version of each fact, and derived data can be deleted and computed again from it."},
  {"id": "msg-02", "idea": "A Kafka log gives each record an offset, and each consumer keeps its own position in the log."},
  {"id": "stream-01", "idea": "A dual write to two stores can apply changes in two orders, and a crash between the writes leaves one store without the change."}
 ],
 "warmup": {
  "q": "For a year, the job behind the daily takings put each payment on the day that the job handled it. Now a new copy of the job replays 30 days of payments from the start of the log, with the same rule. What does the new table show?",
  "options": ["The same daily totals as the live table",
              "Small differences only on days with late uploads",
              "The full month on the day of the replay, and 0 on each day before",
              "An error, because old records have no time of handling"],
  "answer": 2,
  "why": "On the test Mac, `ReplayDemo` put 554,322.25 on day 30 and 0.00 on each day before. In a replay, the job handles each record today. Live, a payment is handled within a second, so only late uploads went to a wrong day."
 },
 "sections": [
  {"h": "One record, many derived copies", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Logical decoding examples", "url": PGLD, "kind": "docs"}],
   "try": {"title": "Stop one store for 3 minutes", "minutes": 3,
    "steps": ["From the `labs` folder, open `ContainmentDemo.kt` and read the two designs in its comment.",
              "Before you run it, write how many payments each design turns away.",
              "Run the demo with the command of the box.",
              "Read the line of `search`. Write how far behind it fell, and when it caught up."],
    "code": kt(D + "ContainmentDemo.kt", "sfz.derive.l01.demo.ContainmentDemoKt"),
    "expect": "```text\nasync (log + consumers): 30,000 payments accepted, 0 failed\n  search     max lag  9,000 records\n  cache      max lag      0 records\n  warehouse  max lag      0 records\n  fraud      max lag      0 records\n  search caught up 5 s after it came back\nsync (all-or-nothing):   21,000 payments accepted, 9,000 failed\n  every store but search was healthy for the whole ten minutes\n```\n\nThe demo is a simulation with fixed numbers, so each run prints the same lines."}},
  {"h": "One log gives one order, to a limit", "body": S1, "figure": FIG1,
   "try": {"title": "A refund that overtakes its cause", "minutes": 4,
    "steps": ["Read the comment at the top of `CausalityDemo.kt`: the two logs and their delays.",
              "Guess the share of refunds that come before their decision: 0.1%, 7% or 50%.",
              "Run the demo with the command of the box.",
              "Read the second block. Write what the fix costs, and who waits."],
    "code": kt(D + "CausalityDemo.kt", "sfz.derive.l01.demo.CausalityDemoKt"),
    "expect": "```text\nno link between the logs:\n  refunds handled before the decision that caused them: 76 of 1000\n  refund fees charged by mistake: 1,140.00\nrefund carries the offset of its decision, notifier waits for it:\n  refunds handled before their decision: 0 of 1000\n  refunds held back: 76, median hold 364 ms, longest 1255 ms\n```\n\n7.6% of the refunds came early. The fix costs a wait: the notifier holds 76 refunds, for 364 ms at the median."}},
  {"h": "Lambda: one answer, two code paths", "body": S2, "figure": FIG2,
   "refs": [{"title": "Nathan Marz: How to beat the CAP theorem (2011)", "url": MARZ, "kind": "read"},
            {"title": "Jay Kreps: Questioning the Lambda Architecture (2014)", "url": KREPS, "kind": "read"}],
   "try": {"title": "Find where the two layers disagree", "minutes": 4,
    "steps": ["Read the two versions of the feature in the box.",
              "List each way that they can give two answers for the same card at the same moment.",
              "For each difference, write if one job with one codebase removes it."],
    "code": {"lang": "text", "title": "one feature, two layers", "src": LAMBDA_TRY},
    "expect": "Five differences.\n\n1. Refunds: the SQL adds them into the spend, and the Kotlin skips them.\n2. Rates: yesterday against live.\n3. Time: the SQL filters on `event_time`. The Kotlin expires each entry 24 hours after it arrived, so a late upload counts in one only.\n4. Arithmetic: `Double` in Kotlin can differ in the last cent from the decimals of the SQL.\n5. The seam: at 02:00 and 14:00 the batch view replaces up to 12 hours of speed numbers.\n\nOne codebase removes 1, 2, 4 and 5. It does not remove 3 alone: one job by processing time is wrong in the same way each time, as the next part shows."}},
  {"h": "Kappa: replay the log into a new table", "body": S3, "figure": FIG3,
   "refs": [{"title": "Jay Kreps: Questioning the Lambda Architecture (2014)", "url": KREPS, "kind": "read"},
            {"title": "Apache Kafka: topic configuration retention.ms", "url": KCONF, "kind": "docs"}],
   "try": {"title": "Replay a month two ways", "minutes": 4,
    "steps": ["Read `ReplayDemo.kt`: two copies of v2 read the same 30 days at 400 records a minute.",
              "Write the day where you expect the processing-time copy to put the takings.",
              "Run the demo with the command of the box.",
              "Run it again with `-Pargs=100` at the end. Write which numbers change."],
    "code": kt(D + "ReplayDemo.kt", "sfz.derive.l01.demo.ReplayDemoKt"),
    "expect": "```text\nv2 read 6,080 records in 16 minutes (400 a minute, 5 new a minute)\n\nnet revenue, all merchants, by day:\n  day   v2 by processing time   v2 by event time\n    0                    0.00          19,684.20\n    1                    0.00          19,139.78\n    2                    0.00          19,609.06\n  ...\n   28                    0.00          17,678.19\n   29                    0.00          19,785.49\n   30              554,322.25           6,846.18\n```\n\nWith `-Pargs=100`, the replay takes 64 minutes and reads 6,320 records. Days 0 to 29 by event time stay the same to the cent. The total of day 30 grows to 28,240.45 by event time and 575,716.52 by processing time, because more live payments arrive during the longer replay."}},
  {"h": "Cut over with a way back", "body": S4, "figure": FIG4,
   "try": {"title": "Argue for the gradual cutover", "minutes": 3,
    "steps": ["A colleague wants to stop v1, put the v2 code into the same job and table, and replay from offset 0.",
              "Write three things that go wrong for the owners or for you.",
              "For each one, name the step of the cutover that prevents it."],
    "expect": "1. For the 16 minutes of the replay, each shop reads a half-built table. Step 2 keeps readers on v1 until the lag is 0.\n2. If v2 has a bug, the only way back is a second replay. Steps 3 and 5 keep v1 current until the end.\n3. Each shop moves at once, so a wrong number reaches each owner. Step 3 moves a stable share first.\n\n A side effect in the job, such as an email, also runs again for each replayed record."}}
 ],
 "analogy": "Picture the café notebook of the lesson \"The log: Kafka's one big idea\": each sale on the next line, and each reader with a bookmark. A clerk keeps the takings sheet on the wall from the notebook: that sheet is a derived table. When her method changes, she does not rub out the sheet that the owner reads. She takes a fresh sheet, starts at page one of the notebook, and works forward with the new method. At the last line, the owner reads the new sheet, and the old one goes in the bin.\n\nThe picture breaks at speed: a program reads a month in minutes, and it can do it again tomorrow. It also breaks at the shelf: Kafka deletes records after 7 days unless you change the setting.",
 "in_your_world": "You meet this each time a team adds a search index, a cache or a reporting table next to the main database. Ask which store is the system of record. Then ask how each copy gets its changes: from a log with CDC, or from a second write in the code. For each topic that a derived table depends on, check `retention.ms` against the longest replay you plan. Before a change of a derived table, plan a second table and a cutover, not an update in place.",
 "mistake": "The usual mistake is to rebuild a derived table in place. The team stops the job, moves its position to offset 0, changes the code and refills the same table. Until it catches up, each reader sees a month with holes, and a bug in the new code has no way back. Build the new version next to the old one, move readers only at lag 0, and drop the old table last. Also group by event time, or the replay puts the month on today.",
 "worked": {
  "title": "Plan the cutover of the takings table",
  "steps": [
   {"say": "Size the replay. v2 reads R records a minute, and L new records arrive each minute. With H records in the log, v2 catches up after H / (R - L) minutes.", "lang": "text",
    "code": "H = 6,000 records of history\nR = 400 records a minute (v2)\nL = 5 records a minute (live)\n\nminutes = 6,000 / (400 - 5) = 15.2, so 16\nthe run of ReplayDemo: 6,080 records in 16 minutes"},
   {"say": "Check the log. The replay needs 30 days, and a new Kafka topic keeps 7. Change the setting before the change of code, not on the day of the replay.", "lang": "text",
    "code": "retention.ms = 604800000   (7 days, the default on the test Mac)\nretention.ms = 2592000000  (30 days)"},
   {"say": "Plan the shares, and the test for each share. The only differences between v1 and v2 for a moved shop must be the refunds and the late uploads.", "lang": "text",
    "code": "lag of v2 > 0   -> shift refuses, everyone reads v1\nlag of v2 = 0   -> 5% on v2, compare\n                -> 25% on v2, compare\n                -> 100% on v2, wait\nretire v1       -> no way back after this"}
  ]
 },
 "lab": {
  "title": "Replay a month into v2 and cut over",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/derive/l01/Migration.kt", f"{lab}/main/kotlin/sfz/derive/l01/Views.kt",
            f"{lab}/main/kotlin/sfz/derive/l01/Log.kt", f"{lab}/main/kotlin/sfz/derive/l01/World.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.derive.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 tests failed.",
   "Read `Log.kt` and `World.kt`. They are given: the log, a `Job` with its position and its lag, and 30 days of payments with 5 new payments a minute.",
   "In `Migration.kt`, write `startV2`, `shift`, `rollback`, `retireV1` and `read` from their comments. Run the tests: the 6 tests of `MigrationTest` pass.",
   "Read the failure of `replay does not pile thirty days of revenue into today`. Fix the one line of `DailyNet.apply` in `Views.kt`.",
   "Run the tests again: all 10 pass."
  ],
  "hints": [
   "`startV2`: `check(v2 == null)` first. A new `Job` starts at position 0.",
   "`shift`: return false when `v2` is null or its `lag` is above 0. Set `percentOnV2` only when you return true.",
   "`DailyNet.apply`: the record carries `e.eventTime`. Use `dayOf(e.eventTime)`, not `dayOf(processedAt)`."
  ],
  "done_when": "All 10 tests in `MigrationTest`, `ReprocessingTest` and `ReplayPropertyTest` pass."
 },
 "drill": {
  "title": "The replay recipe from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write the four steps of the replay recipe, the one rule of time that a replay needs, and the rules of `shift`, `rollback` and `retireV1`. Then compare with the answer.",
  "answer": {"lang": "text", "src": "Recipe\n1. Keep the input log as long as you want to compute again (30 days -> retention 30 days).\n2. Start a second job with the new code at offset 0, into a NEW table.\n3. When it has caught up, switch the readers to the new table.\n4. Stop the old job and delete the old table.\n\nTime\nGroup by event time. In a replay, processing time is today for each record.\n\nRules\nshift(percent): only when v2 exists and v2.lag == 0\nrollback():     only while v1 is not retired\nretireV1():     only at 100%\n"}
 },
 "recap": [
  "CDC copies each committed change of the system of record into a log, so a derived store that is down only falls behind.",
  "A log gives each consumer one order inside a partition; across logs, the event must carry the offset of its cause.",
  "Lambda computes each answer in two code paths, and the two drift apart.",
  "Kappa replays the kept log into a new table with one codebase, and the replay must group by event time.",
  "A cutover moves stable shares of readers at lag 0, and keeps v1 running so that each step but the last has a way back."
 ],
 "quiz": [
  {"q": "A bad release of the consumer that fills the search index lost 40 payments. The index gets its changes from PostgreSQL through CDC and a Kafka topic. What do you do?",
   "options": ["Make the payment code also write to the index, so a broken consumer loses nothing",
               "Fix the consumer, then rebuild the index from the topic or from a copy of the table",
               "Insert the 40 payments into the index by hand, from a query",
               "Put the PostgreSQL write and the index write into one XA transaction"],
   "answer": 1,
   "why": "The index is derived, so you rebuild it along its path from the record. A fix by hand leaves the cause and other gaps. A second write in the code is a dual write again. XA makes each payment fail while the index is down: in the demo, 9,000 of 30,000.",
   "from": "stream-01"},
  {"q": "A topic of payment events has 12 partitions, with the payment id as the key. Which order can a consumer rely on?",
   "options": ["Each event of the topic, in the order of the producers",
               "The events of one shop, because one service writes them",
               "The events of one payment, because they share a key",
               "No order: Kafka does not keep order"],
   "answer": 2,
   "why": "The key picks the partition, and order exists inside one partition. So the capture and the refund of one payment arrive in order. Two payments of one shop can be in two partitions and arrive in any order."},
  {"q": "A team runs a lambda design for a fraud feature. Each day at 02:00, when the batch run lands, the feature jumps for about 3% of the cards. What is the most likely cause?",
   "options": ["The batch layer is slow, so its numbers are older",
               "The two layers compute the feature with two codebases that disagree",
               "The speed layer drops events under load",
               "To add two views gives a rounding error each time"],
   "answer": 1,
   "why": "At 02:00 the batch view replaces hours of speed numbers. A jump means that the two gave different answers for the same cards and the same data: refunds, rates or time handled in two ways."},
  {"q": "v2 of the takings table is at 70% of its replay. A product manager wants each shop on v2 now. What do the owners see?",
   "options": ["Nothing different: the rest arrives within minutes",
               "Correct old days, and recent days at 0 or in part",
               "The v2 job starts again from offset 0",
               "An error, because v1 stops"],
   "answer": 1,
   "why": "A replay reads from the oldest record, so the 70% that it read is the older 70%. The recent days are missing. That is why `shift` refuses while the lag of v2 is above 0."},
  {"q": "You replay at 100 records a minute in place of 400, by event time. What changes in the takings of days 0 to 29?",
   "options": ["Nothing: the totals depend on the log, not on the speed",
               "Each day gets about a quarter of its takings",
               "The days move one day later",
               "The totals grow, because the replay reads more records"],
   "answer": 0,
   "why": "On the test Mac, days 0 to 29 stayed the same to the cent, and the replay took 64 minutes in place of 16. Only day 30 changed, because more live payments arrived during the longer replay."}
 ],
 "terms": [
  {"term": "System of record", "plain": "The store where a fact is written first, and which wins when two stores disagree."},
  {"term": "Derived data", "plain": "Data computed from the system of record, such as an index, a cache or a total. You can delete it and compute it again."},
  {"term": "Change data capture (CDC)", "plain": "A program that reads each committed change of a database and appends it to a log."},
  {"term": "State machine replication", "plain": "Copies that start the same and apply the same changes in the same order end the same."},
  {"term": "Lambda architecture", "plain": "A batch layer over all data and a speed layer over recent data, with a query that merges the two views."},
  {"term": "Kappa architecture", "plain": "One stream job over a kept log. To change it, replay the log into a new table and switch the readers."},
  {"term": "Event time", "plain": "The time in the record: when the thing happened. Processing time is when a job handles it."},
  {"term": "Cutover", "plain": "The move of readers from the old table to the new one, here in stable shares with a way back."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the change of the fraud features takes a week with two versions, and not one release on Tuesday. Explain the plan and what each step protects.",
  "answer": "The features come from the payments log, so the new version is built from the log, next to the old one. A second job with the new code reads the log from the first record into a new table, by event time, while the old job serves. Nobody moves until its lag is 0, because a half-replayed table misses the recent days. Then a stable share of cards moves, 5%, then 25%, then all, and we compare old and new for the moved cards. The old job never stops, so a rollback is one switch, until we retire it after a week."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the two posts. Marz argues mostly for data that never changes and for views that you compute again, so his batch layer is a scheduled replay. Kreps keeps that idea and drops the second codebase, with the example of 30 days of retention in Kafka.\n\nThe lesson \"Time in streams: event time, windows and watermarks\" goes further with event time: windows, late events and watermarks. The lesson on fault tolerance in stream processing shows how a job that crashes in a replay does not count a record two times.\n\nThe lesson \"Unbundling the database\" finds the same pattern inside one database. There, an index is a derived copy that the database builds from its own log."
 },
 "sources": [
  {"title": "Nathan Marz: How to beat the CAP theorem (13 October 2011)", "url": MARZ},
  {"title": "Jay Kreps: Questioning the Lambda Architecture (O'Reilly Radar, 2 July 2014)", "url": KREPS},
  {"title": "PostgreSQL 18: Logical decoding examples", "url": PGLD},
  {"title": "Apache Kafka documentation: topic configuration", "url": KCONF}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/derive01_stage.py), added by another agent
from derive01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/derive-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
