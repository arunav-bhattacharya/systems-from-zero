#!/usr/bin/env python3
"""The story video of shard-01, "Splitting data: key ranges, hashes and tenants": writes content/story/shard-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/shard01_stage.py): the same supermarket with
a cloakroom by its door, the same people and the same objects, and it plays alone.

The plan:
- The place: your payments store as a supermarket, with a cloakroom by its door. Each payment is an item, and 20,000 new items arrive each second. The table holds 3 TB.
- The people: Anna shelves the items in aisles in key order (key ranges, the supermarket aisles of the data model lesson). Ben hangs coats on his rail by their tickets (hash shards, the coat rail of Redis Cluster). Only these two have names.
- The stake: one aisle (one machine) shelves 8,000 a second and stores 4 TB. A split that is not even leaves one aisle full while the others wait, and nobody gets an error.
- Steps 1 to 4 (part 1): one aisle is too small; copies help the readers but each copy takes all 20,000; 8 aisles take about 2,500 each (a shard, a node with several shards, the two maps); skew and a hot spot, and the costs of a split.
- Steps 5 to 9 (part 2): the boundary card and a binary search (7 boundaries, 17 comparisons for 100,000 shards); the day of one shop is one stretch, and the boundaries come from 20,000 morning keys; the afternoon puts all 10,000 on aisle 7; a split only makes a new last aisle (MongoDB maxKey) and a bulk load hides it; the shop first spreads 1,178 to 1,329, and a time range then asks all 8.
- Steps 10 to 14 (part 3): the ticket is a hash (md5, pay-20000 on 3, pay-20001 on 7); the hash must be the same in each process (String.hashCode, floorMod); a range of times asks each hook (a sequence diagram of the scatter); a key in two parts (hash the shop, sort by time); Black Friday puts 3,094 on hook 7: a hash spreads keys, not requests.
- Steps 15 to 18 (part 4): each shop is a tenant (Notion: 480 logical shards, 32 then 96 machines); a cloakroom for each group is a cell (AWS: 10 cells, 90% unaffected); by hash, T-0001 shares cell 6 with 97 shops (3,573, 17.9%); by size, T-0001 gets a cell alone (1,923 to 1,926).
- Step 19: how to do it on your own computer (16 tests, the three demos). Step 20: the return.
- The first fix that fails: copies of the full aisle (each copy takes each write). Then aisles in time order: a split only makes a new last aisle.
- The turn: put the shop first in the key, or let a ticket (a hash) pick the hook; and give each group of shops a cloakroom, with the biggest shop placed by size.
- The real thing: RangeSharding.shardOf (the binary search), fromSample, HashSharding.shardOf and stableHash, the outputs of RangeShardsDemo, HashShardsDemo and TenantCellsDemo, and TenantPlacement.bySize, in code panels.
- The cost or the limit: a range scan over time asks each shard; one busy key stays on one shard; a change of the key moves each row; a tenant too big for one shard must split inside itself.
- The return: the next afternoon, the delivery spreads over each aisle and each cloakroom. In your code, look for the first field of your partition key: a UUIDv7, an ObjectId, a sequence or a created_at put the time first.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from shard01_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/shard-01"
LESSON = json.loads((ROOT / "content/lessons/shard-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "shard": (LAB / "solution/kotlin/sfz/shard/l01/Sharding.kt").read_text(),
    "ten": (LAB / "solution/kotlin/sfz/shard/l01/Tenants.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/shard/l01/ShardingTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "task": "cd labs",
}
for f in RUN.glob("*.txt"):   # the measured output of the test Mac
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


V_A, V_B = "va", "vb"
COATS = ["navy", "red", "camel", "grey"]
AISLES = {"a0": {"name": "Aisles 0-6"}, "a7": {"name": "Aisle 7"}}
BASE = ["van", "anna", "ben", "a0", "a7", "rail", "gauge"]
RANGE = dict(AISLES, gauge={"value": 0.31})
HIDE_B, HIDE_A = {V_B: "hide"}, {V_A: "hide"}
HOOKS = {"coats": COATS, "signs": ["3", "7"]}
PARTY = [["navy", "mark"], ["red", "mark"], ["camel", "mark"], "grey"]

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the card of boundaries that Anna reads (the router of key ranges), and a second cloakroom (a cell alone)
things["card"] = {"kind": "NoteCard", "at": [-14, 4], "phone": None, "name": "Anna's card", "tag": "over",
                  "opts": {"title": "boundaries", "rows": ["7 cuts", "8 aisles", "sorted"]}}
things["cell0"] = {"kind": "CoatRail", "at": [2, 16], "phone": None, "name": "Cloakroom 0", "tag": "over",
                   "opts": {"coats": [["navy", "mark"]], "signs": ["0"]}}

# the left notes move up and out, so that they stay clear of Anna's card
SLOTS = json.loads(json.dumps(STAGE["slots"]))
SLOTS["left"]["wide"] = [-250, -30]

SEQ_SCAN = seq(["Payment app", "Router", "Shard 0", "Shard 7"], [
    {"from": "Payment app", "to": "Router", "label": "14:00 to 14:05?"},
    {"from": "Router", "to": "Shard 0", "label": "scan"},
    {"from": "Shard 0", "to": "Router", "label": "rows", "kind": "reply"},
    {"from": "Router", "to": "Shard 7", "label": "scan (and 6 more)"},
    {"from": "Shard 7", "to": "Router", "label": "rows", "kind": "reply"},
    {"from": "Router", "to": "Payment app", "label": "merged rows", "kind": "reply"},
], label="A range of times on hash shards: the router asks each of the 8 shards, then merges the rows")

STORY = {
    "slug": "shard-01", "lesson": "shard-01", "section": 0,
    "title": "Aisles, tickets and cloakrooms: how a store splits its rows",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": SLOTS,
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: copies cannot shrink the data
        {"part": 0, "title": "One aisle cannot shelve twenty thousand a second",
         "chips": ["One payments table, 3 TB", "20,000 inserts a second", "One machine: 8,000 a second"],
         "show": BASE, "set": dict(AISLES, a0={"name": "Aisle"}, gauge={"value": 1}), "links": HIDE_B,
         "code": {"title": "The paper count of the lesson", "lines": cut("box1",
             "Take a payments table of 3 TB that takes",
             "20,000 inserts a second.",
             "One machine stores 4 TB and writes 8,000",
             "inserts a second.")},
         "beats": [
             {"say": "Your payments store is a supermarket, and each payment is an item. Each second, 20,000 new items arrive.",
              "voice": "Your payments store is a supermarket, and each payment is an item. Each second, twenty thousand new items arrive.",
              "mark": ["van"], "line": [1], "notes": [["top", "20,000 items a second", "sand"]]},
             {"say": "Anna shelves the items. In the code, an item is a row, and her one aisle is the one machine of the store.",
              "mark": ["anna"], "notes": [["top", "an item: a row", "sand"]]},
             {"say": "The table holds 3 TB. One machine stores 4 TB, and it writes only 8,000 rows a second.",
              "voice": "The table holds three terabytes. One machine stores four terabytes, and it writes only eight thousand rows a second.",
              "mark": ["a7"], "line": [0, 2, 3], "move": [[V_A, "write", 0], [V_A, "write", 400], [V_A, "write", 800]],
              "notes": [["top", "one machine: 8,000 a second", "danger"]]},
             {"say": "So the delivery waits at the door. Make a guess: what does Anna try first?",
              "mark": ["gauge"]},
         ]},
        {"part": 0, "title": "Copies help the readers, and each copy takes everything",
         "chips": ["One leader, 3 followers", "Each copy applies 20,000 a second", "Over the limit of 8,000"],
         "show": BASE, "set": dict(gauge={"value": 1}, a0={"name": "Copy 1"}, a7={"name": "Copy 2"}), "links": HIDE_B,
         "code": {"title": "The paper count of the lesson", "lines": cut("box1",
             "With 3 followers, each of the 4 machines",
             "stores 3 TB and applies 20,000 inserts",
             "a second. That is over the limit of 8,000.")},
         "beats": [
             {"say": "Anna adds copies of the full aisle: one leader and 3 followers. Three followers serve three times as many reads.",
              "voice": "Anna adds copies of the full aisle: one leader and three followers. Three followers serve three times as many reads.",
              "mark": ["a0"], "notes": [["top", "one leader, 3 followers", "plain"]]},
             {"say": "But each copy stores each row, and each copy applies each write.",
              "mark": ["a7"], "line": [0, 1], "move": [[V_A, "write", 0], [V_A, "write", 400]]},
             {"say": "So each of the 4 machines takes all 20,000 inserts a second. If the leader cannot keep up, its followers cannot either.",
              "voice": "So each of the four machines takes all twenty thousand inserts a second. If the leader cannot keep up, its followers cannot either.",
              "mark": ["gauge"], "line": [1, 2], "notes": [["top", "each copy: 20,000 a second", "danger"]]},
             {"say": "That is the first fix, and it fails. A copy makes neither the data nor the writes smaller.",
              "mark": ["anna"], "notes": [["top", "first fix fails: copies", "danger"]]},
         ]},
        {"part": 0, "title": "Eight aisles each take about two thousand five hundred",
         "chips": ["8 shards, each with a leader", "About 375 GB and 2,500 a second", "Two maps to keep"],
         "show": BASE, "set": RANGE, "links": HIDE_B,
         "code": {"title": "The paper count of the lesson", "lines": cut("box1",
             "With 8 shards, each leader stores about",
             "375 GB and takes about 2,500 inserts",
             "Only the shards fit.",
             "Each shard still needs its own followers",
             "for reads and for failover.")},
         "beats": [
             {"say": "So Anna cuts the items into 8 aisles, and each item lives in exactly one aisle. In the code, an aisle is a shard.",
              "voice": "So Anna cuts the items into eight aisles, and each item lives in exactly one aisle. In the code, an aisle is a shard.",
              "mark": ["a0"], "notes": [["top", "an aisle: a shard", "sand"]]},
             {"say": "Each shard stores about 375 GB and takes about 2,500 inserts a second. Only the shards fit.",
              "voice": "Each shard stores about three hundred seventy-five gigabytes and takes about two thousand five hundred inserts a second. Only the shards fit.",
              "mark": ["gauge"], "line": [0, 1, 2], "notes": [["top", "about 2,500 each", "mint"]]},
             {"say": "Sharding does not replace copies. Each shard still has its own leader and followers, for reads and for failover.",
              "mark": ["a7"], "line": [3, 4]},
             {"say": "One machine, a node, holds several shards. It leads some of them and follows others.",
              "mark": ["a0"], "notes": [["left", "a node: several shards", "plain"]]},
             {"say": "So the store keeps two maps: partition key to shard, and shard to nodes. The partition key is the field that picks the shard.",
              "mark": ["anna"], "notes": [["top", "two maps to keep", "plain"]]},
         ]},
        {"part": 0, "title": "An uneven split leaves one aisle full",
         "chips": ["Skew and a hot spot", "Half the writes on 1 of 8", "Only 2 times one machine"],
         "show": BASE, "set": dict(AISLES, gauge={"value": 1}), "links": HIDE_B,
         "beats": [
             {"say": "The first map must also spread the work. A split is skewed when some shards get more rows or requests than others.",
              "mark": ["a7"], "notes": [["top", "skew: an uneven split", "plain"]]},
             {"say": "Say aisle 7 takes half of each delivery. That aisle is a hot spot, a shard with far more load than the rest.",
              "voice": "Say aisle seven takes half of each delivery. That aisle is a hot spot, a shard with far more load than the rest.",
              "mark": ["a7"], "move": [[V_A, "write", 0], [V_A, "write", 300], [V_A, "write", 600]],
              "notes": [["top", "a hot spot: aisle 7", "danger"]]},
             {"say": "Aisle 7 is full when the whole store does only twice the work of one machine. Skew takes away the gain.",
              "voice": "Aisle seven is full when the whole store does only twice the work of one machine. Skew takes away the gain.",
              "mark": ["gauge"], "notes": [["top", "only 2 times one machine", "danger"]]},
             {"say": "A split also has costs. A query for rows on several shards asks several machines.",
              "mark": ["van"], "move": [[V_A, "back", 0, "back"]]},
             {"say": "A change to rows on two shards needs a protocol across machines. And a new partition key later moves each row.",
              "mark": ["anna"], "notes": [["top", "new key: each row moves", "danger"]]},
         ]},
        # ================= part 2: key ranges
        {"part": 1, "title": "Anna finds the aisle with a binary search",
         "chips": ["7 boundaries for 8 shards", "17 comparisons for 100,000 shards", "Equal goes right"],
         "show": BASE + ["card"], "set": RANGE, "links": HIDE_B,
         "code": {"title": "Sharding.kt, RangeSharding", "lines": cut("shard",
             "override fun shardOf(key: String): Int {",
             "  var lo = 0",
             "  var hi = boundaries.size",
             "  while (lo < hi) {",
             "    val mid = (lo + hi) ushr 1",
             "    if (boundaries[mid] <= key) lo = mid + 1",
             "      else hi = mid",
             "  return lo")},
         "beats": [
             {"say": "Anna keeps the items in key order, and each aisle holds one unbroken stretch of keys. That scheme is key-range sharding.",
              "mark": ["a0", "a7"], "notes": [["top", "an aisle: one key stretch", "sand"]]},
             {"say": "Her card lists the cuts between the aisles: 7 boundaries for 8 aisles.",
              "voice": "Her card lists the cuts between the aisles: seven boundaries for eight aisles.",
              "mark": ["card"], "notes": [["left", "7 boundaries", "plain"]]},
             {"say": "In the code, Anna and her card are the router. The router is the code that sends each request to its shard.",
              "mark": ["anna"], "notes": [["top", "Anna with card: the router", "sand"]]},
             {"say": "To place a key, the router runs a binary search over the boundaries. A key equal to a boundary goes to the shard on its right.",
              "mark": ["card"], "line": [1, 2, 3, 4, 5, 6]},
             {"say": "The answer is the count of boundaries at or below the key. For 100,000 shards, the search needs only 17 comparisons.",
              "voice": "The answer is the count of boundaries at or below the key. For one hundred thousand shards, the search needs only seventeen comparisons.",
              "mark": ["card"], "line": [7], "notes": [["left", "100,000 shards: 17 steps", "mint"]]},
         ]},
        {"part": 1, "title": "The day of one shop is one stretch",
         "chips": ["`M-0042#09:15:03#pay-81701`", "Boundaries cut from 20,000 keys", "The cuts fit the sample"],
         "show": BASE + ["card"], "set": RANGE, "links": HIDE_B,
         "code": {"title": "Sharding.kt, RangeSharding", "lines": cut("shard text",
             "fun fromSample(sample: Collection<String>,",
             "val sorted = sample.toSortedSet().toList()",
             "return RangeSharding((1 until shards)",
             "  .map { i ->",
             "    sorted[i * sorted.size / shards] })",
             "",
             "M-0042#09:15:03#pay-81701")},
         "beats": [
             {"say": "The strength of ranges is the range scan. Neighbour keys share an aisle, so a scan over neighbour keys reads one shard.",
              "mark": ["a0"], "move": [[V_A, "back", 0, "back"]], "notes": [["top", "a range scan: one shard", "mint"]]},
             {"say": "Make the key the shop id, then the time, then the payment id. Then the day of shop `M-0042` is one stretch.",
              "voice": "Make the key the shop id, then the time, then the payment id. Then the day of shop M zero zero four two is one stretch.",
              "mark": ["a0"], "line": [6], "notes": [["left", "shop, then time, then id", "plain"]]},
             {"say": "Where do the boundaries go? The store sorts a sample of keys and cuts it into equal runs.",
              "mark": ["card"], "line": [0, 1, 2, 3, 4]},
             {"say": "The demo cuts 8 aisles from 20,000 morning payments, so each aisle holds 2,500 of them.",
              "voice": "The demo cuts eight aisles from twenty thousand morning payments, so each aisle holds two thousand five hundred of them.",
              "mark": ["card"], "set": {"card": {"rows": ["20,000 keys", "cut into 8", "2,500 each"]}},
              "notes": [["left", "2,500 in each aisle", "plain"]]},
             {"say": "Now put the time first in the key, and the afternoon starts. Make a guess: where do the new payments land?",
              "mark": ["van"]},
         ]},
        {"part": 1, "title": "All ten thousand afternoon payments land in aisle seven",
         "chips": ["The time first in the key", "`[0, 0, 0, 0, 0, 0, 0, 10000]`", "One aisle takes each insert"],
         "show": BASE + ["card"], "set": RANGE, "links": HIDE_B,
         "code": {"title": "Output of RangeShardsDemo", "lines": cut("box2 run_RangeShardsDemoKt",
             "key = time first, for example",
             "  0000050400000#pay-20000",
             "afternoon inserts per shard:",
             "  [0, 0, 0, 0, 0, 0, 0, 10000]",
             "shards holding 14:00 to 14:05:  [7]")},
         "beats": [
             {"say": "Each new payment has a later time than each stored payment. So each new key sorts past the last boundary.",
              "mark": ["card"], "line": [0, 1], "move": [[V_A, "write", 0], [V_A, "write", 400], [V_A, "write", 800]]},
             {"say": "On the test Mac, the demo counted 0 on aisles 0 to 6. All 10,000 afternoon payments landed in aisle 7.",
              "voice": "On the test Mac, the demo counted zero on aisles zero to six. All ten thousand afternoon payments landed in aisle seven.",
              "mark": ["a7"], "line": [2, 3], "set": {"gauge": {"value": 1}},
              "move": [[V_A, "write", 0], [V_A, "write", 300], [V_A, "write", 600]],
              "notes": [["top", "aisle 7: all 10,000", "danger"]]},
             {"say": "The data is seeded, so each run gives the same counts. No error comes, and seven aisles wait.",
              "mark": ["a0"], "set": {"gauge": {"value": 1}}},
             {"say": "One good thing stays. The five minutes after two o'clock live in aisle 7 alone, so that report reads one shard.",
              "voice": "One good thing stays. The five minutes after two o'clock live in aisle seven alone, so that report reads one shard.",
              "mark": ["a7"], "line": [4], "set": {"gauge": {"value": 1}}},
         ]},
        {"part": 1, "title": "A split only makes a new last aisle",
         "chips": ["Split the busy shard", "MongoDB: the chunk with `maxKey`", "A bulk load hides the bug"],
         "show": BASE + ["card"], "set": dict(AISLES, gauge={"value": 1}), "links": HIDE_B,
         "code": {"title": "MongoDB manual, quoted in the lesson", "lines": cut("text",
             "If the shard key value always increases,",
             "all new inserts go to the chunk with",
             "maxKey as its upper bound.",
             "The manual suggests hashed sharding",
             "for such a key.")},
         "beats": [
             {"say": "Anna tries a second fix: she splits aisle 7 in two. The upper half is now the last aisle, and it takes each insert.",
              "voice": "Anna tries a second fix: she splits aisle seven in two. The upper half is now the last aisle, and it takes each insert.",
              "mark": ["a7"], "set": {"a7": {"name": "New last aisle"}, "gauge": {"value": 1}},
              "move": [[V_A, "write", 0], [V_A, "write", 400]], "notes": [["top", "second fix fails: a split", "danger"]]},
             {"say": "The MongoDB manual says it directly. If the shard key always increases, all new inserts go to the chunk with max key as its upper bound.",
              "voice": "The Mongo D B manual says it directly. If the shard key always increases, all new inserts go to the chunk with max key as its upper bound.",
              "mark": ["a7"], "line": [0, 1, 2], "set": {"a7": {"name": "New last aisle"}}},
             {"say": "This bug hides in tests. A bulk load of old payments spreads well, because the boundaries fit it.",
              "mark": ["card"], "set": {"a7": {"name": "New last aisle"}}, "notes": [["left", "old rows spread well", "plain"]]},
             {"say": "Live traffic is the problem, because each live payment is the newest. So what comes before the time?",
              "mark": ["van"], "set": {"a7": {"name": "New last aisle"}}, "move": [[V_A, "write", 0]]},
         ]},
        {"part": 1, "title": "The shop first spreads the afternoon over each aisle",
         "chips": ["Shop, then time, then id", "1,178 to 1,329 a shard", "A time range asks all 8"],
         "show": BASE + ["card"], "set": RANGE, "links": HIDE_B,
         "code": {"title": "Output of RangeShardsDemo", "lines": cut("box2 run_RangeShardsDemoKt",
             "key = merchant first, for example",
             "  M-0364#0000050400000#pay-20000",
             "afternoon inserts per shard:",
             "  [1251, 1329, 1240, 1235,",
             "   1211, 1278, 1178, 1278]",
             "shards holding 14:00 to 14:05:",
             "  [0, 1, 2, 3, 4, 5, 6, 7]",
             "shards holding M-0042's day:    [0]")},
         "beats": [
             {"say": "Anna puts the shop first, with the time second. The 10,000 afternoon payments landed 1,178 to 1,329 in each aisle.",
              "voice": "Anna puts the shop first, with the time second. The ten thousand afternoon payments landed one thousand one hundred seventy-eight to one thousand three hundred twenty-nine in each aisle.",
              "mark": ["a0", "a7"], "line": [0, 1, 2, 3, 4], "set": {"gauge": {"value": 0.31}},
              "move": [[V_A, "write", 0], [V_A, "write", 400]], "notes": [["top", "1,178 to 1,329 an aisle", "mint"]]},
             {"say": "The day of `M-0042` is one stretch in aisle 0.",
              "voice": "The day of M zero zero four two is one stretch in aisle zero.",
              "mark": ["a0"], "line": [7]},
             {"say": "The price is the other question. The five minutes after two o'clock were one shard, and now they ask all 8.",
              "voice": "The price is the other question. The five minutes after two o'clock were one shard, and now they ask all eight.",
              "mark": ["van"], "line": [5, 6], "move": [[V_A, "back", 0, "back"]],
              "notes": [["top", "a time range: all 8", "danger"]]},
             {"say": "The first field of the key decides where new rows land. So choose it from the query that must be cheap.",
              "mark": ["card"], "notes": [["top", "the first field decides", "mint"]]},
         ]},
        # ================= part 3: hash shards
        {"part": 2, "title": "Ben's ticket is a hash that picks the hook",
         "chips": ["`md5(key) mod 8`", "`pay-20000`: 3, `pay-20001`: 7", "Neighbour keys land far apart"],
         "show": BASE, "set": dict(RANGE, rail=HOOKS), "links": HIDE_A,
         "code": {"title": "Sharding.kt, HashSharding", "lines": cut("shard",
             "override fun shardOf(key: String): Int =",
             "  Math.floorMod(stableHash(key),",
             "    shardCount.toLong()).toInt()",
             "",
             "fun stableHash(key: String): Long =",
             "  ByteBuffer.wrap(MessageDigest",
             "    .getInstance(\"MD5\")")},
         "beats": [
             {"say": "At the cloakroom, Ben has a different plan. He hangs each coat by the number on its ticket, and the number picks the hook.",
              "mark": ["ben"], "move": [[V_B, "write", 0]], "notes": [["top", "a ticket picks the hook", "sand"]]},
             {"say": "In the code, the ticket is a hash, and a hook is a shard. A hash function turns a string into a number that looks random.",
              "mark": ["rail"], "line": [4, 5, 6], "notes": [["top", "a ticket: a hash", "sand"]]},
             {"say": "The same string always gives the same number. The lab takes the first 8 bytes of M D five.",
              "voice": "The same string always gives the same number. The lab takes the first eight bytes of M D five.",
              "mark": ["rail"], "line": [4, 5, 6]},
             {"say": "Then it divides by the shard count and keeps the remainder. That scheme is hash sharding, written hash mod N.",
              "mark": ["rail"], "line": [0, 1, 2], "notes": [["right", "hash mod N", "plain"]]},
             {"say": "`pay-20000` lands on shard 3. Its neighbour `pay-20001` lands on shard 7.",
              "voice": "Pay two zero zero zero zero lands on shard three. Its neighbour, pay two zero zero zero one, lands on shard seven.",
              "mark": ["rail"], "move": [[V_B, "write", 0], [V_B, "write", 500]],
              "notes": [["right", "pay-20000: 3, pay-20001: 7", "plain"]]},
         ]},
        {"part": 2, "title": "Each process must read the same ticket",
         "chips": ["A stable hash", "`hashCode`: 106441804, 805, 806", "`%` gives a negative shard"],
         "show": BASE, "set": dict(RANGE, rail=HOOKS), "links": HIDE_A,
         "code": {"title": "Sharding.kt, its test and the demo", "lines": cut("shard test box3 run_HashShardsDemoKt",
             "// floorMod, not %: the hash is signed",
             "assertThat(HashSharding(8).shardOf(\"pay-1\"))",
             "  .isEqualTo(2) // floorMod: never negative",
             "",
             "String.hashCode() of pay-1, pay-2, pay-3:",
             "  [106441804, 106441805, 106441806]")},
         "beats": [
             {"say": "The hash must give the same number in each process, on each machine, on each day. If not, a payment that you store today is lost tomorrow.",
              "mark": ["ben"], "notes": [["top", "the same in each process", "mint"]]},
             {"say": "The hash is a signed number, so it can be negative. The lab uses floor mod, because the percent sign can give a negative shard.",
              "voice": "The hash is a signed number, so it can be negative. The lab uses floor mod, because the percent sign can give a negative shard.",
              "mark": ["rail"], "line": [0, 1, 2]},
             {"say": "What about the hash code of a Java string? It is stable, but it mixes badly.",
              "mark": ["rail"], "line": [4]},
             {"say": "On the test Mac, `pay-1`, `pay-2` and `pay-3` gave three numbers in a row. Each is one more than the last.",
              "voice": "On the test Mac, pay one, pay two and pay three gave three numbers in a row. Each is one more than the last.",
              "mark": ["rail"], "line": [5], "notes": [["right", "three numbers in a row", "danger"]]},
         ]},
        {"part": 2, "title": "A range of times asks each of the hooks",
         "chips": ["Time and id hashed", "1,202 to 1,299 a shard", "Each range asks all 8"],
         "flat": {"svg": SEQ_SCAN},
         "code": {"title": "Sharding.kt and HashShardsDemo", "lines": cut("shard box3 run_HashShardsDemoKt",
             "override fun shardsForRange(",
             "  else (0 until shardCount).toSet()",
             "",
             "partition key = time + id",
             "  normal afternoon, inserts per shard:",
             "  [1248, 1223, 1202, 1229,",
             "   1277, 1264, 1299, 1258]")},
         "beats": [
             {"say": "Ben hashes the time and the payment id. The 10,000 afternoon payments landed 1,202 to 1,299 on each hook.",
              "voice": "Ben hashes the time and the payment id. The ten thousand afternoon payments landed one thousand two hundred two to one thousand two hundred ninety-nine on each hook.",
              "line": [3, 4, 5, 6]},
             {"say": "But the range scan is gone. The app asks for the five minutes after two o'clock.",
              "n": 1, "hi": ["m0"]},
             {"say": "Nothing tells the router which shards to skip. So it asks shard 0, and shard 0 sends its rows.",
              "voice": "Nothing tells the router which shards to skip. So it asks shard zero, and shard zero sends its rows.",
              "n": 3, "hi": ["m1", "m2"], "line": [0, 1]},
             {"say": "It asks each other shard, up to shard 7. Then it merges the rows for the app.",
              "voice": "It asks each other shard, up to shard seven. Then it merges the rows for the app.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "A hash scatters neighbour keys on purpose, so any range can touch each shard.",
              "n": 6, "hi": ["p:Router"], "line": [1]},
         ]},
        {"part": 2, "title": "Hash the shop, then sort by time inside it",
         "chips": ["A key in two parts", "Cassandra and DynamoDB", "The day of `M-0042`: shard 7"],
         "show": BASE, "set": dict(RANGE, rail=HOOKS), "links": HIDE_A,
         "code": {"title": "HashShardsDemo", "lines": cut("box3 run_HashShardsDemoKt",
             "val byMerchant = { p: Pay -> p.merchant }",
             "// the partition key alone; rows sort",
             "   by time inside it",
             "",
             "partition key = merchant",
             "  shards holding M-0042's day:    [7]")},
         "beats": [
             {"say": "Cassandra and DynamoDB get part of the scan back with a key in two parts.",
              "voice": "Cassandra and Dynamo D B get part of the scan back with a key in two parts.",
              "mark": ["rail"], "notes": [["top", "a key in two parts", "plain"]]},
             {"say": "The first part is hashed, and it picks the shard. The second part sorts the rows inside one partition.",
              "mark": ["rail"], "line": [0, 1, 2]},
             {"say": "So Ben hashes the shop, and he sorts by time. The day of `M-0042` is one sorted run on shard 7.",
              "voice": "So Ben hashes the shop, and he sorts by time. The day of M zero zero four two is one sorted run on shard seven.",
              "mark": ["rail"], "line": [4, 5], "set": {"rail": {"coats": ["navy", ["red", "mark"], "camel", "grey"], "signs": ["3", "7"]}},
              "notes": [["right", "M-0042: shard 7", "plain"]]},
             {"say": "But each row with the same partition key lands on the same shard. What if one shop gets very busy?",
              "mark": ["ben"]},
         ]},
        {"part": 2, "title": "A coach party on one ticket fills one hook",
         "chips": ["Black Friday: `M-0042` takes each fifth", "3,094 of 10,000 on shard 7", "More shards do not help"],
         "show": BASE, "set": dict(RANGE, rail=HOOKS), "links": HIDE_A,
         "code": {"title": "HashShardsDemo", "lines": cut("box3 run_HashShardsDemoKt",
             "val blackFriday = afternoon.mapIndexed {",
             " if (i % 5 == 0) p.copy(merchant = \"M-0042\")",
             "",
             "partition key = merchant",
             "  Black Friday,     inserts per shard:",
             "  [927, 1028, 1136, 969,",
             "   940, 1083, 823, 3094]")},
         "beats": [
             {"say": "On Black Friday, shop `M-0042` takes each fifth payment. That is a coach party with 40 coats on one ticket.",
              "voice": "On Black Friday, shop M zero zero four two takes each fifth payment. That is a coach party with forty coats on one ticket.",
              "mark": ["ben"], "line": [0, 1], "notes": [["top", "one ticket, many coats", "sand"]]},
             {"say": "Make a guess: how many of the 10,000 payments land on shard 7?",
              "voice": "Make a guess: how many of the ten thousand payments land on shard seven?",
              "mark": ["rail"]},
             {"say": "Shard 7 got 3,094. The other shards got 823 to 1,136.",
              "voice": "Shard seven got three thousand ninety-four. The other shards got eight hundred twenty-three to one thousand one hundred thirty-six.",
              "mark": ["rail"], "line": [4, 5, 6], "set": {"rail": {"coats": PARTY, "signs": ["3", "7"]}, "gauge": {"value": 1}},
              "move": [[V_B, "write", 0], [V_B, "write", 300], [V_B, "write", 600]],
              "notes": [["top", "shard 7: 3,094", "danger"]]},
             {"say": "More shards do not help, because the busy shop stays on one shard. A hash spreads keys, not requests.",
              "mark": ["gauge"], "set": {"rail": {"coats": PARTY, "signs": ["3", "7"]}, "gauge": {"value": 1}},
              "notes": [["top", "keys spread, requests do not", "danger"]]},
             {"say": "Hash mod N has one more cost: when N changes, most keys move. And how do you keep one big shop apart from the others?",
              "mark": ["ben"], "set": {"rail": {"coats": PARTY, "signs": ["3", "7"]}, "gauge": {"value": 1}}},
         ]},
        # ================= part 4: tenants and cells
        {"part": 3, "title": "Each shop is a tenant behind its own wall",
         "chips": ["The shop id as the partition key", "Notion: 480 shards, 32 machines", "Peak over 90% CPU"],
         "show": BASE, "set": dict(RANGE, rail=HOOKS, gauge={"value": 0.9, "name": "Peak CPU"}), "links": HIDE_A,
         "code": {"title": "Notion, as the lesson tells it", "lines": cut("text",
             "used the workspace id as the partition key",
             "made 480 logical shards on 32 databases",
             "Each logical shard is a schema.",
             "some databases passed 90% CPU at peak",
             "Notion moved to 96 machines with 5 schemas",
             "the peak fell to about 20%.")},
         "beats": [
             {"say": "A tenant is a customer whose data the app keeps apart from the data of other customers. Here each shop is a tenant.",
              "mark": ["ben"], "notes": [["top", "a shop: a tenant", "sand"]]},
             {"say": "Almost each request is about one shop: its payments, its refunds, its balance. So the shop id is the partition key.",
              "mark": ["rail"], "move": [[V_B, "write", 0]]},
             {"say": "Notion did this with PostgreSQL. It made 480 logical shards on 32 databases, and each logical shard is a schema.",
              "voice": "Notion did this with Postgres. It made four hundred eighty logical shards on thirty-two databases, and each logical shard is a schema.",
              "mark": ["a0"], "line": [0, 1, 2], "set": {"a0": {"name": "480 shards"}}},
             {"say": "Later, some databases passed 90 percent of their C P U at peak. Notion moved to 96 machines, and the peak fell to about 20 percent.",
              "voice": "Later, some databases passed ninety percent of their C P U at peak. Notion moved to ninety-six machines, and the peak fell to about twenty percent.",
              "mark": ["gauge"], "line": [3, 4, 5], "set": {"a0": {"name": "480 shards"}, "gauge": {"value": 0.2, "name": "Peak CPU"}},
              "notes": [["top", "peak: 90% to 20%", "mint"]]},
             {"say": "The count of 480 did not change. A slow report of one shop slows only its own shard.",
              "voice": "The count of four hundred eighty did not change. A slow report of one shop slows only its own shard.",
              "mark": ["a0"], "set": {"a0": {"name": "480 shards"}, "gauge": {"value": 0.2, "name": "Peak CPU"}}},
         ]},
        {"part": 3, "title": "Ten cloakrooms keep one bad deploy small",
         "chips": ["A cell: the full app for some tenants", "10 cells: 90% unaffected", "A thin router, no shared state"],
         "show": BASE + ["cell0"], "set": dict(RANGE, gauge={"value": 0.31, "name": "Busiest cell"}, rail={"coats": COATS, "signs": ["6"], "name": "Cloakroom 6"},
                                               cell0={"coats": ["grey", "navy"], "signs": ["0"]}), "links": HIDE_A,
         "code": {"title": "AWS guidance, as the lesson tells it", "lines": cut("text",
             "isolated copies of the full workload,",
             "each with a subset of the requests",
             "and no shared state.",
             "A thin router maps each partition key",
             "give each cell a maximum size,",
             "grow by adding cells,",
             "and deploy to one cell at a time.")},
         "beats": [
             {"say": "Ben takes the idea past the database. He builds 10 cloakrooms, each with its own rail, clerk and door.",
              "voice": "Ben takes the idea past the database. He builds ten cloakrooms, each with its own rail, clerk and door.",
              "mark": ["cell0"], "notes": [["top", "10 cloakrooms", "sand"]]},
             {"say": "In the code, each cloakroom is a cell: a full copy of the app and its storage for some tenants.",
              "mark": ["rail"], "line": [0, 1, 2], "notes": [["top", "a cloakroom: a cell", "sand"]]},
             {"say": "A thin router maps each partition key to a cell. The cells share no state.",
              "mark": ["ben"], "line": [3], "move": [[V_B, "write", 0]]},
             {"say": "A bad deploy closes one cloakroom of 10, and 90 percent of the requests do not notice.",
              "voice": "A bad deploy closes one cloakroom of ten, and ninety percent of the requests do not notice.",
              "mark": ["cell0"], "notes": [["top", "10 cells: 90% unaffected", "mint"]]},
             {"say": "The A W S guidance adds three rules. Give each cell a maximum size, grow with more cells, and deploy to one cell at a time.",
              "mark": ["rail"], "line": [4, 5, 6]},
         ]},
        {"part": 3, "title": "By hash, the biggest shop shares cloakroom six",
         "chips": ["1,000 shops on a Zipf curve", "Cell 6: 3,573 a second", "A bad deploy there hits 17.9%"],
         "show": BASE + ["cell0"], "set": dict(RANGE, gauge={"value": 0.31, "name": "Busiest cell"}, rail={"coats": PARTY, "signs": ["6"], "name": "Cloakroom 6"},
                                               cell0={"coats": ["grey", "navy"], "signs": ["0"]}), "links": HIDE_A,
         "code": {"title": "Output of TenantCellsDemo", "lines": cut("box4 run_TenantCellsDemoKt",
             "T-0001 alone sends 2672 payments a second,",
             "  13.4% of all",
             "hash of tenant id",
             "  [1457, 1337, 1286, 1914, 2205,",
             "   980, 3573, 2739, 2921, 1588]",
             "T-0001 is in cell 6 with 97 other merchants",
             "  a bad deploy to cell 6 hits 17.9%")},
         "beats": [
             {"say": "But shops are not equal. The demo sizes 1,000 shops on a Zipf curve: shop number k sends one k-th of the biggest.",
              "voice": "But shops are not equal. The demo sizes one thousand shops on a Zipf curve: shop number K sends one K-th of the biggest.",
              "mark": ["gauge"], "notes": [["top", "1,000 shops, not equal", "plain"]]},
             {"say": "The biggest, `T-0001`, sends 2,672 payments a second. That is 13.4 percent of all.",
              "voice": "The biggest, T zero zero zero one, sends two thousand six hundred seventy-two payments a second. That is thirteen point four percent of all.",
              "mark": ["rail"], "line": [0, 1], "notes": [["top", "T-0001: 2,672 a second", "plain"]]},
             {"say": "Make a guess: with a hash of the shop id, how many shops share its cloakroom?",
              "mark": ["ben"]},
             {"say": "97 other shops share cloakroom 6, and that cell carries 3,573 payments a second.",
              "voice": "Ninety-seven other shops share cloakroom six, and that cell carries three thousand five hundred seventy-three payments a second.",
              "mark": ["rail"], "line": [2, 3, 4, 5], "set": {"gauge": {"value": 0.9}},
              "move": [[V_B, "write", 0], [V_B, "write", 300]], "notes": [["top", "cell 6: 3,573 a second", "danger"]]},
             {"say": "A bad deploy to cloakroom 6 hits 17.9 percent of the payments. The biggest shop needs a place by size.",
              "voice": "A bad deploy to cloakroom six hits seventeen point nine percent of the payments. The biggest shop needs a place by size.",
              "mark": ["rail"], "line": [6], "set": {"gauge": {"value": 0.9}}, "notes": [["top", "a bad deploy: 17.9%", "danger"]]},
         ]},
        {"part": 3, "title": "By size, the biggest shop gets a cloakroom alone",
         "chips": ["`TenantPlacement.bySize`", "Shared cells: 1,923 to 1,926", "A tenant too big for one shard"],
         "show": BASE + ["cell0"], "set": dict(RANGE, gauge={"value": 0.31, "name": "Busiest cell"}, rail={"coats": COATS, "signs": ["1"], "name": "Cloakrooms 1-9"},
                                               cell0={"coats": [["navy", "mark"]], "signs": ["0"], "name": "Cloakroom 0"}),
         "links": HIDE_A,
         "code": {"title": "Tenants.kt and TenantCellsDemo", "lines": cut("ten box4 run_TenantCellsDemoKt",
             "val (big, small) = biggestFirst",
             "  .partition { it.paymentsPerSecond >=",
             "big.forEachIndexed { i, t ->",
             "  placement[t.id] = i }",
             "T-0001 is in cell 0 with 0 other merchants",
             "  [2672, 1926, 1926, 1926, 1926,",
             "   1923, 1926, 1926, 1926, 1923]",
             "a bad deploy to cell 0 hits 13.4%")},
         "beats": [
             {"say": "So Ben places the shops by size. Each shop at or over 2,000 payments a second gets a cloakroom alone.",
              "voice": "So Ben places the shops by size. Each shop at or over two thousand payments a second gets a cloakroom alone.",
              "mark": ["cell0"], "line": [0, 1, 2, 3], "notes": [["top", "big shops: a cell alone", "mint"]]},
             {"say": "The other shops go biggest first, each to the shared cloakroom with the lowest load.",
              "mark": ["rail"], "move": [[V_B, "write", 0], [V_B, "write", 300]]},
             {"say": "`T-0001` is alone in cloakroom 0. The other 9 cloakrooms carry 1,923 to 1,926 payments a second each.",
              "voice": "T zero zero zero one is alone in cloakroom zero. The other nine cloakrooms carry one thousand nine hundred twenty-three to one thousand nine hundred twenty-six payments a second each.",
              "mark": ["cell0"], "line": [4, 5, 6], "set": {"gauge": {"value": 0.5}}, "notes": [["top", "1,923 to 1,926 a cell", "mint"]]},
             {"say": "A bad deploy to its cloakroom now hits 13.4 percent, the share of that shop alone.",
              "voice": "A bad deploy to its cloakroom now hits thirteen point four percent, the share of that shop alone.",
              "mark": ["cell0"], "line": [7], "set": {"gauge": {"value": 0.5}}},
             {"say": "One limit stays. A tenant too big for one shard must split inside itself, with a hash in its key.",
              "mark": ["cell0"], "set": {"gauge": {"value": 0.5}}, "notes": [["top", "too big: split inside", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "16 tests fail, then pass", "Three seeded demos"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box4 run_stubTest run_solutionTest run_TenantCellsDemoKt",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.shard.l01.*'",
             "16 tests completed, 16 failed",
             "sim/src/main/kotlin/sfz/shard/l01/Sharding.kt",
             "sim/src/main/kotlin/sfz/shard/l01/Tenants.kt",
             "./gradlew :sim:test --tests 'sfz.shard.l01.*'",
             "...gives more tenants a cell of their own() PASSED",
             "./gradlew :sim:demo",
             "  -Pmain=sfz.shard.l01.demo.TenantCellsDemoKt",
             "T-0001 is in cell 6 with 97 other merchants")}},
         "beats": [
             {"say": "Now do it on your own computer: from the `labs` folder, run the lab tests with Gradle. No Docker is needed.",
              "voice": "Now do it on your own computer: from the labs folder, run the lab tests with Gradle. No Docker is needed.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 16 tests failed at first, with a not implemented error.",
              "voice": "On the test Mac, all sixteen tests failed at first, with a not implemented error.",
              "line": [2]},
             {"say": "Write the binary search, the cut from a sample and the hash in `Sharding.kt`. Then write the placement by size in `Tenants.kt`.",
              "voice": "Write the binary search, the cut from a sample and the hash in sharding dot K T. Then write the placement by size in tenants dot K T.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all 16 tests passed.",
              "voice": "Run the tests again. With the reference answer, all sixteen tests passed.",
              "line": [5, 6]},
             {"say": "Last, run the three demos with the demo task of Gradle. The data is seeded, so you get the same counts.",
              "line": [7, 8, 9]},
         ]},
        {"part": 3, "title": "The next afternoon, the delivery spreads everywhere",
         "chips": ["Start from the queries", "The shop first, hashed", "A time-first key"],
         "show": BASE + ["cell0"], "set": dict(RANGE, cell0={"coats": [["navy", "mark"]], "signs": ["0"]}),
         "links": {},
         "code": {"title": "The worked example and your ids", "lines": cut("worked text",
             "key = (hash(merchant_id), created_at,",
             "       payment_id)",
             "Q2  1 shard, through the shard in the id",
             "Q3  1 partition, in time order",
             "",
             "A UUIDv7, a MongoDB ObjectId, a sequence",
             "and a created_at all put the time first.")},
         "beats": [
             {"say": "The next afternoon, the delivery spreads over each aisle and each cloakroom. No aisle is full, and the big shop has a room alone.",
              "mark": ["van"], "set": {"gauge": {"value": 0.31}},
              "move": [[V_A, "write", 0], [V_B, "write", 300], [V_A, "write", 700], [V_B, "write", 1000]],
              "notes": [["top", "each aisle takes a share", "mint"]]},
             {"say": "Start from the queries of the app and their rates, not from the table. Then hash the shop, and sort by time inside it.",
              "mark": ["card"], "add": ["card"], "line": [0, 1, 3]},
             {"say": "A lookup by payment id then needs the shard inside the id, or a small lookup table.",
              "mark": ["rail"], "line": [2]},
             {"say": "In your code, look at the first field of your busiest key. A U U I D version seven, a sequence and a created at field all put the time first.",
              "mark": ["a7"], "line": [5, 6], "notes": [["top", "which field comes first?", "sand"]]},
             {"say": "On range shards, such a key sends each new row to one shard. Test with new keys, at the rate of the busiest hour.",
              "mark": ["a7"], "notes": [["top", "test with live-shaped traffic", "mint"]]},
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
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "sharding"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note too long: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
            for i in bt.get("line", []):
                lines = (st.get("code") or (st.get("flat") or {}).get("code") or {}).get("lines", [])
                if i >= len(lines):
                    bad.append(f"step {s + 1} beat {b + 1}: line {i} is not in the panel")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/shard-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
