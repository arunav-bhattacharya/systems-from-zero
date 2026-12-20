"""Lesson batch-13, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch13.py

The running example: the nightly settlement pipeline of the payments company (extract, load, report) for one
logical date, 6 November 2026, in the virtual-time model of the lab (labs/sim, package sfz.batch.l13). The demos are
simulations with fixed random seeds, so each run on each computer prints the same lines. Each other fact comes from
a source that the text names. The runs are listed in brief/retrofit/batch-13.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l13/demo/"
AF = "https://airflow.apache.org/docs/apache-airflow/stable/"
MR = "https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/"
SPARK = "https://spark.apache.org/docs/4.1.0/configuration.html"

# ------------------------------------------------------------------ part 1
S0 = """Start each job when the jobs that it needs end, not at a fixed time. A program that does this is a workflow orchestrator, and the plan that it follows is a DAG.

Each night, three jobs settle the payments of the day with the shops:

1. `extract` imports the settlement file that the bank sends overnight.
2. `load` adds up the payments and writes the total of the day into `daily_totals`.
3. `report` reads that total for the accountants.

The plain plan is cron, with fixed times: import at 00:30, report at 02:00. The gap is a guess. The box plays 30 nights in a simulation. The file usually lands near 00:30, sometimes hours late, and the import takes 40 to 80 minutes. Cron built 2 of 30 reports from a partial import, on night 4 and night 25. No run failed, so nobody saw it.

A DAG, a directed acyclic graph, writes down the order. Each job is a node, and each arrow means "must finish before". No chain of arrows comes back to its start, so an order always exists that runs each job after its inputs. In the box, the DAG started the report when the import ended. It was wrong on 0 of 30 nights. Its median report time was 01:52, earlier than cron, and its latest was 03:33, on a late night.

Each run of a DAG has a logical date: the day of data that it processes. The run for 6 November starts in the early hours of 7 November. After a crash it can run at noon, and in a backfill months later. The logical date stays 6 November.

Apache Airflow is the common orchestrator; its docs show version 3.4.1. Dagster and Prefect are two others. Each one keeps a record of each run: its logical date, its tasks and their attempts. Cron keeps none, and it does not retry a job that died.

Next action: run `CronVsDagDemo`, and write the number of wrong cron reports that you expect before you read it."""


def night(dag):
    def draw(s, x, y):
        s.line(x + 10, y + 60, x + 310, y + 60, "axis")
        for t, xx in (("00:00", 10), ("02:00", 110), ("04:00", 210)):
            s.line(x + xx, y + 56, x + xx, y + 64, "axis")
            s.text(x + xx + (14 if xx == 10 else 0), y + 80, t, "cap mute")
        # file lands 02:09 (x=117), import done 03:01 (x=161)
        s.rect(x + 117, y + 46, 44, 12, "card peach", rx=3)
        s.text(x + 139, y + 100, "import 02:09 to 03:01", "cap mute")
        if dag:
            s.card(x + 170, y + 8, 120, 32, "report 03:11", "mint", "lbl")
            s.line(x + 166, y + 52, x + 196, y + 42, "ln", True)
        else:
            s.card(x + 40, y + 8, 120, 32, "report 02:10", "acc", "lbl")
            s.line(x + 110, y + 42, x + 116, y + 54, "ln", True)
    return draw


L0 = ("Two versions of night 4. The settlement file lands at 02:09 and the import runs to 03:01. Cron starts the report "
      "at 02:00 and it is ready at 02:10, from a partial day. The DAG starts the report after the import, and it is ready at 03:11.")
FIG0 = figure(
    "Late night: cron reports before the import ends",
    "Night 4 of `CronVsDagDemo` on one clock from midnight. The pale bar is the import.",
    compare(L0, 108, ("Cron at 02:00", night(False)), ("DAG: after the import", night(True))),
    compare(L0, 108, ("Cron at 02:00", night(False)), ("DAG: after the import", night(True)), wide=False),
    "From `CronVsDagDemo`: a simulation with a fixed seed, so each computer prints the same nights.")

# ------------------------------------------------------------------ part 2 (the video "idempotent-backfill" sits here)
S1 = """Make each task safe to run twice: read the input of its own logical date, and replace its own output. Then a retry is harmless. Such a task is idempotent.

Each layer of a batch system retries, so each task runs twice sooner or later. The dangerous case is a task that did its write and then died before it reported success. Its machine was taken back, or the network lost its "done". The orchestrator sees a failed attempt, and it cannot undo a write in another system. So it runs the task again.

The box plays that night for 6 November. `extract` copies 235 payments. The first attempt of `load` writes the total, and then its worker dies. The orchestrator waits 5 minutes and runs `load` again. Two versions of `load` run the same night:

- `INSERT INTO`, which appends: `daily_totals` then had 2 rows, and the report said 11,949,314 cents.
- An overwrite of the partition of the day: 1 row, and the report said 5,974,657 cents, the total of the source.

Over 90 nights, with a chance of 20% that a load crashes after its write, 21 nights were hit. The appending pipeline ended 28.0% too high, with 21 wrong days. The overwriting pipeline was exact. Each run of both pipelines ended as a success.

Three rules make a task idempotent:

1. Read a fixed input: the partition of the logical date. Never "the latest data" or `now()`.
2. Write by replacing that day. Use `INSERT OVERWRITE ... PARTITION`, a delete and insert in one transaction, a `MERGE` on the day, or one Iceberg commit.
3. Make the output appear in one step, so a crash leaves the old result or the new one.

The Airflow best-practices guide says it too: "Replace it with UPSERT", read "from a specific partition", and never use `now()` for the critical computation.

Next action: run `RetryDemo`, and write the report total of each load before you read it."""


def totals(over):
    def draw(s, x, y):
        s.text(x + 160, y + 8, "daily_totals, 2026-11-06", "cap mute")
        if over:
            s.card(x + 60, y + 18, 200, 34, "5,974,657", "mint", "lbl")
            s.text(x + 160, y + 78, "attempt 2 replaced attempt 1", "cap mute")
            s.text(x + 160, y + 98, "report: 5,974,657 cents", "lbl")
        else:
            s.card(x + 60, y + 18, 200, 34, "5,974,657", "lilac", "lbl")
            s.card(x + 60, y + 56, 200, 34, "5,974,657", "acc", "lbl")
            s.text(x + 160, y + 112, "report: 11,949,314 cents", "lbl")
    return draw


L1 = ("Two versions of daily_totals for 6 November after a load that crashed after its write and ran again. With "
      "INSERT INTO, the table has two rows of 5,974,657, and the report says 11,949,314 cents. With an overwrite of the "
      "partition, it has one row, and the report says 5,974,657 cents.")
FIG1 = figure(
    "The retry of an append adds a second row",
    "The partition of 6 November after the crash and the retry. One card is one row, in cents.",
    compare(L1, 120, ("INSERT INTO (append)", totals(False)), ("Overwrite the partition", totals(True))),
    compare(L1, 120, ("INSERT INTO (append)", totals(False)), ("Overwrite the partition", totals(True)), wide=False),
    "From `RetryDemo`, a simulation with a fixed seed. The accent marks the row that the retry added.")

# ------------------------------------------------------------------ part 3
S2 = """Know which layer reruns what. Three layers schedule a batch job, and each one retries its own unit of work.

| Layer | Example | It schedules | It reruns |
|---|---|---|---|
| Orchestrator | Airflow | tasks of a DAG, for a logical date | a failed task, up to its `retries` |
| Engine | Spark | stages and tasks of one job | a failed Spark task, up to `spark.task.maxFailures` |
| Resource manager | Kubernetes, YARN | programs on machines, with CPU and memory | a lost container, on another machine |

The Spark driver cuts a job into stages, and each stage into tasks. When a task fails, the driver runs it again on an executor. The Spark 4.1 docs give `spark.task.maxFailures` a default of 4, which allows 3 retries of one task. Airflow never sees those tasks. It sees only that the Spark job ended, or failed.

The resource manager places programs on machines. A Spark driver on Kubernetes asks it for executors. When two jobs ask for more cores than the cluster has, the manager can make one wait, or take cores back from a low-priority job. That is preemption, and it kills the tasks of that job. Batch work is a common victim, because it can run again.

So a write can happen two times in more than one way. A Spark task that writes to an outside system and then dies runs again inside the engine. An Airflow task whose worker dies runs again inside the orchestrator. The rules of idempotence above cover both, because the task, not the layer, decides what a second run does.

When a run goes wrong, find the layer first. A task that Airflow shows as failed is an orchestrator matter. A stage that took long in the Spark UI is an engine matter. A pod that waited for a node is a resource matter.

Next action: write, for your own batch platform, the name of each of the three layers."""

# ------------------------------------------------------------------ part 4
S3 = """Start a second copy of a slow task when its machine is slow. When its slice of data is large, a copy does not help: split the data. Spark calls the copy speculative execution.

A stage ends when its slowest task ends. One slow task, a straggler, holds back each stage after it. 

The MapReduce paper of 2004 gives causes. A bad disk read at 1 MB/s in place of 30 MB/s, and other work shared the machine. A bug switched off the processor caches, which made machines over a hundred times slower. Its fix was a backup task near the end of a job. Without backup tasks, its sort took 1,283 seconds, 44% longer than with them. The paper says that the backups cost no more than a few percent of extra resources.

Spark has the same rule, off by default. The Spark 4.1 docs give the settings:

- `spark.speculation`: false.
- `spark.speculation.quantile`: 0.9, the part of the tasks that must end first.
- `spark.speculation.multiplier`: 3, how many times slower than the median a task must be.
- `spark.speculation.efficiency.enabled`: true since 3.4, so Spark copies only a task that is slow for its data.

The box plays one stage of 200 tasks on 20 slots, in simulated seconds. A healthy stage takes 40 seconds. One machine of 2 slots ran 30 times slower, and the stage took 120 seconds. With speculation it took 48 seconds: the 2 copies ran on healthy slots and won. With one task that holds 30 times the data, it took 144 seconds with or without speculation. The copy read the same large slice.

That second case is skew, from the lesson on the optimizer and skew. The fix is to split the key: let AQE split a skewed join, or salt the key. Speculation splits nothing.

Speculation also runs the same task twice at the same time. So a task that writes to a database or calls a partner service needs the rules of idempotence before you switch it on.

Next action: run `SpeculationDemo`, and say which case speculation rescues before you read the table."""


def fig3(wide):
    return bars([("healthy stage", 40, "40 s", "mint"),
                 ("slow machine", 120, "120 s", "lilac"),
                 ("slow machine, copies", 48, "48 s", "mint"),
                 ("skewed task", 144, "144 s", "lilac"),
                 ("skewed task, copies", 144, "144 s", "lilac")], 144,
                "Bars of stage time in simulated seconds: a healthy stage 40, a slow machine 120 and 48 with speculation, "
                "a skewed task 144 and still 144 with speculation.", 4, wide=wide)


FIG3 = figure(
    "A copy rescues a slow machine, not a skewed task",
    "Time of one stage of 200 tasks on 20 slots, in simulated seconds, without and with speculative copies.",
    fig3(True), fig3(False),
    "From `SpeculationDemo`, a simulation of the Spark rule (quantile 0.9, multiplier 3). The times are the same on each computer.")

# ------------------------------------------------------------------ part 5
S4 = """Rerun past logical dates with a backfill, and cap how many runs go at once. A backfill is safe only when each task reads its own day and replaces its own day.

A bug in the fee code was live for 90 days. The fix corrects tonight, and the 90 past days still need a new run each. Airflow 3 runs a backfill itself:

```bash
airflow backfill create --dag-id settlement \\
    --from-date 2026-08-09 --to-date 2026-11-06 \\
    --reprocess-behavior completed --max-active-runs 8
```

The Airflow docs give the meaning of the flags:

- `--reprocess-behavior`: `none` creates runs only for days with no run, `failed` adds days whose run failed, `completed` reruns each day.
- `--max-active-runs`: how many runs of the backfill go at once.
- `--run-backwards`: the newest days first.

The cap matters. The docs say that the scheduler does not lower the priority of backfill tasks against other runs. With no cap, a backfill competes with tonight's jobs.

The time comes in waves. The box schedules 365 daily runs of 20 minutes. With 16 at a time, the backfill took 23 waves, 7.7 hours. With 4 at a time, 30.7 hours, and with 1 at a time, 121.7 hours. Run backwards with 16 at a time, the newest week was ready after 0.3 hours.

The orchestrator cannot tell if a backfill is safe. The tasks decide. In the box, a full backfill run twice, as `completed` does after a partial failure, gave 2.00 times the source with the appending load. The overwriting load stayed at 1.00. Three faults make a backfill unsafe:

1. A task that appends doubles each day that runs again.
2. A task that reads "the latest partition" or `now()` copies today into each past day. The lab has one.
3. A task with an outside effect, such as an email to each shop, repeats it for each day.

Put an effect like the email into its own task, which records what it sent.

Next action: run `BackfillDemo`, and work out the waves for 16 at a time before you read the output."""


def fig4(wide):
    return bars([("1 at a time", 121.7, "121.7 h", "lilac"),
                 ("4 at a time", 30.7, "30.7 h", "lilac"),
                 ("16 at a time", 7.7, "7.7 h", "lilac")], 121.7,
                "Bars of the time of a backfill of 365 daily runs of 20 minutes: 121.7 hours with 1 run at a time, "
                "30.7 hours with 4, 7.7 hours with 16.", 2, wide=wide)


FIG4 = figure(
    "16 runs at a time finish a year in 7.7 hours",
    "Time until the last of 365 daily runs of 20 minutes ends, by the number of runs at a time, in hours.",
    fig4(True), fig4(False),
    "From `BackfillDemo`, on virtual time: 23 waves of 20 minutes for 16 at a time. A real cluster must have room for 16 runs.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-13",
 "format": 2,
 "title": "Orchestrating batch work: DAGs, retries and backfills",
 "minutes": 0,
 "goal": "By the end, you can run a nightly pipeline as a DAG and make each task safe to run twice. You can tell a slow machine from skew. You can also plan a backfill that is safe and leaves room for tonight's jobs.",
 "before": [
  {"id": "batch-04", "idea": "A partition is one slice of a table, here one day, that a job can read or replace alone."},
  {"id": "batch-08", "idea": "Skew puts one large key into one task, and AQE or a salted key splits it."}
 ],
 "warmup": {
  "q": "Each night, a job adds one row to `daily_totals`: the total of the day. One night, its worker dies right after the row is saved and before it reports success. The orchestrator runs the job again, and it ends. What does `daily_totals` hold for that day?",
  "options": ["One row: the orchestrator undoes the failed attempt first", "Two rows: the day counts twice",
              "No row: the failed attempt is cancelled with its row", "One row: the table refuses a second row for a day"],
  "answer": 1,
  "why": "The first attempt saved its row, and nothing undoes a write in another system. In `RetryDemo`, the appending load ended with 2 rows and a report of 11,949,314 cents, two times the source. An overwrite of the partition of the day ends with 1 row."
 },
 "sections": [
  {"h": "A DAG waits; cron guesses", "body": S0, "figure": FIG0,
   "refs": [{"title": "Apache Airflow: DAGs", "url": AF + "core-concepts/dags.html", "kind": "docs"}],
   "try": {"title": "Cron's guess against a DAG", "minutes": 3,
    "steps": ["From the `labs` folder, run the command of the box. It plays 30 nights in about one second.",
              "Before the output comes, write how many cron reports are wrong, and if any cron run fails.",
              "Compare the median time of the DAG reports with 02:10."],
    "code": kt(D + "CronVsDagDemo.kt", "sfz.batch.l13.demo.CronVsDagDemoKt"),
    "expect": "```text\nnight  file lands  import done  cron report (02:00)        DAG report\n    1       00:33        01:34  02:10, right               01:44, right\n    2       00:41        01:54  02:10, right               02:04, right\n    3       00:40        01:35  02:10, right               01:45, right\n    4       02:09        03:01  02:10, read a partial day  03:11, right\n   25       02:41        03:23  02:10, read a partial day  03:33, right\n(nights 4 to 30 not shown unless cron got them wrong)\ncron: 2 of 30 reports built from a partial import; every report ready at 02:10\nDAG:  0 of 30 wrong; reports ready at a median 01:52, the latest at 03:33\n```\n\nThe seed is fixed, so you get the same nights."}},
  {"h": "A retry needs a task safe to run twice", "body": S1, "figure": FIG1,
   "refs": [{"title": "Apache Airflow: Best practices, reducing DAG complexity and idempotency", "url": AF + "best-practices.html", "kind": "docs"}],
   "try": {"title": "Crash a load after its write", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box. The pipeline is in `Model.kt` next to it.",
              "Before the output comes, write the report total of each load.",
              "Find the line of the 90 nights, and the number of wrong days of each load."],
    "code": kt(D + "RetryDemo.kt", "sfz.batch.l13.demo.RetryDemoKt"),
    "expect": "```text\nload = append (INSERT INTO)\n  minute   5  extract   attempt 1: staging has 235 payments, ok\n  minute  15  load      attempt 1: wrote its total, daily_totals now has 1 row(s), then the worker died\n  minute  20  scheduler retries load after 5 minutes\n  minute  30  load      attempt 2: wrote its total, daily_totals now has 2 row(s), ok\n  minute  35  report    attempt 1: reports the day as 11,949,314 cents\n  the source says 5,974,657 cents\nload = overwrite the partition\n  minute   5  extract   attempt 1: staging has 235 payments, ok\n  minute  15  load      attempt 1: wrote its total, daily_totals now has 1 row(s), then the worker died\n  minute  20  scheduler retries load after 5 minutes\n  minute  30  load      attempt 2: wrote its total, daily_totals now has 1 row(s), ok\n  minute  35  report    attempt 1: reports the day as 5,974,657 cents\n  the source says 5,974,657 cents\n90 nights, each load crashing after its write with chance 20% (sometimes twice): 21 nights hit\n  append    total     720,540,797 cents, +28.0% against the source, 21 wrong days\n  overwrite total     563,126,222 cents, +0.0% against the source, 0 wrong days\n```"}},
  {"h": "Three layers, three kinds of retry", "body": S2,
   "no_figure": "Three layers with the same three properties (example, what it schedules, what it reruns): the part gives them as a table. A drawing of the three would be the same grid of words.",
   "refs": [{"title": "Apache Spark 4.1: Configuration (spark.task.maxFailures)", "url": SPARK, "kind": "docs"}]},
  {"h": "Speculation: slow machine or skew", "body": S3, "figure": FIG3,
   "refs": [{"title": "Dean and Ghemawat: MapReduce (OSDI 2004), section 3.6 and 5.3", "url": MR, "kind": "read"},
            {"title": "Apache Spark 4.1: Configuration (spark.speculation)", "url": SPARK, "kind": "docs"}],
   "try": {"title": "Speculate on two kinds of straggler", "minutes": 3,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Before the table comes, write which case speculation rescues.",
              "Read the function `stage`: find when the rule starts a copy, and which copy wins."],
    "code": kt(D + "SpeculationDemo.kt", "sfz.batch.l13.demo.SpeculationDemoKt"),
    "expect": "```text\nstage of 200 tasks, 20 slots           no speculation        speculation\none slow machine (2 slots, 30x)              120.0 s            48.0 s   (2 speculative copies)\none skewed task (30x the data)               144.0 s           144.0 s   (1 speculative copy)\na healthy stage takes 40.0 s\n```\n\nThe rule waits until 90% of the tasks end, then copies a task that runs more than 3 times the median. The copy that ends first wins."}},
  {"h": "Backfills: waves, caps and safety", "body": S4, "figure": FIG4,
   "refs": [{"title": "Apache Airflow 3: Backfill", "url": AF + "core-concepts/backfill.html", "kind": "docs"}],
   "try": {"title": "Size a year of backfill", "minutes": 3,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Before the output comes, work out the waves for 16 runs at a time: 365 divided by 16, rounded up.",
              "Compare the two lines of the backfill that ran twice."],
    "code": kt(D + "BackfillDemo.kt", "sfz.batch.l13.demo.BackfillDemoKt"),
    "expect": "```text\n365 daily runs of 20 minutes:\n  max active runs  1: done after 121.7 h; the newest week is ready after 121.7 h, or   2.3 h with run backwards\n  max active runs  4: done after  30.7 h; the newest week is ready after  30.7 h, or   0.7 h with run backwards\n  max active runs 16: done after   7.7 h; the newest week is ready after   7.7 h, or   0.3 h with run backwards\nbackfill run twice, load = append    total is 2.00 times the source\nbackfill run twice, load = overwrite total is 1.00 times the source\n```\n\n23 waves of 20 minutes is 7.7 hours."}}
 ],
 "analogy": "Picture the coffee counter with order slips on a rail, now with breakfast orders: grind before brew, toast before the sandwich. The expediter calls each step when its inputs are ready: that is the DAG. A barista puts a latte on the tray and is called away before saying \"done\". So the expediter calls the latte again, and a second barista who adds a cup leaves two lattes on the tray. A barista who replaces the cup at the place of the slip number leaves one. The picture breaks at the backfill: a counter cannot make last month's orders again, but a pipeline can, if each day's input is still stored.",
 "in_your_world": "You meet this in each Airflow, Dagster or Prefect project, and in any cron job that writes to a database. Open your DAGs and look for `retries` on a task that runs `INSERT INTO` or calls a partner service. Before a backfill, check that each task reads its own logical date and replaces its own output, and set `--max-active-runs`.",
 "mistake": "The usual mistake is to switch on retries, or to run a backfill, for tasks that append. `retries=3` feels safe, and each run ends green. But each attempt that died after its write leaves its rows, and the next attempt adds them again. Fix the task first. Read the partition of the logical date, and replace that day in one step. Put emails and partner calls into a task that records what it did, and then switch on retries.",
 "worked": {
  "title": "Make a load safe to retry",
  "steps": [
   {"say": "Start from the load that appends. A retry after a crash adds a second row for the day.", "lang": "kotlin",
    "code": "fun appendDailyTotal(ctx: RunContext) {\n    val total = ctx.warehouse.read(\"staging\", ctx.logicalDate).sum()\n    ctx.warehouse.append(\"daily_totals\", ctx.logicalDate, listOf(total))\n}"},
   {"say": "Replace the partition of the logical date. One line is different, and a second run leaves what one run leaves.", "lang": "kotlin",
    "code": "fun overwriteDailyTotal(ctx: RunContext) {\n    val total = ctx.warehouse.read(\"staging\", ctx.logicalDate).sum()\n    ctx.warehouse.overwrite(\"daily_totals\", ctx.logicalDate, listOf(total))\n}"},
   {"say": "In a warehouse, the same fix is one statement that replaces the day, in place of `INSERT INTO`.", "lang": "sql",
    "code": "INSERT OVERWRITE TABLE daily_totals PARTITION (day = '2026-11-06')\nSELECT sum(amount_cents) FROM staging WHERE day = '2026-11-06';"}
  ]
 },
 "lab": {
  "title": "A DAG runner with retries and backfills",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/batch/l13/Dag.kt", f"{lab}/main/kotlin/sfz/batch/l13/Runner.kt",
            f"{lab}/main/kotlin/sfz/batch/l13/PaymentTasks.kt", f"{lab}/main/kotlin/sfz/batch/l13/Warehouse.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.batch.l13.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 failed on a `TODO`.",
   "Write `Dag.topologicalOrder` with Kahn's algorithm. Ready tasks go in id order, and a cycle throws `IllegalArgumentException`.",
   "Write `DagRunner.run`: each attempt adds the task minutes, and a failed attempt waits `retryDelayMinutes`.",
   "Write `DagRunner.backfill`: give each day to the slot that is free first.",
   "Write `overwriteDailyTotal`. Run all tests, also the jqwik property test with 30 random crash patterns."
  ],
  "hints": [
   "Kahn: count the unfinished dependencies of each task, keep the ready ids in a `sortedSetOf<String>()`, and take `ready.first()`.",
   "In `run`, `runCatching { task.action(RunContext(logicalDate, attempt, warehouse)) }.isSuccess`. A task whose dependency did not succeed is `UPSTREAM_FAILED` with 0 attempts.",
   "In `backfill`, keep `LongArray(maxActiveRuns)` of the minute when each slot is free, and pick `freeAt.indices.minBy { freeAt[it] }`."
  ],
  "done_when": "All 13 tests in `DagRunnerTest` and `BackfillTest` pass."
 },
 "drill": {
  "title": "Size and check a backfill",
  "minutes": 4,
  "prompt": "Close the lab. A DAG must rerun 90 days, and each run takes 20 minutes. Work out the wall time with 4 runs at a time. Then name the two faults of a task that make a rerun unsafe, and write the Airflow command.",
  "answer": {"lang": "text", "src": "waves: ceil(90 / 4) = 23, so 23 x 20 minutes = 460 minutes, about 7.7 hours\n\nunsafe: a task that appends (INSERT INTO), and a task that reads the latest data or now()\n\nairflow backfill create --dag-id settlement \\\n    --from-date 2026-08-09 --to-date 2026-11-06 \\\n    --reprocess-behavior completed --max-active-runs 4\n"}
 },
 "recap": [
  "A DAG starts each job when its inputs end: it was wrong on 0 of 30 nights, and cron on 2.",
  "A retry is safe only for an idempotent task: read the logical date, replace that day, make the output appear in one step.",
  "The orchestrator, the engine and the resource manager each rerun their own unit, and the task decides what a second run does.",
  "Speculation rescued a slow machine (120 to 48 seconds) and not a skewed task (144 seconds), because skew needs a split key.",
  "A backfill runs in waves under `--max-active-runs`, and it is safe only when each run reads and replaces its own day."
 ],
 "quiz": [
  {"q": "An Airflow task starts a Spark job on Kubernetes. One executor is lost in the middle of a stage. Who reruns the lost Spark tasks?",
   "options": ["Airflow, which retries the full task", "Kubernetes, which restarts the executor with the same tasks",
               "The Spark driver, which reruns the tasks on other executors", "Nobody: the job fails and starts again"],
   "answer": 2,
   "why": "Spark tasks belong to the engine. The driver reruns a failed task, up to `spark.task.maxFailures` attempts (4 by default in Spark 4.1). Airflow sees only the end of the job, and Kubernetes only places containers."},
  {"q": "In a join stage, one task runs for 40 minutes while 199 tasks end in 30 seconds. That task read 30% of the data. A teammate sets `spark.speculation=true`. What happens?",
   "options": ["A copy reads the same 30% and is as slow", "The copy ends in about 30 seconds",
               "Spark splits the large task into small ones", "Nothing, because speculation needs dynamic allocation"],
   "answer": 0,
   "why": "This is skew: the task is slow because its slice is large. In `SpeculationDemo`, the skewed stage took 144 seconds with and without a copy. AQE skew join or a salted key splits the slice.",
   "from": "batch-08"},
  {"q": "A load reads the newest partition of `staging`, whatever its day, and replaces the partition of the run's logical date. You backfill 6 November. Is that safe?",
   "options": ["Yes, because it replaces its day", "No, because it writes today's payments into 6 November",
               "Yes, if `--max-active-runs` is 1", "No, because a replace is not idempotent"],
   "answer": 1,
   "why": "The write is right and the input is wrong. Each backfilled day gets the total of today. The lab test `a load that reads the newest partition copies today's total into every backfilled day` shows it."},
  {"q": "A backfill of 365 runs of 20 minutes uses `--max-active-runs 16` and `--run-backwards`. When is the newest week ready?",
   "options": ["After about 7.7 hours", "After about 20 minutes, in the first wave",
               "After about 2.3 hours", "Only when all runs end"],
   "answer": 1,
   "why": "Backwards puts the newest days first, and 16 runs at a time hold more than a week. `BackfillDemo` printed 0.3 hours. The full backfill ends after 23 waves, 7.7 hours."},
  {"q": "Why does the orchestrator not undo the write of a failed attempt before the retry?",
   "options": ["It undoes it only with `retries` above 0", "It knows only that the attempt did not report success",
               "It undoes it when the table is partitioned", "It waits for the warehouse to roll back"],
   "answer": 1,
   "why": "The orchestrator starts a task and waits for its result. The write went to another system, which the orchestrator cannot see into. So the task itself must make a second run harmless."}
 ],
 "terms": [
  {"term": "DAG", "plain": "A directed acyclic graph: jobs and \"must finish before\" arrows with no cycle."},
  {"term": "Workflow orchestrator", "plain": "A program that runs DAGs, starts each task when its inputs end, retries and keeps a record of runs."},
  {"term": "Logical date", "plain": "The day of data that a run processes, which is not the moment when it runs."},
  {"term": "Idempotent task", "plain": "A task that leaves the same result after two runs as after one."},
  {"term": "Straggler", "plain": "One slow task that holds back the end of its stage."},
  {"term": "Speculative execution", "plain": "A second copy of a slow task on another slot; the first copy to end wins."},
  {"term": "Backfill", "plain": "Runs of a DAG for past logical dates, to fix or fill history."},
  {"term": "Preemption", "plain": "A resource manager takes cores back from a running low-priority job and kills its tasks."}
 ],
 "explain_back": {
  "prompt": "A teammate set `retries=3` on each Airflow task, and the monthly totals now come out a little high. Each run is green. Explain why, and what to change.",
  "answer": "A retry runs a task again when an attempt did not report success. Some attempts did their write and then died: a worker was taken back or the network lost the result. The load uses `INSERT INTO`, so the next attempt added the day again, and the orchestrator cannot undo a write in the warehouse. Each run ends green because the last attempt succeeded. Change the load so that it reads only the partition of its logical date and replaces that partition in one step, for example with `INSERT OVERWRITE` or a `MERGE` on the day. Move emails and partner calls into their own task that records what it did. Then the retries are safe, and a backfill of the bad days repairs them."
 },
 "deeper": {
  "minutes": 8,
  "body": "The MapReduce paper also killed 200 of 1,746 worker processes in the middle of its sort. The scheduler restarted them, the lost map work ran again, and the sort ended in 933 seconds, 5% slower than normal. A rerun of a task from its fixed input is safe inside an engine because the engine controls the input and the output.\n\nSpark 4.1 also has `spark.speculation.minTaskRuntime`, 100 ms by default, so very short tasks get no copy. The efficiency check of Spark 3.4 compares the data rate of a task with the average rate of the stage."
 },
 "sources": [
  {"title": "Apache Airflow: Backfill", "url": AF + "core-concepts/backfill.html"},
  {"title": "Apache Airflow: Best practices", "url": AF + "best-practices.html"},
  {"title": "Dean and Ghemawat: MapReduce: Simplified Data Processing on Large Clusters (OSDI 2004)", "url": MR},
  {"title": "Apache Spark 4.1: Configuration", "url": SPARK}
 ]
}


def words(s):
    return len(s.replace("`", "").split())


prose = sum(words(s["body"]) for s in L["sections"])
tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
video = 4   # the video idempotent-backfill, about 4 minutes
est = prose / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + video
L["minutes"] = int(5 * round(est / 5))
# the stage: the lesson in five steps, at the top of the page (brief/gen/batch13_stage.py), added by another agent
from batch13_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    out = ROOT / "content/lessons/batch-13.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, "prose words", prose, "estimate", round(est, 1), "->", L["minutes"])
