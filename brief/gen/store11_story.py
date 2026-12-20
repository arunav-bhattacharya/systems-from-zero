#!/usr/bin/env python3
"""The story video of store-11, "Column stores and compression": writes content/story/store-11.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/store11_stage.py): the same back office, the same
Omar, the same shoebox, binders and cloud warehouse, and it plays alone.

The plan:
- The place: the back office of your payments company at the end of the month. 1,000,000 card payments are paper receipts in one shoebox (the table payments in PostgreSQL, a row store).
- The people: Omar, who makes the monthly report.
- The stake: one sum of one column touches all 8,404 pages, 66 MB, because each receipt carries six details and the amount is 8 of its 64 bytes.
- Steps 1 to 5 (part 1): the shoebox and the sum; Buffers: shared hit=8404; whole rows suit the app (one page for one payment); receipts cut into strips in six binders (the column layout, 8 MB for the amounts); one row now costs six places, so stores load in batches and cut row groups (DuckDB: 9 of 122,880 rows, Parquet the same).
- Steps 6 to 9 (part 2): alike values; why not gzip (the DuckDB blog); dictionary codes in the lab test; bit-packing (17 bits, 2,144 bytes against 8,000; 12 bits after a frame of reference) and the place where the binders break; runs (5 runs, 60 bytes) and the run with no repeats that grows; ColumnChunk.of keeps the smallest; DuckDB chose BitPacking and DICT_FSST, 5.5 MB.
- Steps 10 to 12 (part 3): dates on the spines (a zone map) and the three cases of countBetween; in time order 2 of 9 row groups, shuffled 9 of 9; BRIN in PostgreSQL: 24 kB against 21 MB, lossy=512, and lossy=8384 on the shuffled copy.
- Steps 13 to 15 (part 4): Snowflake micro-partitions and pruning (1/8760, from the docs, no run); a guess on paper for 2,000 micro-partitions (the try box) and the clustering key; Redshift 1 MB blocks and sort keys (up to 98%); writes make new files, so warehouses load in bulk.
- Steps 16 to 20 (part 5): what a column scan does (vectorized, codes, late materialization) and what one row costs; the usual mistake, one insert for each payment; a sequence diagram of the path from the app to the report; how to do it on your computer; the return.
- The first fix that fails: dates on the spines skip binders in time order, but on a shuffled copy they skip nothing (9 of 9).
- The turn: cut each receipt into strips (one array for each column), squeeze each binder with a cheap encoding, and load in sorted batches, so that the spines stay narrow.
- The real thing: the psql boxes (Buffers, the BRIN plans), ColumnChunkTest, ColumnChunk.of and Column.countBetween of the lab, and the output of ColumnStoreDemo, in code panels.
- The cost or the limit: one row reads six places and one change writes a new chunk; RLE on data with no runs grows; a zone map skips only what the load order kept together; Snowflake and Redshift are from the docs only.
- The return: the next month end, the app still writes single payments into PostgreSQL, a nightly sorted batch goes to the column store, and Omar's sum opens one binder. In your code, look for a report that reads two columns of millions of rows, and for a log table that only grows at its end.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store11_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/internals/src"
LESSON = json.loads((ROOT / "content/lessons/store-11.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "enc": (LAB / "solution/kotlin/sfz/store/l11/Encodings.kt").read_text(),
    "col": (LAB / "solution/kotlin/sfz/store/l11/Column.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l11/ColumnChunkTest.kt").read_text(),
    "demo": (LAB / "demo/kotlin/sfz/store/l11/demo/ColumnStoreDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "task": "cd labs",
}


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BS, SW = "bs", "sw"
BASE = ["shelf", "box", "wh", "omar"]
COLS = ["id", "shop", "cur", "stat", "amt", "time"]
TIMES = ["time"] * 6
START = {"shelf": {"open": None, "skip": [], "labels": COLS}}
HIDE_W = {SW: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: one receipt from near, on the floor in front of the shoebox
things["rcpt"] = {"kind": "Receipt", "at": [0, -10], "phone": None, "name": "One receipt"}

SEQ_PATH = seq(["App", "PostgreSQL", "Nightly batch", "Column store"], [
    {"from": "App", "to": "PostgreSQL", "label": "INSERT one payment"},
    {"from": "App", "to": "PostgreSQL", "label": "UPDATE one status"},
    {"from": "Nightly batch", "to": "PostgreSQL", "label": "SELECT one day"},
    {"from": "PostgreSQL", "to": "Nightly batch", "label": "thousands of rows", "kind": "reply"},
    {"from": "Nightly batch", "to": "Nightly batch", "label": "sort by created_at"},
    {"from": "Nightly batch", "to": "Column store", "label": "load one batch"},
], label="Rows stay in PostgreSQL one at a time; a nightly batch, sorted by time, goes to the column store")

STORY = {
    "slug": "store-11", "lesson": "store-11", "section": 0,
    "title": "Receipts cut into strips: column stores and compression",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a sum of one column reads all six
        {"part": 0, "title": "Omar must add up a million receipts",
         "chips": ["`SELECT sum(amount_cents)`", "1,000,000 payments, six details", "The sum reads every receipt"],
         "show": BASE, "set": START, "links": HIDE_W,
         "beats": [
             {"say": "It is the end of the month at your payments company. Omar must add up the amounts of 1,000,000 card payments.",
              "voice": "It is the end of the month at your payments company. Omar must add up the amounts of one million card payments.",
              "mark": ["omar"], "notes": [["top", "month end: one sum", "sand"]]},
             {"say": "Each payment is a paper receipt in one shoebox. Each receipt has six details: id, shop, currency, status, amount and time.",
              "mark": ["box"], "notes": [["left", "a receipt: six details", "sand"]]},
             {"say": "In the code, the shoebox is the table `payments` in PostgreSQL, and each receipt is one row.",
              "voice": "In the code, the shoebox is the table payments in Postgres, and each receipt is one row.",
              "mark": ["box"]},
             {"say": "To add up the amounts, Omar reads each receipt. Make a guess: how much of the table does one sum read?",
              "mark": ["omar"]},
         ]},
        {"part": 0, "title": "One sum of one column touched 8,404 pages",
         "chips": ["`Buffers: shared hit=8404`", "66 MB, 64 bytes a row", "One column, and the scan pays for six"],
         "show": BASE + ["rcpt"], "set": START, "links": HIDE_W,
         "code": {"title": "psql, on the test Mac", "lines": cut("box1",
             " heap  | relpages",
             " 66 MB |     8404",
             " row_bytes | amount_bytes",
             "        64 |            8",
             "SELECT sum(amount_cents) FROM payments;",
             "   Buffers: shared hit=8404",
             "   ->  Seq Scan on payments ...")},
         "beats": [
             {"say": "The answer: all of it. PostgreSQL 18 stored the table in 8,404 pages of 8 kB, 66 MB.",
              "voice": "The answer: all of it. Postgres eighteen stored the table in eight thousand four hundred four pages of eight kilobytes, sixty-six megabytes.",
              "mark": ["box"], "line": [0, 1], "notes": [["top", "8,404 pages, 66 MB", "plain"]]},
             {"say": "Look at one receipt from near. One row took 64 bytes, and its amount took only 8 of them.",
              "voice": "Look at one receipt from near. One row took sixty-four bytes, and its amount took only eight of them.",
              "mark": ["rcpt"], "line": [2, 3], "notes": [["top", "amount: 8 of 64 bytes", "sand"]]},
             {"say": "The sum ran a sequential scan, and it touched each page: shared hit, 8,404.",
              "voice": "The sum ran a sequential scan, and it touched each page: shared hit, eight thousand four hundred four.",
              "mark": ["box"], "line": [4, 5, 6]},
             {"say": "The query uses one column, and the scan pays for six.",
              "mark": ["box"], "line": [5], "notes": [["top", "it pays for six columns", "danger"]]},
         ]},
        {"part": 0, "title": "Whole rows in each page suit the app",
         "chips": ["The row layout (NSM)", "One payment: one page", "A report reads each page"],
         "show": BASE + ["rcpt"], "set": START, "links": HIDE_W,
         "code": {"title": "psql", "lines": cut("box1",
             "CREATE TABLE payments (id bigint,",
             " merchant_id int, currency text,",
             " status text,",
             " amount_cents bigint, created_at timestamp);")},
         "beats": [
             {"say": "Why does PostgreSQL keep whole receipts together? Its heap fills each page with whole rows: the row layout.",
              "voice": "Why does Postgres keep whole receipts together? Its heap fills each page with whole rows: the row layout.",
              "mark": ["box"], "line": [0, 1, 2, 3], "notes": [["left", "the row layout", "sand"]]},
             {"say": "That layout is correct for the work of an app. A new payment writes one row into one page.",
              "mark": ["rcpt"], "notes": [["top", "a new payment: one page", "mint"]]},
             {"say": "A read of payment 42 by its id reads one page, and it gets each column.",
              "voice": "A read of payment forty-two by its id reads one page, and it gets each column.",
              "mark": ["rcpt"]},
             {"say": "A report is the other case: two columns of 50 million rows. For that work, Omar turns the table on its side.",
              "voice": "A report is the other case: two columns of fifty million rows. For that work, Omar turns the table on its side.",
              "mark": ["omar"], "notes": [["top", "a report: two columns", "plain"]]},
         ]},
        {"part": 0, "title": "Six binders of strips: the amounts take 8 MB",
         "chips": ["The column layout (DSM)", "Row 7: the seventh value of each array", "A full row needs six arrays"],
         "show": BASE, "set": START, "links": HIDE_W,
         "beats": [
             {"say": "Omar cuts each receipt into strips, one strip for each detail. He files the strips in six binders, in the same order.",
              "mark": ["shelf"], "move": [[BS, "write", 0], [BS, "write", 450], [BS, "write", 900]],
              "notes": [["top", "one binder for each detail", "sand"]]},
             {"say": "In the code, that is the column layout. Each binder is one column, stored as its own array.",
              "mark": ["shelf"], "notes": [["top", "the column layout", "sand"]]},
             {"say": "Row seven is the seventh value of each array. So the database can put a row back together from its position.",
              "mark": ["shelf"]},
             {"say": "The amount array is 1,000,000 times 8 bytes: 8 MB in place of 66, before any compression.",
              "voice": "The amount array is one million times eight bytes: eight megabytes in place of sixty-six, before any compression.",
              "mark": ["shelf"], "set": {"shelf": {"open": 4}}, "notes": [["top", "the amount binder: 8 MB", "mint"]]},
             {"say": "To add up the amounts, Omar now opens one binder.",
              "mark": ["omar"], "set": {"shelf": {"open": 4}}},
         ]},
        {"part": 0, "title": "One row now costs six places, so stores batch",
         "chips": ["Row groups and column chunks", "DuckDB: 9 row groups of 122,880", "A new payment writes six arrays"],
         "show": BASE, "set": START, "links": HIDE_W,
         "code": {"title": "Output of ColumnStoreDemo", "lines": cut("box2",
             "column         encoding     row groups",
             "id             BitPacking   9",
             "merchant_id    BitPacking   9",
             "currency       DICT_FSST    9",
             "status         DICT_FSST    9",
             "amount_cents   BitPacking   9",
             "created_at     BitPacking   9")},
         "beats": [
             {"say": "The price is the single row. A new payment writes to six binders, and a full payment reads from six places.",
              "mark": ["shelf"], "move": [[BS, "write", 0]], "notes": [["top", "one row: six places", "danger"]]},
             {"say": "So column stores load data in large batches, and they cut a table into row groups. Each column of a row group is a chunk.",
              "mark": ["shelf"], "move": [[BS, "write", 0], [BS, "write", 300], [BS, "write", 600]],
              "notes": [["top", "row groups, then chunks", "plain"]]},
             {"say": "On the test Mac, DuckDB made 9 row groups. Each held 122,880 rows.",
              "voice": "On the test Mac, Duck D B made nine row groups. Each held one hundred twenty-two thousand eight hundred eighty rows.",
              "mark": ["shelf"], "line": [0, 1, 2, 3, 4, 5, 6], "notes": [["top", "9 row groups", "mint"]]},
             {"say": "Parquet files use the same plan: row groups, with one column chunk for each column.",
              "mark": ["shelf"]},
             {"say": "Now look at the values inside one binder. They look much alike.",
              "mark": ["shelf"], "set": {"shelf": {"open": 2}}},
         ]},
        # ================= part 2: alike values squeeze small
        {"part": 1, "title": "Four currencies become the codes zero to three",
         "chips": ["Dictionary encoding", "Codes in the sorted order", "A general zip is slow to undo"],
         "show": BASE, "set": dict(START, shelf={"open": 2, "skip": [], "labels": COLS}), "links": HIDE_W,
         "code": {"title": "ColumnChunkTest.kt", "lines": cut("test",
             "val d = Dictionary.encode(",
             "  listOf(\"USD\", \"EUR\", \"USD\", \"GBP\"))",
             "assertThat(d.values)",
             "  .containsExactly(\"EUR\", \"GBP\", \"USD\")",
             "assertThat(d.codes)",
             "  .containsExactly(2, 0, 2, 1)")},
         "beats": [
             {"say": "The currency binder holds only four different strings. The status binder holds three.",
              "mark": ["shelf"], "notes": [["top", "4 currencies, 3 statuses", "plain"]]},
             {"say": "Why not zip each binder? The DuckDB team gave three reasons: a general compressor is slow to undo, and it needs large blocks.",
              "voice": "Why not zip each binder? The Duck D B team gave three reasons: a general compressor is slow to undo, and it needs large blocks.",
              "mark": ["shelf"], "notes": [["top", "zip: slow to undo", "danger"]]},
             {"say": "It also hides the patterns of the data from the engine. So column stores use lightweight encodings, one for each pattern.",
              "mark": ["shelf"]},
             {"say": "The first is dictionary encoding. It stores each distinct value one time, in a sorted list, and replaces each value with its position.",
              "mark": ["shelf"], "line": [0, 1], "notes": [["top", "dictionary: a code each", "sand"]]},
             {"say": "In the lab test, the three currencies get the codes 0, 1 and 2, in sorted order.",
              "voice": "In the lab test, the three currencies get the codes zero, one and two, in sorted order.",
              "mark": ["shelf"], "line": [2, 3, 4, 5]},
         ]},
        {"part": 1, "title": "Bit-packing stores each amount in 17 bits",
         "chips": ["Bit-packing, frame of reference", "1,000 amounts: 2,144 bytes, not 8,000", "Paper strips do not shrink"],
         "show": BASE, "set": dict(START, shelf={"open": 2, "skip": [], "labels": COLS}), "links": HIDE_W,
         "code": {"title": "ColumnChunkTest.kt", "lines": cut("test",
             "val amounts = LongArray(1_000)",
             "  { (it * 7_919L) % 100_000 }",
             "assertThat(packed.bits).isEqualTo(17)",
             "...sizeBytes).isEqualTo(16 + 266 * 8)",
             "assertThat(Plain(amounts).sizeBytes)",
             "  .isEqualTo(8_000)",
             "assertThat(packed.base).isEqualTo(hour)",
             "...isEqualTo(12)")},
         "beats": [
             {"say": "Bit-packing stores each number in the fewest bits that hold the largest one. Codes 0 to 3 need 2 bits.",
              "voice": "Bit-packing stores each number in the fewest bits that hold the largest one. Codes zero to three need two bits.",
              "mark": ["shelf"], "notes": [["top", "bit-packing: fewest bits", "sand"]]},
             {"say": "So 1,000,000 currencies take 250 kB.",
              "voice": "So one million currencies take two hundred fifty kilobytes.",
              "mark": ["shelf"], "notes": [["top", "currencies: 250 kB", "mint"]]},
             {"say": "Take 1,000 amounts below 100,000 cents. They need 17 bits each: 2,144 bytes, not 8,000.",
              "voice": "Take one thousand amounts below one hundred thousand cents. They need seventeen bits each: two thousand one hundred forty-four bytes, not eight thousand.",
              "mark": ["shelf"], "set": {"shelf": {"open": 4}}, "line": [0, 1, 2, 3, 4, 5]},
             {"say": "A frame of reference first subtracts the smallest value of the chunk. Then the times of one hour need only 12 bits.",
              "voice": "A frame of reference first subtracts the smallest value of the chunk. Then the times of one hour need only twelve bits.",
              "mark": ["shelf"], "set": {"shelf": {"open": 5}}, "line": [6, 7]},
             {"say": "Here the picture of the binders breaks. A paper strip with a 0 on it is as thick as a strip with EUR.",
              "voice": "Here the picture of the binders breaks. A paper strip with a zero on it is as thick as a strip with E U R.",
              "mark": ["shelf"], "set": {"shelf": {"open": 2}}, "notes": [["right", "bits shrink, paper does not", "danger"]]},
         ]},
        {"part": 1, "title": "Runs shrink sorted data and grow random data",
         "chips": ["Run-length encoding (RLE)", "100,000 statuses: 60 bytes", "RLE with no runs grows"],
         "show": BASE, "set": dict(START, shelf={"open": 3, "skip": [], "labels": COLS}), "links": HIDE_W,
         "code": {"title": "Column.kt", "lines": cut("col",
             "fun of(values: LongArray): ColumnChunk {",
             "  val candidates = listOf(",
             "    RunLength.encode(values),",
             "    BitPacked.encode(values),",
             "    Plain(values.copyOf()))",
             "  val smallest = candidates",
             "    .minBy { it.sizeBytes }",
             "  return ColumnChunk(smallest, ...")},
         "beats": [
             {"say": "Run-length encoding stores a value one time, with the number of times that it repeats.",
              "mark": ["shelf"], "notes": [["top", "runs: value and count", "sand"]]},
             {"say": "In the lab, a sorted column of 100,000 statuses made 5 runs. That is 60 bytes in place of 800,000.",
              "voice": "In the lab, a sorted column of one hundred thousand statuses made five runs. That is sixty bytes in place of eight hundred thousand.",
              "mark": ["shelf"], "notes": [["top", "5 runs: 60 bytes", "mint"]]},
             {"say": "But no encoding wins each time. With no runs, each run costs 12 bytes in the lab, against 8 for a plain value.",
              "voice": "But no encoding wins each time. With no runs, each run costs twelve bytes in the lab, against eight for a plain value.",
              "mark": ["shelf"], "set": {"shelf": {"open": 4}}, "notes": [["top", "no runs: it grows", "danger"]]},
             {"say": "So an engine chooses for each chunk. In the lab, `ColumnChunk.of` encodes a chunk three ways.",
              "voice": "So an engine chooses for each chunk. In the lab, column chunk dot of encodes a chunk three ways.",
              "mark": ["shelf"], "line": [0, 1, 2, 3, 4]},
             {"say": "Then it keeps the smallest, with the min and the max of the values.",
              "mark": ["shelf"], "line": [5, 6, 7]},
         ]},
        {"part": 1, "title": "DuckDB stored a million payments in 5.5 MB",
         "chips": ["`pragma_storage_info`", "BitPacking and DICT_FSST", "One day still decodes each chunk"],
         "show": BASE, "set": START, "links": HIDE_W,
         "code": {"title": "Output of ColumnStoreDemo", "lines": cut("box2",
             "...database file 5.5 MB after CHECKPOINT",
             "column         encoding     row groups",
             "id             BitPacking   9",
             "merchant_id    BitPacking   9",
             "currency       DICT_FSST    9",
             "status         DICT_FSST    9",
             "amount_cents   BitPacking   9",
             "created_at     BitPacking   9")},
         "beats": [
             {"say": "Now the real engine. DuckDB is a column store that runs inside the program, here inside the JVM.",
              "voice": "Now the real engine. Duck D B is a column store that runs inside the program, here inside the J V M.",
              "mark": ["shelf"], "notes": [["top", "DuckDB: inside the JVM", "plain"]]},
             {"say": "It loads the same 1,000,000 payments. Make a guess: which encoding does it choose for the currency column?",
              "voice": "It loads the same one million payments. Make a guess: which encoding does it choose for the currency column?",
              "mark": ["shelf"], "set": {"shelf": {"open": 2}}},
             {"say": "DuckDB tries its methods on each segment and keeps the best. It chose bit-packing for the four number columns.",
              "voice": "Duck D B tries its methods on each segment and keeps the best. It chose bit-packing for the four number columns.",
              "mark": ["shelf"], "line": [1, 2, 3, 6, 7]},
             {"say": "For the two text columns, it chose `DICT_FSST`. That is a dictionary whose strings FSST squeezes again.",
              "voice": "For the two text columns, it chose dict F S S T. That is a dictionary whose strings F S S T squeezes again.",
              "mark": ["shelf"], "set": {"shelf": {"open": 2}}, "line": [4, 5]},
             {"say": "The database file took 5.5 MB, against the 66 MB heap of PostgreSQL. But a report for one day still decodes each date chunk.",
              "voice": "The database file took five point five megabytes, against the sixty-six megabyte heap of Postgres. But a report for one day still decodes each date chunk.",
              "mark": ["shelf"], "line": [0], "notes": [["top", "5.5 MB against 66 MB", "mint"]]},
         ]},
        # ================= part 3: zone maps let a scan skip chunks
        {"part": 2, "title": "Dates on each spine let Omar skip binders",
         "chips": ["A zone map: min and max", "Skip, count or decode", "Each chunk keeps its range"],
         "show": BASE, "set": dict(START, shelf={"open": None, "skip": [], "labels": TIMES}), "links": HIDE_W,
         "code": {"title": "Column.kt", "lines": cut("col",
             "for (c in chunks) {",
             "  if (c.max < lo || c.min > hi) continue",
             "  if (lo <= c.min && c.max <= hi) {",
             "    n += c.count; continue }",
             "  chunksDecoded++",
             "  for (v in c.encoded.decode())",
             "    if (v in lo..hi) n++",
             "}")},
         "beats": [
             {"say": "Omar files the dates in binders of a few days each. On each spine, he writes the first and the last date.",
              "mark": ["shelf"], "notes": [["top", "first and last date", "sand"]]},
             {"say": "In the code, that pair is a zone map: the smallest and the largest value of one chunk.",
              "mark": ["shelf"], "notes": [["top", "a zone map: min, max", "sand"]]},
             {"say": "Before it decodes a chunk, the scan compares the range of the chunk with the condition.",
              "mark": ["shelf"], "line": [0]},
             {"say": "If the day is outside the range, no row can match, so the scan skips the chunk.",
              "mark": ["shelf"], "line": [1], "set": {"shelf": {"skip": [0, 1, 4, 5]}}},
             {"say": "If the full range is inside the condition, the count adds the rows of the chunk. Else the scan decodes the chunk.",
              "mark": ["shelf"], "line": [2, 3, 4, 5, 6], "set": {"shelf": {"skip": [0, 1, 4, 5]}}},
         ]},
        {"part": 2, "title": "In time order, the query scanned 2 of 9",
         "chips": ["About 2.8 days in each row group", "In order: 2 of 9. Shuffled: 9 of 9", "A random load order skips nothing"],
         "callout": ["warn", "Rule", "A zone map skips only what the load order kept together."],
         "show": BASE, "set": dict(START, shelf={"open": None, "skip": [], "labels": TIMES}), "links": HIDE_W,
         "code": {"title": "Output of ColumnStoreDemo", "lines": cut("box2",
             "zone map of created_at, first 3 row groups:",
             "row group 0: 122,880 rows, min 2026-10-01",
             "row group 1: 122,880 rows, min 2026-10-03",
             "row group 2: 122,880 rows, min 2026-10-06",
             "insertion order: Row Groups Scanned: 2 / 9",
             "...Row Groups Scanned: 9 / 9, 43,200 rows")},
         "beats": [
             {"say": "Payments arrive in time order. So each row group covered about 2.8 days, from its first date to its last.",
              "voice": "Payments arrive in time order. So each row group covered about two point eight days, from its first date to its last.",
              "mark": ["shelf"], "line": [0, 1, 2, 3]},
             {"say": "Make a guess: how many of the 9 row groups does a query for 15 October scan?",
              "voice": "Make a guess: how many of the nine row groups does a query for the fifteenth of October scan?",
              "mark": ["omar"]},
             {"say": "It scanned 2 of 9, and it matched 43,200 rows.",
              "voice": "It scanned two of nine, and it matched forty-three thousand two hundred rows.",
              "mark": ["shelf"], "line": [4], "set": {"shelf": {"skip": [0, 1, 4, 5]}}, "notes": [["top", "2 of 9 row groups", "mint"]]},
             {"say": "Then the demo shuffles the same rows into a second table. The same query scanned 9 of 9.",
              "voice": "Then the demo shuffles the same rows into a second table. The same query scanned nine of nine.",
              "mark": ["shelf"], "line": [5], "move": [[BS, "write", 0], [BS, "write", 500]], "set": {"shelf": {"skip": []}},
              "notes": [["top", "shuffled: 9 of 9", "danger"]]},
             {"say": "In the shuffled copy, each row group holds payments from the full month. The amounts are in random order too, so their ranges skip nothing.",
              "mark": ["shelf"], "set": {"shelf": {"skip": []}}, "notes": [["top", "wide ranges skip nothing", "danger"]]},
         ]},
        {"part": 2, "title": "BRIN in PostgreSQL: 24 kB against 21 MB",
         "chips": ["A block range index (BRIN)", "One day: 512 of 8,404 pages", "Shuffled: all 8,384 pages"],
         "show": BASE, "set": START, "links": HIDE_W,
         "code": {"title": "psql, on the test Mac", "lines": cut("box3",
             " brin_size",
             " 24 kB",
             " btree_size",
             " 21 MB",
             "Heap Blocks: lossy=512",
             "Rows Removed by Index Recheck: 17728",
             "Heap Blocks: lossy=8384",
             "Rows Removed by Index Recheck: 956800")},
         "beats": [
             {"say": "PostgreSQL has zone maps too, as an index: BRIN, a block range index.",
              "voice": "Postgres has zone maps too, as an index: B R I N, a block range index.",
              "mark": ["box"], "notes": [["left", "BRIN: zone maps", "sand"]]},
             {"say": "It keeps the min and the max of a column for each range of 128 pages. On `created_at`, it took 24 kB.",
              "voice": "It keeps the min and the max of a column for each range of one hundred twenty-eight pages. On created at, it took twenty-four kilobytes.",
              "mark": ["box"], "line": [0, 1]},
             {"say": "A B+tree on the same column took 21 MB, about 900 times the size.",
              "voice": "A B plus tree on the same column took twenty-one megabytes, about nine hundred times the size.",
              "mark": ["box"], "line": [2, 3], "notes": [["left", "24 kB against 21 MB", "mint"]]},
             {"say": "The one-day query read 512 of the 8,404 pages. It removed 17,728 rows of the next days.",
              "voice": "The one-day query read five hundred twelve of the eight thousand four hundred four pages. It removed seventeen thousand seven hundred twenty-eight rows of the next days.",
              "mark": ["box"], "line": [4, 5], "notes": [["left", "512 of 8,404 pages", "mint"]]},
             {"say": "On the shuffled copy, it read all 8,384 pages. It removed 956,800 rows to keep 43,200.",
              "voice": "On the shuffled copy, it read all eight thousand three hundred eighty-four pages. It removed nine hundred fifty-six thousand eight hundred rows to keep forty-three thousand two hundred.",
              "mark": ["box"], "line": [6, 7], "notes": [["left", "shuffled: all pages", "danger"]]},
         ]},
        # ================= part 4: Snowflake and Redshift skip files
        {"part": 3, "title": "A warehouse keeps a zone map for each file",
         "chips": ["Snowflake micro-partitions", "One hour of a year: 1/8760", "Facts from the docs, no run"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "Big companies keep their binders in a cloud warehouse. It keeps a zone map for each file that it writes.",
              "mark": ["wh"], "move": [[SW, "back", 0], [SW, "back", 500]], "notes": [["right", "a zone map per file", "sand"]]},
             {"say": "The services need an account, so these facts come from their docs, not from a run.",
              "mark": ["wh"], "notes": [["right", "from the docs", "plain"]]},
             {"say": "Snowflake cuts each table into micro-partitions of 50 to 500 MB before compression.",
              "voice": "Snowflake cuts each table into micro-partitions of fifty to five hundred megabytes before compression.",
              "mark": ["wh"], "notes": [["right", "50 to 500 MB each", "plain"]]},
             {"say": "For each one, it keeps the range of values of each column. A query skips each micro-partition that cannot match: pruning.",
              "mark": ["wh"], "notes": [["top", "pruning: skip whole files", "mint"]]},
             {"say": "In the ideal case, one hour of a year reads 1/8760 of the micro-partitions.",
              "voice": "In the ideal case, one hour of a year reads one part in eight thousand seven hundred sixty.",
              "mark": ["wh"], "notes": [["top", "one hour: 1/8760", "mint"]]},
         ]},
        {"part": 3, "title": "Load order decides what Snowflake can skip",
         "chips": ["2,000 micro-partitions, 9 hours each", "One day: 3 or 4. One shop: almost all", "Updates widen the ranges again"],
         "show": BASE, "set": START,
         "code": {"title": "The answer of the paper box", "lines": cut("box4",
             "(a) 3 or 4: one day overlaps 3 or 4 ranges",
             "(b) Almost all 2,000...",
             "(c) Almost all 2,000: SEK is in each...",
             "(d) A few: sorted by shop first...")},
         "beats": [
             {"say": "Make a guess. Two years of payments sit in 2,000 micro-partitions, loaded in time order, about 9 hours each.",
              "voice": "Make a guess. Two years of payments sit in two thousand micro-partitions, loaded in time order, about nine hours each.",
              "mark": ["wh"], "notes": [["right", "2,000 files, 9 hours each", "plain"]]},
             {"say": "A query for one day reads 3 or 4 of them, because one day overlaps 3 or 4 ranges.",
              "voice": "A query for one day reads three or four of them, because one day overlaps three or four ranges.",
              "mark": ["wh"], "line": [0], "notes": [["top", "one day: 3 or 4", "mint"]]},
             {"say": "A query for one shop that sells each day reads almost all 2,000. Each micro-partition holds payments of many shops.",
              "voice": "A query for one shop that sells each day reads almost all two thousand. Each micro-partition holds payments of many shops.",
              "mark": ["wh"], "line": [1, 2], "notes": [["top", "one shop: almost all", "danger"]]},
             {"say": "Snowflake measures the overlap as the clustering depth, and smaller is better.",
              "mark": ["wh"]},
             {"say": "A clustering key on shop and time sorts the data again in the background. Then the same query reads a few micro-partitions.",
              "mark": ["wh"], "line": [3], "notes": [["top", "a clustering key: a few", "mint"]]},
         ]},
        {"part": 3, "title": "Redshift sort keys skip up to 98% of blocks",
         "chips": ["1 MB blocks with min and max", "One month of five years: up to 98%", "One change writes a new file"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "Amazon Redshift stores columns in 1 MB blocks, with the min and the max of each block.",
              "voice": "Amazon Redshift stores columns in one megabyte blocks, with the min and the max of each block.",
              "mark": ["wh"], "notes": [["right", "1 MB blocks", "plain"]]},
             {"say": "A sort key stores the rows in its order. For five years sorted by date, a query for one month removes up to 98% of the blocks.",
              "voice": "A sort key stores the rows in its order. For five years sorted by date, a query for one month removes up to ninety-eight percent of the blocks.",
              "mark": ["wh"], "notes": [["right", "up to 98% skipped", "mint"]]},
             {"say": "A compound sort key helps conditions on its first columns. An interleaved sort key gives each column equal weight.",
              "mark": ["wh"]},
             {"say": "The docs recommend sort key auto, where Redshift chooses the key.",
              "mark": ["wh"], "notes": [["right", "SORTKEY AUTO", "plain"]]},
             {"say": "Writes are the weak point. One changed value in a sorted, compressed file means a new file, so warehouses write new rows in bulk.",
              "mark": ["wh"], "move": [[SW, "back", 0], [SW, "back", 300], [SW, "back", 600]],
              "notes": [["top", "one change: a new file", "danger"]]},
         ]},
        # ================= part 5: where each layout belongs
        {"part": 4, "title": "A column scan reads few columns, compressed, late",
         "chips": ["A vectorized executor", "A test on 2-bit codes", "One full row: six chunks"],
         "show": BASE, "set": START, "links": HIDE_W,
         "code": {"title": "ColumnChunkTest.kt", "lines": cut("test",
             "val byString = column[i]",
             "  .compareTo(column[i + 1])",
             "val byCode = dict.codes[i]",
             "  .compareTo(dict.codes[i + 1])",
             "assertThat(byCode)",
             "  .`as`(\"codes compare like the strings\")",
             "  .isEqualTo(byString)")},
         "beats": [
             {"say": "Now look at a column scan as a whole. It reads only the columns that the query names, and it reads them compressed.",
              "mark": ["shelf"], "set": {"shelf": {"open": 4}}},
             {"say": "It skips chunks by their zone maps. Then a vectorized executor loops over a batch of one column.",
              "mark": ["shelf"], "set": {"shelf": {"open": 4}}, "notes": [["top", "one column, one batch", "plain"]]},
             {"say": "Some engines filter the compressed data directly. A condition on currency becomes a test on two-bit codes, because the codes keep the sorted order.",
              "mark": ["shelf"], "set": {"shelf": {"open": 2}}, "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "The engine puts rows back together as late as possible. That is late materialization.",
              "mark": ["shelf"], "notes": [["top", "late materialization", "sand"]]},
             {"say": "The same design makes one row expensive. A read of one full payment reads one chunk of each of the six columns.",
              "mark": ["shelf"], "notes": [["top", "one payment: six chunks", "danger"]]},
         ]},
        {"part": 4, "title": "One insert for each payment makes many small pieces",
         "chips": ["One insert, one update, each time", "Many small pieces", "Merges eat the time"],
         "show": BASE, "set": START, "links": HIDE_W,
         "beats": [
             {"say": "Now the usual mistake. A team feeds the column store as it feeds PostgreSQL: one insert for each payment.",
              "voice": "Now the usual mistake. A team feeds the column store as it feeds Postgres: one insert for each payment.",
              "mark": ["box"], "move": [[BS, "write", 0], [BS, "write", 250], [BS, "write", 500], [BS, "write", 750], [BS, "write", 1000]],
              "notes": [["top", "one insert at a time", "danger"]]},
             {"say": "And each new status is an update. A change of one status is a value inside a compressed chunk.",
              "mark": ["shelf"]},
             {"say": "The column store records such changes on the side, for example as a list of deleted positions. It writes new chunks later.",
              "mark": ["shelf"], "notes": [["top", "changes kept on the side", "plain"]]},
             {"say": "The code for one insert looks like the code for a batch. But many column stores then write many small pieces, each with its own zone map.",
              "mark": ["shelf"], "notes": [["top", "many small pieces", "danger"]]},
             {"say": "Then they spend time to merge them. The fix: collect rows, load thousands at a time, and record a new status as a new row.",
              "mark": ["shelf"], "move": [[BS, "write", 0]], "notes": [["top", "load thousands at a time", "mint"]]},
         ]},
        {"part": 4, "title": "Rows stay in PostgreSQL, and sorted batches move",
         "chips": ["A nightly export or a feed of changes", "Sort each batch by the filter column", "An unsorted batch skips little"],
         "flat": {"svg": SEQ_PATH},
         "beats": [
             {"say": "Here is the path of a payment, from top to bottom. The app writes each payment into PostgreSQL, one row at a time.",
              "voice": "Here is the path of a payment, from top to bottom. The app writes each payment into Postgres, one row at a time.",
              "n": 1, "hi": ["m0"]},
             {"say": "Each new status is one update of one row. A row store does that work well.",
              "n": 2, "hi": ["m1"]},
             {"say": "Each night, a batch job reads one day of payments: thousands of rows.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "It sorts the batch by the column that you filter on most, here the time. So the zone maps stay narrow.",
              "n": 5, "hi": ["m4"]},
             {"say": "Then it loads the batch into the column store, as new chunks. Reports, fraud studies and checks of totals run there.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["JDK 21, Gradle and Docker", "11 tests fail, then pass", "The first demo run downloads DuckDB"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box2",
             "cd labs",
             "./gradlew :internals:test --tests 'sfz.store.l11.*'",
             "On the test Mac, all 11 tests failed.",
             "internals/src/main/kotlin/sfz/store/l11/Encodings.kt",
             "internals/src/main/kotlin/sfz/store/l11/Column.kt",
             "All 11 tests in ColumnChunkTest pass.",
             "./gradlew :internals:demo",
             "  -Pmain=sfz.store.l11.demo.ColumnStoreDemoKt",
             "...database file 5.5 MB after CHECKPOINT",
             "insertion order: Row Groups Scanned: 2 / 9",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "docker compose -f env/postgres.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 11 tests failed at first.",
              "voice": "On the test Mac, all eleven tests failed at first.",
              "line": [2]},
             {"say": "Write the run-length, bit-packing and dictionary encodings in `Encodings.kt`. Then write `ColumnChunk.of` and `countBetween` in `Column.kt`.",
              "voice": "Write the run-length, bit-packing and dictionary encodings in encodings dot K T. Then write column chunk dot of, and count between, in column dot K T.",
              "line": [3, 4, 5]},
             {"say": "Then run the demo task with `ColumnStoreDemo`. It prints the file size, the encodings and the row groups that it scanned.",
              "voice": "Then run the demo task with the column store demo. It prints the file size, the encodings and the row groups that it scanned.",
              "line": [6, 7, 8, 9]},
             {"say": "For the BRIN boxes, start PostgreSQL with Docker and open psql. At the end, stop the database and delete its data.",
              "voice": "For the block range index boxes, start Postgres with Docker and open P S Q L. At the end, stop the database and delete its data.",
              "line": [10, 11, 12]},
         ]},
        {"part": 4, "title": "At the next month end, one binder answers",
         "chips": ["Rows in PostgreSQL, batches to binders", "Sorted batches, narrow zone maps", "The sum runs again each time"],
         "show": BASE, "set": START, "links": HIDE_W,
         "code": {"title": "psql, on your servers", "lines": cut("box3",
             "CREATE INDEX payments_created_brin",
             "  ON payments USING brin (created_at);")},
         "beats": [
             {"say": "At the end of the next month, the app still writes each payment into the shoebox, into PostgreSQL.",
              "voice": "At the end of the next month, the app still writes each payment into the shoebox, into Postgres.",
              "mark": ["box"], "notes": [["left", "single rows: PostgreSQL", "sand"]]},
             {"say": "Each night, a batch sorted by time goes to the binders. Omar's sum opens one binder, and his report for one day skips most of it.",
              "mark": ["shelf"], "set": {"shelf": {"open": 4}}, "move": [[BS, "write", 0], [BS, "write", 300], [BS, "write", 600]],
              "notes": [["top", "one binder for the sum", "mint"]]},
             {"say": "A column store still adds up all 50 million amounts each time somebody asks. A materialized view can keep that answer.",
              "voice": "A column store still adds up all fifty million amounts each time somebody asks. A materialized view can keep that answer.",
              "mark": ["omar"]},
             {"say": "In your code, look for a report that reads two columns of millions of rows. That report belongs in a column store.",
              "mark": ["shelf"], "notes": [["top", "which report reads two columns?", "sand"]]},
             {"say": "Also look for a large log table that grows only at its end and gets queries by time. A block range index is a cheap win there.",
              "mark": ["box"], "line": [0, 1], "notes": [["left", "a log table: try BRIN", "mint"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "strings", "setting", "encoding", "encodings", "bit-packing",
          "packing", "pruning", "clustering", "something", "during"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b[\w-]+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/store-11.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
