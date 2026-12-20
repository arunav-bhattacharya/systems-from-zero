#!/usr/bin/env python3
"""The story video of cache-01, "Why caches work: latency, locality and hit ratios": writes content/story/cache-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cache01_stage.py): the same coffee shop, the
same Anna and Ben, the same sticky note by the till, notebook, gauge and stopwatch, and it plays alone.

The plan:
- The place: the till of your coffee shop at the morning rush. The fraud check of each card payment needs the details of one shop, and the official details sit in the notebook in the back office (the table merchants).
- The people: Anna, the cashier at the till, and Ben, the owner, who keeps the notebook.
- The stake: each walk to the back office makes the next customer wait, and the back office gets one question for each tap.
- Steps 1 to 4 (part 1): the till and the walk; LatencyDemo, a chain of reads; the ladder (1.8 ns, 6.9 ns, 125.6 ns, 0.8 us, 22.6 us, and an SSD read of 91 us, about 750 RAM reads); a sequence diagram of one miss and one hit: the sticky note is a cache.
- Steps 5 to 7 (part 2): locality and skew; the Zipf model in ZipfGenerator and its test (two times, ten times, 13.36%); SkewDemo: at alpha 1 the top 1% get 68%, 217,407 shops touched and 69% once only; the Twitter traces.
- Steps 8 to 11 (part 2 of the text, part index 2): the hit ratio and the two formulas; 90%, 99%, 99.9% with Redis at 0.5 ms and a database at 10 ms; 98% hits is 2% misses (400 queries); TAO and Uber; many lookups in one payment (74%, and 18% in the box).
- Steps 12 to 15 (part index 3): the working set and LRU in LruCache.access; MissRatioDemo: ten times the notes halves the misses; the loop of 1,001 keys, a cliff; size the board from the curve (0.084 at 50,000, 0.082 at alpha 1.2).
- Steps 16 to 19 (part index 4): a note is a copy, the notebook is the record, and a TTL limits a stale note; FLUSHALL and keyspace_misses; how to do it on your computer; the return.
- The first fix that fails: more notes, and "98% hits" reads as nearly perfect. But the back office feels only the misses, and ten times the notes only halves the walks.
- The turn: count the misses a second, give notes to the few shops that get most of the taps, and size the board from the miss-ratio curve.
- The real thing: LatencyDemo, SkewDemo and MissRatioDemo with their output, ZipfGenerator, LruCache.access and MissRatioCurve of the lab, the jshell box and the redis-cli box, in code panels.
- The cost or the limit: a cache holds only part of the data; a key that comes once never hits; a loop one key longer than the cache misses each time; a copy can be lost or wrong, so never keep the only copy in a cache.
- The return: the next rush, Anna reads most shops from fresh notes. In your code, look for the misses a second of your cache, keyspace_misses in INFO stats, and the queries that one empty cache sends.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache01_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
LESSON = json.loads((ROOT / "content/lessons/cache-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return (c.get("src", "") + "\n" + (c.get("alt", {}) or {}).get("src", "") + "\n" + (c.get("run") or "") + "\n"
            + t.get("expect", ""))


SRC = {
    "lru": (LAB / "solution/java/sfz/cache/l01/LruCache.java").read_text(),
    "curve": (LAB / "solution/kotlin/sfz/cache/l01/MissRatioCurve.kt").read_text(),
    "zipf": (LAB / "solution/kotlin/sfz/cache/l01/ZipfGenerator.kt").read_text(),
    "ztest": (LAB / "test/kotlin/sfz/cache/l01/ZipfGeneratorTest.kt").read_text(),
    "ctest": (LAB / "test/kotlin/sfz/cache/l01/MissRatioCurveTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"], ensure_ascii=False).replace("`", ""),
    "worked": json.dumps(LESSON["worked"], ensure_ascii=False).replace("\\n", "\n").replace('\\"', '"'),
    "task": "cd labs",
}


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


AS, AB, AW, BB = "as", "ab", "aw", "bb"
ALL = ["anna", "till", "sticky", "book", "gauge", "watch", "ben"]
HIDE_B = {BB: "hide"}


def st(sticky="shop", bad=False, fresh=False, gauge=.5, watch=.1):
    return {"sticky": {"total": sticky, "bad": bad, "fresh": fresh}, "gauge": {"value": gauge}, "watch": {"value": watch}}


things = json.loads(json.dumps(STAGE["things"]))

SEQ_MISS = seq(["Anna", "Sticky note", "Notebook"], [
    {"from": "Anna", "to": "Sticky note", "label": "read shop 42"},
    {"from": "Sticky note", "to": "Anna", "label": "no copy: a miss", "kind": "reply"},
    {"from": "Anna", "to": "Notebook", "label": "read the record"},
    {"from": "Notebook", "to": "Anna", "label": "Corner Cafe,NL,5814", "kind": "reply"},
    {"from": "Anna", "to": "Sticky note", "label": "write a copy"},
    {"from": "Anna", "to": "Sticky note", "label": "read shop 42"},
    {"from": "Sticky note", "to": "Anna", "label": "a hit", "kind": "reply"},
], label="One miss and one hit: the first read walks to the notebook and leaves a copy, the next read finds the copy")

STORY = {
    "slug": "cache-01", "lesson": "cache-01", "section": 0,
    "title": "A note by the till: why caches work",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: the ladder, and a copy one rung up
        {"part": 0, "title": "Each tap needs one shop from the back office",
         "chips": ["The table `merchants`", "One shop for each card payment", "Each walk makes a customer wait"],
         "show": ALL, "set": st(sticky="", gauge=.8, watch=.3), "links": HIDE_B,
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Anna is at the till, and card payments come in fast.",
              "mark": ["anna"], "notes": [["top", "the morning rush", "sand"]]},
             {"say": "The fraud check of each payment needs the details of one shop. It needs the name, the country and the kind of trade.",
              "mark": ["till"], "notes": [["top", "each tap: one shop", "plain"]]},
             {"say": "The official details sit in the notebook in the back office. Ben, the owner, keeps it.",
              "mark": ["book"], "notes": [["left", "the notebook: the record", "sand"]]},
             {"say": "In the code, the notebook is the table `merchants`, in a database on another computer.",
              "voice": "In the code, the notebook is the table merchants, in a database on another computer.",
              "mark": ["book"]},
             {"say": "For each tap, Anna walks to the back office. Each walk makes the next customer wait.",
              "mark": ["gauge"], "move": [[AB, "req", 0], [AB, "back", 900, "back"]],
              "notes": [["right", "one walk for each tap", "danger"]]},
         ]},
        {"part": 0, "title": "A chain of reads measures each rung",
         "chips": ["`LatencyDemo`: a pointer chase", "Each read waits for the one before", "No prefetch can help"],
         "show": ALL, "set": st(sticky="", gauge=.8, watch=.3), "links": HIDE_B,
         "code": {"title": "LatencyDemo.kt", "lines": cut("box1",
             "private fun chase(bytes: Int, steps: Int)...",
             "  val next = IntArray(n) { it }",
             "  for (i in n - 1 downTo 1) {",
             "    val j = random.nextInt(i)",
             "    val t = next[i]; ...",
             "  val t0 = System.nanoTime()",
             "  repeat(steps) { p = next[p] }",
             "  val ns = System.nanoTime() - t0")},
         "beats": [
             {"say": "How long is the walk? Data sits on a ladder of stores, and each rung down is bigger, cheaper per byte and slower.",
              "mark": ["watch"], "notes": [["right", "a ladder of stores", "sand"]]},
             {"say": "`LatencyDemo` measures the rungs that a JVM can reach. It shuffles an array into one random chain.",
              "voice": "Latency demo measures the rungs that a J V M can reach. It shuffles an array into one random chain.",
              "mark": ["watch"], "line": [0, 1, 2, 3, 4]},
             {"say": "Then it follows the chain, so each read waits for the read before it. The stopwatch gives the time of one read.",
              "mark": ["watch"], "line": [5, 6, 7], "set": {"watch": {"value": .5}}, "move": [[AW, "req", 0]]},
             {"say": "Make a guess. With the same loop, how many times slower is a 256 MB array than a 16 KB array?",
              "voice": "Make a guess. With the same loop, how many times slower is a two hundred fifty-six megabyte array than a sixteen kilobyte one?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "One disk read costs about 750 RAM reads",
         "chips": ["L1, cache, RAM, page cache, TCP", "RAM: about 60 times the L1", "A disk read: 91 microseconds"],
         "show": ALL, "set": st(sticky="", gauge=.8, watch=.3), "links": HIDE_B,
         "code": {"title": "Output on the test Mac", "lines": cut("box1",
             "16 KB array (fits in the L1 cache): ...",
             "                    1.8 ns per load",
             "4 MB array (an L2 or L3 cache): ...",
             "                    6.9 ns per load",
             "256 MB array (main memory): ...",
             "                  125.6 ns per load",
             "...0.8 us per read",
             "...22.6 us per round trip")},
         "beats": [
             {"say": "On the test Mac, a 16 KB array, in the L1 cache of a core, took 1.8 nanoseconds for each read.",
              "voice": "On the test Mac, a sixteen kilobyte array, in the L one cache, took one point eight nanoseconds a read.",
              "mark": ["watch"], "line": [0, 1], "set": {"watch": {"value": .1}}},
             {"say": "A 4 MB array took 6.9 nanoseconds. A 256 MB array, in RAM only, took 125.6: about 60 times the first.",
              "voice": "A four megabyte array took six point nine nanoseconds. A two hundred fifty-six megabyte array, in RAM only, took one hundred twenty-five point six: about sixty times the first.",
              "mark": ["watch"], "line": [2, 3, 4, 5], "set": {"watch": {"value": .4}}, "notes": [["right", "RAM: about 60 times", "plain"]]},
             {"say": "A cached 4 KB file read took 0.8 microseconds. One byte to another program and back, over TCP, took 22.6.",
              "voice": "A cached four kilobyte file read took zero point eight microseconds. One byte to another program and back, over T C P, took twenty-two point six.",
              "mark": ["watch"], "line": [6, 7], "set": {"watch": {"value": .7}}},
             {"say": "A small C program read the disk with the file cache off: 91 microseconds for each read. That is about 750 RAM reads.",
              "voice": "A small C program read the disk with the file cache off: ninety-one microseconds for each read. That is about seven hundred fifty RAM reads.",
              "mark": ["watch"], "set": {"watch": {"value": .9}}, "move": [[AW, "req", 0]],
              "notes": [["right", "disk: about 750 RAM reads", "danger"]]},
             {"say": "The code is the same on each rung. Only the distance to the bytes changes, and that gap is why caches exist.",
              "mark": ["book"], "move": [[AB, "req", 0], [AB, "back", 900, "back"]]},
         ]},
        {"part": 0, "title": "A copy by the till: the first read walks",
         "chips": ["A cache: a small, fast copy", "A miss walks, then writes a note", "A cache holds only part of the data"],
         "flat": {"svg": SEQ_MISS},
         "beats": [
             {"say": "So Anna keeps copies close, here from top to bottom. She looks for shop 42 on a sticky note by the till.",
              "voice": "So Anna keeps copies close, here from top to bottom. She looks for shop forty-two on a sticky note by the till.",
              "n": 1, "hi": ["m0"]},
             {"say": "No note has it. That is a miss.",
              "n": 2, "hi": ["m1"]},
             {"say": "So she walks to the notebook and reads the record. On the way back, she writes a new note.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "The next tap for shop 42 finds the note at once. That is a hit.",
              "voice": "The next tap for shop forty-two finds the note at once. That is a hit.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "In the code, the note is a cache. A cache is a small, fast store with copies of some data from a big, slow store.",
              "n": 7, "hi": ["p:Sticky note"]},
             {"say": "Why not copy each shop? The fast rungs are small, the data changes, and so only some shops get a note.",
              "n": 7, "hi": ["p:Notebook"]},
         ]},
        # ================= part 2: skew
        {"part": 1, "title": "Equal shops make a poor deal",
         "chips": ["Locality and skew", "Equal shops: 10% of notes, 10% of taps", "A uniform load wastes the notes"],
         "show": ALL, "set": st(), "links": HIDE_B,
         "code": {"title": "ZipfGenerator.kt", "lines": cut("zipf",
             "class ZipfGenerator(val n: Int, ...",
             "  for (k in 1..n) total +=",
             "    1.0 / Math.pow(k.toDouble(), alpha)",
             "  for (k in 1..n) {",
             "    running += 1.0 / Math.pow(...",
             "    cdf[k - 1] = running",
             "  }")},
         "beats": [
             {"say": "Suppose each shop is equally popular. Then notes for 10% of the shops answer 10% of the taps, a poor deal.",
              "voice": "Suppose each shop is equally popular. Then notes for ten percent of the shops answer ten percent of the taps, a poor deal.",
              "mark": ["sticky"], "notes": [["top", "equal shops: a poor deal", "danger"]]},
             {"say": "Real taps are not like that. A supermarket chain pays thousands of times a minute, and a bicycle repair shop two times a day.",
              "mark": ["anna"], "move": [[AS, "back", 0, "back"], [AS, "back", 500, "back"], [AS, "back", 1000, "back"]]},
             {"say": "The first habit is locality. A declined card often comes again within seconds, and a CPU cache loads 64 bytes at a time.",
              "voice": "The first habit is locality. A declined card often comes again within seconds, and a C P U cache loads sixty-four bytes at a time.",
              "mark": ["sticky"], "notes": [["top", "locality: it comes back", "sand"]]},
             {"say": "The second habit is skew: a few keys get most of the requests. Here a key is the id of a shop.",
              "mark": ["sticky"], "notes": [["top", "skew: a few keys", "sand"]]},
             {"say": "The lab models skew with a Zipf distribution. Key k gets a share in proportion to one over k to the power alpha.",
              "mark": ["sticky"], "line": [0, 1, 2, 3, 4, 5, 6]},
         ]},
        {"part": 1, "title": "The top shop gets ten times the tenth",
         "chips": ["`probability(rank)`", "Alpha 1: key 1 gets 13.36% of 1,000", "Alpha 0: notes help little"],
         "show": ALL, "set": st(), "links": HIDE_B,
         "code": {"title": "ZipfGeneratorTest.kt", "lines": cut("ztest",
             "zipf.probability(1) / zipf.probability(2)",
             "  ).isCloseTo(2.0, within(1e-9))",
             "zipf.probability(1) / zipf.probability(10)",
             "  ).isCloseTo(10.0, within(1e-9))",
             "assertThat(zipf.probability(1))",
             "  .isCloseTo(0.13359, within(1e-5))")},
         "beats": [
             {"say": "Rank the shops by popularity, with 1 for the most popular. With alpha 0, each shop is equally popular.",
              "voice": "Rank the shops by popularity, with one for the most popular. With alpha zero, each shop is equally popular.",
              "mark": ["sticky"]},
             {"say": "A bigger alpha means more skew. With alpha 1, the top shop gets two times the traffic of the second.",
              "voice": "A bigger alpha means more skew. With alpha one, the top shop gets two times the traffic of the second.",
              "mark": ["sticky"], "line": [0, 1]},
             {"say": "And it gets ten times the traffic of the tenth.",
              "mark": ["sticky"], "line": [2, 3], "notes": [["top", "ten times the tenth", "plain"]]},
             {"say": "A lab test expects 13.36% for key 1 of 1,000, at alpha 1.",
              "voice": "A lab test expects thirteen point three six percent for key one of a thousand, at alpha one.",
              "mark": ["sticky"], "line": [4, 5], "notes": [["left", "key 1: 13.36%", "mint"]]},
         ]},
        {"part": 1, "title": "At alpha one, the top 1% get 68%",
         "chips": ["`SkewDemo` over a million shops", "Twitter: most alpha from 1 to 2.5", "69% of shops came once only"],
         "show": ALL, "set": st(), "links": HIDE_B,
         "code": {"title": "Output of SkewDemo", "lines": cut("box2",
             "alpha  top 0.1%  top 1%  top 10%",
             "  0.6      6.0%   15.6%    39.6%",
             "  0.8     20.7%   36.2%    60.9%",
             "  1.0     52.0%   68.0%    84.0%",
             "  1.2     82.2%   91.0%    96.5%",
             "distinct keys in 1M requests  seen once",
             "      217,407        69%")},
         "beats": [
             {"say": "`SkewDemo` works out the shares for a million shops. Make a guess: at alpha 1, what share do the top 1% get?",
              "voice": "Skew demo works out the shares for a million shops. Make a guess: at alpha one, what share do the top one percent get?",
              "mark": ["anna"], "line": [0]},
             {"say": "The top 1% get 68% of the taps. At alpha 1.2, they get 91%.",
              "voice": "The top one percent get sixty-eight percent of the taps. At alpha one point two, they get ninety-one percent.",
              "mark": ["sticky"], "line": [3, 4], "notes": [["left", "alpha 1: top 1%, 68%", "mint"]]},
             {"say": "Real caches look like this. Engineers at Twitter traced 153 cache clusters for a week, about 700 billion requests.",
              "voice": "Real caches look like this. Engineers at Twitter traced one hundred fifty-three cache clusters for a week, about seven hundred billion requests.",
              "mark": ["sticky"]},
             {"say": "Most alpha values fell between 1 and 2.5. The median was near 1.4 for workloads that mostly read.",
              "voice": "Most alpha values fell between one and two point five. The median was near one point four for workloads that mostly read.",
              "mark": ["sticky"], "notes": [["top", "real alpha: 1 to 2.5", "plain"]]},
             {"say": "A million taps touched 217,407 shops, and 69% of them came once only. A note cannot help them.",
              "voice": "A million taps touched two hundred seventeen thousand four hundred seven shops, and sixty-nine percent came once only. A note cannot help them.",
              "mark": ["book"], "line": [5, 6], "move": [[AB, "req", 0], [AB, "back", 900, "back"]],
              "notes": [["right", "69% came once only", "danger"]]},
         ]},
        # ================= part 3: count the misses
        {"part": 2, "title": "The back office feels only the misses",
         "chips": ["The hit ratio h", "Queries = (1 - h) x lookups", "The misses set the load"],
         "show": ALL, "set": st(gauge=.5), "links": HIDE_B,
         "code": {"title": "The two formulas", "lines": cut("text",
             "the mean time of a lookup =",
             "  h × (time of a hit)",
             "  + (1 − h) × (time of a miss)",
             "queries that reach the database each second",
             "  = (1 − h) × the lookups each second")},
         "beats": [
             {"say": "The share of taps that the notes answer is the hit ratio, h: the hits divided by all requests.",
              "voice": "The share of taps that the notes answer is the hit ratio, H: the hits divided by all requests.",
              "mark": ["sticky"], "notes": [["top", "hit ratio: hits over all", "sand"]]},
             {"say": "The mean time of a lookup mixes the fast hits and the slow misses.",
              "mark": ["watch"], "line": [0, 1, 2]},
             {"say": "But the back office feels only the misses: one minus h, times the lookups each second.",
              "voice": "But the back office feels only the misses: one minus H, times the lookups each second.",
              "mark": ["gauge"], "line": [3, 4], "move": [[AB, "req", 0]]},
             {"say": "In the code, the notes are Redis. Redis keeps data in memory and hands it out over the network.",
              "mark": ["sticky"], "notes": [["left", "the notes: Redis", "sand"]]},
             {"say": "Take round numbers for an example: Redis answers in 0.5 ms, and a busy database in 10 ms.",
              "voice": "Take round numbers for an example: Redis answers in half a millisecond, and a busy database in ten milliseconds.",
              "mark": ["watch"], "notes": [["right", "0.5 ms against 10 ms", "plain"]]},
         ]},
        {"part": 2, "title": "90% to 99% hits: a tenth of the walks",
         "chips": ["100,000 lookups a second", "90%: 10,000 queries; 99%: 1,000", "98% hits still sends 400"],
         "callout": ["insight", "Rule", "Report misses a second next to the hit ratio."],
         "show": ALL, "set": st(gauge=.5), "links": HIDE_B,
         "code": {"title": "Hit ratio, mean time, queries", "lines": cut("text",
             "| 90% | 0.9 × 0.5 + 0.1 × 10 = 1.45 ms...",
             "| 99% | 0.595 ms | 1,000 |",
             "| 99.9% | 0.5095 ms | 100 |")},
         "beats": [
             {"say": "At the busiest hour, the service makes 100,000 lookups a second. With 90% hits, 10,000 queries still reach the database.",
              "voice": "At the busiest hour, the service makes one hundred thousand lookups a second. With ninety percent hits, ten thousand queries still reach the database.",
              "mark": ["gauge"], "line": [0], "set": {"gauge": {"value": .9}}, "move": [[AB, "req", 0], [AB, "req", 400]],
              "notes": [["right", "90%: 10,000 a second", "danger"]]},
             {"say": "More notes give 99% hits: nine points more, and a tenth of the queries. The mean lookup gets more than two times faster.",
              "voice": "More notes give ninety-nine percent hits: nine points more, and a tenth of the queries. The mean gets more than two times faster.",
              "mark": ["gauge"], "line": [1], "set": {"gauge": {"value": .3}}, "notes": [["right", "99%: 1,000 a second", "mint"]]},
             {"say": "At 99.9%, the mean hardly moves, because it is close to the time of Redis. But the database load falls ten times again.",
              "voice": "At ninety-nine point nine percent, the mean hardly moves, because it is close to the time of Redis. But the database load falls ten times again.",
              "mark": ["gauge"], "line": [2], "set": {"gauge": {"value": .1}}, "notes": [["right", "99.9%: 100 a second", "mint"]]},
             {"say": "Now the usual mistake. A team reads 98% hits as nearly perfect.",
              "voice": "Now the usual mistake. A team reads ninety-eight percent hits as nearly perfect.",
              "mark": ["anna"]},
             {"say": "But 98% hits is 2% misses. At 20,000 lookups a second, that is 400 database queries a second.",
              "voice": "But ninety-eight percent hits is two percent misses. At twenty thousand lookups a second, that is four hundred database queries a second.",
              "mark": ["gauge"], "set": {"gauge": {"value": .6}}, "notes": [["top", "2% misses: 400 a second", "danger"]]},
         ]},
        {"part": 2, "title": "Big systems build for the misses",
         "chips": ["TAO, CacheFront", "Uber: about 3,000 cores, not 60,000", "One empty cache: the full load"],
         "show": ALL, "set": st(gauge=.2), "links": HIDE_B,
         "beats": [
             {"say": "Big systems build for the misses. Meta says that its cache TAO serves more than one quadrillion queries a day.",
              "voice": "Big systems build for the misses. Meta says that its cache, tao, serves more than one quadrillion queries a day.",
              "mark": ["sticky"], "notes": [["top", "TAO: a quadrillion a day", "plain"]]},
             {"say": "Uber wrote about one workload of 6 million requests a second. Without its cache, it needed about 60,000 CPU cores.",
              "voice": "Uber wrote about one workload of six million requests a second. Without its cache, it needed about sixty thousand C P U cores.",
              "mark": ["gauge"], "set": {"gauge": {"value": .95}}, "notes": [["right", "no cache: 60,000 cores", "danger"]]},
             {"say": "With about 99.9% hits, it needed about 3,000 Redis cores.",
              "voice": "With about ninety-nine point nine percent hits, it needed about three thousand Redis cores.",
              "mark": ["sticky"], "set": {"gauge": {"value": .2}}, "notes": [["left", "with the cache: 3,000", "mint"]]},
             {"say": "These numbers come from the blogs of the two companies, not from a run.",
              "mark": ["anna"]},
         ]},
        {"part": 2, "title": "Many lookups in one payment meet a miss",
         "chips": ["`1 - Math.pow(0.99, 20)`", "30 lookups at 99%: about 74% all hit", "One payment in four waits"],
         "show": ALL, "set": st(gauge=.3), "links": HIDE_B,
         "code": {"title": "jshell", "lines": cut("box3",
             "jshell> 0.95 * 0.3 + 0.05 * 120",
             "jshell> 0.99 * 0.3 + 0.01 * 120",
             "jshell> 1 - Math.pow(0.99, 20)",
             "...1 − 0.99^20 is about 18%")},
         "beats": [
             {"say": "One payment makes 30 lookups of different shops, each with 99% hits. All 30 hit with a chance of about 74%.",
              "voice": "One payment makes thirty lookups of different shops, each with ninety-nine percent hits. All thirty hit with a chance of about seventy-four percent.",
              "mark": ["till"], "notes": [["top", "30 lookups: 74% all hit", "plain"]]},
             {"say": "So about one payment in four waits for at least one slow read. That is the tail.",
              "mark": ["watch"], "set": {"watch": {"value": .9}}, "move": [[AB, "req", 0]],
              "notes": [["right", "one in four waits", "danger"]]},
             {"say": "Now the bank of each card. Redis answers in 0.3 ms, and a miss asks the bank in 120 ms.",
              "voice": "Now the bank of each card. Redis answers in zero point three milliseconds, and a miss asks the bank in one hundred twenty milliseconds.",
              "mark": ["watch"], "line": [0, 1]},
             {"say": "At 95% hits the mean is 6.3 ms, and at 99% it is 1.5 ms. Four points cut the mean about four times.",
              "voice": "At ninety-five percent hits the mean is six point three milliseconds, and at ninety-nine percent it is one point five. Four points cut the mean about four times.",
              "mark": ["watch"], "line": [0, 1], "set": {"watch": {"value": .2}}},
             {"say": "With 20 lookups at 99%, about 18% of payments wait the full 120 ms. So how many notes are enough?",
              "voice": "With twenty lookups at ninety-nine percent, about eighteen percent of payments wait the full one hundred twenty milliseconds. So how many notes are enough?",
              "mark": ["sticky"], "line": [2, 3], "notes": [["right", "18% wait 120 ms", "danger"]]},
         ]},
        # ================= part 4: the miss-ratio curve
        {"part": 3, "title": "A full board throws out the oldest note",
         "chips": ["LRU: least recently used", "`LruCache.access`", "The working set has no clean edge"],
         "show": ALL, "set": st(gauge=.3), "links": HIDE_B,
         "code": {"title": "LruCache.java", "lines": cut("lru",
             "if (entries.get(key) != null) {",
             "  hits++;",
             "  return true;",
             "}",
             "misses++;",
             "if (entries.size() >= capacity) {",
             "  K oldest = entries.keySet().iterator()...",
             "entries.put(key, Boolean.TRUE);")},
         "beats": [
             {"say": "The working set is each shop that the till touches in a window of time. Skewed taps give it no clean edge.",
              "mark": ["sticky"], "notes": [["top", "the working set", "sand"]]},
             {"say": "So the board fills up, and Anna needs a rule: the note with the longest wait goes. In the code, that rule is LRU.",
              "voice": "So the board fills up, and Anna needs a rule: the note with the longest wait goes. In the code, that rule is L R U.",
              "mark": ["sticky"], "notes": [["top", "LRU: the oldest goes", "sand"]]},
             {"say": "In the lab, a get on the map is the hit test. It also moves the key to the newest end.",
              "mark": ["sticky"], "line": [0, 1, 2, 3]},
             {"say": "On a miss, a full cache removes the first key, the oldest. Then it puts the new key at the newest end.",
              "mark": ["sticky"], "line": [4, 5, 6, 7], "move": [[AB, "req", 0], [AB, "back", 900, "back"]]},
             {"say": "LRU bets that a shop used recently comes back soon. How many notes does Anna need?",
              "voice": "L R U bets that a shop used recently comes back soon. How many notes does Anna need?",
              "mark": ["anna"]},
         ]},
        {"part": 3, "title": "Ten times the notes only halves the misses",
         "chips": ["`MissRatioDemo`: 100,000 keys", "Alpha 1: 49.3% at 1,000, 26.1% at 10,000", "More memory, small gains"],
         "show": ALL, "set": st(gauge=.5), "links": HIDE_B,
         "code": {"title": "MissRatioDemo: miss ratio by size", "lines": cut("text curve",
             "| α | 100 keys | 1,000 keys | 10,000...",
             "| 0.8 | 93.2% | 79.5% | 53.1% | 19.6% |",
             "| 1.0 | 70.9% | 49.3% | 26.1% | 8.4% |",
             "| 1.2 | 39.3% | 20.4% | 8.2% | 3.6% |",
             "fun missRatio(trace: IntArray, size: Int...",
             "  for (i in 0 until warmup) ...",
             "  cache.resetStats()",
             "  return cache.missRatio()")},
         "beats": [
             {"say": "Replay one stream of taps through boards of several sizes, and plot the miss ratio against the size. That plot is the miss-ratio curve.",
              "mark": ["sticky"], "line": [4, 7], "notes": [["top", "the miss-ratio curve", "sand"]]},
             {"say": "`MissRatioDemo` replays a million Zipf requests over 100,000 keys. The first 200,000 fill the cache and do not count.",
              "voice": "Miss ratio demo replays a million Zipf requests over one hundred thousand keys. The first two hundred thousand fill the cache and do not count.",
              "mark": ["sticky"], "line": [5, 6]},
             {"say": "Make a guess: at alpha 1, how many taps miss with 1,000 notes, one percent of the shops?",
              "voice": "Make a guess: at alpha one, how many taps miss with one thousand notes, one percent of the shops?",
              "mark": ["anna"], "line": [0]},
             {"say": "49.3% miss: about half. Ten times the notes, 10,000, still miss 26.1%.",
              "voice": "Forty-nine point three percent miss: about half. Ten times the notes, ten thousand, still miss twenty-six point one percent.",
              "mark": ["gauge"], "line": [2], "set": {"gauge": {"value": .5}}, "move": [[AB, "req", 0], [AB, "req", 500]],
              "notes": [["left", "1,000 notes: 49.3%", "danger"], ["right", "10,000 notes: 26.1%", "plain"]]},
             {"say": "At alpha 1.2, 10,000 notes do what 50,000 do at alpha 1. So the skew decides the cost of each point.",
              "voice": "At alpha one point two, ten thousand notes do what fifty thousand do at alpha one. So the skew decides the cost of each point.",
              "mark": ["sticky"], "line": [2, 3]},
         ]},
        {"part": 3, "title": "A loop one shop too long misses each time",
         "chips": ["A loop of 1,001 keys", "1,000 slots: 100% misses; 1,001: 0%", "A cliff in the curve"],
         "show": ALL, "set": st(gauge=.3), "links": HIDE_B,
         "code": {"title": "MissRatioCurveTest.kt", "lines": cut("ctest",
             "MissRatioCurve.missRatio(loop, 100,",
             "  warmup = 101)).isEqualTo(1.0)",
             "MissRatioCurve.missRatio(loop, 101,",
             "  warmup = 101)).isEqualTo(0.0)")},
         "beats": [
             {"say": "Curves can also have cliffs. A nightly job reads 1,001 shops in a loop through a board of 1,000 notes.",
              "voice": "Curves can also have cliffs. A nightly job reads one thousand one shops in a loop through a board of one thousand notes.",
              "mark": ["book"], "move": [[AB, "req", 0], [AB, "req", 300], [AB, "req", 600]]},
             {"say": "Each tap misses, because LRU threw out that shop just before, to make room.",
              "voice": "Each tap misses, because L R U threw out that shop just before, to make room.",
              "mark": ["gauge"], "set": {"gauge": {"value": .95}}, "line": [0, 1], "notes": [["right", "each tap misses", "danger"]]},
             {"say": "One more slot, and no request misses. The lab test checks the same cliff with 100 and 101 slots.",
              "voice": "One more slot, and no request misses. The lab test checks the same cliff with one hundred and one hundred one slots.",
              "mark": ["sticky"], "set": {"gauge": {"value": .1}}, "line": [2, 3], "notes": [["right", "one more slot: 0%", "mint"]]},
             {"say": "A bigger LRU board always holds each key that a smaller one holds. So its miss ratio is never higher.",
              "voice": "A bigger L R U board always holds each key that a smaller one holds. So its miss ratio is never higher.",
              "mark": ["sticky"]},
         ]},
        {"part": 3, "title": "Size the board from the curve",
         "chips": ["`smallestSizeFor(curve, 0.10)`", "At most 10% misses: 50,000 keys", "The skew moves the answer five times"],
         "show": ALL, "set": st(gauge=.3), "links": HIDE_B,
         "code": {"title": "The worked example", "lines": cut("worked curve",
             "fun smallestSizeFor(curve: List<CurvePoint>,",
             "  curve.sortedBy { it.size }",
             "    .firstOrNull { it.missRatio <= target }",
             "0.493, 0.334, 0.261, 0.187 and 0.084",
             "then 50000")},
         "beats": [
             {"say": "The fraud check makes 20,000 shop lookups a second, and the database is comfortable at 2,000. So the cache can miss at most 10%.",
              "voice": "The fraud check makes twenty thousand shop lookups a second, and the database is comfortable at two thousand. So the cache can miss at most ten percent.",
              "mark": ["gauge"], "notes": [["right", "at most 10% misses", "plain"]]},
             {"say": "Model the taps as Zipf over 100,000 shops at alpha 1, and measure the curve with the lab code.",
              "voice": "Model the taps as Zipf over one hundred thousand shops at alpha one. Then measure the curve with the lab code.",
              "mark": ["sticky"], "line": [0, 1, 2]},
             {"say": "The curve fell from 0.493 to 0.084. The first size under 10% was 50,000 keys, half of all shops.",
              "voice": "The curve fell from zero point four nine three to zero point zero eight four. The first size under ten percent was fifty thousand keys, half of all shops.",
              "mark": ["sticky"], "line": [3, 4], "notes": [["top", "50,000 keys", "mint"]]},
             {"say": "At alpha 1.2, the miss ratio at 10,000 keys was 0.082. The skew moved the answer five times.",
              "voice": "At alpha one point two, the miss ratio at ten thousand keys was zero point zero eight two. The skew moved the answer five times.",
              "mark": ["sticky"], "notes": [["top", "alpha 1.2: 10,000 keys", "plain"]]},
             {"say": "But a note is only a copy. What if it goes wrong?",
              "mark": ["sticky"]},
         ]},
        # ================= part 5: a copy can be lost or wrong
        {"part": 4, "title": "Ben changes the notebook, and the note goes stale",
         "chips": ["The system of record", "A TTL limits the time a copy is wrong", "Nobody tells the note"],
         "show": ALL, "set": st(gauge=.3),
         "beats": [
             {"say": "A cache is a copy, and each payment meets several. It meets the CPU caches, a map in the service, Redis, the database pages and the page cache.",
              "voice": "A cache is a copy, and each payment meets several. It meets the C P U caches, a map in the service, Redis, the database pages and the page cache.",
              "mark": ["sticky"], "notes": [["top", "copies on each layer", "plain"]]},
             {"say": "The notebook is the system of record: the store with the official version of each fact. A note is derived data.",
              "mark": ["book"], "notes": [["left", "the notebook: the record", "sand"]]},
             {"say": "Ben changes the country of a shop in the notebook. Nobody tells the note.",
              "mark": ["ben"], "move": [[BB, "write", 0]]},
             {"say": "Now the note is wrong. A time to live, a TTL, limits how long a copy stays wrong.",
              "voice": "Now the note is wrong. A time to live, a T T L, limits how long a copy stays wrong.",
              "mark": ["sticky"], "set": {"sticky": {"bad": True}}, "notes": [["left", "a stale note", "danger"]]},
             {"say": "Invalidation drops the copy when the record changes, and that makes the time shorter.",
              "mark": ["sticky"], "set": {"sticky": {"total": "", "bad": False}}, "notes": [["left", "invalidation drops it", "mint"]]},
         ]},
        {"part": 4, "title": "An empty Redis sends each read to the notebook",
         "chips": ["`INFO stats`: keyspace hits and misses", "After `FLUSHALL`, misses go up", "Never keep the only copy in a cache"],
         "show": ALL, "set": st(gauge=.3), "links": HIDE_B,
         "code": {"title": "redis-cli, on the test Mac", "lines": cut("box5",
             "redis-cli SET shop:42 \"Corner Cafe,NL,5814\"",
             "redis-cli GET shop:42",
             "redis-cli GET shop:7",
             "keyspace_hits:2",
             "keyspace_misses:1",
             "redis-cli FLUSHALL",
             "keyspace_misses:2")},
         "beats": [
             {"say": "Redis counts its hits and misses for you. Set shop 42, read it two times, and read shop 7 one time.",
              "voice": "Redis counts its hits and misses for you. Set shop forty-two, read it two times, and read shop seven one time.",
              "mark": ["sticky"], "line": [0, 1, 2]},
             {"say": "On the test Mac, Redis 8.10.3 counted 2 hits and 1 miss.",
              "voice": "On the test Mac, Redis eight point ten point three counted two hits and one miss.",
              "mark": ["sticky"], "line": [3, 4], "notes": [["left", "2 hits, 1 miss", "plain"]]},
             {"say": "Make a guess: what does the same read of shop 42 give after `FLUSHALL`, which empties Redis?",
              "voice": "Make a guess: what does the same read of shop forty-two give after flush all, which empties Redis?",
              "mark": ["anna"], "line": [5], "set": {"sticky": {"total": ""}}},
             {"say": "It misses, and the misses go to 2. Each read now walks to the notebook, and the database takes the full load.",
              "voice": "It misses, and the misses go to two. Each read now walks to the notebook, and the database takes the full load.",
              "mark": ["gauge"], "line": [6], "set": {"sticky": {"total": ""}, "gauge": {"value": .95}},
              "move": [[AB, "req", 0], [AB, "req", 300], [AB, "req", 600]], "notes": [["right", "an empty cache: full load", "danger"]]},
             {"say": "You can lose a cache and lose no data. So never keep the only copy in a cache: a payment that went through belongs in the notebook.",
              "mark": ["book"], "set": {"sticky": {"total": ""}, "gauge": {"value": .95}}, "notes": [["top", "never the only copy", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["JDK, Gradle, Docker for Redis", "16 tests fail, then pass", "Docker must run for the Redis box"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box4 box5",
             "cd labs",
             "./gradlew :redis:demo -Pmain=sfz.cache.l01.demo.LatencyDemo",
             "./gradlew :redis:demo -Pmain=sfz.cache.l01.demo.SkewDemo",
             "...-Pmain=sfz.cache.l01.demo.MissRatioDemo",
             "./gradlew :redis:test --tests 'sfz.cache.l01.*'",
             "On the test Mac, all 16 failed.",
             "redis/src/main/kotlin/sfz/cache/l01/ZipfGenerator.kt",
             "redis/src/main/java/sfz/cache/l01/LruCache.java",
             "redis/src/main/kotlin/sfz/cache/l01/MissRatioCurve.kt",
             "All 16 tests in sfz.cache.l01 pass.",
             "docker compose -f env/redis.yml up -d --wait",
             "docker compose -f env/redis.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the three demos with the demo task of Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the three demos with the demo task of Gradle.",
              "line": [0, 1, 2, 3]},
             {"say": "Then run the lab tests. They need no Docker, and on the test Mac all 16 failed at first.",
              "voice": "Then run the lab tests. They need no Docker, and on the test Mac all sixteen failed at first.",
              "line": [4, 5]},
             {"say": "Write the Zipf generator, then `access` in `LruCache.java`. Then write the curve in `MissRatioCurve.kt`.",
              "voice": "Write the Zipf generator, then access in L R U cache dot java. Then write the curve in miss ratio curve dot K T.",
              "line": [6, 7, 8]},
             {"say": "Run the tests again until all 16 pass. One test compares your curve with Che's approximation, within 2 points.",
              "voice": "Run the tests again until all sixteen pass. One test compares your curve with Che's approximation, within two points.",
              "line": [9]},
             {"say": "For the counters, start Redis with Docker, run the box, and delete the container and its data at the end.",
              "line": [10, 11]},
         ]},
        {"part": 4, "title": "Next rush, Anna counts the walks",
         "chips": ["`keyspace_misses` in `INFO stats`", "Misses a second, next to the hit ratio", "One empty cache: can the database take it?"],
         "show": ALL, "set": st(sticky="shop", fresh=True, gauge=.3),
         "code": {"title": "redis-cli, on your servers", "lines": cut("box5",
             "redis-cli INFO stats | grep keyspace")},
         "beats": [
             {"say": "The next rush, Anna reads most shops from fresh notes. The few busy shops have notes, and the tail still walks.",
              "mark": ["sticky"], "move": [[AS, "back", 0, "back"], [AS, "back", 500, "back"], [AB, "req", 1000]],
              "notes": [["top", "fresh notes, fewer walks", "mint"]]},
             {"say": "She counts the walks a second, not only the hits. At 99.5% hits and 20,000 lookups, the back office gets 100 a second.",
              "voice": "She counts the walks a second, not only the hits. At ninety-nine point five percent hits and twenty thousand lookups, the back office gets one hundred a second.",
              "mark": ["gauge"], "notes": [["right", "99.5%: 100 a second", "mint"]]},
             {"say": "In your code, find the cache of one service, and read its misses a second.",
              "mark": ["sticky"], "notes": [["top", "your misses a second?", "sand"]]},
             {"say": "In Redis, read keyspace misses in info stats two times, a minute apart.",
              "mark": ["sticky"], "line": [0]},
             {"say": "Then work out the database queries that one empty cache sends. Can the database take them?",
              "mark": ["book"], "move": [[AB, "req", 0], [AB, "req", 300]]},
         ]},
    ],
}

OK_ING = {"working", "morning", "nothing", "thing", "string", "strings", "setting", "something", "during"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, stp in enumerate(STORY["steps"]):
        if len(stp["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(stp['title'].split())} words")
        for b, bt in enumerate(stp["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b[\w-]+ing\b", t):
                if w.lower() not in OK_ING:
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
    out = ROOT / "content/story/cache-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
