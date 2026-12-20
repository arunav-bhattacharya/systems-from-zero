"""Lesson batch-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch05.py

The running example: 400,000 made-up payments in two Parquet files, one sorted by amount and one in payment order
(labs/bigdata/src/demo/kotlin/sfz/batch/l05/demo/PaymentParquet.kt). Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max, Spark 4.1.4 in local mode, DuckDB JDBC 2.0.0.1) or from a source that the
text names. The runs are listed in brief/retrofit/batch-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = f"./gradlew :bigdata:demo -Pmain={main}"
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l05/demo"
FMT = "https://parquet.apache.org/docs/file-format/"
CONF = "https://parquet.apache.org/docs/file-format/configurations/"
ENC = "https://parquet.apache.org/docs/file-format/data-pages/encodings/"
PIDX = "https://parquet.apache.org/docs/file-format/pageindex/"
SPQ = "https://spark.apache.org/docs/latest/sql-data-sources-parquet.html"
PJ = "https://github.com/apache/parquet-java/blob/master/parquet-hadoop/README.md"

# ------------------------------------------------------------------ part 1
S0 = """Cut the rows into slices, store each slice column by column, and write a map of the slices at the end of the file. That is a Parquet file, and a reader opens it from the back.

The payments have five columns: `payment_id`, `merchant_id`, `card_country`, `status` and `amount_cents`. A CSV file stores each payment whole, line after line. To add up the amounts, a reader reads each byte of each line. A column file keeps each column together, so a reader fetches the amounts and skips the rest. On S3, a reader can ask for one byte range of a file.

One long run for each column fails on the write side. The writer must hold the whole table before it can write the second column. So Parquet cuts the rows into slices called row groups. Inside a row group, the values of one column form a column chunk. A file with 5 columns and 4 row groups has 20 chunks.

The writer learns where each chunk starts only after it writes it. So it writes the map last, at the end of the file: the footer. For each chunk, the footer keeps the byte offset, the size, the encoding, and the smallest and largest value. The Parquet docs give the reason: the metadata comes after the data to allow single pass writing. After the footer come 4 bytes with its length, then the letters `PAR1`. The file also starts with `PAR1`.

A reader takes three steps:

1. Read the last 8 bytes: the footer length and `PAR1`.
2. Read the footer.
3. Read only the chunks that the query needs, each as one byte range.

`FooterDemo` wrote the 400,000 payments sorted by amount, 3,631,674 bytes. Its last 8 bytes were `0b 09 00 00 50 41 52 31`. The first four, read little-endian, are 0x090b: a footer of 2,315 bytes.

The Parquet docs recommend row groups of 512 MB to 1 GB. parquet-java, the writer of Spark, cuts one at 128 MB by default (`parquet.block.size`). The demo asks DuckDB for 100,000 rows in each group, so a small file still has four.

Next action: run `FooterDemo`, and decode the footer length before you read it."""


def file_wide():
    s = Svg(700, 150, "Anatomy of a Parquet file from left to right: PAR1, row group 0 with five column chunks, row groups 1 "
                      "to 3, the footer of 2,315 bytes, the 4-byte footer length, and PAR1. The footer has the accent.")
    s.card(4, 40, 56, 40, "PAR1", "stone", "cap sm")
    s.text(229, 22, "row group 0: 100,352 rows", "cap sm mute")
    for i, c in enumerate(["pay_id", "merch", "ctry", "status", "amt"]):
        s.card(66 + i * 66, 30, 62, 60, c, "sky", "cap sm")
    s.card(398, 30, 90, 60, "rg 1 to 3", "lilac", "lbl sm")
    s.card(494, 30, 100, 60, "footer", "acc", sub="2,315 bytes")
    s.card(600, 30, 44, 60, "len", "stone", "cap sm")
    s.card(648, 40, 50, 40, "PAR1", "stone", "cap sm")
    s.text(544, 112, "chunk map", "cap sm mute")
    s.text(622, 112, "4 bytes", "cap sm mute")
    s.text(350, 140, "a reader reads the end first, then only the chunks it needs", "cap sm mute")
    return s.svg()


def file_phone():
    s = Svg(340, 340, "Anatomy of a Parquet file from top to bottom: PAR1, row group 0 with five column chunks, row groups 1 "
                      "to 3, the footer, the 4-byte length, and PAR1.")
    s.card(110, 6, 120, 30, "PAR1", "stone", "lbl sm")
    s.text(170, 56, "row group 0: 100,352 rows", "cap sm mute")
    for i, c in enumerate(["pay_id", "merch", "ctry", "status", "amt"]):
        s.card(7 + i * 66, 64, 62, 44, c, "sky", "cap sm")
    s.card(22, 118, 296, 40, "row groups 1 to 3", "lilac", "lbl sm")
    s.card(22, 168, 296, 54, "footer", "acc", sub="offsets, sizes, min and max")
    s.card(22, 232, 296, 30, "footer length: 4 bytes", "stone", "lbl sm")
    s.card(110, 272, 120, 30, "PAR1", "stone", "lbl sm")
    s.text(170, 326, "a reader reads the end first", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "The map of a Parquet file is at its end",
    "The layout of `sorted.parquet` from `FooterDemo`, not to scale.",
    file_wide(), file_phone(),
    "Layout from the Parquet file format docs; sizes from `FooterDemo` on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """Turn repeated values into small codes, and repeated codes into runs. Parquet does this to each column before any compression, and the writer chooses how.

A status is one of four words, such as `AUTHORIZED` or `REFUNDED`. `EncodingsDemo` writes the same 100,352 payments several ways and prints the size of one chunk:

| Column | Encoding | Bytes |
|---|---|---|
| status | `PLAIN`, each word in full | 1,254,547 |
| status | dictionary and 2-bit codes | 25,577 |
| status | dictionary, rows sorted by status | 99 |
| payment_id 0, 1, 2, ... | `PLAIN`, 8 bytes each | 802,839 |
| payment_id 0, 1, 2, ... | `DELTA_BINARY_PACKED` | 469 |
| amount_cents, random | `DELTA_BINARY_PACKED` | 238,907 |

Dictionary encoding stores the four words once, and each row stores a code. Four words need 2 bits each: 100,352 rows times 2 bits is 25,088 bytes, near the measured 25,577. The Parquet docs say that the codes use a hybrid of run-length encoding and bit packing. Sort by status, and the codes form four long runs. A run costs only its value and its count, so the chunk falls to 99 bytes.

Delta encoding stores the first value and then each difference. The ids 0, 1, 2 differ by 1, so they pack into 469 bytes. Random amounts have large differences, and they pack only to 238,907 bytes.

Compression comes after the encoding: a general byte squeezer such as Snappy or Zstd, on each page. Spark uses Snappy unless you set `spark.sql.parquet.compression.codec`. The random amounts took 476,459 bytes with Snappy and 309,537 with Zstd.

Two rules follow. The writer chooses the encodings: DuckDB used delta encoding only with `PARQUET_VERSION V2`. And a dictionary has a limit. The Parquet docs say that a writer falls back to plain encoding when the dictionary grows too large. A unique reference code does that.

Next action: run `EncodingsDemo`, and compute the 2-bit size before you read the line."""

ROWS1 = [("plain words", 1_254_547, "1,254,547 B", "peach"), ("dictionary codes", 25_577, "25,577 B", "lilac"),
         ("dictionary, sorted", 99, "99 B", "mint")]
L1 = ("Bar chart of one status chunk of 100,352 rows: plain words 1,254,547 bytes, dictionary codes 25,577 bytes, "
      "dictionary with rows sorted by status 99 bytes. The plain bar has the accent.")
FIG1 = figure(
    "Codes and sorting shrink the status column",
    "One chunk of 100,352 statuses with four values, written three ways.",
    bars(ROWS1, 1_254_547, L1, 0), bars(ROWS1, 1_254_547, L1, 0, wide=False),
    "`EncodingsDemo` with DuckDB on the test Mac. The 99-byte bar is too short to see; its value is on the right.")

# ------------------------------------------------------------------ part 3 (the video "parquet-pushdown" sits here)
S2 = """Sort each file by the column that you filter on most. The footer keeps the smallest and largest value of each chunk, and a reader skips each row group whose range cannot match.

A fraud analyst wants each payment above 2,400 euros: `WHERE amount_cents > 240000`. Column pruning already skips the columns that the query does not name. To skip rows, the reader compares the filter with the min and max of each `amount_cents` chunk. That is predicate pushdown: the condition goes down to the file reader.

Min and max describe a range, not the values in it. So the order of the rows decides what a reader can skip. Two demo files hold the same 400,000 payments:

- `random.parquet` is in payment order. Each row group holds amounts from about 100 to about 250,000. Each one may match.
- `sorted.parquet` is sorted by amount. Row group 3 holds 188,241 to 250,099, and the three others end below 240,000.

`SkippingDemo` ran the query on both files in three runs:

```text
sorted.parquet  Spark scan handed on  98,944 rows, 16,200 match.  DuckDB read 382.7 kB
random.parquet  Spark scan handed on 400,000 rows, 16,200 match.  DuckDB read 2.3 MB
```

The answer was the same 16,200 rows. On the sorted file, Spark unpacked one row group of four. On the random file, it unpacked all four, and the filter dropped 96% of the rows afterwards. Spark pushed the same filter both times.

One sort tidies one column. In the sorted file, each `merchant_id` chunk still holds 0 to 499. The random file is the mirror: its `payment_id` chunks hold 0 to 100,351, then 100,352 to 200,703, up to 399,999. So a lookup by payment id skips three row groups there.

A Parquet file does not change after the write. To tidy one, you write a new file. Spark's Parquet reader pushes filters by default (`spark.sql.parquet.filterPushdown`), and so does DuckDB.

Next action: run `SkippingDemo`, and predict the rows that each scan hands on."""


def ranges(sorted_):
    lo = [100, 63_033, 125_677, 188_241] if sorted_ else [100, 106, 104, 109]
    hi = [63_031, 125_677, 188_240, 250_099] if sorted_ else [250_095, 250_099, 250_097, 250_098]

    def draw(s, x, y):
        X = lambda v: x + 40 + v / 250_100 * 270
        for i in range(4):
            yy = y + 6 + i * 24
            s.text(x + 18, yy + 13, "rg" + str(i), "cap sm mute")
            read_it = hi[i] > 240_000
            hue = ("acc" if sorted_ else "lilac") if read_it else "stone"
            s.rect(X(lo[i]), yy, X(hi[i]) - X(lo[i]), 18, "card " + hue)
        s.line(X(240_000), y, X(240_000), y + 104, "ln-r")
        s.text(X(240_000) - 4, y + 118, "240,000", "cap sm mute", "end")
        s.text(x + 40, y + 118, "reads " + ("1 of 4" if sorted_ else "4 of 4"), "cap sm mute", "start")
    return draw


L2 = ("Two versions of the footer ranges of amount_cents in four row groups. In random.parquet, each range runs from about "
      "100 to 250,000, so all four cross the dashed line at 240,000 and are read. In sorted.parquet, the ranges sit end to "
      "end, and only row group 3 crosses the line: the accent, 1 of 4 read.")
FIG2 = figure(
    "Sorted rows let the footer rule out row groups",
    "The min and max of `amount_cents` in each row group. A grey range cannot hold a match.",
    compare(L2, 124, ("random.parquet", ranges(False)), ("sorted.parquet", ranges(True))),
    compare(L2, 124, ("random.parquet", ranges(False)), ("sorted.parquet", ranges(True)), wide=False),
    "Footer values read with DuckDB `parquet_metadata` on the test Mac. Same 400,000 payments; only the order differs.")

# ------------------------------------------------------------------ part 4
S3 = """Count the rows that the scan read, and do not trust the list of pushed filters. `PushedFilters` in the Spark plan says what Spark asked the reader to use, not what the file let it skip.

`PushdownDemo` writes a week of 200,000 payments sorted by `created_at`, in small row groups. It writes them twice: once with `TIMESTAMP_MICROS`, once with the Spark default. Then it runs four filters:

| Filter | PushedFilters | Rows handed on |
|---|---|---|
| `created_at >= '2026-11-07'` | `GreaterThanOrEqual(created_at, ...)` | 31,502 of 200,000 |
| `date_format(created_at, 'yyyy-MM-dd') = '2026-11-07'` | `IsNotNull(created_at)` only | 200,000 |
| `merchant_id = 42` | `EqualTo(merchant_id,42)` | 200,000 |
| `created_at >= '2026-11-07'`, default file | `GreaterThanOrEqual(created_at, ...)` | 200,000 |

The first filter works: the scan skipped most row groups and handed on 31,502 rows, of which 28,568 match.

A function around the column breaks it. The footer has min and max of `created_at`, not of a formatted string. So Spark pushes only `IsNotNull`. Write a range on the raw column.

Unsorted data breaks it. `merchant_id = 42` is pushed in full, but each row group holds shops 0 to 499.

A column with no statistics breaks it. The Spark guide says that `spark.sql.parquet.outputTimestampType` defaults to `INT96`, a non-standard type. In the demo file with `INT96`, DuckDB found min and max in 0 of 28 chunks of `created_at`. In the `TIMESTAMP_MICROS` file, all 22 chunks had them. The same filter on the same rows then reads everything.

Each of the three gives the right rows, so nobody sees the full read. Spark shows "number of output rows" for the scan in the SQL tab of its web UI. DuckDB reports the bytes that it read with `EXPLAIN ANALYZE`.

Min and max cannot find one value among millions of unsorted values. Parquet has two extras for that. A bloom filter answers "is this value here?" with no or maybe.

parquet-java leaves it off by default; DuckDB 2.0 wrote one for each dictionary column of the demo file. The page index keeps min and max for each page, near the footer, so a reader can skip pages inside a row group.

Next action: run `PushdownDemo`, and guess each row count from `PushedFilters` first."""

ROWS3 = [("created_at >= (micros)", 31_502, "31,502", "mint"), ("date_format(created_at)", 200_000, "200,000", "peach"),
         ("merchant_id = 42", 200_000, "200,000", "peach"), ("created_at >= (INT96)", 200_000, "200,000", "peach")]
L3 = ("Bar chart of the rows that the Spark scan handed on, out of 200,000: created_at range on the TIMESTAMP_MICROS file "
      "31,502; date_format of created_at 200,000; merchant_id equal to 42 200,000; created_at range on the INT96 file "
      "200,000, with the accent. All four filters appear in PushedFilters.")
FIG3 = figure(
    "Three of four pushed filters still read all rows",
    "Rows that the Spark scan handed on, out of 200,000, in `PushdownDemo`.",
    bars(ROWS3, 200_000, L3, 3), bars(ROWS3, 200_000, L3, 3, wide=False),
    "Spark 4.1.4 on the test Mac. The last bar is the same filter as the first, on a file with INT96 times.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-05",
 "format": 2,
 "title": "Columnar files: Parquet internals and pushdown",
 "minutes": 55,
 "goal": "By the end, you can read the layout of a Parquet file from its footer, and predict which row groups a filter skips. You can also find the filters that look pushed down and still read each row.",
 "before": [
  {"id": "batch-04", "idea": "A filter on the partition column skips whole directories; inside a directory, the engine still opens each file."},
  {"id": "batch-01", "idea": "Reading two Parquet columns took 48 MB where the CSV took 1 GB, because Parquet keeps columns apart."}
 ],
 "warmup": {
  "q": "A Parquet file holds 400,000 payments in 4 row groups, and keeps the min and max amount of each. The rows are in payment order, so each row group has amounts from about 1 to 2,500 euros. How many row groups can a reader skip for amounts above 2,400 euros?",
  "options": ["Three, because only about 4% of the rows match", "None, because the range of each row group reaches above 2,400 euros",
              "All four, because the filter goes to the file reader", "It depends on the compressor"],
  "answer": 1,
  "why": "A reader skips a row group only when its min and max prove that no row can match. In `SkippingDemo`, the file in payment order handed on all 400,000 rows. The same rows sorted by amount handed on 98,944: one row group of four."
 },
 "sections": [
  {"h": "Row groups, chunks and a footer", "body": S0, "figure": FIG0,
   "refs": [{"title": "Apache Parquet: File format", "url": FMT, "kind": "docs"},
            {"title": "Apache Parquet: Configurations", "url": CONF, "kind": "docs"},
            {"title": "parquet-java: parquet-hadoop configuration", "url": PJ, "kind": "docs"}],
   "try": {"title": "Open a Parquet file from the back", "minutes": 4,
    "steps": ["Run `FooterDemo` from the `labs` folder.",
              "Find the 4 bytes of the footer length. Decode them yourself, little-endian.",
              "Check that `merchant_id` of row group 0 starts where `payment_id` ends."],
    "code": kt(f"{D}/FooterDemo.kt", "sfz.batch.l05.demo.FooterDemoKt"),
    "expect": "```text\nfile:          sorted.parquet, 3,631,674 bytes\nfirst 4 bytes: PAR1\nlast 8 bytes:  0b 09 00 00 50 41 52 31  (PAR1)\nfooter:        2,315 bytes, starting at byte 3,629,351\nrow group 0: 100,352 rows\n  payment_id    at byte          4   486,462 bytes  min 0          max 399997\n  merchant_id   at byte    486,466   115,342 bytes  min 0          max 499\n  card_country  at byte    601,808    25,556 bytes  min DE         max NL\n  status        at byte    627,364    25,592 bytes  min AUTHORIZED max REFUNDED\n  amount_cents  at byte    652,956   257,085 bytes  min 100        max 63031\nrow group 1: 100,352 rows\n  ...\n  amount_cents  at byte  1,563,047   256,142 bytes  min 63033      max 125677\n  ... row groups 2 and 3 look the same\n```\n\n4 + 486,462 is 486,466, the offset of `merchant_id`."}},
  {"h": "Codes, runs and differences", "body": S1, "figure": FIG1,
   "refs": [{"title": "Apache Parquet: Encodings", "url": ENC, "kind": "docs"}],
   "try": {"title": "Write one column five ways", "minutes": 3,
    "steps": ["Compute the bytes of 100,352 codes of 2 bits each.",
              "Run `EncodingsDemo` from the `labs` folder.",
              "Compare the three `status` lines, and say what sorting changed."],
    "code": kt(f"{D}/EncodingsDemo.kt", "sfz.batch.l05.demo.EncodingsDemoKt"),
    "expect": "```text\nstatus: 4 distinct values\n  strings, no dictionary               PLAIN                 1,254,547 bytes\n  dictionary + 2-bit codes             PLAIN_DICTIONARY         25,577 bytes\n  dictionary, rows sorted by status    PLAIN_DICTIONARY             99 bytes\npayment_id: 0, 1, 2, 3, ...\n  8-byte values                        PLAIN                   802,839 bytes\n  deltas (Parquet v2)                  DELTA_BINARY_PACKED         469 bytes\namount_cents: random\n  8-byte values                        PLAIN                   802,839 bytes\n  deltas (Parquet v2)                  DELTA_BINARY_PACKED     238,907 bytes\n  8-byte values, then Snappy           PLAIN                   476,459 bytes\n  8-byte values, then Zstd             PLAIN                   309,537 bytes\n```\n\nSorting changed no value. It changed the order, and the codes became four runs."}},
  {"h": "Min and max skip whole row groups", "body": S2, "figure": FIG2,
   "refs": [{"title": "Spark: Parquet files, configuration", "url": SPQ, "kind": "docs"}],
   "try": {"title": "One filter on sorted and random rows", "minutes": 4,
    "steps": ["Read the four ranges of the sorted file in the figure.",
              "Predict the rows that Spark unpacks for `amount_cents > 240000` on each file.",
              "Run `SkippingDemo`, and compare the bytes that DuckDB read."],
    "code": kt(f"{D}/SkippingDemo.kt", "sfz.batch.l05.demo.SkippingDemoKt"),
    "expect": "```text\nSELECT merchant_id, amount_cents WHERE amount_cents > 240000\nSpark's PushedFilters: [IsNotNull(amount_cents), GreaterThan(amount_cents,240000)]\nsorted.parquet  Spark scan handed on  98,944 rows, 16,200 match.  DuckDB read 382.7 kB\nrandom.parquet  Spark scan handed on 400,000 rows, 16,200 match.  DuckDB read 2.3 MB\n```\n\n98,944 is the size of row group 3. Its two chunks of the query are 113,895 and 252,426 bytes, most of the 382.7 kB."}},
  {"h": "Pushed down, and still reads everything", "body": S3, "figure": FIG3,
   "refs": [{"title": "Apache Parquet: Page index", "url": PIDX, "kind": "docs"},
            {"title": "Spark: Parquet files, spark.sql.parquet.outputTimestampType", "url": SPQ, "kind": "docs"}],
   "try": {"title": "Four filters, one that works", "minutes": 4,
    "steps": ["Read `PushdownDemo.kt`. It writes the week twice, with two time types.",
              "Run the demo, and read only the `PushedFilters` lines first.",
              "Guess each row count, then read it. Find the two filters with the same `PushedFilters`."],
    "code": kt(f"{D}/PushdownDemo.kt", "sfz.batch.l05.demo.PushdownDemoKt"),
    "expect": "```text\nWHERE created_at >= '2026-11-07'   (TIMESTAMP_MICROS file)\n  PushedFilters: [IsNotNull(created_at), GreaterThanOrEqual(created_at,2026-11-07 00:00:00.0)]\n  scan handed on 31,502 of 200,000 rows; 28,568 match\nWHERE date_format(created_at, 'yyyy-MM-dd') = '2026-11-07'   (TIMESTAMP_MICROS file)\n  PushedFilters: [IsNotNull(created_at)]\n  scan handed on 200,000 of 200,000 rows; 28,568 match\nWHERE merchant_id = 42   (TIMESTAMP_MICROS file)\n  PushedFilters: [IsNotNull(merchant_id), EqualTo(merchant_id,42)]\n  scan handed on 200,000 of 200,000 rows; 414 match\nWHERE created_at >= '2026-11-07'   (INT96 file)\n  PushedFilters: [IsNotNull(created_at), GreaterThanOrEqual(created_at,2026-11-07 00:00:00.0)]\n  scan handed on 200,000 of 200,000 rows; 28,568 match\n```"}}
 ],
 "analogy": "Picture moving house. You pack books into twenty boxes and write on each one the range of authors inside, such as \"A to C\". To find one author, you open one box. A friend packs in any order and writes \"books\" on each box, so the friend opens all twenty. The footer is the list of all the labels on one sheet, and sorting means you pack in order. The picture breaks at the repack: you can repack a box, but a Parquet file is never changed; you write a new one.",
 "in_your_world": "Each Spark or DuckDB query on S3 Parquet files uses the footer. When a filtered query is slow, check the rows that the scan read, not only `PushedFilters`. Check that your writers sort by the column of your most common filter, and that Spark writes `TIMESTAMP_MICROS` and not `INT96`. A function around a filter column, such as `date_format`, turns the skip off.",
 "mistake": "The usual mistake is to read `PushedFilters` in the plan and stop there. The list says what Spark asked for. In `PushdownDemo`, three of four pushed filters still read all 200,000 rows: a function around the column, unsorted data, and `INT96` times with no statistics. Count the rows that the scan handed on.",
 "compare": {
  "title": "The footer ranges of amount_cents, payment order and sorted",
  "a": {"label": "random.parquet (payment order)", "lang": "text",
        "src": "row group   rows      amount min   amount max\n0           100,352          100      250,095\n1           100,352          106      250,099\n2           100,352          104      250,097\n3            98,944          109      250,098\n\nWHERE amount_cents > 240000: each row group may match\nread 4 of 4 row groups"},
  "b": {"label": "sorted.parquet (sorted by amount)", "lang": "text",
        "src": "row group   rows      amount min   amount max\n0           100,352          100       63,031\n1           100,352       63,033      125,677\n2           100,352      125,677      188,240\n3            98,944      188,241      250,099\n\nWHERE amount_cents > 240000: only row group 3 may match\nread 1 of 4 row groups"},
  "note": "Same 400,000 payments, same columns, same writer. Only the order of the rows differs, and with it the ranges in the footer. In payment order, each row group is a sample of the whole table, so its min and max are those of the table. Sorted, each row group owns its own part of the range."
 },
 "worked": {
  "title": "Make an hourly fraud query skip data",
  "steps": [
   {"say": "The fraud team asks about one hour of a day of card checks, and the query reads the whole day. Look at the footer first: does `created_at` have min and max?", "lang": "sql",
    "code": "SELECT row_group_id, type, stats_min, stats_max\nFROM parquet_metadata('auth/dt=2026-11-06/part-00000.parquet')\nWHERE path_in_schema = 'created_at';\n-- type INT96 and empty stats_min, stats_max: nothing to skip with"},
   {"say": "The writing job uses the Spark default for times. Switch it to `TIMESTAMP_MICROS`, and sort the rows of each day by time, so each row group covers a short part of the day.", "lang": "kotlin",
    "code": "spark.conf().set(\"spark.sql.parquet.outputTimestampType\", \"TIMESTAMP_MICROS\")\nauthorizations\n    .repartition(col(\"dt\"))                      // one task, one file for each day\n    .sortWithinPartitions(\"dt\", \"created_at\")    // near rows, near times\n    .write().mode(SaveMode.Overwrite)\n    .partitionBy(\"dt\")\n    .parquet(\"s3a://lake/authorizations/\")"},
   {"say": "Write the filter on the raw column. A function around `created_at` hides it from the footer.", "lang": "sql",
    "code": "-- before: a string for each row; only IsNotNull is pushed\nWHERE dt = '2026-11-06' AND date_format(created_at, 'HH') = '14'\n\n-- after: a range on the raw column\nWHERE dt = '2026-11-06'\n  AND created_at >= TIMESTAMP '2026-11-06 14:00:00'\n  AND created_at <  TIMESTAMP '2026-11-06 15:00:00'"},
   {"say": "Measure. With the rows sorted by time, one hour touches about a twenty-fourth of the day, plus at most one row group at each edge.", "lang": "kotlin",
    "code": "val q = spark.read().parquet(\"s3a://lake/authorizations/\").where(hourFilter)\nq.collectAsList()\n// Spark UI, SQL tab, the Scan parquet node: \"number of output rows\"\n// before: each row of the day; after: about 1/24 of them"}
  ]
 },
 "lab": {
  "title": "Read a Parquet footer and decide what to skip",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l05/ParquetFooter.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 failed. Read `ParquetFooter.read`, which is already written.",
   "Write `footerLength` with a `RandomAccessFile`. The test decodes the footer at the length that you give.",
   "Write `mayContain` and `rowGroupsToRead`. A chunk with no min and max must always be read.",
   "Write `bytesToRead`. The test compares your sum with the footer as DuckDB reads it.",
   "Write `SortedWriter.write`, and run the tests until all 8 pass."
  ],
  "hints": [
   "`ByteBuffer.wrap(tail, 0, 4).order(ByteOrder.LITTLE_ENDIAN).int` decodes the length. Check `PAR1` at both ends.",
   "Two ranges overlap when each one starts before the other ends: `max >= lo && min <= hi`. For a column that the file does not have, throw `IllegalArgumentException`.",
   "For `SortedWriter`: `repartition(1)`, then `sortWithinPartitions(column)`, then `.option(\"parquet.block.size\", rowGroupBytes)`."
  ],
  "done_when": "All 8 tests in `ParquetFooterTest` pass."
 },
 "drill": {
  "title": "Skip from the footer",
  "minutes": 4,
  "prompt": "Close the lab. Write three functions of a Parquet reader. One finds the footer length. One says if a chunk with a min and max may hold a value between `lo` and `hi`. One adds the bytes to fetch.",
  "answer": {"lang": "kotlin", "src": "fun footerLength(file: File): Int = RandomAccessFile(file, \"r\").use { f ->\n    f.seek(f.length() - 8)                                   // [length: 4 bytes LE][PAR1]\n    val tail = ByteArray(8).also { f.readFully(it) }\n    require(String(tail, 4, 4, Charsets.US_ASCII) == \"PAR1\")\n    ByteBuffer.wrap(tail, 0, 4).order(ByteOrder.LITTLE_ENDIAN).int\n}\n\nfun mayContain(min: Long?, max: Long?, lo: Long, hi: Long): Boolean =\n    min == null || max == null || (max >= lo && min <= hi)   // no stats: must read\n\nfun bytesToRead(groups: List<RowGroup>, keep: List<Int>, columns: Set<String>): Long =\n    groups.filter { it.index in keep }\n        .sumOf { g -> columns.sumOf { g.columns.getValue(it).bytes } }"}
 },
 "recap": [
  "A Parquet file is row groups of column chunks, with the map of all chunks in a footer at the end.",
  "Dictionary codes, runs and deltas shrink a column before compression, and sorting makes the runs long.",
  "The footer keeps min and max of each chunk, so sorted rows let a reader skip whole row groups.",
  "A filter in `PushedFilters` can still read each row: count the rows that the scan handed on."
 ],
 "quiz": [
  {"q": "A Spark job writes one Parquet file each day with default settings. A filter on one hour of `created_at` reads each row group, and the plan shows `GreaterThanOrEqual(created_at, ...)` in `PushedFilters`. What is the cause?",
   "options": ["Snappy compression hides the min and max", "Spark writes times as `INT96` by default, and the footer has no min or max for them",
               "Parquet keeps min and max for 128 MB of rows at most", "The filter needs a `dt` partition column"],
   "answer": 1,
   "why": "`spark.sql.parquet.outputTimestampType` defaults to `INT96`. In `PushdownDemo`, 0 of 28 `INT96` chunks had min and max, and the scan handed on all 200,000 rows. With `TIMESTAMP_MICROS`, it handed on 31,502."},
  {"q": "A file has 10 columns of about the same size, in 8 row groups. A query reads 2 columns, and its filter skips 6 of the 8 row groups. About what share of the data does it fetch?",
   "options": ["20%", "25%", "5%", "75%"],
   "answer": 2,
   "why": "Column pruning keeps 2 of 10 columns, 20%. Row group skipping keeps 2 of 8, 25%. The two multiply: 0.2 times 0.25 is 5%."},
  {"q": "Which `status` chunk is smallest, for the same 100,000 rows and 4 values?",
   "options": ["Plain words, compressed with Zstd", "Dictionary codes, rows in random order",
               "Dictionary codes, rows sorted by status", "Plain words, rows sorted, no compression"],
   "answer": 2,
   "why": "In `EncodingsDemo`, dictionary codes took 25,577 bytes, and the same codes sorted into four runs took 99 bytes. Sorted plain words still store each word in full."},
  {"q": "A query filters `WHERE merchant_id = 42` on files sorted by `created_at`. `PushedFilters` has `EqualTo(merchant_id,42)`. What does the reader skip?",
   "options": ["Each row group except the one with merchant 42", "Nothing, because the filter was not pushed",
               "About half of the row groups", "Nothing: the merchant_id range of each row group covers 42"],
   "answer": 3,
   "why": "The filter is pushed, but rows sorted by time mix all the shops, so each row group holds 0 to 499. In `PushdownDemo`, the scan handed on all 200,000 rows for 414 matches."},
  {"q": "A table has one directory for each day by `dt`, and the files of each day are sorted by `merchant_id`. A query filters `WHERE dt = '2026-11-05' AND merchant_id = 4711`. What does each filter do?",
   "options": ["`dt` picks one directory; `merchant_id` skips row groups by their min and max", "Both filters skip directories",
               "`merchant_id` skips directories, and `dt` skips row groups", "Only `dt` helps, because min and max need a partition column"],
   "answer": 0,
   "why": "Partition pruning works on directory names, so only `dt` skips directories. In the files of that day, the min and max of the sorted `merchant_id` rule out most row groups.",
   "from": "batch-04"}
 ],
 "terms": [
  {"term": "Row group", "plain": "A slice of the rows of a Parquet file, stored column by column."},
  {"term": "Column chunk", "plain": "The values of one column inside one row group."},
  {"term": "Footer", "plain": "The map at the end of a Parquet file: offsets, sizes, encodings, and min and max of each chunk."},
  {"term": "Dictionary encoding", "plain": "Each distinct value is stored once, and each row stores a small code."},
  {"term": "Predicate pushdown", "plain": "The filter goes down to the file reader, which skips row groups whose min and max cannot match."},
  {"term": "PushedFilters", "plain": "The list in a Spark plan of the filters that Spark gave the reader, not of what it skipped."},
  {"term": "INT96", "plain": "The non-standard time type that Spark writes by default; its chunks had no min and max in the demo."}
 ],
 "explain_back": {
  "prompt": "A teammate says that pushdown is on by default in Spark, so each filter on a Parquet table skips data. Answer with the demo results.",
  "answer": "Pushdown being on means Spark hands the filter to the reader. The reader can skip only a row group whose min and max rule the filter out. In `PushdownDemo`, three of four pushed filters still read all 200,000 rows: one wrapped the column in `date_format`, one was on unsorted `merchant_id`, and one was on `INT96` times with no min and max."
 },
 "deeper": {
  "minutes": 8,
  "body": "Text columns have a catch in their statistics. parquet-java can cut long min and max strings: `parquet.columnindex.truncate.length` is 64 bytes for the page index. A cut range must still cover the real values. So it can be wider than the true range, and it only causes extra reads.\n\nThat rule holds for all of pushdown. Min and max can make a reader read too much, never too little. The filter above the scan still checks each row that it gets, so the answer stays right. That is also why a broken skip is silent."
 },
 "sources": [
  {"title": "Apache Parquet: File format", "url": FMT},
  {"title": "Apache Parquet: Encodings", "url": ENC},
  {"title": "Apache Parquet: Page index", "url": PIDX},
  {"title": "Spark: Parquet files", "url": SPQ},
  {"title": "parquet-java: parquet-hadoop configuration", "url": PJ}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/batch05_stage.py)
from batch05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
