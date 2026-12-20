"""Lesson shard-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard02.py

The running example: 100,000 payment keys `pay-0` to `pay-99999` on a ring of MD5 positions (the lab,
labs/nosql/src/main/kotlin/sfz/shard/l02/HashRing.kt and the three demos), a real three-node Cassandra 5.0.9 ring
(labs/env/cassandra-cluster.yml), and shop M-0042 on Black Friday. Each number comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/shard-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, flow, figure
from shard02_ring import RING  # the measured output of the Cassandra box (brief/gen/shard02_ring.py)

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :nosql:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/shard/l02/demo/"
DYNAMO = "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"
CASS = "https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html"
TLP = "https://thelastpickle.com/blog/2021/01/29/impacts-of-changing-the-number-of-vnodes.html"
DDB_KEYS = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html"
DDB_SHARD = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-sharding.html"

# ------------------------------------------------------------------ part 1 (the video "consistent-hashing" sits here)
S0 = """Put the nodes on a ring of hash values, give each node many tokens, and each node owns close to a fair share.

The lesson on splitting data used `hash mod N`. That spreads keys until N changes. Consistent hashing fixes the change, and it comes from Dynamo, the Amazon design of 2007.

1. Bend each possible hash value into a circle: the ring.
2. Each node sits at the hash of its own name. That place is its token.
3. Each key sits at the hash of the key. It belongs to the first token at or after it, clockwise, wrapping past the top.

So a node owns the arc that ends at its token. A new node takes only the arc just before its token. No other key moves. "Consistent" means that most keys stay when the nodes change. It has nothing to do with consistent data.

One token per node is unfair. The demo puts six nodes on the ring with one token each. On the test Mac, `node-E` owned 44.0% of the ring and `node-C` owned 1.6%, where a fair share is 16.7%. Six random points on a circle leave some long gaps. The node at the end of the longest gap stores that share of the data and answers that share of the requests.

The fix is many tokens per node. Dynamo calls them virtual nodes. Node A takes T tokens, at the hashes of `node-A#0`, `node-A#1`, up to `node-A#T-1`. It owns T small arcs all round the ring. The sum of many random arcs is near its average. In the demo, the largest share fell to 18.6% with 64 tokens and to 17.4% with 256.

The fall is not smooth. With 16 random tokens, one node still owned 24.3%, more than with 4 tokens (23.4%). Random tokens are noisy when T is small. That is why Cassandra does not place its 16 tokens at random, as part 3 shows. Many tokens also handle a bigger machine: give it more tokens.

Next action: run the box, and guess the largest share with 16 tokens first."""

FIG0 = figure(
    "One token a node gives one node 44% of the ring",
    "The largest share of six nodes on a ring, for 1 to 256 tokens per node. A fair share is 16.7%.",
    bars([("1 token", 44.0, "44.0%", "lilac"), ("4 tokens", 23.4, "23.4%", "lilac"), ("16 tokens", 24.3, "24.3%", "lilac"),
          ("64 tokens", 18.6, "18.6%", "mint"), ("256 tokens", 17.4, "17.4%", "mint")],
         46, "Bar chart of the largest share of the ring: 44.0% with 1 token per node, 23.4% with 4, 24.3% with 16, "
             "18.6% with 64 and 17.4% with 256. A fair share is 16.7%.", 0, ref=(16.7, "fair 16.7%")),
    bars([("1 token", 44.0, "44.0%", "lilac"), ("4 tokens", 23.4, "23.4%", "lilac"), ("16 tokens", 24.3, "24.3%", "lilac"),
          ("64 tokens", 18.6, "18.6%", "mint"), ("256 tokens", 17.4, "17.4%", "mint")],
         46, "Bar chart of the largest share: 44.0% with 1 token, 23.4% with 4, 24.3% with 16, 18.6% with 64, "
             "17.4% with 256. Fair is 16.7%.", 0, wide=False),
    "Run of `RingBalanceDemo` on the test Mac. The tokens are MD5 positions of fixed names, so each run gives the same shares.")

# ------------------------------------------------------------------ part 2
S1 = """Add a fifth node to the ring, and fewer than one key in five moves, all to the new node. With many tokens, several old nodes give their keys at the same time.

A move is not free. The old owners copy the data of each moved key to the new node, and they serve payments at the same time. So two things count: how many keys move, and which nodes send them.

The demo places 100,000 keys on four nodes, adds `node-E`, and counts. On the test Mac:

- `hash mod S` moved 80,221 keys, and shuffled them among all five nodes.
- The ring with 1 token per node moved 43,894 keys, all from `node-D`. The one token of `node-E` landed in the long arc of `node-D`.
- The ring with 16 tokens per node moved 17,842 keys: 6,997 from A, 5,576 from B and 5,269 from D. C lost nothing in this run.

A node that leaves runs the same film backwards. Each of its arcs falls to the next token clockwise. With 16 tokens, those tokens belong to many nodes, so the load spreads. With 1 token, one neighbour takes all of it.

Two designs need no ring. Rendezvous hashing scores each node for each key with `hash(key + node)`, and the highest score wins. In the demo it moved 19,897 keys, about 5,000 from each old node. The price is one hash for each node on each lookup.

Jump consistent hash turns a key into a bucket number with a loop of a few lines and no table. It moved 19,792 keys, also from all four. Its limit: you can only add or remove the last bucket.

Copies need one more rule. A key is stored on N nodes, the first N that you meet clockwise. With virtual nodes, the next token often belongs to a node that is already on the list. Two copies on one machine die together. So the walk skips each node that is already on the list. Dynamo calls the result the preference list, and the lab's `preferenceList` builds it.

Next action: run the box, and find the line where one node gives up every moved key."""

FIG1 = figure(
    "mod S moves 80,221 keys; 16 tokens, 17,842",
    "Keys that change owner when a fifth node joins four, out of 100,000.",
    bars([("hash mod S", 80221, "80,221", "lilac"), ("ring, 1 token", 43894, "43,894", "lilac"),
          ("rendezvous", 19897, "19,897", "mint"), ("jump hash", 19792, "19,792", "mint"),
          ("ring, 16 tokens", 17842, "17,842", "mint")],
         82000, "Bar chart of keys moved when node-E joins: hash mod S 80,221, the ring with 1 token 43,894, rendezvous "
                "19,897, jump hash 19,792, the ring with 16 tokens 17,842. A fair move is 20,000.", 0,
         ref=(20000, "fair move 20,000")),
    bars([("hash mod S", 80221, "80,221", "lilac"), ("ring, 1 token", 43894, "43,894", "lilac"),
          ("rendezvous", 19897, "19,897", "mint"), ("jump hash", 19792, "19,792", "mint"),
          ("ring, 16 tokens", 17842, "17,842", "mint")],
         82000, "Bar chart of keys moved: hash mod S 80,221, ring with 1 token 43,894, rendezvous 19,897, jump hash 19,792, "
                "ring with 16 tokens 17,842.", 0, wide=False),
    "Run of `RingJoinDemo` on the test Mac. With 1 token, all 43,894 keys came from `node-D`.")

# ------------------------------------------------------------------ part 3
S2 = f"""Cassandra puts each key on a ring of 64-bit Murmur3 tokens and gives each node 16 tokens. It stores the copies on the next different nodes clockwise. You can read all of it on a running cluster.

The file `cassandra.yaml` in the image `cassandra:5.0.9` has these three lines:

- `partitioner: org.apache.cassandra.dht.Murmur3Partitioner`. Murmur3 is a fast hash for spreading keys.
- `num_tokens: 16`.
- `allocate_tokens_for_local_replication_factor: 3`.

The Cassandra docs give the history. Before release 3.0, tokens were random, so the default was 256 per node. Then a deterministic allocator came, which picks the tokens of a new node on purpose. With it, fewer tokens give an even ring.

Fewer tokens are better for repair. The docs say that each token adds up to `2 * (RF - 1)` neighbours, and repair operations grow with the tokens. RF is the replication factor, the number of copies.

Fewer tokens also fail better. The Last Pickle tested six nodes with RF 3, read at `LOCAL_QUORUM`, and stopped two nodes. With 1 token per node, all data stayed readable. With 3 tokens per node, 33.3% of the data was not readable. With many arcs per node, nearly each pair of nodes shares some arc, so any two failures leave some rows with one copy.

The box reads the ring of the three-node lab cluster. On the test Mac, `nodetool ring` listed {RING["tokens"]} tokens, 16 for each node. `token(account_id)` gave `A-1001` the token {RING["token"]}. That number depends only on the key, so each Cassandra cluster computes the same one.

Then follow the walk, as the figure shows. {RING["walk"]} `nodetool getendpoints` printed the same three nodes in the same order.

With three nodes and RF 3, each node holds each row, so the order is the point here, not the set.

`NetworkTopologyStrategy`, the strategy of the lab keyspace, also puts the copies on different racks, when the racks are at least as many as the copies.

Next action: start the cluster in the box. It takes some minutes, so read on while it starts."""

FIG2 = figure(
    "The walk keeps the next three different nodes",
    "The tokens after the token of `A-1001`, clockwise, on the three-node lab cluster.",
    flow("Flow in four stages: the token of A-1001, then " + RING["flow_label"],
         RING["flow"], wide=True),
    flow("Flow in four stages: the token of A-1001, then " + RING["flow_label"],
         RING["flow"], wide=False),
    "From `nodetool ring` and `nodetool getendpoints` on the test Mac, Cassandra 5.0.9. Your tokens can be different.")

TRY2 = {"lang": "bash", "title": "from the labs folder", "src": """docker compose -f env/cassandra-cluster.yml up -d --wait
docker compose -f env/cassandra-cluster.yml exec cass1 cqlsh -f /sfz/nosql-06-balances.cql
docker compose -f env/cassandra-cluster.yml exec cass1 nodetool ring
docker compose -f env/cassandra-cluster.yml exec cass1 cqlsh -e "SELECT account_id, token(account_id) FROM payments.balances;"
docker compose -f env/cassandra-cluster.yml exec cass1 nodetool getendpoints payments balances A-1001
docker compose -f env/cassandra-cluster.yml down -v
"""}

# ------------------------------------------------------------------ part 4
S3 = """Count the requests of each partition key, and split a key that is over the limit of one partition into several keys. Tokens balance keys, and one busy key is still one key.

On Black Friday, shop `M-0042` takes 4,000 payments a second, a fifth of all. In the lesson on DynamoDB single-table design, the payments got an index by shop, `byMerchant`, with the shop id as its partition key. So all 4,000 index writes a second have one partition key, and one partition key lives in one partition.

The DynamoDB docs give the limit: a partition delivers at most 1,000 write units and 3,000 read units a second. One write unit is one write of an item up to 1 KB. So about 3,000 of the 4,000 writes a second are throttled, whatever the capacity of the table.

The demo puts six nodes on a ring with 256 tokens each, and sends one second of Black Friday writes: 20,000 payments over 2,000 shops. On the test Mac, the key `MERCH#M-0042` got 4,000 writes, and its node got 6,777 while the other nodes got 2,489 to 2,906. More tokens or a split cannot help. One item is in one partition.

First, find the busy keys. Count the requests of each partition key in each second, and compare each count with the limit of one partition. The lab builds that counter. In production, DynamoDB has CloudWatch Contributor Insights and Cassandra has `nodetool toppartitions`.

Then split the busy key. That is write sharding: write under `MERCH#M-0042#0` to `MERCH#M-0042#9`. The AWS docs give two ways to choose the suffix. A random suffix spreads well, but a reader cannot find one item again. A calculated suffix, here `hash(paymentId) mod 10`, spreads too, and a reader can compute it again. In the demo, the busiest of the 10 keys got 454 writes, under the limit.

The price moves to the reads. "The failed payments of `M-0042` since 09:00" is now 10 queries, one for each suffix, and your code merges the answers. That is a scatter-gather read. Split only the keys that your counts say are busy.

Next action: run the box, and compare the busiest key in the two runs."""

FIG3 = figure(
    "Ten suffixes cut the hottest key to 454 of 4,000",
    "Writes in one second to the busiest partition key, against the limit of one DynamoDB partition.",
    bars([("MERCH#M-0042", 4000, "4,000", "lilac"), ("busiest of 10 suffixes", 454, "454", "mint")],
         4200, "Bar chart. In one second of Black Friday writes, the key MERCH#M-0042 gets 4,000 writes. With 10 "
               "calculated suffixes, the busiest key gets 454. The limit of one partition is 1,000.", 0,
         ref=(1000, "1,000 a second: one partition")),
    bars([("MERCH#M-0042", 4000, "4,000", "lilac"), ("busiest of 10 suffixes", 454, "454", "mint")],
         4200, "Bar chart. MERCH#M-0042 gets 4,000 writes in one second. With 10 suffixes, the busiest key gets 454. "
               "The limit is 1,000.", 0, wide=False),
    "Run of `HotKeyDemo` on the test Mac. The limit is from the DynamoDB developer guide.")

# ------------------------------------------------------------------ outputs
BAL_OUT = """one token per node:
  node-A owns  13.6%
  node-B owns  26.1%
  node-C owns   1.6%
  node-D owns   7.9%
  node-E owns  44.0%
  node-F owns   6.8%
tokens per node   smallest share   largest share   largest / fair (16.7%)
              1             1.6%           44.0%                   2.64
              4            12.8%           23.4%                   1.40
             16             9.3%           24.3%                   1.46
             64            15.2%           18.6%                   1.12
            256            16.1%           17.4%                   1.04"""
JOIN_OUT = """hash mod S, 4 -> 5 nodes: 80,221 of 100,000 keys move
ring,  1 token(s) per node: 43,894 keys move, all to node-E; given up by {node-D=43894}
ring, 16 token(s) per node: 17,842 keys move, all to node-E; given up by {node-A=6997, node-B=5576, node-D=5269}
jump hash:               19,792 keys move, all to node-E; given up by {node-A=4991, node-B=5019, node-C=4895, node-D=4887}
rendezvous:              19,897 keys move, all to node-E; given up by {node-A=5051, node-B=4880, node-C=4967, node-D=4999}"""
HOT_OUT = """partition key MERCH#<merchant>:
  writes per node: {node-1=2553, node-2=2778, node-3=6777, node-4=2489, node-5=2906, node-6=2497}
  busiest key: MERCH#M-0042 with 4000 writes; keys over 1,000: 1
partition key MERCH#<merchant>#<shard of 10>:
  writes per node: {node-1=3557, node-2=2712, node-3=3206, node-4=2828, node-5=2821, node-6=4876}
  busiest key: MERCH#M-0042#5 with 454 writes; keys over 1,000: 0"""

L = {
 "id": "shard-02",
 "format": 2,
 "title": "Partitioning: consistent hashing and hot keys",
 "minutes": 55,
 "goal": "By the end, you can build a hash ring with virtual nodes, and say which nodes give keys when a node joins. You can read a real Cassandra ring, and split a hot key.",
 "before": [
  {"id": "shard-01", "idea": "With `hash mod N`, the shard of a key is the remainder of its hash after a division by the shard count."},
  {"id": "repl-07", "idea": "In a leaderless store, each key has N copies, and a read or a write waits for a number of them."},
  {"id": "model-04", "idea": "A DynamoDB index by shop puts each item of one shop under one partition key."}
 ],
 "warmup": {
  "q": "Six nodes each take one token on a ring of MD5 positions, and each owns the arc that ends at its token. On the test Mac, what share did the luckiest node own?",
  "options": ["16.7%, a fair sixth", "About 20%", "44.0%", "It depends on how many keys you store"],
  "answer": 2,
  "why": "`RingBalanceDemo` gave `node-E` 44.0% and `node-C` 1.6%. Six random points on a circle leave some long gaps, and the node at the end of the longest gap owns it. The keys only fill the arcs: the share comes from where the tokens sit."
 },
 "sections": [
  {"h": "A ring with many tokens per node", "body": S0, "figure": FIG0,
   "refs": [{"title": "DeCandia et al.: Dynamo, Amazon's Highly Available Key-value Store (SOSP 2007)", "url": DYNAMO, "kind": "read"}],
   "try": {"title": "Measure shares with 1 to 256 tokens", "minutes": 3,
    "steps": ["Read `RingBalanceDemo.kt`. It builds the ring as a `TreeMap` from token to node, with T tokens per node.",
              "Guess the largest share with 16 tokens: nearer 44% or nearer 16.7%?",
              "Run it from the `labs` folder. No Docker is needed."],
    "code": kt(D + "RingBalanceDemo.kt", "sfz.shard.l02.demo.RingBalanceDemoKt"),
    "expect": "```text\n" + BAL_OUT + "\n```\n\nThe largest share falls from 44.0% to 17.4%, and 16 tokens are worse than 4 in this run."}},
  {"h": "A join takes keys from token neighbours", "body": S1, "figure": FIG1,
   "refs": [{"title": "Lamping and Veach: A Fast, Minimal Memory, Consistent Hash Algorithm (2014)", "url": "https://arxiv.org/abs/1406.2294", "kind": "read"}],
   "try": {"title": "Count what moves when node-E joins", "minutes": 3,
    "steps": ["Read `RingJoinDemo.kt`. It adds `node-E` to four nodes and counts the keys that change owner, for five schemes.",
              "Guess which scheme moves the most keys, and which ones take keys from all four old nodes.",
              "Run it from the `labs` folder."],
    "code": kt(D + "RingJoinDemo.kt", "sfz.shard.l02.demo.RingJoinDemoKt"),
    "expect": "```text\n" + JOIN_OUT + "\n```\n\nEach scheme except `hash mod S` moves keys only to `node-E`. Jump hash and rendezvous take about 5,000 from each old node."}},
  {"h": "Cassandra: Murmur3 and 16 tokens", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Cassandra: Dynamo architecture (tokens, vnodes, replication)", "url": CASS, "kind": "docs"},
            {"title": "The Last Pickle: the impacts of changing the number of vnodes in Apache Cassandra", "url": TLP, "kind": "read"}],
   "try": {"title": "Find the copies of A-1001", "minutes": 8,
    "steps": ["From the `labs` folder, start the three-node cluster with the first line. It needs about 3 GB of Docker memory.",
              "Load the table, print the ring, and print the tokens of the rows.",
              "Find the token of `A-1001` in the ring, and write the three nodes that you expect, in order.",
              "Check with `nodetool getendpoints`. Then stop the cluster with the last line."],
    "code": TRY2,
    "expect": RING["expect"]}},
  {"h": "The ring spreads keys, not requests", "body": S3, "figure": FIG3,
   "refs": [{"title": "DynamoDB developer guide: partition key design (partition limits)", "url": DDB_KEYS, "kind": "docs"},
            {"title": "DynamoDB developer guide: using write sharding", "url": DDB_SHARD, "kind": "docs"}],
   "try": {"title": "Overload one node, then shard the key", "minutes": 3,
    "steps": ["Read `HotKeyDemo.kt`. It sends one second of Black Friday writes to six nodes with 256 tokens each.",
              "Guess the busiest key and the busiest node, keyed by shop, then with 10 suffixes.",
              "Run it from the `labs` folder."],
    "code": kt(D + "HotKeyDemo.kt", "sfz.shard.l02.demo.HotKeyDemoKt"),
    "expect": "```text\n" + HOT_OUT + "\n```\n\nKeyed by shop, one key gets 4,000 writes and its node 6,777. With 10 suffixes, no key is over 1,000. The nodes are still not equal in one second: `node-6` got 4,876, because 10 keys are few points on the ring."}}
 ],
 "analogy": "The ring is a clock face. Each node puts marks on the rim, and a key walks clockwise from its own place to the next mark. With one mark for each node, one node can own the gap from one o'clock to six. With 16 marks each, the gaps are short and the nodes are even. A new node puts its marks in the gaps of others, and only the keys in front of those marks move.\n\nThe picture breaks at a busy key. A gap on the clock counts places, not visits. One key that gets a fifth of all requests fills its node, however short the gap.",
 "in_your_world": "You meet the ring in Cassandra, ScyllaDB and many client-side caches, such as a memcached client that picks a server. Run `nodetool status` on a Cassandra cluster and read the column `Owns`: an uneven column means a bad token plan. On DynamoDB, turn on CloudWatch Contributor Insights before a sale, and look for a partition key near 1,000 writes a second.",
 "mistake": "The usual mistake is to add nodes or tokens to fix a hot key. Tokens balance the keys, and the hot key is one key on one node. Find it with a count of requests for each key in each second. Then split that key with a calculated suffix, and accept the scatter-gather read.",
 "worked": {
  "title": "Shard the index of M-0042 for Black Friday",
  "steps": [
   {"say": "Start from numbers. The peak of `M-0042` is 4,000 index writes a second, and each item is under 1 KB, so each write costs 1 write unit.", "lang": "text",
    "code": "peak writes        4,000 / s\nwrite units each   1          (item under 1 KB)\nper partition      1,000 / s  (DynamoDB developer guide)\nminimum suffixes   4,000 / 1,000 = 4\nchosen             10         (room for a bigger peak)"},
   {"say": "On the write side, compute the suffix from the payment id. The same payment always gets the same suffix, so a lookup computes it again.", "lang": "kotlin",
    "code": "fun suffixOf(paymentId: String): Int =\n    Math.floorMod(HashRing.position(paymentId), 10L).toInt()\n\nval pk = \"MERCH#M-0042#\" + suffixOf(p.paymentId)"},
   {"say": "On the read side, ask each of the 10 keys for a full page, because the newest 50 can all be on one key. Then merge by time.", "lang": "kotlin",
    "code": "suspend fun failed(merchant: String, from: Instant, limit: Int): List<Payment> = coroutineScope {\n    (0 until 10)\n        .map { s -> async(Dispatchers.IO) { queryKey(\"MERCH#$merchant#$s\", \"FAILED\", from, limit) } }\n        .awaitAll()\n        .flatten()\n        .sortedByDescending { it.createdAt }\n        .take(limit)\n}"},
   {"say": "Check the bill. Writes now go to 10 keys. The read of one shop costs 10 queries in place of one. Do it for the shops that your counts mark as hot, not for each shop.", "lang": "text",
    "code": "writes   4,000 / s over 10 keys, busiest 454 in the demo\nreads    10 queries for each page of M-0042\nother shops   1 key, 1 query"}
  ]
 },
 "lab": {
  "title": "Build a ring with virtual nodes, then catch a hot key",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/shard/l02/HashRing.kt", f"{lab}/main/kotlin/sfz/shard/l02/HotKeys.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.shard.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder, with no Docker. On the test Mac, 12 of 13 tests failed. The test of `hash mod S` passes, because `modOwner` is given.",
   "In `HashRing.kt`, write `addNode` and `ownerOf`: one `TreeMap` lookup, and a wrap past the top of the ring.",
   "Write `preferenceList`: walk the tokens clockwise from the key, wrap one time, and keep different nodes until you have `n`.",
   "In `HotKeys.kt`, write `HotKeyDetector.record` and `hotKeys`, then `WriteSharding.shardKey`. Run the tests again."
  ],
  "hints": [
   "`tokens.ceilingEntry(position(key)) ?: tokens.firstEntry()` is the owner token, with the wrap.",
   "For the walk, chain `tokens.tailMap(position(key), true).values` and `tokens.values` as sequences, and collect into a `LinkedHashSet` until it has `minOf(n, nodes.size)` items.",
   "A position can be negative, so use `Math.floorMod`, not `%`. The second of a time is `Math.floorDiv(atMillis, 1000L)`."
  ],
  "done_when": "All 13 tests in `HashRingTest` and `HotKeysTest` pass."
 },
 "drill": {
  "title": "The owner and the preference list",
  "minutes": 4,
  "prompt": "Close the lab. Write `ownerOf(key)` and `preferenceList(key, n)` for a `TreeMap<Long, String>` of tokens. The list keeps n different nodes in ring order, owner first.",
  "answer": {"lang": "kotlin", "src": "fun ownerOf(tokens: TreeMap<Long, String>, key: String): String =\n    (tokens.ceilingEntry(position(key)) ?: tokens.firstEntry()).value // wrap past the top\n\nfun preferenceList(tokens: TreeMap<Long, String>, key: String, n: Int): List<String> {\n    val want = minOf(n, tokens.values.toSet().size)\n    val out = LinkedHashSet<String>()\n    for (node in tokens.tailMap(position(key), true).values.asSequence() + tokens.values.asSequence()) {\n        out += node // a node that is on the list already is skipped\n        if (out.size == want) break\n    }\n    return out.toList()\n}\n"}
 },
 "recap": [
  "A ring puts nodes and keys on one circle of hash values. With one token per node, one node got 44.0% of the ring in the demo.",
  "When a fifth node joins, the ring with 16 tokens moved 17,842 of 100,000 keys from three nodes, and `hash mod S` moved 80,221.",
  "Cassandra 5.0.9 hashes keys with Murmur3, gives each node 16 tokens from an allocator, and stores the copies on the next different nodes clockwise.",
  "Tokens balance keys, not requests: a hot key needs a count for each key and a split into calculated suffixes, with a scatter-gather read."
 ],
 "quiz": [
  {"q": "Four nodes have one token each. A fifth node joins with one token. Which nodes give it keys?",
   "options": ["Exactly one: the owner of the arc where the new token lands", "All four, about a quarter each",
               "None, until a background job rebalances", "All of them, because about 80% of keys move"],
   "answer": 0,
   "why": "The new node takes the arc between the token before it and its own token, and that arc had one owner. In the demo, all 43,894 moved keys came from `node-D`. The 80% is `hash mod S`."},
  {"q": "Walking clockwise from the token of a key, you meet tokens of cass2, cass2, cass1, cass2, cass3. RF is 3. Which nodes hold the key?",
   "options": ["cass2, cass2 and cass1", "cass2, cass1 and cass3", "cass1, cass2 and cass3, in name order", "cass2 only"],
   "answer": 1,
   "why": "The walk keeps the first three different nodes and skips a node that is on the list already. Two copies on cass2 die together."},
  {"q": "A Cassandra cluster with 16 tokens per node loses one node for good. Where does its share of the ring go?",
   "options": ["All to the next node clockwise", "Nowhere, until the node comes back",
               "Each key is hashed again onto the other nodes", "In slices to many nodes, one slice for each of its tokens"],
   "answer": 3,
   "why": "Each of its 16 arcs falls to the next token clockwise, and those tokens belong to many nodes. With one token per node, one neighbour takes all of it."},
  {"q": "Each payment adds to one total item of its shop in DynamoDB, 4,000 updates a second on one item. What fixes the throttling?",
   "options": ["On-demand capacity for the table", "Wait for DynamoDB to split the partition",
               "Keep 10 total items, add to the one that the payment id picks, and sum the 10 on read",
               "More read capacity on the index"],
   "answer": 2,
   "why": "One item is in one partition, and a partition takes at most 1,000 write units a second. Capacity mode and splits do not change that. Ten items with a calculated suffix spread the writes, and the read sums them.",
   "from": "model-04"},
  {"q": "In a leaderless store with N = 3, the virtual nodes of one machine own two neighbour tokens. What must the walk for the copies do?",
   "options": ["Store two copies on that machine", "Skip the second token and go on to a different machine",
               "Stop at two copies", "Pick the third copy at random"],
   "answer": 1,
   "why": "Copies on one machine die together, so N = 3 must mean three machines. Dynamo and Cassandra skip tokens of a machine that is on the list already.",
   "from": "repl-07"}
 ],
 "terms": [
  {"term": "Consistent hashing", "plain": "Nodes and keys on one ring of hash values. A key belongs to the next token clockwise, so a change of nodes moves few keys."},
  {"term": "Token", "plain": "A place of a node on the ring. The node owns the arc that ends at its token."},
  {"term": "Virtual nodes", "plain": "Many tokens for each node, so each node owns many small arcs and a fair share."},
  {"term": "Preference list", "plain": "The N different nodes that hold the copies of a key, found by a walk clockwise from the key."},
  {"term": "Hot key", "plain": "One partition key with more requests than one partition can take."},
  {"term": "Write sharding", "plain": "A suffix on a hot key, so its writes go to several partition keys. Reads ask each suffix and merge."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our DynamoDB table throttles on Black Friday. We can add capacity, or move to Cassandra with 256 tokens per node.\" Explain why neither helps, and what does.",
  "answer": "The throttled writes all have one partition key, the index key of the big shop. One key lives in one partition, and a DynamoDB partition takes at most 1,000 write units a second, whatever the table capacity. Tokens in Cassandra balance keys over nodes, and this is one key, so it stays on one node too. The fix is to count the requests of each key, find the hot one, and write it under 10 calculated suffixes. In our demo, the busiest key fell from 4,000 writes a second to 454. Reads of that shop then ask the 10 keys and merge the answers, so we do it only for the shops that the counts mark as hot."
 },
 "deeper": {
  "minutes": 8,
  "body": "The Dynamo paper, section 6.2, describes three ways that Amazon divided the ring over time. The third used equal partitions and a fixed number of tokens per node. The last gave the best balance in their measurements. The lesson \"Rebalancing and request routing\" builds the same idea: many fixed partitions, moved whole.\n\nThe Cassandra docs explain the deterministic token allocator, and why a cluster with few tokens repairs faster.\n\nThe lesson \"Inside a Cassandra cluster: the token ring, gossip and failure detection\" opens the ring of a real cluster further, with gossip."
 },
 "sources": [
  {"title": "DeCandia et al.: Dynamo, Amazon's Highly Available Key-value Store (SOSP 2007)", "url": DYNAMO},
  {"title": "Apache Cassandra: Dynamo architecture", "url": CASS},
  {"title": "The Last Pickle: the impacts of changing the number of vnodes in Apache Cassandra", "url": TLP},
  {"title": "DynamoDB developer guide: best practices for partition keys", "url": DDB_KEYS},
  {"title": "DynamoDB developer guide: using write sharding", "url": DDB_SHARD}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/shard02_stage.py)
from shard02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
