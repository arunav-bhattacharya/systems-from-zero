"""Lesson batch-15, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch15.py

The running example: the 4 TB payments table of the track and five pieces of work on it, plus one query (captured
payments per day and shop category) in DuckDB 2.0.0 (JDBC) and Spark 4.1.4 (local mode, JDK 21) in labs/bigdata,
sfz.batch.l15. Timings come from three runs on the test Mac (Apple M2 Max, 12 cores, 32 GiB). The demos write under
labs/bigdata/build/l15. The runs and sources are listed in brief/retrofit/batch-15.md. No video for this lesson.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, flow, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = f"./gradlew :bigdata:demo -Pmain={main}"
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l15/demo/"
TIGANI = "https://motherduck.com/blog/big-data-is-dead/"
MAC = "https://duckdb.org/2026/03/11/big-data-on-the-cheapest-macbook.html"
DUCK2 = "https://duckdb.org/2026/10/21/announcing-duckdb-200"
TRINO = "https://trino.io/docs/current/object-storage/metastores.html"
TRINOFT = "https://trino.io/docs/current/admin/fault-tolerant-execution.html"
CH = "https://clickhouse.com/docs/engines/table-engines/mergetree-family/mergetree"

# ------------------------------------------------------------------ part 1
S0 = """Size each query by the bytes that it reads after the skips, not by the size of the table. Then divide by the speed of one machine, and check the memory.

"The payments table is 4 TB, so we need Spark" sizes the wrong thing. The table covers 3 years, one partition per day, with 60 columns of similar size. Take the monthly finance report, which reads 4 columns of the last 30 days:

1. Skip partitions. 30 of 1,095 days leaves 110 GB.
2. Skip columns. Parquet stores each column apart, so 4 of 60 columns leaves 7.3 GB.
3. Divide by the scan speed of one machine: the slower of its cores and its storage.
4. Check the working set: what the query must hold in memory at once. For a total per group it is small. For a join of two years against two years it can be hundreds of GB.

The box measures step 3 on the test Mac. DuckDB summed 2 columns of 10,000,000 payments, 50 MB compressed, from files in the page cache. In three runs, 1 thread decoded 606 to 617 MB/s, and 12 threads 2.8 to 4.3 GB/s. The demo also assumes a cloud machine that reads object storage at 1.5 GB/s. Then it works out five workloads:

| Workload | Reads | Test Mac | Cloud machine |
|---|---|---|---|
| Monthly finance report | 7.3 GB | 1.7 to 2.7 s | 4.9 s |
| Ad hoc disputes of one shop | 133.3 GB | 31 to 48 s | 89 s |
| Dashboard, 40 users at once | 21.9 GB | 206 to 318 s | 585 s |
| Nightly settlement of a week | 5.1 GB | 1.2 to 1.9 s | 3.4 s |
| Fraud feature backfill, 3 years | 2,000 GB | 471 to 726 s | 1,333 s |

Then route. If one machine meets the time budget and holds the working set, use one machine. Otherwise use a cluster, sized by the larger of the two needs. The dashboard is the case to watch: each query is small, but 40 users share one machine.

Next action: run `LaptopNumbersDemo`, and guess which of the five workloads need more than one machine before you read the table."""


def fig0(wide):
    return flow("Flow in four steps: a 4 TB table over 3 years and 60 columns; 110 GB after keeping 30 of 1,095 days; "
                "7.3 GB after keeping 4 of 60 columns; 1.7 to 2.7 seconds on the test Mac.",
                [("4 TB", ("the full table", "3 years, 60 columns"), "stone"),
                 ("110 GB", ("30 days", "keep 30 of 1,095 days"), "peach"),
                 ("7.3 GB", ("4 columns", "keep 4 of 60 columns"), "lilac"),
                 ("1.7 to 2.7 s", ("test Mac", "on the test Mac"), "acc")], wide=wide)


FIG0 = figure(
    "The finance report reads 7.3 GB of a 4 TB table",
    "The bytes of the monthly finance report after each skip, then the time to scan them.",
    fig0(True), fig0(False),
    "Bytes by arithmetic on a 4 TB table; the time from `LaptopNumbersDemo`, three runs on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """On one machine, DuckDB answers a small query many times faster than Spark, because Spark pays the costs of a cluster on each query.

The box writes 10,000,000 payments as 106 MB of Parquet in 8 files, and 500 shops. The question: captured payments and money per day and per shop category (`mcc`). It is a filter, a join and a group-by. Both engines run on the same 12 cores of the test Mac, and both return the same 140 rows. In three runs:

- DuckDB: 42 to 47 ms on the first run, 26 to 32 ms after.
- Spark in local mode: 3,652 to 3,837 ms on the first run, and 413 to 450 ms at best.
- Spark also took 1,485 to 1,597 ms to start the session.
- The best run of Spark took 13 to 17 times the best run of DuckDB.

DuckDB is a library inside your program. It reads the column chunks that it needs and decodes them into vectors of values. Then it runs the filter, the hash join and the totals in C++. All threads share one hash table, and nothing leaves the process.

Spark does what The Spark execution model described, because it is built for many machines. The driver plans the query, cuts it into stages around the shuffle and schedules tasks on executors. Each task writes shuffle files for the next stage, even on one laptop. The first run is slow because the JVM loads classes and compiles code, and Spark generates code for the query.

Each of those costs buys something on a cluster: tasks that can run again on another machine, and shuffles spread over many disks. On one machine they buy nothing. So fixed costs decide small queries, and the speed of many machines decides large ones. On the test Mac, at 2.8 to 4.3 GB/s, a budget of 10 minutes covers about 1.7 to 2.6 TB read. Past that, or past a working set of 32 GiB, a cluster pays off.

DuckDB 2.0, from October 2026, is a long-term support release. Its announcement names asynchronous reads of Parquet on object storage, and a `CONNECT` statement for a remote DuckDB.

Next action: run `SameQueryDemo`, and predict the ratio of the best Spark time to the best DuckDB time."""


def fig1(wide):
    return bars([("Spark: start the session", 1580, "1,580 ms", "stone"),
                 ("Spark: first run", 3837, "3,837 ms", "lilac"),
                 ("Spark: best run", 413, "413 ms", "lilac"),
                 ("DuckDB: best run", 31, "31 ms", "mint")], 3837,
                "Bars of time in milliseconds for one query: Spark session start 1,580, Spark first run 3,837, "
                "Spark best run 413, DuckDB best run 31.", 2, wide=wide)


FIG1 = figure(
    "Spark's best run took 13 times DuckDB's",
    "One filter, join and group-by over 10,000,000 payments on the test Mac, in milliseconds.",
    fig1(True), fig1(False),
    "From `SameQueryDemo`, run 3 of 3 (DuckDB 2.0.0, Spark 4.1.4 `local[*]`). The ratio was 13 to 17 in three runs.")

# ------------------------------------------------------------------ part 3
S2 = """Keep the table once, in Iceberg, and let each engine read it. Then the choice of engine is per piece of work, not per copy of the data.

The box shows the smallest case. Spark creates an Iceberg table in a Hadoop catalog, a catalog kept as a folder, and inserts 1,000,000 payments. DuckDB answers the same question with `iceberg_scan` on the table folder. Both said 800,000 captured payments and 100,031,813,901 cents.

Spark appended 500,000 more. Both then said 1,200,000 payments and 150,159,692,959 cents. DuckDB saw the snapshots `[1]` before, and `[1, 2]` after.

DuckDB never talked to Spark. It read the metadata tree of Lakehouse tables with Apache Iceberg: the hint file, the metadata file, the manifest list and the manifests. Then it read only the Parquet files that they list. Nothing was exported or copied.

A folder catalog is good for a demo. With several writers, a real catalog holds the pointer, as Row-level changes, compaction and catalogs showed. Each engine then talks to the same REST catalog.

The box needs the DuckDB extension `iceberg`. DuckDB downloads it the first time, so the demo needs the internet once.

Next action: run `TwoEnginesOneTableDemo`, and predict what `iceberg_snapshots` shows after the second append."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: Spark, the Iceberg table folder and DuckDB. Spark commits snapshot 1 with 1,000,000 "
        "rows. DuckDB scans and gets 800,000 captured payments. Spark commits snapshot 2 with 500,000 more rows. DuckDB "
        "scans again and gets 1,200,000, with snapshots 1 and 2.",
        [(("Spark", "Spark"), "mint"), (("Iceberg table folder", "table"), "lilac"), (("DuckDB", "DuckDB"), "mint")],
        [("call", 0, 1, ("commit snapshot 1: 1,000,000 rows", "snapshot 1")),
         ("call", 2, 1, ("iceberg_scan", "scan")),
         ("reply", 1, 2, ("800,000 captured", "800,000")),
         ("call", 0, 1, ("commit snapshot 2: 500,000 more", "snapshot 2")),
         ("call", 2, 1, ("iceberg_scan again", "scan")),
         ("reply*", 1, 2, ("1,200,000; snapshots [1, 2]", "1,200,000"))], wide=wide)


FIG2 = figure(
    "DuckDB reads Spark's next commit with no copy",
    "Two commits by Spark and two reads by DuckDB of one Iceberg table, from the top to the bottom.",
    fig2(True), fig2(False),
    "From `TwoEnginesOneTableDemo` on the test Mac (Iceberg 1.12.0 in Spark, the DuckDB extension `iceberg`).")

# ------------------------------------------------------------------ part 4
S3 = """Use Trino for SQL answers in seconds for many users on a cluster, and ClickHouse for answers under a second on data that it owns. Neither one ran on the test Mac; the facts here come from their docs.

Trino is a distributed SQL engine. The Trino 484 docs give the Iceberg REST catalog as three settings:

```properties
connector.name=iceberg
iceberg.catalog.type=rest
iceberg.rest-catalog.uri=http://iceberg-with-rest:8181
```

So Trino reads the same tables as Spark and DuckDB. It is the route for the dashboard of part 1: a cluster that many analysts and BI tools share.

The trade is failure. The Trino docs say that without fault-tolerant execution, a query whose worker fails "fails and must be run again manually". The setting `retry-policy` can be `QUERY`, which runs the whole query again, or `TASK`, which runs failed tasks again. `TASK` needs an exchange manager, a store for the data between stages. Spark keeps that data in shuffle files by default, which is why it suits long batch jobs.

ClickHouse is a database server with its own storage. The ClickHouse docs say that a MergeTree table "consists of data parts sorted by primary key", and that ClickHouse merges the parts in the background. It suits a dashboard that must answer in well under a second over fresh events. It is a second copy of the data, next to the Iceberg table.

So each engine has a route:

| Route | Engine | Why |
|---|---|---|
| Fits one machine | DuckDB | No cluster costs |
| Seconds, many users, too big for one | Trino | Shared cluster for SQL |
| Hours, too big for one | Spark | Tasks run again after a failure |
| Under a second on fresh events | ClickHouse | Own sorted storage |

The lab's `choose` function gives the first three routes, plus a streaming route.

Next action: name the engine of each of the five workloads of part 1, with the table above."""

# ------------------------------------------------------------------ part 5
S4 = """Most questions are small, and some jobs are not. Route each piece of work on its own, and keep one open table so a piece can move.

Jordan Tigani, a founding engineer of Google BigQuery, wrote the essay "Big Data is Dead". He says that most BigQuery customers had less than a terabyte of data, and that 90% of queries processed less than 100 MB. He also says that his graphs are drawn from memory, and he now runs MotherDuck, which sells DuckDB in the cloud. His numbers describe queries, not jobs. A backfill of three years of fraud features is a job, and every payments company has a few.

DuckDB tested the small side in March 2026 on a MacBook Neo of $700 with 8 GB of memory. On ClickBench, 43 queries over 100 million rows (14 GB of Parquet), the cold total was 59.73 seconds. A 16-core cloud machine took 145.08 seconds, and a 192-core machine 169.67 seconds. Hot, the 192-core machine won: 4.35 seconds against 54.27. On TPC-DS at scale factor 300, the laptop took 79 minutes and spilled up to 80 GB to disk.

Both sides are right about different work. For the payments company of this track, the method gives this design:

1. One Iceberg table per dataset on object storage, behind a REST catalog.
2. Spark for the nightly settlement, the backfills and the feature jobs.
3. Trino for analysts and BI tools; DuckDB for one-off questions.
4. An orchestrator that runs each job for its logical date, as in Orchestrating batch work.
5. Scores for the live app through the build and switch of What batch output is for.

A team with 300 GB can start with Iceberg, a REST catalog and DuckDB. It adds Spark when the numbers say that a job no longer fits one machine.

The method says nothing about cost, or about the work of running each extra engine. Count those too.

Next action: write the five numbers of part 1 for your largest job, and route it."""


def fig4(wide):
    return bars([("MacBook Neo, 8 GB", 59.73, "59.7 s", "acc"),
                 ("16 vCPU cloud machine", 145.08, "145.1 s", "lilac"),
                 ("192 vCPU cloud machine", 169.67, "169.7 s", "lilac")], 169.67,
                "Bars of the cold ClickBench total in seconds: MacBook Neo 59.7, a 16 vCPU cloud machine 145.1, "
                "a 192 vCPU cloud machine 169.7.", 0, wide=wide)


FIG4 = figure(
    "Cold, a $700 laptop beat two cloud machines",
    "Total time of the 43 ClickBench queries from a cold start, in seconds. Shorter is faster.",
    fig4(True), fig4(False),
    "From the DuckDB blog post of 11 March 2026, not a run on the test Mac. Hot, the 192 vCPU machine took 4.35 s.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-15",
 "format": 2,
 "title": "Choosing an engine: DuckDB, Spark, Trino and friends",
 "minutes": 0,
 "goal": "By the end, you can size a query by the bytes that it reads and route it to one machine or a cluster. You can explain why DuckDB beats Spark on one laptop, and where Trino and ClickHouse fit.",
 "before": [
  {"id": "batch-01", "idea": "A scan costs the bytes that it reads, divided by the speed of its slowest stage."},
  {"id": "batch-05", "idea": "Parquet stores each column apart, so a query reads only its columns."}
 ],
 "warmup": {
  "q": "A payments table holds 4 TB of Parquet over 3 years, one partition per day, with 60 columns of similar size. The finance report reads 4 columns of the last 30 days. About how many bytes does it read?",
  "options": ["4 TB, because a query reads the table", "About 110 GB, for the last 30 days",
              "Nearly nothing, because the answer is cached", "About 7 GB: 30 of 1,095 days and 4 of 60 columns"],
  "answer": 3,
  "why": "Skipping partitions keeps 30 of 1,095 days, 110 GB. Parquet stores each column apart, so 4 of 60 columns leaves 7.3 GB. On the test Mac, DuckDB scans that in about 2 seconds."
 },
 "sections": [
  {"h": "Size the query, not the table", "body": S0, "figure": FIG0,
   "try": {"title": "Measure the Mac, size five jobs", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box. It writes 10,000,000 payments first.",
              "Before the table comes, guess which workloads need more than one machine.",
              "Compare your per-core speed with 606 to 617 MB/s. Your processor and the page cache change it."],
    "code": kt(D + "LaptopNumbersDemo.kt", "sfz.batch.l15.demo.LaptopNumbersDemoKt"),
    "expect": "```text\nthis machine: 12 cores, 32 GiB of memory\nDuckDB, sum by status over 10,000,000 payments (2 columns, 50 MB compressed, files in the page cache):\n   1 thread:     81 ms, so about 615 MB/s per core\n  12 threads:    12 ms, so about 4.3 GB/s\nworkload (4 TB table)                   reads  this laptop     cloud VM\nmonthly finance report                 7.3 GB        1.7 s        4.9 s\none merchant's disputes, ad hoc      133.3 GB       31.4 s       88.9 s\nmerchant dashboard, 40 users          21.9 GB      206.2 s      584.5 s\nnightly settlement over a week         5.1 GB        1.2 s        3.4 s\nfraud feature backfill, 3 years     2000.0 GB      470.5 s     1333.3 s\n```\n\nRun 3 of 3 on the test Mac. The cloud column uses the 1.5 GB/s that the demo assumes."}},
  {"h": "One laptop: DuckDB against Spark", "body": S1, "figure": FIG1,
   "refs": [{"title": "DuckDB 2.0 announcement", "url": DUCK2, "kind": "read"}],
   "try": {"title": "One question, two engines", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Before it runs, predict the ratio of the best Spark time to the best DuckDB time.",
              "Explain why the first Spark run is slower than the third."],
    "code": kt(D + "SameQueryDemo.kt", "sfz.batch.l15.demo.SameQueryDemoKt"),
    "expect": "```text\npayments: 10,000,000 rows in 8 Parquet files, 106 MB\nDuckDB: 47 ms, 32 ms, 31 ms\nSpark:  3837 ms, 533 ms, 413 ms (plus 1580 ms to start the session)\nanswers: 140 rows each, identical: true\nfirst row: [2026-11-01, 5000, 28705, 3600754178]\nbest run, Spark / DuckDB: about 13x\n```\n\nRun 3 of 3 on the test Mac. The rows are the same on each computer; the times are not."}},
  {"h": "One Iceberg table, two engines", "body": S2, "figure": FIG2,
   "try": {"title": "Spark writes, DuckDB reads", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box. It needs the internet one time.",
              "Before the output comes, predict the snapshots that DuckDB sees after the second append.",
              "Find the folder `bigdata/build/l15/warehouse`, and name the files that DuckDB read."],
    "code": kt(D + "TwoEnginesOneTableDemo.kt", "sfz.batch.l15.demo.TwoEnginesOneTableDemoKt"),
    "expect": "```text\nSpark reads:  800000 payments, 100031813901 cents\nDuckDB reads: 800000 payments, 100031813901 cents\nDuckDB sees snapshots: [1]\nafter Spark appends 500,000 more:\nSpark reads:  1200000 payments, 150159692959 cents\nDuckDB reads: 1200000 payments, 150159692959 cents\nDuckDB sees snapshots: [1, 2]\n```\n\nThe question counts captured payments only, so 1,000,000 rows give 800,000."}},
  {"h": "Trino and ClickHouse: other routes", "body": S3,
   "no_figure": "The part compares four engines by route and reason. The table in the text is that comparison; a drawing would repeat its words.",
   "refs": [{"title": "Trino 484: Iceberg REST catalog", "url": TRINO, "kind": "docs"},
            {"title": "Trino 484: Fault-tolerant execution", "url": TRINOFT, "kind": "docs"},
            {"title": "ClickHouse: MergeTree", "url": CH, "kind": "docs"}],
   "try": {"title": "Route the test workloads", "minutes": 3,
    "steps": ["Open the test of the box, and find the workloads and their budgets.",
              "Before you run it, write the route of each workload with the table of this part.",
              "From the `labs` folder, run the command of the box against the solution."],
    "code": {**kt(f"{lab}/test/kotlin/sfz/batch/l15/EngineChoiceTest.kt"),
             "run": "./gradlew -q :bigdata:solutionTest --tests 'sfz.batch.l15.EngineChoiceTest'"},
    "expect": "No output: the 8 tests pass. On the test Mac, the report in `bigdata/build/test-results/solutionTest` says `tests=\"8\" failures=\"0\"`."}},
  {"h": "Most questions are small", "body": S4, "figure": FIG4,
   "refs": [{"title": "Jordan Tigani: Big Data is Dead", "url": TIGANI, "kind": "read"},
            {"title": "DuckDB: Big Data on the Cheapest MacBook", "url": MAC, "kind": "read"}]}
 ],
 "analogy": "Picture a courier company. Most days a customer sends an envelope across town, and one courier on a bike beats any truck: that is one machine. Forty offices that each want a box by noon need a fleet of vans that leave at once: Trino. Moving a whole archive needs lorries with a plan for a breakdown: Spark, with tasks that run again. The picture breaks at the shelf. Data waits in one Iceberg table, and the bike, the vans and the lorries take from it at the same time.",
 "compare": {
  "title": "The same question in DuckDB SQL and in Spark code",
  "a": {"label": "DuckDB", "lang": "sql", "title": "inside your program, reading Parquet where it lies",
        "src": "SELECT p.dt, m.mcc, count(*) AS payments, sum(p.amount_cents) AS amount_cents\nFROM read_parquet('$paymentsDir/*.parquet') p\nJOIN read_parquet('$merchantsDir/*.parquet') m ON p.merchant_id = m.merchant_id\nWHERE p.status = 'CAPTURED'\nGROUP BY p.dt, m.mcc\nORDER BY p.dt, m.mcc"},
  "b": {"label": "Spark", "lang": "kotlin", "title": "a driver, stages and tasks, also in local mode",
        "src": "payments.where(col(\"status\").equalTo(lit(\"CAPTURED\")))\n    .join(merchants, \"merchant_id\")\n    .groupBy(\"dt\", \"mcc\")\n    .agg(count(lit(1)).alias(\"payments\"), sum(\"amount_cents\").alias(\"amount_cents\"))\n    .orderBy(\"dt\", \"mcc\")\n    .collectAsList()"},
  "note": "The plan is the same: read two sets of Parquet files, filter, join on `merchant_id`, total and sort. DuckDB runs it inside your program. Spark plans stages, sends the shops table to each executor, writes shuffle files and collects the result to the driver. Both code blocks are from the lab solution `SameQuery.kt`."
 },
 "in_your_world": "You meet this when a team asks for a cluster, when a report is slow, and when a laptop job runs out of memory. For your largest jobs, write the partitions and columns read, the scan speed, the working set, the users at once and the time budget. Route each job on its own.",
 "mistake": "The usual mistake is to choose the engine by the size of the data at rest, or by what the last company used. A 4 TB table gets a Spark cluster, and each report pays seconds of scheduling to read 7 GB. Or a laptop setup gets a three-year backfill whose join needs 600 GB, and it never ends. Do the minute of arithmetic for each important job, and keep the data in one open table format so a job can move.",
 "worked": {
  "title": "Route the dashboard",
  "steps": [
   {"say": "Size the bytes: 90 of 1,095 days and 4 of 60 columns of a 4 TB table.", "lang": "text",
    "code": "4,000 GB x 90 / 1,095 x 4 / 60 = 21.9 GB per query"},
   {"say": "Divide by the scan speed of one machine, and multiply by the users at once.", "lang": "text",
    "code": "21.9 GB / 4.3 GB/s x 40 users = about 206 s   (test Mac, run 3)\nbudget: 30 s, so one machine is too slow"},
   {"say": "Size the cluster by time, at least 2 machines. The budget is under 60 seconds, so the route is interactive: Trino.", "lang": "kotlin",
    "code": "val forTime = ceil(seconds / w.timeBudgetSeconds).toInt()        // ceil(206 / 30) = 7\nval forMemory = ceil(w.workingSetBytes.toDouble() / m.memoryBytes).toInt()\nval machines = maxOf(2, forTime, forMemory)\nval engine = if (w.timeBudgetSeconds <= 60.0) Engine.INTERACTIVE_CLUSTER else Engine.BATCH_CLUSTER"}
  ]
 },
 "lab": {
  "title": "A calculator that picks the engine",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l15/EngineChoice.kt", f"{lab}/main/kotlin/sfz/batch/l15/SameQuery.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l15.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 11 failed on a `TODO`.",
   "Write `bytesRead`, `scanBytesPerSecond` and `singleNodeSeconds`: steps 1 to 3 of part 1.",
   "Write `choose`: streaming first, then one machine, then a cluster of at least 2 machines.",
   "Write `SameQuery.duckdb` as one SQL statement, and `SameQuery.spark` with DataFrame calls.",
   "Run until all 11 pass. Then change the users of one test workload, and predict the new route."
  ],
  "hints": [
   "`(w.tableBytes * w.partitionsRead * w.columnsRead).roundToLong()` and `minOf(m.cores * m.decodeBytesPerSecondPerCore, m.ioBytesPerSecond)`.",
   "Cluster size: `maxOf(2, ceil(seconds / budget).toInt(), ceil(workingSet.toDouble() / memory).toInt())`; interactive if the budget is 60 seconds or less.",
   "DuckDB: `read_parquet('$paymentsDir/*.parquet')`. The test also checks that Spark broadcasts the shops table."
  ],
  "done_when": "All 11 tests in `EngineChoiceTest` and `SameQueryTest` pass."
 },
 "drill": {
  "title": "Size and route two jobs",
  "minutes": 4,
  "prompt": "Close the lab. Use the 4 TB table of part 1 and one machine that scans 3 GB/s with 32 GiB. Route the nightly settlement: 7 days, 12 columns, 1 user, budget 1 hour. Route the fraud backfill: all days, 30 columns, budget 2 hours, working set 600 GB.",
  "answer": {"lang": "text", "src": "settlement: 4,000 x 7 / 1,095 x 12 / 60 = 5.1 GB; 5.1 / 3 = 1.7 s; fits -> one machine (DuckDB)\n\nbackfill:   4,000 x 1,095 / 1,095 x 30 / 60 = 2,000 GB; 2,000 / 3 = 667 s, inside 2 hours,\n            but 600 GB > 32 GiB -> cluster; ceil(600 / 34.4) = 18 machines; budget > 60 s -> batch (Spark)\n"}
 },
 "recap": [
  "Size a query by the bytes that it reads after skipping partitions and columns: the finance report reads 7.3 GB of 4 TB.",
  "On the test Mac, Spark's best run took 13 to 17 times DuckDB's best, because Spark pays cluster costs on each query.",
  "Spark wrote an Iceberg table, and DuckDB read both commits with no copy, so the engine is a choice per job.",
  "Trino serves SQL in seconds to many users; ClickHouse answers under a second on its own sorted copy.",
  "Most queries are small, and a few jobs need a cluster: route each one with its numbers."
 ],
 "quiz": [
  {"q": "A dashboard query reads 21.9 GB, and one machine scans 4.3 GB/s. 40 users run it at once, with a budget of 30 seconds. What does the method say?",
   "options": ["One machine, because each query is small", "A cluster, because 40 users take about 206 seconds",
               "Streaming, because the users never stop", "One machine with more memory"],
   "answer": 1,
   "why": "The users share the machine: 21.9 / 4.3 x 40 is about 206 seconds, over the budget. The working set is small, so time decides, and the budget under 60 seconds asks for an interactive cluster such as Trino."},
  {"q": "From The Spark execution model: why does Spark in local mode take far longer than DuckDB on a 106 MB query?",
   "options": ["Spark reads all columns of the Parquet files", "Spark plans stages, schedules tasks and writes shuffle files on each query",
               "Spark runs on one core only in local mode", "DuckDB keeps the answer of the last run"],
   "answer": 1,
   "why": "Spark runs a driver, stages and tasks and writes shuffle files, also on one laptop. Those costs buy retries and scale on a cluster. On the test Mac, Spark's best run took 13 to 17 times DuckDB's.",
   "from": "batch-06"},
  {"q": "In `TwoEnginesOneTableDemo`, how did DuckDB find the files of the table that Spark wrote?",
   "options": ["Spark sent them through a socket", "It read the Iceberg metadata files in the table folder",
               "It listed each Parquet file in the folder", "It asked the Spark driver for a plan"],
   "answer": 1,
   "why": "DuckDB read the hint file, the metadata file, the manifest list and the manifests, then the Parquet files that they list. It saw the snapshots `[1, 2]` after the second commit."},
  {"q": "A Trino cluster runs with the default settings, and one worker fails during a query. What happens?",
   "options": ["The query fails and must run again", "Trino runs the failed tasks again on another worker",
               "The query waits for the worker to come back", "The coordinator finishes the query alone"],
   "answer": 0,
   "why": "The Trino docs say that without fault-tolerant execution the query fails and must be run again manually. `retry-policy=TASK` with an exchange manager runs failed tasks again."},
  {"q": "Tigani writes that 90% of BigQuery queries processed less than 100 MB. What does that not tell you?",
   "options": ["That most queries fit one machine", "That most companies need no cluster for queries",
               "That a three-year backfill job fits one machine", "That query sizes are small"],
   "answer": 2,
   "why": "His numbers describe queries, and he says his graphs are drawn from memory. A backfill is a job with its own bytes and working set, so size it on its own."}
 ],
 "terms": [
  {"term": "Bytes read", "plain": "The bytes that a query reads after skipping partitions and columns."},
  {"term": "Working set", "plain": "What a query must hold in memory at once, such as the hash table of a join."},
  {"term": "Scan speed", "plain": "The slower of the cores that decode the data and the storage that feeds them."},
  {"term": "Crossover", "plain": "The size where one machine cannot meet the budget, so a cluster's fixed costs pay off."},
  {"term": "Fault-tolerant execution", "plain": "Trino's mode that runs failed tasks or queries again, with stored data between stages."},
  {"term": "MergeTree", "plain": "ClickHouse storage: parts sorted by primary key, merged in the background."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"The payments table is 4 TB, so the finance report needs a Spark cluster.\" Explain the method, and what it says for this report.",
  "answer": "Size the query, not the table. The report reads 30 of 1,095 days, 110 GB, and 4 of 60 columns, 7.3 GB, because Parquet stores each column apart. One machine scans that at a few GB a second, so it takes seconds; on the test Mac DuckDB took 1.7 to 2.7 seconds by the demo's arithmetic. The working set is one total per group, a few MB. One machine meets the budget and holds the working set, so it gets one machine. A Spark cluster would pay scheduling and shuffle costs on each run for no gain."
 },
 "deeper": {
  "minutes": 6,
  "body": "The DuckDB post says that the disk of the MacBook Neo reads about 1.5 GB/s. The Air and Pro models read 3 to 6 GB/s. On TPC-DS at scale factor 300, one query alone took 51 of the 79 minutes.\n\nDuckDB 2.0 is a long-term support release with support until at least October 2027. Its announcement also names a VARIANT type, triggers and an extensible SQL parser.\n\nTrino with `retry-policy=QUERY` runs the whole query again after a failure. That suits short queries; long queries lose more work, and `TASK` with an exchange manager suits them better."
 },
 "sources": [
  {"title": "Jordan Tigani: Big Data is Dead (MotherDuck)", "url": TIGANI},
  {"title": "DuckDB: Big Data on the Cheapest MacBook (11 March 2026)", "url": MAC},
  {"title": "DuckDB 2.0 announcement (21 October 2026)", "url": DUCK2},
  {"title": "Trino 484: Fault-tolerant execution", "url": TRINOFT},
  {"title": "ClickHouse: MergeTree table engine", "url": CH}
 ]
}


def words(s):
    return len(s.replace("`", "").split())


prose = sum(words(s["body"]) for s in L["sections"])
tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
video = 0   # no video
est = prose / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + video
L["minutes"] = int(5 * round(est / 5))
# the stage: the lesson in five steps, at the top of the page (brief/gen/batch15_stage.py), added by another agent
from batch15_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    out = ROOT / "content/lessons/batch-15.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, "prose words", prose, [words(s["body"]) for s in L["sections"]], "estimate", round(est, 1), "->", L["minutes"])
