"""Lesson store-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store11.py

The running example: the 1,000,000 payments with six columns of box 1 (PostgreSQL) and of the DuckDB demo
(labs/internals/src/demo/kotlin/sfz/store/l11/demo/ColumnStoreDemo.kt). Each number comes from a run on the test Mac
(Apple M2 Max, PostgreSQL 18.7 in the container of labs/env/postgres.yml, DuckDB 2.0.0 in the JVM) or from a source
that the text names. The runs are listed in brief/retrofit/store-11.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, flow, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :internals:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def block(path, start):
    """A block of a lab file: the first line that starts with `start` (after its indent), to its closing brace."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith(start))
    pad = len(lines[i]) - len(lines[i].lstrip())
    j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith(" " * pad + "}") and len(lines[k]) - len(lines[k].lstrip()) == pad)
    return "\n".join(l[pad:] for l in lines[i:j + 1]) + "\n"


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


COLUMN = f"{lab}/solution/kotlin/sfz/store/l11/Column.kt"
DEMO = f"{lab}/demo/kotlin/sfz/store/l11/demo/ColumnStoreDemo.kt"
PG = "https://www.postgresql.org/docs/18/"
DUCK_BLOG = "https://duckdb.org/2022/10/28/lightweight-compression.html"
SNOW = "https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions"
RS = "https://docs.aws.amazon.com/redshift/latest/dg/t_Sorting_data.html"
PG_UP = "docker compose -f env/postgres.yml"

# ------------------------------------------------------------------ part 1
S0 = """Store each column in its own array, and a sum of one column reads one array. A row store keeps whole rows together, so the same sum reads every page of the table.

Picture a shoebox of paper receipts, one for each card payment. Each receipt has every detail: the id, the shop, the currency, the status, the amount and the time. To add up the amounts, you read every receipt. That is a row store.

The `payments` table of the box has the same six columns and 1,000,000 rows. On the test Mac, PostgreSQL 18.7 stored it in 8,404 pages of 8 kB, 66 MB. One row took 64 bytes, and its amount took 8 of them. `SELECT sum(amount_cents) FROM payments` touched all 8,404 pages: `Buffers: shared hit=8404`. The query uses one column, and the scan pays for six.

The heap of PostgreSQL fills each page with whole rows. That layout is the row layout (NSM). It is correct for the work of an app:

1. A new payment writes one row into one page.
2. A read of payment 42 by its id reads one page and gets each column.

A report is the other case: two columns of 50 million rows. For that work, turn the table on its side. Cut each receipt into strips, one strip for each detail, and keep one binder for each detail, with the strips in the same order. To add up the amounts, you open one binder. That is the column layout (DSM). Row 7 is the seventh value of each array, so the database can put a row back together from its position.

For the box data, the amount array is 1,000,000 times 8 bytes: 8 MB in place of 66 MB, before any compression.

The price is the single row. A new payment writes to six arrays, and a full payment reads from six places. So column stores load data in large batches, and they cut a table into row groups. Each column of a row group is a chunk. On the test Mac, DuckDB 2.0.0 put the 1,000,000 payments in 9 row groups of 122,880 rows. Parquet files use the same plan: row groups, with one column chunk for each column.

Next action: run the box, and write how many pages you expect the sum to touch."""

def layout(cols, acc_col):
    def draw(s, x, y):
        names = ["id", "shop", "cur", "amount"]
        if cols:
            for k, n in enumerate(names):
                cx = x + 4 + k * 79
                s.rect(cx, y, 74, 118, "card " + ("acc" if k == acc_col else "lilac"))
                s.text(cx + 37, y + 20, n, "lbl" + (" on-acc" if k == acc_col else ""))
                for r in range(3):
                    s.text(cx + 37, y + 48 + r * 26, f"row {r + 1}", "cap sm" + (" on-acc" if k == acc_col else ""))
        else:
            for r in range(3):
                ry = y + r * 40
                s.card(x + 4, ry, 312, 34, f"row {r + 1}:  id  shop  cur  amount", "lilac")
    return draw

def fig0(wide):
    return compare(
        "Three payments stored two ways. Row layout: each row holds id, shop, currency and amount together, so a sum "
        "of amounts reads each row. Column layout: one array for each column, so the sum reads only the amount array.", 118,
        ("Row layout: read all", layout(False, None)), ("Column layout: read one", layout(True, 3)), wide=wide)

FIG0 = figure(
    "A sum reads every row, or one column",
    "The same three payments in a heap page (left) and in four column arrays (right).",
    fig0(True), fig0(False),
    "On the test Mac, the sum touched all 8,404 pages of the 66 MB heap. The amount array of the same rows is 8 MB.")

TRY0 = psql("psql", r"""
DROP TABLE IF EXISTS payments, shuffled CASCADE;
CREATE TABLE payments (id bigint, merchant_id int, currency text, status text,
                       amount_cents bigint, created_at timestamp);
INSERT INTO payments
  SELECT g, 1 + (g * 7919) % 10000,
         (ARRAY['EUR','EUR','EUR','GBP','USD','SEK'])[1 + (g * 31) % 6],
         CASE WHEN g % 50 = 0 THEN 'refunded' WHEN g % 20 = 0 THEN 'failed' ELSE 'settled' END,
         (g * 104729) % 100000,
         TIMESTAMP '2026-10-01' + g * interval '2 seconds'
  FROM generate_series(1, 1000000::bigint) g;
VACUUM ANALYZE payments;

SELECT pg_size_pretty(pg_relation_size('payments')) AS heap, relpages FROM pg_class WHERE relname = 'payments';
SELECT avg(pg_column_size(p.*))::int AS row_bytes, avg(pg_column_size(p.amount_cents))::int AS amount_bytes
FROM payments p;
SET max_parallel_workers_per_gather = 0;
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF) SELECT sum(amount_cents) FROM payments;
""")

# ------------------------------------------------------------------ part 2 (the video "column-compression" sits here)
S1 = """Values of one column look alike, so a column store squeezes each chunk with a cheap encoding: a dictionary, bit-packing or runs. On the test Mac, DuckDB stored the 1,000,000 payments in 5.5 MB, against the 66 MB heap of PostgreSQL.

The `currency` column of the box holds four different strings. `status` holds three. `amount_cents` holds numbers below 100,000 in 8-byte slots. `created_at` grows by 2 seconds from one row to the next.

Why not zip each column with gzip or zstd? The DuckDB team gave three reasons in 2022. Not measured here. Source: the DuckDB blog. A general compressor is slow to undo, and it needs blocks of 256 kB or more to compress well. It also hides the patterns of the data from the engine.

So column stores use lightweight encodings. Each one fits one pattern and is cheap to undo in a scan:

1. Dictionary encoding stores each distinct value one time, in a sorted list, and replaces each value with its position: a code. Four currencies become codes 0 to 3.
2. Bit-packing stores each number in the fewest bits that hold the largest one. Codes 0 to 3 need 2 bits, so 1,000,000 currencies take 250 kB. A frame of reference first subtracts the smallest value of the chunk.
3. Run-length encoding (RLE) stores a value one time, with the number of times it repeats.

Here the binders stop being a good picture: a paper strip with a 0 on it is as thick as a strip with EUR. Bits get smaller, and paper does not.

The lab tests measure each encoding. 1,000 amounts below 100,000 need 17 bits each: 2,144 bytes in place of 8,000. The times of one hour need 12 bits after the frame of reference. A sorted column of 100,000 statuses makes 5 runs: 60 bytes in place of 800,000.

No encoding wins each time. RLE on data with no runs makes it larger: 12 bytes for each run in the lab, against 8 for a plain value.

So an engine chooses for each chunk. DuckDB tries its methods on each segment and keeps the best. In the demo, it chose `BitPacking` for the four number columns and `DICT_FSST` for the two text columns. `DICT_FSST` is a dictionary whose strings FSST squeezes again. `ColumnChunk.of` in the lab makes the same choice between three encodings.

Next action: run the demo, and guess the encoding of `currency` before you read it."""

def codes(enc):
    vals = ["EUR", "EUR", "GBP", "EUR", "USD", "SEK"]
    key = {"EUR": "0", "GBP": "1", "SEK": "2", "USD": "3"}
    def draw(s, x, y):
        for k, v in enumerate(vals):
            cx = x + 4 + k * 52
            s.card(cx, y, 48, 34, key[v] if enc else v, "lilac")
        if enc:
            s.rect(x + 4, y + 50, 312, 46, "card acc")
            s.text(x + 160, y + 69, "key: 0 EUR, 1 GBP, 2 SEK, 3 USD", "lbl on-acc")
            s.text(x + 160, y + 87, "each code: 2 bits", "cap sm on-acc")
        else:
            s.rect(x + 4, y + 50, 312, 46, "card stone")
            s.text(x + 160, y + 69, "each value: the full string", "lbl")
            s.text(x + 160, y + 87, "four values, repeated", "cap sm")
    return draw

def fig1(wide):
    return compare(
        "The currency column two ways. Plain: EUR, EUR, GBP, EUR, USD, SEK, each a full string. Dictionary encoded: the "
        "codes 0, 0, 1, 0, 3, 2, with one sorted key, 0 EUR, 1 GBP, 2 SEK, 3 USD, and each code in 2 bits.", 96,
        ("Plain strings", codes(False)), ("Dictionary and 2-bit codes", codes(True)), wide=wide)

FIG1 = figure(
    "Four currencies become 2-bit codes and one key",
    "Six values of the `currency` column, plain (left) and dictionary encoded (right).",
    fig1(True), fig1(False),
    "The key is sorted, so `currency < 'GBP'` is `code < 1` on the codes. DuckDB chose `DICT_FSST` for this column on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """Write the smallest and the largest value of each chunk, and a scan skips each chunk whose range misses the condition. That pair is a zone map. It works only when the load order keeps similar values together.

A query for one day, `created_at` on 15 October, still decodes each chunk of `created_at`, unless the scan can rule chunks out first. So the engine notes the min and the max of each chunk when it writes the chunk. In the binders, that is the first and the last date on the spine.

Before it decodes a chunk, the scan compares the range of the chunk with the condition:

1. The day is outside the range: no row can match, so the scan skips the chunk.
2. The full range is inside the condition: each row matches, so `count(*)` adds the row count of the chunk.
3. Else the scan decodes the chunk and checks each row.

On the test Mac, each DuckDB row group covered about 2.8 days of payments, and the one-day query scanned 2 of the 9 row groups. The demo then shuffles the same rows into a second table, and the same query scanned 9 of 9. In the shuffled copy, each row group holds payments from the full month.

So a zone map skips only what the load order kept together. Payments arrive in time order, so `created_at` and `id` grow from chunk to chunk. `amount_cents` is in random order, and each chunk holds amounts from near 0 to near 100,000.

PostgreSQL has zone maps as an index: BRIN (block range index). It keeps the min and the max of a column for each range of 128 pages by default. On the test Mac, a BRIN index on `created_at` took 24 kB, and a B+tree on the same column took 21 MB. The one-day query through BRIN read 512 of the 8,404 pages (`Heap Blocks: lossy=512`) and removed 17,728 rows of the neighbour days. On the shuffled copy, it read all 8,384 pages and removed 956,800 rows to keep 43,200.

BRIN fits a table that grows only at its end and gets queries by time, such as a log of account changes. A B+tree finds rows in any order, at about 900 times the size here.

Next action: run the box, and write how many pages you expect the one-day query to read through BRIN."""

def groups(sorted_):
    def draw(s, x, y):
        for k in range(9):
            s.rect(x + 4 + k * 35, y, 31, 40, "card lilac" if sorted_ else "card stone")
        if sorted_:
            s.card(x + 4, y + 56, 132, 46, "groups 0 to 3", "stone", sub="skipped")
            s.card(x + 144, y + 56, 66, 46, "4, 5", "acc", sub="read")
            s.card(x + 218, y + 56, 98, 46, "6 to 8", "stone", sub="skipped")
        else:
            s.card(x + 4, y + 56, 312, 46, "groups 0 to 8: read", "stone", sub="each spans the full month")
    return draw

def fig2(wide):
    return compare(
        "Nine DuckDB row groups for one-day query. In time order: groups 0 to 3 and 6 to 8 are skipped, and groups 4 and 5 "
        "are read. Shuffled: each group spans the full month, so all 9 are read.", 102,
        ("In time order: 2 of 9", groups(True)), ("Shuffled: 9 of 9", groups(False)), wide=wide)

FIG2 = figure(
    "Zone maps skip 7 of 9 row groups in time order",
    "The 9 row groups of `created_at` for `WHERE created_at` on 15 October, in load order (left) and shuffled (right).",
    fig2(True), fig2(False),
    "From the DuckDB demo on the test Mac: `Row Groups Scanned: 2 / 9`, then `9 / 9`, and 43,200 rows each time.")

TRY2 = psql("psql", r"""
SET max_parallel_workers_per_gather = 0;
CREATE INDEX payments_created_brin ON payments USING brin (created_at);
SELECT pg_size_pretty(pg_relation_size('payments_created_brin')) AS brin_size;
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
  SELECT count(*), sum(amount_cents) FROM payments
  WHERE created_at >= '2026-10-15' AND created_at < '2026-10-16';
CREATE INDEX payments_created_btree ON payments (created_at);
SELECT pg_size_pretty(pg_relation_size('payments_created_btree')) AS btree_size;
DROP INDEX payments_created_btree;

CREATE TABLE shuffled AS SELECT * FROM payments ORDER BY md5(id::text);
CREATE INDEX shuffled_created_brin ON shuffled USING brin (created_at);
VACUUM ANALYZE shuffled;
SET enable_seqscan = off;
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
  SELECT count(*), sum(amount_cents) FROM shuffled
  WHERE created_at >= '2026-10-15' AND created_at < '2026-10-16';
RESET ALL;
""")

# ------------------------------------------------------------------ part 4
S3 = """Cloud warehouses keep a zone map for each file that they write, and they skip each file that cannot match. Snowflake and Redshift give the same lesson as the shuffled table: the load order decides what a query skips.

This part has no run, because the services need an account. Each fact comes from the documentation of the service. Not measured here.

Snowflake cuts each table into micro-partitions of 50 to 500 MB of data before compression. For each micro-partition it keeps the range of values of each column and the number of distinct values. A query checks its `WHERE` against these notes first, and it does not read a micro-partition that cannot match. The docs call this pruning. The docs give the ideal case: one hour of a year of data reads 1/8760 of the micro-partitions.

The docs also say that the table is cut in the order of the data as it is inserted or loaded. Payments loaded in time order prune well by date. A condition on one shop does not, because each micro-partition holds payments of many shops.

Snowflake measures this as the clustering depth: the average number of micro-partitions that overlap, 1 or more, and smaller is better. A clustering key tells Snowflake to sort the data again in the background.

Amazon Redshift stores columns in 1 MB blocks, with the min and the max of each block. A sort key stores the rows in its order. The AWS docs give an example: five years of data sorted by date. A query for one month can remove up to 98% of the blocks.

A compound sort key helps conditions on its first columns. An interleaved sort key gives each column equal weight. The docs recommend `SORTKEY AUTO`, where Redshift chooses the key.

Writes are the weak point. A change of one value in a sorted, compressed file means a new file. So warehouses collect new rows and write them in bulk, as an LSM tree does.

Next action: do the box on paper, and then read its answer."""

# ------------------------------------------------------------------ part 5
S4 = """Keep the rows of the app in a row store, and send them to a column store in large batches for reports. A column store is slow at single-row work.

A scan in a column store reads only the columns that the query names, reads them compressed, and skips chunks by their zone maps. It hands the values to a vectorized executor, which loops over a batch of one column, as in the lesson on query execution. Some engines filter the compressed data directly: a condition on `currency` becomes a test on 2-bit codes. This is late materialization: the engine puts rows back together as late as possible.

The same design makes one row expensive:

1. A change of one status means a value inside a compressed chunk. Column stores record such changes on the side, for example as a list of deleted positions, and write new chunks later.
2. A read of one full payment reads one chunk of each of the six columns. In a heap, it reads one page.

The usual mistake is to feed a column store as you feed PostgreSQL: one insert for each payment, and an update for each new status. The code for one insert looks like the code for a batch. Many column stores then write many small pieces, each with its own zone map, and spend time to merge them.

So the two layouts live in different places in a payments company:

- The records that the app handles one at a time, such as each payment and each balance, stay in a row store such as PostgreSQL.
- Reports, fraud studies and checks of totals against the bank run on a column store. That can be DuckDB in a program, a warehouse, or Parquet files.

Data moves from one side to the other in batches, through a nightly export or a feed of changes. Sort each batch by the column that you filter on most, so that its zone maps stay narrow.

A column store still adds up all 50 million amounts each time somebody asks for the monthly total. The lesson on materialized views keeps the answer.

Next action: name one report of your own work that reads two columns of millions of rows."""

def fig4(wide):
    return flow("Flow: the payment API writes one row at a time into PostgreSQL, a row store. A nightly batch moves "
                "thousands of rows sorted by time into a column store, where reports read them.",
                [("Payment API", ("1 row at a time", "one row at a time"), "sky"),
                 ("PostgreSQL", "row store", "lilac"),
                 ("Nightly batch", ("sorted, 1000s", "thousands of rows, sorted by time"), "acc"),
                 ("Column store", ("reports", "reports read 2 columns"), "lilac")], wide=wide)

FIG4 = figure(
    "Rows go to the column store in large batches",
    "The path of a payment from the app to a report, from left to right.",
    fig4(True), fig4(False),
    "A plan for a payments company, not a measured result. The batch keeps the zone maps of the column store narrow.")

L = {
 "id": "store-11",
 "format": 2,
 "title": "Column stores and compression",
 "minutes": 60,
 "goal": "By the end, you can explain why a column store reads few bytes for a report. You can squeeze a column with a dictionary, bit-packing or runs. You can also use zone maps to skip chunks, and say where each layout belongs.",
 "before": [
  {"id": "store-02", "idea": "PostgreSQL stores a table as a heap of 8 kB pages, and each page holds whole rows."},
  {"id": "store-09", "idea": "A vectorized executor passes a batch of values of one column in each call, and loops over it."}
 ],
 "warmup": {
  "q": "A `payments` table in PostgreSQL has six columns and 1,000,000 rows, and it takes 66 MB. `amount_cents` is an 8-byte number. How much of the table does `SELECT sum(amount_cents) FROM payments` read?",
  "options": ["About 8 MB: one 8-byte number for each row", "All 66 MB: each page holds some amounts",
              "About 33 MB: half of the table", "Almost nothing: PostgreSQL keeps a total"],
  "answer": 1,
  "why": "PostgreSQL stores whole rows together, so each 8 kB page holds some amounts. On the test Mac, the scan touched all 8,404 pages. Only a column layout keeps the 8 MB of amounts together."
 },
 "sections": [
  {"h": "A sum of one column reads all six", "body": S0, "figure": FIG0,
   "refs": [{"title": "Parquet: file format (row groups and column chunks)", "url": "https://parquet.apache.org/docs/file-format/", "kind": "docs"}],
   "try": {"title": "Count the pages of a one-column sum", "minutes": 4,
    "steps": [f"From the `labs` folder, start PostgreSQL 18: `{PG_UP} up -d --wait`.",
              f"Open psql: `{PG_UP} exec db psql -U sfz`.",
              "Run the box. It makes `payments` for each box of this lesson, and reads the sizes.",
              "Write how many pages you expect the sum to touch. Then read `Buffers` in the plan."],
    "code": TRY0,
    "expect": "Shortened:\n\n```text\n heap  | relpages\n-------+----------\n 66 MB |     8404\n\n row_bytes | amount_bytes\n-----------+--------------\n        64 |            8\n\n Aggregate (actual rows=1.00 loops=1)\n   Buffers: shared hit=8404\n   ->  Seq Scan on payments (actual rows=1000000.00 loops=1)\n         Buffers: shared hit=8404\n```\n\nThe scan touched each page of the table to add up one column. The page count is the same on each computer."}},
  {"h": "Alike values squeeze small", "body": S1, "figure": FIG1,
   "refs": [{"title": "DuckDB: Lightweight compression in DuckDB (2022)", "url": DUCK_BLOG, "kind": "read"}],
   "try": {"title": "Ask DuckDB how it stored each column", "minutes": 4,
    "steps": ["Read `ColumnStoreDemo.kt`. It loads the same 1,000,000 payments into DuckDB inside the JVM, so it needs no Docker.",
              "Write the encoding that you expect for `currency` and for `amount_cents`, and the file size.",
              "Run it from the `labs` folder with the command of the box. The first run downloads the DuckDB driver."],
    "code": kt(DEMO, "sfz.store.l11.demo.ColumnStoreDemoKt"),
    "expect": "```text\nDuckDB v2.0.0: 1,000,000 payments, database file 5.5 MB after CHECKPOINT\n\ncolumn         encoding     row groups\nid             BitPacking   9\nmerchant_id    BitPacking   9\ncurrency       DICT_FSST    9\nstatus         DICT_FSST    9\namount_cents   BitPacking   9\ncreated_at     BitPacking   9\n\nzone map of created_at, first 3 row groups:\n  row group 0: 122,880 rows, min 2026-10-01 00:00:02, max 2026-10-03 20:16:00\n  row group 1: 122,880 rows, min 2026-10-03 20:16:02, max 2026-10-06 16:32:00\n  row group 2: 122,880 rows, min 2026-10-06 16:32:02, max 2026-10-09 12:48:00\n\nSELECT count(*), sum(amount_cents) FROM ... WHERE created_at >= TIMESTAMP '2026-10-15' AND created_at < TIMESTAMP '2026-10-16'\n  in insertion order: Row Groups Scanned: 2 / 9, 43,200 rows matched\n  shuffled:           Row Groups Scanned: 9 / 9, 43,200 rows matched\n```\n\nTwo runs on the test Mac gave the same output. The zone maps at the end are the subject of the next part."}},
  {"h": "Zone maps let a scan skip chunks", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: BRIN indexes", "url": PG + "brin.html", "kind": "docs"},
            {"title": "DuckDB 2.0: Indexing (zonemaps)", "url": "https://duckdb.org/docs/2.0/guides/performance/indexing.html", "kind": "docs"}],
   "try": {"title": "Zone maps in PostgreSQL: BRIN", "minutes": 5,
    "steps": ["Run the first part of the box: a BRIN index, its size, and the one-day query.",
              "Compare the size with the B+tree, which the box makes and drops again.",
              "Write the `Heap Blocks` value that you expect on the shuffled copy. Then run the rest.",
              f"At the end of this lesson, stop and delete the database: `{PG_UP} down -v`."],
    "code": TRY2,
    "expect": "Shortened:\n\n```text\n brin_size\n-----------\n 24 kB\n\n Aggregate (actual rows=1.00 loops=1)\n   Buffers: shared hit=517\n   ->  Bitmap Heap Scan on payments (actual rows=43200.00 loops=1)\n         Rows Removed by Index Recheck: 17728\n         Heap Blocks: lossy=512\n\n btree_size\n------------\n 21 MB\n```\n\nOn the shuffled copy:\n\n```text\n   ->  Bitmap Heap Scan on shuffled (actual rows=43200.00 loops=1)\n         Rows Removed by Index Recheck: 956800\n         Heap Blocks: lossy=8384\n```\n\n`lossy` means that BRIN points at whole pages, not at rows. `enable_seqscan = off` forces the index on the shuffled copy so that you see it. Alone, the planner reads that table from start to end."}},
  {"h": "Snowflake and Redshift skip files", "body": S3,
   "no_figure": "The facts come from the docs of two services, with no run. The mechanism is the zone map of the figure above, at the size of a file.",
   "refs": [{"title": "Snowflake: micro-partitions and data clustering", "url": SNOW, "kind": "docs"},
            {"title": "Amazon Redshift: sort keys (1 MB blocks, min and max per block)", "url": RS, "kind": "docs"}],
   "try": {"title": "Predict what a warehouse skips", "minutes": 4,
    "steps": ["Take a Snowflake table with two years of payments in 2,000 micro-partitions, loaded in time order: about 9 hours each.",
              "Guess the micro-partitions read for (a) one day of `created_at`, (b) one shop that sells each day, (c) `currency = 'SEK'`, 5% of rows.",
              "Guess (d): query (b) after a clustering key `(merchant_id, created_at)`, for 10,000 shops. Then read the answer."],
    "expect": "(a) 3 or 4: one day overlaps 3 or 4 ranges of about 9 hours. (b) Almost all 2,000: the shop sells each day, so its id is inside the `merchant_id` range of almost each micro-partition. (c) Almost all 2,000: SEK is in each micro-partition. A column store still reads only one or two columns of each. (d) A few: sorted by shop first, each micro-partition holds about 5 of the 10,000 shops, so the ranges rule out the rest. Updates of old rows write new micro-partitions, and the clustering depth of (d) grows again."}},
  {"h": "Where each layout belongs", "body": S4, "figure": FIG4}
 ],
 "analogy": "Picture a shoebox of paper receipts, one for each card payment, with each detail on it: that is a row store. To add up the amounts, you read each receipt. Now cut each receipt into strips, one for each detail, and file the strips in six binders in the same order. To add up the amounts, you open one binder: that is a column store. Write the first and last date on the spine of each date binder, and you skip the binders of other days: a zone map. The picture breaks at compression: a strip with a code is as thick as a strip with a word, and bits get smaller.",
 "in_your_world": "You meet column stores when a report on PostgreSQL scans a large table for two columns and takes minutes. The same data as Parquet files or in DuckDB answers in seconds, because the scan reads two compressed columns and skips chunks. A BRIN index is a cheap win on a large log table that only grows at its end and gets queries by time. If you load a warehouse, load batches sorted by time or by the key that you filter on.",
 "mistake": "The usual mistake is to write to a column store one row at a time. Each payment is one insert, and each new status is an update. Many column stores then write many small pieces, and spend time to merge them. Collect rows and load thousands at a time. Record a change of status as a new row, and sort each batch by the column that you filter on most.",
 "compare": {
  "title": "Three payments on disk, by row and by column",
  "a": {"label": "Row layout (NSM)", "lang": "text", "title": "one heap page",
        "src": "[hdr] p1 m42 EUR settled 1250 10:00:02\n[hdr] p2 m7  EUR settled  300 10:00:04\n[hdr] p3 m42 GBP failed  8900 10:00:06\n\nsum(amount): read each row, use 8 bytes of each"},
  "b": {"label": "Column layout (DSM)", "lang": "text", "title": "one chunk for each column",
        "src": "id:       p1 p2 p3              (bit-packed)\nmerchant: m42 m7 m42            (bit-packed)\ncurrency: 0 0 1    dict: EUR GBP (2-bit codes)\nstatus:   1 1 0    dict: failed settled\namount:   1250 300 8900         (frame of reference: 300)\ncreated:  10:00:02 + 0, 2, 4    (frame of reference)\n\nsum(amount): read one chunk"},
  "note": "The two hold the same rows. What changes is which bytes sit next to each other. The row layout makes one row cheap to write and to read. The column layout makes one column cheap to scan, and similar values side by side squeeze well."
 },
 "worked": {
  "title": "Encode a chunk and use its zone map",
  "steps": [
   {"say": "Take one chunk of 8 amounts in cents.", "lang": "text", "code": "1250  300  8900  300  4100  2200  300  7600"},
   {"say": "Plain, each value takes 8 bytes: 64 bytes. With a frame of reference, subtract the smallest value, 300. The largest rest is 8,600, and 8,600 fits in 14 bits.", "lang": "text",
    "code": "base = 300\nrest = 950  0  8600  0  3800  1900  0  7300\nbits = 14   (2^13 = 8,192 < 8,600 < 16,384 = 2^14)"},
   {"say": "In the lab format, bit-packing costs a header of 16 bytes, plus 8 bytes for each word. 8 values of 14 bits fill 2 words.", "lang": "text",
    "code": "bit-packed: 16 + 2 x 8 = 32 bytes\nplain:      8 x 8     = 64 bytes\nrun-length: 8 runs x 12 = 96 bytes   (no value repeats next to itself)"},
   {"say": "`ColumnChunk.of` keeps the smallest, bit-packed, and the zone map min 300, max 8,900. Now a query asks for amounts from 10,000 to 20,000.", "lang": "text",
    "code": "zone map [300, 8900], query [10000, 20000]\n8900 < 10000  -> skip the chunk, decode nothing"}
  ]
 },
 "lab": {
  "title": "Build a compressed column chunk with zone maps",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l11/Encodings.kt", f"{lab}/main/kotlin/sfz/store/l11/Column.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l11.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 11 tests failed.",
   "Read `Encoded`, `Plain` and `bitsFor()` in `Encodings.kt`. Write `RunLength.encode()` and `decode()`: the run-length tests pass.",
   "Write `BitPacked.encode()` and `decode()` with the frame of reference. The round-trip test checks each width from 1 to 64 bits.",
   "Write `Dictionary.encode()`, then `ColumnChunk.of()` in `Column.kt`: it keeps the smallest encoding and the min and max.",
   "Write `Column.countBetween()`: skip, count or decode each chunk, as its zone map allows. Run the tests until all 11 pass."
  ],
  "hints": [
   "In `BitPacked.encode`, compute positions as Long: `val pos = i.toLong() * bits`. A value spills into the next word only when `offset + bits > 64`.",
   "For the mask in `decode`, `(1L shl bits) - 1` fails at 64 bits, because a shift by 64 is a shift by 0 on the JVM. Use `-1L` for 64 bits.",
   "In `countBetween`, test the skip case first, then the full-chunk case. Count `chunksDecoded` only when you call `decode()`."
  ],
  "done_when": "All 11 tests in `ColumnChunkTest` pass."
 },
 "drill": {
  "title": "Write the zone map scan from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `countBetween(lo, hi)` for a column of chunks, where each chunk has `min`, `max`, `count` and `encoded.decode()`. Skip a chunk that cannot match, count a chunk that matches in full, and decode only the rest. Then say what it decodes on shuffled data.",
  "answer": {"lang": "kotlin", "src": block(COLUMN, "fun countBetween(") + "\n// shuffled data: each chunk spans almost the full range, so the scan decodes almost each chunk.\n"}
 },
 "recap": [
  "A row store keeps whole rows, so a sum of one column touched all 8,404 pages, while the column array is 8 MB.",
  "Dictionary, bit-packing and runs squeeze alike values, and DuckDB stored the 66 MB table in 5.5 MB.",
  "A zone map skips each chunk whose min and max miss the condition: 2 of 9 row groups in time order, 9 of 9 shuffled.",
  "Snowflake and Redshift skip files and blocks by their ranges, and the load order decides what they skip.",
  "Keep single rows in a row store, and load a column store in large sorted batches."
 ],
 "quiz": [
  {"q": "A column of 10,000,000 statuses with 3 values is sorted by status. Which encoding stores it smallest?",
   "options": ["Run-length: a few runs of one value each", "Bit-packed codes: 2 bits for each row",
               "A dictionary with plain codes", "zstd over the full column"],
   "answer": 0,
   "why": "Sorted, the column has 3 runs, and each run is one value and one count. Bit-packed codes still cost 2 bits for each row, about 2.5 MB. In the lab, 100,000 sorted statuses took 60 bytes."},
  {"q": "A log table of 2 billion account changes grows only at its end, and most queries ask for one hour. A B+tree on `changed_at` takes 40 GB. What do you try?",
   "options": ["A hash index on `changed_at`", "A BRIN index on `changed_at`",
               "A second B+tree with more columns", "No index: a scan is faster"],
   "answer": 1,
   "why": "Rows arrive in time order, so each range of 128 pages covers a narrow span of time, and BRIN skips the rest. On the box data, BRIN took 24 kB and the B+tree 21 MB."},
  {"q": "A team streams each payment into a warehouse as one INSERT, and queries get slower each week. What is the usual cause?",
   "options": ["The warehouse needs a B+tree on each column", "Each small insert makes a small piece that must be merged",
               "Column stores cannot store timestamps", "The dictionary of each column grows without a limit"],
   "answer": 1,
   "why": "A column store writes each small load as its own piece with its own zone map, and then spends time to merge the pieces. Collect rows and load thousands at a time, sorted by the column that you filter on."},
  {"q": "A Snowflake table is loaded in time order. A query filters on one shop that sells each day. Why does pruning skip almost nothing?",
   "options": ["Snowflake does not keep ranges for numbers", "The shop id is inside the range of almost each micro-partition",
               "Pruning works only on the first column", "A micro-partition holds only one day"],
   "answer": 1,
   "why": "Each micro-partition holds payments of many shops, so its `merchant_id` range covers almost all ids. A range rules a micro-partition out only when the value is outside it. A clustering key on the shop fixes it."},
  {"q": "A DuckDB report filters `currency = 'SEK'` and sums amounts. The engine compares 2-bit codes and fetches amounts only at the positions that pass. Which idea from the lesson on query execution makes this fast?",
   "options": ["The iterator model with one row for each call", "A hash join on the currency",
               "A batch of one column in one loop, with no calls inside", "JIT compilation of each query"],
   "answer": 2,
   "why": "A vectorized executor loops over an array of one column. The codes are such an array, and the positions that pass form a selection vector, as `BatchFilter` in that lesson builds.",
   "from": "store-09"}
 ],
 "terms": [
  {"term": "Row layout (NSM)", "plain": "Each page holds whole rows: cheap to write and read one row."},
  {"term": "Column layout (DSM)", "plain": "Each column is its own array in row order: cheap to scan one column."},
  {"term": "Row group and column chunk", "plain": "A slice of rows, and the values of one column in that slice."},
  {"term": "Dictionary encoding", "plain": "Each distinct value is stored one time, and each row keeps a small code."},
  {"term": "Bit-packing (frame of reference)", "plain": "Each number takes the fewest bits for the largest one, after the smallest is subtracted."},
  {"term": "Run-length encoding", "plain": "A value that repeats is stored one time, with its count."},
  {"term": "Zone map", "plain": "The min and the max of a chunk, so a scan skips a chunk that cannot match."},
  {"term": "BRIN index", "plain": "The zone maps of PostgreSQL: a min and a max for each range of pages."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the monthly report is slow on PostgreSQL and fast on DuckDB with the same data. Explain it in three or four sentences.",
  "answer": "PostgreSQL keeps whole rows in each page, so the sum of one column read all 8,404 pages, 66 MB. DuckDB keeps each column in its own chunks and squeezes them: the same table took 5.5 MB, and the sum reads only the amount chunks. It also keeps the min and max of each chunk, so a query for one day skipped 7 of 9 row groups. PostgreSQL stays better for single payments, so we send rows to DuckDB in batches."
 },
 "deeper": {
  "minutes": 10,
  "body": "The DuckDB blog of 2022 also names Frame of Reference, FSST for strings, and Chimp and Patas for numbers with fractions.\n\nSnowflake can change some tables with no new file: the docs say that a delete of all rows of a table changes only the metadata.\n\nBit-packed codes are arrays of small numbers. A filter can compare them with SIMD instructions and make a selection vector, the structure of `BatchFilter` in the lesson on query execution."
 },
 "sources": [
  {"title": "DuckDB: Lightweight compression in DuckDB", "url": DUCK_BLOG},
  {"title": "PostgreSQL 18: BRIN indexes", "url": PG + "brin.html"},
  {"title": "Snowflake: micro-partitions and data clustering", "url": SNOW},
  {"title": "Amazon Redshift: sort keys", "url": RS},
  {"title": "Parquet: file format", "url": "https://parquet.apache.org/docs/file-format/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/store11_stage.py)
from store11_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-11.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
