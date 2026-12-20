"""Lesson stream-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/stream06.py

The running example: card payments. Authorizations meet their captures (p-1 to p-4), orders of customer c-1 (Mira) meet
her loyalty tier (silver until 10:00, gold after), cards meet the tier of their account, and a card-testing pattern
watches declines. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, kafka-streams
4.4 in TopologyTestDriver, no broker) or from a source that the text names. The runs are listed in
brief/retrofit/stream-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, flow, figure

read = lambda p: (ROOT / p).read_text()
K = "labs/kafka/src"
DSL = "https://kafka.apache.org/44/streams/developer-guide/dsl-api/"
RDK = "https://github.com/confluentinc/librdkafka/blob/master/CONFIGURATION.md"
CEP = "https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/libs/cep/"


def demo(name):
    p = f"{K}/demo/kotlin/sfz/stream/l06/demo/{name}.kt"
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(p), "file": p,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.stream.l06.demo.{name}Kt"}


# ------------------------------------------------------------------ part 1
S0 = """A stream join keeps a window of each side in a store, and pairs the records whose timestamps are close. The box runs one in 4 minutes, with no broker.

Each card payment has two events. The authorization asks the bank to hold the money. The capture moves it later. The payments app writes them to the topics `authorizations` and `captures`, keyed by payment id. The company wants one line for each payment: captured, or never captured.

In a database, that is `authorizations LEFT JOIN captures`, run one time. A stream never ends, so a capture can come in 4 minutes, in three days, or never. It can even come before its authorization, if `captures` is read ahead.

A join that keeps each record forever is correct, and its store grows without end. So you choose how long a record waits for its partner: a window. `WindowJoinDemo` uses `JoinWindows.ofTimeDifferenceAndGrace` with 10 minutes and a grace of 1 minute. The window counts in stream time, the largest timestamp that the join saw.

On the test Mac, the demo gave this:

1. The capture of `p-1` at 10:04 paired with its authorization of 10:00.
2. The capture of `p-3` at 10:05 came first. It waited, and its authorization of 10:03 then gave `p-3: auth@10:03 captured @10:05`.
3. `p-2`, authorized at 10:01, came out as `NOT CAPTURED` only at arrival 6: the authorization of `p-4` at 10:20 moved stream time past its window.

The left join answers what an inner join cannot: which payments were never captured. The Kafka docs say that these left results "are emitted after the specified grace period passed". So the answer comes late on purpose, and it waits for a later record. The demo printed three join stores, all with generated names such as `KSTREAM-JOINTHIS-0000000004-store`.

Next action: run `WindowJoinDemo`, and write when you expect `p-2 NOT CAPTURED`."""


def fig0(wide):
    return sequence(
        "Sequence with four parties. The capture of p-3 at 10:05 reaches the join first and waits. The authorization of p-3 "
        "at 10:03 arrives, and the join emits p-3 captured. The authorization of p-4 at 10:20 moves stream time past the "
        "window of p-2, and the join emits p-2 NOT CAPTURED.",
        [(("authorizations", "auth"), "peach"), (("captures", "capt"), "peach"), (("Join", "Join"), "mint"),
         (("Output", "Output"), "sky")],
        [("call", 1, 2, ("capture p-3 at 10:05", "p-3 10:05")), ("note", 2, "waits in store", "butter"),
         ("call", 0, 2, ("auth p-3 at 10:03", "p-3 10:03")), ("call", 2, 3, ("p-3 captured", "p-3 ok")),
         ("call", 0, 2, ("auth p-4 at 10:20", "p-4 10:20")),
         ("note", 2, ("stream time 10:20", "10:20"), "stone", ("past 10:12, end of p-2", "past 10:12")),
         ("call*", 2, 3, ("p-2 NOT CAPTURED", "p-2 none"))], wide=wide)


FIG0 = figure(
    "A later record closes the window of p-2",
    "Arrivals 4 to 6 of `WindowJoinDemo`, from the top to the bottom. Window of 10 minutes, grace of 1 minute.",
    fig0(True), fig0(False),
    "Run of `WindowJoinDemo` on the test Mac. `p-2` was authorized at 10:01, so its window ended at 10:12 in stream time.")

# ------------------------------------------------------------------ part 2 (the video "stream-table-join" sits here)
S1 = """Join each order with the tier that was valid at the time of the order: a versioned table. A plain table answers with the newest row, and the answer then depends on arrival order.

This is enrichment, the join that you write most. Each order needs the loyalty tier of its customer, because the tier sets the cashback. Change data capture puts each change of the tiers database on the topic `customer-tiers`. A `KTable` built from it keeps one row for each customer in a local store, as in the lesson "Kafka Streams: tables, state and windows". Only orders give output. A tier change updates the row and emits nothing.

Customer `c-1` is Mira: silver from 09:00, gold from 10:00. Her order `o-1` is stamped 09:30. `TierJoinDemo` sends the same records in three arrival orders to three joins. On the test Mac:

- A1, `o-1` before the upgrade: each join gave silver.
- A2, `o-1` after the upgrade: the plain table gave gold, and the versioned table gave silver.
- B, the upgrade after order `o-2` of 10:02: the plain and the versioned table gave silver. Only the join with a grace of 5 minutes gave gold.

A2 is the bug. Rebuild the output from the same topics, and the partitions can come in another order. So the same order gets another tier. The join is not deterministic.

A versioned table keeps each value of a key with its timestamp. You build it with `Stores.persistentVersionedKeyValueStore("tiers", Duration.ofDays(7))`. The DSL docs say the join takes "the latest-by-timestamp record with timestamp less than or equal to the stream record timestamp".

Two limits stay. An order older than the 7 days of history gets `null` in a left join, and an inner join drops it. Versions also fix late orders, not late table updates: that is case B. `Joined.withGracePeriod(...)` holds each order in stream time, so a late update can still count. In the demo, `o-9` of 10:30 had no line yet in the grace column: it still waited.

Next action: run `TierJoinDemo`, and find the one cell that differs in scenario A2."""


def fig1(wide):
    return sequence(
        "Sequence with three parties, scenario A2. The tier topic sends c-1 silver from 09:00 and then c-1 gold from 10:00 "
        "to the join. Then order o-1, stamped 09:30, arrives late. A plain table answers gold, the newest row. A versioned "
        "table answers silver, the version valid at 09:30.",
        [(("customer-tiers", "tiers"), "lilac"), (("Join and table", "Join"), "mint"), (("orders", "orders"), "peach")],
        [("call", 0, 1, ("c-1 silver from 09:00", "silver 09:00")), ("call", 0, 1, ("c-1 gold from 10:00", "gold 10:00")),
         ("call", 2, 1, ("o-1 stamped 09:30, late", "o-1 at 09:30")),
         ("note", 1, ("plain table: gold", "plain: gold"), "stone", ("the newest row", "newest row")),
         ("note", 1, ("versioned: silver", "versioned: silver"), "acc", ("valid at 09:30", "at 09:30"))], wide=wide)


FIG1 = figure(
    "A late order gets the tier of its own time",
    "Scenario A2 of `TierJoinDemo`, from the top to the bottom: the upgrade arrives before the order of 09:30.",
    fig1(True), fig1(False),
    "Run of `TierJoinDemo` on the test Mac. The rule of the versioned join is from the Kafka 4.4 DSL docs.")

# ------------------------------------------------------------------ part 3
S2 = """A join of two tables is a view that keeps itself up to date. A change on either side is joined with the current state of the other side.

A card payment check wants one lookup: from the card to the tier of its account. Cards come from one team (card to account) and tiers from another (account to tier). The output is a table too.

A materialized view in a database can refresh the full join on a schedule, and it is old in between. A table-table join in a stream program applies each change as a small correction, and it never stops. Each side keeps its table in a store.

The tiers table has the account as its key, and the cards table has the account inside its value. So `ViewJoinDemo` uses a foreign-key join. You pass a function that takes the account out of the card value. The Kafka docs say that a foreign-key join needs no co-partitioning, because Kafka Streams moves the changes through internal topics.

On the test Mac, the demo printed each change of the view:

- `acct-1 becomes gold` changed two rows: `card-1` and `card-2`.
- `card-2 is deleted` gave `card-2 -> (deleted)`.
- `acct-1 is deleted` deleted two rows: `card-1` and `card-3`.

That spread is the cost. One change on the side of the tiers reaches each card of the account. An account with 40 cards gives 40 updates, and a category of 200,000 shops gives 200,000.

A deleted row comes out as a tombstone: a record with a key and no value. A compacted topic downstream then removes the key, as in the lesson on retention and compaction.

Next action: run `ViewJoinDemo`, and count the rows that change when `acct-1` becomes gold."""


def fig2(wide):
    return sequence(
        "Sequence with three parties. account-tiers sends acct-1 gold to the foreign-key join, and the join sends two view "
        "updates: card-1 gold and card-2 gold. Then account-tiers deletes acct-1, and the join sends two tombstones: card-1 "
        "deleted and card-3 deleted.",
        [(("account-tiers", "tiers"), "lilac"), (("Foreign-key join", "FK join"), "mint"), (("View", "View"), "sky")],
        [("call", 0, 1, ("acct-1 becomes gold", "acct-1 gold")),
         ("call*", 1, 2, ("card-1 gold, card-2 gold", "2 rows")),
         ("call", 0, 1, ("acct-1 is deleted", "acct-1 gone")),
         ("call", 1, 2, ("card-1, card-3 deleted", "2 tombstones"))], wide=wide)


FIG2 = figure(
    "One tier change updates each card of the account",
    "Two changes on the side of the tiers in `ViewJoinDemo`, and the view updates that each one gave.",
    fig2(True), fig2(False),
    "Run of `ViewJoinDemo` on the test Mac. Before the delete, `card-3` moved to `acct-1`, so the delete reached `card-1` and `card-3`.")

# ------------------------------------------------------------------ part 4
S3 = """Give both sides of a join the same partition count and the same partitioner. Kafka Streams checks the count. It cannot check the partitioner.

Each task of Kafka Streams joins one partition number of each topic, and it sees nothing else. So an order meets the tier of its customer only if the two records are in the same partition number. Two topics with the same count and the same partitioner are co-partitioned.

The Java producer hashes the key with murmur2, modulo the partition count, as in the lesson on keys and partitions. `CoPartitionDemo` places 10,000 customer keys with two rules and counts the keys that land on another partition number. On the test Mac:

- 3 and 3 partitions, two Java producers: 0.0%.
- 3 and 2 partitions: 67.1%.
- 6 partitions grown to 12: 50.1%.
- 3 and 3 partitions, one side with the default of librdkafka: 66.9%.

The DSL docs say that Kafka Streams "verifies whether the number of partitions" of the two sides are the same. If not, it stops with an error. They also say that it "cannot verify whether the partitioning strategy matches". The last case starts with no error, and two orders in three find no tier.

The librdkafka docs give its default partitioner as `consistent_random`, a CRC32 hash. They describe `murmur2_random` as "Java Producer compatible". Set it in each Go, Python or C program that writes a topic that you join.

Three other ways out:

1. Repartition one side to the right count, for one more write and read of each record.
2. For two tables, use a foreign-key join.
3. Make the small side a `GlobalKTable`. The docs say that its joins need no co-partitioning, because each instance holds the full table. It has no versions, so the fix of the part above is not there.

Next action: run `CoPartitionDemo`, and write which of the four cases Kafka Streams refuses."""

COPART = [("3 and 3, Java both", 0.0, "0.0%", "mint"), ("6 grown to 12", 50.1, "50.1%", "stone"),
          ("3 and 3, librdkafka", 66.9, "66.9%", "stone"), ("3 and 2, Java both", 67.1, "67.1%", "stone")]
L3 = ("Bars of the share of 10,000 keys on another partition number: 3 and 3 partitions with two Java producers 0.0%; "
      "6 grown to 12 partitions 50.1%; 3 and 3 with librdkafka on one side 66.9%; 3 and 2 partitions 67.1%.")
FIG3 = figure(
    "The same counts with librdkafka still miss 66.9%",
    "Share of 10,000 customer keys that land on another partition number in the second topic.",
    bars(COPART, 100, L3, 2), bars(COPART, 100, L3, 2, wide=False),
    "Run of `CoPartitionDemo` on the test Mac. Kafka Streams refuses only the cases with two different counts.")

# ------------------------------------------------------------------ part 5
S4 = """Complex event processing (CEP) stores the query, and the events flow past it. A database does the opposite: it stores the data, and the queries come and go.

Card testing is the classic case. A fraudster tries small payments with stolen card numbers until one is approved. So "three declines in a row, then an approval, within 2 minutes, on one card" is worth an alarm.

Three windowed joins of the stream with itself can find it, but a small state machine for each card is simpler. The states are 0, 1, 2 or 3 declines. A decline moves one state up. An approval in state 3 is a match, and an approval in another state goes back to 0. A partial match older than 2 minutes is dropped. The state of one card is the times of up to three declines, and nothing else.

`CepDemo` runs that machine in Kotlin. On the test Mac, it fed 12 results for four cards:

- `card-1` declined at 10:00:00, 10:00:20 and 10:00:41, and was approved at 10:00:50: `MATCH`.
- `card-3` had two declines and an approval: no match.
- `card-4` had three declines from 10:01:40, and an approval at 10:04:10. More than 2 minutes passed, so no match.

FlinkCEP is the CEP library of Flink. Its docs define `next()` as strict contiguity: the matching event must "directly succeed the previous matching event". `followedBy()` allows other events in between, and `within()` sets the longest time for one match. In event time, FlinkCEP treats an element below the last watermark as late, and it can send late elements to a side output.

Each tool of this lesson keeps state. You choose how much and how long, and a longer window costs memory and delay. The lesson on fault tolerance in stream processing shows what a crash does to that state.

Next action: run `CepDemo`, and write why `card-4` does not match."""


def fig4(wide):
    return flow(
        "Flow of one card through the card-testing pattern: state 0, then 1, 2 and 3 declines, then an approval in state 3 "
        "gives a match. Each step must come within 2 minutes of the first decline.",
        [("0 declines", "start", "stone"), ("1 decline", "a decline", "peach"), ("2 declines", "a decline", "peach"),
         ("3 declines", "a decline", "peach"), ("MATCH", ("an approval", "approval in state 3"), "acc")], wide=wide)


FIG4 = figure(
    "Three declines, then an approval, is a match",
    "The states of one card, from left to right. An approval in another state, or 2 minutes, goes back to 0.",
    fig4(True), fig4(False),
    "The machine of `CepDemo`. On the test Mac, `card-1` reached MATCH at 10:00:50, and `card-4` timed out.")

# ------------------------------------------------------------------ the record
TIER = f"{K}/main/kotlin/sfz/stream/l06/TierEnrichment.kt"
COP = f"{K}/main/kotlin/sfz/stream/l06/CoPartitioning.kt"
DRILL = """val builder = StreamsBuilder()
val tiers = builder.table("customer-tiers", Consumed.with(Serdes.String(), Serdes.String()),
    Materialized.`as`<String, String>(Stores.persistentVersionedKeyValueStore("tiers", Duration.ofDays(7)))
        .withKeySerde(Serdes.String()).withValueSerde(Serdes.String()))     // each version, for 7 days
builder.stream("orders", Consumed.with(Serdes.String(), Serdes.String()))
    .leftJoin(tiers, ValueJoiner { order: String, tier: String? -> "$order tier=${tier ?: "none"}" },
        Joined.with(Serdes.String(), Serdes.String(), Serdes.String()))
    .to("orders-enriched", Produced.with(Serdes.String(), Serdes.String()))

// 09:59 today: silver, the latest version at or before 09:59.
// 10:00 today: gold. "At or before" includes the version stamped 10:00.
// 8 days ago: older than the 7 days of history, so the left join gives tier=none.
"""

L = {
 "id": "stream-06",
 "format": 2,
 "title": "Stream joins and complex event processing",
 "minutes": 60,
 "goal": "By the end, you can say what each kind of stream join keeps, and fix a join that depends on arrival order. You can also catch a partitioner mismatch that Kafka cannot see, and write a pattern as a state machine.",
 "before": [
  {"id": "stream-05", "idea": "A `KTable` keeps the last value of each key in a local store, split into tasks, one for each input partition."},
  {"id": "msg-05", "idea": "The Java producer picks the partition of a key with a murmur2 hash, modulo the partition count."},
  {"id": "stream-04", "idea": "A window closes when event time passes its end plus the allowed lateness."}
 ],
 "warmup": {
  "q": "A plain `KTable` holds the tier of each customer. Mira is silver from 09:00 and gold from 10:00. Her order stamped 09:30 reaches the join after the upgrade. Which tier does it get?",
  "options": ["Silver, because the join uses the time of the order", "Gold, because the table holds only the newest row",
              "None, because the order is late and dropped", "Silver, after a wait for late rows"],
  "answer": 1,
  "why": "On the test Mac, scenario A2 of `TierJoinDemo` gave gold with the plain table and silver with the versioned table. A plain table keeps one row for each key, by arrival."
 },
 "sections": [
  {"h": "A stream join keeps a window", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kafka 4.4 Streams DSL: joining", "url": DSL, "kind": "docs"}],
   "try": {"title": "Join authorizations with captures", "minutes": 4,
    "steps": ["Read the seven arrivals in `WindowJoinDemo`. Arrival 4 is a capture that comes before its authorization.",
              "Write when `p-2`, which has no capture, comes out as `NOT CAPTURED`.",
              "From the `labs` folder, run the demo with the command of the box."],
    "code": demo("WindowJoinDemo"),
    "expect": "After a warning about generated names:\n\n```text\njoin state: [KSTREAM-JOINTHIS-0000000004-store, KSTREAM-OUTEROTHER-0000000005-store, KSTREAM-OUTERSHARED-0000000004-store]\n1. auth    p-1 at 10:00  ->  (nothing yet)\n2. auth    p-2 at 10:01  ->  (nothing yet)\n3. capture p-1 at 10:04  ->  p-1: auth@10:00 captured @10:04\n4. capture p-3 at 10:05  ->  (nothing yet)\n5. auth    p-3 at 10:03  ->  p-3: auth@10:03 captured @10:05\n6. auth    p-4 at 10:20  ->  p-2: auth@10:01 NOT CAPTURED\n7. capture p-4 at 10:22  ->  p-4: auth@10:20 captured @10:22\n```"}},
  {"h": "Join with the table as it was", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kafka 4.4 Streams DSL: stream-table joins with versioned tables", "url": DSL, "kind": "docs"}],
   "try": {"title": "Three tables, three arrival orders", "minutes": 4,
    "steps": ["Read the three scenarios at the top of `TierJoinDemo`. Each one ends with order `o-9` at 10:30.",
              "For scenario A2, write the tier that each of the three joins gives `o-1`.",
              "Run the demo, and explain why `o-9` is missing from the last column."],
    "code": demo("TierJoinDemo"),
    "expect": "After two warnings about generated names:\n\n```text\nscenario                                      unversioned           versioned             versioned+grace\nA1 o-1 (09:30) arrives before the upgrade     o-1=silver o-9=gold   o-1=silver o-9=gold   o-1=silver\nA2 o-1 (09:30) arrives after the upgrade      o-1=gold o-9=gold     o-1=silver o-9=gold   o-1=silver\nB  upgrade (10:00) arrives after o-2 (10:02)  o-2=silver o-9=gold   o-2=silver o-9=gold   o-2=gold\n```\n\n`o-9` waits in the grace buffer until stream time passes 10:35, and no later record comes."}},
  {"h": "Two tables join into a live view", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kafka 4.4 Streams DSL: KTable-KTable foreign-key join", "url": DSL, "kind": "docs"}],
   "try": {"title": "Watch a view keep itself up to date", "minutes": 3,
    "steps": ["Read the seven input changes in `ViewJoinDemo`.",
              "Write how many view rows change when `acct-1` becomes gold, and when `acct-1` is deleted.",
              "Run the demo with the command of the box."],
    "code": demo("ViewJoinDemo"),
    "expect": "After a warning about generated names:\n\n```text\ntiers: acct-1 silver, acct-2 gold  view changes: none\ncards: card-1, card-2 on acct-1    view changes: card-1 -> acct-1 silver, card-2 -> acct-1 silver\ncard: card-3 on acct-2             view changes: card-3 -> acct-2 gold\ntier: acct-1 becomes gold          view changes: card-1 -> acct-1 gold, card-2 -> acct-1 gold\ncard: card-3 moves to acct-1       view changes: card-3 -> acct-1 gold\ncard: card-2 is deleted            view changes: card-2 -> (deleted)\ntier: acct-1 is deleted            view changes: card-1 -> (deleted), card-3 -> (deleted)\n```"}},
  {"h": "Same partition, or no match", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4 Streams DSL: co-partitioning requirements", "url": DSL, "kind": "docs"},
            {"title": "librdkafka configuration: partitioner", "url": RDK, "kind": "docs"}],
   "try": {"title": "Count the orders that miss", "minutes": 3,
    "steps": ["Read the four cases at the bottom of `CoPartitionDemo`.",
              "Write a percentage for each case, and mark the cases that Kafka Streams refuses at start.",
              "Run the demo with the command of the box."],
    "code": demo("CoPartitionDemo"),
    "expect": "```text\nc-42: partition 0 of 3 in orders, partition 0 of 2 in customer-tiers\norders 3, tiers 3, both Java producers             0 of 10000 keys on a different partition (0.0%)\norders 3, tiers 2, both Java producers          6712 of 10000 keys on a different partition (67.1%)\norders 6, tiers grown from 6 to 12              5006 of 10000 keys on a different partition (50.1%)\norders 3 (Java), tiers 3 (librdkafka default)   6688 of 10000 keys on a different partition (66.9%)\n```\n\nKafka Streams refuses the second and the third case at start, because the counts differ. The fourth case starts."}},
  {"h": "Store the pattern, stream the events", "body": S4, "figure": FIG4,
   "refs": [{"title": "FlinkCEP 2.3: complex event processing for Flink", "url": CEP, "kind": "docs"}],
   "try": {"title": "Run a pattern as a state machine", "minutes": 3,
    "steps": ["Read the 12 results in `CepDemo`. `card-4` also has three declines and an approval.",
              "Write if `card-4` matches, and why.",
              "Run the demo with the command of the box."],
    "code": demo("CepDemo"),
    "expect": "```text\n10:00:00 card-1  declined state 1 declines\n10:00:20 card-1  declined state 2 declines\n10:00:41 card-1  declined state 3 declines\n10:00:50 card-1  approved state 0 declines MATCH card-1: 3 declines from 10:00:00, approved at 10:00:50\n...\n10:01:40 card-4  declined state 1 declines\n10:02:10 card-4  declined state 2 declines\n10:02:40 card-4  declined state 3 declines\n10:04:10 card-4  approved state 0 declines\n```\n\nThe approval of `card-4` came 2.5 minutes after its first decline, so the partial match was gone. The full output has 12 lines."}}
 ],
 "analogy": "Picture the café whiteboard with one line for each regular: the tier, rubbed out and written again at each change. That is a plain table, and a late receipt reads whatever the board says now. Now use the notebook by the door, with a dated line for each change: Mira, silver from 09:00; Mira, gold from 10:00. A receipt stamped 09:30 takes the line in force at 09:30. That is a versioned table, and the receipt is the order. The picture breaks on the history: the notebook keeps only 7 days of lines.",
 "in_your_world": "You meet these joins in each payment pipeline that adds data to events. Examples are the tier of a customer, the category of a shop, and the owner of a card. Look for a join with a `KTable` where the result is money, and ask what happens when you rebuild the output. Check the partitioner of each producer that is not in Java. For a pattern such as card testing or many failed logins, use a CEP library or a small state machine for each key.",
 "mistake": "The usual mistake is a cashback or fee join with a plain `KTable`. The tests pass, because the test data arrives in order. In production, a partition falls behind, and some orders get the tier of a later time. A rebuild then gives other numbers. Use a versioned store, or write the tier into the order when it is made.",
 "worked": {
  "title": "Pick the tier version for four orders",
  "steps": [
   {"say": "Write the versions of `c-1` in the versioned store, with 7 days of history behind the newest record.", "lang": "text",
    "code": "c-1  silver  from 09:00\nc-1  gold    from 10:00   (newest record)"},
   {"say": "For each order, take the latest version at or before its own timestamp. Arrival order plays no part.", "lang": "text",
    "code": "o-1  09:30  -> silver\no-3  09:59  -> silver\no-4  10:00  -> gold     (at or before includes 10:00)\no-5  10:15  -> gold"},
   {"say": "Check an order that came before its upgrade arrived. With no grace, the join knows only silver, so `o-2` of 10:02 gets silver. With a grace of 5 minutes it waits, and gets gold.", "lang": "text",
    "code": "scenario B, no grace:     o-2=silver\nscenario B, grace 5 min:  o-2=gold"}
  ]
 },
 "lab": {
  "title": "Fix a time-dependent join and check co-partitioning",
  "minutes": 15,
  "needs": [],
  "files": [TIER, COP],
  "run": "./gradlew :kafka:test --tests 'sfz.stream.l06.*'",
  "steps": [
   "From the `labs` folder, run the tests. On the test Mac, 10 of the 11 failed. They need no Kafka.",
   "In `TierEnrichment.kt`, keep the table in a versioned store `STORE` with `HISTORY`. The arrival-order test then gives one answer.",
   "Write `buildGlobal()`: the same left join against a `GlobalKTable`, looked up by the key of the order.",
   "In `CoPartitioning.kt`, write `partitionFor`, then `mismatchShare`, then `requireCoPartitioned`. Run all 11 tests.",
   "Read the last test. It places the tiers with CRC32. Write which fix of part 4 makes its joins correct."
  ],
  "hints": [
   "The versioned table: ``Materialized.`as`<String, String>(Stores.persistentVersionedKeyValueStore(STORE, HISTORY))`` with String serdes.",
   "`Utils.toPositive(Utils.murmur2(key.toByteArray(Charsets.UTF_8))) % partitions` is the full `partitionFor`.",
   "In `requireCoPartitioned`: `topology.describe().subtopologies()`, then the `TopologyDescription.Source` nodes of each one and their `topicSet()`."
  ],
  "done_when": "All 11 tests in `TierEnrichmentTest` and `CoPartitioningTest` pass."
 },
 "drill": {
  "title": "An as-of join from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write a topology that left-joins `orders` (keyed by customer) with `customer-tiers`. Each order gets the tier valid at its own timestamp, with 7 days of history. Then answer: `c-1` is gold from 10:00 today, the newest record, and silver before. What do orders stamped 09:59 today, 10:00 today and 8 days ago get?",
  "answer": {"lang": "kotlin", "src": DRILL}
 },
 "recap": [
  "A stream-stream join keeps a window of each side, and its left join reports a missing partner only after a later record closes the window.",
  "A plain table gives each order the newest row, and a versioned table gives the version valid at the time of the order.",
  "A table-table join is a live view, and one change on the side of the tiers updates each card of the account.",
  "Kafka Streams checks that the partition counts match, but not the partitioner, so a librdkafka producer still missed 66.9% of the keys.",
  "CEP stores the pattern as a state machine for each key, and the events flow past it within a time limit."
 ],
 "quiz": [
  {"q": "A stream-stream left join of authorizations with captures has a window of 10 minutes and a grace of 1 minute. `p-9` is authorized at 14:00 and never captured. When does `p-9 NOT CAPTURED` come out?",
   "options": ["At 14:11 by the clock on the wall", "When a later record moves stream time past 14:11",
               "At once, with a correction if the capture comes", "Never, because left joins emit only matches"],
   "answer": 1,
   "why": "The join measures the window in stream time, the largest timestamp that it saw. Until a later record arrives, stream time does not move. In `WindowJoinDemo`, `p-2` came out only when the authorization of `p-4` arrived."},
  {"q": "A cashback join uses a plain `KTable` of tiers. You rebuild its output from the same topics, and some orders get another tier. What happened?",
   "options": ["The topics were compacted between the two runs", "Kafka Streams joins by the wall clock",
               "The partitions came in another order, and each order took the row of that moment", "The `KTable` restored an old changelog"],
   "answer": 2,
   "why": "A plain table answers with the newest row by arrival. In `TierJoinDemo`, the same order `o-1` got silver in A1 and gold in A2. A versioned store makes the answer depend on the timestamp of the order."},
  {"q": "`customer-tiers` has 3 partitions and a Go program with the defaults of librdkafka writes it. `orders` has 3 partitions from a Java program. What do you expect from the join?",
   "options": ["About two orders in three find no tier", "An error at start, because the partitioners differ",
               "Correct joins, because the counts match", "Correct joins, because Kafka Streams repartitions"],
   "answer": 0,
   "why": "The default of librdkafka is `consistent_random`, a CRC32 hash, and the Java producer uses murmur2. `CoPartitionDemo` measured 66.9% of keys on another partition. Kafka Streams checks only the counts. Set `partitioner=murmur2_random` in the Go program."},
  {"q": "A view joins `cards` with `account-tiers` with a foreign-key join. Account `acct-5` has 40 cards, and its tier changes. How many records does the view emit?",
   "options": ["1, the new tier of the account", "0, because only the left table gives output",
               "41, the old rows and one merged row", "40, one updated row for each card"],
   "answer": 3,
   "why": "A change on either side meets the current state of the other side. In `ViewJoinDemo`, the change of `acct-1` updated its two cards. Only the stream side gives output in a stream-table join, not in a table-table join."},
  {"q": "You replace a partitioned `KTable` of shop categories with a `GlobalKTable`. What changes?",
   "options": ["Nothing, because both read the same topic", "The table becomes versioned",
               "Each instance holds each shop, and co-partitioning stops mattering", "Each instance holds only its own shops, but faster"],
   "answer": 2,
   "why": "A `KTable` is split by task. A `GlobalKTable` gives each instance the rows of all partitions, and the DSL docs say that its joins need no co-partitioning. It keeps no versions.",
   "from": "stream-05"}
 ],
 "terms": [
  {"term": "Stream-stream join", "plain": "A join of two event streams that pairs records whose timestamps are within a window of each other."},
  {"term": "Stream-table join", "plain": "Enrichment: each event looks up the row of a table built from a changelog."},
  {"term": "Versioned table", "plain": "A table that keeps the past values of each key with their timestamps, for a join as of a time."},
  {"term": "Foreign-key join", "plain": "A table-table join on a field inside the value of the left table, not on its key."},
  {"term": "Co-partitioning", "plain": "Two topics with the same partition count and partitioner, so equal keys land in equal partition numbers."},
  {"term": "Tombstone", "plain": "A record with a key and no value: a delete in a table or a compacted topic."},
  {"term": "Complex event processing", "plain": "A stored pattern across events, such as a sequence within a time limit, that the events flow past."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the cashback numbers changed after a rebuild from the same topics, with no code change. Explain the cause, the fix, and its limits.",
  "answer": "The join used a plain `KTable`, which answers with the newest row by arrival. In the rebuild, the partitions came in another order, so some orders met the tier before the upgrade and some after it. The fix is a versioned store: the join then takes the version valid at the timestamp of the order. It keeps a set history, 7 days here, and it does not fix a late table update. A grace period on the order side covers a late update, and each order then comes out later."
 },
 "deeper": {
  "minutes": 10,
  "body": "You can avoid the time question: write the tier into the order when it is made. Then each later join has the answer in the data. The cost is that the program that takes the order must know the tier at that moment.\n\nFlinkCEP writes the card-testing pattern as a description: `begin`, `times(3).consecutive()`, `next` and `within(Duration.ofMinutes(2))`. Its docs list the other parts of the pattern API.\n\nThe warnings that the demos print come from Kafka Streams 4.4: each store and changelog with a generated name is listed at start. The warning says that a change of an internal name can need a full reset of the application. Name your stores with `Materialized.as`, as the lab does."
 },
 "sources": [
  {"title": "Kafka 4.4 Streams DSL: joins, co-partitioning and versioned tables", "url": DSL},
  {"title": "librdkafka configuration", "url": RDK},
  {"title": "FlinkCEP 2.3", "url": CEP}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/stream06_stage.py)
from stream06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/stream-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
