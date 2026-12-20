"""Lesson batch-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch01.py

The running example: ten million made-up card payments, written by the lab's demo as an 846 MB CSV file and a 393 MB
Parquet file (labs/bigdata/src/demo/kotlin/sfz/batch/l01/demo/PaymentFiles.kt). Each number and each output in the
text comes from a run on the test Mac (Apple M2 Max, 12 cores) or from a source that the text names. The runs are
listed in brief/retrofit/batch-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, flow, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :bigdata:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l01/demo"
MR = "https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/"
TIGANI = "https://motherduck.com/blog/big-data-is-dead/"

# ------------------------------------------------------------------ part 1
S0 = """A batch job that totals each shop reads each payment once. Its time is the bytes that it reads divided by the speed of the slowest stage. Measure that speed first. The box below does it in 4 minutes.

A batch job reads a fixed pile of input in one run and computes a result from all of it. The pile is complete before the job starts, and the job does not change it. So a job with a bug can run again on the same pile.

The example of this lesson is ten million made-up card payments. The demo writes them once as CSV, 846 MB, and once as Parquet, 393 MB. Each CSV line has ten fields, for example:

```text
0,2026-10-01 00:00:00,3352,FR,GBP,191136,AUTHORIZED,5037,0.3146,cfcd208495d565ef
```

The accountants want one total for each shop. No index helps here, because the answer needs each payment. Reading each record of a table is a full scan, and its cost has one formula:

```text
scan time = bytes read / bandwidth of the slowest stage
```

The bytes go from the disk, through memory, through a CPU core that turns text into numbers. On the test Mac, the demo uses DuckDB 2.0 with one thread. The file was in the page cache, the copy of recent files that the operating system keeps in memory. So the core was the slow stage: three runs read 581, 661 and 592 MB per second. At that speed, 1 TB takes 25 to 29 minutes.

The formula gives two ways to make a scan faster: more readers, or fewer bytes. The next three parts measure each.

Next action: run `ScanDemo` with the command of the box, and write the speed that it prints."""

FIG0 = figure(
    "The slowest stage sets the speed of the scan",
    "The stages that each byte of the CSV file goes through, from left to right.",
    flow("Flow in three stages: the bytes come from the disk or the page cache, go through memory, and a CPU core parses "
         "the text. On the test Mac, the core was the slowest stage, at about 600 MB per second.",
         [("disk or page cache", "file in memory: fast", "lilac"), ("memory", "bytes to the core", "butter"),
          ("one CPU core", "parses: about 600 MB/s", "acc")]),
    flow("Flow in three stages: disk or page cache, memory, one CPU core. The core was the slowest stage.",
         [("disk or page cache", "file in memory: fast", "lilac"), ("memory", "bytes to the core", "butter"),
          ("one CPU core", "parses: about 600 MB/s", "acc")], wide=False),
    "`ScanDemo` on the test Mac, three runs: 581, 661 and 592 MB per second. With a cold file on a slow disk, the disk is the slow stage.")

# ------------------------------------------------------------------ part 2
S1 = """Give the scan more threads, and it gets faster, but less than the number of threads. On the test Mac, 12 threads read the CSV file about 5 times as fast as one thread.

A thread is one line of work in a program, and each thread can run on its own core. DuckDB cuts the file into chunks, and each thread parses its own chunks. `ThreadsDemo` runs the same query with 1, 2, 4, 8 and 12 threads. It keeps the fastest of three runs for each count.

| Threads | Time, three runs of the demo | Speedup |
|---|---|---|
| 1 | 1.34 to 1.39 s | 1.0 |
| 2 | 0.71 to 0.79 s | 1.7 to 1.9 |
| 4 | 0.38 to 0.46 s | 2.9 to 3.6 |
| 8 | 0.29 to 0.32 s | 4.1 to 4.8 |
| 12 | 0.27 to 0.28 s | 4.9 to 5.1 |

Why not 12 times? `sysctl` on the test Mac reports 8 performance cores and 4 efficiency cores, so the last 4 threads run on slower cores. That does not explain all of the gap, and the demo does not show the rest. The times change with the load of the computer: other programs ran on it during these runs.

A cluster is the same idea with machines in place of threads. Each machine reads its share of the file, and a coordinator adds the partial totals. Growing by more machines is scale-out. Growing one machine is scale-up. The lesson on growing past one machine compares the two.

The table also shows the trap. Each doubling of threads gave less than the doubling before it. More readers help only while the reading is the slow part.

Next action: run `ThreadsDemo`, and compare its last line with the number of cores of your computer."""

ROWS1 = [("1 thread", 1.0, "1.0x", "stone"), ("2 threads", 1.8, "1.8x", "mint"), ("4 threads", 3.0, "3.0x", "mint"),
         ("8 threads", 4.4, "4.4x", "mint"), ("12 threads", 5.1, "5.1x", "mint")]
L1 = ("Bar chart of the speedup of one CSV scan on the test Mac: 1 thread 1.0, 2 threads 1.8, 4 threads 3.0, "
      "8 threads 4.4, 12 threads 5.1. The bar of 12 threads has the accent.")
FIG1 = figure(
    "12 threads scan about 5 times as fast as one",
    "The speedup of the same CSV scan over one thread, from the third run of `ThreadsDemo`.",
    bars(ROWS1, 12, L1, 4, ref=(12, "12x: one for each thread")),
    bars(ROWS1, 12, L1, 4, wide=False, ref=(12, "12x")),
    "Test Mac, Apple M2 Max with 8 performance and 4 efficiency cores, DuckDB 2.0. The other two runs gave 4.9x and 5.0x.")

# ------------------------------------------------------------------ part 3
S2 = """Split a scan across machines, and three costs stay: the startup, the slowest machine, and the size of a block. Put them in the formula before you rent a cluster.

The coordinator cuts the file into blocks and starts one task for each block. HDFS stores files in blocks of 128 MiB by default. Spark reads files in pieces of 128 MB at most. 128 MiB is 134,217,728 bytes. So 1 TB has 7,451 blocks, and a machine with no block does no work.

Take 1 TB, a disk of 500 MB per second on each machine, and 60 seconds of startup. The lab function `clusterSeconds` gives these times:

1. 1 machine: 2,060 s.
2. 100 machines: 80 s. The busiest machine reads 75 blocks.
3. 1,000 machines: 62 s, and 60 of them are startup.

The Google paper on MapReduce (OSDI 2004) gives real examples of each cost:

- Startup: a search through about 1 TB on about 1,800 machines took about 150 seconds. About a minute of that was startup.
- The slowest machine: a machine with a bad disk read at 1 MB/s in place of 30 MB/s. The job waits for that straggler. Google ran a backup copy of the last tasks. Without the backups, its sort took 44% longer.
- Failures: with hundreds or thousands of machines, the paper says that failures are common. So each block must exist on more than one machine.

The startup is the part of the job that does not split, as in Amdahl's law. More machines make only the reading shorter.

Next action: compute the time for 10 machines with the numbers above, and compare it with the chart."""

ROWS2 = [("1 machine", 2060, "2,060 s", "stone"), ("10 machines", 260.25, "260 s", "mint"),
         ("100 machines", 80.13, "80 s", "mint"), ("1,000 machines", 62.15, "62 s", "mint"),
         ("7,451 machines", 60.27, "60 s", "mint")]
L2 = ("Bar chart of the time to scan 1 TB with 60 seconds of startup: 1 machine 2,060 s, 10 machines 260 s, 100 machines "
      "80 s, 1,000 machines 62 s, 7,451 machines 60 s. The bar of 1,000 machines has the accent.")
FIG2 = figure(
    "Past 100 machines, startup is most of the job",
    "Seconds to scan 1 TB in 128 MiB blocks, at 500 MB/s for each machine, with 60 s of startup.",
    bars(ROWS2, 2060, L2, 3),
    bars(ROWS2, 2060, L2, 3, wide=False),
    "Computed with the formula of the lab (`clusterSeconds`); its tests check 75 blocks and 20.13 s for 100 machines. 7,451 machines is one block each.")

TRY2 = {"lang": "text", "title": "on paper",
        "src": "file          1 TB = 1,000,000,000,000 bytes\nblock         128 MiB = 134,217,728 bytes\nmachines      10, each 500 MB/s\nstartup       60 s\n\nblocks        = ceil(file / block)\nbusiest       = ceil(blocks / machines)\ntime          = startup + busiest x block / 500,000,000\n"}

# ------------------------------------------------------------------ part 4
S3 = """Store the payments column by column, and a query that needs two columns reads about a twentieth of the bytes. On the test Mac, the same total read 47.7 MB from Parquet and about 1 GB from CSV.

In a CSV file, the ten fields of one payment are next to each other, and the next payment starts after the last field. That is a row layout. To add up `amount_cents`, the reader must go through each byte of each line.

Parquet stores the values of one column together: all the amounts, then all the shops. That is a columnar layout, the subject of the lesson on column stores. A query reads the columns that it names and skips the others. The values of one column are also alike, so they compress well. The `currency` column has only four values.

`FewerBytesDemo` asks DuckDB for `count(*)` and `sum(amount_cents)` and reads the bytes that `EXPLAIN ANALYZE` reports. Three runs on the test Mac:

1. CSV, 2 columns needed: 878 MB to 1.0 GB read, 0.29 to 0.39 s.
2. Parquet, all 10 columns: 390.7 MB read, 0.20 to 0.23 s.
3. Parquet, 2 columns: 47.7 MB read, 16 to 22 ms.

The CSV query reads the full file, because a row layout has no way to skip a field. The Parquet query reads less than 5% of the CSV bytes.

Do the same on 1 TB, with the numbers of the lab test. The table has 25 columns of equal width, and the query needs 3. Stored by column and compressed 4 times, the query reads 30 GB. One machine at 500 MB per second reads that in 60 seconds. The row layout needs 34 such machines to finish in the same minute.

So shrink the bytes first. Then decide if you need more readers.

Next action: run `FewerBytesDemo`, and write the three numbers of the `read` column."""

ROWS3 = [("CSV, 2 columns", 1000, "1.0 GB", "peach"), ("Parquet, all 10", 390.7, "391 MB", "lilac"),
         ("Parquet, 2 columns", 47.7, "48 MB", "lilac")]
L3 = ("Bar chart of the bytes read for the same total: CSV 1.0 GB, Parquet with all 10 columns 391 MB, Parquet with "
      "2 columns 48 MB. The Parquet bar with 2 columns has the accent.")
FIG3 = figure(
    "Two Parquet columns read 48 MB; the CSV, 1 GB",
    "Bytes that DuckDB read for one query, as `EXPLAIN ANALYZE` reported them.",
    bars(ROWS3, 1000, L3, 2), bars(ROWS3, 1000, L3, 2, wide=False),
    "`FewerBytesDemo`, second run on the test Mac. The CSV line read 878 MB in the first run and 1.0 GB in the other two.")

# ------------------------------------------------------------------ part 5
S4 = """Do the arithmetic before you ask for a cluster. Most data, and most queries, fit on one machine.

Jordan Tigani was a founding engineer of Google BigQuery. In his post "Big Data is Dead" (MotherDuck, 2023), he writes about the use of BigQuery:

- The large majority of customers had less than 1 TB of data in total.
- For customers that spent more than $1,000 a year, 90% of queries processed less than 100 MB.
- Very few queries ran in the terabyte range.

These numbers come from one product, and they are not a measurement of this lesson. Put them in the formula. At the speed of one core on the test Mac, about 600 MB per second, 100 MB takes about a sixth of a second. The 30 GB of the 1 TB table in the part before takes one machine a minute.

A cluster pays when the bytes after each skip are more than one machine can read before the deadline. These cases are frequent:

1. Several terabytes of new data arrive each day.
2. A backfill computes results again over years of data, for example after a bug fix.
3. A join matches two very large tables.
4. A job runs for hours and must survive the loss of a machine.

The formula has a limit: it prices the reading only. A total for each of 5,000 shops is cheap after the bytes arrive. A count for each of millions of cards must bring the payments of each card together, and that costs memory or a sort. On a cluster, it also sends data between machines. The lesson on batch jobs on one machine measures those two ways.

Next action: write the bytes that your largest nightly job reads after its filters, and divide them by 600 MB per second."""

NF4 = ("The part gives three facts from one source and a list of four cases with no order between them. "
       "The bytes and times are in the sentences; no number needs a comparison that the chart of the part before does not already show.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-01",
 "format": 2,
 "title": "Why big data systems exist, and when you don't need one",
 "minutes": 50,
 "goal": "By the end, you can estimate the time of a full scan from its bytes and its slowest stage. You can also decide with arithmetic if a job needs more than one machine.",
 "before": [
  {"id": "found-05", "idea": "The part of a job that does not split sets a limit on what more machines can give."},
  {"id": "store-11", "idea": "A column store reads only the columns that a query names, and a column of alike values compresses well."}
 ],
 "warmup": {
  "q": "On the test Mac (12 cores), DuckDB scans an 846 MB CSV file with 1 thread, then with 12 threads. How much faster are 12 threads?",
  "options": ["About 12 times, one share of the file for each thread",
              "About 5 times",
              "About 2 times, because the disk is the limit",
              "No faster, because a CSV file must be read in order"],
  "answer": 1,
  "why": "Three runs of `ThreadsDemo` gave 4.9, 5.0 and 5.1 times. The file was in the page cache, so the disk was not the limit. 4 of the 12 cores are slower efficiency cores. Even 8 threads gave only 4.1 to 4.8 times."
 },
 "sections": [
  {"h": "A full scan costs bytes over bandwidth", "body": S0, "figure": FIG0,
   "try": {"title": "Time one core on a CSV file", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box. The first run writes the two files to `bigdata/build/l01/`.",
              "Before you read the output, guess: does one core read faster or slower than 500 MB per second?",
              "Run it two more times, and write the lowest and the highest speed."],
    "code": kt(f"{D}/ScanDemo.kt", "sfz.batch.l01.demo.ScanDemoKt"),
    "expect": "On the test Mac, the three runs printed this, with 581, 661 and 592 MB per second:\n\n```text\nfile:      payments.csv, 846 MB, 10,000,000 rows\none core:  1.46 s, so about 581 MB per second\n1 TB at that speed: about 29 minutes\n```\n\nThe first run also printed `Writing 10,000,000 payments to build/l01 (first run only, about 10 s)...`. Your speed depends on your CPU and on the load of the computer."}},
  {"h": "More readers: threads, then machines", "body": S1, "figure": FIG1,
   "try": {"title": "Add threads on your laptop", "minutes": 3,
    "steps": ["Read `ThreadsDemo.kt`. `SET threads` tells DuckDB how many threads to use.",
              "Predict the speedup with 8 threads. Write the number.",
              "Run the demo with the command of the box, and compare the speedup column with your guess."],
    "code": kt(f"{D}/ThreadsDemo.kt", "sfz.batch.l01.demo.ThreadsDemoKt"),
    "expect": "The third run on the test Mac:\n\n```text\n 1 threads: 1.39 s   speedup 1.0x\n 2 threads: 0.79 s   speedup 1.8x\n 4 threads: 0.46 s   speedup 3.0x\n 8 threads: 0.31 s   speedup 4.4x\n12 threads: 0.27 s   speedup 5.1x\n```\n\nThe last line uses all the cores of your computer, so its count can be different."}},
  {"h": "Machines: startup, stragglers, blocks", "body": S2, "figure": FIG2,
   "refs": [{"title": "Dean and Ghemawat: MapReduce: Simplified Data Processing on Large Clusters (OSDI 2004)", "url": MR, "kind": "read"},
            {"title": "Apache Hadoop: hdfs-default.xml (dfs.blocksize)", "url": "https://hadoop.apache.org/docs/stable/hadoop-project-dist/hadoop-hdfs/hdfs-default.xml", "kind": "docs"},
            {"title": "Spark SQL: Performance tuning (spark.sql.files.maxPartitionBytes)", "url": "https://spark.apache.org/docs/latest/sql-performance-tuning.html", "kind": "docs"}],
   "try": {"title": "Time 10 machines on paper", "minutes": 3,
    "steps": ["Read the numbers in the box.",
              "Compute the blocks, then the blocks of the busiest machine.",
              "Compute the time, and compare it with the bar for 10 machines."],
    "code": TRY2,
    "expect": "7,451 blocks. The busiest machine reads 746 blocks: 746 x 134,217,728 = 100,126,425,088 bytes, which take 200.25 s at 500 MB/s. With the startup, the scan takes about 260 s. Ten times the machines gave about eight times the speed, because the startup does not split."}},
  {"h": "Fewer bytes: store the columns apart", "body": S3, "figure": FIG3,
   "refs": [{"title": "Apache Parquet: File format", "url": "https://parquet.apache.org/docs/file-format/", "kind": "docs"}],
   "try": {"title": "Count the bytes of each format", "minutes": 4,
    "steps": ["Read `FewerBytesDemo.kt`. `hash(COLUMNS(*))` makes the second query touch each column.",
              "Predict the bytes that each of the three queries reads.",
              "Run the demo, and compare the `read` column with the file sizes on the first line."],
    "code": kt(f"{D}/FewerBytesDemo.kt", "sfz.batch.l01.demo.FewerBytesDemoKt"),
    "expect": "The second run on the test Mac:\n\n```text\nfiles: csv 846 MB, parquet 393 MB\ncsv, 2 columns      read 1.0 GB in 0.392s\nparquet, all 10     read 390.7 MB in 0.230s\nparquet, 2 columns  read 47.7 MB in 0.0165s\n```\n\nThe CSV line reports more bytes than the file has; the demo does not show why. The two Parquet numbers were the same in all three runs."}},
  {"h": "How big is big? Mostly, not very", "body": S4, "no_figure": NF4,
   "refs": [{"title": "Jordan Tigani: Big Data is Dead (MotherDuck, 2023)", "url": TIGANI, "kind": "read"}]}
 ],
 "analogy": "Picture the shoebox of paper receipts from the lesson on column stores. To total each shop, you read each receipt: a full scan. Call friends, and each takes a stack from the box: more readers. The count ends when the slowest friend ends. Cut each receipt into strips, and file the strips in one binder for each detail: to add up the amounts, you open two binders. The picture breaks at the network: a quiet machine can be slow, dead or cut off, and the coordinator cannot tell which.",
 "in_your_world": "You meet this sum when somebody asks for a Spark cluster for a report, so ask two questions first. How many bytes does the report read after it skips the columns and days that it does not need? How fast is the slowest stage on the real hardware? Divide. A result of seconds on one machine means DuckDB, or one bigger instance, is enough. Rent a cluster when the result is hours, or when the job must survive the loss of a machine.",
 "mistake": "The usual mistake is to size a job by the size of the table. \"The payments table is 4 TB\" sounds like a cluster. But a report that reads 4 of 60 columns for the last 30 days reads a few gigabytes. A second mistake is to time a query two times on a laptop and keep the fast second run, which came from the page cache. Write the bytes after each skip, and take the bandwidth of the slowest stage on the real storage.",
 "compare": {
  "title": "The same three payments, by row and by column",
  "a": {"label": "Row layout (CSV)", "lang": "text", "title": "payments.csv",
        "src": "payment_id,created_at,merchant_id,card_country,currency,amount_cents,status,mcc,fraud_score,idempotency_key\n0,2026-10-01 00:00:00,3352,FR,GBP,191136,AUTHORIZED,5037,0.3146,cfcd208495d565ef\n1,2026-10-17 08:52:32,3834,BR,EUR,170792,CAPTURED,5446,0.5569,c4ca4238a0b92382\n2,2026-10-08 21:40:34,3982,US,EUR,178237,DECLINED,5369,0.7361,c81e728d9d4c2f63"},
  "b": {"label": "Column layout (Parquet, simplified)", "lang": "text", "title": "payments.parquet",
        "src": "payment_id       0 | 1 | 2\ncreated_at       2026-10-01 00:00:00 | 2026-10-17 08:52:32 | 2026-10-08 21:40:34\nmerchant_id      3352 | 3834 | 3982\ncard_country     FR | BR | US\ncurrency         GBP | EUR | EUR\namount_cents     191136 | 170792 | 178237\nstatus           AUTHORIZED | CAPTURED | DECLINED\nmcc              5037 | 5446 | 5369\nfraud_score      0.3146 | 0.5569 | 0.7361\nidempotency_key  cfcd208495d565ef | c4ca4238a0b92382 | c81e728d9d4c2f63"},
  "note": "The first three lines of `payments.csv` on the test Mac, in two layouts. To add up `amount_cents` in the CSV, a reader goes through each line. In the column layout, the amounts are together, and a reader skips the other nine columns. Real Parquet first cuts the rows into row groups and stores each group column by column; the lesson on columnar files opens one."
 },
 "worked": {
  "title": "Size a recount before you rent a cluster",
  "steps": [
   {"say": "A fraud team wants one value computed again for each payment of 18 months. That is about 2.2 billion rows of 200 bytes in a row store. The job needs four columns, 28 bytes of each row.", "lang": "kotlin",
    "code": "val columns = listOf(\n    Column(\"card_id\", 8), Column(\"merchant_id\", 4), Column(\"amount_cents\", 8), Column(\"created_at\", 8),\n    Column(\"everything_else\", 172),\n)\nval asRows = Table(rows = 2_200_000_000L, columns = columns, layout = Layout.ROW)"},
   {"say": "Compute the bytes that the job reads in each layout. Assume that Parquet makes the four columns 4 times smaller.", "lang": "kotlin",
    "code": "val need = setOf(\"card_id\", \"merchant_id\", \"amount_cents\", \"created_at\")\nval rowBytes = ScanMath.bytesRead(asRows, need)                         // 440 GB\nval asParquet = asRows.copy(layout = Layout.COLUMNAR, compressionRatio = 4.0)\nval columnBytes = ScanMath.bytesRead(asParquet, need)                   // 15.4 GB"},
   {"say": "Time two plans. Plan 1 is one machine that reads the Parquet files at 3 GB per second. Plan 2 is 20 machines that read the rows at 500 MB per second, with 30 seconds of startup.", "lang": "kotlin",
    "code": "val oneMachine = ScanMath.scanSeconds(columnBytes, 3 * GB)              // 5.1 s\nval cluster = ScanMath.clusterSeconds(\n    rowBytes, 128 * MiB, 500 * MB, machines = 20, startupSeconds = 30.0,\n)                                                                       // 74 s"},
   {"say": "Decide. One machine is more than 10 times faster, because it reads 28 times fewer bytes. The cost is one copy of the 440 GB into Parquet. Make the copy once, and run each later recount on it.", "lang": "text",
    "code": "row store, 20 machines:    440 GB   74 s\nParquet, 1 machine:        15.4 GB  5.1 s"}
  ]
 },
 "lab": {
  "title": "Build a scan calculator for quick estimates",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l01/ScanMath.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 9 tests failed with `NotImplementedError`.",
   "Write `scanSeconds` and `blockCount`. Keep `blockCount` in `Long`: one test gives it 10 PB in blocks of 1 byte.",
   "Write `clusterSeconds`. The busiest machine gets `ceil(blocks / machines)` blocks, and never more bytes than the file. Add the startup once.",
   "Write `bytesRead`. A `ROW` table reads each column. Reject an unknown column first.",
   "Write `machinesNeeded` with a loop over the machine counts, and run the tests until all 9 pass."
  ],
  "hints": [
   "To divide whole numbers and round up, use `(a + b - 1) / b`.",
   "In `bytesRead`, multiply before you divide: `Math.round(rows.toDouble() * bytesPerRow / compressionRatio)`.",
   "More machines than blocks cannot help, so the loop in `machinesNeeded` can stop at `blockCount(bytes, blockSize)`, and then return `null`."
  ],
  "done_when": "All 9 tests in `ScanMathTest` pass."
 },
 "drill": {
  "title": "Estimate a cluster scan from memory",
  "minutes": 5,
  "prompt": "Close the lab. A 5 TB CSV file sits on 40 machines in 128 MiB blocks. Each disk reads 200 MB per second, and the job has 45 seconds of startup. Compute the time of a full scan on paper. Then write `clusterSeconds` from memory and check your number with it.",
  "answer": {"lang": "kotlin", "src": "fun clusterSeconds(bytes: Long, blockSize: Long, bytesPerSecond: Long, machines: Int, startupSeconds: Double = 0.0): Double {\n    val blocks = (bytes + blockSize - 1) / blockSize        // 37,253 blocks for 5 TB\n    val busiest = (blocks + machines - 1) / machines        // 932 blocks on the busiest machine\n    val busiestBytes = minOf(bytes, busiest * blockSize)    // never more than the file\n    return startupSeconds + busiestBytes.toDouble() / bytesPerSecond\n}\n\n// 45 + 932 x 134,217,728 / 200,000,000 = 45 + 625 = about 670 s, a little over 11 minutes\n"}
 },
 "recap": [
  "A full scan costs its bytes divided by the bandwidth of the slowest stage. One core parsed CSV at 581 to 661 MB per second.",
  "More threads made the scan faster, but 12 threads gave about 5 times, not 12 times.",
  "Machines add a startup that does not split and a wait for the slowest machine, and each task gets at least one block.",
  "A columnar file lets a query read only its columns: 47.7 MB from Parquet in place of about 1 GB from CSV.",
  "Most data and most queries fit on one machine, so do the arithmetic before you rent a cluster."
 ],
 "quiz": [
  {"q": "A nightly job reads 600 GB of Parquet from object storage. The machine pulls 1.5 GB per second from the storage, and its CPU decodes Parquet at 4 GB per second. How long does the scan take?",
   "options": ["About 2.5 minutes", "About 7 minutes", "About 10 minutes", "About 40 minutes"],
   "answer": 1,
   "why": "The slowest stage sets the speed, and here it is the storage. At 1.5 GB per second, 600 GB take 400 seconds, about 7 minutes. The choice of 2.5 minutes uses the speed of the CPU, which can decode only the bytes that arrived."},
  {"q": "A 2 GB file has blocks of 128 MiB, and the scan runs one task for each block. You run it on 50 idle machines. How many machines do work?",
   "options": ["50", "16", "15", "1"],
   "answer": 2,
   "why": "2,000,000,000 / 134,217,728 is 14.9, so the file has 15 blocks and 15 tasks. The other 35 machines wait. 16 comes from a division by 128,000,000, and 50 assumes that the work splits as finely as you like."},
  {"q": "You double the machines of a scan job, and its time almost does not change. Which cause fits best?",
   "options": ["The data is compressed", "The startup, or one slow machine, takes most of the time",
               "The files are in a columnar format", "Each machine now reads fewer blocks"],
   "answer": 1,
   "why": "More machines shorten only the part that splits: the reading. The startup is paid one time, and the job waits for its slowest machine. If those two take most of the time, more machines do not help.",
   "from": "found-05"},
  {"q": "A table has 40 columns of the same width. A query needs 4 of them. You move the table from CSV to a columnar format that compresses it 4 times. How many fewer bytes does the query read?",
   "options": ["4 times fewer", "10 times fewer", "40 times fewer", "No change, because a query reads full rows"],
   "answer": 2,
   "why": "4 of 40 columns cut the bytes 10 times, and the compression cuts them 4 times more: 40 times fewer. 10 times forgets the compression."},
  {"q": "A team stores 300 GB of payments. People ask about the last 7 days, about 6 GB, a few times an hour. What must the team try first?",
   "options": ["A Spark cluster of 20 machines", "One machine with DuckDB on Parquet files, one folder for each day",
               "A larger row-store database server", "A cluster, because the data grows each day"],
   "answer": 1,
   "why": "The queries read about 6 GB, less after the columns are skipped. At about 600 MB per second on one core, that is seconds on one machine. A cluster adds startup and a slowest machine, and buys nothing at this size."}
 ],
 "terms": [
  {"term": "Batch job", "plain": "A program that reads a large, fixed pile of input in one run and computes its result from all of it."},
  {"term": "Full scan", "plain": "Reading each record of a table, or of the part that a query needs."},
  {"term": "Bandwidth", "plain": "The bytes per second that one stage can move: a disk, a network link, or a core that parses a file."},
  {"term": "Page cache", "plain": "The memory where the operating system keeps recently read file data, so the next read skips the disk."},
  {"term": "Scale-out and scale-up", "plain": "More machines that share the work, or one larger machine."},
  {"term": "Straggler", "plain": "The slowest machine or task of a job. The job cannot end before it ends."},
  {"term": "Block", "plain": "The unit in which a file is split for the tasks: 128 MiB by default in HDFS."},
  {"term": "Columnar layout", "plain": "The values of each column stored together, so a query reads only the columns that it names."}
 ],
 "explain_back": {
  "prompt": "A manager asks if the team needs a Spark cluster for a store of reports. It holds 2 TB today and grows 50 GB a month, and its screens show the last 30 days. Answer with numbers.",
  "answer": "Not yet. The size that counts is what the screens read: 30 days is about 50 GB. Stored by column, with one folder for each day, a screen that needs 5 of 40 columns reads about 6 GB, and less after compression. One machine reads that in seconds. A cluster adds startup and a slowest machine, and it buys nothing at this size. I look again when one query must read many terabytes, or when a job runs for hours and must survive the loss of a machine."
 },
 "deeper": {
  "minutes": 10,
  "body": "Amdahl's law gives the ceiling. Take the 1 TB scan at 500 MB per second with 60 seconds of startup. One machine takes 2,060 seconds, and n machines take 60 + 2,000 / n. The time never goes below 60 seconds. So the speedup can never pass 2,060 / 60, about 34 times. 100 machines already give 2,060 / 80, about 26 times.\n\nObject storage changes the bandwidth, not the formula. A read from Amazon S3 is a series of HTTP requests, and each waits before its first byte arrives. One request at a time is slow, so engines keep many requests open at once. The bandwidth then depends on the number of requests in flight. Measure it on your own storage before you trust a number from a laptop."
 },
 "sources": [
  {"title": "Dean and Ghemawat: MapReduce: Simplified Data Processing on Large Clusters (OSDI 2004)", "url": MR},
  {"title": "Jordan Tigani: Big Data is Dead (MotherDuck, 2023)", "url": TIGANI},
  {"title": "Apache Hadoop: hdfs-default.xml", "url": "https://hadoop.apache.org/docs/stable/hadoop-project-dist/hadoop-hdfs/hdfs-default.xml"},
  {"title": "Spark SQL: Performance tuning", "url": "https://spark.apache.org/docs/latest/sql-performance-tuning.html"},
  {"title": "Apache Parquet: File format", "url": "https://parquet.apache.org/docs/file-format/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/batch01_stage.py)
from batch01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
