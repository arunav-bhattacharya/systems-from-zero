#!/usr/bin/env python3
"""The story video of shard-04, "Secondary indexes across shards: local and global": writes content/story/shard-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/shard04_stage.py): the same table with the
cookbook in eight volumes, the same people and the same objects, and it plays alone.

The plan:
- The place: the fraud check of your card payments, drawn as the cookbook of the lesson on indexes, now in 8 volumes on one table. A payment is a recipe, a shard is a volume, and the index at the back of each volume is a local index.
- The people: Rosa runs the fraud check (the reader who looks up one card, "lemon"), and Tom is the publisher (the payment code that writes each new recipe). Only two names.
- The stake: each card payment waits for Rosa's check, 2,000 times a second. How many payments did card-242 make in the last minute?
- Steps 1 to 4 (part 1): a search by payment id opens one volume; Rosa has a card, not an id (a secondary index); each volume indexes its own recipes (the local index, LocalIndexTable.insert); card-242 is in 6 of 8 volumes and Rosa opens all 8, also volume 2 (a sequence diagram of the scatter-gather); the output of ShardsContactedDemo: 16,000 and 64,000 shard requests a second; no unique value; mongos asks one shard only with the shard key.
- Steps 5 to 7 (part 2): the model of one volume (2 to 3 ms, 1 time in 100 50 ms, FanOut.scatterMillis); p99 3.0 ms with 1 volume; a guess, then 9.7%, 39.5% and 63.0% that wait, and a p50 of 50.0 ms at 100 volumes (FanOutTailDemo); the four cures, with the hedged request.
- Steps 8 to 11 (part 3): the extra index volume sorted by ingredient (the global index, term-partitioned): 1 index shard and 6 row shards, projected attributes; each write touches 2 shards, a changed value is two index writes; a transaction or an asynchronous update (DynamoDB); a sequence diagram of the stale read; the StaleIndexDemo output: 7,694 of 10,000 missed at 50 ms, 0 at 1,000 ms and 0 by key; throttled writes.
- Steps 12 to 15 (part 4): choose the index per query; the analyst screen fits both; the check on 64 shards fails both (47% wait, 76.9% missed); the tally card for each card, updated in the same request (the velocity counter of the worked example); drift and its two cures.
- Step 16: how to do it on your own computer (7 tests fail, Indexes.kt and FanOut.kt, 7 pass in 6 s, the demo). Step 17: the return.
- The first fix that fails: the local index. Rosa opens all 8 volumes for one card, and the slowest volume sets her time. Then the global index: one look, but Tom updates it late, and the check misses most new payments.
- The turn: choose the index for each query. For the check, Tom updates a tally card of the card in the same request, and Rosa reads one card that is never late.
- The real thing: LocalIndexTable and GlobalIndexTable of Indexes.kt, FanOut.kt, the output of the three demos, the Velocity code of the worked example and the test run, in code panels.
- The cost or the limit: a local index asks each shard and waits for the slowest; a global index writes two shards and can be late; a hand-made counter can drift from its rows.
- The return: Rosa checks card-242 again with one look at the tally: 10 payments. In your code, look for each query that does not name the partition key, run explain() in MongoDB, and read a row by its key when your code must see its own write.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from shard04_stage import STAGE, VOLS, RT, ROWS_OK, ROWS_LATE, vol, all_vols   # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/shard-04"       # the raw output of the test Mac, measured for this video
LESSON = json.loads((ROOT / "content/lessons/shard-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "idx": (LAB / "solution/kotlin/sfz/shard/l04/Indexes.kt").read_text(),
    "fan": (LAB / "solution/kotlin/sfz/shard/l04/FanOut.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "task": "cd labs",
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BASE = VOLS + ["rosa", "tom"]
HIDE = {RT: "hide"}
SLIPS = all_vols(slips=True)
OPEN8 = all_vols(slips=True, hot=True)
IDX_OK = {"index": {"rows": ROWS_OK}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_SCATTER = seq(["Rosa", "Volume 0", "Volume 2", "Volume 7"], [
    {"from": "Rosa", "to": "Volume 0", "label": "card-242?"},
    {"from": "Volume 0", "to": "Rosa", "label": "1 payment", "kind": "reply"},
    {"from": "Rosa", "to": "Volume 2", "label": "card-242?"},
    {"from": "Volume 2", "to": "Rosa", "label": "none", "kind": "reply"},
    {"from": "Rosa", "to": "Volume 7", "label": "card-242?"},
    {"from": "Volume 7", "to": "Rosa", "label": "2 payments", "kind": "reply"},
    {"from": "Rosa", "to": "Rosa", "label": "merge"},
], label="A scatter-gather: the check asks each shard, also a shard with none of the card, then merges the answers")

SEQ_STALE = seq(["Tom", "Volume 4", "Index volume", "Rosa"], [
    {"from": "Tom", "to": "Volume 4", "label": "put pay-2242"},
    {"from": "Volume 4", "to": "Tom", "label": "ok", "kind": "reply"},
    {"from": "Rosa", "to": "Index volume", "label": "card-242? (50 ms)"},
    {"from": "Index volume", "to": "Rosa", "label": "no pay-2242", "kind": "reply"},
    {"from": "Tom", "to": "Index volume", "label": "entry (30-120 ms)", "kind": "async"},
], label="A stale read: the payment is stored, the check reads the index, and only then the index entry lands")

STORY = {
    "slug": "shard-04", "lesson": "shard-04", "section": 0,
    "title": "Eight volumes, one card: indexes across shards",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    # the notes left and right sit a little higher than on the stage, clear of the caption band of the video
    "slots": dict(STAGE["slots"], left={"wide": [-225, 236], "phone": [0, 362]}, right={"wide": [225, 236], "phone": [0, 390]}),
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a local index asks every shard
        {"part": 0, "title": "Each card payment waits for one fraud check",
         "chips": ["8 shards by payment id", "A check for each payment", "2,000 checks a second"],
         "show": BASE, "links": HIDE,
         "code": {"title": "Indexes.kt", "lines": cut("idx",
             "data class Payment(val id: String,",
             "  val merchant: String, val card: String,",
             "  val amountCents: Long)",
             "fun shardOf(paymentId: String): Int =",
             "  shardFor(paymentId, shards)",
             "fun findById(id: String): Payment? =",
             "  rows[shardOf(id)][id]")},
         "beats": [
             {"say": "A customer pays with a card. Before the shop gets its answer, Rosa runs a fraud check.",
              "mark": ["rosa"], "notes": [["top", "Rosa: the fraud check", "sand"]]},
             {"say": "Her question: how many payments did this card make in the last minute? The check runs 2,000 times a second.",
              "voice": "Her question: how many payments did this card make in the last minute? The check runs two thousand times a second.",
              "mark": ["rosa"], "notes": [["top", "2,000 checks a second", "plain"]]},
             {"say": "The payments are a cookbook in 8 volumes. Tom, the publisher, puts each recipe into a volume by its number.",
              "voice": "The payments are a cookbook in eight volumes. Tom, the publisher, puts each recipe into a volume by its number.",
              "mark": ["tom"], "notes": [["left", "Tom: the payment code", "sand"]]},
             {"say": "In the code, a recipe is one payment, and a volume is one shard. A hash of the payment id picks the shard.",
              "mark": ["v3", "v4"], "line": [0, 1, 2, 3, 4], "notes": [["top", "a volume: a shard", "sand"]]},
             {"say": "So a search by payment id opens one volume. But Rosa has a card number, not a payment id.",
              "mark": ["v5"], "line": [5, 6], "set": {"v5": vol(5, hot=True)}},
         ]},
        {"part": 0, "title": "Each volume indexes only its own recipes",
         "chips": ["`LocalIndexTable.insert`", "One write, one shard", "The index is never behind"],
         "show": BASE, "links": HIDE,
         "code": {"title": "Indexes.kt", "lines": cut("idx",
             "class LocalIndexTable(shards: Int)",
             "fun insert(p: Payment): Int {",
             "  store(p)",
             "  index[shardOf(p.id)].getOrPut(p.card)",
             "    { mutableSetOf() } += p.id",
             "  return 1",
             "}")},
         "beats": [
             {"say": "An index on a field that is not the partition key is a secondary index. Here, the field is the card.",
              "mark": ["rosa"], "notes": [["top", "a secondary index: by card", "plain"]]},
             {"say": "The simple answer: each volume has its own index at the back, for its own recipes. That is a local index.",
              "mark": ["v3", "v4"], "notes": [["top", "local index: one per shard", "sand"]]},
             {"say": "Tom writes a recipe and its index line in the same volume, in one local transaction.",
              "mark": ["tom", "v5"], "set": {"v5": vol(5, slips=True)}, "line": [1, 2, 3, 4]},
             {"say": "So the index is never behind its recipes, and one write touches one shard. Then Rosa looks up card two hundred forty-two.",
              "voice": "So the index is never behind its recipes, and one write touches one shard. Then Rosa looks up card two hundred forty-two.",
              "mark": ["v5"], "set": {"v5": vol(5, slips=True)}, "line": [5], "notes": [["left", "1 write, 1 shard", "mint"]]},
         ]},
        {"part": 0, "title": "Rosa opens all eight volumes, also the empty one",
         "chips": ["A scatter-gather read", "`card-242`: 6 of 8 shards", "Each shard is asked"],
         "flat": {"svg": SEQ_SCATTER},
         "beats": [
             {"say": "Card-242 has 10 payments in 6 of the 8 volumes. Rosa cannot know which six, so she asks each volume.",
              "voice": "Card two hundred forty-two has ten payments in six of the eight volumes. Rosa cannot know which six, so she asks each volume.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Volume 2 holds none of the card. Rosa asks it all the same, and it answers: none.",
              "voice": "Volume two holds none of the card. Rosa asks it all the same, and it answers: none.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "She asks the last volume too, and then she merges the answers.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "This read is a scatter-gather: ask each shard, then merge. A card with no payments also asks all eight.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 0, "title": "More volumes make each check more expensive",
         "chips": ["`ShardsContactedDemo`", "16,000, then 64,000 requests", "No unique value"],
         "show": BASE, "set": OPEN8, "links": HIDE,
         "code": {"title": "Output of ShardsContactedDemo", "lines": cut("box1 run_contacted",
             "8 shards; card-242 has 10 payments, ...",
             "on shards [0, 1, 1, 3, 4, 4, 4, 5, 7, 7]",
             "local index:      asks 8 shards;",
             "2,000 fraud checks a second cost 16,000",
             "shard requests with the local index,",
             "32 shards; card-242 has 10 payments, ...",
             "local index:      asks 32 shards;",
             "cost 64,000 shard requests")},
         "beats": [
             {"say": "Make a guess: what does one check for each payment cost on 32 shards?",
              "voice": "Make a guess: what does one check for each payment cost on thirty-two shards?",
              "mark": ["rosa"], "line": [0, 1]},
             {"say": "At 2,000 checks a second, 8 shards get 16,000 requests a second. On 32 shards, the demo printed 64,000.",
              "voice": "At two thousand checks a second, eight shards get sixteen thousand requests a second. On thirty-two shards, the demo printed sixty-four thousand.",
              "mark": ["rosa"], "line": [2, 3, 4, 6, 7], "notes": [["top", "32 shards: 64,000 requests", "danger"]]},
             {"say": "A new shard adds no capacity for this query, because each check asks it too.",
              "mark": ["v2"], "notes": [["top", "a new shard: more requests", "danger"]]},
             {"say": "A local index also cannot keep a value unique, because no volume sees the index of another volume.",
              "mark": ["v3", "v4"]},
             {"say": "The MongoDB router, `mongos`, sends a query with the shard key to one shard. Other queries go to each shard.",
              "voice": "The MongoDB router, mongo S, sends a query with the shard key to one shard. Other queries go to each shard.",
              "mark": ["v5"], "set": dict(SLIPS, v5=vol(5, slips=True, hot=True)), "notes": [["top", "shard key: one shard", "mint"]]},
         ]},
        # ================= part 2: the slowest shard sets the time
        {"part": 1, "title": "Rosa waits for her slowest volume",
         "chips": ["`FanOut.scatterMillis`", "2 to 3 ms, 1 in 100: 50 ms", "The slowest shard decides"],
         "show": BASE + ["watch"], "set": SLIPS, "links": HIDE,
         "code": {"title": "FanOut.kt", "lines": cut("fan",
             "fun shardMillis(rnd: Random): Double =",
             "  if (rnd.nextInt(100) == 0) 50.0",
             "  else 2.0 + rnd.nextDouble()",
             "fun scatterMillis(shards: Int, rnd: Random)",
             "  : Double {",
             "  return (1..shards).maxOf {",
             "    shardMillis(rnd) }",
             "}")},
         "beats": [
             {"say": "Now look at the time. Rosa can merge only after the last volume answers.",
              "mark": ["watch"], "notes": [["top", "the stopwatch: Rosa's wait", "sand"]]},
             {"say": "In this model, a volume answers in two to three milliseconds. But one time in one hundred, it takes fifty.",
              "mark": ["watch"], "line": [0, 1, 2], "notes": [["top", "a model, fixed seed", "plain"]]},
             {"say": "So a scatter-gather takes as long as its slowest answer. In the code, `scatterMillis` returns the largest time.",
              "voice": "So a scatter-gather takes as long as its slowest answer. In the code, scatter millis returns the largest time.",
              "mark": ["watch"], "line": [3, 4, 5, 6]},
             {"say": "Sort the times of many checks. The p99 is the time that 99 checks of 100 beat, and the p50 is the median.",
              "voice": "Sort the times of many checks. The P ninety-nine is the time that ninety-nine of one hundred beat, and the P fifty is the median.",
              "mark": ["watch"]},
             {"say": "With one volume, the p99 was 3.0 milliseconds. The slow answers hide in the last one percent.",
              "voice": "With one volume, the P ninety-nine was three point zero milliseconds. The slow answers hide in the last one percent.",
              "mark": ["watch"], "set": {"v0": vol(0, slips=True, hot=True)}, "notes": [["top", "1 shard: p99 3.0 ms", "mint"]]},
         ]},
        {"part": 1, "title": "At 100 volumes, most checks wait 50 ms",
         "chips": ["`FanOutTailDemo`", "10 shards: 9.7% wait", "100 shards: p50 50.0 ms"],
         "show": BASE + ["watch"], "set": SLIPS, "links": HIDE,
         "code": {"title": "Output of FanOutTailDemo", "lines": cut("box2 run_tail",
             "shards asked   p50 ms   p90 ms   p99 ms",
             "           1      2.5      2.9      3.0",
             "          10      2.9      3.0     50.0",
             "          20      3.0     50.0     50.0",
             "          50      3.0     50.0     50.0",
             "         100     50.0     50.0     50.0")},
         "beats": [
             {"say": "Make a guess: with 10 volumes, how many checks wait for a slow one?",
              "voice": "Make a guess: with ten volumes, how many checks wait for a slow one?",
              "mark": ["watch"], "set": OPEN8},
             {"say": "A check is fast only if all 10 answers are fast. The chance is 0.99 to the power 10, about 0.904.",
              "voice": "A check is fast only if all ten answers are fast. The chance is zero point nine nine to the power ten, about zero point nine zero four.",
              "mark": ["watch"], "set": dict(OPEN8, watch={"value": 0.3}), "line": [2],
              "notes": [["top", "0.99^10 = 0.904", "plain"]]},
             {"say": "So about 9.6 percent wait, and the demo counted 9.7 percent. Already the p99 is 50 milliseconds.",
              "voice": "So about nine point six percent wait, and the demo counted nine point seven percent. Already the P ninety-nine is fifty milliseconds.",
              "mark": ["watch"], "set": dict(OPEN8, watch={"value": 0.3}), "line": [2],
              "notes": [["top", "10 shards: 9.7% wait", "danger"]]},
             {"say": "With 50 volumes, 39.5 percent waited. With 100 volumes, 63.0 percent waited.",
              "voice": "With fifty volumes, thirty-nine point five percent waited. With one hundred volumes, sixty-three point zero percent waited.",
              "mark": ["watch"], "set": dict(OPEN8, watch={"value": 0.95}), "line": [4, 5],
              "notes": [["top", "100 shards: 63.0% wait", "danger"]]},
             {"say": "More than half of the checks now wait, so even the p50 was 50.0 milliseconds.",
              "voice": "More than half of the checks now wait, so even the P fifty was fifty point zero milliseconds.",
              "mark": ["watch"], "set": dict(OPEN8, watch={"value": 0.95}), "line": [5]},
         ]},
        {"part": 1, "title": "The cure for a slow tail: ask fewer volumes",
         "chips": ["Name the partition key", "A hedged request", "Fewer shards, shorter tail"],
         "callout": ["tip", "Rule", "Ask fewer shards: put the partition key in the query."],
         "show": BASE + ["watch"], "set": SLIPS, "links": HIDE,
         "code": {"title": "Four cures, from the lesson", "lines": cut("text",
             "1. Put the partition key in the query,",
             "2. Route by a value that you choose,",
             "3. Keep the shard count no larger than",
             "   the data needs.",
             "4. Send a hedged request.")},
         "beats": [
             {"say": "The cure is to open fewer volumes. When the question has the partition key, put it in the query.",
              "mark": ["v5"], "set": dict(SLIPS, v5=vol(5, slips=True, hot=True), watch={"value": 0.06}), "line": [0]},
             {"say": "Route by a value that you choose, so that the rows of one shop share a shard.",
              "mark": ["v3", "v4"], "line": [1]},
             {"say": "Keep the shard count no larger than the data needs.",
              "mark": ["v2"], "line": [2, 3]},
             {"say": "Or send a hedged request. If a shard is late, send the same read to another copy, and take the first answer.",
              "mark": ["watch"], "line": [4], "notes": [["top", "hedged: ask a second copy", "mint"]]},
             {"say": "But Rosa still asks each volume for one card. Can one look find card-242?",
              "voice": "But Rosa still asks each volume for one card. Can one look find card two hundred forty-two?",
              "mark": ["rosa"]},
         ]},
        # ================= part 3: a global index
        {"part": 2, "title": "One extra volume, sorted by ingredient",
         "chips": ["A global index", "1 index shard + 6 row shards", "Split by the indexed value"],
         "show": BASE + ["index"], "set": dict(SLIPS, **IDX_OK), "links": HIDE,
         "code": {"title": "Indexes.kt", "lines": cut("idx",
             "fun indexShardOf(card: String): Int =",
             "  shardFor(card, indexShards)",
             "val ids = index[indexShardOf(card)][card]",
             "  .orEmpty().toSet()",
             "return QueryResult(ids,",
             "  shardsContacted = 1 +",
             "    ids.map(::shardOf).toSet().size)")},
         "beats": [
             {"say": "Tom adds one extra volume, sorted by ingredient. It lists each dish and the volume that holds it.",
              "mark": ["index"], "notes": [["top", "the index volume", "sand"]]},
             {"say": "In the code, that is a global index. It covers all rows, and it is split into shards by the value that it indexes.",
              "mark": ["index"], "line": [0, 1], "notes": [["top", "global: split by card", "plain"]]},
             {"say": "All entries of card-242 sit on one index shard. Rosa reads that shard, and it returns payment ids.",
              "voice": "All entries of card two hundred forty-two sit on one index shard. Rosa reads that shard, and it returns payment ids.",
              "mark": ["index"], "set": {"index": {"rows": ROWS_OK, "hot": 0}}, "line": [2, 3]},
             {"say": "Then she fetches the rows. The demo asked 1 index shard and 6 row shards.",
              "voice": "Then she fetches the rows. The demo asked one index shard and six row shards.",
              "mark": ["index"], "set": {"index": {"rows": ROWS_OK, "hot": 0}}, "line": [4, 5, 6],
              "notes": [["top", "1 index, 6 row shards", "mint"]]},
             {"say": "If the index keeps a copy of the columns of the check, she needs no fetch. DynamoDB calls them projected attributes.",
              "voice": "If the index keeps a copy of the columns of the check, she needs no fetch. Dynamo D B calls them projected attributes.",
              "mark": ["index"]},
         ]},
        {"part": 2, "title": "Each new recipe now goes to two volumes",
         "chips": ["`GlobalIndexTable.insert`", "Each write: 2 shards", "A transaction or a lag"],
         "show": BASE + ["index"], "set": dict(SLIPS, **IDX_OK), "links": HIDE,
         "code": {"title": "Indexes.kt", "lines": cut("idx",
             "class GlobalIndexTable(shards: Int, ...",
             "fun insert(p: Payment): Int {",
             "  store(p)",
             "  pending += Pending(clock.now + lagMillis,",
             "    seq++, p.card, p.id)",
             "  return 2",
             "}")},
         "beats": [
             {"say": "The cost moves to the writes. A payment lands in its own volume, and its entry lands in the index volume.",
              "mark": ["tom", "index"], "set": {"v5": vol(5, slips=True, hot=True)}, "line": [1, 2],
              "notes": [["top", "each write: 2 shards", "danger"]]},
             {"say": "In the demo, each payment wrote two shards. A change of an indexed value takes two index writes: delete the old entry, put the new one.",
              "mark": ["index"], "line": [5]},
             {"say": "A store keeps the row and its entry in step in one of two ways. The first way: one transaction across two machines.",
              "mark": ["index"], "notes": [["left", "1: one transaction", "plain"]]},
             {"say": "Then the index is never behind, and it can keep a value unique. But each write pays for the agreement between machines.",
              "mark": ["index"]},
             {"say": "The second way is an asynchronous update. The write returns first, and the entry follows later.",
              "mark": ["index"], "set": {"index": {"rows": ROWS_LATE}}, "line": [3, 4],
              "notes": [["left", "2: the entry comes later", "plain"]]},
         ]},
        {"part": 2, "title": "Rosa reads the index before the entry lands",
         "chips": ["An asynchronous global index", "Read after the write", "The index misses it"],
         "flat": {"svg": SEQ_STALE},
         "beats": [
             {"say": "DynamoDB updates a global secondary index in this second way. The update comes within a fraction of a second, under normal conditions.",
              "voice": "Dynamo D B updates a global secondary index in this second way. The update comes within a fraction of a second, under normal conditions.",
              "n": 0},
             {"say": "Here is the order. Tom stores `pay-2242` of card-242 in volume 4, and the write returns.",
              "voice": "Here is the order. Tom stores payment two two four two, of the same card, in volume four, and the write returns.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Fifty milliseconds later, Rosa reads the index for card-242. `pay-2242` is not there yet.",
              "voice": "Fifty milliseconds later, Rosa reads the index for card two hundred forty-two. Payment two two four two is not there yet.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Only then does the entry land. Rosa counted one payment too few, and nobody got an error.",
              "n": 5, "hi": ["m4"]},
             {"say": "This is a stale read: an index read is eventually consistent. How often does it occur?",
              "n": 5, "hi": ["m3"]},
         ]},
        {"part": 2, "title": "At 50 ms, the check missed 7,694 of 10,000",
         "chips": ["`StaleIndexDemo`", "Lags made up: 30 to 120 ms", "At 50 ms: 76.9% missed"],
         "show": BASE + ["index"], "set": dict(SLIPS, index={"rows": ROWS_LATE}), "links": HIDE,
         "code": {"title": "Output of StaleIndexDemo", "lines": cut("box3 run_stale",
             "check runs after   index still missing ...",
             "   10 ms   10,000 of 10,000 (100.0%)",
             "   50 ms    7,694 of 10,000 (76.9%)",
             "  100 ms    2,316 of 10,000 (23.2%)",
             "  250 ms      206 of 10,000 (2.1%)",
             " 1000 ms        0 of 10,000 (0.0%)",
             "reading the row by its key: 0 of 10,000",
             "  missing, at any time")},
         "beats": [
             {"say": "The demo makes up its lags: 30 to 120 milliseconds. One time in 50, the lag is 600 milliseconds.",
              "voice": "The demo makes up its lags: thirty to one hundred twenty milliseconds. One time in fifty, the lag is six hundred milliseconds.",
              "mark": ["index"], "notes": [["top", "lags made up", "plain"]]},
             {"say": "Make a guess: a check 50 milliseconds after each payment. How many of 10,000 payments does it miss?",
              "voice": "Make a guess: a check fifty milliseconds after each payment. How many of ten thousand payments does it miss?",
              "mark": ["rosa"], "line": [0]},
             {"say": "It missed 7,694 of 10,000. At 250 milliseconds it missed 206, and at 1,000 milliseconds none.",
              "voice": "It missed seven thousand six hundred ninety-four of ten thousand. At two hundred fifty milliseconds it missed two hundred six, and at one thousand milliseconds none.",
              "mark": ["index"], "set": {"index": {"rows": ROWS_LATE, "bad": 2}}, "line": [2, 4, 5],
              "notes": [["top", "50 ms: 7,694 missed", "danger"]]},
             {"say": "A read of the row by its key missed zero, because the row lands with the write.",
              "mark": ["v5"], "set": {"v5": vol(5, slips=True, hot=True)}, "line": [6, 7],
              "notes": [["top", "by key: 0 missed", "mint"]]},
             {"say": "And if the global index lacks write capacity, DynamoDB throttles the writes to the table too.",
              "voice": "And if the global index lacks write capacity, Dynamo D B throttles the writes to the table too.",
              "mark": ["tom"]},
         ]},
        # ================= part 4: choose an index for each query
        {"part": 3, "title": "Choose the index per query, not per table",
         "chips": ["The rate of the query", "How many shards it asks", "How fresh it must be"],
         "show": BASE + ["index"], "set": dict(SLIPS, **IDX_OK), "links": HIDE,
         "code": {"title": "Two searches by card", "lines": cut("text",
             "the payments of card F this month",
             "It runs a few times a minute,",
             "and a second of lag does not matter.",
             "It runs 2,000 times a second,",
             "and it must count the payment of 50 ms ago.")},
         "beats": [
             {"say": "Each difference comes from one fact: where the entries live. So choose the index for each query.",
              "mark": ["index"], "notes": [["top", "an index for each query", "plain"]]},
             {"say": "Ask how often the query runs, and how many shards it asks. Then ask if it must see a write of fifty milliseconds ago.",
              "mark": ["rosa"]},
             {"say": "First, a screen for fraud analysts: the payments of one card this month. It runs a few times a minute.",
              "mark": ["index"], "line": [0, 1]},
             {"say": "A second of lag does not matter there. A global index fits, and a local index on eight shards fits too.",
              "mark": ["index"], "line": [2], "notes": [["top", "the screen: both fit", "mint"]]},
             {"say": "Second, Rosa's check. It runs 2,000 times a second, and it must count the payment of 50 milliseconds ago.",
              "voice": "Second, Rosa's check. It runs two thousand times a second, and it must count the payment of fifty milliseconds ago.",
              "mark": ["rosa"], "line": [3, 4]},
         ]},
        {"part": 3, "title": "On 64 volumes, both indexes fail the check",
         "chips": ["64 shards, 2,000 checks a second", "Local 47% wait, global 76.9% missed", "Neither index fits"],
         "show": BASE + ["index"], "set": dict(OPEN8, index={"rows": ROWS_LATE, "bad": 2}), "links": HIDE,
         "code": {"title": "The worked example", "lines": cut("worked",
             "local index, 64 shards",
             "  1 - 0.99^64 = 47% slow",
             "global index, async",
             "  76.9% missed at 50 ms")},
         "beats": [
             {"say": "Say the app has 64 volumes. The local index fails the time.",
              "voice": "Say the app has sixty-four volumes. The local index fails the time.",
              "mark": ["rosa"], "line": [0]},
             {"say": "One minus 0.99 to the power 64 is 47 percent. Almost half the checks wait for a slow volume.",
              "voice": "One minus zero point nine nine to the power sixty-four is forty-seven percent. Almost half the checks wait for a slow volume.",
              "mark": ["v3", "v4"], "line": [1], "notes": [["left", "local: 47% wait", "danger"]]},
             {"say": "The asynchronous global index fails the freshness. At 50 milliseconds, it missed 76.9 percent of the payments.",
              "voice": "The asynchronous global index fails the freshness. At fifty milliseconds, it missed seventy-six point nine percent of the payments.",
              "mark": ["index"], "line": [2, 3], "notes": [["right", "global: 76.9% missed", "danger"]]},
             {"say": "So neither index fits the check. What can Tom do in the same request as the payment?",
              "mark": ["tom"]},
         ]},
        {"part": 3, "title": "Tom updates a tally card for each card",
         "chips": ["A velocity counter", "Sharded by card, same request", "Drift if one write fails"],
         "callout": ["warn", "Rule", "Save the payment and its counter in one transaction."],
         "show": BASE + ["tally"], "set": SLIPS, "links": {RT: "solid"},
         "code": {"title": "The worked example", "lines": cut("worked",
             "data class Velocity(val card: String,",
             "  val minute: Long, val count: Int)",
             "fun pay(p: Payment) {",
             "    store.transact {",
             "        put(p)",
             "        increment(Velocity.key(p.card, ...",
             "    }",
             "}")},
         "beats": [
             {"say": "Tom keeps one tally card for each card number: the payments of that card in the last minute.",
              "mark": ["tally"], "notes": [["top", "a tally card per card", "sand"]]},
             {"say": "In the code, the tally card is a velocity counter, in a separate table that is sharded by card.",
              "mark": ["tally"], "line": [0, 1], "notes": [["top", "tally: a velocity counter", "sand"]]},
             {"say": "Tom stores the payment and adds one to the counter of its card, in the same request.",
              "mark": ["tom"], "line": [2, 3, 4, 5, 6, 7], "set": {"v5": vol(5, slips=True, hot=True)}},
             {"say": "Rosa reads one card on one shard, and the count is never late. It is a global index that your code keeps.",
              "mark": ["tally"], "move": [[RT, "req", 0], [RT, "back", 700, "back"]],
              "notes": [["top", "1 shard, never late", "mint"]]},
         ]},
        {"part": 3, "title": "A hand-made index can drift from its rows",
         "chips": ["One transaction, or a change stream", "A crash between two writes", "Nothing repairs the drift"],
         "show": BASE + ["tally"], "set": SLIPS, "links": {RT: "solid"},
         "code": {"title": "The worked example", "lines": cut("worked",
             "check card C   read Velocity(C, now) ...",
             "               = 1 shard, fresh",
             "risk           drift if the two writes",
             "  are not in one transaction")},
         "beats": [
             {"say": "A hand-made index has one known failure. Tom saves the payment, and then he faints before he updates the tally.",
              "mark": ["tom"], "dim": ["tom"], "line": [2, 3], "notes": [["top", "payment saved, tally not", "danger"]]},
             {"say": "Now the tally and the volumes disagree, and nothing repairs them. That failure is drift.",
              "mark": ["tally"], "dim": ["tom"], "notes": [["top", "drift", "danger"]]},
             {"say": "Keep the two writes in one transaction where the store allows it.",
              "mark": ["tally"], "line": [2, 3]},
             {"say": "Or build the counter from the change stream of the payments table.",
              "mark": ["tally"], "notes": [["top", "or: the change stream", "mint"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "7 tests fail, then pass", "Stubs fail until written"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest box3 run_stale",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.shard.l04.*'",
             "7 tests completed, 7 failed",
             "labs/sim/src/main/kotlin/sfz/shard/l04/Indexes.kt",
             "labs/sim/src/main/kotlin/sfz/shard/l04/FanOut.kt",
             "./gradlew :sim:test --tests 'sfz.shard.l04.*'",
             "a local index writes to one shard and reads from all ...",
             "an asynchronous global index misses a write until ...",
             "a scatter-gather is as slow as its slowest shard() PASSED",
             "BUILD SUCCESSFUL in 6s",
             "./gradlew :sim:demo ...",
             "... -Pmain=sfz.shard.l04.demo.StaleIndexDemoKt",
             "   50 ms    7,694 of 10,000 (76.9%)")}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, run the tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all seven tests failed at first. The tests use a virtual clock, so each result is exact.",
              "line": [2]},
             {"say": "In `Indexes.kt`, write the local index and the global index. In `FanOut.kt`, write `scatterMillis`.",
              "voice": "In Indexes dot K T, write the local index and the global index. In Fan Out dot K T, write scatter millis.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all seven tests passed in six seconds.",
              "line": [5, 6, 7, 8, 9]},
             {"say": "Last, run the stale index demo with the demo task of Gradle, and read the misses at fifty milliseconds.",
              "line": [10, 11, 12]},
         ]},
        {"part": 3, "title": "Rosa checks card-242 again, with one look",
         "chips": ["A query without the partition key", "`explain()` shows the shards", "Read your own write by key"],
         "show": BASE + ["tally"], "set": SLIPS, "links": {RT: "solid"},
         "code": {"title": "In your world", "lines": cut("text",
             "explain() on a sharded collection",
             "shows each shard that a query visits.",
             "Read the item by its key when your code",
             "must see its own write.")},
         "beats": [
             {"say": "The next payment with card-242 comes in. Rosa reads one tally card: 10 payments in the last minute.",
              "voice": "The next payment with card two hundred forty-two comes in. Rosa reads one tally card: ten payments in the last minute.",
              "mark": ["tally"], "move": [[RT, "req", 0], [RT, "back", 700, "back"]],
              "notes": [["top", "one look: 10 payments", "mint"]]},
             {"say": "A local index asks each volume and waits for the slowest. A global index writes two volumes and can be late.",
              "mark": ["v3", "v4"]},
             {"say": "In your code, look for each query that does not name the partition key. Which query opens every volume?",
              "mark": ["rosa"], "notes": [["top", "which query asks all?", "sand"]]},
             {"say": "In MongoDB, `explain()` on a sharded collection shows each shard that a query visits.",
              "voice": "In MongoDB, explain on a sharded collection shows each shard that a query visits.",
              "mark": ["rosa"], "line": [0, 1]},
             {"say": "And when your code must see its own write, read the row by its key, not through a global index.",
              "mark": ["v5"], "set": {"v5": vol(5, slips=True, hot=True)}, "line": [2, 3]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"thing", "nothing", "string"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/shard-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
