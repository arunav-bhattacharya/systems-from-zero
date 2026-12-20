"""Lesson store-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store04.py

The running example: a `payments` table of 1,000,000 rows in PostgreSQL 18 with a B-tree on `id`, and the toy B+tree of
order 4 of the lab (labs/internals/src/main/kotlin/sfz/store/l04/BPlusTree.kt). Each number and each output in the text
comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs are listed in
brief/retrofit/store-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, tw, bars, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
PG = "https://www.postgresql.org/docs/18/"
SRC = "https://github.com/postgres/postgres/blob/REL_18_STABLE/src/"
README = SRC + "backend/access/nbtree/README"


def psql(src):
    return {"lang": "postgresql", "title": "psql", "src": src.strip() + "\n"}


def tree(s, x0, y0, width, levels, cls="lbl", rowh=64, h=34, gap=6):
    """Draw a tree. levels: rows from the root down; each node is (label, [child indexes in the next row], hue).
    The leaves are spread over `width`, and each parent sits over the middle of its children."""
    need = lambda t: tw(t, cls) + 14
    leaves = levels[-1]
    ws = [max(need(n[0]), 0) for n in leaves]
    free = (width - sum(ws)) / max(1, len(ws) - 1) if len(ws) > 1 else 0
    assert free >= gap, f"leaves do not fit: {free:.0f}"
    xs, x = [], x0 + (0 if len(ws) > 1 else (width - ws[0]) / 2)
    for w in ws:
        xs.append(x + w / 2)
        x += w + free
    centres = [xs]
    for row in reversed(levels[:-1]):
        below = centres[0]
        centres.insert(0, [sum(below[c] for c in n[1]) / len(n[1]) for n in row])
    for d, row in enumerate(levels):
        y = y0 + d * rowh
        for i, (t, kids, hue) in enumerate(row):
            w = need(t)
            cx = centres[d][i]
            for c in kids:
                s.line(cx, y + h, centres[d + 1][c], y + rowh, "ln")
            s.card(cx - w / 2, y, w, h, t, hue, cls=cls)
    return s


# The toy tree of order 4 after the insert of 100 (the end of the video "btree-split").
def after_levels(acc_leaf=None):
    L = ["10 20", "30 40", "50 60", "70 80", "90 100"]
    return [[("70", [0, 1], "")],
            [("30 50", [0, 1, 2], ""), ("90", [3, 4], "")],
            [(t, [], "acc" if i == acc_leaf else "lilac") for i, t in enumerate(L)]]


# ------------------------------------------------------------------ part 1
S0 = """Keep the keys in a tree of pages, each page with hundreds of keys. Then a lookup reads one page for each level, and three levels cover a million rows.

On the test Mac, `payments` has 1,000,000 rows in 6,400 pages of 8 KB. The table is a heap, as in the lesson on pages: a new row goes where there is room, in no order. So without an index, PostgreSQL finds payment 424242 one way only. It reads each page and checks each row. In the box, that took 22 to 24 ms in four runs. At 2,000 lookups a second, that is about 48 seconds of reading for each second.

An index takes a key and says where the row is. The log store of the first store lesson kept its index as a hash map in memory. That needs each key in RAM, and a hash map has no order, so it cannot find "payments 1,000 to 1,999".

Two simple ideas fail on disk:

1. A sorted file of keys finds a key with a binary search, about 12 page reads at different places. One insert in the middle moves each key after it, half the file.
2. A binary search tree has one key in each node. A million keys need 20 levels, so 20 page reads, and each 8 KB page holds one key.

The fix is a node that is a full page, with hundreds of keys. Each step down divides the search by hundreds, not by 2. That is the B-tree. Its variant, the B+tree, is the index type `btree` of PostgreSQL.

The figure shows a toy tree with at most 3 keys in a node. The top node is the root, and the bottom nodes are the leaves.

With the primary key, the same lookup read 4 pages: three index pages and the table page. The second run found the 4 pages in the buffer pool, in 0.005 ms. The top of the index is 11 pages, and each lookup goes through them, so their usage counts stay high.

Next action: run the box, and write the number of pages that you expect each EXPLAIN to read."""


def fig0(wide):
    s = Svg(700 if wide else 340, 196,
            "A toy B+tree of three levels: root 70; internal nodes 30 50 and 90; leaves 10 20, 30 40, 50 60, 70 80 and 90 100. "
            "A search for 60 goes left at the root, to the third child of 30 50, and finds 60 in the leaf 50 60.")
    tree(s, 20 if wide else 8, 8, 660 if wide else 324, after_levels(2), "lbl" if wide else "sm")
    s.text(350 if wide else 170, 190, "find 60: 60 < 70, then 60 ≥ 50, then the leaf" if wide else "60 < 70, 60 ≥ 50, leaf", "cap")
    return s.svg()


FIG0 = figure(
    "A lookup reads one page for each level",
    "A toy B+tree with at most 3 keys in a node. Each box is one page.",
    fig0(True), fig0(False),
    "The tree of the lab after 10 inserts. A real page holds hundreds of keys.")

TRY0 = psql("""
CREATE TABLE payments AS
  SELECT g AS id, 'card-' || (g % 5000) AS card, (g % 997) * 100 AS amount_cents
  FROM generate_series(1, 1000000) g;
VACUUM ANALYZE payments;
SELECT pg_relation_size('payments') / 8192 AS heap_pages;
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM payments WHERE id = 424242;

ALTER TABLE payments ADD PRIMARY KEY (id);
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM payments WHERE id = 424242;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM payments WHERE id = 424242;
SELECT pg_relation_size('payments_pkey') / 8192 AS index_pages;
""")

# ------------------------------------------------------------------ part 2
S1 = """Put only signposts in the upper nodes and each key with its value in the leaves. Then the upper levels are small, and a range is one walk along the bottom.

A tree of this kind has two kinds of node:

- A leaf is a node on the bottom level. It holds keys and values in key order. In a PostgreSQL index the value is the ctid of the row: its page and slot in the table. Each leaf also has the page number of its right neighbour.
- An internal node is each node above the leaves. It holds separator keys and the page numbers of its children. With n separators it has n + 1 children.

The node `30 50` of the figure sends keys under 30 to its first child. Keys 30 to 49 go to its second child, and 50 or more to its third.

The original B-tree also kept values in internal nodes. The B+tree moves each value to the leaves. So more keys fit in an internal page, the tree is shorter, and the linked leaves give each key in order.

How many keys fit in a real leaf? The box reads page 1 of `payments_pkey` with pageinspect. Each entry was 16 bytes (`itemlen`), plus a line pointer of 4 bytes. The page header ended at byte 24, and the special space started at byte 8,176. So (8,192 − 24 − 16) / 20 gives 407 entries. That number of children is the fanout.

The build filled leaf 1 with 367 entries, not 407. `CREATE INDEX` fills leaves to 90%, the default `fillfactor` in `nbtree.h`. The full index had 2,733 leaves, 10 internal pages with 274 children each, and one root: three levels.

The first entry of leaf 1 was 367, the first key of leaf 2. That is the high key, an upper limit for the keys of the page. The nbtree README says that it comes from Lehman and Yao. Another backend can split a page while a search goes down to it. The search sees that its key is above the high key, and it follows the right link.

Next action: run the box, and find the high key in the output."""


def page_wide():
    s = Svg(700, 120, "Leaf page 1 of payments_pkey, 8,192 bytes: a header of 24 bytes, a line pointer of 4 bytes for each entry, "
            "free space, the entries of 16 bytes each, and a special space of 16 bytes with the links to the neighbours.")
    parts = [(10, 70, "header", "24 B", "stone"), (84, 150, "line pointers", "4 B each", "butter"),
             (238, 120, "free space", "", ""), (362, 222, "index entries", "16 B each: key and ctid", "acc"),
             (588, 102, "special", "16 B, links", "stone")]
    for x, w, t, sub, hue in parts:
        s.card(x, 10, w, 56, t, hue, sub=sub or None)
    for x, t in ((10, "0"), (84, "24"), (362, "upper"), (588, "8,176")):
        s.text(x, 86, t, "cap mute", "start")
    s.text(350, 110, "(8,192 − 24 − 16) / (16 + 4) = 407 entries at most", "cap")
    return s.svg()


def page_phone():
    s = Svg(340, 300, "Leaf page 1 of payments_pkey from top to bottom: a 24-byte header, a line pointer of 4 bytes for each "
            "entry, free space, index entries of 16 bytes each, and a 16-byte special space with the links.")
    parts = [("header", "24 B, at byte 0", "stone"), ("line pointers", "4 B each", "butter"), ("free space", None, ""),
             ("index entries", "16 B each: key and ctid", "acc"), ("special", "16 B at byte 8,176: links", "stone")]
    for i, (t, sub, hue) in enumerate(parts):
        s.card(20, 6 + i * 52, 300, 46, t, hue, sub=sub)
    s.text(170, 288, "8,152 / 20 = 407 entries at most", "cap")
    return s.svg()


FIG1 = figure(
    "407 entries of 20 bytes fill one 8 KB leaf",
    "The parts of leaf page 1 of `payments_pkey`, from byte 0 to byte 8,192. Not to scale.",
    page_wide(), page_phone(),
    "From `page_header` and `bt_page_items` on the test Mac: lower 1,492, upper 2,304, special 8,176, itemlen 16.")

TRY1 = psql("""
SELECT root, level FROM bt_metap('payments_pkey');

SELECT itemoffset, ctid, data
FROM bt_page_items('payments_pkey', (SELECT root FROM bt_metap('payments_pkey')))
LIMIT 3;

SELECT blkno, type, live_items, free_size, btpo_next FROM bt_page_stats('payments_pkey', 1);
SELECT itemoffset, ctid, data FROM bt_page_items('payments_pkey', 1) LIMIT 3;

SELECT type, count(*) AS pages, round(avg(live_items)) AS avg_items
FROM bt_multi_page_stats('payments_pkey', 1, -1) GROUP BY type ORDER BY type;
""")

# ------------------------------------------------------------------ part 3 (the video "btree-split" sits here)
S2 = """When a leaf is full, split it: move the upper half to a new leaf on its right, and add a separator to the parent. When the root splits, put a new root above it. That is the only way the tree gets taller.

An insert starts as a search. Go down to the leaf where the key belongs, and add the key in order. Mostly it fits, and one page changes.

When the leaf is full, a larger page is not possible, because pages have a fixed size. An overflow page chained to the leaf makes the next searches read the chain page by page. So the tree splits:

1. A new leaf takes the upper half of the keys, and the two leaves are linked.
2. The parent gets the page number of the new leaf and a separator: the first key of the new leaf. The key is copied up, and it stays in the leaf, because the leaves hold each key.
3. If the parent is full too, it splits the same way, with one difference. Its middle key is pushed up and leaves both halves, because an internal key is only a signpost.
4. When the root splits, a new root with one key goes above it.

The tree grows only at the top, so each leaf is at the same depth, and each search reads the same number of pages.

On the test Mac, 407 keys fit in one leaf, which was also the root. Key 408 split it. The new root was page 3, and the tree had two levels.\n\nLeaf 1 kept 367 entries and leaf 2 got 42. Why so uneven? The `nbtsplitloc.c` source says that when the rightmost page splits, PostgreSQL leaves the left page `fillfactor`% full, 90%. Keys that only grow land on that page again and again.

So the kind of key decides how full the pages are. Keys from `uuidv7()` start with the time, and 200,000 of them gave 767 leaf pages at 90% full. With random keys from `gen_random_uuid()`, three runs gave 993 to 1,055 leaf pages at 65% to 70% full. A split also writes three pages: the old leaf, the new leaf and the parent.

Next action: run the box, and write the two counts of leaf pages that you expect."""


def split_panel(after):
    def draw(s, x, y):
        if after:
            tree(s, x + 2, y + 4, 316, after_levels(4), "sm", rowh=56, h=30)
        else:
            tree(s, x + 2, y + 60, 316, [[("30 50 70", [0, 1, 2, 3], "")],
                                         [("10 20", [], "lilac"), ("30 40", [], "lilac"), ("50 60", [], "lilac"),
                                          ("70 80 90", [], "lilac")]], "sm", rowh=56, h=30)
    return draw


L2 = ("Two versions of the toy tree. Before: root 30 50 70 and four leaves, the last one 70 80 90 full. After the insert of "
      "100: the leaf split into 70 80 and 90 100, the root split, and a new root 70 sits above the internal nodes 30 50 and 90.")
V2 = [("Before insert(100)", split_panel(False)), ("After: three levels", split_panel(True))]
FIG2 = figure(
    "A root split adds a level at the top",
    "The toy tree before and after the insert of 100. A node holds at most 3 keys.",
    compare(L2, 150, *V2), compare(L2, 150, *V2, wide=False),
    "The leaf copied 90 up; the old root pushed 70 up into the new root. The rules of the lab tests.")

TRY2 = psql("""
CREATE TABLE auths (id int PRIMARY KEY);
INSERT INTO auths SELECT generate_series(1, 407);
SELECT root, level, pg_relation_size('auths_pkey') / 8192 AS pages FROM bt_metap('auths_pkey');

INSERT INTO auths VALUES (408);
SELECT root, level, pg_relation_size('auths_pkey') / 8192 AS pages FROM bt_metap('auths_pkey');
SELECT blkno, type, live_items, btpo_prev, btpo_next FROM bt_multi_page_stats('auths_pkey', 1, -1);
SELECT itemoffset, ctid, data FROM bt_page_items('auths_pkey', 3);

CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE TABLE ids_v7 (id uuid PRIMARY KEY);
CREATE TABLE ids_v4 (id uuid PRIMARY KEY);
INSERT INTO ids_v7 SELECT uuidv7() FROM generate_series(1, 200000);
INSERT INTO ids_v4 SELECT gen_random_uuid() FROM generate_series(1, 200000);
SELECT 'ids_v7' AS t, leaf_pages, avg_leaf_density FROM pgstatindex('ids_v7_pkey')
UNION ALL
SELECT 'ids_v4', leaf_pages, avg_leaf_density FROM pgstatindex('ids_v4_pkey');
""")

# ------------------------------------------------------------------ part 4
S3 = """For a range, walk down once and then along the leaves. For an index on two columns, put the columns of exact matches first and the range column last.

`WHERE id BETWEEN 1000 AND 1999` goes down to the leaf that holds 1,000, three page reads. Then it reads along that leaf and follows the right link, until a key is above 1,999. On the test Mac it read 13 pages: 6 index pages, and 7 table pages for the 1,000 rows. A thousand single lookups each read 3 index pages.

An index on two columns sorts by the first column, and by the second inside each value of the first. The box makes `settlements` with `region` (0 to 3) and `batch_id`, and an index on `(region, batch_id)`:

1. `WHERE region = 2 AND batch_id = 7700` is one walk down. It read 4 pages.
2. `WHERE batch_id = 7700` alone has its entries in four places, one in each region.
3. PostgreSQL 18 answered it with a skip scan: one search for each region, as if you asked for `region = 0`, then `region = 1`. It read 22 pages, with `Index Searches: 6`.
4. With index scans turned off, the same query read each of the 5,440 table pages.

The PostgreSQL 18 docs say that a skip scan pays when the first column has few values. With many values, the planner reads the table.

The docs also give the rule. Exact matches on the leading columns limit the part of the index that is read. So does a range on the first column with no exact match. For "the payments of shop 42 since 1 November", the index `(merchant_id, created_at)` keeps the entries of shop 42 side by side, in time order. With `(created_at, merchant_id)`, they are spread among the entries of each other shop.

What does a leaf point at? In PostgreSQL each index stores ctids, and the row is in the heap. The MySQL 8.4 docs say that each InnoDB table has a clustered index that stores the rows, usually the primary key. Each record of a secondary index holds the primary key of the row, so a lookup through it walks down two trees.

Next action: run the box, and compare the pages of the two queries on `settlements`."""

SKIP_ROWS = [("read the table", 5440, "5,440 pages", "stone"),
             ("skip scan, batch_id only", 22, "22 pages", "lilac"),
             ("region and batch_id", 4, "4 pages", "lilac")]
FIG3 = figure(
    "A skip scan reads 22 pages, not 5,440",
    "Pages read to find `batch_id = 7700` in `settlements`, with an index on `(region, batch_id)`.",
    bars(SKIP_ROWS, 5440, "Bar chart: reading the table took 5,440 pages; the skip scan on batch_id alone took 22 pages; the "
         "search on region and batch_id took 4 pages.", 1),
    bars(SKIP_ROWS, 5440, "Bar chart: table 5,440 pages; skip scan 22 pages; region and batch_id 4 pages.", 1, wide=False),
    "Run of the box on the test Mac, PostgreSQL 18.7. The table read is with index scans turned off.")

TRY3 = psql("""
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM payments WHERE id BETWEEN 1000 AND 1999;

CREATE TABLE settlements AS
  SELECT g AS id, g % 4 AS region, g / 4 AS batch_id, (g % 997) * 100 AS amount_cents
  FROM generate_series(1, 1000000) g;
CREATE INDEX settlements_region_batch ON settlements (region, batch_id);
VACUUM ANALYZE settlements;

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT region, batch_id FROM settlements WHERE batch_id = 7700;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT region, batch_id FROM settlements WHERE region = 2 AND batch_id = 7700;
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT region, batch_id FROM settlements WHERE batch_id = 7700;
""")

# ------------------------------------------------------------------ part 5
S4 = """To change a page and never overwrite it, write a changed copy of each page from the leaf up to a new root. Then one small write of a meta page makes the new tree the database.

A split writes three pages in place. The power can fail between two of those writes. Then the file holds half a split, such as a parent that points at a page that was never written. PostgreSQL protects against that with a log written before the pages, the subject of the lesson on write-ahead logging. A second answer is never to overwrite a page that the current tree uses.

LMDB, a small key-value library, works that way. Its header file `lmdb.h` says that data pages use copy-on-write, so no active data page is ever overwritten. A change goes like this:

1. Write a changed copy of the leaf to a free page.
2. The parent must point at the copy, so write a copy of the parent. Go on up to a new root.
3. Each page that the change did not touch is shared by the old tree and the new one.
4. Write the new root into a meta page. The source `mdb.c` keeps two meta pages, 0 and 1, and transaction N writes meta page N % 2.

Until that last write, the old root is the database. `lmdb.h` says that this removes the need for any special recovery after a crash.

The old tree stays whole, so it is a free snapshot. A reader that started before the commit walks the old root. The header says that writers do not block readers and readers do not block writers.

The price is in writes. A change of one row writes a copy of each page on its path, one page for each level. An in-place B+tree writes one leaf and a small log record. And `lmdb.h` says that only one write transaction can be active at a time. That suits a store that mostly reads, such as settings on one machine. A payments table with thousands of writers needs the in-place tree and its log.

Next action: trace the figure, and count the pages that the insert of 75 writes."""


def cow(wide):
    W = 700 if wide else 340
    s = Svg(W, 216, "Adding 75 to a copy-on-write tree. The meta page names root v2. Root v1 points at node 90 and leaf 70 80, the "
            "old path. Root v2 points at a new node 90 and a new leaf 70 75 80. The node 30 50 with its leaves and the leaf "
            "90 100 are shared by the two trees.")
    c = (lambda a, b: a if wide else b)
    cls = c("lbl", "sm")
    xs = [c(110, 50), c(350, 170), c(590, 290)]
    meta_w, node_w, wide_w = c(220, 120), c(110, 70), c(200, 100)
    s.card(xs[1] - meta_w / 2, 4, meta_w, 34, c("meta page: root v2", "meta: root v2"), "acc", cls=cls)
    roots = [(c(230, 108), "root v1", "stone"), (c(470, 232), "root v2", "mint")]
    for x, t, hue in roots:
        s.line(x, c(84, 84), xs[1], 112, "ln")
    s.line(roots[0][0], 84, xs[0], 112, "ln")
    s.line(roots[1][0], 84, xs[2], 112, "ln")
    s.line(xs[1] + c(40, 16), 38, roots[1][0], 50, "ln", True)
    for x, t, hue in roots:
        s.card(x - node_w / 2, 50, node_w, 34, t, hue, cls=cls)
    s.line(xs[0], 146, xs[0], 180, "ln")
    s.line(xs[0], 146, xs[1], 180, "ln")
    s.line(xs[2], 146, xs[1], 180, "ln")
    s.line(xs[2], 146, xs[2], 180, "ln")
    s.card(xs[0] - node_w / 2, 112, node_w, 34, "90", "stone", cls=cls)
    s.card(xs[1] - wide_w / 2, 112, wide_w, 34, c("30 50, shared", "30 50"), "lilac", cls=cls)
    s.card(xs[2] - node_w / 2, 112, node_w, 34, "90", "mint", cls=cls)
    s.card(xs[0] - node_w / 2, 180, node_w, 34, "70 80", "stone", cls=cls)
    s.card(xs[1] - wide_w / 2, 180, wide_w, 34, c("90 100, shared", "90 100"), "lilac", cls=cls)
    s.card(xs[2] - c(55, 38), 180, c(110, 76), 34, "70 75 80", "mint", cls=cls)
    return s.svg()


FIG4 = figure(
    "Adding 75 writes a new path and shares the rest",
    "The toy tree after `put(75)` in a copy-on-write tree. Grey is the old path, green the new one, purple is shared.",
    cow(True), cow(False),
    "The design of LMDB, from `lmdb.h` and `mdb.c`. Three new pages, then one write of the meta page.")

SOL = f"{lab}/solution/kotlin/sfz/store/l04/BPlusTree.kt"


def splits_src():
    src = read(SOL)
    a = src.index("    /** Moves the upper half of [leaf]")
    b = src.index("    // -----", a)
    return "\n".join(l[4:] for l in src[a:b].rstrip().splitlines()) + "\n"


# ------------------------------------------------------------------ the record
L = {
 "id": "store-04",
 "format": 2,
 "title": "B+trees",
 "minutes": 60,
 "goal": "By the end, you can say why an index is a short, wide tree of pages. You can follow an insert that splits pages and grows the tree at the top. You can also build a small B+tree that finds one key or a range.",
 "before": [
  {"id": "store-02", "idea": "A table is a heap file of 8 KB pages, and a ctid gives the page and the slot of a row."},
  {"id": "store-03", "idea": "Pages that each query uses keep high usage counts, so they stay in the buffer pool."}
 ],
 "warmup": {
  "q": "`payments` has 1,000,000 rows and a B-tree index on `id`. How many pages does PostgreSQL read to find payment 424242?",
  "options": ["About 20, one for each halving of the search", "4: three index pages and the table page",
              "1, because the index jumps to the row", "Each of the 2,745 pages of the index"],
  "answer": 1,
  "why": "Each index page holds hundreds of keys, so three levels cover a million. On the test Mac, EXPLAIN showed `Buffers: shared read=4`: one page for each level, then the table page. Twenty is the depth of a binary tree with one key in each node."
 },
 "sections": [
  {"h": "A short, wide tree finds one row", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: B-Tree indexes", "url": PG + "btree.html", "kind": "docs"}],
   "try": {"title": "One row out of a million", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box. Write the Buffers line that you expect before each EXPLAIN."],
    "code": TRY0,
    "expect": "With no index, the query reads each of the 6,400 pages:\n\n```text\n Seq Scan on payments (actual rows=1.00 loops=1)\n   Filter: (id = 424242)\n   Rows Removed by Filter: 999999\n   Buffers: shared hit=2304 read=4096\n ...\n Execution Time: 22.482 ms\n```\n\nWith the primary key it reads 4 pages, and the second run finds them in memory:\n\n```text\n Index Scan using payments_pkey on payments (actual rows=1.00 loops=1)\n   Index Cond: (id = 424242)\n   Index Searches: 1\n   Buffers: shared read=4\n ...\n Execution Time: 0.036 ms\n ...\n   Buffers: shared hit=4\n ...\n Execution Time: 0.005 ms\n```\n\nThe index has 2,745 pages. Three cold runs of the table scan took 24.1 to 24.4 ms on the test Mac. Your times are different."}},
  {"h": "Signposts on top, keys at the bottom", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: pageinspect (B-tree functions)", "url": PG + "pageinspect.html", "kind": "docs"},
            {"title": "PostgreSQL source: the nbtree README (Lehman and Yao, high keys)", "url": README, "kind": "read"}],
   "try": {"title": "Read the pages of a real index", "minutes": 4,
    "steps": ["Run the first query. `level` counts the levels under the root.",
              "Run the next two queries. Guess how many children the root has.",
              "Run the last query: the pages of the index by type."],
    "code": TRY1,
    "expect": "```text\n root | level\n------+-------\n  290 |     2\n\n itemoffset |  ctid   |          data\n------------+---------+-------------------------\n          1 | (3,0)   |\n          2 | (289,1) | 09 96 01 00 00 00 00 00\n          3 | (575,1) | 11 2c 03 00 00 00 00 00\n\n blkno | type | live_items | free_size | btpo_next\n-------+------+------------+-----------+-----------\n     1 | l    |        367 |       808 |         2\n\n itemoffset | ctid  |          data\n------------+-------+-------------------------\n          1 | (2,1) | 6f 01 00 00 00 00 00 00\n          2 | (0,1) | 01 00 00 00 00 00 00 00\n          3 | (0,2) | 02 00 00 00 00 00 00 00\n\n type | pages | avg_items\n------+-------+-----------\n i    |    10 |       274\n l    |  2733 |       367\n r    |     1 |        10\n```\n\nThe root is page 290, with 10 children. In the root, `ctid` holds the page number of a child. The key `09 96 01` is 0x019609 read from the low byte, 103,945, so page 289 starts at that key. In leaf 1 the first item is the high key, 367 (`6f 01`). Then key 1 points at row (0,1) of the table."}},
  {"h": "A full page splits, the tree grows up", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL source: nbtsplitloc.c (the rightmost split)", "url": SRC + "backend/access/nbtree/nbtsplitloc.c", "kind": "read"},
            {"title": "PostgreSQL 18: CREATE INDEX (B-tree fillfactor)", "url": PG + "sql-createindex.html", "kind": "docs"}],
   "try": {"title": "Watch the first split", "minutes": 5,
    "steps": ["Run the first three lines: 407 keys in a new index. Guess the pages and the levels.",
              "Run the insert of 408 and the three queries after it.",
              "Run the rest. Guess which index of UUIDs has more leaf pages."],
    "code": TRY2,
    "expect": "```text\n root | level | pages\n------+-------+-------\n    1 |     0 |     2\n...\n root | level | pages\n------+-------+-------\n    3 |     1 |     4\n\n blkno | type | live_items | btpo_prev | btpo_next\n-------+------+------------+-----------+-----------\n     1 | l    |        367 |         0 |         2\n     2 | l    |         42 |         1 |         0\n     3 | r    |          2 |         0 |         0\n\n itemoffset | ctid  |          data\n------------+-------+-------------------------\n          1 | (1,0) |\n          2 | (2,1) | 6f 01 00 00 00 00 00 00\n...\n   t    | leaf_pages | avg_leaf_density\n--------+------------+------------------\n ids_v7 |        767 |            89.91\n ids_v4 |       1055 |            65.46\n```\n\nPage 0 is the metapage, so 407 keys took 2 pages. After key 408, the new root on page 3 points at leaf 1, and from key 367 (`6f 01`) at leaf 2. The random UUIDs change from run to run: two more runs gave 993 and 1,035 leaf pages."}},
  {"h": "Ranges and two-column indexes", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Multicolumn indexes (and skip scan)", "url": PG + "indexes-multicolumn.html", "kind": "docs"},
            {"title": "MySQL 8.4: Clustered and secondary indexes", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html", "kind": "docs"}],
   "try": {"title": "A range scan and a skip scan", "minutes": 5,
    "steps": ["Run the range query. Guess the index pages that it reads, with 367 keys in a leaf.",
              "Make `settlements` and its index, then run the two queries on `batch_id`.",
              "Run the last line, then `docker compose -f env/postgres.yml down -v` to delete the data."],
    "code": TRY3,
    "expect": "```text\n Index Scan using payments_pkey on payments (actual rows=1000.00 loops=1)\n   Index Cond: ((id >= 1000) AND (id <= 1999))\n   Index Searches: 1\n   Buffers: shared hit=6 read=7\n...\n Index Only Scan using settlements_region_batch on settlements (actual rows=4.00 loops=1)\n   Index Cond: (batch_id = 7700)\n   Heap Fetches: 0\n   Index Searches: 6\n   Buffers: shared hit=10 read=12\n...\n Index Only Scan using settlements_region_batch on settlements (actual rows=1.00 loops=1)\n   Index Cond: ((region = 2) AND (batch_id = 7700))\n   Heap Fetches: 0\n   Index Searches: 1\n   Buffers: shared hit=4\n...\n Seq Scan on settlements (actual rows=4.00 loops=1)\n   Filter: (batch_id = 7700)\n   Rows Removed by Filter: 999996\n   Buffers: shared hit=2492 read=2948\n```\n\n`Index Only Scan` means that the answer came from the index alone, because both columns are in it. The index on `settlements` has 2,733 leaf pages, and the skip scan read 22 pages of the index."}},
  {"h": "Copy-on-write: no page overwritten", "body": S4, "figure": FIG4,
   "refs": [{"title": "LMDB: lmdb.h", "url": "https://github.com/LMDB/lmdb/blob/mdb.master/libraries/liblmdb/lmdb.h", "kind": "read"},
            {"title": "LMDB: mdb.c (NUM_METAS)", "url": "https://github.com/LMDB/lmdb/blob/mdb.master/libraries/liblmdb/mdb.c", "kind": "read"}]}
 ],
 "analogy": "Picture the supermarket of the lesson on access patterns. A board at the door says which aisle holds which products: the root. A sign over each aisle says which shelf: an internal node. Each shelf keeps its products in order: a leaf. \"All the pasta\" is one walk along a shelf: a range scan.\n\nA shelf gets full. Staff put a new shelf next to it, move the upper half of the products, and add one line to the aisle sign: a split. The picture breaks when the tree grows. A shop grows at its edges. A B+tree grows with a new board above the old one, so each shelf stays the same number of signs from the door.",
 "in_your_world": "You meet this tree in each index that you add. A lookup by primary key reads one page for each level. A random UUID key leaves pages about two thirds full, and a key that grows with time leaves them 90% full. For an index on two columns, put the columns of exact matches first, and the range column last.",
 "mistake": "The usual mistake is to order the columns of an index by habit, such as time first: `(created_at, merchant_id)`. A query for one shop since a date then reads the entries of each shop in that time and throws most away. Put the column of the exact match first: `(merchant_id, created_at)`.",
 "compare": {
  "title": "Where the row lives: PostgreSQL and InnoDB",
  "a": {"label": "PostgreSQL", "lang": "text", "title": "a heap table and B-tree indexes",
        "src": "primary key index (B+tree)\n  leaf entry: (id 424242, ctid (page, slot))\n             |\n             v\nheap page -> the row\n\nindex on card\n  leaf entry: ('card-4242', ctid (page, slot))\n\neach index: down one tree, then the heap page"},
  "b": {"label": "InnoDB (MySQL)", "lang": "text", "title": "the clustered index holds the rows",
        "src": "clustered index (B+tree) = the table\n  leaf entry: (id 424242, card, amount, ...)\n\nsecondary index on card\n  leaf entry: ('card-4242', id 424242)\n             |\n             v\n  down the clustered index again\n\nsecondary index: down two trees"},
  "note": "Both are B+trees; the leaves hold different things. A PostgreSQL leaf holds the ctid of the row, so each index finds the row with one more read of the heap. The MySQL 8.4 docs say that the InnoDB clustered index stores the rows, and each secondary index record holds the primary key. So a lookup by primary key ends in the leaf, and a lookup through another index walks down two trees."
 },
 "worked": {
  "title": "Estimate how tall an index will be",
  "steps": [
   {"say": "Start from the size of one leaf entry. pageinspect showed 16 bytes for an `int` key, and the line pointer adds 4.", "lang": "text",
    "code": "entry = 16 (header with ctid, key padded to 8) + 4 (line pointer) = 20 bytes"},
   {"say": "Work out the entries per page. The page header is 24 bytes and the special space 16. A build fills leaves to 90%.", "lang": "text",
    "code": "max per page   = (8192 - 24 - 16) / 20 = 407\nper leaf (90%) = 367 entries, with the high key"},
   {"say": "Count the pages level by level, up to one page: the root. The box measured 274 children in each internal page.", "lang": "text",
    "code": "leaves   = 1,000,000 / 366 = 2,733\ninternal = 2,733 / 274    = 10\nroot     = 1  -> 3 levels"},
   {"say": "Check against the index: `bt_metap` said level 2, so three levels, and the page counts were 2,733 and 10. The same sums in Kotlin show how slowly the height grows.", "lang": "kotlin",
    "code": "fun levels(rows: Long, perLeaf: Int = 366, fanout: Int = 274): Int {\n    var pages = (rows + perLeaf - 1) / perLeaf   // leaves\n    var levels = 1\n    while (pages > 1) {                          // one more level until one page holds it all\n        pages = (pages + fanout - 1) / fanout\n        levels++\n    }\n    return levels\n}\n\n// levels(1_000_000) = 3, levels(100_000_000) = 4, levels(10_000_000_000) = 5"}
  ]
 },
 "lab": {
  "title": "Build a B+tree of order 4",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l04/BPlusTree.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 failed.",
   "Read `Node`, `Leaf` and `Internal`, then `childIndex` and `checkInvariants` at the bottom.",
   "Write `get`: follow `children[childIndex(keys, key)]` through `read`, then search the leaf.",
   "Write `insert`, `put` and `splitLeaf`. A root split makes a new `Internal` root and adds 1 to `height`.",
   "Write `splitInternal` and `range`. Run the tests until all 10 pass."
  ],
  "hints": [
   "`ArrayList.binarySearch` returns `-(insertionPoint + 1)` for a missing key, so `-(i + 1)` is where the new key goes.",
   "A leaf split returns `Split(right.keys[0], rightId)` and keeps that key. An internal split returns `keys[mid]` and removes it from both halves.",
   "Before you link the new leaf, copy the old link: `right.next = leaf.next`, then `leaf.next = rightId`."
  ],
  "done_when": "All 10 tests in `BPlusTreeTest` pass."
 },
 "drill": {
  "title": "Write both splits from memory",
  "minutes": 5,
  "prompt": "Close the lab. For a tree whose nodes hold `keys`, whose leaves hold `values` and `next`, and whose internal nodes hold `children`, write `splitLeaf` and `splitInternal`. Each returns the separator and the page id of the new node. Then answer: which split keeps its separator in a child, and why?",
  "answer": {"lang": "kotlin", "src": splits_src() + "\n// The leaf split keeps its separator, because the leaves hold each key and value.\n// An internal key is only a signpost, so the middle one moves up.\n"}
 },
 "recap": [
  "A B+tree is a tree of pages with hundreds of keys each, so a lookup reads three or four pages in a large table.",
  "Internal nodes hold separators and child page numbers; leaves hold each key with its value and link to the next leaf.",
  "A leaf split copies a key up, an internal split pushes its middle key up, and a root split adds a level at the top.",
  "A range is one walk down and then along the leaves; in a two-column index, exact matches go first and the range column last.",
  "A copy-on-write tree writes a new path up to a new root, and a write of a meta page commits it."
 ],
 "quiz": [
  {"q": "A B+tree has about 400 children in each internal node and 400 keys in each leaf. How many levels does it need for 64 million keys?",
   "options": ["3", "4", "26", "8"],
   "answer": 0,
   "why": "The root points at 400 internal nodes, and each of them points at 400 leaves of 400 keys: 64 million keys in all. A binary tree for 64 million keys has 26 levels."},
  {"q": "In a B+tree of order 4, you insert 25 into the full leaf `10 20 30`. It splits into `10 20` and `25 30`. What happens to 25?",
   "options": ["It moves up to the parent and leaves the leaf", "Nothing goes up; the parent finds the new leaf through the leaf chain",
               "It is copied up as the separator and stays in the right leaf", "20 is copied up, as the last key of the left leaf"],
   "answer": 2,
   "why": "A leaf split copies the first key of the new leaf into the parent. The key stays in the leaf, because the leaves hold each key. A move up and out of both halves is what an internal split does with its middle key."},
  {"q": "A query asks `WHERE merchant_id = 42 AND created_at >= '2026-11-01'`. Which index gives one unbroken run of leaf entries?",
   "options": ["`(created_at, merchant_id)`", "`(merchant_id, created_at)`", "Either, because both columns are in it", "Neither, because a B-tree uses one condition"],
   "answer": 1,
   "why": "With `merchant_id` first, the entries of shop 42 are side by side in time order. The scan starts at the date and stops at the next shop. With `created_at` first, they are spread among the entries of each other shop since that date."},
  {"q": "200,000 keys from `uuidv7()` took 767 leaf pages. 200,000 keys from `gen_random_uuid()` took about 1,000. Why?",
   "options": ["Random UUIDs are longer", "Random keys split pages in the middle; growing keys split the rightmost page, which keeps 90%",
               "PostgreSQL compresses UUIDs that start with the time", "The random index has one more level"],
   "answer": 1,
   "why": "Both kinds are 16 bytes. Random keys land on pages all over the index, and each split leaves two half-full pages, so leaves settled at 65% to 70%. Growing keys always land on the rightmost page, and its split leaves the left page at the fillfactor of 90%."},
  {"q": "A lookup by primary key reads the root, an internal page, a leaf and a table page. On a busy server with a big table, which pages most likely need a read from the drive?",
   "options": ["The root, because a lookup reads it first", "All four, because the clock sweep treats each page the same",
               "The leaf and the table page", "None, because index pages never leave the pool"],
   "answer": 2,
   "why": "Each lookup goes through the root and a few internal pages, so their usage counts stay near 5, and the clock sweep passes them by. The many leaves and table pages are each used rarely, so their counts fall to 0, and they leave. Index pages get no special rule; they stay because they are used.",
   "from": "store-03"}
 ],
 "terms": [
  {"term": "Index", "plain": "A structure next to the table that takes a key and says where the rows are."},
  {"term": "B+tree", "plain": "A balanced tree of pages: the upper nodes hold separators, and the linked leaves hold each key and value."},
  {"term": "Leaf and internal node", "plain": "A leaf is on the bottom level with keys and values; an internal node holds separators and child page numbers."},
  {"term": "Fanout", "plain": "The number of children of an internal node: hundreds for an 8 KB page."},
  {"term": "Page split", "plain": "Moving half of a full node to a new neighbour and adding a separator for it to the parent."},
  {"term": "Fillfactor", "plain": "How full PostgreSQL packs B-tree leaves on a build or a rightmost split: 90% by default."},
  {"term": "Clustered index", "plain": "An index whose leaves hold the rows, as the InnoDB primary key does."},
  {"term": "Copy-on-write B-tree", "plain": "A B-tree that never overwrites a page in use: a change writes copies up to a new root."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why a lookup in a table of a million rows reads 4 pages, and whether it reads 40 at 100 million rows. Explain how the index is built and how the cost grows.",
  "answer": "The index is a B+tree whose nodes are 8 KB pages with hundreds of keys. The upper pages hold separators that say which page below covers which keys. The leaves hold each key with the address of its row. A lookup reads one page for each level down to the leaf, then the table page. At a million rows the index has three levels: a root, 10 internal pages and 2,733 leaves. So the lookup reads three index pages and one table page. Each level multiplies the capacity by a few hundred, so 100 million rows need four levels, about 5 page reads. The top pages are used by each lookup, so they stay in memory."
 },
 "deeper": {
  "minutes": 10,
  "body": "**Many users in one tree.** The nbtree README says that PostgreSQL implements the algorithm of Lehman and Yao (ACM TODS, 1981). Each page has a right link and a high key, so a search detects a split that happened under it and moves right. A reader holds a lock on one page at a time.\n\n**Pages that never merge.** The same README says that PostgreSQL deletes an index page only when it is completely empty. Merging partly full pages is impractical, because a scan in the other direction can miss the items that move. An index that lost most of its rows stays big until `REINDEX` rebuilds it.\n\nBuilding from the bottom up: `ALTER TABLE ... ADD PRIMARY KEY` built the index of 2,745 pages with its leaves at 367 entries, 90% of 407. A build sorts the keys and fills the leaves from left to right; inserts one by one give the uneven pages of the split box."
 },
 "sources": [
  {"title": "PostgreSQL 18: B-Tree indexes", "url": PG + "btree.html"},
  {"title": "PostgreSQL source: src/backend/access/nbtree/README", "url": README},
  {"title": "PostgreSQL 18: Multicolumn indexes", "url": PG + "indexes-multicolumn.html"},
  {"title": "MySQL 8.4: Clustered and secondary indexes", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html"},
  {"title": "LMDB: lmdb.h", "url": "https://github.com/LMDB/lmdb/blob/mdb.master/libraries/liblmdb/lmdb.h"}
 ]
}

for s in L["sections"]:
    assert len(s["h"]) <= 40, s["h"]
    assert len(s["figure"]["title"]) <= 48, s["figure"]["title"]
    if "try" in s:
        assert len(s["try"]["title"]) <= 40, s["try"]["title"]
print("words", sum(len(s["body"].split()) for s in L["sections"]), [len(s["body"].split()) for s in L["sections"]])
# the stage: the lesson in steps, at the top of the page (brief/gen/store04_stage.py)
from store04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
