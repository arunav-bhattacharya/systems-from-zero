"""Lesson batch-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch04.py

The running example: a week of made-up payments, 10,000 a day, kept as Parquet files in one directory per day
(labs/bigdata/src/demo/kotlin/sfz/batch/l04/demo/DemoLake.kt). Each number and each output in the text comes from a
run on the test Mac (Apple M2 Max, Spark 4.1.4 in local mode, DuckDB JDBC 2.0.0.1, PostgreSQL 18.7 in the lab
container) or from a source that the text names. The runs are listed in brief/retrofit/batch-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = f"./gradlew :bigdata:demo -Pmain={main}"
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l04/demo"
HIVE = "https://www.vldb.org/pvldb/vol2/vldb09-938.pdf"
DUCK = "https://duckdb.org/docs/2.0/data/partitioning/hive_partitioning.html"
HMS = "https://hive.apache.org/docs/latest/admin/adminmanual-metastore-3-0-administration/"
REPAIR = "https://spark.apache.org/docs/latest/sql-ref-syntax-ddl-repair-table.html"
LIST = "https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html"

# ------------------------------------------------------------------ part 1
S0 = """Write the name, the columns and the location of a folder in a shared catalog. Then SQL can query the folder as a table. That is what Hive did, and each lake engine still does it.

A folder of Parquet files has data, but SQL needs three more facts:

- a name for the data, such as `payments`
- the columns and their types: the schema
- the location of the files, and their format

DuckDB can take all three in the query: `FROM read_parquet('/lake/payments/*.parquet')`. That works for one person. With fifty analysts, each one copies the path into each query. A moved folder then breaks each saved query.

The Hive paper of Facebook (VLDB 2009) starts here. Each question needed a MapReduce program, and the paper calls such programs hard to maintain and reuse. Hive let analysts write SQL. It kept the description of each table in a small relational database, the metastore. In 2009, Facebook had several thousand Hive tables with more than 700 TB.

A Hive table is two things kept apart. The files sit in one directory for each table. The metastore keeps the name, the schema, the format and the location. An engine looks up the name, and then reads the files.

Nothing checks the files on the way in. A job that copies a file into the directory adds rows, with no `INSERT`. `SchemaOnReadDemo` showed it on the test Mac. The count went from 2,000 to 3,000 rows when a third file landed.

A fourth file had the text `'12.50 EUR'` in `amount_cents`, and the write worked. The next query failed: `Could not convert string '12.50 EUR' to INT64`. That is schema on read. PostgreSQL 18.7 rejected the same row at `INSERT`.

An external table only points at its files. The Hive guide says that `DROP TABLE` then deletes the description and leaves the files. A managed table owns its files, and `DROP TABLE` deletes them too. Lakes use external tables, because many programs share the files.

Next action: run `SchemaOnReadDemo`, and find the query that fails."""


def table_wide():
    s = Svg(700, 160, "A Hive table is two things kept apart: a metastore entry with the name, the columns, the format and "
                      "the location, and a directory of Parquet files that the location points to.")
    s.text(130, 18, "metastore", "cap mute")
    for i, t in enumerate(["name: payments", "columns: payment_id, ...", "format: parquet", "location: /lake/payments/"]):
        s.card(20, 28 + i * 32, 220, 28, t, "acc" if i == 3 else "sky", "lbl sm")
    s.line(246, 138, 324, 58, "ln", True)
    s.text(500, 18, "storage", "cap mute")
    s.card(330, 28, 340, 28, "/lake/payments/", "stone")
    for i in range(3):
        s.card(360 + i * 104, 70, 96, 30, "part-" + str(i), "lilac", "lbl sm")
    s.text(500, 130, "files only: no name, no schema check", "cap sm mute")
    return s.svg()


def table_phone():
    s = Svg(340, 300, "A Hive table: a metastore entry with the name, columns, format and location, and the directory of "
                      "Parquet files that the location points to.")
    s.text(170, 16, "metastore", "cap mute")
    for i, t in enumerate(["name: payments", "columns: payment_id, ...", "format: parquet", "location: /lake/payments/"]):
        s.card(50, 26 + i * 32, 240, 28, t, "acc" if i == 3 else "sky", "lbl sm")
    s.line(170, 156, 170, 178, "ln", True)
    s.text(170, 196, "storage", "cap mute")
    s.card(50, 206, 240, 28, "/lake/payments/", "stone")
    for i in range(3):
        s.card(30 + i * 96, 244, 88, 30, "part-" + str(i), "lilac", "lbl sm")
    s.text(170, 292, "files only: no name, no schema check", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "A table is a metastore entry plus a directory",
    "The entry describes the files, and its location points at them.",
    table_wide(), table_phone(),
    "After the Hive paper (VLDB 2009). The engine reads the entry first, then the files. Nothing checks a file when it lands.")

# ------------------------------------------------------------------ part 2 (the video "hive-partitions" sits here)
S1 = """Put each day in its own directory, named `dt=2026-11-03`, and filter on `dt`. The engine then skips each other day before it opens a file. That skip is partition pruning.

A table grows by one day each day, and most questions are about the last days. With one directory, each query reads each file. After three years, a question about yesterday reads 1,095 days to use one.

So split the directory, one subdirectory for each day:

```text
payments/
  dt=2026-11-01/part-00000-....snappy.parquet
  dt=2026-11-02/part-00000-....snappy.parquet
  ...
```

Each subdirectory is a partition, and `dt` is the partition column. The value lives in the path only. Spark's `partitionBy("dt")` takes `dt` out of the rows; the first lab test checks that a file has no `dt` column. A reader turns the path back into a column. DuckDB does this with `hive_partitioning`, and reads `dt` as a `DATE`.

`PartitionPruningDemo` writes a week as 8 files in 7 directories, and DuckDB plans two queries for the same day:

```text
WHERE dt = '2026-11-03'                      -> opens 1/8 files
WHERE created_at::DATE = DATE '2026-11-03'   -> opens all 8 files
```

The second filter asks for the same day, but through `created_at`, the time inside the files. The engine cannot know that `created_at` and `dt` agree, so it opens each file. The answer is right, and nothing reports the extra reads.

The plan shows it. A DuckDB plan with `Scanning Files: 1/8` skipped files by path. A plan with no such line reads them all.

Put `dt` in the query, and keep the `created_at` filter for the exact hours. Choose a partition column that queries filter on, with few values. Three years of days is about 1,000 directories. Add a shop column with 500,000 shops, and you get 500 million directories of tiny files.

Next action: run `PartitionPruningDemo`, and predict the files of each query first."""


def days(open_all):
    def draw(s, x, y):
        for i in range(7):
            r, c = divmod(i, 4)
            on = open_all or i == 2
            hue = ("acc" if i == 2 and not open_all else "lilac") if on else "stone"
            s.card(x + 4 + c * 79, y + 4 + r * 40, 74, 32, "11-0" + str(i + 1), hue, "lbl sm")
        s.text(x + 160, y + 100, "opens all 8 files" if open_all else "opens 1 of 8 files", "cap sm mute")
    return draw


L1 = ("Two versions of one query for 3 November over seven day directories. With WHERE dt, only the directory 11-03 is "
      "opened, the accent, and six stay closed: 1 of 8 files. With WHERE created_at, all seven directories are opened: all 8 files.")
FIG1 = figure(
    "Only a filter on dt skips directories",
    "The same day asked two ways in `PartitionPruningDemo`. A grey card is a directory that DuckDB skipped.",
    compare(L1, 108, ("WHERE dt = '2026-11-03'", days(False)), ("WHERE created_at::DATE = ...", days(True))),
    compare(L1, 108, ("WHERE dt = '2026-11-03'", days(False)), ("WHERE created_at::DATE = ...", days(True)), wide=False),
    "DuckDB `EXPLAIN` on the test Mac. The directory 11-04 has 2 files, because two Spark tasks wrote parts of it.")

# ------------------------------------------------------------------ part 3
S2 = """Keep the list of partitions in the metastore, and register each new day when you write it. A day that the metastore does not know is invisible to queries.

To prune, the engine needs the list of days. It can list the table directory before each query. On S3, `ListObjectsV2` returns at most 1,000 keys for each request. The next request waits for the last one. 30,000 hourly partitions then cost 30 requests in a row before any data. So Hive keeps one entry for each partition in the metastore, next to the schema.

The Hive Metastore (HMS) is a service. Since Hive 3.0, it can run without the rest of Hive, so other engines can use it as their catalog alone. Behind it is a relational database such as MySQL or PostgreSQL. The guide says that the built-in Derby database is for simple tests only.

The truth now lives in the metastore list, not in the directories. A job that writes `dt=2026-11-08/` straight to storage adds no entry, and queries do not see the day. Two statements fix that:

```sql
ALTER TABLE payments ADD PARTITION (dt = '2026-11-08');   -- register one directory
MSCK REPAIR TABLE payments;                                -- list the location, add each missing one
```

Spark's own catalog acts the same, with no Hive. The Spark guide says that a table created over existing data has no partitions until `REPAIR TABLE`. `MetastoreDemo` showed each step on the test Mac:

```text
rows right after CREATE TABLE:     0
rows after MSCK REPAIR TABLE:      70000
partitions the catalog knows:      7
rows for 2026-11-08, before:       0
rows for 2026-11-08, after ADD:    10000
files opened for dt = 2026-11-03:   1 of 10
```

`MSCK REPAIR TABLE` lists the whole location, which is slow on S3 for a big table. So a careful job adds its own partition after it writes the files.

Next action: run `MetastoreDemo`, and say why the first count is 0."""

FIG2 = figure(
    "The engine asks the metastore, then lists files",
    "The plan of `SELECT ... WHERE dt = '2026-11-03'`, from the top to the bottom.",
    sequence("Sequence: the engine asks the metastore for the table payments and gets the schema and location. It asks for "
             "the partitions where dt is 2026-11-03 and gets one directory. Then it lists that directory in storage and "
             "reads its files. A day with no metastore entry is never listed.",
             [("Engine", "sky"), ("Metastore", "mint"), ("Storage", "lilac")],
             [("call", 0, 1, "get table payments"), ("reply", 1, 0, "schema, location"),
              ("call*", 0, 1, ("partitions where dt = 2026-11-03", "dt = 2026-11-03")), ("reply", 1, 0, "dt=2026-11-03/"),
              ("call", 0, 2, "list dt=2026-11-03/"), ("note", 2, "dt=2026-11-08/ is never listed", "stone")]),
    sequence("Sequence: the engine asks the metastore for the table, then for the partitions where dt is 2026-11-03, then "
             "lists only that directory in storage.",
             [("Engine", "sky"), ("Metastore", "mint"), ("Storage", "lilac")],
             [("call", 0, 1, "get table"), ("reply", 1, 0, "schema"),
              ("call*", 0, 1, "dt = 11-03"), ("reply", 1, 0, "dt=11-03/"),
              ("call", 0, 2, "list 11-03"), ("note", 2, "11-08 unseen", "stone")], wide=False),
    "Steps from the Hive paper and the Spark guide. In `MetastoreDemo`, day 2026-11-08 gave 0 rows until `ADD PARTITION`.")

# ------------------------------------------------------------------ part 4
S3 = """Do not trust a Hive table while a job writes into it, and keep its files few and large. Hive tracks directories, not files, and three problems come from that.

First, a write is not atomic: nobody else may see it half done, and Hive cannot promise that. A job that writes a day as 200 files publishes them one by one. A query that lists the directory in between sees part of the day.

On HDFS, a job can write to a hidden folder and rename it in one step. On S3 Standard, a directory rename copies each object, as the lesson on HDFS and MapReduce showed. A common fix for a re-run is a fresh directory and one metastore call: `ALTER TABLE ... PARTITION (...) SET LOCATION`. Readers then see the old day or the new one.

Second, the listing stays. The metastore knows which directories to read, but not the files in them. So the engine still lists each directory. At 1,000 keys for each request, a partition of 50,000 files costs 50 requests in a row.

Third, small files cost more than their bytes. Each file costs an open, a read of its footer, and on S3 one request. `SmallFilesDemo` stored the same 70,000 payments as 7 files and as 350 files, and ran the same query three times on the test Mac:

| Layout | Files | Size | Query (3 runs) |
|---|---|---|---|
| one file a day | 7 | 0.6 MB | 1.5 to 2.7 ms |
| 50 files a day | 350 | 0.8 MB | 16.3 to 18.5 ms |

The data is the same, and the query took about 8 times as long. Each file also repeats its footer and schema, so the many files are larger. On a local disk an open is cheap; on S3 each file adds a network request.

Iceberg and Delta Lake fix these three. A table format keeps a list of each data file of the table next to the data. A write becomes visible in one atomic step, when a new list takes the place of the old one. The lessons on table formats build that.

Next action: run `SmallFilesDemo` three times, and write your three times for each layout."""

ROWS3 = [("7 files, run 1", 2.1, "2.1 ms", "mint"), ("7 files, run 2", 2.7, "2.7 ms", "mint"), ("7 files, run 3", 1.5, "1.5 ms", "mint"),
         ("350 files, run 1", 18.5, "18.5 ms", "peach"), ("350 files, run 2", 18.1, "18.1 ms", "peach"), ("350 files, run 3", 16.3, "16.3 ms", "peach")]
L3 = ("Bar chart of the query time for the same 70,000 payments. As 7 files: 2.1, 2.7 and 1.5 milliseconds. As 350 files: "
      "18.5, 18.1 and 16.3 milliseconds. The first run of 350 files has the accent.")
FIG3 = figure(
    "350 small files take about 8 times as long as 7",
    "One query over the same 70,000 payments, three runs of each layout.",
    bars(ROWS3, 20, L3, 3), bars(ROWS3, 20, L3, 3, wide=False),
    "`SmallFilesDemo` with DuckDB on the test Mac, local disk. Your times differ; the ratio is the point.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-04",
 "format": 2,
 "title": "Hive: SQL on files, partitions and the metastore",
 "minutes": 50,
 "goal": "By the end, you can turn a folder of Parquet files into a table for SQL. You can lay it out so a query skips the other days. You can also say where the list of days lives, and spot the filter that reads everything.",
 "before": [
  {"id": "batch-03", "idea": "A directory rename on S3 Standard copies each object, so a commit by rename is not atomic there."},
  {"id": "batch-01", "idea": "Parquet keeps a table column by column, so a query reads only the columns that it names."}
 ],
 "warmup": {
  "q": "Payments sit in one folder for each day, `dt=2026-11-01` to `dt=2026-11-30`. A query asks for payments whose `created_at` is on 29 November or later. How many of the 30 folders does the engine open?",
  "options": ["2, because `created_at` and the folder names hold the same dates", "All 30, because the filter names `created_at` and not `dt`",
              "None, because `created_at` is not in the files", "Only the newest one"],
  "answer": 1,
  "why": "The engine skips a folder by comparing the filter with the `dt` in its name. It cannot know that `created_at` and `dt` agree, so it opens each file. In `PartitionPruningDemo`, the same day through `created_at` opened all 8 files, and through `dt` opened 1."
 },
 "sections": [
  {"h": "A folder plus a description is a table", "body": S0, "figure": FIG0,
   "refs": [{"title": "Thusoo et al.: Hive, a warehousing solution over a Map-Reduce framework (VLDB 2009)", "url": HIVE, "kind": "read"},
            {"title": "Apache Hive: Managed vs. external tables", "url": "https://hive.apache.org/docs/latest/language/managed-vs--external-tables/", "kind": "docs"}],
   "try": {"title": "Add rows by copying files", "minutes": 3,
    "steps": ["Read `SchemaOnReadDemo.kt`. It makes a DuckDB view over each Parquet file in one folder.",
              "Predict the count after the third file lands. Nobody runs `INSERT`.",
              "Run the demo from the `labs` folder, and read the line of the fourth file."],
    "code": kt(f"{D}/SchemaOnReadDemo.kt", "sfz.batch.l04.demo.SchemaOnReadDemoKt"),
    "expect": "```text\n2 files:  count_star() = 2000, sum(amount_cents) = 99302700\n3 files:  count_star() = 3000, sum(amount_cents) = 148955400\n4 files:  query failed: Conversion Error: Error while reading file \".../batch-4.parquet\": failed to cast column \"amount_cents\" from type VARCHAR to BIGINT: : Could not convert string '12.50 EUR' to INT64\n```\n\nThe write of the fourth file worked. The error comes at the first read."}},
  {"h": "One directory per day: partition pruning", "body": S1, "figure": FIG1,
   "refs": [{"title": "DuckDB 2.0: Hive partitioning", "url": DUCK, "kind": "docs"},
            {"title": "Spark: Parquet files, partition discovery", "url": "https://spark.apache.org/docs/latest/sql-data-sources-parquet.html", "kind": "docs"}],
   "try": {"title": "Make DuckDB skip six days", "minutes": 4,
    "steps": ["Read `PartitionPruningDemo.kt`. Spark writes a week with `partitionBy(\"dt\")`.",
              "Predict the files that each of the two queries opens.",
              "Run the demo, and find `dt` in the printed file paths."],
    "code": kt(f"{D}/PartitionPruningDemo.kt", "sfz.batch.l04.demo.PartitionPruningDemoKt"),
    "expect": "```text\n8 files in 7 directories, for example:\n  dt=2026-11-01/part-00000-...c000.snappy.parquet\n  dt=2026-11-02/part-00000-...c000.snappy.parquet\n  dt=2026-11-03/part-00000-...c000.snappy.parquet\nWHERE dt = '2026-11-03'                      -> opens 1/8 files\nWHERE created_at::DATE = DATE '2026-11-03'   -> opens all 8 files\n```\n\nThe long id in each file name changes on each run."}},
  {"h": "The metastore keeps the list of days", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Hive: Metastore 3.0 administration", "url": HMS, "kind": "docs"},
            {"title": "Spark SQL: REPAIR TABLE", "url": REPAIR, "kind": "docs"}],
   "try": {"title": "Lose a day and find it again", "minutes": 4,
    "steps": ["Run `PartitionPruningDemo` first; this demo uses its files.",
              "Run `MetastoreDemo` with the command of the box.",
              "Compare the two lines of 2026-11-08, and find the statement between them in the code."],
    "code": kt(f"{D}/MetastoreDemo.kt", "sfz.batch.l04.demo.MetastoreDemoKt"),
    "expect": "```text\nrows right after CREATE TABLE:     0\nrows after MSCK REPAIR TABLE:      70000\npartitions the catalog knows:      7\nrows for 2026-11-08, before:       0\nrows for 2026-11-08, after ADD:    10000\nfiles opened for dt = 2026-11-03:   1 of 10\n```\n\nThe files were on disk from the start. Only the list of the catalog changed."}},
  {"h": "Where Hive breaks", "body": S3, "figure": FIG3,
   "refs": [{"title": "Amazon S3 API: ListObjectsV2", "url": LIST, "kind": "docs"}],
   "try": {"title": "Store one week as 7 and as 350 files", "minutes": 3,
    "steps": ["Predict how much slower 350 files are than 7, for the same rows.",
              "Run `SmallFilesDemo` three times from the `labs` folder.",
              "Compare the sizes, and say why the many files are larger."],
    "code": kt(f"{D}/SmallFilesDemo.kt", "sfz.batch.l04.demo.SmallFilesDemoKt"),
    "expect": "```text\nfew-files     7 files,  0.6 MB, query   2.1 ms\nmany-files  350 files,  0.8 MB, query  18.5 ms\n```\n\nThat is the first of three runs on the test Mac. The others gave 2.7 and 18.1 ms, then 1.5 and 16.3 ms."}}
 ],
 "analogy": "Picture the shoebox of receipts from the lesson on why big data systems exist, one box for each day, with the date on the lid. A question about 3 November opens one box. A question about the time printed on each receipt opens every box, because the lid shows only the date. A list of the boxes inside the cupboard door is the metastore. A box put on the shelf and not written on the list is never opened. The picture breaks at the writes: you can see a person still filling a box, and an engine cannot.",
 "in_your_world": "Each Spark or Hive table on S3 that says `PARTITIONED BY` works this way. When a dashboard query is slow, run `EXPLAIN` and check that the partition column is in the filter. When a new day shows zero rows, check that the job registered its partition. When a table has thousands of tiny files for each day, plan a compaction job.",
 "mistake": "The usual mistake is a filter on the timestamp column and not on the partition column, such as `WHERE created_at >= '2026-11-29'`. The answer is right and the query reads the whole table. Nothing fails, so nobody sees it until the bill or the wait grows. Put the `dt` filter next to the timestamp filter, and check the plan once.",
 "compare": {
  "title": "One bad row: schema on write and schema on read",
  "a": {"label": "PostgreSQL 18.7: schema on write", "lang": "sql", "title": "psql in the lab container",
        "src": "CREATE TABLE payments (payment_id bigint PRIMARY KEY, amount_cents bigint NOT NULL);\n\nINSERT INTO payments VALUES (3000, '12.50 EUR');\n-- ERROR:  invalid input syntax for type bigint: \"12.50 EUR\"\n\nSELECT count(*) FROM payments;\n-- 0: the bad row never landed"},
  "b": {"label": "A lake with DuckDB: schema on read", "lang": "sql", "title": "SchemaOnReadDemo",
        "src": "-- an upstream job writes text into amount_cents; the write works\nCOPY (SELECT 3000 AS payment_id, '12.50 EUR' AS amount_cents)\n  TO 'raw/payments/batch-4.parquet' (FORMAT parquet);\n\nSELECT count(*), sum(amount_cents) FROM payments;\n-- Conversion Error: ... Could not convert string '12.50 EUR' to INT64"},
  "note": "PostgreSQL owns its data files and checks each row when it arrives, so the bad row never lands. The lake owns only a description, and files arrive from any job. The first query that reads the bad file pays for it, and so does each query after it, until somebody removes the file."
 },
 "worked": {
  "title": "Lay out a table of card checks for a fraud team",
  "steps": [
   {"say": "A fraud team asks for daily totals of the last seven days, and for all rows of one shop in the last 30 days. Say a day is 4 million rows, about 160 MB compressed, kept 3 years. Count the directories of each layout.", "lang": "text",
    "code": "dt only:            1,095 directories, ~160 MB each\ndt + card_country:  1,095 x 30     = 32,850 directories, ~5 MB each\ndt + merchant_id:   1,095 x 50,000 = 54,750,000 directories, ~3 KB each"},
   {"say": "Choose `dt` alone. The shop question is real, but a shop column gives millions of tiny files. Sort the rows of each day by shop in place of that. The lesson on Parquet shows how a reader then skips most of each file.", "lang": "kotlin",
    "code": "authorizations\n    .repartition(col(\"dt\"))                                 // one task, one file for each day\n    .sortWithinPartitions(\"dt\", \"merchant_id\", \"created_at\")\n    .write().mode(SaveMode.Overwrite)\n    .partitionBy(\"dt\")\n    .parquet(\"s3a://lake/authorizations/\")"},
   {"say": "Register the table one time. Then the job that writes each day adds its own partition at the end. No query waits for a repair that lists all of S3.", "lang": "sql",
    "code": "CREATE TABLE authorizations (auth_id BIGINT, merchant_id INT, card_id BIGINT,\n  amount_cents BIGINT, created_at TIMESTAMP, dt STRING)\nUSING parquet PARTITIONED BY (dt) LOCATION 's3a://lake/authorizations/';\n\n-- after each daily write, in the same job\nALTER TABLE authorizations ADD IF NOT EXISTS PARTITION (dt = '2026-11-07');"},
   {"say": "Query with `dt` in the filter, and keep the shop filter for the reader to use inside the files.", "lang": "sql",
    "code": "SELECT count(*), sum(amount_cents)\nFROM authorizations\nWHERE dt BETWEEN '2026-10-09' AND '2026-11-07'   -- skips directories\n  AND merchant_id = 4711;                       -- skips parts of files"}
  ]
 },
 "lab": {
  "title": "A Hive-style payments lake, read two ways",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l04/PaymentsLake.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 5 failed, because each test needs `writeByDay` first.",
   "Write `writeByDay` with `partitionBy(\"dt\")`. Its test also checks that a file has no `dt` column.",
   "Write `registerTable` with the column list of its KDoc, and `refreshPartitions` with one SQL statement.",
   "Write `dailyTotal`. Its test calls `inputFiles()` on your query and expects the files of one day only.",
   "Write `dailyTotalSql` for DuckDB, and run the tests until all 5 pass."
  ],
  "hints": [
   "A table created over existing directories starts with no partitions. `MSCK REPAIR TABLE name` adds them.",
   "`spark.table(table).where(col(\"dt\").equalTo(dt)).agg(sum(\"amount_cents\"))`. A filter on `to_date(col(\"created_at\"))` gives the right total and fails the file count.",
   "`read_parquet('<root>/**/*.parquet', hive_partitioning = true)` turns `dt=...` into a column. The test reads the `Scanning Files` line of `EXPLAIN`."
  ],
  "done_when": "All 5 tests in `PaymentsLakeTest` pass."
 },
 "drill": {
  "title": "Register a lake, then skip the catalog",
  "minutes": 4,
  "prompt": "Close the lab. Write the Spark SQL that turns a tree of `dt=` directories of Parquet payments into a table, and the statement that registers one new day. Then write the DuckDB query for the total of one day from the same files, with no catalog.",
  "answer": {"lang": "sql", "src": "-- Spark: the catalog keeps the schema and the list of partitions\nCREATE TABLE payments (payment_id BIGINT, amount_cents BIGINT, created_at TIMESTAMP, dt STRING)\nUSING parquet PARTITIONED BY (dt) LOCATION '/data/lake/payments';\nMSCK REPAIR TABLE payments;                                   -- the days already on disk\nALTER TABLE payments ADD PARTITION (dt = '2026-11-08');       -- one new day\n\n-- DuckDB: no catalog, the paths are the list of partitions\nSELECT sum(amount_cents)\nFROM read_parquet('/data/lake/payments/**/*.parquet', hive_partitioning = true)\nWHERE dt = '2026-11-08';"}
 },
 "recap": [
  "A Hive table is a metastore entry with the name, schema, format and location, plus a directory of files that nothing checks.",
  "One directory for each day lets a filter on `dt` skip the other days; a filter on `created_at` reads them all.",
  "The metastore keeps the list of partitions, so a day written without `ADD PARTITION` or a repair is invisible.",
  "Hive tracks directories and not files, so writes are not atomic, listings stay, and small files cost time."
 ],
 "quiz": [
  {"q": "A table has one directory for each day by `dt`, for 90 days. Which filter makes the engine open the files of one day only?",
   "options": ["`WHERE created_at >= '2026-11-03' AND created_at < '2026-11-04'`", "`WHERE dt = '2026-11-03'`",
               "`WHERE to_date(created_at) = '2026-11-03'`", "`WHERE amount_cents > 0 ORDER BY dt LIMIT 10`"],
   "answer": 1,
   "why": "Only a filter on the partition column can be compared with the directory names. The two `created_at` filters pick the same rows and read each file. A sort by `dt` filters nothing."},
  {"q": "A job wrote `dt=2026-11-08/` into the location of a table an hour ago. A query for that day returns zero rows, and the files are there. What is the cause?",
   "options": ["The metastore has no partition for 2026-11-08, so the engine never lists it", "The files are still being compressed",
               "Parquet files need an index before a read", "The dashboard shows a cached answer from yesterday"],
   "answer": 0,
   "why": "The engine asks the metastore which partitions match, and lists only those directories. In `MetastoreDemo`, the day gave 0 rows before `ADD PARTITION` and 10000 after. A cached answer shows the numbers of yesterday, not zero for a new day."},
  {"q": "Somebody runs `DROP TABLE payments` on an external Hive table. What happens to its files?",
   "options": ["They are deleted", "They go to a trash folder for a set period",
               "They stay, and only the metastore entry goes", "They move into the Hive warehouse directory"],
   "answer": 2,
   "why": "Hive does not own the files of an external table. `DROP TABLE` deletes the description and leaves the files. Deletion, with a trash folder when `PURGE` is not given, is for a managed table."},
  {"q": "A stream writes a small file into each hourly partition each 30 seconds. After a month, queries are slow, but the table is only 20 GB. Why?",
   "options": ["20 GB is too much for Parquet", "The metastore holds at most 1,000 partitions",
               "Hourly partitions turn off pruning", "About 86,000 tiny files each cost a listing entry, an open and a footer read"],
   "answer": 3,
   "why": "120 files an hour for 720 hours is 86,400 files. The fixed cost of each file is larger than its bytes. In `SmallFilesDemo`, 350 files took about 8 times as long as 7 for the same rows. Compaction merges them."},
  {"q": "A MapReduce job writes its output with 50 reducers. How many data files does it put in its output directory?",
   "options": ["1", "50", "One for each map task", "One for each distinct key"],
   "answer": 1,
   "why": "Each reducer writes one output file, `part-00000` to `part-00049`. So the number of tasks that write a table decides how many files each partition gets.",
   "from": "batch-03"}
 ],
 "terms": [
  {"term": "Metastore", "plain": "The catalog of Hive: a service over a relational database that keeps the schema, format, location and partitions of each table."},
  {"term": "Schema on read", "plain": "Files land with no check, and the schema is applied when a query reads them."},
  {"term": "External table", "plain": "A table that only points at its files, so `DROP TABLE` leaves them."},
  {"term": "Partition", "plain": "One subdirectory of a table for one value of the partition column, such as `dt=2026-11-03`."},
  {"term": "Partition pruning", "plain": "Skipping each partition that cannot match the filter, before a file is opened."},
  {"term": "MSCK REPAIR TABLE", "plain": "The statement that lists the table location and adds each partition that the metastore does not have."},
  {"term": "Small files problem", "plain": "Many tiny files cost more in opens, footers and requests than their bytes cost to read."}
 ],
 "explain_back": {
  "prompt": "A teammate filters a dashboard on `created_at` for one day. The table is partitioned by day, so the teammate says the query reads one day. Answer with what you saw.",
  "answer": "The table is partitioned by `dt`, and the engine skips directories only by comparing the filter with the `dt` in their names. It cannot know that `created_at` matches `dt`. In `PartitionPruningDemo`, the same day through `created_at` opened all 8 files, and through `dt` opened 1. Add a `dt` filter next to the `created_at` filter."
 },
 "deeper": {
  "minutes": 8,
  "body": "Hive had a second layout tool: buckets. The Hive paper says that each partition can be split into buckets by a hash of a column, and that each bucket is one file. Bucket 7 of `card_id` then holds the same cards each day.\n\nBucketing is the shuffle of the lesson on HDFS and MapReduce, paid one time at write time and kept on disk. Say two tables are bucketed on the same key into the same number of buckets. A join can then pair bucket 7 with bucket 7, and no rows move. The catch stays: both sides must agree on the key and the count of buckets."
 },
 "sources": [
  {"title": "Thusoo et al.: Hive, a warehousing solution over a Map-Reduce framework (VLDB 2009)", "url": HIVE},
  {"title": "Apache Hive: Metastore 3.0 administration", "url": HMS},
  {"title": "Spark SQL: REPAIR TABLE", "url": REPAIR},
  {"title": "DuckDB 2.0: Hive partitioning", "url": DUCK},
  {"title": "Amazon S3 API: ListObjectsV2", "url": LIST}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/batch04_stage.py)
from batch04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
