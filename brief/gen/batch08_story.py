#!/usr/bin/env python3
"""The story video of batch-08, "The optimizer, AQE, skew and caching": writes content/story/batch-08.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch08_stage.py): the same coffee counter,
the same people and the same objects, and it plays alone.

The plan:
- The place: your coffee counter at the morning rush, with four baristas. Each slip on the rail goes to a barista by the name of its customer.
- The people: Omar, the manager, reads each order before work starts and plans it again (Catalyst and AQE in the driver). Mia and Ben are two of the four baristas (join tasks).
- The stake: one barista works and three wait. An office orders 40 coffees under one name, and the busiest join task fetches 346,023 rows against a median of 43,593.
- Steps 1 to 4 (part 1): the fraud order as written (the SQL); Omar moves each filter to its own table (PushDownPredicates, ConstantFolding, InferFiltersFromConstraints); 100 rules tried, 6 changed the plan; ColumnPruning and the physical plan (BroadcastHashJoin, PushedFilters); the two limits: no rule sees inside a lambda, and each choice rests on a size guess.
- Steps 5 to 8 (part 2): the guess of 3.9 MiB for 747 rows, the sort-merge join with AQE off (325 to 406 ms); AQE cuts the plan at each Exchange, reads the real sizes and plans again (5 jobs, a broadcast, 200 to 300 ms); a sequence diagram of the order; the cost: the switch comes after both map stages (8,656,999 against 8,657,004 bytes), so a broadcast() hint still wins.
- Steps 9 to 12 (part 3): the office order lands on Mia (merchant 7, 30% of 1,000,000 payments, 16 partitions, 7.9 times the median); more baristas fail and AQE with its default thresholds changes nothing (5 times the median and 256 MB); the skew join of AQE cuts the order into the bags it came in (19 tasks, busiest 86,635); salting from the data with 8 names (busiest 125,793), never from a random number.
- Steps 13 to 15 (part 4): the sticky note for the totals per card (361 to 367 ms with no cache, 87 to 117 ms from it, InMemoryTableScan); the price list (the cheap scan, the fill of 254 to 399 ms, the memory that joins need); NightlyReports: cache after the filter, unpersist in finally.
- Step 16: how to do it on your computer: the tests and SkewDemo, with the real output.
- The first fix that fails: more baristas (more shuffle partitions). One name still goes to one barista, and the busiest task stays as slow.
- The turn: split the hot key: Omar cuts the office order into the bags it came in (the skew join of AQE), or the office writes 8 names from its own data (salting).
- The real thing: the plans of OptimizerDemo, the output of AqeDemo, SkewDemo and CacheDemo, SkewedJoin and NightlyReports of the lab, in code panels.
- The cost or the limit: AQE plans again only after the map stages, and splits a partition only at the blocks of the map tasks; a cache costs a full computation and memory that the next join needs.
- The return: the next morning the office order is split and the queue moves. In your code, look for the hot key with groupBy(key).count(), for SortMergeJoin(skew=true) in the plan, and for an unpersist() after each cache().
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch08_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = ROOT / "brief/gen/runs/batch-08"
LESSON = json.loads((ROOT / "content/lessons/batch-08.json").read_text())

SRC = {
    "opt": (RUN / "OptimizerDemo.1.txt").read_text(),
    "aqe": "".join((RUN / f"AqeDemo.{i}.txt").read_text() for i in (1, 2, 3)),
    "skew": (RUN / "SkewDemo.1.txt").read_text(),
    "cache": (RUN / "CacheDemo.1.txt").read_text(),
    "conf": (RUN / "conf.txt").read_text(),
    "stub": (RUN / "stubtest.txt").read_text(),
    "aqekt": (LAB / "demo/kotlin/sfz/batch/l08/demo/AqeDemo.kt").read_text(),
    "skewkt": (LAB / "demo/kotlin/sfz/batch/l08/demo/SkewDemo.kt").read_text(),
    "cachekt": (LAB / "demo/kotlin/sfz/batch/l08/demo/CacheDemo.kt").read_text(),
    "sj": (LAB / "solution/kotlin/sfz/batch/l08/SkewedJoin.kt").read_text(),
    "nr": (LAB / "solution/kotlin/sfz/batch/l08/NightlyReports.kt").read_text(),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])
             + "\n" + "\n".join(s.get("try", {}).get("code", {}).get("run", "") for s in LESSON["sections"])).replace("`", ""),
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


RM, RB, MN, BN = "rm", "rb", "mn", "bn"
RAW = {"title": "Fraud", "rows": ["join all", "then filter", ""]}
PLAN = {"title": "Fraud", "rows": ["filter NL", "mcc 5001", "then join"]}
FLAG = {"title": "Flagged", "rows": ["guess 3.9 MiB", "real: 747", ""]}
OFFICE = [{"n": "40", "kind": "late"}]          # one slip for the whole office order (two digits need the room of two slips)
BAGS = [{"n": str(i), "kind": "late"} for i in (1, 2, 3, 4)] + ["a", "b"]   # the office order in its four bags
SALT = [{"n": str(i), "kind": "late"} for i in range(6)]             # salts 0 to 5 of the eight on the rail
ALL = ["omar", "card", "watch", "rail", "mia", "ben", "b3", "b4", "note"]
HIDE_N = {MN: "hide", BN: "hide"}
CALM = {"mia": {"bad": False, "sign": "coffee"}, "ben": {"sleep": False}, "b3": {"sleep": False}, "b4": {"sleep": False}}
WAIT = {"mia": {"bad": True, "sign": "40 cups"}, "ben": {"sleep": True}, "b3": {"sleep": True}, "b4": {"sleep": True}}

things = json.loads(json.dumps(STAGE["things"]))
# the deeper steps show all four baristas of the counter: two more, with no name, as a mirror pair at the sides
things["b3"] = {"kind": "ServiceDesk", "at": [-14, -8], "phone": None, "name": "Barista 3",
                "opts": {"sign": "coffee", "skin": "medium", "hair": "#3b2a20", "shirt": "green"}}
things["b4"] = {"kind": "ServiceDesk", "at": [8, 14], "phone": None, "name": "Barista 4",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#c9a46b", "shirt": "green"}}

SEQ_AQE = seq(["Omar: AQE", "Payments", "Flagged", "Join stage"], [
    {"from": "Omar: AQE", "to": "Payments", "label": "run map stage 0"},
    {"from": "Payments", "to": "Omar: AQE", "label": "shuffle files, sizes", "kind": "reply"},
    {"from": "Omar: AQE", "to": "Flagged", "label": "run map stage 1"},
    {"from": "Flagged", "to": "Omar: AQE", "label": "747 rows: small", "kind": "reply"},
    {"from": "Omar: AQE", "to": "Omar: AQE", "label": "plan again"},
    {"from": "Omar: AQE", "to": "Join stage", "label": "broadcast stage 2"},
    {"from": "Join stage", "to": "Payments", "label": "AQEShuffleRead local"},
], label="AQE: the map stages run first, then the driver plans the join again with the real sizes")

STORY = {
    "slug": "batch-08", "lesson": "batch-08", "section": 0,
    "title": "One office order, one busy barista: the optimizer, AQE, skew and cache",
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
        # ================= part 1: Catalyst rewrites the query by rules
        {"part": 0, "title": "One barista works, and three wait",
         "chips": ["A Spark job with a join", "Four baristas, one busy", "No error, only a slow job"],
         "show": ALL, "set": dict({"card": RAW}, **CALM), "links": HIDE_N,
         "beats": [
             {"say": "It is the morning rush at your coffee counter. Four baristas take order slips from one rail.",
              "mark": ["rail"], "notes": [["top", "four baristas, one rail", "sand"]]},
             {"say": "Omar, the manager, reads each order before work starts. Mia and Ben are two of the baristas.",
              "mark": ["omar"], "notes": [["top", "Omar reads each order", "sand"]]},
             {"say": "Today Mia works without a stop, and the other three wait. The queue does not move, and nobody gets an error.",
              "mark": ["mia"], "set": WAIT, "notes": [["top", "one works, three wait", "danger"]]},
             {"say": "In the code, the counter is a Spark job. Omar is the driver, and each barista is a task.",
              "mark": ["omar"], "notes": [["top", "Omar: the driver", "sand"]]},
             {"say": "Make a guess: is Mia slow, or does she get more work? First, look at how Omar reads an order.",
              "mark": ["card"]},
         ]},
        {"part": 0, "title": "Read as written, the order joins everything first",
         "chips": ["A SQL join with a `WHERE`", "Join all rows, then filter", "All six columns move"],
         "show": ALL, "set": {"card": RAW}, "links": HIDE_N,
         "code": {"title": "the fraud query", "lines": cut("text",
             "SELECT m.merchant_name, p.amount_cents",
             "FROM payments p JOIN merchants m",
             "  ON p.merchant_id = m.merchant_id",
             "WHERE p.card_country = 'NL'",
             "  AND m.mcc = 5001",
             "  AND p.amount_cents > 100 * 1000")},
         "beats": [
             {"say": "The fraud team sends an order: card payments from the Netherlands over 1,000 euros. The merchants must have code 5001.",
              "voice": "The fraud team sends an order: card payments from the Netherlands over one thousand euros. The merchants must have code five thousand one.",
              "mark": ["card"], "line": [3, 4, 5], "notes": [["top", "the fraud order", "sand"]]},
             {"say": "Read as written, it joins each payment to its merchant, with all six columns. Then it filters.",
              "mark": ["card"], "line": [1, 2], "notes": [["top", "join all, then filter", "danger"]]},
             {"say": "In the code, Omar is Catalyst, the optimizer of Spark. It holds the query as a tree of operators.",
              "mark": ["omar"], "line": [0, 1], "notes": [["top", "Omar: Catalyst", "sand"]]},
             {"say": "A rule is a small function. It finds one pattern in the tree and returns a new tree.",
              "mark": ["omar"]},
             {"say": "Catalyst runs groups of rules again and again, until a pass changes nothing.",
              "mark": ["card"]},
         ]},
        {"part": 0, "title": "Rules move each filter to its own table",
         "chips": ["`PushDownPredicates`, `ConstantFolding`", "100 rules tried, 6 changed the plan",
                   "No rule sees inside a lambda"],
         "show": ALL, "set": {"card": PLAN}, "links": HIDE_N,
         "code": {"title": "Output of OptimizerDemo", "lines": cut("opt",
             "+- Join Inner, (merchant_id = merchant_id)",
             "...(card_country = NL) AND",
             "...(amount_cents > 100000)))",
             "...AND isnotnull(merchant_id))",
             "...((id % 20) + 5000) as int) = 5001)",
             "optimizer rules tried: 100,...",
             "...rules that changed the plan: 6",
             "  PushDownPredicates")},
         "beats": [
             {"say": "Omar splits the filter at each AND. He moves each part to the table of its column.",
              "voice": "Omar splits the filter at each and operator. He moves each part to the table of its column.",
              "mark": ["card"], "line": [1, 2, 7], "notes": [["top", "PushDownPredicates", "plain"]]},
             {"say": "The country and the amount go to the payments. The test of code 5001 goes to the merchants.",
              "voice": "The country and the amount go to the payments. The test of code five thousand one goes to the merchants.",
              "mark": ["card"], "line": [4], "notes": [["top", "mcc 5001: merchants side", "mint"]]},
             {"say": "Constant folding turns 100 times 1,000 into 100,000, one time and not for each row.",
              "voice": "Constant folding turns one hundred times one thousand into one hundred thousand, one time and not for each row.",
              "mark": ["card"], "line": [2]},
             {"say": "Another rule adds a test for a null merchant id. A payment with no merchant can never match.",
              "mark": ["card"], "line": [3]},
             {"say": "On the test Mac, Spark tried 100 rules, and 6 changed the plan.",
              "voice": "On the test Mac, Spark tried one hundred rules, and six changed the plan.",
              "mark": ["omar"], "line": [5, 6], "notes": [["top", "100 tried, 6 changed", "plain"]]},
         ]},
        {"part": 0, "title": "The plan reads three columns, but guesses sizes",
         "chips": ["`ColumnPruning`, `BroadcastHashJoin`", "A scan of three columns", "Size guesses, blind to lambdas"],
         "show": ALL, "set": {"card": PLAN}, "links": HIDE_N,
         "code": {"title": "Output of OptimizerDemo", "lines": cut("opt",
             "  CollapseProject",
             "  ColumnPruning",
             "  ConstantFolding",
             "  InferFiltersFromConstraints",
             "  PushDownPredicates",
             "BroadcastHashJoin [merchant_id], ...",
             "PushedFilters: [IsNotNull(card_country),...",
             "...ReadSchema: struct<merchant_id:int,...")},
         "beats": [
             {"say": "Column pruning keeps only the columns that the steps above use. The scan reads three columns.",
              "mark": ["card"], "line": [0, 1, 7], "notes": [["top", "ColumnPruning: 3 columns", "plain"]]},
             {"say": "The filters go down into the Parquet files as pushed filters. Fewer rows leave the disk.",
              "voice": "The filters go down into the Parquet files as pushed filters. Fewer rows leave the disk.",
              "mark": ["card"], "line": [6]},
             {"say": "The merchants side is small, so the physical plan copies it to each task: a broadcast hash join.",
              "mark": ["mia", "ben"], "line": [5], "move": [[RM, "req", 0], [RB, "req", 300]],
              "notes": [["top", "BroadcastHashJoin", "mint"]]},
             {"say": "Catalyst has two limits. It cannot see inside your own lambda or user function, so it moves no filter through one.",
              "mark": ["omar"], "notes": [["top", "no look inside lambdas", "danger"]]},
             {"say": "And each choice of the plan rests on a guess about sizes. What if a guess is wrong?",
              "mark": ["omar"], "notes": [["top", "choices rest on guesses", "danger"]]},
         ]},
        # ================= part 2: AQE plans again at each shuffle
        {"part": 1, "title": "A wrong size guess picks a slow join",
         "chips": ["`autoBroadcastJoinThreshold` 1 MB", "Guess 3.9 MiB, real 747 rows", "Sort-merge join: both sides move"],
         "show": ALL, "set": {"card": FLAG}, "links": HIDE_N,
         "code": {"title": "AqeDemo.kt and its output", "lines": cut("aqe aqekt",
             "...autoBroadcastJoinThreshold\", \"1MB\")",
             "planner's size estimate for the flagged...",
             "...side: sizeInBytes=3.9 MiB",
             "rows it really has: 747",
             "AQE off: 1 job(s), tasks per stage ...",
             "...shuffle write 8,657,004 bytes, 325 ms",
             "  *(5) SortMergeJoin [card_id], ...",
             "Exchange hashpartitioning(card_id, 4), ...")},
         "beats": [
             {"say": "A second order joins 1,000,000 payments with the flagged payments, on the card id. A flagged payment is over 2,499 euros.",
              "voice": "A second order joins one million payments with the flagged payments, on the card id. A flagged payment is over two thousand four hundred ninety-nine euros.",
              "mark": ["card"], "notes": [["top", "1,000,000 payments, on card_id", "sand"]]},
             {"say": "Catalyst plans before it reads a row. It guessed the flagged list at 3.9 MiB, but it holds only 747 rows.",
              "voice": "Catalyst plans before it reads a row. It guessed the flagged list at three point nine mebibytes, but it holds only seven hundred forty-seven rows.",
              "mark": ["card"], "line": [1, 2, 3], "notes": [["top", "3.9 MiB guess, 747 rows", "danger"]]},
             {"say": "The demo lowers the broadcast limit to 1 MB, to match its small tables. So the guess is too big to copy.",
              "voice": "The demo lowers the broadcast limit to one megabyte, to match its small tables. So the guess is too big to copy.",
              "mark": ["omar"], "line": [0]},
             {"say": "Omar plans a sort-merge join. Both sides move through a shuffle, and both sides get sorted.",
              "mark": ["mia", "ben"], "line": [6, 7], "move": [[RM, "req", 0], [RB, "req", 200], [RM, "req", 700], [RB, "req", 900]]},
             {"say": "With adaptive query execution off, that run took 325 to 406 ms.",
              "voice": "With adaptive query execution off, that run took three hundred twenty-five to four hundred six milliseconds.",
              "mark": ["watch"], "line": [4, 5], "set": {"watch": {"value": .8}},
              "notes": [["top", "AQE off: 325–406 ms", "plain"]]},
         ]},
        {"part": 1, "title": "AQE reads real sizes and plans again",
         "chips": ["`spark.sql.adaptive.enabled`, on since 3.2.0", "5 jobs; a broadcast in the final plan",
                   "Only at a shuffle"],
         "show": ALL, "set": {"card": FLAG, "watch": {"value": .8}}, "links": HIDE_N,
         "code": {"title": "Output of AqeDemo, AQE on", "lines": cut("aqe",
             "AQE on: 5 job(s), tasks per stage ...",
             "...shuffle write 8,656,999 bytes, 200 ms",
             "initial plan: SortMergeJoin [card_id], ...",
             "ShuffleQueryStage 0",
             "BroadcastQueryStage 2",
             "*(3) BroadcastHashJoin [card_id], ...",
             "AQEShuffleRead local",
             "AQEShuffleRead coalesced")},
         "beats": [
             {"say": "Now Omar changes his method. He waits at each shuffle and looks at the real sizes before he plans the rest.",
              "mark": ["omar"], "notes": [["top", "plan again at each shuffle", "mint"]]},
             {"say": "In the code, that is adaptive query execution, or AQE. The Spark docs say it is on by default since version three point two.",
              "voice": "In the code, that is adaptive query execution, or A Q E. The Spark docs say it is on by default since version three point two.",
              "mark": ["omar"], "notes": [["top", "AQE: on since 3.2.0", "sand"]]},
             {"say": "AQE cuts the plan at each Exchange, and runs each query stage as a job of its own. Here it ran five jobs.",
              "voice": "A Q E cuts the plan at each exchange, and runs each query stage as a job of its own. Here it ran five jobs.",
              "mark": ["card"], "line": [0, 3, 4]},
             {"say": "It can merge small partitions, switch to a broadcast, or split a skewed partition.",
              "mark": ["card"], "line": [7]},
             {"say": "Here the initial plan was a sort-merge join, and the final plan a broadcast hash join. The run took 200 to 300 ms.",
              "voice": "Here the initial plan was a sort-merge join, and the final plan a broadcast hash join. The run took two hundred to three hundred milliseconds.",
              "mark": ["watch"], "line": [1, 2, 5], "set": {"watch": {"value": .5}},
              "notes": [["top", "AQE on: 200–300 ms", "mint"]]},
         ]},
        {"part": 1, "title": "The map stages run before AQE decides",
         "chips": ["Query stages in turn", "Sizes come from the shuffle files", "The switch comes late"],
         "flat": {"svg": SEQ_AQE},
         "beats": [
             {"say": "Look at the order. First, Omar runs the map stage of the payments, and gets back the size of each shuffle file.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then he runs the map stage of the flagged side. It comes back small: 747 rows.",
              "voice": "Then he runs the map stage of the flagged side. It comes back small: seven hundred forty-seven rows.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Only now does Omar plan again. He turns the flagged side into a broadcast stage.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "The join reads the payment shuffle files in place, a local read, and sorts nothing.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 1, "title": "AQE saves the sort, not the shuffle",
         "chips": ["`broadcast()` hint", "Shuffle write about the same", "Late switch, not free"],
         "show": ALL, "set": {"card": FLAG, "watch": {"value": .5}}, "links": HIDE_N,
         "code": {"title": "Output of AqeDemo", "lines": cut("aqe",
             "AQE off: 1 job(s), tasks per stage ...",
             "...shuffle write 8,657,004 bytes, 325 ms",
             "AQE on: 5 job(s), tasks per stage ...",
             "...shuffle write 8,656,999 bytes, 200 ms",
             "AQEShuffleRead local")},
         "beats": [
             {"say": "Make a guess: did the shuffle write go down with AQE on?",
              "voice": "Make a guess: did the shuffle write go down with A Q E on?",
              "mark": ["watch"]},
             {"say": "No. With AQE off, the map stages wrote 8,657,004 bytes.",
              "voice": "No. With A Q E off, the map stages wrote eight million six hundred fifty-seven thousand four bytes.",
              "mark": ["card"], "line": [1]},
             {"say": "With AQE on, they wrote 8,656,999 bytes, about the same.",
              "voice": "With A Q E on, they wrote eight million six hundred fifty-six thousand nine hundred ninety-nine bytes, about the same.",
              "mark": ["card"], "line": [3], "notes": [["top", "shuffle write: about the same", "danger"]]},
             {"say": "Both map stages ran before AQE compared the sides. The docs call this less efficient than a broadcast from the start.",
              "voice": "Both map stages ran before A Q E compared the sides. The docs call this less efficient than a broadcast from the start.",
              "mark": ["omar"], "line": [4]},
             {"say": "So if you know a side is small, the broadcast hint still wins. Then, one morning, an office orders 40 coffees under one name.",
              "voice": "So if you know a side is small, the broadcast hint still wins. Then, one morning, an office orders forty coffees under one name.",
              "mark": ["rail"], "set": {"rail": {"orders": OFFICE}}, "notes": [["top", "40 coffees, one name", "danger"]]},
         ]},
        # ================= part 3: skew, one hot key
        {"part": 2, "title": "One name sends 40 coffees to Mia",
         "chips": ["A sort-merge join on `merchant_id`", "Busiest 346,023 rows, median 43,593", "The stage waits for one task"],
         "show": ALL, "set": dict({"card": PLAN, "rail": {"orders": OFFICE}}, **WAIT), "links": HIDE_N,
         "code": {"title": "SkewDemo.kt and its output", "lines": cut("skewkt skew",
             "...\"skewed\", hotMerchant = 7)",
             "...shuffle.partitions\", \"16\")",
             "...payments.join(merchants, \"merchant_id\")",
             "...median 43,593, max 346,023 (7.9x)")},
         "beats": [
             {"say": "Each slip goes to a barista by the name of its customer. So one customer always goes to one barista.",
              "mark": ["rail"], "set": CALM, "move": [[RM, "req", 0], [RB, "req", 300]]},
             {"say": "The office order has one name, so Mia makes all 40 coffees. Ben and the other two wait.",
              "voice": "The office order has one name, so Mia makes all forty coffees. Ben and the other two wait.",
              "mark": ["mia"], "set": WAIT, "move": [[RM, "req", 0], [RM, "req", 400], [RM, "req", 800]],
              "notes": [["left", "Mia: 40 cups", "danger"], ["right", "Ben waits", "plain"]]},
             {"say": "In the code, the name is the join key, and hash partitioning sends each key to one partition.",
              "mark": ["rail"], "line": [2], "notes": [["top", "the name: the join key", "sand"]]},
             {"say": "In the demo, merchant 7 has 30 percent of 1,000,000 payments, in a join of 16 partitions.",
              "voice": "In the demo, merchant seven has thirty percent of one million payments, in a join of sixteen partitions.",
              "mark": ["mia"], "line": [0, 1]},
             {"say": "The median task fetched 43,593 rows, and the busiest fetched 346,023. That is skew, and merchant 7 is a hot key.",
              "voice": "The median task fetched forty-three thousand five hundred ninety-three rows, and the busiest fetched three hundred forty-six thousand twenty-three. That is skew, and merchant seven is a hot key.",
              "mark": ["mia"], "line": [3], "notes": [["left", "busiest: 346,023", "danger"], ["right", "median: 43,593", "plain"]]},
         ]},
        {"part": 2, "title": "More baristas leave the office order on Mia",
         "chips": ["More shuffle partitions", "One key, one partition", "AQE defaults change nothing"],
         "show": ALL, "set": dict({"card": PLAN, "rail": {"orders": OFFICE}}, **WAIT), "links": HIDE_N,
         "code": {"title": "SkewedJoin.kt and SkewDemo", "lines": cut("sj skew",
             "...5 times the median partition AND",
             "...(256 MB by default).",
             "AQE on, default thresholds ...",
             "...median 43,593, max 346,023 (7.9x)")},
         "beats": [
             {"say": "Omar tries a first fix: more baristas. In the code, that means more shuffle partitions.",
              "mark": ["omar"], "notes": [["top", "first fix: more partitions", "plain"]]},
             {"say": "It fails. One name still goes to one barista, in a counter of 16 or of 2,000.",
              "voice": "It fails. One name still goes to one barista, in a counter of sixteen or of two thousand.",
              "mark": ["mia"], "notes": [["top", "one key, one partition", "danger"]]},
             {"say": "A group by mostly survives skew, because each map task adds up its rows first. A join cannot add up early.",
              "mark": ["ben"]},
             {"say": "For AQE, a skewed partition is more than 5 times the median. It is also bigger than 256 MB.",
              "voice": "For A Q E, a skewed partition is more than five times the median. It is also bigger than two hundred fifty-six megabytes.",
              "mark": ["omar"], "line": [0, 1]},
             {"say": "With those defaults, nothing changed: the busiest task still fetched 346,023 rows. The hot partition is only a few megabytes.",
              "voice": "With those defaults, nothing changed: the busiest task still fetched three hundred forty-six thousand twenty-three rows. The hot partition is only a few megabytes.",
              "mark": ["mia"], "line": [2, 3], "notes": [["top", "AQE defaults: no change", "danger"]]},
         ]},
        {"part": 2, "title": "Omar cuts the office order into its bags",
         "chips": ["`SortMergeJoin(skew=true)`", "19 tasks, busiest 86,635 rows", "At most one piece per map task"],
         "show": ALL, "set": dict({"card": PLAN, "rail": {"orders": OFFICE}}, **WAIT), "links": HIDE_N,
         "code": {"title": "SkewedJoin.kt and SkewDemo", "lines": cut("sj skew",
             "fun aqeSkewSettings(): Map<String, String>",
             "\"spark.sql.adaptive.enabled\" to \"true\",",
             "...PartitionThresholdInBytes\" to \"100KB\",",
             "...advisoryPartitionSizeInBytes\" to \"64KB\",",
             "AQE on, thresholds scaled down ...",
             "SortMergeJoin(skew=true)  19 join tasks, ...",
             "...median 43,619, max  86,635 (2.0x)")},
         "beats": [
             {"say": "The office order came in four bags. Omar cuts it at the bags, and gives each bag to a barista.",
              "mark": ["omar"], "set": dict({"rail": {"orders": BAGS}}, **CALM),
              "move": [[RM, "req", 0], [RB, "req", 300]], "notes": [["top", "one order, four bags", "mint"]]},
             {"say": "Each barista gets a copy of the office name card, so each bag finds its match.",
              "mark": ["mia", "ben"], "set": dict({"rail": {"orders": BAGS}}, **CALM)},
             {"say": "In the code, that is the skew join of AQE. In the lab, you scale the threshold down to one hundred kilobytes.",
              "voice": "In the code, that is the skew join of A Q E. In the lab, you scale the threshold down to one hundred kilobytes.",
              "mark": ["omar"], "line": [0, 1, 2, 3], "notes": [["top", "AQE skew join", "sand"]]},
             {"say": "With the thresholds scaled down, the plan said skew equals true. Sixteen tasks became nineteen, and the busiest fetched 86,635 rows.",
              "voice": "With the thresholds scaled down, the plan said skew equals true. Sixteen tasks became nineteen, and the busiest fetched eighty-six thousand six hundred thirty-five rows.",
              "mark": ["mia"], "line": [4, 5, 6], "notes": [["top", "19 tasks, busiest 86,635", "mint"]]},
             {"say": "The limit: AQE cuts only between the blocks of the map tasks. With four map tasks, the hot partition gets four pieces at most.",
              "voice": "The limit: A Q E cuts only between the blocks of the map tasks. With four map tasks, the hot partition gets four pieces at most.",
              "mark": ["rail"], "notes": [["top", "4 map tasks: 4 pieces", "plain"]]},
         ]},
        {"part": 2, "title": "The office writes eight names from its data",
         "chips": ["`pmod(payment_id, 8)`, merchants times 8", "Busiest 125,793 rows", "A random salt breaks a retry"],
         "show": ALL, "set": dict({"card": PLAN, "rail": {"orders": SALT}}, **CALM), "links": HIDE_N,
         "code": {"title": "SkewedJoin.kt and SkewDemo", "lines": cut("sj skew",
             "payments.withColumn(\"salt\",...",
             "  pmod(col(\"payment_id\"), lit(buckets...",
             "merchants.withColumn(\"salt\",...",
             "  explode(sequence(lit(0L),...",
             "saltedPayments.join(saltedMerchants,",
             "  arrayOf(\"merchant_id\", \"salt\"))",
             "salted, 8 buckets, AQE off ...",
             "...median 45,760, max 125,793 (2.7x)")},
         "beats": [
             {"say": "A second fix: the office writes eight names on its slips, one for each number from zero to seven.",
              "mark": ["rail"], "move": [[RM, "req", 0], [RB, "req", 300]], "notes": [["top", "8 names on 8 slips", "mint"]]},
             {"say": "In the code, that is salting. Each payment gets a salt from zero to seven: P mod of the payment id.",
              "mark": ["rail"], "line": [0, 1], "notes": [["top", "salt: payment_id mod 8", "sand"]]},
             {"say": "Each merchant row is copied eight times, one for each salt. The join uses the merchant and the salt.",
              "mark": ["mia", "ben"], "line": [2, 3, 4, 5]},
             {"say": "With AQE off, the busiest task fetched 125,793 rows. Eight salts in sixteen partitions share some partitions, so it is not one eighth.",
              "voice": "With A Q E off, the busiest task fetched one hundred twenty-five thousand seven hundred ninety-three rows. Eight salts in sixteen partitions share some partitions, so it is not one eighth.",
              "mark": ["mia"], "line": [6, 7], "notes": [["top", "salted: busiest 125,793", "mint"]]},
             {"say": "Take the salt from the data, never from a random number. A retried task must send each row where the first attempt did.",
              "mark": ["ben"], "notes": [["top", "no random salt", "danger"]]},
         ]},
        # ================= part 4: cache() and its price
        {"part": 3, "title": "A sticky note saves the costly totals",
         "chips": ["`cache()`, then two reports", "361 to 367 ms, then 87 to 117 ms", "The fill costs a full run"],
         "show": ALL, "set": dict({"card": PLAN, "rail": {"orders": BAGS}, "note": {"total": ""}}, **CALM),
         "code": {"title": "CacheDemo.kt and its output", "lines": cut("cache cachekt",
             "val cached = shared().cache()",
             "val fill = ms { cached.count() }",
             "expensive: totals per card, a groupBy ...",
             "  two reports without cache:    361 ms",
             "  filling the cache:            310 ms ...",
             "  two reports from the cache:    87 ms ...",
             "...plan reads: InMemoryTableScan")},
         "beats": [
             {"say": "Two reports ask for the total of each card. Each report runs its plan from the files again.",
              "mark": ["mia"], "links": HIDE_N, "move": [[RM, "req", 0], [RM, "req", 900]]},
             {"say": "With no note, the two reports took 361 to 367 ms. Each one shuffled 1,000,000 cards.",
              "voice": "With no note, the two reports took three hundred sixty-one to three hundred sixty-seven milliseconds. Each one shuffled one million cards.",
              "mark": ["watch"], "links": HIDE_N, "line": [2, 3], "set": {"watch": {"value": .7}}},
             {"say": "So Mia writes the totals on a sticky note. In the code, the note is a cache: cache marks the data frame and runs nothing.",
              "voice": "So Mia writes the totals on a sticky note. In the code, the note is a cache: cache marks the data frame and runs nothing.",
              "mark": ["note"], "line": [0], "set": {"note": {"total": "sum"}}, "links": {MN: "solid", BN: "solid"},
              "move": [[MN, "write", 0]], "notes": [["top", "the sticky note: a cache", "sand"]]},
             {"say": "The first action fills the cache, in column batches of ten thousand rows. A part that does not fit in memory goes to disk.",
              "mark": ["note"], "line": [1, 4], "set": {"note": {"total": "sum"}}},
             {"say": "Then the plan reads an in-memory table scan. The two reports took 87 to 117 ms.",
              "voice": "Then the plan reads an in-memory table scan. The two reports took eighty-seven to one hundred seventeen milliseconds.",
              "mark": ["note"], "line": [5, 6], "set": {"note": {"total": "sum"}, "watch": {"value": .2}},
              "move": [[BN, "back", 0, "back"]], "notes": [["top", "from the cache: 87–117 ms", "mint"]]},
         ]},
        {"part": 3, "title": "A cheap result does not pay for its note",
         "chips": ["A filtered Parquet scan", "Fill 254 to 399 ms", "Cache memory makes joins spill"],
         "show": ALL, "set": dict({"card": PLAN, "rail": {"orders": BAGS}, "note": {"total": "sum"}, "watch": {"value": .2}}, **CALM),
         "code": {"title": "Output of CacheDemo", "lines": cut("cache conf",
             "cheap: captured payments, a filtered ...",
             "  two reports without cache:    160 ms",
             "  filling the cache:            336 ms ...",
             "...(4,342,856 bytes in memory, ...",
             "  two reports from the cache:   109 ms ...",
             "storageLevel after cache() = ...",
             "...StorageLevel(disk, memory, deserialized,")},
         "beats": [
             {"say": "Make a guess: does a cache help a cheap result, such as a filtered Parquet scan?",
              "voice": "Make a guess: does a cache help a cheap result, such as a filtered Parquet scan?",
              "mark": ["note"], "line": [0]},
             {"say": "Only a little: with no cache, the reports took 160 to 180 ms. From the cache, they took 109 to 122 ms.",
              "voice": "Only a little: with no cache, the reports took one hundred sixty to one hundred eighty milliseconds. From the cache, they took one hundred nine to one hundred twenty-two milliseconds.",
              "mark": ["watch"], "line": [1, 4]},
             {"say": "But a fill took 254 to 399 ms. It is a full computation, plus the work to put each row into column batches.",
              "voice": "But a fill took two hundred fifty-four to three hundred ninety-nine milliseconds. It is a full computation, plus the work to put each row into column batches.",
              "mark": ["note"], "line": [2, 3], "notes": [["top", "fill: 254 to 399 ms", "danger"]]},
             {"say": "Here the picture breaks. A paper note costs nothing, but a cache takes memory from the sort buffers and hash tables of joins.",
              "mark": ["note"], "line": [5, 6], "notes": [["top", "a big cache: joins spill", "danger"]]},
             {"say": "And the cache lives until you call unpersist, or until the program ends.",
              "mark": ["note"]},
         ]},
        {"part": 3, "title": "Cache after the filter, then unpersist",
         "chips": ["`cache()` in `try`, `unpersist()` in `finally`", "Two actions, one read of the files",
                   "A cache that nobody frees"],
         "show": ALL, "set": dict({"card": PLAN, "rail": {"orders": BAGS}, "note": {"total": "sum"}}, **CALM),
         "code": {"title": "NightlyReports.kt", "lines": cut("nr",
             "fun run(payments: Dataset<Row>): ...",
             "  val captured = captured(payments).cache()",
             "  try {",
             "    val byMerchant = captured.groupBy(...",
             "    val byCountry = captured.groupBy(...",
             "  } finally {",
             "    captured.unpersist()")},
         "beats": [
             {"say": "Cache a result that two actions read, that costs much to build, and that fits in memory.",
              "mark": ["note"], "notes": [["top", "two readers, costly, fits", "mint"]]},
             {"say": "In the lab, the nightly job caches the captured payments after the filter. Memory holds only what the reports need.",
              "mark": ["mia"], "line": [0, 1], "move": [[MN, "write", 0]]},
             {"say": "The first report fills the note. The second report reads it.",
              "mark": ["ben"], "line": [3, 4], "move": [[BN, "back", 0, "back"]]},
             {"say": "Then the job calls unpersist in a finally block. The note comes off the board, and the memory is free for the next job.",
              "mark": ["note"], "line": [5, 6], "set": {"note": {"total": ""}}, "notes": [["top", "unpersist() in finally", "mint"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["`./gradlew :bigdata:test`", "9 of 11 tests fail at the start", "AQE defaults change nothing"],
         "flat": {"code": {"title": "Terminal, in the labs folder", "lines": cut("text stub skew",
             "./gradlew :bigdata:test --tests 'sfz.batch.l08.*'",
             "11 tests completed, 9 failed",
             "All 11 tests in OptimizerTest, SkewTest and CacheTest pass.",
             "./gradlew :bigdata:demo -Pmain=sfz.batch.l08.demo.SkewDemoKt",
             "...median 43,593, max 346,023 (7.9x)",
             "...median 43,593, max 346,023 (7.9x)",
             "...median 43,619, max  86,635 (2.0x)",
             "...median 45,760, max 125,793 (2.7x)")}},
         "beats": [
             {"say": "From the labs folder, run the tests of this lesson with Gradle. On the test Mac, nine of the eleven tests failed.",
              "line": [0, 1]},
             {"say": "Write three things: the plan reader, the salted join with its skew settings, and the nightly reports with one cache.",
              "line": [2]},
             {"say": "With the reference answer, all eleven tests passed. Then run the skew demo with the demo task of Gradle.",
              "line": [2, 3]},
             {"say": "It prints four runs. With AQE off and with its defaults, the busiest task fetched 346,023 rows.",
              "voice": "It prints four runs. With A Q E off and with its defaults, the busiest task fetched three hundred forty-six thousand twenty-three rows.",
              "line": [4, 5]},
             {"say": "The skew join of AQE brings it down to 86,635 rows. Salting brings it down to 125,793.",
              "voice": "The skew join of A Q E brings it down to eighty-six thousand six hundred thirty-five rows. Salting brings it down to one hundred twenty-five thousand seven hundred ninety-three.",
              "line": [6, 7]},
         ]},
        {"part": 3, "title": "Back at the counter, the queue moves",
         "chips": ["`groupBy(key).count()`", "Find the hot key first", "A stale cache fills memory"],
         "show": ALL, "set": dict({"card": PLAN, "rail": {"orders": BAGS}, "note": {"total": ""}, "watch": {"value": .3}}, **CALM),
         "code": {"title": "look for these in your plans", "lines": cut("text opt skew cache nr",
             "AdaptiveSparkPlan isFinalPlan=false",
             "SortMergeJoin(skew=true)",
             "plan reads: InMemoryTableScan",
             "captured.unpersist()")},
         "beats": [
             {"say": "The next morning, the office order comes in bags, and each barista takes one. The queue moves.",
              "mark": ["rail"], "move": [[RM, "req", 0], [RB, "req", 300]], "notes": [["top", "the queue moves", "mint"]]},
             {"say": "The usual mistake is more shuffle partitions for a slow join. The hot key still lands in one partition.",
              "mark": ["mia"], "notes": [["top", "more partitions: no fix", "danger"]]},
             {"say": "In your code, find the key first: a group by on the key, then a count, sorted by the count.",
              "mark": ["omar"], "notes": [["top", "groupBy(key).count()", "mint"]]},
             {"say": "Then broadcast a small side, let AQE split the partition, or salt the key from the data. Read the plan for skew equals true.",
              "voice": "Then broadcast a small side, let A Q E split the partition, or salt the key from the data. Read the plan for skew equals true.",
              "mark": ["card"], "line": [0, 1]},
             {"say": "And for each cache in your code, look for the unpersist that frees it.",
              "mark": ["note"], "line": [2, 3]},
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
            if re.search(r"\bAQE\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: AQE in the voice")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "everything", "folding", "pruning", "partitioning", "salting"}:  # technical nouns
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
    out = ROOT / "content/story/batch-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
