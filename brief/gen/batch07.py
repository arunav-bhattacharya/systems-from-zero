"""Lesson batch-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch07.py

The running example: 1,000,000 made-up payments in 4 partitions, cut again by merchant, and joined with a table of
500 merchants (the demos in labs/bigdata/src/demo/kotlin/sfz/batch/l07/demo). Each number and each output in the
text comes from a run on the test Mac (Apple M2 Max, Spark 4.1.4 in local mode, JDK 21) or from a source that the
text names. The runs are listed in brief/retrofit/batch-07.md.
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


D = f"{lab}/demo/kotlin/sfz/batch/l07/demo"
SPARK = "https://spark.apache.org/docs/4.1.0/"
MAGNET = "https://www.vldb.org/pvldb/vol13/p3382-shen.pdf"

# ------------------------------------------------------------------ part 1
S0 = """A shuffle writes first and fetches later. Each map task writes its rows to its own disk, cut into one block for each reduce task. Each reduce task then fetches its block from each map task.

`ShuffleFilesDemo` cuts 1,000,000 payments in 4 partitions again by merchant: `repartition(4, col("merchant_id"))`. Each partition holds payments of almost each merchant, so almost each row must move.

Why not send each row straight to its reduce task? The reduce tasks run in the next stage, and they do not exist yet. And if a reduce task dies, the rows that it held are gone, and each map task must send them again. So Spark writes first:

1. Each map task computes `hash(merchant_id) mod 4` for each row: the number of its reduce task.
2. It sorts its rows by that number and writes one data file with 4 blocks, end to end, in `spark.local.dir`.
3. It writes a small index file with the offset where each block starts.
4. When each map task is done, each reduce task fetches its block from each data file.

On the test Mac, the 4 map tasks left four `.data` files of about 3.4 MB. They also left four `.index` files of 40 bytes. 40 bytes are five numbers of 8 bytes: `[0, 856322, 1767340, 2547897, 3421874]`. So reduce task 1 reads bytes 856,322 to 1,767,340 of each data file: 911,018 bytes from map task 0. Stage 0 wrote 1,000,000 records and 13,680,787 bytes, and stage 1 read the same 13,680,787 bytes. The three runs printed the same numbers.

The cost for M map tasks and R reduce tasks: M data files and M times R blocks to fetch. Each row is turned into bytes, compressed, written, read back, sent and turned back into a row. The Spark guide says that a shuffle "involves disk I/O, data serialization, and network I/O".

The files stay on disk until Spark cleans up the dataset that made them. So a failed reduce task fetches again, and no map task runs again.

Next action: run `ShuffleFilesDemo`, and work out the bytes that reduce task 2 fetched from map task 0."""

def fig0(wide):
    return sequence(
        "Sequence: map task 0 writes its rows, cut by hash mod 4, to the local disk as one data file and one index file. "
        "The reduce task starts after the 4 map tasks are done. Reduce task 1 fetches bytes 856,322 to 1,767,340 of the "
        "data file, and the disk returns block 1, 911,018 bytes.",
        [(("Map task 0", "Map 0"), "mint"), (("Local disk", "Disk"), "lilac"), (("Reduce task 1", "Reduce 1"), "mint")],
        [("call", 0, 1, ("write rows by hash mod 4", "write by hash")),
         ("note", 1, ("shuffle_0_0_0.data", "0_0_0.data"), "lilac", ("+ .index: 5 offsets", "+ index")),
         ("note", 2, ("starts after 4 map tasks", "after 4 maps"), "stone"),
         ("call*", 2, 1, ("fetch bytes 856,322 to 1,767,340", "fetch block 1")),
         ("reply", 1, 2, ("block 1: 911,018 bytes", "911,018 bytes"))], wide=wide)

FIG0 = figure(
    "A reduce task fetches its block by its offsets",
    "One map task and one reduce task of `ShuffleFilesDemo`, from the top to the bottom.",
    fig0(True), fig0(False),
    "From `ShuffleFilesDemo` on the test Mac. The other 3 map tasks wrote files of the same form, and each reduce task fetches from all 4.")

# ------------------------------------------------------------------ part 2
S1 = """More reduce tasks make each block smaller, and small blocks are slow to fetch from a hard disk. Push-based shuffle and remote shuffle services are two answers.

A block is the output of one map task divided by R. The Magnet paper of LinkedIn (VLDB 2020) gives the case: 150 GB of map output from 1,000 map tasks. With R = 150, a block is about 1,000 KB. With R = 1,500, 100 KB. With R = 15,000, 10 KB. Not measured on the test Mac: the numbers in this part come from the paper.

The paper says that the average block on the Spark clusters of LinkedIn was "only around 10s of KBs". About 15% of the computation resources went to the wait for shuffle data. A hard disk moves its arm for each small read. In the benchmark of the paper, one shuffle service took four hours to serve 150 GB of 10 KB blocks.

Magnet merges the blocks before a reduce task reads them. Each map task pushes its blocks to shuffle services on other machines. Each service appends the blocks of one reduce task into one file. The reduce task then reads a few large files from start to end.

The same 150 GB took "a little more than five minutes", and the paper reports Spark jobs nearly 30% faster. Spark ships this as push-based shuffle since 3.2.0. It is off by default: `spark.shuffle.push.enabled` is false. The Spark 4.1 config docs say that it is "only supported for Spark on YARN with external shuffle service".

A shuffle service also keeps the files when an executor goes away. The lesson on the Spark execution model showed that lost shuffle files send a stage back to work. On Kubernetes, the Spark 4.1 docs list the external shuffle service under "Future Work". A remote shuffle service, such as Apache Celeborn, keeps the shuffle data on servers of its own, outside each executor.

Next action: do the box below on paper, and then read its answer."""

def svc_panel(merged):
    def draw(s, x, y):
        for i in range(4):
            s.card(x + 4 + i * 80, y + 4, 72, 34, f"map {i}", "mint")
            s.line(x + 40 + i * 80, y + 42, 160 + x + (i - 1.5) * 30, y + 70, "ln", True)
        if merged:
            s.card(x + 60, y + 74, 200, 46, "shuffle service", "acc", sub="1 merged file")
        else:
            s.card(x + 60, y + 74, 200, 46, "shuffle service", "stone", sub="4 small blocks")
        s.line(x + 160, y + 124, x + 160, y + 150, "ln", True)
        s.card(x + 80, y + 154, 160, 46, "reduce task 1", "mint", sub="1 large read" if merged else "4 small reads")
    return draw

L1 = ("Two versions of one shuffle. In the plain shuffle, the shuffle service holds 4 small blocks from 4 map tasks, and "
      "reduce task 1 makes 4 small reads. In push-based shuffle, the service appends the 4 blocks into 1 merged file, and "
      "reduce task 1 makes 1 large read.")
FIG1 = figure(
    "Push-based shuffle turns small reads into one",
    "The blocks of one reduce task, in the plain shuffle and in push-based shuffle.",
    compare(L1, 204, ("Plain shuffle", svc_panel(False)), ("Push-based shuffle", svc_panel(True))),
    compare(L1, 204, ("Plain shuffle", svc_panel(False)), ("Push-based shuffle", svc_panel(True)), wide=False),
    "After the Magnet paper (VLDB 2020) and the push-based shuffle section of the Spark 4.1 config docs. Not measured on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """Each shuffle has a partitioner: the rule that gives a row its partition. `explain()` names it in the `Exchange` line. Choose the operation for the rule that you need.

`PartitioningDemo` runs five operations on the 1,000,000 payments. On the test Mac, three runs gave the same rows in each partition:

| Operation | Plan line | Rows in each partition |
|---|---|---|
| `repartition(4, col("merchant_id"))` | `hashpartitioning(merchant_id, 4)` | 250,101, 265,871, 228,299, 255,729 |
| `orderBy("amount_cents")` | `rangepartitioning(amount_cents ASC NULLS FIRST, 4)` | 250,480, 251,741, 250,855, 246,924 |
| `repartition(4)` | `RoundRobinPartitioning(4)` | 250,000 each |
| `coalesce(2)` | `Coalesce 2`, no `Exchange` | 500,000 each |

Hash partitioning puts equal keys in one partition, which `groupBy`, a join and `repartition(n, col)` need. The sizes follow the keys. One merchant with a third of the payments makes one huge partition: that is skew, the subject of the lesson on the optimizer and skew.

Range partitioning gives each partition one stretch of keys: partition 0 held the amounts 100 to 67,180. Sort each partition, read them in order, and the full table is sorted. Spark does not know where to cut, so it first samples the data in a separate job. That is why `orderBy` ran 2 jobs.

Round robin deals the rows out like cards: exactly 250,000 each. It evens out lopsided partitions, but it cannot help a `groupBy`, because a key lands anywhere.

`coalesce(n)` moves no row to a shuffle file. It merges neighbouring partitions in place, so it can only lower their number. It is narrow, so it runs inside the stage before it: the stage of `coalesce(2)` ran 2 tasks in place of 4. So `heavy.coalesce(1).write()` runs the heavy work in one task. `repartition(1)` keeps the heavy stage wide and runs only the last step alone.

Next action: run `PartitioningDemo`, and predict which operation runs two jobs."""

# ------------------------------------------------------------------ part 4
S3 = """Set `spark.sql.shuffle.partitions` for the size of the data, or start high and let adaptive query execution (AQE) merge the partitions. The default is 200 for any data.

The number of shuffle partitions is also the number of reduce tasks of a join or a `groupBy`. `ShufflePartitionsDemo` adds up the 1,000,000 payments for each merchant with three values, with AQE off. Each map task first adds up its own rows for each merchant: the partial sums of the combiner in MapReduce. So each run moves the same 2,000 rows: 500 merchants from each of 4 map tasks.

The best of three tries, in three runs on the test Mac:

- 4 partitions: 53 to 67 ms.
- 200 partitions: 207 to 246 ms.
- 2,000 partitions: 673 to 839 ms.
- 2,000 partitions with AQE on: 49 to 53 ms, with 1 reduce task.

Why is the same data slower with more tasks? Each reduce task costs a start. It fetches one block from each map task, also a block with one row. So 2,000 reduce tasks and 4 map tasks make 8,000 fetches for 2,000 rows. The bytes grow too, because each block is compressed alone: 20,633 bytes with 4 partitions, 116,064 with 2,000.

Too few partitions cost memory on big data. A shuffle of 500 GB into 200 partitions gives each reduce task 2.5 GB to sort or add up. A task that does not fit in its memory spills sorted pieces to disk, or fails. The same 500 GB in partitions of 64 MiB needs about 7,800 of them.

AQE reads the real size of each shuffle partition when the map tasks are done, and it merges small neighbours. Its target is `spark.sql.adaptive.advisoryPartitionSizeInBytes`, which printed 67108864b on the test Mac. The Spark docs say: set "a large enough initial number of shuffle partitions", and AQE picks the final number. AQE merges partitions here. It splits a partition only for a skewed join.

Next action: run `ShufflePartitionsDemo`, and predict the slowest line."""

FIG3 = figure(
    "2,000 reduce tasks take 16 times as long as 4",
    "The best of three tries of one `groupBy` over 1,000,000 payments, in milliseconds. Each run shuffles the same 2,000 rows.",
    bars([("4 partitions", 53, "53 ms", "mint"), ("200 partitions", 234, "234 ms", "mint"),
          ("2,000 partitions", 839, "839 ms", "mint"), ("2,000 + AQE", 49, "49 ms", "sky")], 839,
         "Bars: 4 partitions 53 ms, 200 partitions 234 ms, 2,000 partitions 839 ms, 2,000 partitions with AQE 49 ms.", 2),
    bars([("4 partitions", 53, "53 ms", "mint"), ("200 partitions", 234, "234 ms", "mint"),
          ("2,000 partitions", 839, "839 ms", "mint"), ("2,000 + AQE", 49, "49 ms", "sky")], 839,
         "Bars: 4 partitions 53 ms, 200 partitions 234 ms, 2,000 partitions 839 ms, with AQE 49 ms.", 2, wide=False),
    "Third of three runs on the test Mac. The range in three runs for 2,000 partitions was 673 to 839 ms. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 5 (the video "shuffle-join" sits here)
S4 = """If one side of a join is small, copy it to each executor, and the big side does not move. If both sides are big, shuffle both sides by the key.

A join matches the rows of two tables that share a key. `payments.join(merchants, "merchant_id")` gives each payment the row of its merchant. Merchant 42 has payments in each partition, and its own row in one partition of the merchants table. One task must hold both.

The sort-merge join shuffles both sides by `merchant_id` into the same N partitions. So merchant 42 lands in the same partition number on both sides. Each reduce task sorts the two sides by the key and walks them together. It works at any size, because a sort can spill to disk. In `JoinDemo` on the test Mac, it shuffled 1,001,000 records, 9,420,702 bytes. They are the payments, the merchants and 500 partial sums after the join.

The broadcast hash join leaves the payments where they are. The driver collects the 500 merchants and sends a copy to each executor. Each task builds a hash table from the copy and streams its own payments through it. The plan shows a `BroadcastExchange` under a `BroadcastHashJoin`. It shuffled only 2,000 records: the partial sums of the `groupBy` after the join.

The best of three tries, in three runs: sort-merge 167 to 233 ms, broadcast with a hint 59 to 62 ms. A shuffled hash join, with the hint `SHUFFLE_HASH`, shuffles like the sort-merge join but skips the sort: 120 to 137 ms.

Spark broadcasts on its own when its size estimate of one side is below `spark.sql.autoBroadcastJoinThreshold`, which printed 10485760b on the test Mac. After a filter, Spark frequently keeps the estimate of the full table. Then it plans a sort-merge join for a side that fits easily. If you know that a side is small, say so: `payments.join(broadcast(merchants), "merchant_id")`.

The limit: a full copy of the broadcast table passes through the driver and lands in the memory of each executor. A table of 2 GB to 100 executors is 200 GB of copies. Keep a broadcast to tens of megabytes.

Next action: run `JoinDemo`, and count the `Exchange` lines of each case before you read the shuffle numbers."""

def join_panel(bc):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 140, 46, "payments", "peach", sub="1,000,000 rows")
        s.card(x + 170, y + 4, 140, 46, "merchants", "lilac", sub="500 rows")
        if bc:
            s.line(x + 80, y + 54, x + 80, y + 150, "ln", True)
            s.card(x + 170, y + 78, 140, 46, "Broadcast", "acc", sub="a copy to each")
        else:
            s.card(x + 10, y + 78, 140, 46, "Exchange", "stone", sub="1,000,000 moved")
            s.card(x + 170, y + 78, 140, 46, "Exchange", "stone", sub="500 moved")
            s.line(x + 80, y + 54, x + 80, y + 74, "ln", True)
            s.line(x + 80, y + 128, x + 80, y + 150, "ln", True)
        s.line(x + 240, y + 54, x + 240, y + 74, "ln", True)
        s.line(x + 240, y + 128, x + 240, y + 150, "ln", True)
        s.card(x + 10, y + 154, 300, 46, "join task", "mint", sub="hash table of merchants" if bc else "sort both, then merge")
    return draw

L4 = ("Two versions of one join. In the sort-merge join, an Exchange moves the 1,000,000 payments and another moves the "
      "500 merchants to the join tasks, which sort both sides and merge. In the broadcast hash join, the payments go "
      "straight to the join task, and only the merchants move, as a copy to each executor.")
FIG4 = figure(
    "A broadcast moves 500 rows, and no payment",
    "What moves in one join of `JoinDemo`, from the top to the bottom.",
    compare(L4, 204, ("Sort-merge join", join_panel(False)), ("Broadcast hash join", join_panel(True))),
    compare(L4, 204, ("Sort-merge join", join_panel(False)), ("Broadcast hash join", join_panel(True)), wide=False),
    "From the plans of `JoinDemo` on the test Mac: sort-merge shuffled 1,001,000 records, broadcast 2,000 (the sums after the join).")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-07",
 "format": 2,
 "title": "The shuffle, partitioning and joins",
 "minutes": 0,
 "goal": "By the end, you can say what a shuffle writes to disk and fetches, and choose a partitioner and a number of partitions. You can also read a join plan and see if it moves the big table or copies the small one.",
 "before": [
  {"id": "batch-06", "idea": "A wide step needs a shuffle, the `Exchange` of a plan, and the shuffle ends a stage."},
  {"id": "batch-03", "idea": "A MapReduce combiner adds up the rows of each key inside a map task, so the shuffle moves partial sums and not each row."}
 ],
 "warmup": {
  "q": "A job joins 1,000,000 payments with a table of 500 merchants, and Spark plans a sort-merge join. How many records does the job write to shuffle files?",
  "options": ["500: only the merchants move", "2,000: the partial sums after the join", "1,001,000: both tables and the sums", "0: a join needs no shuffle"],
  "answer": 2,
  "why": "On the test Mac, `JoinDemo` with broadcasting turned off wrote 1,001,000 records. They are each payment, each merchant, and 500 partial sums after the join. A sort-merge join shuffles both sides by the key, whatever the size of the small side. The broadcast join of the same query wrote only the 2,000 partial sums."
 },
 "sections": [
  {"h": "What a shuffle writes and fetches", "body": S0, "figure": FIG0,
   "refs": [{"title": "Spark 4.1: RDD programming guide, shuffle operations", "url": SPARK + "rdd-programming-guide.html", "kind": "docs"}],
   "try": {"title": "Find the shuffle files on disk", "minutes": 3,
    "steps": ["From the `labs` folder, run `ShuffleFilesDemo`. It lists the files that the map tasks left on disk.",
              "Before you read the output, write the number of `.data` files and the bytes of one `.index` file.",
              "From the offsets, work out the bytes that reduce task 2 fetched from map task 0."],
    "code": kt(f"{D}/ShuffleFilesDemo.kt", "sfz.batch.l07.demo.ShuffleFilesDemoKt"),
    "expect": "```text\nstage 0: 4 tasks, shuffle write 1,000,000 records / 13,680,787 bytes, shuffle read 0 bytes\nstage 1: 4 tasks, shuffle write 0 records / 0 bytes, shuffle read 13,680,787 bytes\nfiles in spark.local.dir (blockmgr-.../xx/):\n  shuffle_0_0_0.data        3,421,874 bytes\n  shuffle_0_0_0.index              40 bytes\n  shuffle_0_1_0.data        3,420,232 bytes\n  shuffle_0_1_0.index              40 bytes\n  shuffle_0_2_0.data        3,419,284 bytes\n  shuffle_0_2_0.index              40 bytes\n  shuffle_0_3_0.data        3,419,397 bytes\n  shuffle_0_3_0.index              40 bytes\nshuffle_0_0_0.index: offsets [0, 856322, 1767340, 2547897, 3421874]\n  so reduce task r fetches bytes offsets[r] until offsets[r + 1] of shuffle_0_0_0.data\n```\n\n`shuffle_0_2_0` is shuffle 0, map task 2. The last offset is the size of the data file. Reduce task 2 fetched bytes 1,767,340 to 2,547,897 of the file of map task 0: 780,557 bytes. The three runs on the test Mac printed the same numbers."}},
  {"h": "Small blocks, and two fixes", "body": S1, "figure": FIG1,
   "refs": [{"title": "Shen et al.: Magnet, push-based shuffle service (VLDB 2020)", "url": MAGNET, "kind": "read"},
            {"title": "Spark 4.1: Configuration, push-based shuffle", "url": SPARK + "configuration.html", "kind": "docs"},
            {"title": "Spark 4.1: Running on Kubernetes, future work", "url": SPARK + "running-on-kubernetes.html", "kind": "docs"}],
   "try": {"title": "Size the blocks of a shuffle", "minutes": 3,
    "steps": ["A shuffle has 150 GB of map output from 1,000 map tasks. Write the output of one map task.",
              "Write the size of one block for R = 150, R = 1,500 and R = 15,000.",
              "Write the number of blocks that the reduce side fetches for R = 15,000."],
    "expect": "One map task writes 150 MB. A block is 150 MB divided by R: about 1,000 KB, 100 KB and 10 KB. With R = 15,000, the reduce side fetches 1,000 times 15,000 blocks: 15,000,000. The Magnet paper gives the same three block sizes for this case."}},
  {"h": "Hash, range or round robin", "body": S2,
   "no_figure": "The part compares four operations on the same four properties (plan line, rule, rows in each partition, shuffle). That is a table, and the body gives it.",
   "refs": [{"title": "Spark 4.1: Performance tuning, repartition and coalesce hints", "url": SPARK + "sql-performance-tuning.html", "kind": "docs"}],
   "try": {"title": "Cut a million rows five ways", "minutes": 4,
    "steps": ["From the `labs` folder, run `PartitioningDemo`. For five operations, it prints the plan line, the jobs and the rows.",
              "Before you read the output, predict which operation runs two jobs, and which has no `Exchange`.",
              "Read the line of `coalesce(2)`. Write how many tasks its stage ran, and why that matters before a heavy join."],
    "code": kt(f"{D}/PartitioningDemo.kt", "sfz.batch.l07.demo.PartitioningDemoKt"),
    "expect": "```text\ngroupBy(merchant_id).count()\n  plan:  Exchange hashpartitioning(merchant_id, 4), ENSURE_REQUIREMENTS\n  ran:   1 job(s), tasks per stage [4, 4]\n  rows per partition: [125, 133, 114, 128]\norderBy(amount_cents)\n  plan:  Exchange rangepartitioning(amount_cents ASC NULLS FIRST, 4), ENSURE_REQUIREMENTS\n  ran:   2 job(s), tasks per stage [4, 4, 4]\n  rows per partition: [250,480, 251,741, 250,855, 246,924]\n  amounts per partition: [100..67180, 67181..123255, 123256..185571, 185572..250099]\nrepartition(4)\n  plan:  Exchange RoundRobinPartitioning(4), REPARTITION_BY_NUM\n  ran:   1 job(s), tasks per stage [4, 4]\n  rows per partition: [250,000, 250,000, 250,000, 250,000]\nrepartition(4, merchant_id)\n  plan:  Exchange hashpartitioning(merchant_id, 4), REPARTITION_BY_NUM\n  ran:   1 job(s), tasks per stage [4, 4]\n  rows per partition: [250,101, 265,871, 228,299, 255,729]\ncoalesce(2)\n  plan:  Coalesce 2\n  ran:   1 job(s), tasks per stage [2]\n  rows per partition: [500,000, 500,000]\n```\n\nThe `groupBy` partitions hold merchants, not payments: 500 merchants in 4 groups of 114 to 133. The first job of `orderBy` is the sample. `coalesce(2)` ran one stage of 2 tasks, so the work before it, the making of the payments, ran in 2 tasks too."}},
  {"h": "How many shuffle partitions", "body": S3, "figure": FIG3,
   "refs": [{"title": "Spark 4.1: Performance tuning, coalescing post-shuffle partitions", "url": SPARK + "sql-performance-tuning.html", "kind": "docs"}],
   "try": {"title": "One groupBy with 4, 200 and 2,000", "minutes": 3,
    "steps": ["From the `labs` folder, run `ShufflePartitionsDemo`. It runs one `groupBy` with three settings, then with AQE on.",
              "Before you read the output, predict the slowest line, and how many reduce tasks AQE keeps of 2,000."],
    "code": kt(f"{D}/ShufflePartitionsDemo.kt", "sfz.batch.l07.demo.ShufflePartitionsDemoKt"),
    "expect": "```text\nshuffle.partitions=4     AQE off -> tasks per stage [4, 4]     shuffled 2,000 rows (20,633 bytes), best of 3:   53 ms\nshuffle.partitions=200   AQE off -> tasks per stage [4, 200]   shuffled 2,000 rows (62,436 bytes), best of 3:  234 ms\nshuffle.partitions=2000  AQE off -> tasks per stage [4, 2000]  shuffled 2,000 rows (116,064 bytes), best of 3:  839 ms\nshuffle.partitions=2000  AQE on  -> tasks per stage [4, 1]     shuffled 2,000 rows (116,064 bytes), best of 3:   49 ms\n```\n\nThe map stage always runs 4 tasks and writes 2,000 rows. Only the reduce side changes. AQE did not change what the map side wrote: it changed how many tasks read it. The times change with the load of the computer, so compare the lines with each other."}},
  {"h": "Move both sides, or copy the small one", "body": S4, "figure": FIG4,
   "refs": [{"title": "Spark 4.1: Performance tuning, join strategy hints and broadcast threshold", "url": SPARK + "sql-performance-tuning.html", "kind": "docs"}],
   "try": {"title": "Join the payments four ways", "minutes": 5,
    "steps": ["From the `labs` folder, run `JoinDemo`. It runs one join with the default, no broadcast, `SHUFFLE_HASH`, and `broadcast()`.",
              "For each case, find the join line and count the `Exchange` lines before you read the shuffle numbers.",
              "The sort-merge join wrote 1,001,000 records. Write which parts of the job wrote them."],
    "code": kt(f"{D}/JoinDemo.kt", "sfz.batch.l07.demo.JoinDemoKt"),
    "expect": "```text\nbroadcast (default, merchants < 10 MB)\n  Exchange hashpartitioning(merchant_name, 4), ENSURE_REQUIREMENTS\n  *(2) BroadcastHashJoin [merchant_id], [merchant_id], Inner, BuildRight, false\n  BroadcastExchange HashedRelationBroadcastMode(List(cast(input[0, int, false] as bigint)),false)\n  ran: 2 job(s), tasks per stage [2, 4, 4], shuffle wrote 2,000 records (26,701 bytes), best of 3: 112 ms\nsort-merge (broadcasting turned off)\n  Exchange hashpartitioning(merchant_name, 4), ENSURE_REQUIREMENTS\n  *(5) SortMergeJoin [merchant_id], [merchant_id], Inner\n  Exchange hashpartitioning(merchant_id, 4), ENSURE_REQUIREMENTS\n  Exchange hashpartitioning(merchant_id, 4), ENSURE_REQUIREMENTS\n  ran: 1 job(s), tasks per stage [2, 4, 4, 4], shuffle wrote 1,001,000 records (9,420,702 bytes), best of 3: 167 ms\nshuffled hash (SHUFFLE_HASH hint)\n  Exchange hashpartitioning(merchant_name, 4), ENSURE_REQUIREMENTS\n  *(3) ShuffledHashJoin [merchant_id], [merchant_id], Inner, BuildRight\n  Exchange hashpartitioning(merchant_id, 4), ENSURE_REQUIREMENTS\n  Exchange hashpartitioning(merchant_id, 4), ENSURE_REQUIREMENTS\n  ran: 1 job(s), tasks per stage [2, 4, 4, 4], shuffle wrote 1,001,000 records (9,421,063 bytes), best of 3: 137 ms\nbroadcast hint, threshold still off\n  Exchange hashpartitioning(merchant_name, 4), ENSURE_REQUIREMENTS\n  *(2) BroadcastHashJoin [merchant_id], [merchant_id], Inner, BuildRight, false\n  BroadcastExchange HashedRelationBroadcastMode(List(cast(input[0, int, false] as bigint)),false)\n  ran: 2 job(s), tasks per stage [2, 4, 4], shuffle wrote 2,000 records (26,701 bytes), best of 3: 62 ms\n```\n\n`BuildRight` means that the merchants became the hash table. The extra job of 2 tasks in each broadcast case collects the merchants in the driver. The sort-merge join wrote the 1,000,000 payments, the 500 merchants and 500 partial sums after the join. The first case runs first and also pays for the warm-up of the JVM, so do not compare it with the last case."}}
 ],
 "analogy": "Picture the receipts of the day in a shop with four tills. For the totals of each product group, each cashier sorts the receipts of the till into labelled trays, one tray for each accountant. When each till is done, each accountant collects one tray from each till: that is the shuffle, with a tray as a block. Trays by product group are hash partitions. Trays by amount, such as 0 to 50 and 50 to 100, are range partitions.\n\nNow each receipt needs the category of its product from the price list. You can sort the price list into the trays too: a sort-merge join. Or you give each cashier a photocopy of the one-page list: a broadcast join, and no receipt moves. The picture breaks with a big list: a photocopy of a phone book for each cashier costs more than the trays.",
 "in_your_world": "You meet the shuffle in each slow Spark job. In the SQL tab of the Spark UI, find the join operators: a `SortMergeJoin` with an `Exchange` under the big table moves all of it. A nightly job that writes 200 small files per folder has the default of 200 shuffle partitions in front of its write. A job on Kubernetes that loses executors runs its map stages again, because no shuffle service keeps the files.",
 "mistake": "The usual mistake is a sort-merge join for a small side that Spark misjudged after a filter. The plan shows an `Exchange` under the big table, and the job shuffles each row of it on each run. No error shows it. Read the plan of each slow join. If one side is small, count its rows, and add `broadcast()` to it.",
 "compare": {
  "title": "The join part of the plan: sort-merge or broadcast",
  "a": {"label": "SortMergeJoin: both tables move", "lang": "text",
        "src": "*(5) SortMergeJoin [merchant_id], [merchant_id], Inner\n:- Sort [merchant_id ASC NULLS FIRST]\n:  +- Exchange hashpartitioning(merchant_id, 4)    <- each payment\n+- Sort [merchant_id ASC NULLS FIRST]\n   +- Exchange hashpartitioning(merchant_id, 4)    <- each merchant"},
  "b": {"label": "BroadcastHashJoin: the payments stay", "lang": "text",
        "src": "*(2) BroadcastHashJoin [merchant_id], [merchant_id], Inner, BuildRight, false\n:- payments                                        <- no Exchange: read in place\n+- BroadcastExchange HashedRelationBroadcastMode(...)  <- 500 merchants, to each executor"},
  "note": "Both plans join the same rows. They are the join lines of the first two cases of `JoinDemo`, cut down. Read a plan from the bottom up. On the left, each table has its own `Exchange` and `Sort`. On the right, the payments side has no `Exchange`, and only the merchants move. When a join is slow, look first at what is under the big table."
 },
 "worked": {
  "title": "Fix a slow hourly report",
  "steps": [
   {"say": "An hourly report joins the payments of the hour with the active merchants and adds up the amounts of each merchant category. The numbers of this example are made up. Start with the plan.", "lang": "kotlin",
    "code": "val active = merchants.where(col(\"status\").equalTo(\"ACTIVE\"))\nval hourly = payments.join(active, \"merchant_id\").groupBy(\"mcc\").agg(sum(\"amount_cents\"))\nhourly.explain()\n// SortMergeJoin [merchant_id], [merchant_id], Inner\n// :- Sort ... +- Exchange hashpartitioning(merchant_id, 200)   <- each payment moves"},
   {"say": "Count the small side. After the filter, the estimate of Spark kept the size of the full table.", "lang": "kotlin",
    "code": "active.count()   // 48,000 rows: a few MB, well under 10 MB"},
   {"say": "Tell Spark what you know. The hint makes the active merchants the side that each executor gets as a copy.", "lang": "kotlin",
    "code": "val hourly = payments\n    .join(broadcast(active), \"merchant_id\")       // BroadcastHashJoin, no Exchange on payments\n    .groupBy(\"mcc\").agg(sum(\"amount_cents\"))     // one shuffle of partial sums"},
   {"say": "Check the plan again: no `Exchange` under the payments, one `BroadcastExchange` under the merchants. Then set a test that fails if the plan goes back to a sort-merge join.", "lang": "kotlin",
    "code": "assert(\"BroadcastHashJoin\" in hourly.queryExecution().executedPlan().toString())"}
  ]
 },
 "lab": {
  "title": "Measure the shuffle, then fix a slow join",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l07/ShuffleMeter.kt", f"{lab}/main/kotlin/sfz/batch/l07/Joins.kt", f"{lab}/main/kotlin/sfz/batch/l07/Layout.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 tests failed. The tests turn AQE and automatic broadcasts off.",
   "Write `ShuffleMeter.onTaskEnd`: add the shuffle write and read metrics of each task to the four counters.",
   "Fix `Joins.enrich`, so that its plan is a `BroadcastHashJoin` with no `Exchange`.",
   "Write `Layout.fewer`, `even` and `byKey`: one with no shuffle, one with equal partitions, one by key.",
   "Run the tests again until all 8 pass."
  ],
  "hints": [
   "`taskEnd.taskMetrics()` can be null for a failed task: return early then.",
   "`org.apache.spark.sql.functions.broadcast(merchants)` marks a DataFrame for a copy to each executor.",
   "`coalesce(n)`, `repartition(n)` and `repartition(n, col(key))`."
  ],
  "done_when": "All 8 tests in `ShuffleTest` pass."
 },
 "drill": {
  "title": "Pick the join and the partitioning",
  "minutes": 4,
  "prompt": "Close the lab. Write the Kotlin for three jobs. Join 2 billion payments with 3,000 currencies, with no payment shuffled. Write one filtered day as about 10 files, with no shuffle. Cut a lopsided DataFrame into 64 equal partitions.",
  "answer": {"lang": "kotlin", "src": "// 1. broadcast the small side: BroadcastHashJoin + BroadcastExchange, no Exchange on payments\nval priced = payments.join(broadcast(currencies), \"currency\")\n\n// 2. merge partitions in place: \"Coalesce 10\", no Exchange (cheap only if the stage before it is cheap)\nday.where(col(\"status\").equalTo(\"CAPTURED\")).coalesce(10).write().parquet(out)\n\n// 3. deal the rows out evenly: Exchange RoundRobinPartitioning(64)\nval even = lopsided.repartition(64)\n"}
 },
 "recap": [
  "Each map task writes a data file of R blocks and an index, and each reduce task fetches its block from each file.",
  "More reduce tasks make smaller blocks, and push-based shuffle or a remote shuffle service merges or keeps them.",
  "Hash partitioning puts equal keys together, range partitioning sorts with a sample job, round robin evens out, and `coalesce` merges with no shuffle.",
  "The shuffle partitions set the reduce tasks: too many cost time, too few cost memory, and AQE merges from a high start.",
  "A sort-merge join shuffles both sides, and a broadcast hash join copies the small side and moves no row of the big one."
 ],
 "quiz": [
  {"q": "A job runs a slow function of your own over 2 TB and ends with `.coalesce(1).write().parquet(out)`, for one output file. It takes hours, and Spark shows one busy task. Why?",
   "options": ["`coalesce(1)` shuffles all 2 TB to one executor", "Writing one big file to cloud storage is slow",
               "`coalesce` is narrow, so the full last stage ran as one task", "The driver writes the output file itself"],
   "answer": 2,
   "why": "`coalesce` starts no stage. It runs inside the stage before it, so that stage, with the slow function, runs as one task. `repartition(1)` adds a shuffle: the stage with the function keeps its tasks, and only the write runs alone.",
   "from": "batch-06"},
  {"q": "`groupBy(merchant_id).agg(sum(amount_cents))` reads 8 input partitions, and each holds payments of all 1,000 merchants. How many rows go to shuffle files?",
   "options": ["1,000", "8,000", "8", "Each payment"],
   "answer": 1,
   "why": "Each map task adds up its own rows first, the partial sums of the combiner. So each of the 8 map tasks writes one row for each merchant: 8,000. In `ShufflePartitionsDemo`, 4 map tasks and 500 merchants gave 2,000 rows."},
  {"q": "Two tables of 2 TB and 3 TB share the key `payment_id`. You join them. Which join fits?",
   "options": ["A sort-merge join that shuffles both tables", "A broadcast hash join that copies the 3 TB table",
               "A broadcast hash join with a hint on the 2 TB table", "A cross join, then a filter on the key"],
   "answer": 0,
   "why": "Neither side is small enough to copy to each executor. A sort-merge join shuffles both sides by the key and can spill its sort to disk, so it works at any size."},
  {"q": "A `groupBy` over a small table runs with the default 200 shuffle partitions and AQE off. Most reduce tasks get one row. What do you change?",
   "options": ["Set `spark.sql.shuffle.partitions` to 2,000", "Switch AQE on, so that it merges the small partitions",
               "Add `coalesce(1)` before the `groupBy`", "Add a broadcast hint to the table"],
   "answer": 1,
   "why": "With AQE on, Spark reads the real size of each shuffle partition and merges small neighbours. In `ShufflePartitionsDemo`, 2,000 partitions became 1 reduce task, and the run took 49 to 53 ms in place of 673 to 839 ms."},
  {"q": "On Kubernetes, an executor goes away after the map stage of a big shuffle. The reduce stage has not started. What happens?",
   "options": ["The reduce tasks read the files from the external shuffle service", "Nothing: the files have copies on two machines",
               "The map tasks of that executor run again, because its files are gone", "The job fails, because Kubernetes cannot retry"],
   "answer": 2,
   "why": "The Spark 4.1 docs list the external shuffle service for Kubernetes under future work. So the files are only on the disk of the executor, in one copy. The scheduler reruns the map tasks that wrote them. A remote shuffle service, such as Celeborn, keeps the files outside the executors."}
 ],
 "terms": [
  {"term": "Shuffle", "plain": "Moving each row to the task of its key: map tasks write files on their own disk, and reduce tasks fetch them."},
  {"term": "Shuffle file", "plain": "A data file of one map task with one block for each reduce task, and an index file with the offsets."},
  {"term": "Hash partitioning", "plain": "The partition of a row is hash(key) mod N, so equal keys land in one partition."},
  {"term": "Range partitioning", "plain": "Each partition holds one stretch of key values, chosen from a sample, so the partitions in order are sorted."},
  {"term": "coalesce", "plain": "Merging neighbouring partitions with no shuffle. It can only lower their number."},
  {"term": "Push-based shuffle", "plain": "Map tasks push their blocks to shuffle services, which merge the blocks of each reduce task into one file."},
  {"term": "Sort-merge join", "plain": "A join that shuffles both tables by the key, sorts each partition and walks the two sides together."},
  {"term": "Broadcast hash join", "plain": "A join that copies the small table to each executor as a hash table and joins the big table in place."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why `broadcast(merchants)` on one line made the hourly report much faster. Explain what Spark did before and after, in terms of shuffles.",
  "answer": "Before, Spark planned a sort-merge join, because its size estimate of the filtered merchants was over 10 MB. So it shuffled both tables by `merchant_id`: each map task wrote all its payments to shuffle files, and each reduce task fetched, sorted and merged them. After the hint, the driver collected the merchants and sent a copy to each executor. Each task built a hash table and joined its own payments in place, so no payment moved. This stays safe while the merchants stay small enough to copy to each executor."
 },
 "deeper": {
  "minutes": 10,
  "body": "The shuffle of batch Spark is a barrier: no reduce task starts before each map task has written its files. That keeps recovery simple, because a failed reduce task fetches again. It also means that the reduce side waits for the slowest map task.\n\nThe Magnet paper (VLDB 2020) gives the full design of push-based shuffle. The map tasks push their blocks on a best-effort basis, and the services merge them for each reduce partition. The reduce tasks read the merged files, and each original block that did not get merged. The Spark 4.1 config docs say that push-based shuffle helps long jobs with much shuffle data. It does not suit short jobs with little shuffle data.\n\nA storage-partitioned join skips the shuffle when both tables are already partitioned on the join key in storage. The Spark 4.1 performance tuning page names it Storage Partition Join, and the lesson on Iceberg tables shows how a table gets such a layout."
 },
 "sources": [
  {"title": "Spark 4.1: RDD programming guide, shuffle operations", "url": SPARK + "rdd-programming-guide.html"},
  {"title": "Spark 4.1: Performance tuning", "url": SPARK + "sql-performance-tuning.html"},
  {"title": "Spark 4.1: Configuration", "url": SPARK + "configuration.html"},
  {"title": "Shen et al.: Magnet, push-based shuffle service for large-scale data processing (VLDB 2020)", "url": MAGNET},
  {"title": "Spark 4.1: Running on Kubernetes", "url": SPARK + "running-on-kubernetes.html"}
 ]
}


def estimate(L, videos):
    words = sum(len(s["body"].split()) for s in L["sections"])
    tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
    m = words / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + videos
    return 5 * round(m / 5), words


L["minutes"], WORDS = estimate(L, 5.2)
# the stage: the lesson in five steps, at the top of the page (brief/gen/batch07_stage.py)
from batch07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, L["minutes"], "minutes,", WORDS, "words")
