"""Lesson batch-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch08.py

The running example: 1,000,000 made-up payments and 500 merchants (labs/bigdata/src/demo/kotlin/sfz/batch/l08/demo).
The fraud query, the flagged cards, merchant 7 with 30% of the payments, and two nightly reports on one shared
result. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, Spark 4.1.4 in
local mode, JDK 21) or from a source that the text names. The runs are listed in brief/retrofit/batch-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :bigdata:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l08/demo"
SPARK = "https://spark.apache.org/docs/4.1.0/"

# ------------------------------------------------------------------ part 1
S0 = """Write the query in the order that reads well. Catalyst, the optimizer of Spark, moves each filter down to its table and drops each column that nothing uses.

The fraud team asks for card payments from the Netherlands over 1,000 euros, at merchants with category code 5001:

```sql
SELECT m.merchant_name, p.amount_cents
FROM payments p JOIN merchants m ON p.merchant_id = m.merchant_id
WHERE p.card_country = 'NL' AND m.mcc = 5001 AND p.amount_cents > 100 * 1000
```

Read literally, the query joins each payment to its merchant, with all six columns, and then filters. Catalyst holds the query as a tree of operators: a `Filter` above a `Join`, with a table at each bottom end. A rule is a small function that finds one pattern in the tree and returns a new tree. Catalyst runs groups of rules again and again, until a pass changes nothing.

`OptimizerDemo` prints the four plans and the rules that changed the tree. On the test Mac, Spark tried 100 rules, and 6 changed the plan:

1. `PushDownPredicates` split the filter at each `AND` and moved each part to the table of its column. The `mcc` test went to the merchants.
2. `ConstantFolding` turned `100 * 1000` into `100000`, one time and not for each row.
3. `InferFiltersFromConstraints` added `isnotnull(merchant_id)`: a payment with no merchant can never match.
4. `ColumnPruning` and `CollapseProject` kept only the columns that the steps above use.

The physical plan then chose a `BroadcastHashJoin` for the small merchants side. Its scan shows `PushedFilters` and a `ReadSchema` of three columns: the Parquet pushdown of the lesson on columnar files.

Catalyst has two limits. It cannot see inside your own lambda or UDF, so it moves no filter through one. And each choice of the physical plan rests on size estimates, which the next part tests.

Next action: run `OptimizerDemo`, and predict on which side of the join `mcc = 5001` lands."""

def tree(opt):
    def draw(s, x, y):
        s.card(x + 90, y + 4, 140, 34, "Project", "sky")
        if opt:
            s.line(x + 160, y + 42, x + 160, y + 60, "ln-b")
            s.card(x + 90, y + 64, 140, 34, "Join", "mint")
            s.line(x + 125, y + 102, x + 85, y + 120, "ln-b")
            s.line(x + 195, y + 102, x + 235, y + 120, "ln-b")
            s.card(x + 4, y + 124, 150, 46, "Filter", "acc", sub="NL, > 100000")
            s.card(x + 166, y + 124, 150, 46, "Filter", "stone", sub="mcc = 5001")
            s.line(x + 79, y + 174, x + 79, y + 186, "ln-b")
            s.line(x + 241, y + 174, x + 241, y + 186, "ln-b")
            s.card(x + 4, y + 190, 150, 34, "payments", "lilac")
            s.card(x + 166, y + 190, 150, 34, "merchants", "lilac")
        else:
            s.line(x + 160, y + 42, x + 160, y + 60, "ln-b")
            s.card(x + 40, y + 64, 240, 46, "Filter", "stone", sub="NL, mcc = 5001, > 100 * 1000")
            s.line(x + 160, y + 114, x + 160, y + 126, "ln-b")
            s.card(x + 90, y + 130, 140, 34, "Join", "mint")
            s.line(x + 125, y + 168, x + 85, y + 186, "ln-b")
            s.line(x + 195, y + 168, x + 235, y + 186, "ln-b")
            s.card(x + 4, y + 190, 150, 34, "payments", "lilac")
            s.card(x + 166, y + 190, 150, 34, "merchants", "lilac")
    return draw

L0 = ("Two versions of the plan tree of the fraud query. In the analyzed plan, one Filter with three tests sits above "
      "the Join. In the optimized plan, the Join is under the Project, and one Filter with NL and over 100000 sits on the "
      "payments side, and one with mcc 5001 on the merchants side.")
FIG0 = figure(
    "Catalyst moves each filter part to its table",
    "The plan tree of the fraud query before and after the rules. A dotted line joins a step to the step under it.",
    compare(L0, 228, ("Analyzed plan", tree(False)), ("Optimized plan", tree(True))),
    compare(L0, 228, ("Analyzed plan", tree(False)), ("Optimized plan", tree(True)), wide=False),
    "From the plans that `OptimizerDemo` printed on the test Mac. The isnotnull tests and the Project steps are left out.")

# ------------------------------------------------------------------ part 2
S1 = """Adaptive query execution (AQE) plans the rest of a query again at each shuffle, with the real sizes of the shuffle output. So a wrong estimate costs less.

Catalyst plans before it reads a row. For a file, its estimate is the size on disk. After a filter, Spark keeps the estimate of the full input.

`AqeDemo` joins 1,000,000 payments with the payments over 2,499 euros, on `card_id`. On the test Mac, the planner estimated the flagged side at 3.9 MiB, and it held 747 rows. The demo lowers `spark.sql.autoBroadcastJoinThreshold` to 1 MB, to match tables about a thousand times smaller than a real day. So the plan from estimates is a sort-merge join.

AQE cuts the physical plan into query stages at each `Exchange`, and runs each query stage as a job of its own. When a stage ends, AQE knows the bytes of each shuffle partition, and it plans the rest again. It can do three things:

1. Merge small neighbour partitions: `AQEShuffleRead coalesced`.
2. Switch a sort-merge join to a broadcast hash join, when one side turned out small.
3. Split a skewed partition of a sort-merge join: the next part.

The Spark docs say that AQE is on by default since 3.2.0. In three runs on the test Mac:

- AQE off: 1 job, a `SortMergeJoin`, 325 to 406 ms.
- AQE on: 5 jobs, one for each query stage. The initial plan was a `SortMergeJoin`, and the final plan a `BroadcastHashJoin`. 200 to 300 ms.

The switch comes late. Both map stages ran before AQE compared the sides, so the shuffle write was 8,656,999 bytes with AQE on and 8,657,004 with AQE off. AQE then reads those files in place, with `AQEShuffleRead local`, and sorts nothing. The Spark docs say that this is "not as efficient as planning a broadcast hash join in the first place". It is better than the sort-merge join. If you know a side is small, the `broadcast()` hint of the lesson on joins still wins.

Next action: run `AqeDemo`, and predict if the shuffle write goes down with AQE on."""

def fig1(wide):
    return sequence(
        "Sequence: AQE in the driver runs the two map stages. Each stage reports the size of its shuffle output, and the "
        "flagged side is small. AQE plans the rest again and runs the join as a broadcast hash join, which reads the "
        "payments shuffle files in place.",
        [(("AQE in the driver", "AQE"), "sky"), (("Map stages 0, 1", "Map stages"), "mint"), (("Join stage", "Join"), "mint")],
        [("call", 0, 1, ("run both map stages", "run maps")),
         ("reply", 1, 0, ("payments: 8.66 MB written", "8.66 MB")),
         ("reply", 1, 0, ("flagged: 747 rows", "747 rows")),
         ("note", 0, ("plan again: broadcast", "plan again"), "acc", ("SortMergeJoin to BroadcastHashJoin", "to broadcast")),
         ("call", 0, 2, ("BroadcastHashJoin, local read", "broadcast join"))], wide=wide)

FIG1 = figure(
    "AQE switches to a broadcast after the map stages",
    "The query stages of the AQE run of `AqeDemo`, from the top to the bottom.",
    fig1(True), fig1(False),
    "From `AqeDemo` on the test Mac: 5 jobs, tasks per stage [4, 4, 1, 4, 1]. The shuffle write did not go down.")

# ------------------------------------------------------------------ part 3 (the video "skew-aqe" sits here)
S2 = """One key with far more rows than the others puts them all in one task, and the stage waits for that task. Split the key: let AQE cut the hot partition, or salt the key by hand.

In `SkewDemo`, merchant 7 has 30% of 1,000,000 payments. The join with the merchants is a sort-merge join into 16 partitions. Hash partitioning sends each row of merchant 7 to the same partition. On the test Mac, the median join task fetched 43,593 rows and the busiest fetched 346,023: 7.9 times as many. The three runs gave the same counts.

That is skew, and merchant 7 is a hot key. More partitions do not help: one key lands in one partition of 16 or of 2,000. A `groupBy` mostly survives skew, because each map task adds up its rows before the shuffle. A join cannot add up early: each payment must meet the row of its merchant.

The first fix is the skew join of AQE. A partition is skewed when it is more than 5 times the median and bigger than 256 MB: the defaults printed 5.0 and 268435456b. AQE splits it into pieces, and each piece joins with a copy of the matching rows of the other side. The plan says `SortMergeJoin(skew=true)`. AQE cuts only between the blocks that the map tasks wrote, so with 4 map tasks the hot partition becomes 4 pieces at most.

- AQE on, default thresholds: nothing changed. The hot partition is a few megabytes, under 256 MB.
- AQE on, thresholds scaled down: 19 join tasks, and the busiest fetched 86,635 rows.

The second fix salts the key. Add a salt from 0 to 7 to each payment, from the data: `pmod(payment_id, 8)`. Copy each merchant row 8 times, one for each salt, and join on the merchant and the salt. With AQE off, the busiest task fetched 125,793 rows. That is not one eighth, because 8 salts in 16 partitions share some partitions.

Salt from the data, never from a random number. When a task fails, Spark runs it again, and the new attempt must send each row where the first attempt did.

Next action: run `SkewDemo`, and predict if AQE with its default settings changes the busiest task."""

FIG2 = figure(
    "Busiest task: from 346,023 to 86,635 rows",
    "Rows that the busiest join task fetched, in four runs of the same join of `SkewDemo`. The median task fetched 43,593 rows.",
    bars([("AQE off", 346023, "346,023", "stone"), ("AQE, defaults", 346023, "346,023", "stone"),
          ("Salted, 8 keys", 125793, "125,793", "mint"), ("AQE, scaled down", 86635, "86,635", "mint")], 346023,
         "Bars: AQE off 346,023 rows, AQE with defaults 346,023, salted with 8 keys 125,793, AQE with scaled thresholds 86,635.", 3,
         ref=(43593, "median task: 43,593")),
    bars([("AQE off", 346023, "346,023", "stone"), ("AQE, defaults", 346023, "346,023", "stone"),
          ("Salted, 8 keys", 125793, "125,793", "mint"), ("AQE, scaled down", 86635, "86,635", "mint")], 346023,
         "Bars: AQE off 346,023, defaults 346,023, salted 125,793, AQE scaled 86,635.", 3, wide=False),
    "From `SkewDemo` on the test Mac; the same counts in three runs. Merchant 7 has 30% of 1,000,000 payments.")

# ------------------------------------------------------------------ part 4
S3 = """Cache a result that two actions read, that costs much to build, and that fits in memory. Then call `unpersist()`.

Each action runs its plan from the files again. A nightly job that builds one result and runs two reports on it reads and shuffles two times. `cache()` marks the DataFrame and runs nothing. The first action that computes it also keeps each partition in the memory of its executor.

The Spark docs say that the cache uses "an in-memory columnar format". On the test Mac, `spark.sql.inMemoryColumnarStorage.batchSize` printed 10000 rows. `storageLevel()` after `cache()` printed memory and disk: a partition that does not fit goes to local disk.

From then on, a query whose plan holds the cached plan reads the stored batches, and its plan shows `InMemoryTableScan`. `CacheDemo` times two shared results, each read by two reports. In three runs on the test Mac:

- Totals for each card, a `groupBy` over 1,000,000 cards: 361 to 367 ms with no cache, 87 to 117 ms from the cache.
- Captured payments, a Parquet scan with a filter: 160 to 180 ms with no cache, 109 to 122 ms from the cache.
- Filling a cache took 254 to 399 ms: a full computation, plus the work to encode each row into column batches.

So the cache saved the costly result a shuffle and a scan in each report. For the cheap scan, the fill cost more than the cache saved. The times change with the load of the computer.

The price list of a cache:

1. The first action pays extra. A result that one action reads never pays it back.
2. A Parquet scan with pushdown is already a cheap way to read again.
3. Cached blocks share the memory of the executor with sort buffers and hash tables. A big cache makes the next join spill.
4. The cache lives until `unpersist()` or the end of the program.

Cache after the filter and the `select`, so memory holds only what the reports need. Call `unpersist()` in a `finally` block.

Next action: run `CacheDemo`, and predict which of the two results gains from the cache."""

FIG3 = figure(
    "A cache cuts the costly reports to a quarter",
    "The time of two reports, in milliseconds, with no cache and from the cache, for two shared results.",
    bars([("Totals, no cache", 361, "361 ms", "stone"), ("Totals, cached", 87, "87 ms", "butter"),
          ("Captured, no cache", 160, "160 ms", "stone"), ("Captured, cached", 109, "109 ms", "butter")], 361,
         "Bars: totals for each card 361 ms with no cache and 87 ms cached; captured payments 160 ms with no cache and 109 ms cached.", 1),
    bars([("Totals, no cache", 361, "361 ms", "stone"), ("Totals, cached", 87, "87 ms", "butter"),
          ("Captured, no cache", 160, "160 ms", "stone"), ("Captured, cached", 109, "109 ms", "butter")], 361,
         "Bars: totals 361 ms, cached 87 ms; captured 160 ms, cached 109 ms.", 1, wide=False),
    "First of three runs of `CacheDemo` on the test Mac. The fill of each cache took 310 and 336 ms in that run.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-08",
 "format": 2,
 "title": "The optimizer, AQE, skew and caching",
 "minutes": 0,
 "goal": "By the end, you can read the plans of the optimizer, name the rule of each change, and predict what AQE changes at a shuffle. You can also split a hot key in a join, and decide when a cache pays.",
 "before": [
  {"id": "batch-07", "idea": "A sort-merge join shuffles both sides by the key, and a broadcast hash join copies the small side to each executor."},
  {"id": "batch-05", "idea": "A Parquet reader gets the pushed filters and the columns of the query, and skips what it can."}
 ],
 "warmup": {
  "q": "A sort-merge join runs in 16 tasks. Merchant 7 has 30% of 1,000,000 payments, and the median task fetches 43,593 rows. You switch AQE on with its default settings. How many rows does the busiest task fetch?",
  "options": ["About 43,600, because AQE spreads merchant 7 over all tasks", "346,023, the same as with AQE off",
              "About 86,600, because AQE splits the hot partition", "About 21,800, because AQE doubles the partitions"],
  "answer": 1,
  "why": "On the test Mac, `SkewDemo` with AQE on and the default thresholds fetched 346,023 rows in the busiest task, the same as with AQE off. A partition counts as skewed only above 256 MB, and the hot partition of the demo is a few megabytes. With the thresholds scaled down, AQE split it, and the busiest task fetched 86,635 rows."
 },
 "sections": [
  {"h": "Catalyst rewrites the query by rules", "body": S0, "figure": FIG0,
   "refs": [{"title": "Armbrust et al.: Spark SQL, Relational Data Processing in Spark (SIGMOD 2015), section 4", "url": "https://people.csail.mit.edu/matei/papers/2015/sigmod_spark_sql.pdf", "kind": "read"}],
   "try": {"title": "Watch the filter move", "minutes": 4,
    "steps": ["From the `labs` folder, run `OptimizerDemo`. It prints the four plans of the fraud query, and runs nothing.",
              "Before you read the optimized plan, write where `mcc = 5001` lands, and what `100 * 1000` becomes.",
              "Compare the `Filter` of the analyzed plan with the two of the optimized plan. Name the rule of each change."],
    "code": kt(f"{D}/OptimizerDemo.kt", "sfz.batch.l08.demo.OptimizerDemoKt"),
    "expect": "```text\n== 3. optimized: rewritten by rules ==\nProject [merchant_name, amount_cents]\n+- Join Inner, (merchant_id = merchant_id)\n   :- Project [merchant_id, amount_cents]\n   :  +- Filter (((isnotnull(card_country) AND isnotnull(amount_cents)) AND ((card_country = NL) AND (amount_cents > 100000))) AND isnotnull(merchant_id))\n   :     +- Relation [payment_id,merchant_id,card_country,status,amount_cents,card_id] parquet\n   +- Project [cast(id as int) AS merchant_id, concat(Merchant , cast(id as string)) AS merchant_name]\n      +- Filter (cast(((id % 20) + 5000) as int) = 5001)\n         +- Range (0, 500, step=1, splits=Some(2))\n...\noptimizer rules tried: 100, rules that changed the plan: 6\n  CollapseProject\n  ColumnPruning\n  ConstantFolding\n  InferFiltersFromConstraints\n  Optimizer$FinishAnalysis\n  PushDownPredicates\n```\n\nThe output is shortened: the parsed, analyzed and physical plans come before the list. The `mcc` test is on the merchants side, down at the `Range` that makes the demo merchants. `100 * 1000` is `100000`. The physical plan has a `BroadcastHashJoin` and a scan that reads three columns. The three runs on the test Mac printed the same plans."}},
  {"h": "AQE plans again at each shuffle", "body": S1, "figure": FIG1,
   "refs": [{"title": "Spark 4.1: Performance tuning, adaptive query execution", "url": SPARK + "sql-performance-tuning.html", "kind": "docs"}],
   "try": {"title": "See AQE switch the join", "minutes": 4,
    "steps": ["From the `labs` folder, run `AqeDemo`. It runs one join with AQE off, then on.",
              "Before you read the output, predict if the shuffle write goes down with AQE on, and if Spark runs more jobs.",
              "In the final plan, find the `BroadcastQueryStage` and the `AQEShuffleRead local` on the payments side."],
    "code": kt(f"{D}/AqeDemo.kt", "sfz.batch.l08.demo.AqeDemoKt"),
    "expect": "```text\nplanner's size estimate for the flagged side: sizeInBytes=3.9 MiB\nrows it really has: 747\n\nAQE off: 1 job(s), tasks per stage [4, 4, 4, 4], shuffle write 8,657,004 bytes, 325 ms\n  Exchange hashpartitioning(card_country, 4), ENSURE_REQUIREMENTS\n  *(5) SortMergeJoin [card_id], [card_id], Inner\n  Exchange hashpartitioning(card_id, 4), ENSURE_REQUIREMENTS\n  Exchange hashpartitioning(card_id, 4), ENSURE_REQUIREMENTS\n\nAQE on: 5 job(s), tasks per stage [4, 4, 1, 4, 1], shuffle write 8,656,999 bytes, 200 ms\n  initial plan: SortMergeJoin [card_id], [card_id], Inner\n  final plan:\n    ResultQueryStage 4\n    AQEShuffleRead coalesced\n    ShuffleQueryStage 3\n    Exchange hashpartitioning(card_country, 4), ENSURE_REQUIREMENTS\n    *(3) BroadcastHashJoin [card_id], [card_id], Inner, BuildRight, false\n    AQEShuffleRead local\n    ShuffleQueryStage 0\n    Exchange hashpartitioning(card_id, 4), ENSURE_REQUIREMENTS\n    BroadcastQueryStage 2\n    BroadcastExchange HashedRelationBroadcastMode(List(cast(input[0, int, true] as bigint)),false)\n    AQEShuffleRead local\n    ShuffleQueryStage 1\n    Exchange hashpartitioning(card_id, 4), ENSURE_REQUIREMENTS\n```\n\nThe shuffle write is about the same in the two runs: the map stages wrote their files before AQE planned again. AQE on ran one job for each query stage. In three runs, AQE off took 325 to 406 ms and AQE on 200 to 300 ms. Your times can be different."}},
  {"h": "Skew: one hot key, one slow task", "body": S2, "figure": FIG2,
   "refs": [{"title": "Spark 4.1: Performance tuning, optimizing skew join", "url": SPARK + "sql-performance-tuning.html", "kind": "docs"}],
   "try": {"title": "Measure the hot task, then split it", "minutes": 5,
    "steps": ["From the `labs` folder, run `SkewDemo`. It runs one join four ways and prints the median and the busiest task.",
              "Before you read the output, predict if AQE with its default settings changes anything.",
              "Read the salted line. Write why the busiest task is not one eighth of 346,023."],
    "code": kt(f"{D}/SkewDemo.kt", "sfz.batch.l08.demo.SkewDemoKt"),
    "expect": "```text\nAQE off                         SortMergeJoin             16 join tasks, records fetched: median 43,593, max 346,023 (7.9x)\nAQE on, default thresholds      SortMergeJoin             16 join tasks, records fetched: median 43,593, max 346,023 (7.9x)\nAQE on, thresholds scaled down  SortMergeJoin(skew=true)  19 join tasks, records fetched: median 43,619, max  86,635 (2.0x)\nsalted, 8 buckets, AQE off      SortMergeJoin             16 join tasks, records fetched: median 45,760, max 125,793 (2.7x)\n```\n\nAQE with the default thresholds changed nothing: the hot partition is under 256 MB. With the thresholds scaled down, AQE cut the hot partition into 4 pieces, one for each map task, so 16 tasks became 19. The 8 salts landed in fewer than 8 partitions, so some salts share a task. The counts are the same on each computer, because the demo makes the same data in each run."}},
  {"h": "cache() and its price", "body": S3, "figure": FIG3,
   "refs": [{"title": "Spark 4.1: Performance tuning, caching data", "url": SPARK + "sql-performance-tuning.html", "kind": "docs"},
            {"title": "Spark 4.1: RDD programming guide, RDD persistence", "url": SPARK + "rdd-programming-guide.html", "kind": "docs"}],
   "try": {"title": "Cache a cheap and a costly result", "minutes": 4,
    "steps": ["From the `labs` folder, run `CacheDemo`. It times two reports with no cache, the fill, and the reports from the cache.",
              "Before you read the output, predict which of the two results gains from the cache.",
              "Compare the bytes in memory with the bytes of the Parquet files."],
    "code": kt(f"{D}/CacheDemo.kt", "sfz.batch.l08.demo.CacheDemoKt"),
    "expect": "```text\ncheap: captured payments, a filtered Parquet scan (14,547,753 bytes of files)\n  two reports without cache:    160 ms\n  filling the cache:            336 ms  (4,342,856 bytes in memory, 4 partitions)\n  two reports from the cache:   109 ms  plan reads: InMemoryTableScan\nexpensive: totals per card, a groupBy over a million cards\n  two reports without cache:    361 ms\n  filling the cache:            310 ms  (8,245,592 bytes in memory, 4 partitions)\n  two reports from the cache:    87 ms  plan reads: InMemoryTableScan\n```\n\nThe costly result gained about four times. The cheap one gained about 50 ms on the reports, and its fill cost 336 ms. The cached captured payments take 4,342,856 bytes for about a quarter of the rows, and the Parquet files hold all 1,000,000 rows in 14,547,753 bytes. The bytes were the same in three runs, and the times changed with the load of the computer."}}
 ],
 "analogy": "Picture the coffee counter with slips on a rail and four baristas. Each slip goes to a barista by the name of its customer, so one customer is always with one barista. An office orders 40 coffees under one name, and one barista makes 40 drinks while three wait: a hot key. The manager can cut the office order into the bags it came in and give each bag to a barista: the skew join of AQE. Or the office can write 8 names on 8 slips: salting.\n\nA sticky note on the counter with the total of the morning is a cache entry. The second person who asks reads the note. The picture breaks at the note: a note costs nothing, but a Spark cache costs a full computation and memory that the next join needs.",
 "in_your_world": "You meet skew in each payment pipeline with a marketplace or a big merchant. In the Stages tab of the Spark UI, one join task runs far longer than the median. You meet AQE in each plan of Spark 3.2 or later: `AdaptiveSparkPlan isFinalPlan=false` before the action, and `ShuffleQueryStage` lines after it. You meet a stale cache in a long-running Spark service whose executors fill up with cached blocks.",
 "mistake": "The usual mistake is to raise the shuffle partitions to fix a slow join. If one key holds most of the rows, that key still lands in one partition, and the busiest task stays as slow. Find the key first with a `groupBy(key).count()` sorted by the count. Then broadcast the other side if it is small, let AQE split the partition, or salt the key from the data.",
 "worked": {
  "title": "Fix a nightly join that stalls on one task",
  "steps": [
   {"say": "The join stage has 400 tasks: 399 end in under 30 seconds, and one runs for 35 minutes. The numbers of this example are made up. One slow task in a fast stage is skew until you prove it is not, so find the key.", "lang": "kotlin",
    "code": "payments.groupBy(\"merchant_id\").count()\n    .orderBy(col(\"count\").desc()).show(3)\n// merchant_id  count\n// 7            61,204,880     <- a marketplace: 31% of the day\n// 311             412,903\n// 88              398,117"},
   {"say": "Ask first if the other side can be a broadcast. Here it cannot: it is a table of risk scores of about 6 GB.", "lang": "kotlin",
    "code": "merchantRisk.count()          // 92 million rows, about 6 GB: no broadcast"},
   {"say": "Ask if AQE can split the partition. The hot partition is 18 GB: over 256 MB and over 5 times the median. After one run, read the final plan for the skew mark.", "lang": "text",
    "code": "SortMergeJoin(skew=true) [merchant_id], [merchant_id], Inner\n:- AQEShuffleRead coalesced and skewed"},
   {"say": "If AQE cannot help, salt only the hot key, so the risk table grows by 15 rows and not 15 times.", "lang": "kotlin",
    "code": "val hot = col(\"merchant_id\").equalTo(7)\nval p = payments.withColumn(\"salt\", `when`(hot, pmod(col(\"payment_id\"), lit(16L))).otherwise(lit(0L)))\nval r = merchantRisk.withColumn(\"salt\",\n    explode(`when`(hot, sequence(lit(0L), lit(15L))).otherwise(array(lit(0L)))))\nval joined = p.join(r, arrayOf(\"merchant_id\", \"salt\")).drop(\"salt\")"}
  ]
 },
 "lab": {
  "title": "Read the optimizer, split a hot key, cache on purpose",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l08/PlanReader.kt", f"{lab}/main/kotlin/sfz/batch/l08/SkewedJoin.kt", f"{lab}/main/kotlin/sfz/batch/l08/NightlyReports.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 9 of the 11 tests failed.",
   "Write `PlanReader.filtersBelowJoins` and `rulesThatFired`, from the optimized plan and the planning tracker.",
   "Write `SkewedJoin.salted`: the busiest task must read less than half of the plain join, with the same rows.",
   "Write `SkewedJoin.aqeSkewSettings`, so that the final plan shows `SortMergeJoin(skew=true)`.",
   "Fix `NightlyReports.run`: cache only the captured payments, and unpersist them. Run the tests again."
  ],
  "hints": [
   "`filter.condition().sql()` gives the condition as text. Recurse with a flag that says if a `Join` is above you.",
   "Salt from the data: `pmod(col(\"payment_id\"), lit(n.toLong()))`, and `explode(sequence(lit(0L), lit(n - 1L)))` on the merchants.",
   "Four settings: AQE on, skew join on, a skew threshold of 100KB and an advisory size of 64KB."
  ],
  "done_when": "All 11 tests in `OptimizerTest`, `SkewTest` and `CacheTest` pass."
 },
 "drill": {
  "title": "Salt a join from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write the Kotlin that joins `payments` with `merchants` on `merchant_id`, with each key salted into 8 keys. Then write two checks that prove that the rows did not change.",
  "answer": {"lang": "kotlin", "src": "val n = 8L\nval p = payments.withColumn(\"salt\", pmod(col(\"payment_id\"), lit(n)))          // from data: a retry gets the same salt\nval m = merchants.withColumn(\"salt\", explode(sequence(lit(0L), lit(n - 1))))    // each merchant once for each salt\nval joined = p.join(m, arrayOf(\"merchant_id\", \"salt\")).drop(\"salt\")\n\ncheck(joined.count() == payments.join(merchants, \"merchant_id\").count())\ncheck(joined.columns().toSet() == payments.join(merchants, \"merchant_id\").columns().toSet())\n"}
 },
 "recap": [
  "Catalyst rewrites the query tree by rules: it pushes each filter to its table, folds constants and drops unused columns.",
  "AQE plans the rest of the query again at each shuffle with real sizes, and can switch a join to a broadcast.",
  "A hot key makes one slow task, and AQE splits the partition along the map blocks, or salting from the data spreads the key.",
  "A cache pays for a costly result that two actions read, costs a full computation to fill, and must be unpersisted."
 ],
 "quiz": [
  {"q": "You write `payments.join(merchants, \"merchant_id\").where(col(\"card_country\").equalTo(\"NL\"))`, with the filter after the join. Where does `card_country = 'NL'` run in the physical plan?",
   "options": ["After the join, in the order of your calls", "On both sides of the join",
               "Below the join on the payments side, and in the Parquet reader", "Only in the Parquet reader, with no Filter step"],
   "answer": 2,
   "why": "`PushDownPredicates` moves a filter below a join, to the side whose columns it tests. The planner then gives it to the file reader as a pushed filter. The `Filter` step stays above the scan, because Parquet statistics skip only whole row groups.",
   "from": "batch-05"},
  {"q": "AQE is on with the default settings. The hot partition of a sort-merge join is 40 MB, and the median partition is 2 MB. What does AQE do about the skew?",
   "options": ["Nothing: the partition is under 256 MB", "It splits it, because 40 MB is over 5 times the median",
               "It switches the join to a broadcast hash join", "It runs the map stage again with more partitions"],
   "answer": 0,
   "why": "A partition counts as skewed only if it is over 5 times the median and also over 256 MB. A partition of 40 MB passes the first test and fails the second. That is why `SkewDemo` and the lab scale the thresholds down."},
  {"q": "A job calls `df.cache()`, runs one action on `df`, and ends. Compared with no cache, the job is:",
   "options": ["Faster, because the action reads from memory", "The same, because `cache()` does nothing alone",
               "Faster, but only if `df` fits in memory", "Slower, because the action also encodes and stores each row"],
   "answer": 3,
   "why": "The first action fills the cache while it computes, and that costs extra work. Nothing reads the cache later, so the job pays and gets nothing back. In `CacheDemo`, a fill took 254 to 399 ms, more than the two reports of the cheap result with no cache."},
  {"q": "You salt a skewed join with `rand()` in place of `pmod(payment_id, 8)`. Most nights the totals are correct. One night an executor dies, and a total is wrong. Why?",
   "options": ["`rand()` gives a different salt in the retried task, so rows go to other partitions", "`rand()` is slower, and the job timed out",
               "Salting never works with AQE on", "A dead executor always loses rows in a join"],
   "answer": 0,
   "why": "A retried task must send each row to the same partition as the first attempt. With `rand()`, a retry gives new salts, so some rows land in a partition that already ran and some partitions get them twice. A salt from the data gives the same value in each attempt."},
  {"q": "In the AQE run of `AqeDemo`, the final plan has a `BroadcastHashJoin`. Why is the shuffle write the same as with AQE off?",
   "options": ["AQE only changes the plan text, not the run", "Both map stages wrote their files before AQE planned again",
               "The broadcast also writes shuffle files", "AQE turns the broadcast back into a sort-merge join"],
   "answer": 1,
   "why": "AQE plans again only when a query stage ends. The map stages of the two sides ended before AQE knew that the flagged side was small. So the payments were already in shuffle files. AQE then read them in place with a local reader."}
 ],
 "terms": [
  {"term": "Catalyst", "plain": "The optimizer of Spark: it holds a query as a tree of operators and rewrites it with rules."},
  {"term": "Rule", "plain": "A function from a plan tree to a plan tree that finds one pattern, such as a filter above a join, and rewrites it."},
  {"term": "Adaptive query execution (AQE)", "plain": "Running a plan in query stages and planning the rest again after each shuffle, with real sizes."},
  {"term": "Query stage", "plain": "The part of an adaptive plan below one Exchange. It runs as its own job."},
  {"term": "Skew", "plain": "Some keys have far more rows than others, so the task that owns them does most of the work of a stage."},
  {"term": "Salting", "plain": "Splitting a hot key into several keys with a salt column, and copying the matching rows of the other side once for each salt."},
  {"term": "InMemoryTableScan", "plain": "The plan step that reads the stored column batches of a cached DataFrame."}
 ],
 "explain_back": {
  "prompt": "A teammate set `spark.sql.shuffle.partitions` from 200 to 2,000 to fix a join where one task runs for 35 minutes, and nothing changed. Explain why, and what you do.",
  "answer": "Hash partitioning sends each row of one key to one partition, so the hot merchant still lands in one partition of 2,000. The busiest task gets the same rows, and the stage waits for it. I find the key with a count for each merchant. If the other side is small, I broadcast it, so the big side does not shuffle. If not, I check that AQE splits the partition, or I salt the hot key from the data, such as `pmod(payment_id, 16)`, and copy its matching rows 16 times."
 },
 "deeper": {
  "minutes": 10,
  "body": "Catalyst can estimate better than file sizes. `ANALYZE TABLE payments COMPUTE STATISTICS FOR COLUMNS merchant_id, amount_cents` stores row counts and value ranges in the catalog. With `spark.sql.cbo.enabled` on, the cost-based optimizer uses them for filters and the order of joins. On the test Mac, `spark.sql.cbo.enabled` printed false. Few pipelines keep those statistics fresh, so the measured sizes of AQE matter more.\n\nDynamic partition pruning joins a table that is stored in folders by a column with a small filtered table. Spark runs the small side first and skips the folders of the big table that cannot match. On the test Mac, `spark.sql.optimizer.dynamicPartitionPruning.enabled` printed true.\n\n`persist(level)` picks where cached blocks live: memory only, disk only, or two copies. `checkpoint()` writes the result to reliable storage and cuts the lineage, so a later failure does not compute the costly part again."
 },
 "sources": [
  {"title": "Spark 4.1: Performance tuning (AQE, skew join, caching)", "url": SPARK + "sql-performance-tuning.html"},
  {"title": "Armbrust et al.: Spark SQL, Relational Data Processing in Spark (SIGMOD 2015)", "url": "https://people.csail.mit.edu/matei/papers/2015/sigmod_spark_sql.pdf"},
  {"title": "Spark 4.1: RDD programming guide, RDD persistence", "url": SPARK + "rdd-programming-guide.html"},
  {"title": "Spark 4.1: Configuration", "url": SPARK + "configuration.html"}
 ]
}


def estimate(L, videos):
    words = sum(len(s["body"].split()) for s in L["sections"])
    tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
    m = words / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + videos
    return 5 * round(m / 5), words


L["minutes"], WORDS = estimate(L, 4.8)
# the stage: the lesson in four steps, at the top of the page (brief/gen/batch08_stage.py)
from batch08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, L["minutes"], "minutes,", WORDS, "words")
