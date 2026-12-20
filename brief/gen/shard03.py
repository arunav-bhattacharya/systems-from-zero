"""Lesson shard-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard03.py

The running example: 100,000 payment keys on 10 nodes, then an eleventh node (labs/sim, package sfz.shard.l03 and its
four demos). Each number comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs
are listed in brief/retrofit/shard-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, flow, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/shard/l03/demo/"
RESHARD = "https://www.notion.com/blog/the-great-re-shard"
NOTION = "https://www.notion.com/blog/sharding-postgres-at-notion"
MONGO_PART = "https://www.mongodb.com/docs/manual/core/sharding-data-partitioning/"
REDIS_SPEC = "https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/"
DYNAMO = "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"

# ------------------------------------------------------------------ part 1
S0 = """Do not place keys with `hash mod N` if N can change. One more node moves almost each key.

A key stays only if `h mod 10` equals `h mod 11`. The two remainders repeat each 110 numbers, and they agree only for 0 to 9. So 10 keys of each 110 stay, and about 91% move. On the test Mac, the demo moved 91,032 of 100,000 keys when an eleventh node joined.

A move is not free. The bytes of each moved key cross the network, and the old and new owners serve requests during the copy. The new node needs only its fair share, 1/11 of the data. That is the least that any design can move. Each key above it goes from one old node to another old node, and that is waste.

Rebalancing is a move that gives each node a fair share. A good design meets three goals when a node joins:

1. It moves about 1/(N+1) of the data, the fair share of the new node.
2. Each moved key goes to the new node.
3. Many old nodes share the sending, so no single disk or link does all of it.

The demo also tries three better designs. 1,000 fixed partitions moved 8,955 keys (9.0%) from all 10 old nodes. The ring of the lesson on consistent hashing moved 9,212 keys with 1 token per node, all from 1 sender. With 16 tokens per node, it moved 10,230 keys from 9 senders. Each one sent all moved keys to `node-11`.

The next parts cover the designs that real stores use: fixed partitions, ranges that split, and who decides a move. The last part asks how a request finds a key after a move.

Next action: run the box, and guess the share of `hash mod N` first."""

FIG0 = figure(
    "hash mod N moves 91,032 of 100,000 keys",
    "Keys that change owner when an eleventh node joins ten, out of 100,000.",
    bars([("hash mod N", 91032, "91,032", "lilac"), ("ring, 16 tokens", 10230, "10,230", "mint"),
          ("ring, 1 token", 9212, "9,212", "mint"), ("1,000 partitions", 8955, "8,955", "mint")],
         93000, "Bar chart of keys moved when node-11 joins: hash mod N 91,032, the ring with 16 tokens 10,230, the ring "
                "with 1 token 9,212, 1,000 fixed partitions 8,955. The fair share is about 9,091.", 0,
         ref=(9091, "fair share 9,091")),
    bars([("hash mod N", 91032, "91,032", "lilac"), ("ring, 16 tokens", 10230, "10,230", "mint"),
          ("ring, 1 token", 9212, "9,212", "mint"), ("1,000 partitions", 8955, "8,955", "mint")],
         93000, "Bar chart of keys moved: hash mod N 91,032, ring with 16 tokens 10,230, ring with 1 token 9,212, "
                "1,000 partitions 8,955.", 0, wide=False),
    "Run of `RebalanceDemo` on the test Mac. The ring with 1 token got all its keys from 1 sender.")

# ------------------------------------------------------------------ part 2 (the video "rebalancing" sits here)
S1 = """Hash each key to one of P fixed partitions, with P far above the node count, and move whole partitions. A key never changes its partition, so a join moves only the partitions that change owner.

The first map of the lesson on splitting data becomes two steps:

1. Key to partition: `hash mod P`. P is chosen one time, when the system is created, for example 1,000 for 10 nodes.
2. Partition to node: a table, 100 partitions for each node.

When `node-11` joins, it takes whole partitions from the busiest nodes until it holds its share: 1,000 / 11, rounded down, is 90 partitions. Only the keys of those 90 partitions move. In the demo, that was 8,955 keys, sent by all 10 old nodes.

A partition is a good unit to move. It is a set of files that the old owner copies while it still serves. Then the table names the new owner, and the old owner drops its copy, as the figure shows.

Redis Cluster uses this design with 16,384 hash slots, as the lesson on Redis Cluster showed. Notion runs 480 logical shards on PostgreSQL. When it went from 32 to 96 machines, whole shards moved, and the count of 480 stayed.

Why 480? With P partitions on N nodes, the busiest node holds P/N rounded up. The demo prints both counts. On the test Mac, 480 partitions spread exactly over each node count of the demo but 13. With 512 partitions on 96 nodes, the demo gave 5 to 6 per node, so the busiest node carried 1.13 times the average.

P is chosen one time, and that is the price. With 12 partitions, a thirteenth node holds nothing, so more nodes stop helping. A change of P changes `hash mod P` for most keys, so it is a full move of the data. Choose P for the size of the system in some years, with many divisors.

Next action: run the box, and find the node counts where 512 is not even."""

def fig1(wide):
    return sequence(
        "Sequence with three parties: node-11 joins and the partition map assigns it 90 partitions. node-11 copies "
        "the files of partition 7 from node-3. Then the map names node-11 as the owner of partition 7, and node-3 drops its copy.",
        [("node-11", "mint"), ("node-3", "lilac"), (("Partition map", "Map"), "butter")],
        [("call", 0, 2, "join"), ("reply", 2, 0, ("take 90 partitions", "take 90")),
         ("call", 0, 1, ("copy partition 7", "copy p7")), ("reply", 1, 0, ("files of partition 7", "files of p7")),
         ("call*", 0, 2, ("partition 7 is mine", "p7 is mine")), ("note", 1, ("drops partition 7", "drops p7"), "stone")],
        wide=wide)

FIG1 = figure(
    "Whole partitions move, then the map switches",
    "One partition moves to the new node, from the top to the bottom. 89 more go the same way.",
    fig1(True), fig1(False),
    "The order of `FixedPartitions.addNode` in the lab, one partition at a time from the busiest node.")

# ------------------------------------------------------------------ part 3
S2 = """In a store with sorted key ranges, let a range split in two when it grows past a size limit. Then the number of partitions follows the data.

A range store cannot fix P in advance. A range holds the keys that fall into it, and nobody knows that ahead of time. So the store splits. A range that passes its limit is cut at its median key, and each half is a range of its own. MongoDB uses ranges of 128 MB by default, and you can change the size.

A split moves nothing between machines. It makes a new unit that can move. A new node then takes whole ranges, as with fixed partitions. A small table has a few ranges, and a big table has thousands.

The lab builds this in `DynamicRanges.kt`. Its tests check three facts:

1. A range splits at its median when it passes `maxKeys`.
2. The number of ranges follows the amount of data.
3. Time-ordered keys always land in the last range, however often it splits.

The third fact is the hot spot of the lesson on splitting data. A split makes a new last range, and each new key goes there.

Cassandra takes a third path: the number of ranges grows with the nodes. Each node has 16 tokens, so 10 nodes make 160 ranges, and an eleventh node cuts 16 more out of the ranges of others.

MongoDB moves ranges with a balancer. When the gap between the largest and the smallest shard passes a threshold, the balancer migrates ranges. A single shard takes part in only one migration at a time, so a move does not swamp one node.

Next action: open `DynamicRanges.kt`, and read the KDoc of `insert`."""

FIG2 = figure(
    "A range splits at its median, then moves whole",
    "One key range from its first key to a move, from left to right.",
    flow("Flow in four stages: one range holds up to maxKeys keys; one more key passes the limit; the range splits at "
         "its median key into two ranges; a new node takes one whole range.",
         [("one range", "up to maxKeys", "lilac"), ("one key more", "passes the limit", "peach"),
          ("split", "at the median key", "acc"), ("new node", "takes one range", "mint")], wide=True),
    flow("Flow in four stages: one range, one key more passes the limit, a split at the median gives two ranges, a new "
         "node takes one whole range.",
         [("one range", "up to maxKeys keys", "lilac"), ("one key more", "passes the limit", "peach"),
          ("split", "at the median key", "acc"), ("new node", "takes a whole range", "mint")], wide=False),
    "The rules of `DynamicRanges` in the lab. MongoDB splits at 128 MB by default.")

# ------------------------------------------------------------------ part 4
S3 = """Let a person approve a move that a failure detector starts. An automatic move of the partitions of a slow node can take the full cluster down.

A store can decide a move alone, or it can propose a plan for a person to approve. Moving alone is easy, and it fails in one known way. Each node sends a heartbeat, a short "I am alive" message, at a fixed interval. A failure detector calls a node dead when its heartbeats are late.

Now one node is overloaded, by a hot partition. Its answers slow down, its heartbeats are late, and the detector calls it dead. The rebalancer moves its partitions to the others, which were busy already. Now they are overloaded too, and the detector calls them dead. That is a cascading failure: the fix spreads the overload.

The demo runs it. Five nodes hold 20 partitions of 220 requests a second, so each node carries 880 against a limit of 1,000. At second 1, partition 7 on `node-3` jumps to 660, and `node-3` carries 1,320. On the test Mac:

- With automatic moves, the cluster served 4,520 of 4,840 requests a second at second 1, then 4,000, then 0 at second 3.
- With an alert to a person and no move, it served 4,520 of 4,840 in each second.

Dynamo, the Amazon design of 2007, used an explicit mechanism: an administrator adds or removes a node with a command. A node that drops out for some minutes then starts no flood of copying. MongoDB moves alone, with the limit of one migration for each shard at a time. For a peak that you can see, such as a big sale, move the partitions by hand before it, while the cluster is quiet.

Next action: run the box, and find the second where the automatic cluster stops."""

FIG3 = figure(
    "Only the alert keeps 4,520 requests a second",
    "Requests served a second, out of 4,840, after one partition triples at second 1.",
    bars([("Automatic, second 1", 4520, "4,520", "lilac"), ("Automatic, second 2", 4000, "4,000", "lilac"),
          ("Automatic, second 3", 0, "0", "lilac"), ("Alert only, second 3", 4520, "4,520", "mint")],
         4840, "Bar chart of requests served a second. With automatic moves: 4,520 at second 1, 4,000 at second 2 and 0 at "
               "second 3. With an alert only: 4,520 at second 3.", 3, ref=(4840, "offered 4,840")),
    bars([("Automatic, second 1", 4520, "4,520", "lilac"), ("Automatic, second 2", 4000, "4,000", "lilac"),
          ("Automatic, second 3", 0, "0", "lilac"), ("Alert only, second 3", 4520, "4,520", "mint")],
         4840, "Bar chart of requests served: automatic 4,520, 4,000, then 0 at second 3. Alert only: 4,520 at second 3.",
         3, wide=False),
    "Run of `CascadeDemo` on the test Mac. A node over 1,000 requests a second misses its health checks.")

# ------------------------------------------------------------------ part 5
S4 = """Send each request to the node that your map names, and follow the redirect when the map is old. In Redis Cluster, a request costs at most one extra hop during a move.

Partitions move, so a program cannot hard-code where a key lives. Something holds the map from partition to node. The Dynamo paper names two ways for a client, and stores use three:

1. Ask any node. It forwards the request to the owner. Cassandra works this way: each node keeps the full token map.
2. Ask a router that knows the map and stores no data. MongoDB has `mongos`.
3. Keep the map in the client library, and go straight to the owner. That saves a hop. A Redis Cluster client keeps the slot map.

Each copy of the map goes stale when a partition moves. So the real question is what a node does with a request for a key that it does not own. The Redis Cluster specification gives two answers:

- `MOVED <slot> <node>`: the slot lives there now. The client updates its slot map and sends the request again.
- `ASK <slot> <node>`: during a move, this key is on the new node already. The client sends this one request to the new node, after the command `ASKING`. It does not update its map, because most of the slot is still on the old node.

The demo moves slot 0 from node A to node C while a client reads three keys. On the test Mac, `pay-103` got `ASK 0 C` after its copy, and the client map still said A. After the move, `pay-103` got `MOVED 0 C`, the map switched to C, and the next two reads went to C with no redirect. Each read returned its value.

Next action: run the box, and mark each line where the client map changes."""

def fig4(wide):
    return sequence(
        "Sequence with three parties: the client sends GET pay-103 to node A and gets ASK 0 C. It sends ASKING and the GET to "
        "node C and gets the value, and its map still says A. After the move, A answers MOVED 0 C, the client map switches "
        "to C, and C returns the value.",
        [("Client", "sky"), ("Node A", "lilac"), ("Node C", "lilac")],
        [("call", 0, 1, "GET pay-103"), ("reply", 1, 0, "ASK 0 C"), ("call", 0, 2, ("ASKING, GET pay-103", "ASKING, GET")),
         ("reply", 2, 0, "value"), ("note", 0, ("map: slot 0 on A", "map: A"), "stone"),
         ("call", 0, 1, "GET pay-103"), ("reply*", 1, 0, "MOVED 0 C"), ("note", 0, ("map: slot 0 on C", "map: C"), "sky"),
         ("call", 0, 2, "GET pay-103"), ("reply", 2, 0, "value")], wide=wide)

FIG4 = figure(
    "ASK sends one request; MOVED changes the map",
    "Two reads of `pay-103`, during the move of slot 0 and after it, from the top to the bottom.",
    fig4(True), fig4(False),
    "The hops of `RedirectDemo` on the test Mac. The rules are from the Redis Cluster specification.")

# ------------------------------------------------------------------ outputs
REB_OUT = """hash mod N                 91,032 keys move (91.0%),  9,150 of them to node-11, sent by 10 nodes
1,000 fixed partitions      8,955 keys move ( 9.0%),  8,955 of them to node-11, sent by 10 nodes
ring, 1 token(s) per node   9,212 keys move ( 9.2%),  9,212 of them to node-11, sent by  1 node
ring, 16 token(s) per node 10,230 keys move (10.2%), 10,230 of them to node-11, sent by  9 nodes"""
PC_OUT = """partitions  nodes  per node (min to max)  busiest node vs average
        12      5          2 to 3                            1.25
        12     13          0 to 1                            1.08  <- some nodes hold nothing
        ...
       480      5         96 to 96                           1.00
       480     13         36 to 37                           1.00
       480     32         15 to 15                           1.00
       480     40         12 to 12                           1.00
       480     48         10 to 10                           1.00
       480     96          5 to 5                            1.00
       512      5        102 to 103                          1.01
       512     13         39 to 40                           1.02
       512     32         16 to 16                           1.00
       512     40         12 to 13                           1.02
       512     48         10 to 11                           1.03
       512     96          5 to 6                            1.13"""
CAS_OUT = """automatic: move a dead node's partitions to the others
  second 0: node-1=880 node-2=880 node-3=880 node-4=880 node-5=880  served 4,400 of 4,400 a second
  second 1: node-1=880 node-2=880 node-3=1320 node-4=880 node-5=880  served 4,520 of 4,840 a second
  second 2: node-1=1100 node-2=1540 node-4=1100 node-5=1100  served 4,000 of 4,840 a second
  second 3: no nodes left  served 0 of 4,840 a second
manual: alert a person, move nothing
  second 0: node-1=880 node-2=880 node-3=880 node-4=880 node-5=880  served 4,400 of 4,400 a second
  second 1: node-1=880 node-2=880 node-3=1320 node-4=880 node-5=880  served 4,520 of 4,840 a second
  second 2: node-1=880 node-2=880 node-3=1320 node-4=880 node-5=880  served 4,520 of 4,840 a second
  second 3: node-1=880 node-2=880 node-3=1320 node-4=880 node-5=880  served 4,520 of 4,840 a second"""
RED_OUT = """before the migration
  GET pay-103 -> A: "value of pay-103"   (client map: slot 0 on A)
  GET pay-117 -> A: "value of pay-117"   (client map: slot 0 on A)
  GET pay-159 -> A: "value of pay-159"   (client map: slot 0 on A)
slot 0 starts moving to C; pay-103 has been copied
  GET pay-103 -> A: ASK 0 C -> ASKING, C: "value of pay-103"   (client map: slot 0 on A)
  GET pay-117 -> A: "value of pay-117"   (client map: slot 0 on A)
  GET pay-159 -> A: "value of pay-159"   (client map: slot 0 on A)
the rest are copied, and C owns slot 0
  GET pay-103 -> A: MOVED 0 C -> C: "value of pay-103"   (client map: slot 0 on C)
  GET pay-117 -> C: "value of pay-117"   (client map: slot 0 on C)
  GET pay-159 -> C: "value of pay-159"   (client map: slot 0 on C)"""

L = {
 "id": "shard-03",
 "format": 2,
 "title": "Rebalancing and request routing",
 "minutes": 50,
 "goal": "By the end, you can add a node with fixed partitions and move only its fair share, and say when a range splits. You can also say why an automatic move can cascade, and build a client that follows MOVED and ASK.",
 "before": [
  {"id": "shard-01", "idea": "A sharded store keeps two maps: partition key to shard, and shard to the nodes that hold it."},
  {"id": "shard-02", "idea": "On a ring with many tokens per node, a new node takes slices from several old nodes."},
  {"id": "cache-10", "idea": "Redis Cluster puts each key in one of 16,384 slots, and a node that does not own the slot answers MOVED."}
 ],
 "warmup": {
  "q": "Ten nodes hold 100,000 keys with `hash mod 10`. You add an eleventh node and switch to `hash mod 11`. How many keys changed owner on the test Mac?",
  "options": ["About 9,100, the fair share of the new node", "About 50,000", "91,032", "None, until a job moves them"],
  "answer": 2,
  "why": "A key stays only if its two remainders agree, which is true for 10 numbers of each 110. So about 91% move: `RebalanceDemo` counted 91,032. The fair share, about 9,100, is what the other designs of the lesson move."
 },
 "sections": [
  {"h": "One more node moves 91% of keys", "body": S0, "figure": FIG0,
   "try": {"title": "Count what moves when node-11 joins", "minutes": 3,
    "steps": ["Read `RebalanceDemo.kt`. It places 100,000 keys on 10 nodes in four ways, adds `node-11`, and counts the moves.",
              "Guess the share of `hash mod N`, and which design has a single sender.",
              "Run it from the `labs` folder. No Docker is needed."],
    "code": kt(D + "RebalanceDemo.kt", "sfz.shard.l03.demo.RebalanceDemoKt"),
    "expect": "```text\n" + REB_OUT + "\n```\n\n`hash mod N` moves 91% and sends most keys between old nodes. The other three move about 9% to 10%, all to `node-11`."}},
  {"h": "Fixed partitions, moved whole", "body": S1, "figure": FIG1,
   "refs": [{"title": "Notion: The Great Re-shard", "url": RESHARD, "kind": "read"},
            {"title": "Notion: Herding elephants (why 480 shards)", "url": NOTION, "kind": "read"}],
   "try": {"title": "See why 480 beats 512", "minutes": 2,
    "steps": ["Read `PartitionCountDemo.kt`. For 12, 480 and 512 partitions on 5 to 96 nodes, it prints the fewest and the most partitions on a node.",
              "Guess: on 96 nodes, which of 480 and 512 is even?",
              "Run it from the `labs` folder."],
    "code": kt(D + "PartitionCountDemo.kt", "sfz.shard.l03.demo.PartitionCountDemoKt"),
    "expect": "```text\n" + PC_OUT + "\n```\n\nFour lines of 12 partitions are left out here. 480 is even on each node count but 13. 512 is even only on 32 nodes."}},
  {"h": "Ranges split as they grow", "body": S2, "figure": FIG2,
   "refs": [{"title": "MongoDB manual: data partitioning with chunks", "url": MONGO_PART, "kind": "docs"}],
   "no_try": True},
  {"h": "Automatic moves can cascade", "body": S3, "figure": FIG3,
   "refs": [{"title": "DeCandia et al.: Dynamo (SOSP 2007), section 4.8, membership", "url": DYNAMO, "kind": "read"}],
   "try": {"title": "Watch a cluster rebalance itself to 0", "minutes": 3,
    "steps": ["Read `CascadeDemo.kt`. Five nodes carry 880 requests a second each, against a limit of 1,000.",
              "At second 1, partition 7 triples. Guess how many seconds the automatic cluster lasts.",
              "Run it from the `labs` folder."],
    "code": kt(D + "CascadeDemo.kt", "sfz.shard.l03.demo.CascadeDemoKt"),
    "expect": "```text\n" + CAS_OUT + "\n```\n\nThe automatic cluster moves the partitions of `node-3` to the others, they pass 1,000, and at second 3 no node is left. The manual cluster keeps serving 4,520 a second."}},
  {"h": "Find the shard: MOVED and ASK", "body": S4, "figure": FIG4,
   "refs": [{"title": "Redis Cluster specification: MOVED and ASK redirection", "url": REDIS_SPEC, "kind": "docs"}],
   "try": {"title": "Trace three reads through a move", "minutes": 3,
    "steps": ["Read `RedirectDemo.kt`. Slot 0 moves from A to C while a client reads three keys of that slot.",
              "Guess which reads get `ASK`, which get `MOVED`, and when the client map changes.",
              "Run it from the `labs` folder."],
    "code": kt(D + "RedirectDemo.kt", "sfz.shard.l03.demo.RedirectDemoKt"),
    "expect": "```text\n" + RED_OUT + "\n```\n\nOnly the copied key gets `ASK`, and the map stays on A. After the move, one `MOVED` switches the map, and the next reads go to C directly."}}
 ],
 "analogy": "Use the coat rail of the lesson on Redis Cluster: 16,384 hooks, three clerks, and a board that says which clerk looks after which hooks. The ticket of a coat always picks the same hook. A fourth clerk takes over whole hooks from the others, and no coat gets a new ticket. A clerk who gets a ticket for a hook of another clerk points you there, and you correct your own copy of the board: MOVED.\n\nDuring a hand-over, a hook can be half moved. Then the old clerk says \"ask her, just this once\", and you leave your board as it is: ASK. The picture breaks at the move itself. A clerk carries a coat in a second, and a store copies gigabytes while it serves.",
 "in_your_world": "Before you create a Kafka topic or a sharded schema, choose the partition count for the size in some years. Give it many divisors. Before a big sale, move partitions by hand while the cluster is quiet. In a Redis Cluster client, count the MOVED and ASK replies: a steady stream of MOVED means that the client map does not refresh.",
 "mistake": "The usual mistake is an automatic rebalance on a failure detector, with no person in the loop. An overloaded node looks dead, its partitions go to busy neighbours, and they look dead next. Alert a person, cap the moves at one at a time for each node, and move partitions before a peak, not during it.",
 "worked": {
  "title": "Plan the partition count of a payments store",
  "steps": [
   {"say": "Start from the node counts that you can see: 6 nodes today, and up to 60 in some years. The rates are an example.", "lang": "text",
    "code": "nodes today        6\nnodes later        up to 60\nper partition      a few GB, so a move takes minutes"},
   {"say": "Take P = 64, a power of two. On 6 nodes the busiest node holds 11 and the quietest 10. On 60 nodes, 4 nodes hold 2 and 56 hold 1, so the busiest carries about twice the average.", "lang": "text",
    "code": "P = 64   6 nodes: 10 to 11   60 nodes: 1 to 2 (busiest 1.88 x average)"},
   {"say": "Take P = 720. It divides by each of 6, 10, 12, 20, 30, 40, 48 and 60, so the nodes stay even on those counts.", "lang": "text",
    "code": "P = 720  6 nodes: 120   12 nodes: 60   60 nodes: 12"},
   {"say": "Check the cost of many partitions. Each partition has its own files and a line in the map. 720 is large and not huge, so choose it.", "lang": "text",
    "code": "chosen: P = 720, key -> hash mod 720 -> partition map\nnever change P; move whole partitions"}
  ]
 },
 "lab": {
  "title": "Rebalance two ways, then follow MOVED and ASK",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/shard/l03/Placement.kt", f"{lab}/main/kotlin/sfz/shard/l03/DynamicRanges.kt",
            f"{lab}/main/kotlin/sfz/shard/l03/Redirects.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.shard.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is needed. On the test Mac, 13 of 15 tests failed, and 2 pass with the given code.",
   "In `Placement.kt`, write `FixedPartitions.addNode`: move one partition at a time from the busiest node until the new node holds `partitionCount / nodes.size`.",
   "In `DynamicRanges.kt`, write `insert`: add the key to its range, and split a range that passes `maxKeys` at the key at index `size / 2`.",
   "In `Redirects.kt`, write `RoutingClient.get`: follow `MOVED` and update the map; follow `ASK` with `asking = true` and leave the map. Run the tests again."
  ],
  "hints": [
   "`addNode`: count the partitions of each node, then loop while the new node holds too few. The giver is the node with the most, and on a tie the name that sorts first. It gives its highest partition: `owner.indices.last { owner[it] == donor }`.",
   "`insert`: a range is a sorted set. After the add, if it is larger than `maxKeys`, take the key at index `size / 2` as the new boundary.",
   "`get`: loop. On `Moved`, set `slotMap[slot] = node` and retry. On `Ask`, send one request with `asking = true` to that node, and return its answer."
  ],
  "done_when": "All 15 tests in `RebalanceTest` and `RedirectsTest` pass."
 },
 "drill": {
  "title": "The fair share by hand",
  "minutes": 4,
  "prompt": "A store has 480 fixed partitions on 32 nodes. Two nodes join. How many partitions does each node hold after the move, how many partitions move, and from how many nodes? Then do the same with 512 partitions.",
  "answer": {"lang": "text", "src": "480 on 34 nodes: 480 / 34 = 14.1, so 4 nodes hold 15 and 30 hold 14.\n  Before: 15 each. The 2 new nodes take 14 each = 28 partitions: 28 old nodes give 1 each.\n512 on 34 nodes: 512 / 34 = 15.06, so 2 nodes hold 16 and 32 hold 15.\n  Before: 16 each. The 2 new nodes take 15 each = 30 partitions.\nIn each case only whole partitions move, and only to the new nodes.\n"}
 },
 "recap": [
  "With `hash mod N`, an eleventh node moved 91,032 of 100,000 keys, most of them between old nodes.",
  "Fixed partitions keep each key in one partition forever, and a join moves whole partitions: 8,955 keys from 10 senders in the demo.",
  "A range store splits a range at its median when it passes a size limit, and a new node takes whole ranges.",
  "An automatic move of the partitions of an overloaded node can cascade: the demo cluster served 0 requests at second 3.",
  "A client follows `MOVED` and updates its map, and follows `ASK` for one request with the map unchanged."
 ],
 "quiz": [
  {"q": "A store has 1,000 fixed partitions on 10 nodes. An eleventh node joins. What moves?",
   "options": ["90 whole partitions, from the old nodes to the new one", "About 91% of keys, between all nodes",
               "Nothing, until P changes", "One partition from each node, 10 in all"],
   "answer": 0,
   "why": "1,000 / 11 rounded down is 90, so the new node takes 90 whole partitions. A key never changes its partition, so only those keys move: 8,955 in the demo, from all 10 old nodes."},
  {"q": "A Redis Cluster client gets `ASK 0 C` for a key. What does it do?",
   "options": ["Updates its map: slot 0 is on C", "Sends `ASKING` and the request to C, and keeps its map",
               "Retries on the same node after a pause", "Fails the request"],
   "answer": 1,
   "why": "During a move, ASK covers one key that is on the new node already. Most of the slot is still on the old node, so the specification says not to update the slot map. MOVED, at the end of the move, updates it.",
   "from": "cache-10"},
  {"q": "Why can an automatic rebalance on a failure detector take a cluster down?",
   "options": ["It moves partitions too slowly", "An overloaded node looks dead, and its partitions overload the others",
               "It deletes the data of the dead node", "It changes P"],
   "answer": 1,
   "why": "A slow node misses its heartbeats, the detector calls it dead, and its partitions go to busy nodes. They pass their limit too. In the demo, the cluster served 0 requests at second 3."},
  {"q": "A range store keys payments by time. The last range splits often. Where do the new payments go after each split?",
   "options": ["Over all ranges, because splits spread them", "To the old first range",
               "To a random range", "To the new last range"],
   "answer": 3,
   "why": "Each new time is later than each stored key, so it sorts into the last range. A split makes a new last range, and the inserts follow it. The lab test checks it.",
   "from": "shard-01"},
  {"q": "With P fixed partitions on N nodes, the busiest node holds P/N rounded up. Which P stays even on 32, 40, 48 and 96 nodes?",
   "options": ["512", "500", "480", "1,024"],
   "answer": 2,
   "why": "480 divides by each of the four counts, so each node holds the same count. 512 on 96 nodes gave 5 to 6 per node."}
 ],
 "terms": [
  {"term": "Rebalancing", "plain": "Moving data between nodes so that each node holds a fair share."},
  {"term": "Fixed partitions", "plain": "P partitions chosen one time, far more than the nodes. Keys never change partition, and whole partitions move."},
  {"term": "Range split", "plain": "A range that passes a size limit is cut in two at its median key."},
  {"term": "Cascading failure", "plain": "A fix that moves the load of a failed node to others and makes them fail too."},
  {"term": "MOVED", "plain": "The slot lives on another node now: update the map and retry there."},
  {"term": "ASK", "plain": "During a move, this key is on the new node already: send this one request there with ASKING, and keep the map."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to add nodes to a cache that places keys with `hash mod N`, during the evening peak. Explain what occurs, and what you suggest.",
  "answer": "With `hash mod N`, one more node changes the owner of almost each key: from 10 to 11 nodes, about 91% of keys move. For a cache, that is a wave of misses on the database at the peak. I suggest fixed partitions or slots, such as the 16,384 slots of Redis Cluster, where a new node takes whole slots and only its fair share moves. Even then, I would move the slots before the peak, while the cluster is quiet, and watch the MOVED replies to see that the clients refresh their maps."
 },
 "deeper": {
  "minutes": 6,
  "body": "The Dynamo paper, section 4.8, explains why membership changes need an administrator. A node outage is often transient, and it must not start a rebalance. Its section 6.2 compares three ways to divide the ring, and the fixed partitions of this lesson gave the best balance.\n\nThe Redis Cluster specification describes the full slot migration. The old node marks the slot `MIGRATING`, and the new node marks it `IMPORTING`. Then `MIGRATE` moves the keys.\n\nThe lesson \"Secondary indexes across shards: local and global\" asks the next question: what if the request does not carry the partition key at all?"
 },
 "sources": [
  {"title": "Notion: The Great Re-shard", "url": RESHARD},
  {"title": "Notion: Herding elephants", "url": NOTION},
  {"title": "MongoDB manual: data partitioning with chunks", "url": MONGO_PART},
  {"title": "Redis Cluster specification", "url": REDIS_SPEC},
  {"title": "DeCandia et al.: Dynamo, Amazon's Highly Available Key-value Store (SOSP 2007)", "url": DYNAMO}
 ]
}
for s in L["sections"]:
    s.pop("no_try", None)
# the stage: the lesson in steps, at the top of the page (brief/gen/shard03_stage.py)
from shard03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
