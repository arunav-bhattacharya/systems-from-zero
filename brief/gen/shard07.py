"""Lesson shard-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard07.py

The running example: the payments collection of the lab, first on the replica set of labs/env/mongo-rs.yml, then on
the sharded cluster of labs/env/mongo-sharded.yml (MongoDB 9.0.9, image mongo:9.0). Each number and each output comes
from a run on the test Mac (Apple M2 Max) or from a source that the text names. See brief/retrofit/shard-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
RS = "docker compose -f env/mongo-rs.yml"
SH = "docker compose -f env/mongo-sharded.yml"
MDOC = "https://www.mongodb.com/docs/manual/"


def kt(path):
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


def js(title, src):
    return {"lang": "javascript", "title": title, "src": src.strip() + "\n"}


SOLUTION = f"{lab}/solution/kotlin/sfz/shard/l07/ShardedCluster.kt"

# ------------------------------------------------------------------ part 1
S0 = """A replica set is a group of `mongod` servers with the same data: one primary takes each write, and the secondaries replay its log. That log is the oplog, the collection `local.oplog.rs`.

The example of this lesson is the payments collection. One payment is a document such as `{ _id: "pay-81723", amountMinor: 4250, status: "AUTHORIZED" }`. The lab runs MongoDB 9.0.9.

Each write on the primary adds one oplog entry, and each secondary fetches the entries and applies them in the same order. The entries must be idempotent: two applies of one entry give the same result as one apply. A secondary that crashes in a batch applies the full batch again.

So the oplog records the result, not the request. The box adds 100 to the payment with `$inc`. On the test Mac, the entry held `amountMinor: 4350`, the new value, and no `$inc`. A second apply of "the amount is 4350" changes nothing. A second apply of "add 100" adds 100 again.

The oplog is a capped collection: a fixed size, the entries in their order, and the oldest entry dropped when it is full. The docs give the default size for WiredTiger: 5% of the free disk, at least 990 MB and at most 50 GB. On the test Mac, the free disk was 8.3 GB, so the oplog got the minimum, 990 MB.

The time from the oldest entry to the newest is the oplog window. A secondary that comes back within the window replays what it missed. A secondary that was away longer finds its entries gone, and must copy each document again: an initial sync. If a member can be down for a long weekend, make the oplog bigger with `replSetResizeOplog`.

Next action: run the box, and guess what the oplog stores for the `$inc` before you read it."""

def oplog_entry(wide):
    W = 700 if wide else 340
    rows = [("op: 'u'", "an update", "stone"),
            ("o: { diff: { u: { amountMinor: 4350 } } }", "the new value, not +100", "acc"),
            ("o2: { _id: 'pay-81723' }", "the document", "lilac"),
            ("ts: Timestamp({ t: 1797779562, i: 3 })", "its place in the order", "lilac")]
    if wide:
        s = Svg(700, 200, "One oplog entry and its parts: op u is an update; o holds the new value amountMinor 4350, not "
                "the request to add 100; o2 names the document pay-81723; ts is its place in the order.")
        for i, (t, a, hue) in enumerate(rows):
            y = 10 + i * 46
            s.card(40, y, 400, 36, t, hue, "code")
            s.line(446, y + 18, 476, y + 18, "ln-b")
            s.text(486, y + 23, a, "lbl", "start")
        return s.svg()
    s = Svg(340, 300, "One oplog entry: op u, o with the new value 4350, o2 with the document, ts with its place.")
    short = [("op: 'u'", "an update", "stone"), ("o: diff amountMinor: 4350", "the new value, not +100", "acc"),
             ("o2: _id 'pay-81723'", "the document", "lilac"), ("ts: t 1797779562, i 3", "its place in the order", "lilac")]
    for i, (t, a, hue) in enumerate(short):
        y = 6 + i * 74
        s.card(30, y, 280, 32, t, hue, "code sm")
        s.text(170, y + 50, a, "cap sm")
    return s.svg()

FIG0 = figure(
    "The oplog stores the new value, not the +100",
    "The update entry of `pay-81723` in `local.oplog.rs`, with the meaning of each field.",
    oplog_entry(True), oplog_entry(False),
    "The entry as the box printed it on the test Mac, trimmed. The insert entry before it has `op: 'i'` and the full document.")

TRY0 = js("paste into mongosh on mongo1", """
db.payments.insertOne({ _id: "pay-81723", amountMinor: 4250, status: "AUTHORIZED" })
db.payments.updateOne({ _id: "pay-81723" }, { $inc: { amountMinor: 100 }, $set: { status: "SETTLED" } })
db.getSiblingDB("local").oplog.rs.find({ ns: "sfz.payments" }, { ts: 1, op: 1, o: 1, o2: 1 }).sort({ $natural: -1 }).limit(2)
db.getSiblingDB("local").oplog.rs.stats().capped
rs.printReplicationInfo()
rs.printSecondaryReplicationInfo()
""")

# ------------------------------------------------------------------ part 2
S1 = """When the primary goes silent for 10 seconds, a secondary starts an election, and a majority of votes makes it the new primary. On the test Mac, three freezes of the primary gave a new primary after 9.9 to 10.8 seconds.

The set of the lab has three members, and `mongo1` has priority 2. The rules:

1. Each member sends a heartbeat every 2 seconds (`heartbeatIntervalMillis: 2000`).
2. A secondary that hears nothing from the primary for 10 seconds (`electionTimeoutMillis: 10000`) becomes a candidate.
3. The candidate adds 1 to the term, the number of the election, and votes for itself.
4. A member votes once in a term, and only for a candidate whose oplog is at least as new as its own.
5. Votes from a majority of the voting members, 2 of 3 here, make the new primary.

The docs say that the median time to a new primary does not typically exceed 12 seconds with the default settings. The lab measure fits that.

A planned step-down is faster. `rs.stepDown(20, 5)` on `mongo1` asks a caught-up secondary to stand at once. On the test Mac, the term went from 1 to 2, and `mongo2` was primary 5 seconds later. After the 20 seconds, `mongo1` won term 3 back, with the reason `priorityTakeover`.

Settings give members side jobs. Priority 0 means that a member never becomes primary. `hidden: true` keeps application reads away, which suits a backup member. `secondaryDelaySecs` makes a member apply the oplog late, so a bad delete stays undone on it for that time.

Avoid an arbiter, a member that votes and holds no data. The docs warn that in a set of a primary, a secondary and an arbiter, `w: "majority"` writes cannot complete when the secondary is down. A third data member costs a disk, and it is a real copy.

Next action: run the box, and guess the term after the step-down."""

def fig1(wide):
    return sequence(
        "Sequence with three parties: mongo1, the primary, is frozen. mongo2 and mongo3 send heartbeats and get no answer "
        "for 10 seconds. mongo3 adds one to the term, votes for itself and asks mongo2 for its vote. mongo2 votes yes, so "
        "mongo3 has 2 of 3 votes and becomes the primary.",
        [(("mongo1 (primary)", "mongo1"), "lilac"), ("mongo2", "lilac"), ("mongo3", "lilac")],
        [("note", 0, "frozen", "stone"),
         ("call", 2, 0, ("heartbeat: no answer", "heartbeat")),
         ("note", 2, ("10 s silence: candidate", "10 s: candidate"), "stone"),
         ("call", 2, 1, ("term + 1, vote for me?", "vote?")),
         ("reply", 1, 2, ("yes: 2 of 3", "yes")),
         ("note", 2, "PRIMARY", "acc")], wide=wide)

FIG1 = figure(
    "Ten seconds of silence, then 2 of 3 votes elect",
    "The messages of one election after a freeze of `mongo1`, from the top to the bottom.",
    fig1(True), fig1(False),
    "Three freezes on the test Mac (`docker compose pause mongo1`): `mongo3` was primary after 10.8, 9.9 and 10.1 seconds.")

TRY1 = sh("from the labs folder", f"""
{RS} up -d --wait
{RS} exec mongo1 mongosh --quiet --eval 'rs.conf().members.map(m => m.host + "  priority " + m.priority + "  votes " + m.votes)'
{RS} exec mongo1 mongosh --quiet --eval 'const c = rs.conf().settings; ({{ electionTimeoutMillis: c.electionTimeoutMillis, heartbeatIntervalMillis: c.heartbeatIntervalMillis, term: rs.status().term }})'
{RS} exec mongo1 mongosh --quiet --eval 'rs.stepDown(20, 5).ok'
sleep 5
{RS} exec mongo2 mongosh --quiet --eval 'const s = rs.status(); ({{ term: s.term, members: s.members.map(m => m.name + " " + m.stateStr) }})'
sleep 30
{RS} exec mongo1 mongosh --quiet --eval 'const s = rs.status(); ({{ term: s.term, members: s.members.map(m => m.name + " " + m.stateStr), why: s.electionCandidateMetrics.lastElectionReason }})'
{RS} down -v
""")

# ------------------------------------------------------------------ part 3 (the video "mongo-sharding" sits here)
S2 = """A sharded cluster splits a collection over several replica sets. One more replica set keeps the map, and a router sends each request.

A replica set puts each document on each member, so it has two limits. The data must fit on one machine. Each write goes through one primary, and each secondary replays each write too. More secondaries do not add write capacity.

A sharded cluster has three kinds of parts:

1. A shard is a replica set that holds a part of each sharded collection. The lab runs two, with one member each.
2. The config server replica set holds the map in the database `config`. Its collection `config.chunks` lists each key range and the shard that owns it.
3. `mongos` is the router. It keeps a copy of the map in memory, stores nothing on disk, and is the only part that the application talks to.

A sharded collection has a shard key. The values of the key are cut into chunks, and each chunk belongs to one shard. The first chunk starts at MinKey, below each value, and the last ends at MaxKey, above each value. For an insert, `mongos` finds the chunk of the key and sends the insert to that shard.

The box shards `payments` on a hash of `_id`. The empty collection got one chunk on each shard: below 0 on `shard2`, 0 and above on `shard1`. On the test Mac, 20,000 payments landed 10,079 on `shard1` and 9,921 on `shard2`. The counts are the same on each run, because the hash depends only on the `_id`.

A query with the shard key in its filter is targeted: `explain()` printed `SINGLE_SHARD`. A query without it goes to each shard, and `mongos` merges the answers: `SHARD_MERGE`. That is a scatter-gather read. Each shard indexes only its own documents, so nothing else tells `mongos` where to look.

Next action: run the box, and guess the split of 20,000 payments first."""

def fig2(wide):
    return sequence(
        "Sequence with three parties: mongos, shard1 and shard2. A find by _id has the shard key, so mongos sends it to "
        "one shard and gets one document back. A find by merchantId has no shard key, so mongos sends it to shard1 and to "
        "shard2, waits for both answers and merges them: SHARD_MERGE.",
        [("mongos", "sky"), ("shard1", "lilac"), ("shard2", "lilac")],
        [("note", 0, ("find by _id: hash it", "by _id: hash"), "stone"),
         ("call", 0, 1, ("find _id (one shard)", "find _id")),
         ("reply", 1, 0, ("1 document", "1 doc")),
         ("note", 0, ("find by merchantId: no key", "by merchant"), "stone"),
         ("call", 0, 1, ("find M-0042", "find")),
         ("call", 0, 2, ("find M-0042", "find")),
         ("reply", 1, 0, ("its matches", "matches")),
         ("reply", 2, 0, ("its matches", "matches")),
         ("note", 0, ("merge: SHARD_MERGE", "SHARD_MERGE"), "acc")], wide=wide)

FIG2 = figure(
    "Without the shard key, mongos asks each shard",
    "Two finds through the router, from the top to the bottom: one with the shard key, one without it.",
    fig2(True), fig2(False),
    "`explain()` on the test Mac: `SINGLE_SHARD` for `_id: \"pay-101723\"`, `SHARD_MERGE` for `merchantId: \"M-0042\"`. The shard of the first find is an example.")

TRY2 = js("paste into mongosh on mongos", """
load("/sfz/nosql-15-payments.js")
sh.shardCollection("sfz.payments", { _id: "hashed" })
db.payments.insertMany(payments(20000)).acknowledged
db.payments.getShardDistribution()
db.payments.find({ _id: "pay-101723" }).explain().queryPlanner.winningPlan.stage
db.payments.find({ merchantId: "M-0042", status: "FAILED" }).explain().queryPlanner.winningPlan.stage
sh.status()
""")

# ------------------------------------------------------------------ part 4
S3 = """Choose a shard key with many values, no dominant value and no steady growth. Then check it against the busiest reads. The MongoDB docs name the same three tests: cardinality, frequency and monotonic growth.

Cardinality is the number of different values. The documents with one value live in one chunk, so a key with 3 values, such as a currency, uses 3 shards at most.

Frequency is how often the most common value occurs. In the lab data, the shop `M-0042` has a fifth of all payments. On `merchantId`, its chunk grows and cannot be cut, because each document in it has the same key. That is a jumbo chunk, and the lab makes one of 4 MB.

A monotonic key only grows: a time, a counter, or the `ObjectId` that MongoDB puts in `_id` by default. Each new value is above each old one, so each insert goes to the chunk that ends at MaxKey, on one shard. The box shards a ledger on `createdAt`, and all 20,000 entries landed on `shard1`.

A hashed key spreads a growing value, and a lookup of one value stays targeted, but a range of values goes to each shard. A key of two fields can mix both: under `{ accountId: "hashed", createdAt: 1 }`, the accounts spread, and the payments of one account stay together in time order.

| Shard key | New payments | Newest of one account | One payment by id | One shop |
|---|---|---|---|---|
| `{ createdAt: 1 }` | all on one shard | each shard | each shard | each shard |
| `{ merchantId: 1 }` | the M-0042 shard is hot | each shard | each shard | one shard |
| `{ _id: "hashed" }` | even | each shard | one shard | each shard |
| `{ accountId: "hashed", createdAt: 1 }` | even | one shard | each shard | each shard |

The account screen is the busiest read of a payments app, so the last row fits it best. A shop report can read a separate copy.

A unique index works across shards only when it is on the shard key or starts with it: the docs say so. So an index on an idempotency key needs a collection of its own, sharded on that key.

Next action: run the box, and guess how the ledger splits between the two shards."""

TRY3 = js("paste into mongosh on mongos", """
load("/sfz/nosql-15-payments.js")
sh.shardCollection("sfz.ledger", { createdAt: 1 }).ok
db.ledger.insertMany(ledger(20000)).acknowledged
onShard("ledger")
sh.balancerCollectionStatus("sfz.ledger").balancerCompliant
db.ledger.find({ createdAt: { $gte: ISODate("2026-11-07T05:00:00Z") } }).explain().queryPlanner.winningPlan.shards.map(s => s.shardName)
""")

# ------------------------------------------------------------------ part 5
S4 = """The balancer evens the data between shards, not the writes. With a growing key, the next inserts still go to one shard.

The balancer runs on the primary of the config servers. The docs say that a collection counts as balanced when its data differs between shards by less than three times the range size. The default range size is 128 MB: `balancerCollectionStatus` printed `chunkSize: 128`. So the ledger of 20 MB on one shard was compliant.

The box sets the range size of the ledger to 1 MB, the smallest, and waits 30 seconds. On the test Mac, this occurred:

1. The balancer made 8 migrations in 8 seconds, from `shard1` to `shard2`, from MinKey up. Each moved 17 minutes 33 seconds of the ledger.
2. It stopped at 11,576 entries on `shard1` and 8,424 on `shard2`, a difference under 3 MB.
3. `shard1` still held 8,424 orphans, the old copies of the moved ranges, which it deletes later.
4. The next 1,000 entries all went to `shard1`, into the chunk from 02:20:24 to MaxKey.

That last chunk held about 12,576 entries of 1 KB, far over 1 MB. Inserts did not cut it. The balancer cut ranges only when it moved them.

A migration moves one range from a donor shard to a recipient. The recipient copies the documents while the donor still takes writes. Then it catches up, the donor pauses writes to the range briefly, and the config servers record the new owner. A `mongos` with an old map gets an error from the old owner, reads the new map and tries again.

Next action: run the first half of the box, and guess from which end of the time line the ranges move."""

def fig4(wide):
    return sequence(
        "Sequence with four parties: the balancer on the config servers, shard1 the donor, shard2 the recipient, and mongos. "
        "The balancer tells shard1 to move the range MinKey to 00:17:33. shard2 copies the documents of the range and then "
        "the changes made meanwhile. shard1 pauses writes to the range and commits the new owner on the config servers. "
        "The old copies on shard1 are orphans. Then mongos sends a new insert to shard1, into the chunk that ends at MaxKey.",
        [(("balancer", "config"), "stone"), (("shard1: gives", "shard1"), "lilac"),
         (("shard2: gets", "shard2"), "lilac"), ("mongos", "sky")],
        [("call", 0, 1, ("move MinKey to 00:17:33", "move range")),
         ("call", 2, 1, ("copy the range", "copy")),
         ("reply", 1, 2, ("documents, then changes", "docs, changes")),
         ("note", 1, ("pause writes to range", "pause"), "stone"),
         ("call*", 1, 0, ("commit: owner is shard2", "commit")),
         ("note", 1, ("old copies: orphans", "orphans"), "stone"),
         ("call", 3, 1, ("insert 02:30 (MaxKey chunk)", "new insert"))], wide=wide)

FIG4 = figure(
    "A range moves; new writes stay on shard1",
    "One migration of the ledger, then the next insert, from the top to the bottom.",
    fig4(True), fig4(False),
    "On the test Mac, 8 such moves left 11,576 entries on `shard1` and 8,424 on `shard2`. The next 1,000 entries all went to `shard1`.")

TRY4 = js("paste into mongosh on mongos", """
load("/sfz/nosql-15-payments.js")
db.adminCommand({ configureCollectionBalancing: "sfz.ledger", chunkSize: 1 }).ok
sleep(30000)
moves("ledger")
onShard("ledger")
db.ledger.insertMany(ledger(1000, 20000)).acknowledged
onShard("ledger")
db.getSiblingDB("config").chunks.find({ uuid: db.getSiblingDB("config").collections.findOne({ _id: "sfz.ledger" }).uuid }).sort({ min: -1 }).limit(2).toArray().map(c => c.shard + " " + JSON.stringify(c.min) + " " + JSON.stringify(c.max))
connect("mongodb://cfg1:27017/admin").adminCommand({ setParameter: 1, reshardingMinimumOperationDurationMillis: 5000 }).ok
db.merchants.insertMany(payments(5000)).acknowledged
const where = (c) => db.getCollection(c).aggregate([{ $collStats: { count: {} } }]).toArray().map(s => s.shard + ": " + s.count)
where("merchants")
const t0 = Date.now(); db.adminCommand({ moveCollection: "sfz.merchants", toShard: "shard2" }).ok
print("moveCollection took " + (Date.now() - t0) + " ms")
where("merchants")
db.getSiblingDB("config").collections.findOne({ _id: "sfz.merchants" }, { unsplittable: 1 })
""")

# ------------------------------------------------------------------ part 6
S5 = """Fix a bad key with a better key: refine it with more fields, or reshard the collection. The balancer cannot move a jumbo chunk, and it cannot change where the next write goes.

The lab shows the jumbo chunk. Under `{ merchantId: "hashed" }`, the 4,000 payments of `M-0042` are one key value, 4 MB in one chunk with a size limit of 1 MB. The chunk cannot be cut, and the balancer never moves it. Under `{ merchantId: "hashed", createdAt: 1 }`, the same payments split by time into 4 chunks or more, and the shards end less than 3 MB apart. The two lab tests check each number.

MongoDB has three tools for a key change:

1. `refineCollectionShardKey` adds fields to the end of the key, such as `createdAt` after `merchantId`. Then the big chunk can be cut.
2. `reshardCollection` rebuilds the collection under a new key. Each shard copies the documents that it will own, and applies the changes made meanwhile. It needs room for a second copy.
3. `moveCollection` moves an unsharded collection to another shard. An unsharded collection lives on one shard, at first the primary shard of its database.

These commands copy, catch up, then switch, and they take a minimum time. On the test Mac, `reshardingMinimumOperationDurationMillis` was 300000, 5 minutes. The box shortens it to 5 seconds on the config server of the lab, a lab shortcut only. Then `moveCollection` moved 5,000 documents of `merchants` from `shard1` to `shard2` in 35 seconds. The collection kept the mark `unsplittable: true`: it moved, but it is still not sharded.

Before you shard a collection, write down its top three reads and where its next write goes. A key that passes both is cheaper than any of these tools.

Next action: run the second half of the box, and guess which shard holds `merchants` first."""

def jumbo(refined):
    def draw(s, x, y):
        if refined:
            for i in range(4):
                s.card(x + 8 + i * 78, y + 40, 70, 40, "M-0042", "acc" if i == 0 else "lilac", sub="1 MB")
            s.text(x + 160, y + 112, "4 chunks, they can move", "cap mute")
        else:
            s.card(x + 8, y + 30, 304, 60, "M-0042", "lilac", sub="4 MB, one key")
            s.text(x + 160, y + 112, "jumbo: never moves", "cap mute")
    return draw

L5 = ("Two versions of the payments of shop M-0042. Under merchantId alone, they are one chunk of 4 MB with one key value, "
      "a jumbo chunk that never moves. Under merchantId and createdAt, they split into 4 chunks of about 1 MB that the "
      "balancer can move.")
FIG5 = figure(
    "A second key field splits the jumbo chunk",
    "The payments of `M-0042` under two shard keys, in the lab model with a range size of 1 MB.",
    compare(L5, 124, ("{ merchantId: \"hashed\" }", jumbo(False)), ("+ createdAt: 1", jumbo(True))),
    compare(L5, 124, ("{ merchantId: \"hashed\" }", jumbo(False)), ("+ createdAt: 1", jumbo(True)), wide=False),
    "The lab tests `a merchant with a fifth of all payments becomes a jumbo chunk` and `adding createdAt to the key lets the busy merchant split`.")

# ------------------------------------------------------------------ the record
L = {
 "id": "shard-07",
 "format": 2,
 "title": "Running MongoDB: replica sets, sharding and the balancer",
 "minutes": 75,
 "goal": "By the end, you can read the oplog of a replica set and explain its elections. You can trace how a sharded cluster routes a payment, choose a shard key, and say what the balancer fixes and what it does not.",
 "before": [
  {"id": "repl-01", "idea": "One leader takes the writes, and followers apply its log in the same order; a failover elects a new leader."},
  {"id": "shard-03", "idea": "A router needs a map from key ranges to nodes, and the map changes when data moves."},
  {"id": "cache-10", "idea": "In Redis Cluster, a map of slots says which node holds a key, and a client with an old map gets a redirect."}
 ],
 "warmup": {
  "q": "The ledger of the lab is sharded on `createdAt` over two shards, and the balancer evened the stored entries. Then 1,000 new entries arrive. Where do they go?",
  "options": ["About 500 to each shard", "Round robin, then moved later", "To the shard with less data", "All 1,000 to one shard"],
  "answer": 3,
  "why": "On the test Mac, all 1,000 went to `shard1`, into the chunk that ends at MaxKey. Each new time is above each old one, so each insert falls in the last range. The balancer moves stored data; it does not route writes."
 },
 "sections": [
  {"h": "A replica set and its oplog", "body": S0, "figure": FIG0,
   "refs": [{"title": "MongoDB: Replica set oplog", "url": MDOC + "core/replica-set-oplog/", "kind": "docs"}],
   "try": {"title": "Read the oplog and its window", "minutes": 5,
    "steps": ["From the `labs` folder, start the set: `docker compose -f env/mongo-rs.yml up -d --wait`. On the test Mac, it took 23 seconds.",
              "Open mongosh on the primary: `docker compose -f env/mongo-rs.yml exec mongo1 mongosh sfz`.",
              "Paste the block. Guess what the oplog stores for the `$inc` first.",
              "Leave the set on for the next box."],
    "code": TRY0,
    "expect": "Trimmed to the results:\n\n```text\n[\n  {\n    op: 'u',\n    o: { '$v': 2, diff: { u: { amountMinor: 4350, status: 'SETTLED' } } },\n    o2: { _id: 'pay-81723' },\n    ts: Timestamp({ t: 1797779562, i: 3 })\n  },\n  {\n    op: 'i',\n    o: { _id: 'pay-81723', amountMinor: 4250, status: 'AUTHORIZED' },\n    o2: { _id: 'pay-81723' },\n    ts: Timestamp({ t: 1797779562, i: 2 })\n  }\n]\ntrue\nactual oplog size\n'990 MB'\n---\nlog length start to end\n'14 secs (0 hrs)'\n...\nsource: mongo2:27017\n{ syncedTo: '...', replLag: '3 secs (0 hrs) behind the primary ' }\n```\n\nThe window is short because the set is new. Your oplog size depends on the free disk of your Docker VM."}},
  {"h": "Elections: 10 s of silence, 2 votes", "body": S1, "figure": FIG1,
   "refs": [{"title": "MongoDB: Replica set elections", "url": MDOC + "core/replica-set-elections/", "kind": "docs"},
            {"title": "MongoDB: Replica set arbiter", "url": MDOC + "core/replica-set-arbiter/", "kind": "docs"}],
   "try": {"title": "Step the primary down", "minutes": 4,
    "steps": ["Print the members and the election settings.",
              "Step `mongo1` down for 20 seconds. Guess the term and the new primary.",
              "After 30 more seconds, read the term and the reason of the last election.",
              "Stop the set, and delete its data."],
    "code": TRY1,
    "expect": "```text\n[\n  'mongo1:27017  priority 2  votes 1',\n  'mongo2:27017  priority 1  votes 1',\n  'mongo3:27017  priority 1  votes 1'\n]\n{ electionTimeoutMillis: 10000, heartbeatIntervalMillis: 2000, term: Long('1') }\n1\n{\n  term: Long('2'),\n  members: [ 'mongo1:27017 SECONDARY', 'mongo2:27017 PRIMARY', 'mongo3:27017 SECONDARY' ]\n}\n{\n  term: Long('3'),\n  members: [ 'mongo1:27017 PRIMARY', 'mongo2:27017 SECONDARY', 'mongo3:27017 SECONDARY' ],\n  why: 'priorityTakeover'\n}\n```\n\nOn your run, the primary of term 2 can be `mongo3`: the first secondary that caught up wins."}},
  {"h": "Shards, a map and a router", "body": S2, "figure": FIG2,
   "refs": [{"title": "MongoDB: Sharding", "url": MDOC + "sharding/", "kind": "docs"}],
   "try": {"title": "Shard payments on a hashed id", "minutes": 5,
    "steps": ["From the `labs` folder, start the cluster: `docker compose -f env/mongo-sharded.yml up -d --wait`. On the test Mac, it took 16 seconds.",
              "Open mongosh on the router: `docker compose -f env/mongo-sharded.yml exec mongos mongosh sfz`.",
              "Paste the block. Guess the split and the two stages first.",
              "Keep the shell open for the next boxes."],
    "code": TRY2,
    "expect": "Trimmed to the results:\n\n```text\nShard shard1 at shard1/shard1:27017\n{ data: '1.38MiB', docs: 10079, chunks: 1, ... }\nShard shard2 at shard2/shard2:27017\n{ data: '1.36MiB', docs: 9921, chunks: 1, ... }\nSINGLE_SHARD\nSHARD_MERGE\n...\n        shardKey: { _id: 'hashed' },\n          { min: { _id: MinKey() }, max: { _id: Long('0') }, 'on shard': 'shard2', ... },\n          { min: { _id: Long('0') }, max: { _id: MaxKey() }, 'on shard': 'shard1', ... }\n```\n\nYou get the same counts: the hash depends only on the `_id`."}},
  {"h": "Choosing the shard key", "body": S3,
   "no_figure": "Four candidate keys with the same four properties: the part gives them as a table.",
   "refs": [{"title": "MongoDB: Choose a shard key", "url": MDOC + "core/sharding-choose-a-shard-key/", "kind": "docs"},
            {"title": "MongoDB: Unique indexes (sharded clusters)", "url": MDOC + "core/index-unique/", "kind": "docs"}],
   "try": {"title": "Shard a ledger on time", "minutes": 3,
    "steps": ["In the same shell, paste the block. It shards a ledger on `createdAt` and inserts 20,000 entries of about 1 KB.",
              "Guess the split between the shards, and whether the balancer calls it balanced."],
    "code": TRY3,
    "expect": "```text\n1\ntrue\n{ shard1: { owned: 20000, orphaned: 0 } }\ntrue\n[ 'shard1' ]\n```\n\nA ranged key on an empty collection starts as one chunk on the primary shard of the database. About 20 MB is far under three times 128 MB, so the balancer calls it compliant. The query for the newest entries goes to the shard that takes each write."}},
  {"h": "The balancer evens data, not writes", "body": S4, "figure": FIG4,
   "refs": [{"title": "MongoDB: Sharded cluster balancer", "url": MDOC + "core/sharding-balancer-administration/", "kind": "docs"}],
   "try": {"title": "Watch the balancer move ranges", "minutes": 5,
    "steps": ["In the same shell, paste the block. The first half sets a range size of 1 MB and waits 30 seconds.",
              "Read the moves and the counts. Guess where the next 1,000 entries go.",
              "The second half moves a collection: see the next part.",
              "Type `exit`, then stop the cluster: `docker compose -f env/mongo-sharded.yml down -v`."],
    "code": TRY4,
    "expect": "The first half, trimmed (your clock times differ):\n\n```text\n[\n  '15:17:03  shard1 -> shard2  createdAt MinKey to 00:17:33',\n  '15:17:04  shard1 -> shard2  createdAt 00:17:33 to 00:35:06',\n  ...\n  '15:17:11  shard1 -> shard2  createdAt 02:02:51 to 02:20:24'\n]\n{ shard1: { owned: 11576, orphaned: 8424 }, shard2: { owned: 8424, orphaned: 0 } }\ntrue\n{ shard1: { owned: 12576, orphaned: 8424 }, shard2: { owned: 8424, orphaned: 0 } }\n[\n  'shard1 {\"createdAt\":\"2026-11-07T02:20:24.000Z\"} {\"createdAt\":{}}',\n  'shard2 {\"createdAt\":\"2026-11-07T02:02:51.000Z\"} {\"createdAt\":\"2026-11-07T02:20:24.000Z\"}'\n]\n```\n\nEight moves. The last chunk, on `shard1`, ends at MaxKey (`{}` is how JSON prints it)."}},
  {"h": "Fix a bad key: refine or reshard", "body": S5, "figure": FIG5,
   "refs": [{"title": "MongoDB: moveCollection", "url": MDOC + "reference/command/moveCollection/", "kind": "docs"}],
   "try": {"title": "Move a whole collection", "minutes": 3,
    "steps": ["The second half of the box above shortens the minimum time on the config server.",
              "It writes 5,000 documents to `merchants` and prints their shard. Guess it first.",
              "It moves `merchants` to `shard2` and prints the time and the new place."],
    "expect": "```text\n1\ntrue\n[ 'shard1: 5000' ]\n1\nmoveCollection took 35413 ms\n[ 'shard2: 5000' ]\n{ _id: 'sfz.merchants', unsplittable: true }\n```\n\nThe collection started on `shard1`, the primary shard of the database `sfz`. Without the shortcut, the move lasts at least 5 minutes."}}
 ],
 "analogy": "Picture the coat rail of the lesson on Redis Cluster: a board says which clerk looks after which hooks. MongoDB adds a porter at the door, `mongos`, who reads the board and sends each guest to the right clerk. Each clerk writes each coat in a notebook, the oplog, and two assistants copy each line. A ticket number that only grows sends each new coat to the last clerk, however even the rails are. The picture breaks at a move. Nobody hangs coats on a rail while it rolls away, but MongoDB takes writes to a range during most of its move.",
 "in_your_world": "You meet this in a MongoDB or Atlas cluster that holds orders or payments. Read `rs.printReplicationInfo()` before maintenance: the window must be longer than the planned downtime. Before you shard, write the top reads and check each one with `explain()` for `SINGLE_SHARD`. A dashboard of the insert rate by shard shows a monotonic key at once.",
 "mistake": "The usual mistake is a shard key on a time or on the default `ObjectId`. The balancer reports the collection as balanced, and one shard still takes each insert. Nothing warns. Use a key that starts with a hashed field of many values, such as `{ accountId: \"hashed\", createdAt: 1 }`. Then check where the next 1,000 inserts land.",
 "worked": {
  "title": "Route three requests by hand",
  "steps": [
   {"say": "The collection is sharded on `{ _id: \"hashed\" }`, with one chunk on each shard. An insert hashes the `_id` and picks the chunk.", "lang": "text",
    "code": "insert pay-101723   hash(_id) -> one value -> one chunk -> one shard"},
   {"say": "A lookup by `_id` hashes the same value, so `mongos` asks one shard.", "lang": "text",
    "code": "find({ _id: \"pay-101723\" })                -> SINGLE_SHARD"},
   {"say": "A query by shop has no shard key in its filter, so `mongos` asks each shard and merges.", "lang": "text",
    "code": "find({ merchantId: \"M-0042\", status: \"FAILED\" }) -> SHARD_MERGE (shard1 and shard2)"}
  ]
 },
 "lab": {
  "title": "Build a shard-key simulator",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/shard/l07/ShardKeys.kt", f"{lab}/main/kotlin/sfz/shard/l07/ShardedCluster.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.shard.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 10 failed.",
   "In `ShardKeys.kt`, write `keyOf`: one key for each row of the table in the part on the shard key.",
   "In `ShardedCluster.kt`, write `chunkFor`, `insert` and `route`. The routing tests pass: 30,000 payments land 9,500 to 10,500 on each shard.",
   "Write `splitLargeChunks`, then `balancerRound`. The balancer test wants 20 MB in time order to end at 8, 6 and 6 MB after 12 moves.",
   "Run the tests again. On the test Mac, the solution passed all 10."
  ],
  "hints": [
   "`chunks.floorEntry(key).value` finds the chunk of a key, because the chunks cover MinKey to MaxKey with no gap.",
   "A chunk `[min, max)` overlaps a range `[lo, hi]` when `min <= range.hi && max > range.lo`.",
   "In `splitLargeChunks`, cut only between different keys. A run of one key value stays in one piece, and that is a jumbo chunk."
  ],
  "done_when": "All 10 tests in `ShardedClusterTest` pass."
 },
 "drill": {
  "title": "Write a balancer round from memory",
  "minutes": 5,
  "prompt": "Close the lab and write `balancerRound`. Pair the fullest shard with the emptiest. Move one chunk that is not jumbo when they differ by three chunk sizes or more. Each shard takes part in one move. Then compare with the answer.",
  "answer": kt(SOLUTION)
 },
 "recap": [
  "A replica set has one primary, and its secondaries replay the oplog, which stores results so that each entry is idempotent.",
  "After 10 seconds of silence, a secondary starts an election, and 2 of 3 votes make it primary; the lab saw about 10 seconds.",
  "A sharded cluster keeps the map on the config servers, and `mongos` targets one shard only when the filter has the shard key.",
  "A good shard key has many values, no dominant value and no steady growth, and it fits the busiest reads.",
  "The balancer evens the stored data by moving ranges, and a growing key still sends each new write to one shard.",
  "A jumbo chunk or a hot key needs a better key: refine it or reshard; `moveCollection` moves an unsharded collection."
 ],
 "quiz": [
  {"q": "An app runs `$inc: { amountMinor: 100 }` on a payment with 4250. What does the oplog entry hold?",
   "options": ["`amountMinor: 4350`", "`$inc: 100`", "`amountMinor: 4250` and `100`", "Nothing: `$inc` is not logged"],
   "answer": 0,
   "why": "The oplog stores the result, so a second apply gives the same state. On the test Mac, the entry held `diff: { u: { amountMinor: 4350, status: 'SETTLED' } }`."},
  {"q": "A replica set has a primary, a secondary and an arbiter. The secondary goes down. What happens to `w: \"majority\"` writes?",
   "options": ["They go on, because 2 of 3 members are up", "They cannot complete",
               "The arbiter stores them until the secondary is back", "They switch to `w: 1` by themselves"],
   "answer": 1,
   "why": "A majority of data members must store the write, and the arbiter holds no data. The MongoDB docs warn about this case for a primary, a secondary and an arbiter."},
  {"q": "A collection is sharded on `{ _id: \"hashed\" }`. Which query does `mongos` send to one shard only?",
   "options": ["`find({ merchantId: \"M-0042\" })`", "`find({ _id: { $gt: \"pay-1\" } })`",
               "`find({ _id: \"pay-101723\" })`", "`find({ createdAt: { $gte: d } })`"],
   "answer": 2,
   "why": "An equality on the shard key hashes to one value, so it is targeted: `SINGLE_SHARD`. A range on a hashed key spreads over each shard, and a filter without the key asks each shard."},
  {"q": "After the balancer ran, `shard1` owns 11,576 ledger entries and also holds 8,424 orphans. What are the orphans?",
   "options": ["Entries that no shard owns", "Entries that failed to insert",
               "Copies for a secondary", "Old copies of moved ranges, deleted later"],
   "answer": 3,
   "why": "After a migration, the donor keeps its old copies until no running read needs them, then deletes them. `$shardedDataDistribution` counts them apart from the owned documents."},
  {"q": "In the lesson on Redis Cluster, a client with an old slot map gets a redirect. What does `mongos` get when its map is old?",
   "options": ["Nothing: mongos always has the newest map", "An error from the old owner, then it reads the new map and retries",
               "The data from the old owner, which is still correct", "A timeout"],
   "answer": 1,
   "why": "The old owner refuses the request for a range that it no longer owns. `mongos` then refreshes its copy of the map from the config servers and sends the request again.",
   "from": "cache-10"}
 ],
 "terms": [
  {"term": "Replica set", "plain": "A group of mongod servers with the same data: one primary takes the writes, and the secondaries replay them."},
  {"term": "Oplog", "plain": "The capped collection `local.oplog.rs`: the ordered, idempotent log that the secondaries replay."},
  {"term": "Oplog window", "plain": "The time from the oldest to the newest oplog entry: how long a member can be away and still catch up."},
  {"term": "Term", "plain": "The number of an election. A member votes once in a term."},
  {"term": "Shard key", "plain": "The field or fields that decide which chunk, and so which shard, holds a document."},
  {"term": "Chunk", "plain": "A range of shard key values that belongs to one shard. The docs also call it a range."},
  {"term": "mongos", "plain": "The router: it keeps the map of chunks in memory and sends each request to the shards that it needs."},
  {"term": "Jumbo chunk", "plain": "A chunk over the size limit that cannot be cut, because each document in it has the same key."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to shard the payments collection on `createdAt`, because \"the balancer keeps the shards even\". Explain what happens at the morning rush and what you suggest.",
  "answer": "Each new payment has a later time than each old one, so each insert goes to the chunk that ends at MaxKey, on one shard. The balancer moves stored ranges later, but it does not route writes. In the lab, after the balancer evened the ledger, all 1,000 new entries still went to `shard1`. I suggest `{ accountId: \"hashed\", createdAt: 1 }`: the accounts spread the writes, and the payments of one account stay together for the account screen."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the MongoDB page on the sharded cluster balancer, on range migration and its write concern. Then read the page of `reshardCollection`, and list what it needs: disk room, time and the minimum duration.\n\nIn the lab, run the test `the balancer stops once shards differ by less than three chunk sizes` with a threshold of 1, and compare the number of moves."
 },
 "sources": [
  {"title": "MongoDB: Replica set oplog", "url": MDOC + "core/replica-set-oplog/"},
  {"title": "MongoDB: Replica set elections", "url": MDOC + "core/replica-set-elections/"},
  {"title": "MongoDB: Choose a shard key", "url": MDOC + "core/sharding-choose-a-shard-key/"},
  {"title": "MongoDB: Sharded cluster balancer", "url": MDOC + "core/sharding-balancer-administration/"},
  {"title": "MongoDB: moveCollection", "url": MDOC + "reference/command/moveCollection/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/shard07_stage.py)
from shard07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
