"""Lesson store-04, the page of the film "One payment in ten million rows" (brief/FILM.md). Run: python3 brief/gen/store04.py

The running example is the one of the film: the table `payments` with 10,000,000 rows, made by the first box. The lab and the drill use the
small B+tree of labs/internals/src/main/kotlin/sfz/store/l04/BPlusTree.kt. Each output is from a run with PostgreSQL 18.7 in Docker on a Mac
(Apple M2 Max), 31 December 2026 (brief/runs/store-04), or from arithmetic, or from a source that the text names.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import store04_figs as F
from store04_parts import ANALOGY, sections
from store04_stage import STAGE

lab = "labs/internals/src"
PG = "https://www.postgresql.org/docs/18/"
SRC = "https://github.com/postgres/postgres/blob/REL_18_STABLE/src/"
README = SRC + "backend/access/nbtree/README"
UP = "docker compose -f env/postgres.yml up -d --wait"
DB = "docker compose -f env/postgres.yml exec db psql -U sfz"
X = "EXPLAIN (ANALYZE, COSTS OFF)"


def psql(src):
    return {"lang": "postgresql", "title": "psql, database sfz", "src": src.strip() + "\n"}


TRIES = {
 "make": {"title": "Make ten million payments, and search for one", "minutes": 5,
  "steps": [f"Open a terminal in the `labs` folder. Start PostgreSQL 18 with `{UP}`. You need 3 GB of free disk.", f"Open the SQL console with `{DB}`.",
            "Run the box. The table needs some tens of seconds. The rows are made in an order that mixes the numbers.", "Find the number of rows that the scan threw away. Keep this console open for all boxes. If you close it, run the line with `SET` again."],
  "code": psql(f"""
CREATE TABLE payments AS
SELECT no AS payment_no, (no / 100 + 83) % 2500 AS shop, date '2025-12-01' + g / 27400 AS day,
       100 + no % 9900 AS amount, rpad('paper ' || no, 100, '.') AS receipt
FROM (SELECT g, (g * 6180339::bigint % 10000000)::int + 1 AS no
      FROM generate_series(1, 10000000) g) s;
VACUUM ANALYZE payments;
SELECT ctid, payment_no, shop, day, amount FROM payments LIMIT 3;
SET max_parallel_workers_per_gather = 0;
{X} SELECT * FROM payments WHERE payment_no = 4242424;
"""), "expect": "```text\n Seq Scan on payments (actual time=673.879..680.865 rows=1.00 loops=1)\n   Filter: (payment_no = 4242424)\n   Rows Removed by Filter: 9999999\n   Buffers: shared hit=2308 read=179516\n Execution Time: 681.110 ms\n```\n\nThe important lines of the plan. `hit` and `read` together are 181,824 pages, the whole table. The time depends on your disk and your memory. Here the disk of the Mac has no limit, so it is less than in the film. The first three numbers are 6180340, 2360679 and 8541018. `SET max_parallel_workers_per_gather = 0` keeps the work in one process, so the plan is short.\n\n`VACUUM` cleans the table and marks the pages whose rows everybody can see. `ANALYZE` counts values, so that PostgreSQL can choose a good plan. `COSTS OFF` leaves out the estimates of the plan."},
 "halves": {"title": "Watch a search by halves", "minutes": 3,
  "steps": ["The box is a small program inside the database. It prints each look for 42 in the numbers 1 to 100.", "Guess the third number in the middle before you run it.",
            "Then change the last line to `halves(10000000, 4242424)`, and count the looks."],
  "code": psql("""
CREATE FUNCTION pg_temp.halves(n int, want int) RETURNS TABLE (look int, middle int, answer text)
LANGUAGE plpgsql AS $$
DECLARE first int := 1; last int := n;
BEGIN
  look := 0;
  LOOP
    look := look + 1;
    middle := (first + last) / 2;
    answer := CASE WHEN middle = want THEN 'found'
                   WHEN middle > want THEN 'too high' ELSE 'too low' END;
    RETURN NEXT;
    EXIT WHEN middle = want;
    IF middle > want THEN last := middle - 1; ELSE first := middle + 1; END IF;
  END LOOP;
END $$;
SELECT * FROM pg_temp.halves(100, 42);
"""), "expect": "```text\n look | middle |  answer  \n------+--------+----------\n    1 |     50 | too high\n    2 |     25 | too low\n    3 |     37 | too low\n    4 |     43 | too high\n    5 |     40 | too low\n    6 |     41 | too low\n    7 |     42 | found\n```\n\nSeven looks. For 4,242,424 in ten million numbers, the program needs 22 looks. The most that a number can need there is 24."},
 "index": {"title": "Make the index, and count its pages", "minutes": 4,
  "steps": ["Run the box. `pageinspect` is a part of PostgreSQL that shows the pages of a table or an index.", "In the second result, `r` is the root, `i` are the inner pages, and `l` are the leaves.",
            "The last query shows the first signs of the root. The column `ctid` has the page of the next level.", "The 290 in this query is the page of the root, from the result before. If you see another number there, use yours."],
  "code": psql("""
CREATE INDEX payments_no_idx ON payments (payment_no);
CREATE EXTENSION IF NOT EXISTS pageinspect;
SELECT pg_size_pretty(pg_relation_size('payments_no_idx')) AS size,
       pg_relation_size('payments_no_idx') / 8192 AS pages;
SELECT type, count(*) AS pages, round(avg(live_items)) AS entries
FROM bt_multi_page_stats('payments_no_idx', 1, -1) GROUP BY type ORDER BY type;
SELECT root, level FROM bt_metap('payments_no_idx');
SELECT itemoffset, ctid, data FROM bt_page_items('payments_no_idx', 290) LIMIT 3;
"""), "expect": "```text\n  size  | pages \n--------+-------\n 214 MB | 27422\n\n type | pages | entries \n------+-------+---------\n i    |    97 |     283\n l    | 27323 |     367\n r    |     1 |      97\n\n root | level \n------+-------\n  290 |     2\n\n itemoffset |  ctid   |          data           \n------------+---------+-------------------------\n          1 | (3,0)   | \n          2 | (289,1) | 09 96 01 00 00 00 00 00\n          3 | (575,1) | 11 2c 03 00 00 00 00 00\n```\n\nLevel 2 means two levels above the leaves, so three levels together. The first sign of the root has no number: everything that is smaller than the second sign goes to page 3. The second sign is `09 96 01`, with the lowest byte first. This is 0x019609, the number 103,945. So from 103,945 on, page 289 is right."},
 "way": {"title": "Count the pages of a search and of a range", "minutes": 4,
  "steps": ["The first plan is the search for our number. Guess the number in the line `Buffers`.", "The second plan is a range of 1,000 numbers.", "The last query shows the links between the three leaves of this range."],
  "code": psql(f"""
{X} SELECT * FROM payments WHERE payment_no = 4242424;
{X} SELECT * FROM payments WHERE payment_no BETWEEN 4242000 AND 4242999;
SELECT ctid, payment_no, shop, day, amount FROM payments WHERE payment_no = 4242424;
SELECT blkno, btpo_next FROM bt_multi_page_stats('payments_no_idx', 11633, 3);
"""), "expect": "```text\n Index Scan using payments_no_idx on payments (actual time=0.016..0.017 rows=1.00 loops=1)\n   Index Cond: (payment_no = 4242424)\n   Buffers: shared hit=2 read=2\n\n Bitmap Heap Scan on payments (actual time=0.329..22.985 rows=1000.00 loops=1)\n   Heap Blocks: exact=1000\n   Buffers: shared hit=6 read=999\n   ->  Bitmap Index Scan on payments_no_idx (actual time=0.074..0.075 rows=1000.00 loops=1)\n         Buffers: shared hit=5\n\n    ctid     | payment_no | shop |    day     | amount \n-------------+------------+------+------------+--------\n (178599,12) |    4242424 |    7 | 2026-11-24 |   5324\n\n blkno | btpo_next \n-------+-----------\n 11633 |     11634\n 11634 |     11635\n 11635 |     11636\n```\n\nThe important lines. Add `hit` and `read`: 4 pages for one payment. The range reads 5 pages of the index, and 1,005 pages together. So the other 1,000 are pages of the table."},
 "split": {"title": "Watch the first split", "minutes": 5,
  "steps": ["The first three lines put 407 keys into a new index. The level of the root is 0, so the root is a leaf too.", "Then key 408 comes. Guess the number of pages. Page 0 holds only notes about the index.",
            "The last part puts 200,000 keys into two tables. Guess which index has more leaves."],
  "code": psql("""
CREATE TABLE few (id int PRIMARY KEY);
INSERT INTO few SELECT generate_series(1, 407);
SELECT root, level, pg_relation_size('few_pkey') / 8192 AS pages FROM bt_metap('few_pkey');
INSERT INTO few VALUES (408);
SELECT root, level, pg_relation_size('few_pkey') / 8192 AS pages FROM bt_metap('few_pkey');
SELECT blkno, type, live_items, btpo_next FROM bt_multi_page_stats('few_pkey', 1, -1);

CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE TABLE ids_v7 (id uuid PRIMARY KEY);
CREATE TABLE ids_v4 (id uuid PRIMARY KEY);
INSERT INTO ids_v7 SELECT uuidv7() FROM generate_series(1, 200000);
INSERT INTO ids_v4 SELECT gen_random_uuid() FROM generate_series(1, 200000);
SELECT 'ids_v7' AS name, leaf_pages, avg_leaf_density FROM pgstatindex('ids_v7_pkey')
UNION ALL SELECT 'ids_v4', leaf_pages, avg_leaf_density FROM pgstatindex('ids_v4_pkey');
"""), "expect": "```text\n root | level | pages \n------+-------+-------\n    1 |     0 |     2\n\n root | level | pages \n------+-------+-------\n    3 |     1 |     4\n\n blkno | type | live_items | btpo_next \n-------+------+------------+-----------\n     1 | l    |        367 |         2\n     2 | l    |         42 |         0\n     3 | r    |          2 |         0\n\n  name  | leaf_pages | avg_leaf_density \n--------+------------+------------------\n ids_v7 |        767 |            89.91\n ids_v4 |       1054 |            65.52\n```\n\nOne new key made two new pages: a second leaf and a new root. The old leaf kept 366 keys and one limit, so it stays 90% full. The random keys change from run to run: four more runs gave 1,029 to 1,067 leaves."},
 "two": {"title": "Three questions for one index", "minutes": 5,
  "steps": ["The box makes the index with the shop first. `VACUUM` is important here: it marks the pages whose rows everybody can see. Then PostgreSQL can answer from the index alone.", "Before each plan, guess the sum of `hit` and `read`: some looks, or thousands?", "For the other order, run `DROP INDEX payments_shop_day;` and then `CREATE INDEX payments_day_shop ON payments (day, shop);`. Then run the lines from `VACUUM` on again."],
  "code": psql(f"""
CREATE INDEX payments_shop_day ON payments (shop, day);
VACUUM ANALYZE payments;
{X} SELECT count(*) FROM payments WHERE shop = 7 AND day = '2026-11-24';
{X} SELECT count(*) FROM payments WHERE shop = 7;
{X} SELECT count(*) FROM payments WHERE day = '2026-11-24';
"""), "expect": "```text\n   ->  Index Only Scan using payments_shop_day on payments (actual time=0.024..0.025 rows=11.00 loops=1)\n   Index Searches: 1\n   Buffers: shared hit=1 read=3\n\n   ->  Index Only Scan using payments_shop_day on payments (actual time=0.015..0.230 rows=4000.00 loops=1)\n   Index Searches: 1\n   Buffers: shared hit=9 read=4\n\n   ->  Index Only Scan using payments_shop_day on payments (actual time=0.026..11.630 rows=27400.00 loops=1)\n   Index Searches: 2501\n   Buffers: shared hit=4969 read=2562\n```\n\nThe important lines of the three plans: 4, 13 and 7,531 looks at pages. In the film, the last number is 7,537. It can change a little from run to run."},
 "price": {"title": "Pay for an index", "minutes": 4,
  "steps": ["The box copies one million payments into a table with no index, and then into a table with one.", "The plan after it asks for 6,000,000 rows. Guess if PostgreSQL uses the index.",
            "At the end, the box removes all tables. Leave the console with `\\q`, and stop the database with `docker compose -f env/postgres.yml down`."],
  "code": psql(f"""
\\timing on
CREATE TABLE plain (LIKE payments);
INSERT INTO plain SELECT * FROM payments LIMIT 1000000;
CREATE TABLE indexed (LIKE payments);
CREATE INDEX ON indexed (payment_no);
INSERT INTO indexed SELECT * FROM payments LIMIT 1000000;
\\timing off
{X} SELECT sum(amount) FROM payments WHERE payment_no > 4000000;
DROP TABLE payments, plain, indexed, few, ids_v7, ids_v4;
"""), "expect": "```text\nINSERT 0 1000000\nTime: 693.407 ms\nINSERT 0 1000000\nTime: 3226.014 ms (00:03.226)\n\n   ->  Seq Scan on payments (actual time=3.280..737.924 rows=6000000.00 loops=1)\n         Filter: (payment_no > 4000000)\n         Rows Removed by Filter: 4000000\n Execution Time: 1084.875 ms\n```\n\nThe important lines. Here, the same rows need more than four times as long with one index. For 6,000,000 rows, PostgreSQL reads the table, although the index is there."},
}

REFS = {
 "disk": [{"title": "Amazon EBS: General Purpose SSD volumes (gp3)", "url": "https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html", "kind": "docs"}],
 "btree": [{"title": "PostgreSQL 18: B-Tree indexes", "url": PG + "btree.html", "kind": "docs"}],
 "inspect": [{"title": "PostgreSQL 18: pageinspect (B-tree functions)", "url": PG + "pageinspect.html", "kind": "docs"}],
 "split": [{"title": "PostgreSQL source: nbtsplitloc.c (where a page is cut)", "url": SRC + "backend/access/nbtree/nbtsplitloc.c", "kind": "read"},
           {"title": "PostgreSQL 18: CREATE INDEX (fillfactor)", "url": PG + "sql-createindex.html", "kind": "docs"}],
 "multi": [{"title": "PostgreSQL 18: Multicolumn indexes (and skip scan)", "url": PG + "indexes-multicolumn.html", "kind": "docs"}],
 "readme": [{"title": "PostgreSQL source: the README of nbtree (empty pages)", "url": README, "kind": "read"}],
}
FIGS = {"looks": F.LOOKS, "levels": F.PAGE, "way": F.WAY, "split": F.SPLIT, "price": F.PRICE}


def splits_src():
    src = (ROOT / f"{lab}/solution/kotlin/sfz/store/l04/BPlusTree.kt").read_text()
    a = src.index("    /** Moves the upper half of [leaf]")
    return "\n".join(l[4:] for l in src[a:src.index("    // -----", a)].rstrip().splitlines()) + "\n"


L = {
 "id": "store-04",
 "format": 2,
 "title": "B+trees",
 "film": "store-04",
 "terminal": {"dir": "labs"},
 "minutes": 65,
 "lead": "Each search for one old payment takes three seconds, because the database reads ten million rows. A tree of pages with signs leads to the same row in four pages.",
 "goal": "By the end, you can say why an index is a short, wide tree of pages, and count the pages of a search. You can follow an insert that splits a page. You can also choose the order of two columns in an index.",
 "before": [
  {"id": "store-02", "idea": "A table is a file of 8 KB pages. The address of a row is its page and its slot."},
  {"id": "store-03", "idea": "Pages that are used often stay in the memory of the database, the buffer pool."},
  {"id": "sql-08", "idea": "An index is a sorted list with a quick way to each value."}
 ],
 "warmup": {
  "q": "`payments` has 10,000,000 rows and a normal index on `payment_no`. How many pages does PostgreSQL read to find one payment?",
  "options": ["About 24, one for each time that it cuts the list in half", "4: three pages of the index and one page of the table",
              "1, because the index knows the row", "All 27,422 pages of the index"],
  "answer": 1,
  "why": "Each page of the index holds hundreds of entries. So three levels are enough for ten million numbers. The plan shows `Buffers: shared read=4`: one page for each level, and then the page of the table. A search by halves, with one number for each look, needs up to 24 looks."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "You meet this tree each time that you write `CREATE INDEX` or `PRIMARY KEY`. MySQL uses the same kind of tree. In a plan, look at the number of pages before you look at the time: 4 pages stay 4 pages on each computer. If your tables use a random UUID as the key, the leaves of this index are only about two thirds full. `uuidv7()` grows with the time, and its leaves are 90% full.",
 "mistake": "The usual mistake is to take the order of two columns by habit, for example the time first: `(day, shop)`. Each screen of the app shows one shop, so each query names the shop. With the time first, the payments of one shop lie in 365 places, and PostgreSQL needs 1,113 looks at pages, and not 13. In a test with one shop, nobody sees it. Write down the questions first. Put the column first that each question names with `=`.",
 "compare": {
  "title": "What a leaf holds: PostgreSQL and InnoDB",
  "a": {"label": "PostgreSQL", "lang": "text", "title": "the rows are in the table",
        "src": "index on payment_no\n  leaf: 4242424, address (178599,12)\n            |\n            v\n  table page 178599, slot 12: the row\n\nindex on shop\n  leaf: shop 7, address (178599,12)\n            |\n            v\n  the same page of the table\n\neach index: down one tree, then the table\n"},
  "b": {"label": "InnoDB (MySQL)", "lang": "text", "title": "the rows are in the first tree",
        "src": "clustered index on payment_no\n  leaf: 4242424, shop, day, amount ...\n  (the row itself)\n\nsecond index on shop\n  leaf: shop 7, number 4242424\n            |\n            v\n  down the clustered index: the row\n\nsecond index: down two trees\n"},
  "note": "Both are B+trees, but the leaves hold different things. The documents of MySQL 8.4 say that the clustered index of InnoDB stores the rows, and that it is mostly the primary key. Each other index holds the primary key of the row. So a search by the primary key ends in the leaf, and a search through another index goes down two trees."
 },
 "worked": {
  "title": "Calculate how many levels an index will have",
  "steps": [
   {"say": "Begin with the size of one entry. For an `int`, it has 16 bytes, and 4 more for its slot in the page.", "lang": "text",
    "code": "entry = 16 + 4 = 20 bytes"},
   {"say": "Calculate the entries in one leaf. The head needs 24 bytes, and the links need 16. `CREATE INDEX` fills 90%.", "lang": "text",
    "code": "at most     (8192 - 24 - 16) / 20 = 407\nat 90%      367 entries, one is the limit, so 366 numbers"},
   {"say": "Divide level by level, until one page is left. An inner page leads to about 282 pages here: 283 entries, and one is the limit.", "lang": "text",
    "code": "leaves       10,000,000 / 366 = 27,323\ninner pages      27,323 / 282 =     97\nroot                                 1   -> 3 levels"},
   {"say": "Compare it with the index: the box counted 27,323 leaves, 97 inner pages and 1 root. The same calculation in Kotlin shows how slowly the tree gets taller.", "lang": "kotlin",
    "code": "fun levels(rows: Long, perLeaf: Int = 366, fanout: Int = 282): Int {\n    var pages = (rows + perLeaf - 1) / perLeaf   // leaves\n    var levels = 1\n    while (pages > 1) {                          // one more level, until one page is left\n        pages = (pages + fanout - 1) / fanout\n        levels++\n    }\n    return levels\n}\n\n// levels(10_000_000) = 3, levels(100_000_000) = 4, levels(10_000_000_000) = 5"}
  ]
 },
 "lab": {
  "title": "Build a B+tree with three places in a page",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l04/BPlusTree.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 failed.",
   "Read `Node`, `Leaf` and `Internal`, then `childIndex` and `checkInvariants` at the bottom. The code says node for a page, and separator for a sign. Order 4 means 3 keys and 4 children in a node.",
   "Write `get`: follow `children[childIndex(keys, key)]` through `read`, then search the leaf.",
   "Write `insert`, `put` and `splitLeaf`. A split of the root makes a new `Internal` root and adds 1 to `height`.",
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
  "prompt": "Close the lab. The nodes of a tree hold `keys`. Its leaves also hold `values` and `next`, and its internal nodes hold `children`. Write `splitLeaf` and `splitInternal`. Each returns the separator and the page id of the new node. Then answer: which split keeps its separator in a child, and why?",
  "answer": {"lang": "kotlin", "src": splits_src() + "\n// The leaf split keeps its separator, because the leaves hold each key and value.\n// An internal key is only a sign, so the middle one moves up.\n"}
 },
 "recap": [
  "Without an index, PostgreSQL reads the whole table to find one row. With a B+tree, it reads one page of each level, and then the page of the row.",
  "The upper pages hold only signs: a first number and the next page. The leaves hold each number with the address of its row, and a link to the next leaf.",
  "Each level multiplies the numbers by some hundreds. So ten million numbers need three levels.",
  "A full page is cut in two, and the page above gets one more sign. The tree gets taller only at the root.",
  "In an index on two columns, the first column decides which rows stand side by side. Each index makes each insert slower."
 ],
 "quiz": [
  {"q": "A B+tree has about 400 signs in each inner page and 400 keys in each leaf. How many levels does it need for 64 million keys?",
   "options": ["3", "4", "26", "8"],
   "answer": 0,
   "why": "The root leads to 400 inner pages, and each of them leads to 400 leaves with 400 keys: 400 x 400 x 400 = 64 million. A tree with one key in each page has 26 levels."},
  {"q": "A leaf has room for 3 keys and holds `10 20 30`. You insert 25, and it splits into `10 20` and `25 30`. What happens to 25?",
   "options": ["It moves up into the page above and leaves the leaf", "Nothing goes up, because the leaves are linked",
               "It is copied up as the sign, and it stays in the new leaf", "20 is copied up, as the last key of the old leaf"],
   "answer": 2,
   "why": "A split of a leaf copies the first key of the new leaf into the page above. The key stays in the leaf, because the leaf has the address of its row. Only when an inner page splits, its middle sign moves up and is in neither half."},
  {"q": "A query asks `WHERE shop = 42 AND day >= '2026-11-01'`. With which index do all rows of the answer stand side by side?",
   "options": ["`(day, shop)`", "`(shop, day)`", "Both, because both columns are in it", "None, because a B-tree uses one condition"],
   "answer": 1,
   "why": "With the shop first, the entries of shop 42 stand side by side, sorted by day. The search goes down to 1 November and stops at the next shop. With the day first, they lie between the entries of all other shops since that day."},
  {"q": "200,000 keys from `uuidv7()` need 767 leaves. 200,000 keys from `gen_random_uuid()` need 1,029 to 1,067. Why?",
   "options": ["Random keys are longer", "Random keys cut pages in the middle. Growing keys cut the last page on the right, and 90% stay in the old one",
               "PostgreSQL makes keys shorter that begin with the time", "The random index has one more level"],
   "answer": 1,
   "why": "Both kinds have 16 bytes. Random keys go to leaves everywhere, and each split leaves two pages that are half full. Growing keys always go to the last leaf, and there PostgreSQL leaves the old page 90% full."},
  {"q": "A search by the primary key reads the root, an inner page, a leaf and a page of the table. The server is busy, and the table is large. Which pages must mostly come from the disk?",
   "options": ["The root, because it is read first", "All four, because all pages are equal in the buffer pool",
               "The leaf and the page of the table", "None, because index pages never leave the memory"],
   "answer": 2,
   "why": "Each search uses the root and one of a few inner pages. So they are used all the time, and they stay in the buffer pool. The many leaves and pages of the table are each used rarely, so they leave it. Index pages have no special right to stay.",
   "from": "store-03"}
 ],
 "terms": [
  {"term": "Search by halves", "plain": "To look in the middle of a sorted list, throw one half away, and do it again (binary search)."},
  {"term": "B+tree", "plain": "A tree of pages. The upper pages hold signs, and the linked leaves hold all keys in order."},
  {"term": "Root", "plain": "The one page at the top of the tree. Each search begins there."},
  {"term": "Inner page", "plain": "A page above the leaves, with signs only: a first key and the next page (also called internal node)."},
  {"term": "Leaf", "plain": "A page at the bottom of the tree: each key with the address of its row, and a link to the next leaf."},
  {"term": "Page split", "plain": "A full page is cut in two, and the page above gets one more sign."},
  {"term": "Skip scan", "plain": "PostgreSQL goes down the tree one time for each value of the first column, when the question names only the second one."},
  {"term": "Clustered index", "plain": "An index whose leaves hold the rows, as in InnoDB."}
 ],
 "explain_back": {
  "prompt": "A colleague sees that a search in a table with ten million rows reads 4 pages. They ask if it will read 40 pages with one hundred million rows. Explain how the index is built, and how the cost grows.",
  "answer": "The index is a B+tree, a tree of 8 KB pages. The root and the pages below it hold only signs: from this number on, go to that page. The leaves hold each number with the address of its row. A search reads one page of each level, and then one page of the table. With ten million rows, the tree has a root, 97 inner pages and 27,323 leaves, so three levels. That makes 3 + 1 = 4 pages. One more level multiplies the numbers by up to 282. So one hundred million rows need four levels, and a search reads 5 pages, not 40. The root and the inner pages are used all the time, so they mostly stay in memory."
 },
 "deeper": {
  "minutes": 8,
  "body": f"Many users share one tree. One program can cut a page while another one is on its way down. The [README of nbtree]({README}) says how PostgreSQL finds this. Each page has a link to its right neighbour, and a high key, the limit at its right end. If the number is above the limit, the page was cut, and the search goes to the right. This is the algorithm of Lehman and Yao.\n\nTwo half-empty pages are never joined. The same text says that PostgreSQL removes an index page only when it is completely empty. To move entries between half-empty pages is not practical, because a scan in the other direction can miss them. So an index that lost most of its rows stays large until `REINDEX`.\n\nEqual values share one entry. The index on `(shop, day)` has 11,147 pages, and the index on `payment_no` has 27,422, for the same ten million rows. Each shop has about 11 payments on one day. PostgreSQL stores such equal values one time, with a list of addresses. The documents call it deduplication.\n\nAnother kind of tree never writes over a page. LMDB, a small key-value library, works like this. It writes a changed copy of the leaf, and of each page above it, up to the root. One last small write makes the new root valid. So after a crash, the old tree is still complete. The price is that each change writes one page for each level, and [only one program can write at a time](https://github.com/LMDB/lmdb/blob/mdb.master/libraries/liblmdb/lmdb.h)."
 },
 "sources": [
  {"title": "PostgreSQL 18: B-Tree indexes", "url": PG + "btree.html"},
  {"title": "PostgreSQL source: src/backend/access/nbtree/README", "url": README},
  {"title": "PostgreSQL 18: Multicolumn indexes", "url": PG + "indexes-multicolumn.html"},
  {"title": "MySQL 8.4: Clustered and secondary indexes", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html"},
  {"title": "LMDB: lmdb.h", "url": "https://github.com/LMDB/lmdb/blob/mdb.master/libraries/liblmdb/lmdb.h"}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/store-04.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
