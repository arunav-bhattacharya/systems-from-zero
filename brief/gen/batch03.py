"""Lesson batch-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch03.py

The running example: a log of payment events (`approved`, `declined`, `refunded`, ...) on three machines, counted by
word: the data of MapReduceTraceDemo and of the lab (labs/bigdata/src/main/kotlin/sfz/batch/l03/MapReduce.kt). Each
number and each output in the text comes from a run on the test Mac (Apple M2 Max, Spark 4.1.4 in local mode) or from
a source that the text names. The runs are listed in brief/retrofit/batch-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :bigdata:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l03/demo"
MR = "https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/"
HDFS = "https://hadoop.apache.org/docs/stable/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html"
S3A = "https://hadoop.apache.org/docs/stable/hadoop-aws/tools/hadoop-aws/index.html"

# ------------------------------------------------------------------ part 1
S0 = """Cut each file into big blocks, keep three copies of each block on different machines, and keep the list of blocks on one server. That is HDFS, the Hadoop Distributed File System, and Google's GFS before it.

Why blocks? A file larger than one disk then fits, and many machines read one file at the same time. Why copies? Machines die, and with hundreds of machines, a dead disk is a normal day. The HDFS architecture guide gives the parts:

- The NameNode keeps the metadata: each file, its blocks, and the machines that hold each block.
- The DataNodes store the blocks as plain files on their own disks, and send the NameNode a block report: the list of their blocks.
- A client asks the NameNode where the blocks are, and then reads the bytes from the DataNodes. User data never flows through the NameNode.

A typical block is 128 MB, and the default is three copies. The guide places them on purpose. One copy goes on the machine that writes, if it is a DataNode. The two others go on two machines in one other rack. So the loss of a machine, or of a full rack, loses no block.

Big blocks keep the metadata small: a file of 300 MB is 3 entries. But each file costs memory on the NameNode, so millions of small files hurt HDFS. The lesson on Hive comes back to that.

Spark still reads files this way. It cuts each file into input partitions of at most 128 MB (`spark.sql.files.maxPartitionBytes`), and runs one task for each partition. On the test Mac, `SplitsDemo` cut a 300 MB log into 3 partitions with the default, and into 9 partitions with 32 MB.

Next action: predict the partitions of 300 MB with 32 MB pieces, then run `SplitsDemo`."""


def blocks_wide():
    s = Svg(700, 150, "A file of 300 MB in three blocks: 128 MiB, 128 MiB and 30 MiB. Each block has three copies, and each "
                      "block is one task in Spark.")
    s.text(350, 18, "auth-log.txt, 300,000,002 bytes", "cap mute")
    x = 30
    for i, (t, hue, w) in enumerate([("block 1: 128 MiB", "lilac", 260), ("block 2: 128 MiB", "lilac", 260), ("30 MiB", "acc", 100)]):
        s.card(x, 32, w, 44, t, hue)
        s.text(x + w / 2, 100, "task " + str(i + 1), "lbl")
        s.text(x + w / 2, 120, "3 copies", "cap sm mute")
        x += w + 10
    return s.svg()


def blocks_phone():
    s = Svg(340, 196, "A file of 300 MB in three blocks: 128 MiB, 128 MiB and 30 MiB, each one task with three copies.")
    s.text(170, 16, "auth-log.txt, 300 MB", "cap mute")
    for i, (t, hue, w) in enumerate([("block 1: 128 MiB", "lilac", 200), ("block 2: 128 MiB", "lilac", 200), ("30 MiB", "acc", 60)]):
        y = 28 + i * 56
        s.card(32, y, max(w, 90), 44, t, hue)
        s.text(248, y + 19, "task " + str(i + 1), "lbl", "start")
        s.text(248, y + 36, "3 copies", "cap sm mute", "start")
    return s.svg()


FIG0 = figure(
    "A 300 MB file is three blocks: three tasks",
    "The log of `SplitsDemo` cut at 128 MiB. The width of a card is the size of its block.",
    blocks_wide(), blocks_phone(),
    "Sizes computed from the file size; Spark made 3 partitions. 128 MiB is 134,217,728 bytes. Three copies is the HDFS default.")

# ------------------------------------------------------------------ part 2 (the video "mapreduce" sits here)
S1 = """Send each key to one counting task, chosen by a hash of the key. Each machine computes the same task number alone, so all the values of one key meet in one place. That is the shuffle of MapReduce.

Jeff Dean and Sanjay Ghemawat of Google published MapReduce in 2004. You write two functions:

- Map takes one record and emits pairs of a key and a value. The line `approved declined approved` gives `(approved,1)`, `(declined,1)`, `(approved,1)`.
- Reduce takes one key with all its values and emits a result: `approved` with five 1s gives `approved=5`.

A master runs one map task for each block, on a machine that holds a copy. It runs R reduce tasks, the reducers. Between them is the shuffle:

1. Each map task splits its output into R parts with the rule `(key.hashCode() & Integer.MAX_VALUE) % R`, and writes the parts to its own disk.
2. Each reducer fetches its part from each map task over the network.
3. Each reducer sorts its pairs by key, calls reduce once for each key, and writes one output file.

The `&` clears the sign bit, because a hash code can be negative. The lab test uses `polygenelubricants`, whose hash code is the most negative `Int`.

`MapReduceTraceDemo` runs this on three lines and three reducers. Each `approved` from the map tasks A, B and C went to reducer 1, and reducer 1 alone wrote `approved=5`. The shuffle moved 9 records.

Failures are handled by running tasks again. Map output sits on the local disk, so a dead machine loses it, and its map tasks run again from a copy of the block. That works because map and reduce are deterministic. In the paper, Google killed 200 of 1,746 workers during a sort of 1 TB. The job ended in 933 seconds, 5% over the normal run.

Next action: run `MapReduceTraceDemo`, and find the reducer of each `approved`."""

FIG1 = figure(
    "Each approved goes to reducer 1",
    "The pairs of the key `approved` in `MapReduceTraceDemo`, from the top to the bottom.",
    sequence("Sequence: map A sends two (approved,1) pairs to reducer 1, map B sends two, and map C sends one. Reducer 1 "
             "sorts its pairs and writes approved=5.",
             [("Map A", "sky"), ("Map B", "sky"), ("Map C", "sky"), (("Reducer 1", "Reduce 1"), "mint")],
             [("call", 0, 3, "(approved,1) x2"), ("call", 1, 3, "(approved,1) x2"), ("call", 2, 3, "(approved,1)"),
              ("note", 3, ("sort, reduce", "reduce"), "acc", "approved=5")]),
    sequence("Sequence: maps A, B and C send each (approved,1) to reducer 1, which writes approved=5.",
             [("Map A", "sky"), ("Map B", "sky"), ("Map C", "sky"), (("Reducer 1", "Red. 1"), "mint")],
             [("call", 0, 3, "x2"), ("call", 1, 3, "x2"), ("call", 2, 3, "x1"),
              ("note", 3, "reduce", "acc", "approved=5")], wide=False),
    "Run on the test Mac. `declined` went to reducer 0 and `refunded` to reducer 2 in the same way: 9 records in all.")

# ------------------------------------------------------------------ part 3
S2 = """Let each map task count its own block first, and send totals in place of single pairs. That is a combiner: the reduce logic, run on the output of one map task before the shuffle.

With a combiner, map task A turns `(approved,1), (approved,1)` into `(approved,2)`. The reducer still adds the values; it gets fewer, larger numbers. On the three lines of the trace, the shuffle moved 7 records in place of 9.

The gain grows with repeated keys. The demo also does the arithmetic for 20 map tasks of 50,000 events each:

| Key | Records without combiner | Records with combiner |
|---|---|---|
| status (5 values) | 1,000,000 | 100 |
| payment id (unique) | 1,000,000 | 1,000,000 |

A key that occurs once in each task gains nothing.

A combiner is correct only when the result does not depend on the grouping or the order of the parts. Sum, count, minimum and maximum pass. Average fails.

Map task 1 sees two payments of a shop, 1,000 and 3,000 cents, and averages them to 2,000. Task 2 sees one payment of 10,000. The average of the averages is 6,000, but the true average is 4,667. Hadoop can also run a combiner zero, one or many times, so the result must not depend on the count of runs.

So carry the parts of the result. For an average, carry the sum and the count, and divide one time at the end. Spark does this alone: its plan has `partial_avg` before the shuffle.

Next action: run the trace with `-Pargs=combine`, and compare the `shuffled` line with the run before."""

ROWS2 = [("status, no combiner", 1_000_000, "1,000,000", "peach"), ("status, combiner", 100, "100", "mint"),
         ("payment id, no combiner", 1_000_000, "1,000,000", "peach"), ("payment id, combiner", 1_000_000, "1,000,000", "mint")]
L2 = ("Bar chart of the records that the shuffle moves for 20 map tasks of 50,000 events: by status without a combiner "
      "1,000,000, with a combiner 100; by payment id 1,000,000 with and without. The bar of payment id with a combiner has the accent.")
FIG2 = figure(
    "Unique payment ids gain nothing from a combiner",
    "Records that cross the shuffle for 20 map tasks of 50,000 events each.",
    bars(ROWS2, 1_000_000, L2, 3), bars(ROWS2, 1_000_000, L2, 3, wide=False),
    "`MapReduceTraceDemo -Pargs=combine` on the test Mac. A unique key, such as a payment id, gives the combiner nothing to add.")

# ------------------------------------------------------------------ part 4
S3 = """Keep the data between steps in memory, and rebuild a lost piece from the steps that made it. That is the answer of Spark to the cost of MapReduce, and most other ideas of MapReduce stayed.

MapReduce wrote each job's output to HDFS, in three copies. A report of five chained jobs wrote its data in between to HDFS five times and read it back. A machine-learning algorithm with 20 passes over the data ran as 20 jobs. The RDD paper of Spark (NSDI 2012) keeps the data in memory between steps. When a machine dies, Spark computes the lost partitions again from their lineage, the chain of steps that made them.

`SparkWordCountDemo` counts the three lines of the trace with the DataFrame API and prints the physical plan:

```text
+- HashAggregate(keys=[word#6], functions=[count(1)])
   +- Exchange hashpartitioning(word#6, 4), ENSURE_REQUIREMENTS, [plan_id=15]
      +- HashAggregate(keys=[word#6], functions=[partial_count(1)])
         +- Generate explode(split(value#1,  , -1)), false, [word#6]
            +- LocalTableScan [value#1]
```

Read it from the bottom up:

1. `Generate explode(split(...))` is the map: one row for each word.
2. `partial_count` is the combiner, on each partition.
3. `Exchange hashpartitioning(word#6, 4)` is the shuffle, with R = 4.
4. The top `HashAggregate` with `count` is the reduce.

| MapReduce idea | In Spark 4 |
|---|---|
| One task for each block | One task for each input partition |
| hash(key) mod R | `Exchange hashpartitioning` |
| Combiner | `partial_count`, `partial_avg` |
| Map output on the local disk | Shuffle files on the local disk |
| Run a deterministic task again | Recompute from lineage |

The local disk row matters. The Spark guide says that a shuffle writes many intermediate files on disk.

Next action: run `SparkWordCountDemo`, and mark the four steps in its plan."""

NF3 = ("The plan is code, and the text reads it line by line; the mapping of ideas is a table of five rows with the same "
       "two properties. A drawing adds no relation that the code block and the table do not show.")

# ------------------------------------------------------------------ part 5
S4 = """Keep the files in an object store such as Amazon S3, and do not count on a rename. The Lakehouse paper (CIDR 2021) says that from 2015, S3, ADLS and GCS started to replace HDFS, for durability and low cost. But an object store is not a file system.

An object store keeps objects, blobs of bytes that do not change after the write, under keys such as `payments/dt=2026-11-07/part-00000.parquet`. Storage and computers are separate: you pay for bytes, and you rent machines by the hour. Nobody runs a NameNode, and data locality is gone. The lesson on growing past one machine calls this the separation of storage and compute.

The documentation of S3 and of the Hadoop S3A connector gives the gaps:

- There are no folders, only keys with the same prefix. `ListObjectsV2` returns at most 1,000 keys for each request.
- S3A fakes a directory rename. It copies each object to a new key, so the time grows with the number of files.
- The S3A guide says that a directory rename is not atomic, and that it can fail partway. A commit by rename is not safe.

Some gaps closed. Since December 2020, S3 is strongly consistent: after a write, each read and each list sees it. In June 2025, S3 Express One Zone, a separate storage class, got `RenameObject`, an atomic rename of one object. S3 Standard still has no atomic directory rename.

So the old commit of Hadoop breaks. A job writes to `out/_temporary/` and renames it to `out/`. On S3 Standard, a reader of `out/` during the rename sees some files and not others.

Modern table formats keep their own list of the files of a table, so nobody lists. They publish a change with one atomic write, so nobody renames. The lessons on table formats build that.

Next action: write which jobs of your team still commit output by a rename."""


def commit(s3):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 120, 30, "_temporary/", "stone")
        names = ["part-0 copied", "part-1 copying", "part-2 waits"] if s3 else ["part-0 in out/", "part-1 in out/", "part-2 in out/"]
        for i, t in enumerate(names):
            s.card(x + 170, y + i * 36, 140, 30, t, "acc" if (s3 and i == 1) else ("lilac" if s3 else "mint"))
            s.line(x + 134, y + 19, x + 166, y + 15 + i * 36, "ln", True)
        s.text(x + 70, y + 64, "one copy each" if s3 else "one atomic rename", "cap sm mute")
    return draw


L4 = ("Two versions of the commit of out/_temporary to out. In HDFS, one atomic rename puts all three parts in out/ at once. In S3 "
      "Standard, S3A copies each part on its own: part-0 is copied, part-1 is in the middle of its copy, and part-2 waits.")
FIG4 = figure(
    "On S3, the rename copies one file at a time",
    "The commit of `out/_temporary/` to `out/`, in the middle of the commit.",
    compare(L4, 110, ("HDFS", commit(False)), ("S3 Standard via S3A", commit(True))),
    compare(L4, 110, ("HDFS", commit(False)), ("S3 Standard via S3A", commit(True)), wide=False),
    "From the S3A guide of Apache Hadoop: a directory rename copies each object, takes time in proportion to the files, and is not atomic.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-03",
 "format": 2,
 "title": "HDFS and MapReduce: the ideas that survived",
 "minutes": 55,
 "goal": "By the end, you can follow a MapReduce job from map through the shuffle to reduce, and say when a combiner is safe. You can also find the same steps in a Spark plan, and say what object storage changed.",
 "before": [
  {"id": "batch-02", "idea": "A job that groups by a key must bring equal keys together, and the first `sort` of a pipeline does that on one machine."},
  {"id": "batch-01", "idea": "A cluster cuts a file into blocks of 128 MiB and runs one task for each block."}
 ],
 "warmup": {
  "q": "Three map tasks each read part of a log, and the job has 3 reducers. The word `approved` occurs on all 3 machines. How many reducers count `approved`?",
  "options": ["All 3, and a last step adds their results", "Exactly 1, chosen by a hash of the word",
              "The reducer that is free first", "None: each machine counts its own words"],
  "answer": 1,
  "why": "Each map task sends a key to reducer `(hashCode & MAX_VALUE) % 3`. The word gives the same number on each machine. In `MapReduceTraceDemo`, each `approved` from A, B and C went to reducer 1, which alone wrote `approved=5`."
 },
 "sections": [
  {"h": "HDFS: big blocks, three copies each", "body": S0, "figure": FIG0,
   "refs": [{"title": "Apache Hadoop: HDFS Architecture", "url": HDFS, "kind": "docs"},
            {"title": "Spark SQL: Performance tuning (spark.sql.files.maxPartitionBytes)", "url": "https://spark.apache.org/docs/latest/sql-performance-tuning.html", "kind": "docs"}],
   "try": {"title": "Watch Spark cut a file into tasks", "minutes": 3,
    "steps": ["Read `SplitsDemo.kt`. It sets the largest partition to 128 MB, then to 32 MB.",
              "Predict the partitions of 300 MB for each size. Write the two numbers.",
              "Run the demo from the `labs` folder. The first run writes the 300 MB file."],
    "code": kt(f"{D}/SplitsDemo.kt", "sfz.batch.l03.demo.SplitsDemoKt"),
    "expect": "```text\nfile: auth-log.txt, 300 MB\nmaxPartitionBytes=128m -> 3 partitions, so 3 map tasks\nmaxPartitionBytes=32m  -> 9 partitions, so 9 map tasks\n```\n\n`128m` is 128 MiB, 134,217,728 bytes, and the file is 300,000,002 bytes: 2.2 of those. The demo runs Spark with 2 threads. With more threads, Spark can make smaller pieces, so your count can be higher."}},
  {"h": "Map, shuffle, reduce", "body": S1, "figure": FIG1,
   "refs": [{"title": "Dean and Ghemawat: MapReduce: Simplified Data Processing on Large Clusters (OSDI 2004)", "url": MR, "kind": "read"}],
   "try": {"title": "Trace a job phase by phase", "minutes": 3,
    "steps": ["Run `MapReduceTraceDemo` with the command of the box.",
              "Find `approved` in the three map lines, and check its reducer.",
              "Count the records of the three `reduce` lines, and compare with the `shuffled` line."],
    "code": kt(f"{D}/MapReduceTraceDemo.kt", "sfz.batch.l03.demo.MapReduceTraceDemoKt"),
    "expect": "```text\nmap A:    (approved,1)->r1 (declined,1)->r0 (approved,1)->r1\nmap B:    (approved,1)->r1 (refunded,1)->r2 (approved,1)->r1\nmap C:    (declined,1)->r0 (approved,1)->r1 (refunded,1)->r2\nreduce 0 gets: (declined,1) (declined,1)\nreduce 1 gets: (approved,1) (approved,1) (approved,1) (approved,1) (approved,1)\nreduce 2 gets: (refunded,1) (refunded,1)\nshuffled: 9 records, 108 bytes\noutput:   declined=2, approved=5, refunded=2\n```\n\n`String.hashCode` is the same on each JVM, so your reducers are the same."}},
  {"h": "A combiner, and when it is wrong", "body": S2, "figure": FIG2,
   "try": {"title": "Turn on the combiner", "minutes": 3,
    "steps": ["Predict the `shuffled` line of the trace with a combiner.",
              "Run `./gradlew :bigdata:demo -Pmain=sfz.batch.l03.demo.MapReduceTraceDemoKt -Pargs=combine` from the `labs` folder.",
              "Read the two `count by` lines at the end."],
    "expect": "```text\nmap A:    (approved,2)->r1 (declined,1)->r0\nmap B:    (approved,2)->r1 (refunded,1)->r2\nmap C:    (declined,1)->r0 (approved,1)->r1 (refunded,1)->r2\nreduce 0 gets: (declined,1) (declined,1)\nreduce 1 gets: (approved,2) (approved,2) (approved,1)\nreduce 2 gets: (refunded,1) (refunded,1)\nshuffled: 7 records, 84 bytes\noutput:   declined=2, approved=5, refunded=2\ncount by status      without combiner: 1,000,000 records 12,000,000 bytes   with:       100 records      1,200 bytes\ncount by payment id  without combiner: 1,000,000 records 15,000,000 bytes   with: 1,000,000 records 15,000,000 bytes\n```\n\nThe output is the same as without the combiner, with fewer records."}},
  {"h": "Why MapReduce lost, and what stayed", "body": S3, "no_figure": NF3,
   "refs": [{"title": "Zaharia et al.: Resilient Distributed Datasets (NSDI 2012)", "url": "https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/zaharia", "kind": "read"},
            {"title": "Spark: RDD Programming Guide, shuffle operations", "url": "https://spark.apache.org/docs/latest/rdd-programming-guide.html", "kind": "docs"}],
   "try": {"title": "Find MapReduce in a Spark plan", "minutes": 4,
    "steps": ["Read `SparkWordCountDemo.kt`. `explain()` prints the physical plan.",
              "Run the demo with the command of the box.",
              "Read the plan from the bottom up, and mark the map, the combiner, the shuffle and the reduce."],
    "code": kt(f"{D}/SparkWordCountDemo.kt", "sfz.batch.l03.demo.SparkWordCountDemoKt"),
    "expect": "```text\n== Physical Plan ==\nAdaptiveSparkPlan isFinalPlan=false\n+- HashAggregate(keys=[word#6], functions=[count(1)])\n   +- Exchange hashpartitioning(word#6, 4), ENSURE_REQUIREMENTS, [plan_id=15]\n      +- HashAggregate(keys=[word#6], functions=[partial_count(1)])\n         +- Generate explode(split(value#1,  , -1)), false, [word#6]\n            +- LocalTableScan [value#1]\n\n+--------+-----+\n|    word|count|\n+--------+-----+\n|approved|    5|\n|declined|    2|\n|refunded|    2|\n+--------+-----+\n```\n\nR is 4, because the session of the demo sets `spark.sql.shuffle.partitions` to 4. The ids such as `#6` can be different in your run."}},
  {"h": "Object storage took the place of HDFS", "body": S4, "figure": FIG4,
   "refs": [{"title": "Amazon S3 API: ListObjectsV2", "url": "https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html", "kind": "docs"},
            {"title": "Apache Hadoop: Hadoop-AWS module (S3A)", "url": S3A, "kind": "docs"},
            {"title": "Amazon S3 now delivers strong read-after-write consistency (AWS, December 2020)", "url": "https://aws.amazon.com/about-aws/whats-new/2020/12/amazon-s3-now-delivers-strong-read-after-write-consistency-automatically-for-all-applications/", "kind": "read"},
            {"title": "S3 Express One Zone supports atomic renaming of objects (AWS, June 2025)", "url": "https://aws.amazon.com/about-aws/whats-new/2025/06/amazon-s3-express-one-zone-atomic-renaming-objects-api", "kind": "read"}]}
 ],
 "analogy": "Picture the shoebox of receipts again, now at three branches of a shop, with one tray for each shop on each table. Each branch owns some shops: the owner of a shop is the shop number modulo 3, so each branch knows the owner alone. Each branch sends the receipts of a shop to its owner, and the owner counts each tray: map, shuffle, reduce. A combiner is a branch that sends one note, \"shop 17: 12\", in place of twelve receipts. The picture breaks at the copies: HDFS keeps three copies of each stack at other branches, and a branch that burns down loses no receipt.",
 "in_your_world": "You meet the shuffle in each Spark job with a `groupBy`, a `join` or a `distinct`: look for `Exchange` in the plan of `explain()`. The combiner is the `partial_` step below it. When a job writes to S3, check that it uses a committer for object stores or a table format. A commit by rename is not safe there.",
 "mistake": "The usual mistake is a combiner that gives a different answer when it runs on parts, for example an average of averages. The job runs, and the numbers are wrong by an amount that depends on how the input was split. Nothing reports it. Carry the parts of the result, such as the sum and the count, and compute the answer one time at the end.",
 "compare": {
  "title": "Word count in Hadoop MapReduce and in Spark",
  "a": {"label": "Hadoop MapReduce (Java)", "lang": "java", "title": "TokenMapper.java and SumReducer.java",
        "src": "public class TokenMapper extends Mapper<LongWritable, Text, Text, IntWritable> {\n    private static final IntWritable ONE = new IntWritable(1);\n    private final Text word = new Text();\n\n    @Override\n    protected void map(LongWritable offset, Text line, Context ctx) throws IOException, InterruptedException {\n        for (String w : line.toString().toLowerCase().split(\"[^a-z]+\")) {\n            if (w.isEmpty()) continue;\n            word.set(w);\n            ctx.write(word, ONE);                      // (word, 1)\n        }\n    }\n}\n\npublic class SumReducer extends Reducer<Text, IntWritable, Text, IntWritable> {\n    @Override\n    protected void reduce(Text word, Iterable<IntWritable> counts, Context ctx) throws IOException, InterruptedException {\n        int sum = 0;\n        for (IntWritable c : counts) sum += c.get();\n        ctx.write(word, new IntWritable(sum));\n    }\n}\n\n// in the driver: job.setCombinerClass(SumReducer.class);  the reducer is also the combiner"},
  "b": {"label": "Spark DataFrame (Kotlin)", "lang": "kotlin", "title": "the same job",
        "src": "val counts = lines\n    .select(explode(split(lower(col(\"value\")), \"[^a-z]+\")).alias(\"word\"))\n    .where(col(\"word\").notEqual(\"\"))\n    .groupBy(\"word\")\n    .count()    // partial count on each partition, shuffle by word, final count\n\ncounts.write().parquet(\"out/word_counts\")"},
  "note": "The Hadoop version writes the map and reduce functions, and you choose the combiner. The Spark version says what you want, a count for each word. The planner chooses the same steps: a partial count, a shuffle by the hash of the word, and a final count. Two chained Hadoop jobs talk through files in HDFS; two Spark steps in one plan do not."
 },
 "worked": {
  "title": "Average payment for each shop, with a correct combiner",
  "steps": [
   {"say": "The accountants want the average payment of each shop over 3 billion payments. A combiner that averages each map task looks fine. Check it on three numbers.", "lang": "kotlin",
    "code": "fun badCombine(amounts: List<Long>): Double = amounts.average()\n\n// task 1 saw shop m-17 two times: 1,000 and 3,000 cents -> 2,000.0\n// task 2 saw it one time: 10,000 cents                  -> 10,000.0\n// reducer: (2,000 + 10,000) / 2 = 6,000, but the true average is 14,000 / 3 = 4,666.67"},
   {"say": "Carry what an average is made of: a sum and a count. Two partial results add to another partial result, in any order and any number of times.", "lang": "kotlin",
    "code": "data class SumCount(val sum: Long, val count: Long) {\n    operator fun plus(other: SumCount) = SumCount(sum + other.sum, count + other.count)\n}\n\nfun combine(parts: List<SumCount>): SumCount = parts.reduce(SumCount::plus)\nfun reduce(parts: List<SumCount>): Double = parts.reduce(SumCount::plus).let { it.sum.toDouble() / it.count }"},
   {"say": "Check it on the same numbers. Task 1 combines to `(4,000, 2)`, task 2 to `(10,000, 1)`. The reducer adds them and divides one time.", "lang": "kotlin",
    "code": "val result = reduce(listOf(SumCount(4_000, 2), SumCount(10_000, 1)))   // 14,000 / 3 = 4,666.67"}
  ]
 },
 "lab": {
  "title": "MapReduce word count by hand, then in Spark",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l03/MapReduce.kt", f"{lab}/main/kotlin/sfz/batch/l03/SparkWordCount.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 11 tests failed. Read `MapReduceJob.run`: it calls the parts that you write.",
   "Write `WordCount.map`, `combine` and `reduce` as their KDoc says: lowercase first, then split on each character outside a to z.",
   "Write `HashPartitioner.partition` with the formula of Hadoop. One test gives it `polygenelubricants`.",
   "Write `Shuffle.shuffle`: route each pair to its bucket, count records and bytes, and sort each bucket by key.",
   "Write `SparkWordCount.count` with the DataFrame API, and run the tests until all 11 pass."
  ],
  "hints": [
   "`line.lowercase().split(Regex(\"[^a-z]+\"))` leaves an empty string when the line starts with a separator. Filter it out.",
   "`(key.hashCode() and Int.MAX_VALUE) % reducers`. `Math.abs(Int.MIN_VALUE)` is still negative. A shuffled pair costs the UTF-8 length of its key plus 4 bytes.",
   "For Spark: `explode(split(lower(col(\"value\")), \"[^a-z]+\"))`, then `.where(col(\"word\").notEqual(\"\"))` and `.groupBy(\"word\").count()`."
  ],
  "done_when": "All 11 tests in `MapReduceTest` and `SparkWordCountTest` pass."
 },
 "drill": {
  "title": "Write the partitioner and the shuffle loop",
  "minutes": 5,
  "prompt": "Close the lab. Write `partition(key, reducers)` and the loop of `shuffle`: route each pair to its bucket, and count the bytes. Then say in one sentence why Hadoop clears the sign bit and does not call `Math.abs`.",
  "answer": {"lang": "kotlin", "src": "fun partition(key: String, reducers: Int): Int =\n    (key.hashCode() and Int.MAX_VALUE) % reducers      // never negative, same key -> same reducer\n\nfun shuffle(mapOutputs: List<List<KV>>, reducers: Int): Pair<List<List<KV>>, Long> {\n    val buckets = List(reducers) { mutableListOf<KV>() }\n    var bytes = 0L\n    for (task in mapOutputs) for (kv in task) {\n        buckets[partition(kv.key, reducers)] += kv\n        bytes += kv.key.toByteArray(Charsets.UTF_8).size + 4\n    }\n    return buckets.map { b -> b.sortedBy { it.key } } to bytes\n}\n\n// Math.abs(Int.MIN_VALUE) is still Int.MIN_VALUE, so \"polygenelubricants\" gets a negative bucket;\n// clearing the sign bit cannot give a negative number.\n"}
 },
 "recap": [
  "HDFS cuts a file into blocks of 128 MB with three copies each, and a NameNode keeps the list.",
  "MapReduce sends each key to one reducer by a hash, so all the values of a key meet in one place.",
  "A combiner adds up on each map task before the shuffle, and it is correct only for sum, count, minimum and maximum.",
  "Spark keeps data in memory between steps, and its plan still shows the map, the combiner, the shuffle and the reduce.",
  "Object storage took the place of HDFS, but a directory rename on S3 copies each file and is not atomic."
 ],
 "quiz": [
  {"q": "An old Hadoop job writes to `out/_temporary/` and renames it to `out/` at the end. You point it at an S3 Standard bucket. What can a reader of `out/` see during the rename?",
   "options": ["Nothing until the rename, because S3 is strongly consistent", "Part of the output, because S3A copies one object at a time",
               "An error, because S3 refuses a rename", "The old output or the new one, never a mix"],
   "answer": 1,
   "why": "S3 Standard has no folders and no rename. S3A copies each object to its new key, so a reader that lists `out/` in the middle sees some files and not others. Strong consistency makes each finished write visible; it does not make many writes one step."},
  {"q": "A machine dies after its map task ended, and before the reducers fetched its output. What does MapReduce do?",
   "options": ["Nothing, because map output is in HDFS in three copies", "It fails the whole job",
               "It tells the reducers to skip that block", "It runs the map task again from another copy of the block"],
   "answer": 3,
   "why": "Map output sits on the local disk of the map machine, so it died with the machine. The input block has copies elsewhere, and map is deterministic, so a second run gives the same pairs."},
  {"q": "Which job can use its reducer as the combiner?",
   "options": ["The average payment of each shop", "The median response time of each endpoint",
               "The largest payment of each card", "The first status of each payment"],
   "answer": 2,
   "why": "The largest of the largest values is the largest value, in any grouping and any number of runs. An average of averages is wrong when tasks see different counts. A median cannot come from medians, and the first status depends on the order of arrival."},
  {"q": "A Spark plan shows `HashAggregate(keys=[word], functions=[partial_count(1)])` below `Exchange hashpartitioning(word, 200)`. What does `partial_count` do?",
   "options": ["It samples rows to choose the split points", "It counts the files that the scan reads",
               "It counts each word in one partition before the shuffle", "It checks that the shuffle lost no rows"],
   "answer": 2,
   "why": "The partial count runs on each partition before data moves. Each partition then sends one row for each distinct word. The `Exchange` above it is the shuffle, and the final `count` is the reduce."},
  {"q": "1,000 map tasks each read one block of 128 MiB at 100 MB per second, on 250 machines. Leave out the startup. How long does the map phase take?",
   "options": ["About 1.3 seconds", "About 5.4 seconds", "About 22 minutes", "About 2 minutes"],
   "answer": 1,
   "why": "1,000 tasks on 250 machines is 4 blocks for each machine. One block of 134,217,728 bytes takes 1.34 s at 100 MB per second, so four take about 5.4 s.",
   "from": "batch-01"}
 ],
 "terms": [
  {"term": "HDFS", "plain": "The Hadoop Distributed File System: files in big blocks, each block on three machines."},
  {"term": "NameNode and DataNode", "plain": "The server with the list of files and blocks, and the machines that store the blocks."},
  {"term": "Map and reduce", "plain": "Map turns one record into key and value pairs; reduce turns one key and its values into a result."},
  {"term": "Shuffle", "plain": "The step that moves each pair to the reducer of its key, and sorts the pairs by key."},
  {"term": "Partitioner", "plain": "The rule that picks the reducer of a key: a hash of the key modulo the number of reducers."},
  {"term": "Combiner", "plain": "The reduce logic run on the output of one map task before the shuffle."},
  {"term": "Lineage", "plain": "The chain of steps that made a piece of data, which Spark uses to compute a lost piece again."},
  {"term": "Object store", "plain": "Storage of objects under keys, read over HTTP, with no folders and no atomic directory rename."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Spark runs in memory, so the shuffle never touches the disk, and MapReduce is dead, so none of it matters.\" Answer with what you saw in the plan.",
  "answer": "The plan of a Spark `groupBy` still has the steps of MapReduce: a map, a partial count that acts as the combiner, an `Exchange hashpartitioning` that is the shuffle, and a final count that is the reduce. The Spark guide says that a shuffle writes intermediate files on disk, as MapReduce did. What Spark changed is the data between steps: it stays in memory, and a lost piece comes back from its lineage."
 },
 "deeper": {
  "minutes": 10,
  "body": "Backup tasks fixed the slowest machine. Near the end of a job, the master of MapReduce starts a second copy of each running task. It takes the copy that ends first. The paper reports that its sort took 44% longer with backup tasks off. Spark keeps the idea as speculative execution (`spark.speculation`).\n\nA copy can help only when the machine is slow. When one key holds a third of the rows, a copy of its task reads the same third and is just as slow. That is skew, and the lesson on joins and skew handles it."
 },
 "sources": [
  {"title": "Dean and Ghemawat: MapReduce: Simplified Data Processing on Large Clusters (OSDI 2004)", "url": MR},
  {"title": "Apache Hadoop: HDFS Architecture", "url": HDFS},
  {"title": "Apache Hadoop: Hadoop-AWS module (S3A)", "url": S3A},
  {"title": "Armbrust et al.: Lakehouse (CIDR 2021)", "url": "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/batch03_stage.py)
from batch03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
