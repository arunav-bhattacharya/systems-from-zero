"""Lesson batch-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch06.py

The running example: the nightly settlement report. 400,000 made-up payments in 4 Parquet files
(`demoPayments` in labs/bigdata/src/demo/kotlin/sfz/batch/l06/demo/DemoJobs.kt), keep the captured ones,
total per merchant. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max,
Spark 4.1.4 in local mode, JDK 21) or from a source that the text names. The runs are listed in
brief/retrofit/batch-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :bigdata:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l06/demo"
SPARK = "https://spark.apache.org/docs/4.1.0/"

# ------------------------------------------------------------------ part 1
S0 = """Build the report line by line, and Spark runs no work until the last line asks for a result. That last line is the action.

The report reads 400,000 payments from 4 Parquet files and keeps the captured ones. It works out each amount in euros, and adds up the euros of each merchant. `LazyDemo` times each line.

A DataFrame is the table of Spark: named, typed columns, with the rows cut into partitions. `where`, `withColumn`, `groupBy` and `join` are transformations. Each one returns a new DataFrame that describes more work, and it reads no rows. `collect`, `count`, `show` and `write` are actions. An action needs an answer, so Spark runs the full plan. The Spark guide says that transformations "do not compute their results right away".

On the test Mac, the four lines that build the report took 18 to 90 ms each. `collect()` took 1,317 to 1,818 ms in three runs. Before the action, Spark ran one job of one task: the read of a Parquet footer, to learn the schema.

Why wait? At the action, Spark sees the full query, and its optimizer, Catalyst, rewrites it. `explain("extended")` prints four plans: parsed, analyzed, optimized and physical. In the optimized plan, `payment_id` is gone, because nothing uses it. In the physical plan, the scan shows `PushedFilters` and a `ReadSchema` of three columns: the pushdown of the lesson on Parquet.

The price of a lazy plan: each action runs the full plan again, from the files. A log line with `df.count()` before `df.write()` reads and filters the input two times. The guide says that each transformed dataset "may be recomputed each time you run an action on it". Keep one action at the end, or cache the result on purpose.

Next action: run `LazyDemo`, and write which line you expect to take the most time before you read the output."""

FIG0 = figure(
    "collect() takes 1.5 s; no other line takes 0.1 s",
    "The time of each line of the report, in milliseconds, in one run of `LazyDemo`.",
    bars([("read the files", 56.4, "56 ms", "lilac"), ("where", 44.8, "45 ms", "sky"), ("withColumn", 18.1, "18 ms", "sky"),
          ("groupBy, agg", 77.3, "77 ms", "sky"), ("collect()", 1546.5, "1,547 ms", "mint")], 1546.5,
         "Bars: read the files 56 ms, where 45 ms, withColumn 18 ms, groupBy and agg 77 ms, collect 1,547 ms. Only collect runs the work.",
         4),
    bars([("read the files", 56.4, "56 ms", "lilac"), ("where", 44.8, "45 ms", "sky"), ("withColumn", 18.1, "18 ms", "sky"),
          ("groupBy, agg", 77.3, "77 ms", "sky"), ("collect()", 1546.5, "1,547 ms", "mint")], 1546.5,
         "Bars: read 56 ms, where 45 ms, withColumn 18 ms, groupBy 77 ms, collect 1,547 ms.", 4, wide=False),
    "Second of three runs on the test Mac (Spark 4.1.4, `local[4]`). `collect()` took 1,317 to 1,818 ms. Your times can be different.")

# ------------------------------------------------------------------ part 2
S1 = """Spark runs one task for each partition, and each core runs one task at a time. With more tasks than cores, the tasks wait and run in waves.

A Spark program has two kinds of process. The driver is the JVM that runs your `main()`. It builds and optimizes the plans, and it hands out the work. The executors are JVMs on the worker machines. The cluster overview of Spark says that executors "run tasks in multiple threads" and stay up for the full application. Each core of an executor is a slot for one task.

A task is one partition of data through a chain of steps. For files, a partition holds at most 128 MiB of input: `spark.sql.files.maxPartitionBytes` printed 134217728b on the test Mac. So the data sets the number of tasks, and the cluster sets the number of slots.

`SlotsDemo` runs one stage of 8 tasks, and each task sleeps 300 ms. In three runs on the test Mac:

- `local[2]`: 4 waves of 2 tasks, 1,294 to 1,337 ms in total.
- `local[4]`: 2 waves of 4 tasks, 655 to 664 ms in total.

The total is the number of waves times 300 ms, plus a little time to hand out each wave. With 9 tasks, `local[4]` ran 3 waves and took 969 ms: the ninth task ran alone, and three slots waited.

Two rules follow. Fewer partitions than slots leave cores idle: a table of 4 partitions uses 4 cores of a cluster of 64. One partition much bigger than the others makes one long task, and the full stage waits for it. The Spark tuning guide recommends "2-3 tasks per CPU core".

On a laptop, `local[4]` puts the driver and one executor in your own JVM, with 4 slots that are threads. The scheduler is the same one that a cluster uses.

Next action: run `SlotsDemo`, and predict the two totals before you read them."""

def fig1(wide):
    return sequence(
        "Sequence: the driver sends task 0 to slot 1 and task 1 to slot 2. Each slot reports done after 300 ms. Only then "
        "does the driver send task 2 and task 3, the second wave, at 310 ms. Waves 3 and 4 follow in the same way.",
        [("Driver", "sky"), ("Slot 1", "mint"), ("Slot 2", "mint")],
        [("call", 0, 1, "task 0"), ("call", 0, 2, "task 1"),
         ("reply", 1, 0, ("done after 300 ms", "done")), ("reply", 2, 0, ("done after 300 ms", "done")),
         ("call*", 0, 1, ("task 2 at 310 ms", "task 2")), ("call", 0, 2, "task 3"),
         ("note", 0, ("waves 3 and 4: tasks 4 to 7", "waves 3, 4"), "stone")], wide=wide)

FIG1 = figure(
    "A slot takes the next task only when it is free",
    "The driver and two slots of `local[2]`, from the top to the bottom. Each task works for 300 ms.",
    fig1(True), fig1(False),
    "From `SlotsDemo` on the test Mac: wave 2 started at 306 to 316 ms in three runs, and 8 tasks took 1,294 to 1,337 ms.")

# ------------------------------------------------------------------ part 3 (the video "spark-stages" sits here)
S2 = """A wide step ends a stage. Count the `Exchange` nodes of the physical plan and add one: that is the number of stages of a plan with one input.

`where` and `withColumn` are narrow steps: each output partition needs only one input partition. Spark chains narrow steps inside one task. The task reads a batch of rows, filters it, and adds it to a running sum for each merchant, with no result written in between. In the plan, `*(1)` in front of several operators means that Spark compiled them into one function.

`groupBy` is a wide step: the total of merchant 42 needs rows from each input partition. So each task of stage 1 cuts its partial sums into one part for each task of the next stage. It picks the part from a hash of the key, and it writes the parts to its local disk. Each task of stage 2 then fetches its part from each task of stage 1. That move is the shuffle, and a plan calls it `Exchange`. No task of stage 2 starts before each task of stage 1 has written its files.

Three words now fit:

1. A job is the work of one action.
2. A stage is a run of narrow steps between shuffles, with one task for each partition.
3. A task is one partition through one stage.

The report has one `Exchange`, so it has two stages. Stage 1 has 4 tasks, one for each file. Stage 2 has one task for each shuffle partition: 200 by default, 4 in the demos. `StagesDemo` printed `1 job(s), 2 stage(s), 8 tasks [4, 4]` with adaptive query execution (AQE) off.

With AQE on, the same report ran as `2 job(s), 2 stage(s), 5 tasks [4, 1]`. The Spark docs say that AQE is on by default since Spark 3.2.0. It runs each stage that ends in a shuffle as a job of its own. Then it reads the real size of the shuffle output, and plans the rest again. Here it saw four small shuffle partitions and merged them into one. The lesson on the optimizer and AQE opens this up.

Next action: run `StagesDemo`, count the `Exchange` nodes, and predict the line for AQE off."""

FIG2 = figure(
    "One Exchange cuts the report into two stages",
    "The job of `collect()` from left to right, with AQE off. A stage runs one task for each partition.",
    flow("Flow: stage 1 runs 4 tasks that read, filter and make partial sums. The Exchange writes shuffle files. Stage 2 "
         "runs 4 tasks that fetch the files and make the final sum.",
         [("Stage 1: 4 tasks", "read, filter, part sums", "mint"), ("Exchange", "shuffle files", "acc"),
          ("Stage 2: 4 tasks", "fetch, final sum", "mint")]),
    flow("Flow: stage 1 with 4 tasks, the Exchange with its shuffle files, stage 2 with 4 tasks.",
         [("Stage 1: 4 tasks", "read, filter, partial sums", "mint"), ("Exchange", "shuffle files on local disk", "acc"),
          ("Stage 2: 4 tasks", "fetch the files, final sum", "mint")],
         wide=False),
    "From `StagesDemo` on the test Mac: `1 job(s), 2 stage(s), 8 tasks [4, 4]`. With AQE on, stage 2 ran as 1 task.")

# ------------------------------------------------------------------ part 4
S3 = """When a task fails, Spark runs that one task again from its lineage, the recorded steps that made its partition. The other tasks do not run again.

Under each DataFrame plan is a chain of RDDs (resilient distributed datasets), the first data model of Spark. Each RDD knows its parent and the function that makes one of its partitions from a parent partition. That chain is the lineage. `toDebugString()` prints it. In `RetryDemo`, the lineage reads, from the bottom: `parallelize`, `map`, `mapToPair`, `reduceByKey`. The `+-` in front of the top line marks the shuffle.

`RetryDemo` makes partition 2 fail on its first attempt. On the test Mac, partition 2 of stage 0 ran two times, and the other seven tasks ran one time. The result was exact: 40,000 values, 8,000 for each of the 5 keys. Spark counts stages from 0, so its stage 0 is our stage 1.

The scheduler gives a task 4 attempts by default: `spark.task.maxFailures` is 4 in the Spark 4.1.4 config. The demo uses the master `local[2,4]`: 2 slots and 4 attempts. With plain `local[2]`, a task gets one attempt. On the test Mac, that run stopped with `Task 2 in stage 0.0 failed 1 times; aborting job`, and `collect` threw a `SparkException`. So set the attempts in a local test of retries.

A retry is safe only if the task is deterministic: two runs on the same input give the same rows. A task that reads the clock, a random number or an outside service breaks that rule. A task that writes to a database or calls a payment service does the write two times on a retry.

Lineage is also why you write DataFrames. An RDD runs your lambdas, and Spark cannot see inside a lambda. A DataFrame holds column expressions that Catalyst reads, so it can push a filter into Parquet and drop columns.

Next action: run `RetryDemo`, and count the tasks before you read the output."""

def retry_panel(ok):
    def draw(s, x, y):
        s.card(x + 40, y + 6, 240, 46, "partition 2, attempt 0", "stone", sub="FAILED")
        s.line(x + 160, y + 56, x + 160, y + 78, "ln", True)
        if ok:
            s.card(x + 40, y + 82, 240, 46, "partition 2, attempt 1", "acc", sub="ok, from the lineage")
        else:
            s.card(x + 40, y + 82, 240, 46, "no attempt left", "stone", sub="failed 1 times")
        s.line(x + 160, y + 132, x + 160, y + 154, "ln", True)
        if ok:
            s.card(x + 40, y + 158, 240, 46, "stage 2 runs", "mint", sub="8,000 for each key")
        else:
            s.card(x + 40, y + 158, 240, 46, "job aborted", "stone", sub="SparkException")
    return draw

L3 = ("Two versions of one run of RetryDemo. With local[2,4], partition 2 fails on attempt 0, attempt 1 succeeds from the "
      "lineage, and stage 2 gives 8,000 for each key. With local[2], the same failure has no attempt left, and the job aborts "
      "with a SparkException.")
FIG3 = figure(
    "With 4 attempts, one failed task costs one rerun",
    "The same failure of partition 2 with two masters, from the top to the bottom.",
    compare(L3, 210, ("local[2,4]: 4 attempts", retry_panel(True)), ("local[2]: 1 attempt", retry_panel(False))),
    compare(L3, 210, ("local[2,4]: 4 attempts", retry_panel(True)), ("local[2]: 1 attempt", retry_panel(False)), wide=False),
    "From `RetryDemo` on the test Mac, with the master changed for the second run. Our stage 1 is stage 0 in the log of Spark.")

# ------------------------------------------------------------------ part 5
S4 = """When an executor dies after stage 1, its shuffle files are gone. A stage 2 task then reports a fetch failure, and Spark runs the lost stage 1 tasks again before it runs stage 2 again.

Spark keeps the shuffle files on the local disk of the executor that wrote them, in one copy. MapReduce did the same with its map output, as the lesson on HDFS and MapReduce showed. So a task retry is not enough here: the retry needs the files, and the files must come from the tasks of stage 1.

`LostExecutorDemo` plays this case. The first try of stage 2, partition 0, throws the fetch failure that Spark throws when a shuffle block is missing. On the test Mac, the scheduler did this, in three runs out of three:

1. Stage 0, attempt 0: 4 tasks ok. Stage 1, attempt 0: partition 0 `FAILED (FetchFailed)`, partitions 1 to 3 ok.
2. Stage 0, attempt 1: 4 tasks again.
3. Stage 1, attempt 1: only partition 0 again.

The result was exact: 8,000 for each key.

Why did all 4 tasks of stage 0 run again? In local mode, one executor wrote the 4 files. The scheduler source drops the shuffle output of the executor in the failed fetch, so it drops all 4. On a cluster with 50 executors, it reruns only the tasks of the dead executor.\n\nThe external shuffle service keeps the files outside the executor. The config docs say that it lets "shuffle fetches continue in the event of executor failure". It is off by default.

A slow task gets a different fix: speculation. Spark starts a second copy of a task that is 3 times slower than the median, and keeps the first result. It waits until 90% of the tasks of the stage are done. The Spark 4.1.4 defaults are `spark.speculation` false, multiplier 3.0 and quantile 0.9. A copy that writes to an outside system does the write two times, so speculation is off for a reason.

Next action: run `LostExecutorDemo`, and mark which stage attempts you expect before you read them."""

def fig4(wide):
    return sequence(
        "Sequence: the driver runs stage 1 on the executor, which writes 4 shuffle outputs. The driver runs stage 2. The "
        "stage 2 task fetches the block of map task 0, and the files are gone. It reports FetchFailed to the driver. The "
        "driver runs the lost stage 1 tasks again, then stage 2 partition 0 again.",
        [("Driver", "sky"), (("Stage 1 executor", "Stage 1"), "mint"), (("Stage 2 task", "Stage 2"), "mint")],
        [("call", 0, 1, ("run stage 1: 4 tasks", "stage 1")), ("reply", 1, 0, ("4 shuffle outputs", "4 outputs")),
         ("call", 0, 2, ("run stage 2", "stage 2")), ("call", 2, 1, ("fetch block of map 0", "fetch map 0")),
         ("note", 1, "files gone", "stone"), ("reply*", 2, 0, "FetchFailed"),
         ("call", 0, 1, ("stage 1 again: lost tasks", "stage 1 again")),
         ("call", 0, 2, ("stage 2 again: partition 0", "partition 0 again"))], wide=wide)

FIG4 = figure(
    "A lost shuffle file sends stage 1 back to work",
    "The messages of one fetch failure, from the top to the bottom.",
    fig4(True), fig4(False),
    "The order of `LostExecutorDemo` on the test Mac. The demo throws the fetch failure itself, as a lost executor makes the real fetch fail.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-06",
 "format": 2,
 "title": "The Spark execution model",
 "minutes": 0,
 "goal": "By the end, you can read a Spark query and say, before it runs, how many jobs, stages and tasks it makes. You can also say what Spark runs again when a task fails or an executor dies.",
 "before": [
  {"id": "batch-03", "idea": "A MapReduce shuffle moves each record to the reducer of its key. The map output waits on the local disk of the map machine."},
  {"id": "batch-05", "idea": "A Parquet reader skips the columns that a query does not use. It skips row groups with the min and max values of a pushed filter."}
 ],
 "warmup": {
  "q": "The report reads 4 Parquet files, keeps the captured payments, adds up the amounts of each merchant, and calls `collect()`. `spark.sql.shuffle.partitions` is 4, and AQE is off. How many tasks run for `collect()`?",
  "options": ["4", "8", "1", "200"],
  "answer": 1,
  "why": "On the test Mac, `StagesDemo` printed `1 job(s), 2 stage(s), 8 tasks [4, 4]`. The sum for each merchant needs a shuffle, which cuts the job into two stages. Stage 1 runs one task for each file. Stage 2 runs one task for each of the 4 shuffle partitions. 200 is the default number of shuffle partitions, but the demo sets 4."
 },
 "sections": [
  {"h": "Nothing runs until the action", "body": S0, "figure": FIG0,
   "refs": [{"title": "Spark 4.1: RDD programming guide, transformations and actions", "url": SPARK + "rdd-programming-guide.html", "kind": "docs"}],
   "try": {"title": "Time each line of the report", "minutes": 4,
    "steps": ["From the `labs` folder, run `LazyDemo` with the command of the box. The first run writes the 4 Parquet files.",
              "Before you read the output, write the line that you expect to take the most time.",
              "In the optimized plan, find where `payment_id` is gone. In the physical plan, find `PushedFilters`."],
    "code": kt(f"{D}/LazyDemo.kt", "sfz.batch.l06.demo.LazyDemoKt"),
    "expect": "```text\nread the Parquet files              56.4 ms   so far: 1 job(s), 1 stage(s), 1 tasks [1]\nwhere(status = CAPTURED)            44.8 ms   so far: 1 job(s), 1 stage(s), 1 tasks [1]\nwithColumn(amount_eur)              18.1 ms   so far: 1 job(s), 1 stage(s), 1 tasks [1]\ngroupBy(merchant_id).agg(sum)       77.3 ms   so far: 1 job(s), 1 stage(s), 1 tasks [1]\ncollect()  <- the action          1546.5 ms   so far: 2 job(s), 3 stage(s), 9 tasks [1, 4, 4]\n\n== Optimized Logical Plan ==\nAggregate [merchant_id#5], [merchant_id#5, sum(amount_eur#9) AS total_eur#10]\n+- Project [merchant_id#5, (cast(amount_cents#7L as double) / 100.0) AS amount_eur#9]\n   +- Filter (isnotnull(status#6) AND (status#6 = CAPTURED))\n      +- Relation [payment_id#4L,merchant_id#5,status#6,amount_cents#7L] parquet\n```\n\nThe one job before the action is the read of a Parquet footer. The action ran two stages of 4 tasks. The output is shortened: the parsed, analyzed and physical plans follow. On the test Mac, `collect()` took 1,317 to 1,818 ms in three runs. The `#5` numbers are column ids, and they can be different."}},
  {"h": "One task per partition, in waves", "body": S1, "figure": FIG1,
   "refs": [{"title": "Spark 4.1: Cluster mode overview", "url": SPARK + "cluster-overview.html", "kind": "docs"},
            {"title": "Spark 4.1: Tuning, level of parallelism", "url": SPARK + "tuning.html", "kind": "docs"}],
   "try": {"title": "Watch tasks run in waves", "minutes": 4,
    "steps": ["From the `labs` folder, run `SlotsDemo`. It runs 8 tasks of 300 ms with `local[2]`, then with `local[4]`.",
              "Before you read the output, write the two totals that you expect.",
              "Set `tasks = 9` at the top of `main`. Predict the waves of `local[4]`, and run it again."],
    "code": kt(f"{D}/SlotsDemo.kt", "sfz.batch.l06.demo.SlotsDemoKt"),
    "expect": "```text\nlocal[2]: 8 tasks of 300 ms each took 1294 ms\n  wave 1 starts at    0 ms: partitions 0, 1\n  wave 2 starts at  310 ms: partitions 2, 3\n  wave 3 starts at  624 ms: partitions 4, 5\n  wave 4 starts at  944 ms: partitions 6, 7\nlocal[4]: 8 tasks of 300 ms each took 664 ms\n  wave 1 starts at    0 ms: partitions 0, 1, 2, 3\n  wave 2 starts at  309 ms: partitions 4, 5, 6, 7\n```\n\nWith `tasks = 9`, `local[4]` ran three waves, partitions 0 to 3, 4 to 7, then 8 alone, and took 969 ms. The milliseconds change with the load of the computer. The waves do not."}},
  {"h": "A shuffle ends a stage", "body": S2, "figure": FIG2,
   "refs": [{"title": "Spark 4.1: Performance tuning, adaptive query execution", "url": SPARK + "sql-performance-tuning.html", "kind": "docs"},
            {"title": "Spark 4.1: Web UI, jobs and stages", "url": SPARK + "web-ui.html", "kind": "docs"}],
   "try": {"title": "Count the stages from the plan", "minutes": 4,
    "steps": ["From the `labs` folder, run `StagesDemo`. It prints the physical plan, then the run with AQE off and on.",
              "Count the `Exchange` nodes. Predict the stages and the tasks for AQE off, then read that line.",
              "Find the operators with `*(1)` and with `*(2)`. Write which stage runs each of them."],
    "code": kt(f"{D}/StagesDemo.kt", "sfz.batch.l06.demo.StagesDemoKt"),
    "expect": "```text\n*(2) HashAggregate(keys=[merchant_id#1], functions=[sum(amount_cents#3L)], output=[merchant_id#1, total_cents#5L])\n+- Exchange hashpartitioning(merchant_id#1, 4), ENSURE_REQUIREMENTS, [plan_id=28]\n   +- *(1) HashAggregate(keys=[merchant_id#1], functions=[partial_sum(amount_cents#3L)], output=[merchant_id#1, sum#12L])\n      +- *(1) Project [merchant_id#1, amount_cents#3L]\n         +- *(1) Filter (isnotnull(status#2) AND (status#2 = CAPTURED))\n            +- *(1) ColumnarToRow\n               +- FileScan parquet [merchant_id#1,status#2,amount_cents#3L] Batched: true, ... PushedFilters: [IsNotNull(status), EqualTo(status,CAPTURED)], ReadSchema: struct<merchant_id:int,status:string,amount_cents:bigint>\n\nAQE off:  1 job(s), 2 stage(s), 8 tasks [4, 4]\nAQE on:   2 job(s), 2 stage(s), 5 tasks [4, 1]\n```\n\nOne `Exchange`, so two stages. Each `*(1)` operator runs in stage 1, and the `*(2)` operator runs in stage 2. The FileScan line is shortened. The three runs on the test Mac printed the same two counts."}},
  {"h": "A failed task reruns from lineage", "body": S3, "figure": FIG3,
   "refs": [{"title": "Spark 4.1: Configuration, spark.task.maxFailures", "url": SPARK + "configuration.html", "kind": "docs"},
            {"title": "Zaharia et al.: Resilient Distributed Datasets (NSDI 2012)", "url": "https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/zaharia", "kind": "read"}],
   "try": {"title": "Crash one task on purpose", "minutes": 4,
    "steps": ["From the `labs` folder, run `RetryDemo`. Partition 2 fails on its first attempt.",
              "Before you read the output, write the number of tasks and whether the result is exact.",
              "Change the master at the top to `local[2]`, and run it again. Read the last lines."],
    "code": kt(f"{D}/RetryDemo.kt", "sfz.batch.l06.demo.RetryDemoKt"),
    "expect": "```text\nlineage:\n  (4) ShuffledRDD[3] at reduceByKey\n   +-(4) MapPartitionsRDD[2] at mapToPair\n      |  MapPartitionsRDD[1] at map\n      |  ParallelCollectionRDD[0] at parallelize\nrunning:\n  stage 0, partition 0, attempt 0: ok\n  stage 0, partition 1, attempt 0: ok\n  stage 0, partition 2, attempt 0: FAILED (ExceptionFailure)\n  stage 0, partition 3, attempt 0: ok\n  stage 0, partition 2, attempt 1: ok\n  stage 1, partition 0, attempt 0: ok\n  stage 1, partition 1, attempt 0: ok\n  stage 1, partition 2, attempt 0: ok\n  stage 1, partition 3, attempt 0: ok\nresult: {0=8000, 1=8000, 2=8000, 3=8000, 4=8000}\n```\n\nNine tasks, and only partition 2 ran two times. The order of the `ok` lines changes from run to run. With `local[2]`, Spark logs `Task 2 in stage 0.0 failed 1 times; aborting job`, and `collect` throws a `SparkException`."}},
  {"h": "A lost executor reruns stage 1", "body": S4, "figure": FIG4,
   "refs": [{"title": "Spark source, branch-4.1: DAGScheduler, the FetchFailed case", "url": "https://github.com/apache/spark/blob/branch-4.1/core/src/main/scala/org/apache/spark/scheduler/DAGScheduler.scala", "kind": "read"},
            {"title": "Spark 4.1: Configuration, spark.shuffle.service.enabled and speculation", "url": SPARK + "configuration.html", "kind": "docs"}],
   "try": {"title": "Lose the shuffle files of stage 1", "minutes": 3,
    "steps": ["Read `LostExecutorDemo.kt`. Find the line that throws the fetch failure.",
              "Write the stage attempts that you expect, with the partitions of each.",
              "From the `labs` folder, run it with the command of the box, and compare."],
    "code": kt(f"{D}/LostExecutorDemo.kt", "sfz.batch.l06.demo.LostExecutorDemoKt"),
    "expect": "```text\nrunning:\n  stage 0 (attempt 0), partition 1: ok\n  stage 0 (attempt 0), partition 0: ok\n  stage 0 (attempt 0), partition 2: ok\n  stage 0 (attempt 0), partition 3: ok\n  stage 1 (attempt 0), partition 1: ok\n  stage 1 (attempt 0), partition 0: FAILED (FetchFailed)\n  stage 1 (attempt 0), partition 2: ok\n  stage 1 (attempt 0), partition 3: ok\n  stage 0 (attempt 1), partition 1: ok\n  stage 0 (attempt 1), partition 0: ok\n  stage 0 (attempt 1), partition 3: ok\n  stage 0 (attempt 1), partition 2: ok\n  stage 1 (attempt 1), partition 0: ok\nresult: {0=8000, 1=8000, 2=8000, 3=8000, 4=8000}\n```\n\nStage 0 runs again with all 4 tasks, because one local executor wrote all 4 files. Stage 1 runs again with partition 0 only. The order of the lines inside one attempt can be different."}}
 ],
 "analogy": "Picture the coffee counter with order slips on a rail. The manager reads the full order book before anybody makes a drink. Then the manager writes one slip for each batch of orders: the driver plans at the action.\n\nEach barista takes one slip at a time, and with more slips than baristas, the slips wait: tasks in waves. For the totals of each shop, each barista sorts the receipts into labelled trays, one tray for each group of shops. The next shift adds up one tray each: the shuffle ends the stage. A spilled slip goes back on the rail and is made again from the same order: a retry from lineage.\n\nThe picture breaks at the trays. If a barista goes home with the trays, the earlier slips must be made again, because Spark keeps one copy of the shuffle files.",
 "in_your_world": "You meet this model each time a nightly Spark job is slow or fails. The Stages tab of the Spark UI lists each stage with its tasks and its shuffle read and write. A stage with 4 tasks on a cluster of 200 cores tells you to repartition the input. A stage with attempt 1 after a fetch failure tells you that an executor died, and that the stage before it ran again. A job that is two times slower than you expect frequently has a second action, such as a `count()` for a log line.",
 "mistake": "The usual mistake is a `count()` for a log line before the `write()`. The count is an action, so Spark reads and filters the full input for it, and then again for the write. The job takes about two times as long, and no error shows it. Count the actions of a job: if it has two, remove the extra one, or `cache()` the result on purpose before the first action.",
 "compare": {
  "title": "The same report, run eagerly in Kotlin and lazily in Spark",
  "a": {"label": "Kotlin List: each line runs now", "lang": "kotlin",
        "src": "val captured = payments.filter { it.status == \"CAPTURED\" }       // runs now: a new list\nval euros = captured.map { it.copy(amountEur = it.amountCents / 100.0) }  // runs now: another list\nval totals = euros.groupBy { it.merchantId }                         // runs now: a map of lists\n    .mapValues { (_, ps) -> ps.sumOf { it.amountEur } }\n// three full results in memory, each field of each payment carried along"},
  "b": {"label": "Spark DataFrame: nothing runs until collect", "lang": "kotlin",
        "src": "val captured = payments.where(col(\"status\").equalTo(\"CAPTURED\"))        // a plan, no rows read\nval euros = captured.withColumn(\"amount_eur\", col(\"amount_cents\").divide(100))  // a bigger plan\nval totals = euros.groupBy(\"merchant_id\").agg(sum(\"amount_eur\"))               // a bigger plan\ntotals.collectAsList()   // now: optimize, read 3 columns, push the filter, run 2 stages"},
  "note": "The Kotlin list makes the full result of each step before the next line runs, and it cannot know that only two fields matter. The Spark DataFrame grows a description at each line, so Spark sees the full chain at `collect()`. So it reads three columns of four and pushes the status filter into the Parquet reader. Each task does the filter, the euros and the partial sums in one pass."
 },
 "worked": {
  "title": "Predict a nightly job before it runs on the cluster",
  "steps": [
   {"say": "The job reads one day of payments (1 TB of Parquet), keeps the captured ones, adds them up for each merchant and writes the totals. Mark each step narrow or wide.", "lang": "kotlin",
    "code": "spark.read().parquet(\"s3a://lake/payments/day=1/\")               // read: input partitions\n    .where(col(\"status\").equalTo(\"CAPTURED\"))                      // narrow\n    .withColumn(\"amount_eur\", col(\"amount_cents\").divide(100))      // narrow\n    .groupBy(\"merchant_id\").agg(sum(\"amount_eur\"))                  // wide: Exchange\n    .write().parquet(\"s3a://lake/merchant_totals/day=1/\")           // the action"},
   {"say": "One wide step gives one shuffle and two stages. Stage 1 has one task for each 128 MiB of input, and stage 2 has one task for each shuffle partition.", "lang": "text",
    "code": "stage 1: 10^12 bytes / 134,217,728 bytes = 7,451 tasks   (read, filter, euros, partial sum)\nstage 2: spark.sql.shuffle.partitions     = 200 tasks     (final sum, write)\none job, 2 stages, 7,651 tasks (AQE off)"},
   {"say": "The cluster has 50 executors with 4 cores each: 200 slots. The waves are the tasks divided by the slots, rounded up.", "lang": "text",
    "code": "stage 1: ceil(7,451 / 200) = 38 waves; the last wave has 51 tasks, and 149 slots wait\nstage 2: ceil(200 / 200)   = 1 wave"},
   {"say": "Check the prediction on one hour of data before the full run. The plan has one `Exchange`. With AQE on, expect two jobs, and fewer than 200 tasks in stage 2 if the totals are small.", "lang": "kotlin",
    "code": "totals.explain()\n// +- Exchange hashpartitioning(merchant_id#.., 200), ENSURE_REQUIREMENTS"}
  ]
 },
 "lab": {
  "title": "Predict the stages, then count them",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l06/StageModel.kt", f"{lab}/main/kotlin/sfz/batch/l06/JobAnatomy.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 tests failed.",
   "Write `StageModel.stages`: a new stage starts at each `Wide` step, with its partition count. Then write `waves`.",
   "Write `JobAnatomy.shuffles`: walk the physical plan through `children()`, and keep each `ShuffleExchangeExec`.",
   "Write `stageCount`, `taskCount` and `SettlementReport.build`, with transformations only.",
   "Run the tests again. The last test checks your task counts against the run of Spark: [4, 4]."
  ],
  "hints": [
   "Ceiling division: `(tasks + slots - 1) / slots`.",
   "`scala.jdk.javaapi.CollectionConverters.asJava(plan.children())` gives a Java list. Recursion is the shortest walk.",
   "`taskCount` is `inputPartitions + shuffles(plan).sumOf { it.numPartitions() }`."
  ],
  "done_when": "All 8 tests in `StageModelTest` and `JobAnatomyTest` pass."
 },
 "drill": {
  "title": "Cut a pipeline into stages",
  "minutes": 4,
  "prompt": "Close the lab. Write a function of the input partitions and a list of narrow or wide steps. It returns the tasks of each stage. Use it on: 6 input partitions, filter, groupBy into 10 partitions, filter, join into 10 partitions.",
  "answer": {"lang": "kotlin", "src": "sealed interface Step\nobject Narrow : Step\ndata class Wide(val partitions: Int) : Step\n\nfun tasksPerStage(inputPartitions: Int, steps: List<Step>): List<Int> {\n    val stages = mutableListOf(inputPartitions)        // stage 1: one task for each input partition\n    for (step in steps) {\n        if (step is Wide) stages += step.partitions      // a shuffle starts a new stage\n    }\n    return stages\n}\n\n// tasksPerStage(6, listOf(Narrow, Wide(10), Narrow, Wide(10))) == [6, 10, 10]: 3 stages, 26 tasks\n// (a real join reads two inputs; this model has one input)\n"}
 },
 "recap": [
  "Transformations only grow a plan, and an action runs the full plan, each time it is called.",
  "Spark runs one task for each partition on one slot, and extra tasks wait in waves.",
  "A wide step needs a shuffle, the `Exchange`, which ends a stage: stages are the Exchanges plus one, and AQE can change the counts.",
  "A failed task reruns from its lineage, with 4 attempts by default, so the task must be deterministic.",
  "Lost shuffle files make Spark run the tasks that wrote them again, and then the stage that read them."
 ],
 "quiz": [
  {"q": "A job reads 6 input partitions, filters, groups by merchant with `spark.sql.shuffle.partitions = 10`, filters the totals and calls `collect()`. AQE is off. How many stages and tasks run?",
   "options": ["1 stage, 6 tasks", "3 stages, 26 tasks", "2 stages, 16 tasks", "2 stages, 12 tasks"],
   "answer": 2,
   "why": "Only the groupBy is wide, so the plan has one `Exchange` and two stages. Stage 1 runs 6 tasks, and stage 2 runs 10. The second filter is narrow, so it runs inside the tasks of stage 2 and adds no stage."},
  {"q": "A log shows that `val big = payments.where(...)` took 3 ms and `big.write().parquet(out)` took 40 minutes. When did Spark filter the rows?",
   "options": ["In the `where` line, which was fast", "Inside `write`, which ran the full plan",
               "In a background thread that `where` started", "Never, because the filter went into Parquet"],
   "answer": 1,
   "why": "`where` is a transformation, so it only added a step to the plan. `write` is an action, and it ran the read, the filter and the write. Pushdown can skip row groups, but the tasks still filter the rows that remain."},
  {"q": "A stage has 40 tasks of about one minute each. The cluster has 3 executors with 4 cores each. About how long does the stage take?",
   "options": ["4 minutes", "1 minute", "10 minutes", "40 minutes"],
   "answer": 0,
   "why": "3 times 4 is 12 slots. 40 tasks on 12 slots need 4 waves, so about 4 minutes. The last wave has 4 tasks, and 8 slots wait."},
  {"q": "An executor dies after stage 1 of a two-stage job is done. Stage 2 has not started. What does Spark run again?",
   "options": ["The full job, from the input files", "Stage 2 only, because stage 1 is done",
               "Nothing, because the shuffle files have three copies", "The stage 1 tasks of the dead executor, then stage 2"],
   "answer": 3,
   "why": "The shuffle files of stage 1 were on the local disk of the dead executor, in one copy, as the map output of MapReduce was. Stage 2 gets a fetch failure, and the scheduler reruns the stage 1 tasks that wrote the lost files. The tasks of the other executors keep their output.",
   "from": "batch-03"},
  {"q": "Which of these steps adds a stage boundary?",
   "options": ["`withColumn(\"amount_eur\", ...)`", "`distinct()`", "`where(col(\"status\").equalTo(\"CAPTURED\"))`", "`select(\"merchant_id\")`"],
   "answer": 1,
   "why": "`distinct()` keeps one copy of each row, so it must bring equal rows from each partition together. That needs a shuffle. The other three steps work on one partition at a time, so they run inside the current stage."}
 ],
 "terms": [
  {"term": "Transformation and action", "plain": "A transformation adds a step to a plan and runs nothing. An action asks for a result, so Spark runs the plan."},
  {"term": "Driver", "plain": "The JVM that runs your main(). It builds the plans and hands tasks to the executors."},
  {"term": "Executor", "plain": "A JVM on a worker machine that runs tasks in threads, one for each slot."},
  {"term": "Task", "plain": "One partition of data through the steps of one stage, on one slot."},
  {"term": "Stage", "plain": "A run of narrow steps between shuffles, with one task for each partition."},
  {"term": "Job", "plain": "The stages that Spark runs for one action."},
  {"term": "Narrow and wide step", "plain": "Narrow: each output partition needs one input partition. Wide: it needs rows from each input partition, so a shuffle."},
  {"term": "Lineage", "plain": "The recorded parents and functions that made a partition. Spark uses it to make the partition again."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why `df.count()` took 20 minutes, when each line that built `df` took milliseconds. The Spark UI shows two stages for it. Explain.",
  "answer": "Each line that built `df` was a transformation, which only adds a step to the plan, so it returned at once. `count()` is an action, so it ran the full plan: it read the files and applied each step. Spark cut that work into stages at each shuffle. Each task of stage 1 counted its own partition, and a shuffle took the partial counts to one task in stage 2, which added them. A second action, such as a `write()`, runs the full plan again."
 },
 "deeper": {
  "minutes": 10,
  "body": "The `*(1)` and `*(2)` of a physical plan come from whole-stage code generation. Spark writes Java source code for a chain of operators and compiles it while the job runs. It runs as one loop with no call between the operators. `explain(\"codegen\")` prints that code. A codegen stage is frequently the same as a scheduler stage, but one scheduler stage can hold more than one codegen stage.\n\nThe scheduler has two parts. The DAG scheduler walks the lineage back from the last RDD and cuts it into stages at each shuffle. It submits the stages whose parents are done. The task scheduler hands their tasks to free slots, and it prefers an executor that already has the data. The Web UI page of the Spark docs lists a state \"skipped\" for a stage. A stage whose shuffle files are still on disk from an earlier action does not run again."
 },
 "sources": [
  {"title": "Spark 4.1: Cluster mode overview", "url": SPARK + "cluster-overview.html"},
  {"title": "Spark 4.1: RDD programming guide", "url": SPARK + "rdd-programming-guide.html"},
  {"title": "Spark 4.1: Configuration", "url": SPARK + "configuration.html"},
  {"title": "Spark source, branch-4.1: DAGScheduler.scala", "url": "https://github.com/apache/spark/blob/branch-4.1/core/src/main/scala/org/apache/spark/scheduler/DAGScheduler.scala"},
  {"title": "Zaharia et al.: Resilient Distributed Datasets (NSDI 2012)", "url": "https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/zaharia"}
 ]
}


def estimate(L, videos):
    words = sum(len(s["body"].split()) for s in L["sections"])
    tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
    m = words / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + videos
    return 5 * round(m / 5), words


L["minutes"], WORDS = estimate(L, 5)
# the stage: the lesson in five steps, at the top of the page (brief/gen/batch06_stage.py)
from batch06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, L["minutes"], "minutes,", WORDS, "words")
