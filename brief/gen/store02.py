"""Lesson store-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store02.py

The running example: a `ledger` table of 1,000 small rows (id, account, amount in cents) in PostgreSQL 18, and the
4 KB slotted page of the lab (labs/internals/src/main/kotlin/sfz/store/l02/SlottedPage.kt). Each number and each
output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs are
listed in brief/retrofit/store-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
PG = "https://www.postgresql.org/docs/18/"


def psql(src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": "psql", "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Cut each table file into pages of one fixed size, and read and write only whole pages. PostgreSQL uses pages of 8 KB, 8,192 bytes, so page `n` starts at byte `n × 8192` of the file.

The log store of the lesson "Bytes, pages and durability" kept each key in RAM and never changed a byte in place. A table of a billion payments does not fit in RAM, and its rows change. This lesson starts the other family of storage engines: data in pages of a fixed size, changed where they lie.

The example is a table `ledger` with 1,000 rows of three columns: `id`, `account` and `amount_cents`. On the test Mac, PostgreSQL 18.7 stored it in a file of 57,344 bytes, exactly 7 pages. Pages 0 to 5 held 157 rows each, and page 6 held 58.

The PostgreSQL docs give the layout on disk:

- Each table is a separate file under `base/<database>/<filenode>`.
- A table over 1 GB is cut into files of 1 GB, still one numbered row of pages.
- A small side file, the free space map, keeps one byte for each page with its free space. On the test Mac its file was `17602_fsm`.

Now each row has an address: its page, and its item number inside the page. PostgreSQL calls it the ctid, written `(page, item)`. Row 157 is `(0,157)`, and row 158 starts page 1 at `(1,1)`. An index stores this address next to each value. So the item number of a row must not change while the row stays on its page.

The table file is a heap: a row goes to any page with room, in no order. An insert asks the free space map for a page with room. Only when no page has room does PostgreSQL add a page at the end of the file.

Next action: run the box, and write the number of pages that you expect before you read it."""


def file_wide():
    s = Svg(700, 150, "The file of ledger as 7 pages of 8 KB: page 0 at byte 0 with 157 rows and ctids (0,1) to (0,157), "
                      "page 1 at byte 8,192 with row 158 at (1,1), pages 2 to 5 with 157 rows each, and page 6 at byte "
                      "49,152 with 58 rows. The file is 57,344 bytes.")
    s.text(350, 18, "file base/16384/17602, 57,344 bytes", "cap mute")
    pages = [("page 0", "157 rows", "lilac"), ("page 1", "157 rows", "acc"), ("pages 2 to 5", "157 rows each", "lilac"),
             ("page 6", "58 rows", "lilac")]
    xs, ws = [20, 180, 340, 530], [150, 150, 180, 150]
    for (t, sub, hue), x, w in zip(pages, xs, ws):
        s.card(x, 30, w, 52, t, hue, sub=sub)
    for x, t in [(20, "byte 0"), (180, "byte 8,192"), (340, "byte 16,384"), (530, "byte 49,152")]:
        s.text(x + 4, 102, t, "cap sm mute", "start")
    s.text(255, 132, "row 158 is (1,1)", "cap")
    s.text(95, 132, "row 1 is (0,1)", "cap")
    return s.svg()


def file_phone():
    s = Svg(340, 226, "The file of ledger as 7 pages of 8 KB: page 0 at byte 0, page 1 at byte 8,192 with row 158 at (1,1), "
                      "pages 2 to 5, and page 6 at byte 49,152 with 58 rows.")
    s.text(170, 16, "file of ledger, 57,344 bytes", "cap mute")
    rows = [("page 0", "157 rows, (0,1) first", "lilac", "byte 0"), ("page 1", "row 158 is (1,1)", "acc", "byte 8,192"),
            ("pages 2 to 5", "157 rows each", "lilac", "byte 16,384"), ("page 6", "58 rows", "lilac", "byte 49,152")]
    for i, (t, sub, hue, b) in enumerate(rows):
        y = 28 + i * 50
        s.card(32, y, 190, 44, t, hue, sub=sub)
        s.text(236, y + 27, b, "cap sm mute", "start")
    return s.svg()


FIG0 = figure(
    "Page n starts at byte n × 8192",
    "The file of `ledger` after 1,000 inserts, page by page, with the first byte of each page.",
    file_wide(), file_phone(),
    "Run of the box on the test Mac (PostgreSQL 18.7). Your file number is different.")

TRY0 = psql(r"""
CREATE TABLE ledger (id bigint, account text, amount_cents bigint);
INSERT INTO ledger SELECT g, 'acct-' || (g % 50), g * 100 FROM generate_series(1, 1000) g;

SELECT pg_relation_filepath('ledger') AS file, pg_relation_size('ledger') AS bytes;
SELECT (ctid::text::point)[0]::int AS page, count(*) AS rows FROM ledger GROUP BY 1 ORDER BY 1;
SELECT ctid, * FROM ledger WHERE id IN (1, 2, 157, 158);

SELECT pg_relation_filepath('ledger') AS f \gset
\setenv F :f
\! ls -l /var/lib/postgresql/18/docker/$F
""")

# ------------------------------------------------------------------ part 2 (the video "slotted-pages" sits here)
S1 = """Put an array of slots at the front of the page and the rows at the back, and let the two grow toward each other. Each slot holds the offset and the length of one row. That is the slotted page.

Rows have different lengths, so why not pack them back to back from the start? To find row 4, you then read the length of rows 1 to 3. A delete leaves a hole, or it moves each later row. A moved row has a new offset, and an index that kept the old offset points into the middle of a row.

A slot array fixes the lookup: entry 4 holds the offset of row 4. A row can move, if its slot gets the new offset. And if the slots grow from the front and the rows from the back, neither one has a fixed size. Free space is always one gap in the middle.

The PostgreSQL 18 docs give these sizes:

- A page header of 24 bytes, with `pd_lower` (the end of the slots) and `pd_upper` (the start of the rows).
- A slot, which PostgreSQL calls a line pointer, of 4 bytes.
- Rows from the end of the page backwards. A table page has no special area at the end.

On the test Mac, page 0 of `ledger` had `lower = 652` and `upper = 656`. That is 24 bytes of header and 157 line pointers of 4 bytes. Then come 4 free bytes, and 157 rows of 48 bytes up to byte 8,192. One more row needs 52 bytes, so the page is full.

The slot adds one step to each lookup: the index points at the slot, and the slot points at the row. For that step you get one promise. The docs say that a line pointer is never moved until it is freed. So the slot number of a row stays the same while the row lives, also when its bytes move.

The lab page is 4,096 bytes, with a header of 4 bytes and slots of 4 bytes. It never gives out a slot number a second time.

Next action: compute `lower` and `upper` of page 0 from the sizes above, then run the box."""


def page_wide():
    s = Svg(700, 150, "Page 0 of ledger, 8,192 bytes: a page header of 24 bytes, then 157 line pointers up to lower at 652, "
                      "then 4 free bytes, then 157 rows of 48 bytes from upper at 656 to the end of the page.")
    parts = [(10, 110, "header", "24 bytes", "stone"), (126, 196, "157 line pointers", "4 bytes each", "acc"),
             (328, 90, "free", "4 bytes", "stone"), (424, 266, "157 rows", "48 bytes each", "lilac")]
    for x, w, t, sub, hue in parts:
        s.card(x, 40, w, 54, t, hue, sub=sub)
    s.text(350, 22, "page 0 of ledger, 8,192 bytes", "cap mute")
    for x, t, a in [(10, "0", "start"), (126, "24", "start"), (328, "lower = 652", "start"), (424, "upper = 656", "start"),
                    (690, "8192", "end")]:
        s.text(x, 116, t, "cap sm", a)
    s.text(227, 140, "slots grow toward the end", "cap sm mute")
    s.text(557, 140, "rows grow toward the start", "cap sm mute")
    return s.svg()


def page_phone():
    s = Svg(340, 262, "Page 0 of ledger from top to bottom: a 24-byte header, 157 line pointers up to lower 652, "
                      "4 free bytes, and 157 rows of 48 bytes from upper 656 to byte 8,192.")
    parts = [("header", "24 bytes", "stone", "byte 0"), ("157 line pointers", "4 bytes each", "acc", "byte 24"),
             ("free", "4 bytes", "stone", "lower = 652"), ("157 rows", "48 bytes each", "lilac", "upper = 656")]
    s.text(170, 16, "page 0 of ledger, 8,192 bytes", "cap mute")
    for i, (t, sub, hue, b) in enumerate(parts):
        y = 28 + i * 54
        s.card(32, y, 190, 46, t, hue, sub=sub)
        s.text(236, y + 28, b, "cap sm", "start")
    s.text(236, 250, "end: 8192", "cap sm", "start")
    return s.svg()


FIG1 = figure(
    "Slots fill from the front, rows from the back",
    "Page 0 of `ledger` as `page_header` and `heap_page_items` reported it, with the byte offset of each border.",
    page_wide(), page_phone(),
    "Run of the box on the test Mac. Sizes from the PostgreSQL 18 docs on the page layout.")

TRY1 = psql("""
SELECT lower, upper, special, pagesize FROM page_header(get_raw_page('ledger', 0));

SELECT lp, lp_off, lp_flags, lp_len, t_hoff
FROM heap_page_items(get_raw_page('ledger', 0))
WHERE lp <= 3 OR lp >= 156;
""")

# ------------------------------------------------------------------ part 3
S2 = """A DELETE only marks the row, and VACUUM gives the space back later. VACUUM moves the bytes of live rows, and their slot numbers stay.

Why not remove the bytes at once? A query that started before the DELETE can still need the row, because it reads the data as it was when it started. So the DELETE writes its transaction id into the field `t_xmax` of the row, "deleted by". The lesson on MVCC opens this rule.

On the test Mac, `DELETE FROM ledger WHERE id IN (2, 3)` left rows 2 and 3 at the same offsets, with the same length, and with `t_xmax = 858`. The rows were gone from each answer, and their bytes were still in the file.

`VACUUM ledger` then did two things on page 0:

1. Slots 2 and 3 became unused: offset 0, length 0, `lp_flags = 0`.
2. The live rows slid together. Row 4 moved from byte 8,000 to byte 8,096, and `upper` rose from 656 to 752: 96 free bytes in one gap, two rows.

Row 4 is still `(0,4)`. Its bytes moved, and its slot did not. That is the reason for the slot array.

The file was still 57,344 bytes. VACUUM makes space free for new rows of the same table, and it does not give the file back to the operating system. The next INSERT returned `(0,2)`: a slot that VACUUM freed, on page 0, not on a new page 7. The free space map sent it there.

The lab page is stricter. It has no VACUUM and no index, so it never gives out a slot number a second time. A deleted slot stays dead for the life of the page. `compact` moves the bytes of the live records and keeps each slot number. An insert calls `compact` when the holes make enough room.

Next action: run the box, and write which numbers change before each query."""


def vac_panel(after):
    def draw(s, x, y):
        rows = [("slot 1", "at 8144", "lilac"),
                ("slot 2", "unused" if after else "at 8096, deleted", "stone"),
                ("slot 3", "unused" if after else "at 8048, deleted", "stone"),
                ("slot 4", "at 8096" if after else "at 8000", "acc" if after else "lilac")]
        for k, (t, sub, hue) in enumerate(rows):
            s.card(x + 10 + (k % 2) * 155, y + 6 + (k // 2) * 58, 145, 48, t, hue, sub=sub)
        s.text(x + 160, y + 140, "upper = 752" if after else "upper = 656", "cap")
    return draw


L2 = ("Two versions of the first four slots of page 0. After the DELETE, slots 2 and 3 still point at their rows, marked "
      "deleted, and slot 4 points at byte 8000; upper is 656. After VACUUM, slots 2 and 3 are unused, slot 4 points at byte "
      "8096, and upper is 752.")
V2 = [("After DELETE", vac_panel(False)), ("After VACUUM", vac_panel(True))]
FIG2 = figure(
    "VACUUM moves row 4, and its slot stays 4",
    "The first four slots of page 0 of `ledger`, with the offset of each row.",
    compare(L2, 150, *V2), compare(L2, 150, *V2, wide=False),
    "Run of the box on the test Mac. Your transaction ids are different; the offsets are the same.")

TRY2 = psql("""
DELETE FROM ledger WHERE id IN (2, 3);
SELECT lp, lp_off, lp_flags, lp_len, t_xmin, t_xmax
FROM heap_page_items(get_raw_page('ledger', 0)) WHERE lp <= 4;

VACUUM ledger;
SELECT lower, upper FROM page_header(get_raw_page('ledger', 0));
SELECT lp, lp_off, lp_flags, lp_len, t_xmin, t_xmax
FROM heap_page_items(get_raw_page('ledger', 0)) WHERE lp <= 4;

SELECT pg_relation_size('ledger') AS bytes;
INSERT INTO ledger VALUES (5000, 'acct-x', 1) RETURNING ctid;
""")

# ------------------------------------------------------------------ part 4
S3 = """Count 24 bytes of header and 4 bytes of line pointer for each row, before its data. A row that is wider than about 2 KB goes through TOAST.

Row 1 of `ledger` holds two numbers and a name of 6 letters, and it takes 48 bytes. The figure takes it apart, from the bytes that `heap_page_items` printed on the test Mac:

- The tuple header: 23 bytes of fields in the docs, plus 1 byte of padding, so the data starts at `t_hoff = 24`.
- `id`: 8 bytes.
- `'acct-1'`: 7 bytes, a length byte and 6 letters.
- 1 byte of padding, so that the next 8-byte value starts at a multiple of 8.
- `amount_cents`: 8 bytes.

The header holds `t_xmin`, the transaction that inserted the row, and `t_xmax`, the transaction that deleted it. So half of this row is overhead, and narrow tables pay the most. Count it when you estimate the size of a table.

A row must fit in one page, because a slot points only inside its own page. What happens to a long value? The PostgreSQL 18 docs on TOAST give the rules:

1. TOAST starts when a row is wider than about 2 kB.
2. It compresses the large values first.
3. If the row is still too wide, it moves values to a separate TOAST table, in chunks of about 2,000 bytes. Four chunks fit on a page.
4. The row keeps a pointer of 18 bytes. One value can be up to 1 GB.

On the test Mac, 20,000 letters `A` compressed to 241 bytes and stayed in the row, 269 bytes in all. A string of 12,800 hex digits from `md5` did not compress. It moved out, and its row on the page shrank to 46 bytes. The TOAST table held 6 chunks of 1,996 bytes and one of 824. `SELECT id` does not read those chunks, and `SELECT *` does.

The lab page is stricter: it refuses a record over a quarter of its 4 KB.

A heap keeps rows in no order. So a search for one payment by its id reads each page, until an index points at the address.

Next action: run the box, and write which of the two values stays in the row before you read the sizes."""


def row_wide():
    s = Svg(700, 130, "Row 1 of ledger, 48 bytes: a tuple header of 24 bytes (23 of fields and 1 of padding), id 8 bytes, "
                      "acct-1 7 bytes, 1 byte of padding, amount_cents 8 bytes.")
    parts = [(10, 300, "tuple header", "24 bytes", "acc"), (320, 100, "id", "8 bytes", "lilac"),
             (430, 100, "'acct-1'", "7 bytes", "lilac"), (540, 40, "", "", "stone"), (590, 100, "amount", "8 bytes", "lilac")]
    for x, w, t, sub, hue in parts:
        if t:
            s.card(x, 30, w, 52, t, hue, sub=sub)
        else:
            s.rect(x, 30, w, 52, "card " + hue)
    s.text(350, 18, "row 1 of ledger, 48 bytes", "cap mute")
    s.text(560, 104, "1 byte pad", "cap sm mute")
    s.text(160, 104, "xmin, xmax, ctid, flags", "cap sm mute")
    for x, t in [(10, "0"), (320, "24"), (430, "32"), (590, "40")]:
        s.text(x, 122, t, "cap sm", "start")
    return s.svg()


def row_phone():
    s = Svg(340, 232, "Row 1 of ledger, 48 bytes, from top to bottom: a tuple header of 24 bytes, id 8 bytes, acct-1 7 bytes, "
                      "1 byte of padding, amount_cents 8 bytes.")
    s.text(170, 16, "row 1 of ledger, 48 bytes", "cap mute")
    parts = [("tuple header", "xmin, xmax, ctid, flags", "acc", "24 bytes"), ("id", None, "lilac", "8 bytes"),
             ("'acct-1'", None, "lilac", "7 bytes"), ("padding", None, "stone", "1 byte"), ("amount_cents", None, "lilac", "8 bytes")]
    y = 26
    for t, sub, hue, b in parts:
        h = 46 if sub else 32
        s.card(36, y, 210, h, t, hue, sub=sub)
        s.text(260, y + h / 2 + 4, b, "cap sm", "start")
        y += h + 6
    return s.svg()


FIG3 = figure(
    "Half of row 1 is its header",
    "The 48 bytes of row 1 of `ledger`, with the offset where each part starts.",
    row_wide(), row_phone(),
    "From `t_data` of `heap_page_items` on the test Mac. The 23 bytes of header fields come from the PostgreSQL 18 docs.")

TRY3 = psql(r"""
CREATE TABLE receipts (id int, body text);
INSERT INTO receipts VALUES (1, repeat('A', 20000));
INSERT INTO receipts VALUES (2, (SELECT string_agg(md5(g::text), '') FROM generate_series(1, 400) g));

SELECT id, length(body) AS chars, pg_column_size(body) AS stored_bytes FROM receipts;
SELECT lp, lp_len FROM heap_page_items(get_raw_page('receipts', 0));

SELECT reltoastrelid::regclass AS toast FROM pg_class WHERE relname = 'receipts' \gset
SELECT chunk_seq, length(chunk_data) AS bytes FROM :toast ORDER BY chunk_seq;
""")

SOL = f"{lab}/solution/kotlin/sfz/store/l02/SlottedPage.kt"


def solution_part(name_start, name_end):
    src = read(SOL)
    a = src.index(name_start)
    b = src.index(name_end, a)
    return src[a:b]


# ------------------------------------------------------------------ the record
L = {
 "id": "store-02",
 "format": 2,
 "title": "Pages, tuples and heap files",
 "minutes": 60,
 "goal": "By the end, you can read one PostgreSQL page byte by byte, and say why a page keeps rows behind slot numbers that never change. You can also build a slotted page that inserts, deletes and compacts.",
 "before": [
  {"id": "store-01", "idea": "The log store appends each change, keeps each key in RAM, and never changes a byte in place."},
  {"id": "os-09", "idea": "The kernel moves file data between the drive and the page cache in whole pages, not in single bytes."}
 ],
 "warmup": {
  "q": "Row 4 of a PostgreSQL table is at `(0,4)`: page 0, slot 4. You delete the rows in slots 2 and 3 of the same page, and run `VACUUM`. What is the address of row 4 now?",
  "options": ["`(0,2)`, because the later rows move up into the gap",
              "Still `(0,4)`, although its bytes move inside the page",
              "An address on a new page, because VACUUM moves rows off pages with holes",
              "A new address on each page, because VACUUM writes the table again"],
  "answer": 1,
  "why": "On the test Mac, VACUUM moved row 4 from byte 8,000 to byte 8,096 of page 0, and the row stayed in slot 4. An index stores `(page, slot)`, so the slot number must not change while the row lives. `VACUUM FULL` writes a new file; plain VACUUM does not."
 },
 "sections": [
  {"h": "A table is a file of 8 KB pages", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Database file layout", "url": PG + "storage-file-layout.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Free space map", "url": PG + "storage-fsm.html", "kind": "docs"}],
   "try": {"title": "Find the pages of a table", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Write how many 8 KB pages you expect for 1,000 rows of three small columns. Then run the box."],
    "code": TRY0,
    "expect": "Seven pages: 157 rows on each of pages 0 to 5, and 58 on page 6.\n\n```text\n       file       | bytes\n------------------+-------\n base/16384/17602 | 57344\n\n  ctid   | id  | account | amount_cents\n---------+-----+---------+--------------\n (0,1)   |   1 | acct-1  |          100\n (0,2)   |   2 | acct-2  |          200\n (0,157) | 157 | acct-7  |        15700\n (1,1)   | 158 | acct-8  |        15800\n```\n\n`ls -l` shows the same 57,344 bytes. Your file number is different."}},
  {"h": "The slotted page", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Database page layout", "url": PG + "storage-page-layout.html", "kind": "docs"},
            {"title": "PostgreSQL 18: pageinspect", "url": PG + "pageinspect.html", "kind": "docs"}],
   "try": {"title": "Read page 0 with pageinspect", "minutes": 4,
    "steps": ["In the same psql session, write the `lower` and `upper` that you expect for page 0.",
              "Run the two queries of the box. The extension pageinspect is on in the database of the course."],
    "code": TRY1,
    "expect": "```text\n lower | upper | special | pagesize\n-------+-------+---------+----------\n   652 |   656 |    8192 |     8192\n\n lp  | lp_off | lp_flags | lp_len | t_hoff\n-----+--------+----------+--------+--------\n   1 |   8144 |        1 |     48 |     24\n   2 |   8096 |        1 |     48 |     24\n   3 |   8048 |        1 |     48 |     24\n 156 |    704 |        1 |     48 |     24\n 157 |    656 |        1 |     48 |     24\n```\n\n`lower` is 24 + 157 × 4 = 652. Row 1 is at the end of the page, and each next row is 48 bytes lower, until row 157 starts at 656. `special = 8192` means no special area. `lp_flags = 1` is a slot in normal use."}},
  {"h": "A delete marks, VACUUM frees", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Routine vacuuming", "url": PG + "routine-vacuuming.html", "kind": "docs"}],
   "try": {"title": "Watch VACUUM compact a page", "minutes": 5,
    "steps": ["Run the DELETE and the first SELECT. Write what changes on rows 2 and 3.",
              "Run `VACUUM` and the next two queries. Find the new offset of row 4.",
              "Run the last two lines, and read the file size and the ctid of the new row."],
    "code": TRY2,
    "expect": "After the DELETE, rows 2 and 3 change only in `t_xmax`:\n\n```text\n lp | lp_off | lp_flags | lp_len | t_xmin | t_xmax\n----+--------+----------+--------+--------+--------\n  1 |   8144 |        1 |     48 |    857 |      0\n  2 |   8096 |        1 |     48 |    857 |    858\n  3 |   8048 |        1 |     48 |    857 |    858\n  4 |   8000 |        1 |     48 |    857 |      0\n```\n\nAfter VACUUM, `upper` is 752, slots 2 and 3 are unused, and row 4 moved:\n\n```text\n lp | lp_off | lp_flags | lp_len | t_xmin | t_xmax\n----+--------+----------+--------+--------+--------\n  1 |   8144 |        1 |     48 |    857 |      0\n  2 |      0 |        0 |      0 |        |\n  3 |      0 |        0 |      0 |        |\n  4 |   8096 |        1 |     48 |    857 |      0\n```\n\nThe file is still 57,344 bytes, and the new row is `(0,2)`. Your transaction ids are different."}},
  {"h": "What a row costs, and TOAST", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: TOAST", "url": PG + "storage-toast.html", "kind": "docs"}],
   "try": {"title": "Push a value out to TOAST", "minutes": 4,
    "steps": ["Run the CREATE and the two INSERTs of the box.",
              "Write which value stays in the row, then run the next two queries.",
              "Run the last two lines, and read the chunks of the TOAST table.",
              "When you finish the lesson, run `docker compose -f env/postgres.yml down -v`."],
    "code": TRY3,
    "expect": "```text\n id | chars | stored_bytes\n----+-------+--------------\n  1 | 20000 |          241\n  2 | 12800 |        12800\n\n lp | lp_len\n----+--------\n  1 |    269\n  2 |     46\n```\n\nRow 1 is compressed and stays in the page. Row 2 is a 46-byte row with an 18-byte pointer. The TOAST table holds chunks 0 to 5 of 1,996 bytes and chunk 6 of 824 bytes: 12,800 bytes in all."}}
 ],
 "analogy": "Picture one level of a car park with a numbered board at the entrance. Line 4 of the board says in which space car 4 stands. When two cars leave, staff move the others closer together and correct the board, but line 4 is still line 4. A driver with the ticket \"level 0, line 4\" still finds the car. The level is the page, the board is the slot array, each car is a row, and the ticket is the ctid.\n\nThe picture breaks on space. The board at the entrance takes no room from the cars. On a page, the slots and the rows grow toward each other in the same 8 KB.",
 "in_your_world": "You meet the page each time you size a table. Each row pays 24 bytes of header and 4 bytes of line pointer. So a row of two `int` columns pays 28 bytes for 8 bytes of data. You meet TOAST when a JSON or text column holds a full API reply. `SELECT *` reads the chunks, and a list of named columns can skip them. And a table that does not shrink after a large DELETE is normal: VACUUM keeps the space for new rows.",
 "mistake": "The usual mistake is to expect the file to shrink after a DELETE and a VACUUM. On the test Mac the file stayed at 57,344 bytes. VACUUM frees space inside the file for new rows of the same table. If you need the disk back, `VACUUM FULL` writes a new file. The PostgreSQL docs say that it holds an `ACCESS EXCLUSIVE` lock on the table for the full run.",
 "compare": {
  "title": "A PostgreSQL heap page and the lab page",
  "head": ["", "PostgreSQL heap page", "Lab page (`SlottedPage.kt`)"],
  "rows": [["Size", "8,192 bytes", "4,096 bytes"],
           ["Header", "24 bytes, with `pd_lower` and `pd_upper`", "4 bytes, with `lower` and `upper`"],
           ["Slot", "4-byte line pointer: offset, flags, length", "4 bytes: offset and length; length 0 is dead"],
           ["Free a slot", "VACUUM marks it unused, and a new row can take it", "Never: a dead slot stays dead"],
           ["Largest row", "TOAST keeps a row under about 2 kB", "A record over 1,024 bytes is refused"]],
  "note": "Both pages keep the slots at the front and the rows at the back, and both keep the slot number of a live row. The lab page is stricter, because it has no VACUUM to make sure that no index still points at a dead slot."
 },
 "worked": {
  "title": "Read the state of a page from its header",
  "steps": [
   {"say": "`page_header` says `lower = 652` and `upper = 656` for a table page of 8 KB. Count the line pointers: they run from the end of the 24-byte header to `lower`, 4 bytes each.", "lang": "text",
    "code": "slots = (lower - 24) / 4 = (652 - 24) / 4 = 157"},
   {"say": "The free space is the gap between the two offsets.", "lang": "text",
    "code": "free = upper - lower = 656 - 652 = 4 bytes"},
   {"say": "The rows fill the page from `upper` to the end, because the special area is empty (`special = 8192`). Divide by the number of slots.", "lang": "text",
    "code": "row bytes = 8192 - upper = 7536\nper row   = 7536 / 157 = 48 bytes"},
   {"say": "One more row of 48 bytes needs a new line pointer too, so 52 bytes. Only 4 are free, so the page is full, and the free space map sends the next insert to another page.", "lang": "text",
    "code": "need = 48 + 4 = 52 > free = 4   ->  page full"}
  ]
 },
 "lab": {
  "title": "Build a slotted page",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l02/SlottedPage.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 failed.",
   "Read `SlottedPage.kt`. Use the done helpers `lower`, `upper`, `slotOffset`, `slotLength` and `setSlot`.",
   "Write `freeSpace` and `get`. A slot with length 0 is dead.",
   "Write `insert` and `delete`: a new record goes below `upper`, and its slot goes at `slotCount()`.",
   "Write `compact`, and call it from `insert` when the holes make room. Run the tests until all 10 pass."
  ],
  "hints": [
   "Free space after a compaction is `PAGE_SIZE - lower - (sum of live record lengths)`. Compare it with `record.size + SLOT_SIZE`.",
   "In `compact`, move the live records from the highest offset down. Each one then moves only into free space, and `System.arraycopy` is safe when the source and the target overlap.",
   "The layout test reads the raw bytes: `lower` at offset 0, `upper` at offset 2, slot 0 at offset 4. The first record must end at byte 4096."
  ],
  "done_when": "All 10 tests in `SlottedPageTest` pass."
 },
 "drill": {
  "title": "Write insert and compact from memory",
  "minutes": 5,
  "prompt": "Close the lab. Use the helpers of the page and a `liveBytes` of your own. Write `insert` (with a compaction when the holes help) and `compact`. Then answer: does a record keep its slot number through `compact`?",
  "answer": {"lang": "kotlin", "src": solution_part("    fun insert(", "    fun get(") + solution_part("    fun compact()", "    fun freeSpace") + solution_part("    private fun liveBytes", "\n\n")}
 },
 "recap": [
  "A PostgreSQL table is a heap: a file of 8 KB pages, and the free space map sends each insert to a page with room.",
  "A slotted page keeps its line pointers at the front and its rows at the back, with the free space between `pd_lower` and `pd_upper`.",
  "A DELETE sets `t_xmax`, and VACUUM frees the slot and compacts the page, while row 4 keeps its slot and the file keeps its size.",
  "Each row costs a 24-byte header and a 4-byte line pointer, and TOAST shrinks or moves out the values of a wide row."
 ],
 "quiz": [
  {"q": "Each row of a table is 120 bytes with its 24-byte header. About how many rows fit on one 8 KB PostgreSQL page?",
   "options": ["68", "65", "85", "64"],
   "answer": 1,
   "why": "The page has a 24-byte header. Each row needs its 120 bytes and a 4-byte line pointer. (8192 - 24) / 124 = 65.9, so 65 rows fit. 68 forgets the line pointers. 85 counts only the 96 bytes of column data."},
  {"q": "An index entry points at (page 12, slot 7). VACUUM compacts page 12, and the row of slot 7 moves 300 bytes. What occurs at the next lookup through the index?",
   "options": ["The lookup fails until the index is built again", "VACUUM wrote the new byte offset into the index entry",
               "The lookup reads slot 7, which holds the new offset, and finds the row", "The lookup follows a note to a new page"],
   "answer": 2,
   "why": "An index stores (page, slot), never a byte offset. The compaction moves the bytes and writes the new offset into the slot, so the same index entry still works. That extra step through the slot is the reason for slotted pages."},
  {"q": "Your lab page has 36 bytes of free space in one gap, and 300 bytes in holes of deleted records. What does `insert` do with a record of 250 bytes?",
   "options": ["Return null, because only 36 bytes are free", "Put the record into the largest hole",
               "Take the slot of a deleted record", "Compact the page, then insert into the gap of 336 bytes"],
   "answer": 3,
   "why": "The record needs 254 bytes with its slot. After the compaction, the gap is 36 + 300 = 336 bytes, so it fits. A record cannot be split across holes, and the lab never gives out a dead slot number again."},
  {"q": "Each row of a payments table keeps the reply of the bank as `text`, about 50 KB that does not compress. What does the row on the page hold for that column?",
   "options": ["A pointer of 18 bytes to chunks in the TOAST table", "The full 50 KB, across seven pages in a row",
               "Nothing, because PostgreSQL refuses the row", "The first 2 KB, and the rest in the WAL"],
   "answer": 0,
   "why": "A row must fit in one page. TOAST compresses wide values. If the row is still over about 2 kB, TOAST moves them to chunks of about 2,000 bytes and leaves an 18-byte pointer. On the test Mac, the row with 12,800 hex digits was 46 bytes on the page."},
  {"q": "A Bitcask-style store keeps the newest offset of each key in a hash map in RAM. Why does a PostgreSQL index store `(page, slot)` and not a byte offset?",
   "options": ["A byte offset needs more bytes than a page number", "The page can move the bytes of a row, and the slot number stays",
               "PostgreSQL never moves a row inside a page", "The index must read the page header first in any case"],
   "answer": 1,
   "why": "In the log store, a record never moves, so an offset stays good until a merge. A heap page moves row bytes when it compacts, so a byte offset in an index can point into the middle of another row. The slot adds one step and keeps the address stable.",
   "from": "store-01"}
 ],
 "terms": [
  {"term": "Page", "plain": "The fixed-size block (8 KB in PostgreSQL) that a database reads, writes and caches as one piece."},
  {"term": "Heap file", "plain": "A table file whose rows sit on any page with room, in no order."},
  {"term": "Slotted page", "plain": "A page with an array of slots at the front that point at rows of any length at the back."},
  {"term": "Line pointer", "plain": "The 4-byte slot of PostgreSQL: where the row starts, its length and its state."},
  {"term": "ctid", "plain": "The address of a PostgreSQL row: (page, line pointer number)."},
  {"term": "Free space map", "plain": "A side file with one byte for each page, which tells an insert where room is."},
  {"term": "VACUUM", "plain": "The cleanup command that frees the slots of dead rows and makes their space free inside the file."},
  {"term": "TOAST", "plain": "The way PostgreSQL keeps large values compressed, or out of the row in a separate table."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why a PostgreSQL page keeps an array of line pointers, and does not pack the rows one after another. Explain it, and say what breaks if VACUUM gave the rows new numbers after it compacts a page.",
  "answer": "Rows have different lengths, so you cannot find row 4 from a fixed row size. The line pointer array gives each row a slot of fixed size with its offset and length. An index stores (page, slot), never a byte offset. So the page can move row bytes, for example when VACUUM closes the holes of deleted rows, if it writes the new offset into the slot. If VACUUM gave the rows new numbers, each index entry for that page would point at the wrong row or at nothing, and the database would have to write its indexes again after each compaction."
 },
 "deeper": {
  "minutes": 10,
  "body": "In the box you saw two states of `lp_flags`: 0 (unused) and 1 (normal). The PostgreSQL docs on HOT give a third state, the redirect. It comes with HOT updates (heap-only tuples). An UPDATE that changes no indexed column, with a new version that fits on the same page, adds no index entries. Later, the old line pointer becomes a redirect to the newer version.\n\nThe setting `fillfactor` keeps part of each page free for such updates. A table whose rows change all the time, such as a balance row for each account, can keep 20% free with `WITH (fillfactor = 80)`. You pay disk space for fewer index writes. The docs on HOT describe it.\n\nSQLite also uses slotted pages, but it keeps its cell pointers in key order, because each page is one node of a B-tree. So SQLite finds a row by its key, not by a fixed slot number. The lesson on B+trees builds such a page."
 },
 "sources": [
  {"title": "PostgreSQL 18: Database page layout", "url": PG + "storage-page-layout.html"},
  {"title": "PostgreSQL 18: Database file layout", "url": PG + "storage-file-layout.html"},
  {"title": "PostgreSQL 18: Heap-only tuples (HOT)", "url": PG + "storage-hot.html"},
  {"title": "PostgreSQL 18: TOAST", "url": PG + "storage-toast.html"},
  {"title": "SQLite database file format", "url": "https://www.sqlite.org/fileformat2.html"}
 ]
}

for s in L["sections"]:
    assert len(s["h"]) <= 40, s["h"]
    assert len(s["figure"]["title"]) <= 48, s["figure"]["title"]
    if "try" in s:
        assert len(s["try"]["title"]) <= 40, s["try"]["title"]
print("words", sum(len(s["body"].split()) for s in L["sections"]), [len(s["body"].split()) for s in L["sections"]])
# the stage: the lesson in steps, at the top of the page (brief/gen/store02_stage.py)
from store02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
