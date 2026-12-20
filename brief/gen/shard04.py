"""Lesson shard-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard04.py

The running example: the fraud check "how many payments did this card make in the last minute?" on payments that
are sharded by payment id (labs/sim, package sfz.shard.l04 and its three demos). Each number comes from a run on the
test Mac (Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/shard-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/shard/l04/demo/"
MONGO_UNIQUE = "https://www.mongodb.com/docs/manual/core/index-unique/"
MONGO_ROUTER = "https://www.mongodb.com/docs/manual/core/sharded-cluster-query-router/"
DDB_GSI = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html"

# ------------------------------------------------------------------ part 1 (the video "secondary-indexes" sits here)
S0 = """Keep an index on each shard for the rows of that shard, and a search by card must ask each shard. Writes stay on one shard.

Each card payment passes a fraud check: how many payments did this card make in the last minute? On one machine, an index on the card answers it. Now the payments are on 8 shards, and the shard comes from a hash of the payment id. A search by payment id asks one shard.

The fraud check has a card, not a payment id. An index on a column that is not the partition key is a secondary index. With shards, you must decide where its entries live.

The simple answer is a local index. Each shard indexes only its own rows. Its other name is document-partitioned, because it is split like the rows.

- A write is simple. The payment and its index entry go to the same shard, in one local transaction. So the index is never behind its rows.
- A read by card pays for it. The payments of one card can be on any shard, and the index of shard 2 knows nothing about shard 5. So the check asks each shard and merges the answers: a scatter-gather read.

On the test Mac, the 10 payments of `card-242` were on 6 of the 8 shards, and the check asked all 8. A card with no payments also asks all 8. At 2,000 checks a second, that is 16,000 shard requests a second. On 32 shards it was 64,000. A new shard adds no capacity for this query, because it gets each check too.

A local index cannot keep a value unique, because no shard sees the entries of the others. The MongoDB manual says that a sharded cluster enforces a unique index only when the index is on the shard key or starts with it.

It is cheap when the query names the partition key. MongoDB's router, `mongos`, sends a query with the shard key to the shards that own it. A query without the shard key goes to each shard.

Next action: run the box, and guess the cost on 32 shards first."""

def fig0(wide):
    return sequence(
        "Sequence with four parties: the fraud check asks shard 1, shard 2 and shard 4 for card-242. Shard 1 answers 2 "
        "payments, shard 2 answers none, and shard 4 answers 3 payments. All 8 shards are asked; 5 are not drawn.",
        [(("Fraud check", "Check"), "sky"), ("Shard 1", "lilac"), ("Shard 2", "lilac"), ("Shard 4", "lilac")],
        [("call", 0, 1, "card-242?"), ("reply", 1, 0, ("2 payments", "2")),
         ("call", 0, 2, "card-242?"), ("reply*", 2, 0, "none"),
         ("call", 0, 3, "card-242?"), ("reply", 3, 0, ("3 payments", "3")),
         ("note", 0, ("8 shards asked", "8 asked"), "stone", ("5 more not drawn", "5 not drawn"))], wide=wide)

FIG0 = figure(
    "Shard 2 holds none of the card, and it is asked",
    "One fraud check through a local index, from the top to the bottom. Payments are sharded by payment id.",
    fig0(True), fig0(False),
    "Shards and counts from `ShardsContactedDemo` on the test Mac: `card-242` has payments on shards 0, 1, 3, 4, 5 and 7.")

# ------------------------------------------------------------------ part 2
S1 = """A scatter-gather read waits for its slowest shard, so ask fewer shards. At 10 shards, the p99 of one shard is near the p90 of the query.

The lesson on latency and the tail gave the words. Sort the times of many requests. The p99 is the time that 99 requests of 100 beat, and the p50 is the median.

The demo is a model, not a measure of a real store. Each shard answers in 2 to 3 ms, but 1 time in 100 it takes 50 ms. A query that asks N shards takes as long as the slowest of N answers. It draws 20,000 queries for each N with a fixed seed, so each run prints the same table.

Asking one shard, the p99 was 3.0 ms on the test Mac, because the slow answers hide in the last 1%.

Now ask 10 shards. The query is fast only if all 10 answers are fast. The chance of that is 0.99 to the power 10, about 0.904. So about 9.6% of queries wait for a slow answer, and the demo counted 9.7%. With 50 shards it counted 39.5%, and with 100 shards 63.0%. At 100 shards, more than half of the queries wait 50 ms, so even the p50 was 50.0 ms.

The cure is to ask fewer shards:

1. Put the partition key in the query, when the question has it.
2. Route by a value that you choose, so that the rows of one shop share a shard.
3. Keep the shard count no larger than the data needs.
4. Send a hedged request. If a shard is late, send the same read to another copy, and take the first answer.

Next action: run the box, and find the shard count where the p50 becomes 50 ms."""

FIG1 = figure(
    "At 100 shards, 63% of queries wait 50 ms",
    "Share of queries slower than 10 ms, by the number of shards that each query asks. One shard is slow 1 time in 100.",
    bars([("1 shard", 0.9, "0.9%", "lilac"), ("10 shards", 9.7, "9.7%", "lilac"), ("20 shards", 18.1, "18.1%", "lilac"),
          ("50 shards", 39.5, "39.5%", "lilac"), ("100 shards", 63.0, "63.0%", "lilac")],
         66, "Bar chart of the share of queries slower than 10 ms: 0.9% with 1 shard, 9.7% with 10, 18.1% with 20, "
             "39.5% with 50 and 63.0% with 100.", 4),
    bars([("1 shard", 0.9, "0.9%", "lilac"), ("10 shards", 9.7, "9.7%", "lilac"), ("20 shards", 18.1, "18.1%", "lilac"),
          ("50 shards", 39.5, "39.5%", "lilac"), ("100 shards", 63.0, "63.0%", "lilac")],
         66, "Bar chart of queries slower than 10 ms: 0.9% with 1 shard, 9.7% with 10, 18.1% with 20, 39.5% with 50, "
             "63.0% with 100.", 4, wide=False),
    "Run of `FanOutTailDemo` on the test Mac: a model with 20,000 queries for each count and a fixed seed.")

# ------------------------------------------------------------------ part 3
S2 = """Split the index itself by card, and a search asks one index shard. The price is a second shard on each write, and an index that can be late.

That is a global index: one index over all rows, split into shards by the value that it indexes. Its other name is term-partitioned. All entries of `card-242` go to the index shard that the hash of the card picks. A search asks that one shard, which returns payment ids, and then fetches the rows.

On the test Mac, the search for `card-242` asked 1 index shard and 6 row shards. If the index keeps a copy of the columns that the check needs, there is no fetch. DynamoDB calls those copies projected attributes.

The cost moves to the writes. A payment lands on its own shard, and its index entry lands on the shard of its card, frequently another machine. In the demo, each payment wrote 2 shards. The DynamoDB docs say that a change of an indexed value takes two index writes: delete the old entry, put the new one.

A store keeps the row and its entry in step in one of two ways:

1. One transaction across the two machines. The index is never behind, and it can keep a value unique. Each write pays for the agreement between machines.
2. An asynchronous update: the write returns first, and the entry follows. DynamoDB does this for global secondary indexes. Its docs say that changes reach the index within a fraction of a second under normal conditions, and later in rare failures. An index read is eventually consistent.

The demo models the second way, with lags that it makes up: 30 to 120 ms, and 1 time in 50, 600 ms. On the test Mac, a check 50 ms after each payment missed it 7,694 times of 10,000. At 250 ms it missed 206, and at 1,000 ms none. A read of the row by its key missed 0. The DynamoDB docs add one more effect: if a global index lacks write capacity, the writes to the table are throttled.

Next action: run the box, and guess the misses at 100 ms first."""

def fig2(wide):
    return sequence(
        "Sequence with four parties: the payment code inserts pay-9 on its table shard and gets OK. 50 ms later, the fraud "
        "check asks the index shard for card-242 and pay-9 is missing. Then the table shard sends the entry for pay-9 to "
        "the index shard.",
        [(("Payment code", "Payment"), "sky"), (("Table shard", "Table"), "lilac"), (("Index shard", "Index"), "lilac"),
         (("Fraud check", "Check"), "peach")],
        [("call", 0, 1, ("insert pay-9", "insert")), ("reply", 1, 0, "OK"),
         ("call", 3, 2, ("card-242? (50 ms)", "card-242?")), ("reply*", 2, 3, ("pay-9 missing", "missing")),
         ("call", 1, 2, ("entry for pay-9", "entry")), ("note", 2, ("entry lands", "lands"), "stone")], wide=wide)

FIG2 = figure(
    "The check reads the index before the entry lands",
    "One payment and one fraud check with an asynchronous global index, from the top to the bottom.",
    fig2(True), fig2(False),
    "The order of the lab's `GlobalIndexTable`, with an index lag longer than 50 ms. In `StaleIndexDemo`, 76.9% of checks at 50 ms missed the payment.")

# ------------------------------------------------------------------ part 4
S3 = """Choose the index for each query, not for each table. Ask how often the query runs, how many shards a scatter-gather asks, and if it must see a write of 50 ms ago.

Each difference comes from one fact: where the entries live.

| | Local index | Global index |
|---|---|---|
| Entries live | with their rows, on each shard | on index shards, by the indexed value |
| A write touches | its own shard | its own shard and one index shard for each index |
| A search by the value asks | each shard, or one with the partition key | one index shard, plus the row shards |
| Behind its rows | never | never with a transaction, sometimes when asynchronous |
| Unique values | only with the partition key in the index | yes, with a transaction |

Take two searches by card. The first is a screen for fraud analysts: "the payments of card F this month". It runs a few times a minute, and a second of lag does not matter. A global index fits, and a local index on 8 shards fits too.

The second is the fraud check while the card reader waits. It runs 2,000 times a second, and it must count the payment of 50 ms ago. Say the app has 64 shards. A local index fails the time. In the model, 1 minus 0.99 to the power 64 is 47%, so almost half the checks wait for a slow shard. An asynchronous global index fails the freshness: at 50 ms, the demo missed 76.9% of payments.

The answer is a separate table, sharded by card, with a velocity counter: the payments of each card in the last minute. The payment code updates the counter in the same request, so the next check sees it. That is a global index that your code keeps.

A hand-made index has one known failure: drift. If the code saves the payment and crashes before it updates the counter, the two disagree, and nothing repairs them. Keep the two writes in one transaction where the store allows it, or build the counter from the change stream of the payments table.

Next action: do the box below on paper."""

# ------------------------------------------------------------------ outputs
SC_OUT = """8 shards; card-242 has 10 payments, on shards [0, 1, 1, 3, 4, 4, 4, 5, 7, 7]
  find pay-1234 by id:            asks 1 shard
  find by card, local index:      asks 8 shards; each payment writes 1 shard
  find by card, global index:     asks 1 index shard + 6 row shards; each payment writes 2 shards
  2,000 fraud checks a second cost 16,000 shard requests with the local index, 14,000 with the global one
32 shards; card-242 has 10 payments, on shards [0, 1, 4, 5, 15, 17, 19, 20, 23, 28]
  find pay-1234 by id:            asks 1 shard
  find by card, local index:      asks 32 shards; each payment writes 1 shard
  find by card, global index:     asks 1 index shard + 10 row shards; each payment writes 2 shards
  2,000 fraud checks a second cost 64,000 shard requests with the local index, 22,000 with the global one"""
FO_OUT = """shards asked   p50 ms   p90 ms   p99 ms   queries over 10 ms   1 - 0.99^shards
           1      2.5      2.9      3.0                 0.9%              1.0%
           2      2.7      3.0     50.0                 2.1%              2.0%
           5      2.9      3.0     50.0                 4.9%              4.9%
          10      2.9      3.0     50.0                 9.7%              9.6%
          20      3.0     50.0     50.0                18.1%             18.2%
          50      3.0     50.0     50.0                39.5%             39.5%
         100     50.0     50.0     50.0                63.0%             63.4%"""
ST_OUT = """check runs after   index still missing the payment
           10 ms   10,000 of 10,000 (100.0%)
           50 ms    7,694 of 10,000 (76.9%)
          100 ms    2,316 of 10,000 (23.2%)
          250 ms      206 of 10,000 (2.1%)
         1000 ms        0 of 10,000 (0.0%)
reading the row by its key: 0 of 10,000 missing, at any time"""

L = {
 "id": "shard-04",
 "format": 2,
 "title": "Secondary indexes across shards: local and global",
 "minutes": 50,
 "goal": "By the end, you can build a local and a global secondary index over shards, and count the shards that each one asks and writes. You can also say how the tail grows with a scatter-gather, and choose an index for each query.",
 "before": [
  {"id": "store-07", "idea": "An index maps a value to the rows that hold it, so a search reads a few pages and not the full table."},
  {"id": "found-02", "idea": "The p99 is the time that 99 requests of 100 beat, and a request that waits for many answers waits for the slowest."},
  {"id": "shard-01", "idea": "A search that does not name the partition key must ask each shard."}
 ],
 "warmup": {
  "q": "Payments are on 32 shards by payment id, and each shard indexes its own payments by card. On the test Mac, how many shards did a search for the 10 payments of `card-242` ask?",
  "options": ["1, because the index says where to look", "10, one for each payment", "All 32", "None, because a side table answers it"],
  "answer": 2,
  "why": "`ShardsContactedDemo` asked all 32. Each local index covers only its own shard, and the payments of a card can be on any shard. A card with no payments also asks all 32. A global index asks 1 index shard and then the row shards."
 },
 "sections": [
  {"h": "A local index asks every shard", "body": S0, "figure": FIG0,
   "refs": [{"title": "MongoDB manual: unique indexes (sharded clusters)", "url": MONGO_UNIQUE, "kind": "docs"},
            {"title": "MongoDB manual: sharded cluster query routing", "url": MONGO_ROUTER, "kind": "docs"}],
   "try": {"title": "Count the shards a fraud check asks", "minutes": 3,
    "steps": ["Read `ShardsContactedDemo.kt`. It places 10,000 payments of 1,000 cards on 8, then 32 shards, by payment id.",
              "Guess the cost of 2,000 fraud checks a second on 32 shards, with each index.",
              "Run it from the `labs` folder. No Docker is needed."],
    "code": kt(D + "ShardsContactedDemo.kt", "sfz.shard.l04.demo.ShardsContactedDemoKt"),
    "expect": "```text\n" + SC_OUT + "\n```\n\nThe local index asks each shard, so its cost grows with the shards: 16,000 to 64,000. The global index asks 1 index shard plus the shards that hold the rows, and each payment writes 2 shards."}},
  {"h": "The slowest shard sets the time", "body": S1, "figure": FIG1,
   "try": {"title": "Measure the tail as shards grow", "minutes": 3,
    "steps": ["Read `FanOutTailDemo.kt`. One shard answers in 2 to 3 ms, and 1 time in 100 in 50 ms.",
              "Guess the p99 for 1 shard and for 10 shards, and the count where the p50 is 50 ms.",
              "Run it from the `labs` folder."],
    "code": kt(D + "FanOutTailDemo.kt", "sfz.shard.l04.demo.FanOutTailDemoKt"),
    "expect": "```text\n" + FO_OUT + "\n```\n\nThe p99 jumps to 50 ms at 2 shards, the p90 at 20 shards, and the p50 at 100 shards. The measured share follows `1 - 0.99^shards`."}},
  {"h": "A global index: one shard, maybe late", "body": S2, "figure": FIG2,
   "refs": [{"title": "DynamoDB developer guide: using global secondary indexes", "url": DDB_GSI, "kind": "docs"}],
   "try": {"title": "Count the checks that miss a payment", "minutes": 3,
    "steps": ["Read `StaleIndexDemo.kt`. Each index entry lands 30 to 120 ms after its payment, and 1 time in 50 after 600 ms.",
              "Guess the share of checks that miss the payment at 50 ms and at 100 ms.",
              "Run it from the `labs` folder."],
    "code": kt(D + "StaleIndexDemo.kt", "sfz.shard.l04.demo.StaleIndexDemoKt"),
    "expect": "```text\n" + ST_OUT + "\n```\n\nThe index misses most payments at 50 ms and a few at 250 ms. A read of the row by its key never misses. The lags are made up for the model: DynamoDB publishes no numbers."}},
  {"h": "Choose an index for each query", "body": S3,
   "no_figure": "The part compares two designs over five properties. Five rows of the same properties are a table, and the part gives it as a table.",
   "try": {"title": "Choose an index for three queries", "minutes": 3,
    "steps": ["Query 1: the payments of shop `M-0042` today, on a table sharded by shop. It runs 300 times a second.",
              "Query 2: the payments of one email address this month, for support staff. It runs a few times an hour, on 64 shards.",
              "Query 3: refuse a second account with the same email address, at sign-up. For each query, write an index."],
    "expect": "Query 1: the local index on the shop shard. The query names the partition key, so it asks one shard. Query 2: a scatter-gather on a local index, or an asynchronous global index. It is rare, and some lag does not matter. Query 3: a global index on the email address, kept in one transaction with the account, or a separate table keyed by the email address. A local index cannot keep the value unique."}}
 ],
 "analogy": "Use the cookbook index of the lesson on indexes. The cookbook is now 8 volumes, and a recipe goes into a volume by its number. Each volume has its own index at the back: a local index. To find each lemon dish, you open all 8 indexes, also the volumes with no lemon dish.\n\nA global index is one extra volume, sorted by ingredient, that lists each dish and its volume. \"Lemon\" is one look, then the volumes that hold the dishes. The publisher updates that volume after each new recipe. Until then, a new dish is in its volume and not in the index. The picture breaks at scale. You open 8 books in a minute, and a query to 100 shards waits for the slowest of 100 machines.",
 "in_your_world": "Look at each query of your app that does not name the partition key. In MongoDB, `explain()` on a sharded collection shows each shard that a query visits. In DynamoDB, a query on a global secondary index can miss a write that just returned. Read the item by its key when your code must see its own write. Watch the p99 of each scatter-gather query when the shard count grows.",
 "mistake": "The usual mistake is a check that must see its own newest write, built on an asynchronous global index. In tests, the index catches up between steps, so each test passes. In production, the check runs 50 ms after the write and misses it. Read the row by its key, or keep a counter that the write updates in the same request.",
 "compare": {
  "title": "Local and global index on the same 8 shards",
  "a": {"label": "Local index", "lang": "text", "title": "document-partitioned",
        "src": "write pay-9 (card-242)     shard 3: row + entry, one local transaction\nsearch card-242            ask shards 0 to 7, merge\n                           = 8 requests, also for a card with none\nfresh                      always\nunique email               no"},
  "b": {"label": "Global index", "lang": "text", "title": "term-partitioned",
        "src": "write pay-9 (card-242)     shard 3: row; index shard of card-242: entry\nsearch card-242            ask 1 index shard, then the row shards\n                           = 1 + 6 requests in the demo\nfresh                      with a transaction, or later if asynchronous\nunique email               yes, with a transaction"},
  "note": "A local index pays on each read that lacks the partition key. A global index pays on each write, and an asynchronous one can be late."
 },
 "worked": {
  "title": "Build the velocity counter for the fraud check",
  "steps": [
   {"say": "Write the need with its numbers. The check runs 2,000 times a second, and it must count the payment of 50 ms ago.", "lang": "text",
    "code": "query    payments of card C in the last 60 s\nrate     2,000 / s\nfresh    must count a payment of 50 ms ago"},
   {"say": "Reject the two indexes. A local index on 64 shards asks 64 shards: in the model, 47% of checks wait for a slow one. An asynchronous global index missed 76.9% of payments at 50 ms.", "lang": "text",
    "code": "local index, 64 shards     1 - 0.99^64 = 47% slow\nglobal index, async        76.9% missed at 50 ms"},
   {"say": "Keep a counter table sharded by card. The payment code writes the payment and adds 1 to the counter of its card, in the same request.", "lang": "kotlin",
    "code": "data class Velocity(val card: String, val minute: Long, val count: Int)\n\nfun pay(p: Payment) {\n    store.transact {\n        put(p)                                   // the shard of the payment id\n        increment(Velocity.key(p.card, p.minute)) // the shard of the card\n    }\n}"},
   {"say": "The check reads one key on one shard: the counter of the card for this minute and the minute before. Write down the drift risk: with no transaction, a crash between the two writes leaves the counter low.", "lang": "text",
    "code": "check card C   read Velocity(C, now) and Velocity(C, now - 1)\n               = 1 shard, fresh\nrisk           drift if the two writes are not in one transaction"}
  ]
 },
 "lab": {
  "title": "Build a local and a global index, then catch a stale read",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/shard/l04/Indexes.kt", f"{lab}/main/kotlin/sfz/shard/l04/FanOut.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.shard.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder, with no Docker. On the test Mac, all 7 tests failed. The tests use a `VirtualClock`.",
   "In `Indexes.kt`, write `LocalIndexTable.insert` and `findByCard`: one write touches 1 shard, and one search asks all 8.",
   "Write `GlobalIndexTable.insert`: store the payment now, and queue its entry for `clock.now + lagMillis`. Then write `findByCard`: apply each due entry first.",
   "In `FanOut.kt`, write `scatterMillis`. Run the tests again."
  ],
  "hints": [
   "`LocalIndexTable.insert`: `store(p)`, then `index[shardOf(p.id)].getOrPut(p.card) { mutableSetOf() } += p.id`, and return 1.",
   "`GlobalIndexTable.insert`: `pending += Pending(clock.now + lagMillis, seq++, p.card, p.id)`. The `seq` keeps entries with the same due time in write order.",
   "`scatterMillis`: draw one `shardMillis(rnd)` for each shard and return the largest."
  ],
  "done_when": "All 7 tests in `IndexesTest` pass."
 },
 "drill": {
  "title": "Count requests by hand",
  "minutes": 4,
  "prompt": "Payments are on 16 shards by payment id. Card C has 5 payments, on 4 different shards. Count the shard requests of one search by card with a local index, and with a global index that keeps no copy of the columns. Then count the shard writes of one payment with each index.",
  "answer": {"lang": "text", "src": "search, local index    16 requests (each shard, also the 12 with no payment)\nsearch, global index   1 index shard + 4 row shards = 5 requests\nwrite, local index     1 shard (row and entry together)\nwrite, global index    2 shards (row, then the entry on the index shard of card C)\n"}
 },
 "recap": [
  "A local index lives with its rows, so a write touches one shard and a search by card asked all 8 shards in the demo.",
  "A scatter-gather waits for its slowest shard: in the model, 9.7% of queries to 10 shards and 63.0% to 100 shards waited 50 ms.",
  "A global index is split by the indexed value, so a search asks one index shard. Each write touches a second shard, and an asynchronous index can miss a new write.",
  "Choose the index for each query by its rate, its fan-out and its need to see new writes. Keep a counter table when neither fits."
 ],
 "quiz": [
  {"q": "On a sharded MongoDB collection with shard key `merchant_id`, can a unique index on `email` stop two accounts with the same email?",
   "options": ["No: a unique index must be on the shard key or start with it", "Yes, MongoDB checks each shard",
               "Yes, if the index is hashed", "Only with 3 shards or fewer"],
   "answer": 0,
   "why": "The MongoDB manual says it. A sharded cluster enforces a unique constraint across shards only when the index is on the shard key or starts with it. A unique constraint on a hashed index is not allowed."},
  {"q": "Each shard is slow 1 time in 100. A query asks 10 shards and waits for all of them. About what share of queries is slow?",
   "options": ["1%", "About 10%", "About 50%", "10% of the time, each query is 10 times slower"],
   "answer": 1,
   "why": "A query is fast only if all 10 answers are fast: 0.99 to the power 10 is about 0.904. So about 9.6% are slow, and the demo counted 9.7%.",
   "from": "found-02"},
  {"q": "A DynamoDB app writes a payment, then at once queries a global secondary index by card. The payment is not in the result. Why?",
   "options": ["The write failed", "The query needs `ConsistentRead`", "The index has no capacity",
               "The index is updated asynchronously, and its reads are eventually consistent"],
   "answer": 3,
   "why": "The DynamoDB docs say that changes reach a global index within a fraction of a second under normal conditions. Index reads are eventually consistent. Read the item by its key when the code must see its own write."},
  {"q": "A payments table is sharded by shop. Which search uses one shard with a local index?",
   "options": ["The payments of card F, all shops", "The payments of shop `M-0042` with card F",
               "The payments of the last 5 minutes", "The count of payments over 100.00"],
   "answer": 1,
   "why": "The search names the partition key, the shop, so it goes to the shard of that shop and uses its local index there. The other three do not name the shop, so they ask each shard.",
   "from": "shard-01"},
  {"q": "A team builds a velocity counter table by card. The payment code writes the payment, then the counter, with no transaction. What can go wrong?",
   "options": ["Nothing: the counter is a cache", "The counter is always late by 50 ms",
               "A crash between the writes leaves the counter low", "The counter needs a scatter-gather"],
   "answer": 2,
   "why": "A hand-made index drifts when the two writes are not atomic. Keep them in one transaction, or build the counter from the change stream of the payments table."}
 ],
 "terms": [
  {"term": "Secondary index", "plain": "An index on a column that is not the partition key, such as the card."},
  {"term": "Local index (document-partitioned)", "plain": "Each shard indexes only its own rows. Writes stay on one shard; a search by the value asks each shard."},
  {"term": "Global index (term-partitioned)", "plain": "One index over all rows, split into shards by the indexed value. A search asks one index shard."},
  {"term": "Scatter-gather", "plain": "A read that asks many shards and merges the answers. It is as slow as its slowest shard."},
  {"term": "Projected attributes", "plain": "Columns copied into a DynamoDB index, so a search needs no fetch from the table."},
  {"term": "Drift", "plain": "A hand-made index that disagrees with its table after a write that did one half."}
 ],
 "explain_back": {
  "prompt": "A teammate wants a DynamoDB global secondary index on `card` for the fraud check, which must count the payment of 50 ms ago. Explain the risk, and suggest a design.",
  "answer": "A global secondary index is updated asynchronously. The docs say within a fraction of a second under normal conditions, and the reads are eventually consistent. So a check 50 ms after a payment can miss it: in our model, 76.9% of checks at 50 ms missed. A local index would be fresh, but it asks each shard, and with many shards the slow shard sets the time. I suggest a counter table sharded by card, which the payment code updates in the same transaction as the payment. The check then reads one key on one shard, and it is always fresh."
 },
 "deeper": {
  "minutes": 6,
  "body": "The MongoDB manual on query routing explains how `mongos` handles `limit` and `skip` in a scatter-gather. It passes the limit to each shard and applies it again to the merged result. It cannot pass the skip, so it fetches the skipped documents too.\n\nThe DynamoDB guide on global secondary indexes lists the cost of each kind of index write. A new, changed or deleted indexed value each has its own cost. Each case is one or two writes on the index.\n\nThe lesson \"Inside a search cluster: OpenSearch nodes, shards and replicas\" shows the extreme case of a local index. Each search asks each shard."
 },
 "sources": [
  {"title": "MongoDB manual: unique indexes", "url": MONGO_UNIQUE},
  {"title": "MongoDB manual: sharded cluster query routing", "url": MONGO_ROUTER},
  {"title": "DynamoDB developer guide: using global secondary indexes", "url": DDB_GSI},
  {"title": "Designing Data-Intensive Applications, 2nd edition, chapter 7 (Kleppmann and Riccomini)", "url": "https://dataintensive.net/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/shard04_stage.py)
from shard04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
