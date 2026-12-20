#!/usr/bin/env python3
"""The story video of batch-05, "Columnar files: Parquet internals and pushdown": writes content/story/batch-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch05_stage.py): the same moving day, the
same people and the same objects, and it plays alone.

The plan:
- The place: moving day. Leo packs his books into four boxes and writes on each box the range of authors inside, such as A-C. In the code: 400,000 payments in one Parquet file with four row groups.
- The people: Leo, who packs and later reads (the writer and the reader), and his friend Nina, who packs in any order.
- The stake: in the new flat, Leo wants only the payments above 240,000 cents, and he does not want to open each box. A query that opens each box reads all 400,000 rows for 16,200 matches.
- Steps 1 to 5 (part 1): moving day and the stake; a column file reads only the amounts (a binder for each column, a byte range on S3); one run for each column needs the whole table, so row groups and column chunks (20 chunks, 128 MB in parquet-java); the sheet of labels is written last (the footer, 2,315 bytes, PAR1); a sequence diagram of a reader that opens the file from the back, and footerLength of the lab.
- Steps 6 to 8 (part 2): a dictionary and 2-bit codes (1,254,547, then 25,577 bytes), sorted codes in four runs (99 bytes); deltas for the ids (469 bytes) and for random amounts (238,907); Snappy and Zstd after the encoding, and the choices of the writer (PARQUET_VERSION V2, the fallback to plain).
- Steps 9 to 12 (part 3): the sheet says that only the last box can match (predicate pushdown, column pruning); Nina packs in any order, so each label says A-Z (98,944 against 400,000 rows, 382.7 kB against 2.3 MB); one sort tidies one column (merchant_id 0 to 499), and a file is never changed; mayContain and rowGroupsToRead of the lab.
- Steps 13 to 16 (part 4): PushedFilters and the raw time filter (31,502 rows); a function around the column and an unsorted column (200,000 rows, twice); a sequence diagram of an INT96 file with no labels (0 of 28 chunks); the bloom filter and the page index for one value.
- Steps 17 and 18: how to do it on your computer; the return.
- The first fix that fails: Nina packs in any order. Each box has a label, but each label says A-Z, so Leo opens all four boxes.
- The turn: pack in order. The labels then rule out three boxes of four before Leo opens any box.
- The real thing: FooterDemo, EncodingsDemo, SkippingDemo and PushdownDemo of the lab and their output, ParquetFooter.footerLength and RowGroupSkipper.mayContain, the commands of the lab, and the worked example, in code panels and two sequence diagrams.
- The cost or the limit: one sort tidies only one column; a file cannot change, so a tidy file is a new file; a function around the column, unsorted data and INT96 times read each row, and PushedFilters does not show it; min and max cannot find one value among unsorted values.
- The return: next move, Leo packs in order. In your code, look for the rows that the scan handed on, not only PushedFilters; for writers that sort by the column of your most common filter; for TIMESTAMP_MICROS; and for a function around a filter column.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch05_stage import STAGE, SORTED, RANDOM, WEEK, NONE, LB, NB, LS   # noqa: E402
from flat import seq                                                       # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = Path(__file__).parent / "runs" / "batch-05"   # the measured output of the demos and the stub tests on the test Mac
LESSON = json.loads((ROOT / "content/lessons/batch-05.json").read_text())


def _try(i):
    t = LESSON["sections"][i].get("try", {})
    return t.get("code", {}) or {}


SRC = {
    "sol": (LAB / "solution/kotlin/sfz/batch/l05/ParquetFooter.kt").read_text(),
    "footer": _try(0).get("src", ""), "enc": _try(1).get("src", ""),
    "skip": _try(2).get("src", ""), "push": _try(3).get("src", ""),
    "out": "\n".join(LESSON["sections"][i].get("try", {}).get("expect", "") for i in range(4)),
    "worked": "\n".join(s.get("code", "") for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n"
            + "\n".join(_try(i).get("run", "") for i in range(4)),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent, without a "..." at either end and with runs of spaces made one, is in
    one of the sources `where`."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BASE = ["boxes", "leo", "nina", "sheet"]
NO_NINA = {NB: "hide"}
SHELF = ["boxes", "leo", "nina", "shelf"]   # the inside of one box stands where the sheet stands
NO_SHEET = {NB: "hide", LS: "hide"}
S_SORT = {"boxes": {"labels": SORTED, "open": [], "skip": []}, "sheet": {"rows": SORTED, "hot": None, "bad": False}}
S_WEEK = {"boxes": {"labels": WEEK, "open": [], "skip": []}, "sheet": {"rows": WEEK, "hot": None, "bad": False}}
COLS = ["id", "shop", "ctry", "stat", "amt"]

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the inside of one box, a binder for each column (the picture of a column store in this course)
things["shelf"] = {"kind": "BinderShelf", "at": [2, -2], "phone": None, "name": "Inside one box",
                   "opts": {"labels": COLS}}

SEQ_OPEN = seq(["Reader", "File on S3"], [
    {"from": "Reader", "to": "File on S3", "label": "read the last 8 bytes"},
    {"from": "File on S3", "to": "Reader", "label": "0b 09 00 00 PAR1", "kind": "reply"},
    {"from": "Reader", "to": "Reader", "label": "footer: 2,315 bytes"},
    {"from": "Reader", "to": "File on S3", "label": "read the footer"},
    {"from": "File on S3", "to": "Reader", "label": "20 chunks, min and max", "kind": "reply"},
    {"from": "Reader", "to": "Reader", "label": "keep amount_cents"},
    {"from": "Reader", "to": "File on S3", "label": "read 257,085 bytes at 652,956"},
    {"from": "File on S3", "to": "Reader", "label": "one column chunk", "kind": "reply"},
], label="A reader opens a Parquet file from the back: the length, the footer, then one chunk")

SEQ_INT96 = seq(["Spark", "Parquet reader", "Footer"], [
    {"from": "Spark", "to": "Parquet reader", "label": "push created_at >= ..."},
    {"from": "Parquet reader", "to": "Footer", "label": "min and max?"},
    {"from": "Footer", "to": "Parquet reader", "label": "INT96: none", "kind": "reply"},
    {"from": "Parquet reader", "to": "Parquet reader", "label": "read each group"},
    {"from": "Parquet reader", "to": "Spark", "label": "200,000 rows", "kind": "reply"},
    {"from": "Spark", "to": "Spark", "label": "28,568 match"},
], label="An INT96 file: Spark pushes the filter, the footer has no range, and the reader reads each row group")

STORY = {
    "slug": "batch-05", "lesson": "batch-05", "section": 0,
    "title": "Four boxes and a sheet of labels: Parquet and pushdown",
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
        # ================= part 1: row groups, chunks and a footer
        {"part": 0, "title": "Leo wants one kind of book from four boxes",
         "chips": ["400,000 payments, one file", "Four boxes, four row groups", "Open each box: read each row"],
         "show": BASE, "set": S_SORT, "links": NO_NINA,
         "beats": [
             {"say": "It is moving day. Leo packs his books into four boxes.",
              "mark": ["boxes"], "move": [[LB, "write", 0], [LB, "write", 400]]},
             {"say": "On each box, he writes the range of authors inside, such as A-C.",
              "voice": "On each box, he writes the range of authors inside, such as A to C.",
              "mark": ["boxes"], "notes": [["top", "a range on each box", "sand"]]},
             {"say": "In the new flat, Leo wants only the last authors. He does not want to open each box.",
              "mark": ["leo"]},
             {"say": "In the code, the books are 400,000 card payments in one Parquet file. A fraud query wants each payment above 2,400 euros.",
              "voice": "In the code, the books are four hundred thousand card payments in one Parquet file. A fraud query wants each payment above two thousand four hundred euros.",
              "mark": ["boxes"], "notes": [["top", "400,000 payments, one file", "plain"]]},
             {"say": "How does a file let a reader skip most of its bytes?",
              "mark": ["sheet"]},
         ]},
        {"part": 0, "title": "A column file reads only the amounts",
         "chips": ["Five columns", "A byte range for each column", "CSV: each byte of each line"],
         "show": SHELF, "set": dict(S_SORT, shelf={"labels": COLS, "open": None, "skip": []}),
         "links": NO_SHEET,
         "code": {"title": "Output of FooterDemo", "lines": cut("run_demo out",
             "row group 0: 100,352 rows",
             "payment_id at byte 4 486,462 bytes",
             "merchant_id at byte 486,466 115,342 bytes",
             "card_country at byte 601,808 25,556 bytes",
             "status at byte 627,364 25,592 bytes",
             "amount_cents at byte 652,956 257,085 bytes")},
         "beats": [
             {"say": "Each payment has five columns: `payment_id`, `merchant_id`, `card_country`, `status` and `amount_cents`.",
              "voice": "Each payment has five columns: payment id, merchant id, card country, status and amount cents.",
              "mark": ["shelf"], "line": [1, 2, 3, 4, 5]},
             {"say": "A CSV file stores each payment whole, line after line. To add up the amounts, a reader reads each byte of each line.",
              "voice": "A C S V file stores each payment whole, line after line. To add up the amounts, a reader reads each byte of each line.",
              "mark": ["boxes"], "notes": [["top", "CSV: read everything", "danger"]]},
             {"say": "A column file keeps each column together, like one binder for each column.",
              "mark": ["shelf"], "notes": [["top", "one binder, one column", "sand"]]},
             {"say": "So a reader fetches only the amounts and skips the rest. On S3, it asks for one byte range of the file.",
              "voice": "So a reader fetches only the amounts and skips the rest. On S three, it asks for one byte range of the file.",
              "mark": ["shelf"], "line": [5], "set": {"shelf": {"labels": COLS, "open": 4, "skip": [0, 1, 2, 3]}},
              "move": [[LB, "req", 0]], "notes": [["top", "one byte range", "mint"]]},
         ]},
        {"part": 0, "title": "One run for each column needs the whole table",
         "chips": ["Row groups and column chunks", "5 columns, 4 row groups: 20 chunks", "128 MB in parquet-java"],
         "show": SHELF, "set": dict(S_SORT, shelf={"labels": COLS, "open": None, "skip": []}),
         "links": NO_SHEET,
         "code": {"title": "Output of FooterDemo", "lines": cut("run_demo out",
             "row group 0: 100,352 rows",
             "  ...257,085 bytes min 100 max 63031",
             "row group 1: 100,352 rows",
             "  ...256,142 bytes min 63033 max 125677",
             "... row groups 2 and 3 look the same")},
         "beats": [
             {"say": "A first idea: one long run for each column. That fails on the write side.",
              "mark": ["leo"]},
             {"say": "The writer must hold the whole table before it can write the second column.",
              "mark": ["leo"], "notes": [["top", "first fix fails: one run", "danger"]]},
             {"say": "So Parquet cuts the rows into slices, called row groups. In the story, a row group is one box.",
              "mark": ["boxes"], "line": [0, 2], "notes": [["top", "a box: one row group", "sand"]]},
             {"say": "Inside a row group, the values of one column form a column chunk. Five columns and four row groups give twenty chunks.",
              "mark": ["shelf"], "line": [1, 3], "notes": [["top", "20 column chunks", "plain"]]},
             {"say": "Spark writes with parquet-java, which cuts a row group at 128 megabytes. The demo asks for 100,000 rows in each group, so a small file still has four.",
              "voice": "Spark writes with parquet java, which cuts a row group at one hundred twenty-eight megabytes. The demo asks for one hundred thousand rows in each group, so a small file still has four.",
              "mark": ["boxes"], "line": [4]},
         ]},
        {"part": 0, "title": "The sheet of labels is written last",
         "chips": ["The footer: offsets, sizes, min, max", "2,315 bytes, then `PAR1`", "Known only after the write"],
         "show": BASE, "set": S_SORT, "links": NO_NINA,
         "code": {"title": "Output of FooterDemo", "lines": cut("run_demo out",
             "file: sorted.parquet, 3,631,674 bytes",
             "first 4 bytes: PAR1",
             "last 8 bytes: 0b 09 00 00 50 41 52 31",
             "footer: 2,315 bytes,",
             "  starting at byte 3,629,351")},
         "beats": [
             {"say": "The writer learns where each chunk starts only after it writes the chunk.",
              "mark": ["leo"], "move": [[LB, "write", 0]]},
             {"say": "So it writes the map last, at the end of the file. That map is the footer, the sheet of labels.",
              "mark": ["sheet"], "move": [[LS, "write", 0]], "notes": [["top", "the footer: written last", "sand"]]},
             {"say": "For each chunk, the footer keeps the byte offset, the size, the encoding, and the smallest and largest value.",
              "mark": ["sheet"], "notes": [["top", "offset, size, min, max", "plain"]]},
             {"say": "After the footer come four bytes with its length, then the letters `PAR1`. The file also starts with `PAR1`.",
              "voice": "After the footer come four bytes with its length, then the letters P A R one. The file also starts with P A R one.",
              "mark": ["sheet"], "line": [1, 2]},
             {"say": "The sorted demo file had 3,631,674 bytes, and its footer had 2,315.",
              "voice": "The sorted demo file had about three point six million bytes, and its footer had two thousand three hundred fifteen.",
              "mark": ["sheet"], "line": [0, 3, 4], "notes": [["right", "footer: 2,315 bytes", "plain"]]},
         ]},
        {"part": 0, "title": "A reader opens the file from the back",
         "chips": ["`ParquetFooter.footerLength`", "Read 8 bytes, the footer, one chunk", "Little-endian length"],
         "flat": {"svg": SEQ_OPEN},
         "code": {"title": "ParquetFooter.kt", "lines": cut("sol",
             "f.seek(f.length() - 8)",
             "val tail = ByteArray(8)",
             "  .also { f.readFully(it) }",
             "String(tail, 4, 4, Charsets.US_ASCII)",
             "  == \"PAR1\"",
             "ByteBuffer.wrap(tail, 0, 4)",
             "  .order(ByteOrder.LITTLE_ENDIAN).int")},
         "beats": [
             {"say": "Here is the order. First, the reader reads the last eight bytes of the file.",
              "n": 2, "hi": ["m0", "m1"], "line": [0, 1, 2]},
             {"say": "The last four are `PAR1`. The four before them are the length, with the lowest byte first: little-endian.",
              "voice": "The last four are P A R one. The four before them are the length, with the lowest byte first: little endian.",
              "n": 2, "hi": ["m1"], "line": [3, 4]},
             {"say": "So 0b 09 00 00 gives a footer of 2,315 bytes.",
              "voice": "So these four bytes give a footer of two thousand three hundred fifteen bytes.",
              "n": 3, "hi": ["m2"], "line": [5, 6]},
             {"say": "Second, it reads the footer. Third, it reads only the chunks that the query needs, each as one byte range.",
              "n": 8, "hi": ["m3", "m4", "m6", "m7"]},
             {"say": "In the lab, you write this read in `footerLength`, with a `RandomAccessFile`.",
              "voice": "In the lab, you write this read in footer length, with a random access file.",
              "n": 8, "line": [0, 1, 2, 3, 4, 5, 6]},
         ]},
        # ================= part 2: codes, runs and differences
        {"part": 1, "title": "Four status words become runs of small codes",
         "chips": ["Dictionary and 2-bit codes", "1,254,547, then 25,577, then 99 bytes", "Sorting changes the order only"],
         "show": SHELF, "set": dict(S_SORT, shelf={"labels": COLS, "open": 3, "skip": []}),
         "links": NO_SHEET,
         "code": {"title": "Output of EncodingsDemo", "lines": cut("run_demo out",
             "status: 4 distinct values",
             "strings, no dictionary",
             "  ...PLAIN 1,254,547 bytes",
             "dictionary + 2-bit codes",
             "  ...PLAIN_DICTIONARY 25,577 bytes",
             "dictionary, rows sorted by status",
             "  ...PLAIN_DICTIONARY 99 bytes")},
         "beats": [
             {"say": "Now look inside one binder. A status is one of four words, such as AUTHORIZED or REFUNDED.",
              "voice": "Now look inside one binder. A status is one of four words, such as authorized or refunded.",
              "mark": ["shelf"], "line": [0]},
             {"say": "A demo writes one row group of 100,352 payments. With each word in full, the status chunk took 1,254,547 bytes.",
              "voice": "A demo writes one row group of one hundred thousand three hundred fifty-two payments. With each word in full, the status chunk took about one point two five million bytes.",
              "mark": ["shelf"], "line": [1, 2], "notes": [["top", "plain words: 1,254,547 bytes", "danger"]]},
             {"say": "A dictionary keeps the four words once, and each row keeps a code. Make a guess: how many bytes for codes of two bits?",
              "mark": ["shelf"]},
             {"say": "100,352 rows times two bits is 25,088 bytes. The chunk took 25,577.",
              "voice": "One hundred thousand three hundred fifty-two rows times two bits is twenty-five thousand eighty-eight bytes. The chunk took twenty-five thousand five hundred seventy-seven.",
              "mark": ["shelf"], "line": [3, 4], "notes": [["top", "2-bit codes: 25,577 bytes", "plain"]]},
             {"say": "Sort the rows by status, and the codes form four long runs. A run costs only its value and its count: 99 bytes.",
              "voice": "Sort the rows by status, and the codes form four long runs. A run costs only its value and its count: ninety-nine bytes.",
              "mark": ["shelf"], "line": [5, 6], "notes": [["top", "sorted: 99 bytes", "mint"]]},
         ]},
        {"part": 1, "title": "Differences pack the growing ids into 469 bytes",
         "chips": ["`DELTA_BINARY_PACKED`", "Ids: 802,839, then 469 bytes", "Random amounts stay big"],
         "show": SHELF, "set": dict(S_SORT, shelf={"labels": COLS, "open": 0, "skip": []}),
         "links": NO_SHEET,
         "code": {"title": "Output of EncodingsDemo", "lines": cut("run_demo out",
             "payment_id: 0, 1, 2, 3, ...",
             "8-byte values",
             "  ...PLAIN 802,839 bytes",
             "deltas (Parquet v2)",
             "  ...DELTA_BINARY_PACKED 469 bytes",
             "amount_cents: random",
             "  ...DELTA_BINARY_PACKED 238,907 bytes")},
         "beats": [
             {"say": "The payment ids are zero, one, two, and so on. As plain eight-byte values, they took 802,839 bytes.",
              "voice": "The payment ids are zero, one, two, and so on. As plain eight-byte values, they took eight hundred two thousand eight hundred thirty-nine bytes.",
              "mark": ["shelf"], "line": [0, 1, 2]},
             {"say": "Delta encoding stores the first value, and then each difference.",
              "mark": ["shelf"], "notes": [["top", "first value, then differences", "plain"]]},
             {"say": "Each id differs from the one before by one. So the ids pack into 469 bytes.",
              "voice": "Each id differs from the one before by one. So the ids pack into four hundred sixty-nine bytes.",
              "mark": ["shelf"], "line": [3, 4], "notes": [["top", "deltas: 469 bytes", "mint"]]},
             {"say": "Random amounts have large differences. They pack only to 238,907 bytes.",
              "voice": "Random amounts have large differences. They pack only to two hundred thirty-eight thousand nine hundred seven bytes.",
              "mark": ["shelf"], "line": [5, 6], "set": {"shelf": {"labels": COLS, "open": 4, "skip": []}},
              "notes": [["top", "random amounts: 238,907", "danger"]]},
         ]},
        {"part": 1, "title": "Compression comes last, and the writer chooses",
         "chips": ["Snappy or Zstd on each page", "Delta only with `PARQUET_VERSION V2`", "A big dictionary falls back"],
         "show": SHELF, "set": dict(S_SORT, shelf={"labels": COLS, "open": 4, "skip": []}),
         "links": NO_SHEET,
         "code": {"title": "EncodingsDemo.kt and its output", "lines": cut("enc run_demo",
             "8-byte values, then Snappy",
             "  ...PLAIN 476,459 bytes",
             "8-byte values, then Zstd",
             "  ...PLAIN 309,537 bytes",
             "show(\"deltas (Parquet v2)\", \"payment_id\",",
             "  \"$raw, PARQUET_VERSION V2\")")},
         "beats": [
             {"say": "After the encoding comes compression: a general byte squeezer, such as Snappy or Zstd, on each page. Spark uses Snappy by default.",
              "voice": "After the encoding comes compression: a general byte squeezer, such as Snappy or Z standard, on each page. Spark uses Snappy by default.",
              "mark": ["shelf"]},
             {"say": "With Snappy, the random amounts took 476,459 bytes. With Zstd, they took 309,537.",
              "voice": "With Snappy, the random amounts took about four hundred seventy-six thousand bytes. With Z standard, they took about three hundred ten thousand.",
              "mark": ["shelf"], "line": [0, 1, 2, 3], "notes": [["top", "Zstd: 309,537 bytes", "plain"]]},
             {"say": "The writer chooses the encodings. DuckDB used delta encoding only with `PARQUET_VERSION V2`.",
              "voice": "The writer chooses the encodings. Duck D B used delta encoding only with Parquet version V two.",
              "mark": ["leo"], "line": [4, 5]},
             {"say": "And a dictionary has a limit. When it grows too large, the writer falls back to plain encoding, as with a unique reference code.",
              "mark": ["shelf"], "notes": [["top", "too large: back to plain", "danger"]]},
             {"say": "Small chunks are good. But how does Leo skip a whole box?",
              "mark": ["boxes"]},
         ]},
        # ================= part 3: min and max skip whole row groups
        {"part": 2, "title": "The sheet says only the last box can match",
         "chips": ["`WHERE amount_cents > 240000`", "Last box: 188,241 to 250,099", "Predicate pushdown"],
         "show": BASE, "set": S_SORT, "links": NO_NINA,
         "code": {"title": "SkippingDemo.kt and its output", "lines": cut("skip run_demo",
             "spark.read().parquet(file.absolutePath)",
             "  .where(col(\"amount_cents\").gt(240_000))",
             "  .select(\"merchant_id\", \"amount_cents\")",
             "Spark's PushedFilters:",
             "  [IsNotNull(amount_cents),",
             "  GreaterThan(amount_cents,240000)]")},
         "beats": [
             {"say": "Back in the new flat. The fraud query asks for `amount_cents` above 240,000.",
              "voice": "Back in the new flat. The fraud query asks for amount cents above two hundred forty thousand.",
              "mark": ["leo"], "line": [0, 1, 2]},
             {"say": "The query names two columns, so the reader already skips the other three. That is column pruning.",
              "mark": ["leo"], "line": [2], "notes": [["top", "column pruning: two columns", "plain"]]},
             {"say": "To skip rows, Leo reads the sheet. The file is sorted by amount, and the last box holds 188,241 to 250,099.",
              "voice": "To skip rows, Leo reads the sheet. The file is sorted by amount, and the last box holds about one hundred eighty-eight thousand and up.",
              "mark": ["sheet"], "set": {"sheet": {"hot": 3}}, "move": [[LS, "req", 0]],
              "notes": [["top", "last box: 188,241 to 250,099", "plain"]]},
             {"say": "The three other boxes end below 240,000, so Leo opens only the last box.",
              "voice": "The three other boxes end below two hundred forty thousand, so Leo opens only the last box.",
              "mark": ["boxes"], "set": {"sheet": {"hot": 3}, "boxes": {"open": [3], "skip": [0, 1, 2]}},
              "move": [[LB, "req", 0]]},
             {"say": "In the code, a label is the min and max of a chunk. The filter goes down to the reader: predicate pushdown.",
              "mark": ["sheet"], "set": {"sheet": {"hot": 3}, "boxes": {"open": [3], "skip": [0, 1, 2]}},
              "line": [3, 4, 5], "notes": [["top", "predicate pushdown", "sand"]]},
         ]},
        {"part": 2, "title": "Nina packs in any order: each label says A-Z",
         "chips": ["Same rows, random order", "98,944 rows against 400,000", "The filter drops 96%"],
         "show": BASE, "set": S_SORT,
         "code": {"title": "Output of SkippingDemo", "lines": cut("run_demo out",
             "sorted.parquet Spark scan handed on",
             "  98,944 rows, 16,200 match.",
             "  DuckDB read 382.7 kB",
             "random.parquet Spark scan handed on",
             "  400,000 rows, 16,200 match.",
             "  DuckDB read 2.3 MB")},
         "beats": [
             {"say": "On the sorted file, the Spark scan handed on 98,944 rows, one box of four. 16,200 rows matched.",
              "voice": "On the sorted file, the Spark scan handed on ninety-eight thousand nine hundred forty-four rows, one box of four. Sixteen thousand two hundred rows matched.",
              "mark": ["boxes"], "line": [0, 1, 2], "links": NO_NINA,
              "set": {"sheet": {"hot": 3}, "boxes": {"open": [3], "skip": [0, 1, 2]}},
              "notes": [["top", "sorted: 98,944 rows", "mint"]]},
             {"say": "Now Nina packs the same books in any order. Each box gets a label, but each label says A-Z.",
              "voice": "Now Nina packs the same books in any order. Each box gets a label, but each label says A to Z.",
              "mark": ["nina"], "set": {"boxes": {"labels": RANDOM, "open": [], "skip": []}, "sheet": {"rows": RANDOM, "hot": None}},
              "move": [[NB, "write", 0], [NB, "write", 400]], "notes": [["right", "each label: A-Z", "danger"]]},
             {"say": "Make a guess: how many boxes does Leo open now?",
              "mark": ["sheet"], "set": {"boxes": {"labels": RANDOM, "open": [], "skip": []}, "sheet": {"rows": RANDOM, "hot": None}}},
             {"say": "All four. The scan handed on 400,000 rows, and the filter then dropped 96% of them.",
              "voice": "All four. The scan handed on four hundred thousand rows, and the filter then dropped ninety-six percent of them.",
              "mark": ["boxes"], "line": [3, 4],
              "set": {"boxes": {"labels": RANDOM, "open": [0, 1, 2, 3], "skip": []}, "sheet": {"rows": RANDOM, "hot": None}},
              "notes": [["top", "random: 400,000 rows", "danger"]]},
             {"say": "The answer was the same 16,200 rows. DuckDB read 382.7 kilobytes of one file, and 2.3 megabytes of the other.",
              "voice": "The answer was the same sixteen thousand two hundred rows. Duck D B read about three hundred eighty kilobytes of one file, and two point three megabytes of the other.",
              "mark": ["boxes"], "line": [2, 5],
              "set": {"boxes": {"labels": RANDOM, "open": [0, 1, 2, 3], "skip": []}, "sheet": {"rows": RANDOM, "hot": None}}},
         ]},
        {"part": 2, "title": "One sort tidies only one column",
         "chips": ["`merchant_id`: 0 to 499 in each box", "A file is never changed", "Tidy means a new file"],
         "callout": ["insight", "Rule", "Sort each file by the column that you filter on most."],
         "show": BASE, "set": S_SORT, "links": NO_NINA,
         "code": {"title": "Output of FooterDemo", "lines": cut("run_demo out",
             "merchant_id at byte 486,466 115,342 bytes",
             "  ...min 0 max 499",
             "merchant_id at byte 1,396,568 115,342 bytes",
             "  ...min 0 max 499")},
         "beats": [
             {"say": "Leo sorted by amount. But in his sorted file, each `merchant_id` chunk still holds shops zero to 499.",
              "voice": "Leo sorted by amount. But in his sorted file, each merchant id chunk still holds shops zero to four hundred ninety-nine.",
              "mark": ["sheet"], "line": [0, 1, 2, 3], "notes": [["top", "shops: 0-499 in each box", "danger"]]},
             {"say": "Nina's file is the mirror. Her boxes are in payment order, so a lookup by payment id skips three boxes there.",
              "mark": ["nina"], "links": {NB: "solid"}},
             {"say": "So sort each file by the column of your most common filter.",
              "mark": ["boxes"], "notes": [["top", "sort by your top filter", "mint"]]},
             {"say": "Here the picture breaks. Leo can repack a box, but a Parquet file never changes, so a tidy file is a new file.",
              "mark": ["leo"], "notes": [["top", "tidy: write a new file", "plain"]]},
         ]},
        {"part": 2, "title": "In the lab, a label check is one line",
         "chips": ["`RowGroupSkipper.mayContain`", "Two ranges overlap", "No min and max: always read"],
         "show": BASE, "set": dict(S_SORT, sheet={"rows": SORTED, "hot": 3, "bad": False}), "links": NO_NINA,
         "code": {"title": "ParquetFooter.kt", "lines": cut("sol",
             "val min = chunk.min ?: return true",
             "val max = chunk.max ?: return true",
             "return max >= lo && min <= hi",
             "return groups.filter { g ->",
             "  mayContain(chunk, lo, hi)",
             "}.map { it.index }")},
         "beats": [
             {"say": "In the lab, `mayContain` asks one question: can this chunk hold a value of the filter?",
              "voice": "In the lab, may contain asks one question: can this chunk hold a value of the filter?",
              "mark": ["sheet"], "line": [2]},
             {"say": "Two ranges overlap when each one starts before the other ends.",
              "mark": ["sheet"], "line": [2], "notes": [["top", "ranges overlap", "plain"]]},
             {"say": "A chunk with no min and max must always be read. The reader cannot rule it out.",
              "mark": ["boxes"], "line": [0, 1], "notes": [["top", "no range: always read", "danger"]]},
             {"say": "Then `rowGroupsToRead` keeps the boxes that may match. Spark pushes filters by default, and so does DuckDB.",
              "voice": "Then row groups to read keeps the boxes that may match. Spark pushes filters by default, and so does Duck D B.",
              "mark": ["boxes"], "line": [3, 4, 5], "set": {"boxes": {"open": [3], "skip": [0, 1, 2]}}},
             {"say": "But can a pushed filter still open each box?",
              "mark": ["leo"]},
         ]},
        # ================= part 4: pushed down, and still reads everything
        {"part": 3, "title": "A raw time filter skips most of the week",
         "chips": ["`PushedFilters` in the Spark plan", "31,502 of 200,000 rows", "The list is a request"],
         "show": BASE, "set": S_WEEK, "links": NO_NINA,
         "code": {"title": "PushdownDemo.kt and its output", "lines": cut("push run_demo",
             ".sortWithinPartitions(\"created_at\")",
             ".option(\"parquet.block.size\", 256 * 1024)",
             "WHERE created_at >= '2026-11-07'",
             "  PushedFilters: [IsNotNull(created_at),",
             "  GreaterThanOrEqual(created_at,...",
             "  scan handed on 31,502 of 200,000 rows;",
             "  28,568 match")},
         "beats": [
             {"say": "Next, Leo packs a week of 200,000 payments, sorted by the time `created_at`, in small boxes.",
              "voice": "Next, Leo packs a week of two hundred thousand payments, sorted by the time created at, in small boxes.",
              "mark": ["boxes"], "line": [0, 1], "move": [[LB, "write", 0], [LB, "write", 400]]},
             {"say": "Spark shows a list in its plan, `PushedFilters`. It says what Spark asked the reader to use.",
              "voice": "Spark shows a list in its plan, pushed filters. It says what Spark asked the reader to use.",
              "mark": ["sheet"], "line": [2, 3, 4], "notes": [["top", "PushedFilters: a request", "plain"]]},
             {"say": "The filter on the raw time skipped most boxes. The scan handed on 31,502 rows, and 28,568 matched.",
              "voice": "The filter on the raw time skipped most boxes. The scan handed on thirty-one thousand five hundred two rows, and twenty-eight thousand five hundred sixty-eight matched.",
              "mark": ["boxes"], "line": [5, 6], "set": {"boxes": {"open": [3], "skip": [0, 1, 2]}, "sheet": {"hot": 3}},
              "move": [[LS, "req", 0], [LB, "req", 700]], "notes": [["top", "31,502 of 200,000 rows", "mint"]]},
             {"say": "So far, the list tells the truth. Now come three filters that look the same.",
              "mark": ["leo"]},
         ]},
        {"part": 3, "title": "A function or an unsorted column opens each box",
         "chips": ["`date_format(created_at, ...)`", "`merchant_id = 42`", "200,000 rows, twice, no error"],
         "show": BASE, "set": S_WEEK, "links": NO_NINA,
         "code": {"title": "Output of PushdownDemo", "lines": cut("run_demo out",
             "WHERE date_format(created_at, 'yyyy-MM-dd')",
             "  = '2026-11-07'",
             "  PushedFilters: [IsNotNull(created_at)]",
             "  scan handed on 200,000 of 200,000 rows;",
             "WHERE merchant_id = 42",
             "  PushedFilters: [IsNotNull(merchant_id),",
             "  EqualTo(merchant_id,42)]",
             "  ...200,000 of 200,000 rows; 414 match")},
         "beats": [
             {"say": "The second filter puts the time through `date_format`, and compares a date string.",
              "voice": "The second filter puts the time through date format, and compares a date string.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "The sheet keeps the min and max of the raw time, not of a string. So Spark pushes only a check for null.",
              "mark": ["sheet"], "line": [2], "set": {"boxes": {"open": [0, 1, 2, 3], "skip": []}},
              "notes": [["top", "only IsNotNull pushed", "danger"]]},
             {"say": "The scan handed on all 200,000 rows. Write a range on the raw column.",
              "voice": "The scan handed on all two hundred thousand rows. Write a range on the raw column.",
              "mark": ["boxes"], "line": [3], "set": {"boxes": {"open": [0, 1, 2, 3], "skip": []}}},
             {"say": "The third filter asks for shop 42. Spark pushes it in full, but each box holds shops zero to 499.",
              "voice": "The third filter asks for shop forty-two. Spark pushes it in full, but each box holds shops zero to four hundred ninety-nine.",
              "mark": ["sheet"], "line": [4, 5, 6], "set": {"boxes": {"open": [0, 1, 2, 3], "skip": []}},
              "notes": [["top", "each box: shops 0-499", "danger"]]},
             {"say": "Again, all 200,000 rows, for 414 matches. Each filter gave the right rows, so nobody sees the full read.",
              "voice": "Again, all two hundred thousand rows, for four hundred fourteen matches. Each filter gave the right rows, so nobody sees the full read.",
              "mark": ["boxes"], "line": [7], "set": {"boxes": {"open": [0, 1, 2, 3], "skip": []}}},
         ]},
        {"part": 3, "title": "INT96 times leave the labels empty",
         "chips": ["Spark default: `INT96`", "Min and max in 0 of 28 chunks", "Same filter, every row"],
         "flat": {"svg": SEQ_INT96},
         "code": {"title": "PushdownDemo and the footer", "lines": cut("run_demo out",
             "WHERE created_at >= '2026-11-07'",
             "  (INT96 file)",
             "  scan handed on 200,000 of 200,000 rows;",
             "INT96 chunks 28 type INT96",
             "  chunks with min 0",
             "TIMESTAMP_MICROS chunks 22 type INT64",
             "  chunks with min 22")},
         "beats": [
             {"say": "The fourth filter is the first filter again. Its file has the time type of the Spark default.",
              "n": 1, "hi": ["m0"], "line": [0, 1]},
             {"say": "That default is INT96, a non-standard type. The reader asks the footer for min and max of the time.",
              "voice": "That default is I N T ninety-six, a non-standard type. The reader asks the footer for min and max of the time.",
              "n": 2, "hi": ["m1"]},
             {"say": "DuckDB found min and max in 0 of 28 chunks. With `TIMESTAMP_MICROS`, all 22 chunks had them.",
              "voice": "Duck D B found min and max in zero of twenty-eight chunks. With timestamp micros, all twenty-two chunks had them.",
              "n": 3, "hi": ["m2"], "line": [3, 4, 5, 6]},
             {"say": "With no labels, the reader opens each box and hands on all 200,000 rows. Spark then keeps 28,568.",
              "voice": "With no labels, the reader opens each box and hands on all two hundred thousand rows. Spark then keeps twenty-eight thousand five hundred sixty-eight.",
              "n": 6, "hi": ["m3", "m4", "m5"], "line": [2]},
             {"say": "The list of pushed filters was the same as for the first filter. Count the rows that the scan handed on.",
              "n": 6, "hi": ["m0", "m4"]},
         ]},
        {"part": 3, "title": "Min and max cannot find one value",
         "chips": ["A bloom filter: no or maybe", "The page index: min and max per page", "Off in parquet-java"],
         "show": BASE, "set": {"boxes": {"labels": RANDOM, "open": [], "skip": []},
                              "sheet": {"rows": RANDOM, "hot": None, "bad": False}},
         "links": NO_NINA,
         "beats": [
             {"say": "Spark shows the rows of a scan as number of output rows, in its web page. DuckDB shows the bytes with explain analyze.",
              "voice": "Spark shows the rows of a scan as number of output rows, in its web page. Duck D B shows the bytes with explain analyze.",
              "mark": ["leo"], "notes": [["top", "count the rows read", "mint"]]},
             {"say": "One limit stays. Min and max cannot find one value among millions of unsorted values.",
              "mark": ["sheet"], "notes": [["top", "one value: no help", "danger"]]},
             {"say": "Parquet has two extras for that. A bloom filter answers no or maybe to one value.",
              "mark": ["boxes"], "notes": [["top", "bloom filter: no or maybe", "plain"]]},
             {"say": "Parquet java leaves it off by default. DuckDB wrote one for each dictionary column of the demo file.",
              "voice": "Parquet java leaves it off by default. Duck D B wrote one for each dictionary column of the demo file.",
              "mark": ["boxes"]},
             {"say": "The page index keeps min and max for each page, near the footer. So a reader can skip pages inside a row group.",
              "mark": ["sheet"], "notes": [["top", "page index: each page", "plain"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle and JDK 21", "8 tests fail, then pass", "Spark runs local"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_demo out",
             "cd labs",
             "./gradlew :bigdata:test --tests 'sfz.batch.l05.*'",
             "8 tests completed, 8 failed",
             "labs/bigdata/src/main/kotlin/sfz/batch/l05/ParquetFooter.kt",
             "All 8 tests in ParquetFooterTest pass.",
             "./gradlew :bigdata:demo",
             "  -Pmain=sfz.batch.l05.demo.FooterDemoKt",
             "footer: 2,315 bytes, starting at byte 3,629,351",
             "./gradlew :bigdata:demo",
             "  -Pmain=sfz.batch.l05.demo.PushdownDemoKt",
             "scan handed on 31,502 of 200,000 rows; 28,568 match")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of the lesson with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of the lesson with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 8 tests failed at first.",
              "voice": "On the test Mac, all eight tests failed at first.",
              "line": [2]},
             {"say": "In `ParquetFooter.kt`, write `footerLength`, `mayContain`, `rowGroupsToRead` and `bytesToRead`. Then write `SortedWriter.write`.",
              "voice": "In parquet footer dot K T, write footer length, may contain, row groups to read and bytes to read. Then write the write function of the sorted writer.",
              "line": [3]},
             {"say": "Run the tests again until all 8 pass.",
              "voice": "Run the tests again until all eight pass.",
              "line": [4]},
             {"say": "Then run the demos with the demo task of Gradle. Decode the footer length before you read it, and guess each row count first.",
              "line": [5, 6, 7, 8, 9, 10]},
         ]},
        {"part": 3, "title": "Next move, Leo packs in order",
         "chips": ["Sort by the top filter", "`TIMESTAMP_MICROS`, a raw range", "Count the rows read"],
         "show": BASE, "set": dict(S_SORT, sheet={"rows": SORTED, "hot": 3, "bad": False}), "links": NO_NINA,
         "code": {"title": "The hourly fraud query", "lines": cut("worked",
             "\"TIMESTAMP_MICROS\")",
             "  .sortWithinPartitions(\"dt\", \"created_at\")",
             "WHERE dt = '2026-11-06'",
             "  AND created_at >= TIMESTAMP",
             "  '2026-11-06 14:00:00'",
             "  AND created_at < TIMESTAMP",
             "  '2026-11-06 15:00:00'")},
         "beats": [
             {"say": "On the next move, Leo packs in order and writes a range on each box. He opens one box of four.",
              "mark": ["boxes"], "set": {"boxes": {"open": [3], "skip": [0, 1, 2]}},
              "move": [[LS, "req", 0], [LB, "req", 700]], "notes": [["top", "one box of four", "mint"]]},
             {"say": "The fraud team asks for one hour of a day. Write the times as `TIMESTAMP_MICROS`, and sort each day by time.",
              "voice": "The fraud team asks for one hour of a day. Write the times as timestamp micros, and sort each day by time.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "Then filter with a range on the raw column. One hour touches about a twenty-fourth of the day.",
              "mark": ["sheet"], "line": [2, 3, 4, 5, 6]},
             {"say": "In your code, look for the rows that each scan handed on, not only the pushed filters.",
              "mark": ["boxes"], "notes": [["top", "rows read, not PushedFilters", "sand"]]},
             {"say": "Also look for a writer with no sort, an INT96 time, and a function around a filter.",
              "voice": "Also look for a writer with no sort, an I N T ninety-six time, and a function around a filter.",
              "mark": ["leo"], "notes": [["top", "sort, MICROS, raw column", "mint"]]},
         ]},
    ],
}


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
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "moving", "encoding", "pruning"}:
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
    out = ROOT / "content/story/batch-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
