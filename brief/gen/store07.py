"""Lesson store-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store07.py

The running example: the payments of card 4242 and the dashboard of shop 1000, in the large data set of the course
(schema `big` of database `course`, loaded by env/postgres/load-big.sql). Each number and each plan in the text comes
from a run on the test Mac (Apple M2 Max, PostgreSQL 18.7 in Docker) or from a source that the text names. The runs
are listed in brief/retrofit/store-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def sql(path):
    lines = read(path).splitlines()
    body = "\n".join(l for l in lines if not l.startswith("--")).strip() + "\n"
    return {"lang": "sql", "title": path.rsplit("/", 1)[1], "src": body, "file": path}


def code(lang, title, src):
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
SOL = f"{lab}/solution/resources/sfz/store/l07/"
UP = "`docker compose -f env/postgres.yml up -d --wait`"
PSQL = "`docker compose -f env/postgres.yml exec db psql -U sfz -d course`"

# ------------------------------------------------------------------ part 1 (the video "index-scan" sits here)
S0 = """Build a B+tree index on `card_id`, and the payments of one card cost 17 page reads in place of 23,818. The box measures it on the large data set of the course.

The table `big.payments` holds 1,000,478 payments in 23,818 pages of 8 KB, 186 MB. PostgreSQL keeps rows in a heap: a new row goes where there is room. So the 14 payments of card 4242 are spread over the file. With no index, PostgreSQL reads each page and tests each row. That is a sequential scan.

On the test Mac, the scan took 23.7 to 27.1 ms in three runs. Three processes shared the work, and each removed 333,488 rows.

An index is a sorted copy of some columns, and each entry points to its row. The pointer is the ctid, the page and slot of the row: the first payment of card 4242 is at `(339,35)`. `CREATE INDEX payments_card_idx ON payments (card_id)` builds a B+tree, the tree of the lesson "B+trees":

1. 1,130 leaf pages hold the card numbers in order, with their ctids.
2. 4 inner pages say which card number each leaf starts with.
3. 1 root page points to the inner pages.

A lookup reads the root, an inner page and a leaf: 3 pages. The leaf holds the 14 ctids. Then PostgreSQL reads the 14 table pages: 17 in all. With warm pages, the plan took 0.05 ms. The first run of a session took up to 0.5 ms, and read 3 more index pages.

The index is 1,136 pages, 9 MB. It stays small because a leaf stores a repeated card number once, with a list of ctids, since PostgreSQL 13. Card 1 has 10 payments in one entry.

Next action: run the box, and write the buffers that you expect before and after `CREATE INDEX`."""


def tree_wide():
    s = Svg(700, 250, "A B+tree on card_id: one root page, 4 inner pages and 1,130 leaf pages. A lookup of card 4242 reads the "
                      "root, one inner page and one leaf, which holds 14 row addresses. Then it reads 14 of the 23,818 "
                      "table pages.")
    s.card(270, 8, 160, 40, "root: 1 page", "stone")
    s.card(250, 70, 200, 40, "inner: 4 pages", "stone")
    s.card(230, 132, 240, 44, "leaf: card 4242", "acc", sub="1 of 1,130, holds 14 ctids")
    s.card(190, 202, 320, 40, "table: 14 of 23,818 pages", "lilac")
    s.line(350, 52, 350, 66, "ln", True)
    s.line(350, 114, 350, 128, "ln", True)
    s.line(350, 180, 350, 198, "ln", True)
    s.text(120, 94, "3 index pages", "cap mute")
    s.text(580, 94, "+ 14 table pages", "cap mute")
    return s.svg()


def tree_phone():
    s = Svg(340, 262, "A B+tree on card_id: a lookup reads the root, one of 4 inner pages and one of 1,130 leaves, then 14 "
                      "table pages.")
    s.card(70, 6, 200, 40, "root: 1 page", "stone")
    s.card(70, 66, 200, 40, "inner: 4 pages", "stone")
    s.card(40, 126, 260, 46, "leaf: card 4242", "acc", sub="1 of 1,130, holds 14 ctids")
    s.card(20, 192, 300, 40, "table: 14 of 23,818", "lilac")
    s.line(170, 50, 170, 62, "ln", True)
    s.line(170, 110, 170, 122, "ln", True)
    s.line(170, 176, 170, 188, "ln", True)
    s.text(170, 254, "3 index pages + 14 table pages", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "Card 4242 costs 3 index pages and 14 table pages",
    "The path of one lookup through the index `payments_card_idx`, from the top down.",
    tree_wide(), tree_phone(),
    "Page counts from `bt_multi_page_stats` and the plan of the box on the test Mac. The heap order is random, so each row is on its own page.")

TRY0 = code("postgresql", "psql, database course", r"""
SET search_path = big, public;
EXPLAIN (ANALYZE)
SELECT payment_id, merchant_id, amount_minor, created_at
FROM payments
WHERE card_id = 4242;

CREATE INDEX payments_card_idx ON payments (card_id);

EXPLAIN (ANALYZE)
SELECT payment_id, merchant_id, amount_minor, created_at
FROM payments
WHERE card_id = 4242;

SELECT level + 1 AS levels FROM bt_metap('payments_card_idx');
SELECT type, count(*) AS pages, round(avg(live_items)) AS avg_items
FROM bt_multi_page_stats('payments_card_idx', 1, -1) GROUP BY type ORDER BY type;
SELECT relname, relpages, pg_size_pretty(pg_relation_size(oid)) AS size
FROM pg_class
WHERE relname IN ('payments', 'payments_card_idx') AND relnamespace = 'big'::regnamespace;
""")

# ------------------------------------------------------------------ part 2
S1 = """Read a plan from the most indented node up, and check four numbers on each node: `rows`, `loops`, `Buffers` and the condition.

The support screen also wants the name of each shop, newest payment first. That query joins `payments` to `merchants`. A plan is a tree: each node makes rows and gives them to the node above it. A child is indented under its parent, so the rows flow from the bottom up.

The plan of the box, with warm pages, has five nodes:

1. A Bitmap Index Scan on `payments_card_idx` reads 3 index pages and finds 14 ctids.
2. A Bitmap Heap Scan above it reads the 14 table pages once each, in page order: 17 buffers with its child.
3. An Index Scan on `merchants_pkey` runs 14 times (`loops=14`), one row each time: 42 buffers.
4. A Nested Loop joins the two: 17 + 42 = 59 buffers.
5. A Sort puts the 14 rows newest first.

The four numbers:

- `rows` is the average for each loop. Multiply it by `loops`.
- `Buffers` counts the pages of a node and its children, so the top node gives the full query.
- `cost=... rows=11` is the estimate of the planner, made before the run. Here it guessed 11 rows and got 14. A miss of ten times or more means that the plan comes from wrong numbers.
- `Index Cond` searched the index. `Filter` tested rows after the read, and `Rows Removed by Filter` counts the waste.

PostgreSQL 18 shows `Buffers` in `EXPLAIN ANALYZE` by default, prints rows with two decimals, and reports `Index Searches` for each index scan.

Plain `EXPLAIN` only prints the estimates. `EXPLAIN ANALYZE` runs the statement, so put an `UPDATE` between `BEGIN` and `ROLLBACK`.

Next action: run the box, and add the buffers of the two children of the Nested Loop."""


def plan_wide():
    s = Svg(700, 250, "The plan tree: Sort, 59 buffers, above a Nested Loop, 59 buffers. Under the Nested Loop, a Bitmap Heap "
                      "Scan on payments, 17 buffers, above a Bitmap Index Scan, 3 buffers, and an Index Scan on merchants, "
                      "42 buffers in 14 loops.")
    s.card(260, 8, 180, 44, "Sort", "stone", sub="59 buffers")
    s.card(250, 72, 200, 44, "Nested Loop", "acc", sub="59 = 17 + 42")
    s.card(90, 136, 230, 44, "Bitmap Heap Scan", "lilac", sub="payments, 17 buffers")
    s.card(380, 136, 230, 44, "Index Scan", "lilac", sub="merchants, 42 in 14 loops")
    s.card(90, 200, 230, 44, "Bitmap Index Scan", "lilac", sub="payments_card_idx, 3")
    s.line(350, 68, 350, 56, "ln", True)
    s.line(205, 132, 300, 120, "ln", True)
    s.line(495, 132, 400, 120, "ln", True)
    s.line(205, 196, 205, 184, "ln", True)
    s.text(630, 30, "rows flow up", "cap mute", "end")
    return s.svg()


def plan_phone():
    s = Svg(340, 328, "The plan tree from the top: Sort, Nested Loop with 59 buffers, then a Bitmap Heap Scan with 17 and an "
                      "Index Scan on merchants with 42 in 14 loops, and a Bitmap Index Scan with 3.")
    s.card(70, 6, 200, 44, "Sort", "stone", sub="59 buffers")
    s.card(70, 70, 200, 44, "Nested Loop", "acc", sub="59 = 17 + 42")
    s.card(4, 140, 160, 44, "Bitmap Heap Scan", "lilac", sub="payments, 17")
    s.card(176, 140, 160, 44, "Index Scan", "lilac", sub="merchants, 42")
    s.card(4, 212, 160, 44, "Bitmap Index", "lilac", sub="card index, 3")
    s.line(170, 66, 170, 54, "ln", True)
    s.line(84, 136, 130, 118, "ln", True)
    s.line(256, 136, 210, 118, "ln", True)
    s.line(84, 208, 84, 188, "ln", True)
    s.text(256, 236, "14 loops", "cap sm mute")
    s.text(170, 300, "rows flow up; buffers add up", "cap sm mute")
    return s.svg()


FIG1 = figure(
    "A parent counts the buffers of its children",
    "The plan of the support query as a tree. The rows go from the bottom up.",
    plan_wide(), plan_phone(),
    "The second run of the box on the test Mac, with each page in memory. The first run shows the same tree with `read=` counts.")

TRY1 = code("postgresql", "psql, database course", r"""
SET search_path = big, public;
EXPLAIN (ANALYZE)
SELECT p.payment_id, m.name, p.amount_minor, p.created_at
FROM payments p
JOIN merchants m ON m.merchant_id = p.merchant_id
WHERE p.card_id = 4242
ORDER BY p.created_at DESC;
\g

EXPLAIN
SELECT p.payment_id, m.name, p.amount_minor, p.created_at
FROM payments p
JOIN merchants m ON m.merchant_id = p.merchant_id
WHERE p.card_id = 4242
ORDER BY p.created_at DESC;

DROP INDEX payments_card_idx;
""")

# ------------------------------------------------------------------ part 3
S2 = """Put the equality columns first in an index, then the column of the range or the sort. The dashboard of shop 1000 then reads 23 pages, not 397.

The dashboard shows the 20 newest payments of one shop in one month:

```sql
SELECT payment_id, amount_minor, created_at FROM payments
WHERE merchant_id = 1000 AND created_at >= '2026-09-01' AND created_at < '2026-10-01'
ORDER BY created_at DESC LIMIT 20;
```

With no index, PostgreSQL reads all 23,818 pages and sorts the 22 matches: 31.8 to 36.7 ms in three runs on the test Mac.

An index on two columns is sorted by the first column, and by the second only among equal first values. So the order of the columns decides the run of entries that the query reads:

- `(created_at, merchant_id)`: September is one long run of 100,052 entries of all shops. PostgreSQL walks it backward and checks the shop of each entry until it has 20. That read 397 pages, in 2.9 to 3.5 ms.
- `(merchant_id, created_at)`: shop 1000 is one short run, already in time order. PostgreSQL reads 20 entries backward: 23 pages, in 0.046 to 0.055 ms.

The two plans list both columns under `Index Cond`. So judge an index by its buffers, not by its condition.

In Kotlin, the good index is a `TreeMap` keyed by `compareBy({ it.merchantId }, { it.createdAt })`. The month of one shop is one `subMap`.

PostgreSQL 18 adds skip scan. An index on `(status, created_at)` can now serve a condition on `created_at` alone: it searches the part of each status in turn. In the box, five minutes of payments took `Index Searches: 7` and 24 pages. Skip scan pays only when the first column has few values: `status` has three.

Next action: run the box, and write which of the first two plans reads more pages."""

DB = [("(created_at, merchant_id)", 397, "397", "lilac"),
      ("(merchant_id, created_at)", 23, "23", "lilac"), ("monthly total, index only", 4, "4", "lilac")]
DBL = ("Buffers that the dashboard query reads: 397 with the index on created_at first, 23 with "
       "merchant_id first, and 4 for the monthly total as an index-only scan.")
FIG2 = figure(
    "Shop first reads 23 pages; time first reads 397",
    "Buffers of one query of the dashboard of shop 1000, by index. Shorter is better.",
    bars(DB, 397, DBL, 1), bars(DB, 397, DBL, 1, wide=False),
    "The plans of the box on the test Mac, three runs with the same counts. With no index, the query read 23,896 pages.")

TRY2 = code("postgresql", "psql, database course", r"""
SET search_path = big, public;
CREATE INDEX payments_created_merchant_idx ON payments (created_at, merchant_id);
EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, amount_minor, created_at
FROM payments
WHERE merchant_id = 1000 AND created_at >= '2026-09-01' AND created_at < '2026-10-01'
ORDER BY created_at DESC
LIMIT 20;
DROP INDEX payments_created_merchant_idx;

CREATE INDEX payments_merchant_created_idx ON payments (merchant_id, created_at)
    INCLUDE (status, amount_minor);
EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, amount_minor, created_at
FROM payments
WHERE merchant_id = 1000 AND created_at >= '2026-09-01' AND created_at < '2026-10-01'
ORDER BY created_at DESC
LIMIT 20;
EXPLAIN (ANALYZE, COSTS OFF)
SELECT count(*), sum(amount_minor)
FROM payments
WHERE merchant_id = 1000 AND status = 'succeeded'
  AND created_at >= '2026-09-01' AND created_at < '2026-10-01';
DROP INDEX payments_merchant_created_idx;

CREATE INDEX payments_status_created_idx ON payments (status, created_at);
EXPLAIN (ANALYZE, COSTS OFF)
SELECT payment_id, merchant_id, amount_minor
FROM payments
WHERE created_at >= '2026-09-01 12:00' AND created_at < '2026-09-01 12:05';
DROP INDEX payments_status_created_idx;
""")

# ------------------------------------------------------------------ part 4
S3 = """Put each column that the query reads into the index, with `INCLUDE`, and VACUUM the table. Then the query reads the index only.

Each lookup above ended in the table: 14 table pages for 14 rows. Each PostgreSQL index, also the primary key, holds ctids that point into the heap.

InnoDB, the storage engine of MySQL, makes the other choice. The table is a clustered index: the leaves of the primary key hold the rows. Each secondary index holds the primary key of the row, so a lookup through it walks two trees. The MySQL 8.4 docs also say that a long primary key makes each secondary index bigger.

`CREATE INDEX ... ON pay_copy (merchant_id, created_at) INCLUDE (amount_minor)` keeps `amount_minor` in each leaf entry. It is in the entry, but not in the sort order. Now the total of a shop can be an Index Only Scan.

There is a catch. Only the heap knows which row versions your query can see (`t_xmin` and `t_xmax`). So PostgreSQL keeps a visibility map, with an all-visible bit for each heap page. An Index Only Scan visits the heap only for pages without that bit. VACUUM sets the bit, and a change to the page clears it. `Heap Fetches` counts the visits.

The box copies 200,000 payments into a new table, with autovacuum off. On the test Mac, three runs gave the same counts:

- Before VACUUM, 0 of the 4,759 pages were all-visible. The planner chose a Bitmap Heap Scan: 45 buffers, 39 of them table pages.
- After VACUUM, each page was all-visible. The total was an Index Only Scan: 4 buffers, `Heap Fetches: 0`.
- After one UPDATE, the same scan had `Heap Fetches: 2` and 6 buffers.

Indexes cost writes. The copy wrote 42 MB of write-ahead log with no index, and 89 to 90 MB with three indexes.

Next action: run the box, and write the scan node that you expect before and after VACUUM."""

IOS = [("before VACUUM", 45, "45", "stone"), ("after VACUUM", 4, "4", "lilac"), ("after one UPDATE", 6, "6", "lilac")]
IOSL = ("Buffers for the total of one shop: 45 before VACUUM with a bitmap heap scan, 4 after VACUUM with an index-only "
        "scan, and 6 after one update.")
FIG3 = figure(
    "After VACUUM, the total reads 4 index pages",
    "Buffers of one query, the total of shop 1000 in the copy of 200,000 payments. Shorter is better.",
    bars(IOS, 45, IOSL, 1), bars(IOS, 45, IOSL, 1, wide=False),
    "The box on the test Mac, three runs with the same counts. The 6 includes 2 heap fetches for the updated page.")

TRY3 = code("postgresql", "psql, database course", r"""
SET search_path = big, public;
CREATE EXTENSION IF NOT EXISTS pg_visibility;
CREATE TABLE pay_copy (LIKE payments) WITH (autovacuum_enabled = off);
SELECT count(*) FROM payments WHERE payment_id <= 200000;   -- warm the source pages

SELECT pg_current_wal_lsn() AS before \gset
INSERT INTO pay_copy SELECT * FROM payments WHERE payment_id <= 200000;
SELECT pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), :'before')) AS wal_no_index;

TRUNCATE pay_copy;
ALTER TABLE pay_copy ADD PRIMARY KEY (payment_id);
CREATE INDEX ON pay_copy (card_id);
CREATE INDEX pay_copy_merchant_idx ON pay_copy (merchant_id, created_at) INCLUDE (amount_minor);
SELECT pg_current_wal_lsn() AS before \gset
INSERT INTO pay_copy SELECT * FROM payments WHERE payment_id <= 200000;
SELECT pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), :'before')) AS wal_three_indexes;
ANALYZE pay_copy;

SELECT all_visible, pg_relation_size('pay_copy') / 8192 AS pages FROM pg_visibility_map_summary('pay_copy');
EXPLAIN (ANALYZE, COSTS OFF)
SELECT count(*), sum(amount_minor) FROM pay_copy WHERE merchant_id = 1000;

VACUUM pay_copy;
SELECT all_visible, pg_relation_size('pay_copy') / 8192 AS pages FROM pg_visibility_map_summary('pay_copy');
EXPLAIN (ANALYZE, COSTS OFF)
SELECT count(*), sum(amount_minor) FROM pay_copy WHERE merchant_id = 1000;

UPDATE pay_copy SET status = 'failed'
WHERE payment_id = (SELECT min(payment_id) FROM pay_copy WHERE merchant_id = 1000);
EXPLAIN (ANALYZE, COSTS OFF)
SELECT count(*), sum(amount_minor) FROM pay_copy WHERE merchant_id = 1000;
DROP TABLE pay_copy;
""")

# ------------------------------------------------------------------ part 5
S4 = """Keep the bare column on one side of the condition, and send parameters with the type of the column. If not, PostgreSQL cannot search the index.

An index on `created_at` is sorted by `created_at`, not by `created_at::date` or by `lower(email)`. A condition that can search an index is sargable. The box gives five cases, on the test Mac:

| Condition | Plan | Pages |
|---|---|---|
| `created_at::date = '2026-09-01'` | full index, `Filter` | 2,741 |
| `created_at >= '2026-09-01' AND created_at < '2026-09-02'` | `Index Cond` | 13 |
| `payment_id = $1`, with `$1` as `numeric` | Seq Scan, `(payment_id)::numeric` | 23,818 |
| `lower(email) = ...`, then with an index on `lower(email)` | Seq Scan, then Bitmap Index Scan | 532, then 4 |
| `status = 'succeeded'` (93%), and `status = 'pending'` (1%) | Seq Scan, and Index Scan | not counted |

The third case comes from the program. PostgreSQL compares a `bigint` with a `numeric` as two numerics. JDBC `setBigDecimal` sends a `numeric`, so the primary key is not used. Send ids with `setLong`.

An expression index must be immutable: one input always gives one result. `created_at::date` depends on the time zone of the session, so `CREATE INDEX ... ((created_at::date))` fails with `functions in index expression must be marked IMMUTABLE`.

The planner skips an index by choice when a value matches most rows. For `succeeded` it reads the table straight through. A partial index stores only the rows of its own condition. `ON payments (created_at) WHERE status = 'pending'` was 232 kB. The index on `created_at` for each payment was 21 MB.

To find the index to build, sort `pg_stat_statements` by `total_exec_time`, and run `EXPLAIN (ANALYZE)` on the top query. `pg_stat_user_indexes.idx_scan` shows an index with no use. PostgreSQL does not index a foreign key column for you, so a delete of a shop scans `payments` with no index on `merchant_id`.

Next action: run the box, and mark each plan as `Index Cond` or `Filter`."""

TRY4 = code("postgresql", "psql, database course", r"""
SET search_path = big, public;
CREATE INDEX payments_created_idx ON payments (created_at);
EXPLAIN (ANALYZE, COSTS OFF)
SELECT count(*) FROM payments WHERE created_at::date = '2026-09-01';
EXPLAIN (ANALYZE, COSTS OFF)
SELECT count(*) FROM payments WHERE created_at >= '2026-09-01' AND created_at < '2026-09-02';
CREATE INDEX payments_day_idx ON payments ((created_at::date));

PREPARE by_id(numeric) AS SELECT payment_id, amount_minor FROM payments WHERE payment_id = $1;
EXPLAIN (ANALYZE, COSTS OFF) EXECUTE by_id(500000);
DEALLOCATE by_id;

EXPLAIN (ANALYZE, COSTS OFF)
SELECT customer_id FROM customers WHERE lower(email) = 'user42@example.com';
CREATE INDEX customers_lower_email_idx ON customers (lower(email));
EXPLAIN (ANALYZE, COSTS OFF)
SELECT customer_id FROM customers WHERE lower(email) = 'user42@example.com';

CREATE INDEX payments_status_idx ON payments (status);
EXPLAIN (COSTS OFF) SELECT sum(amount_minor) FROM payments WHERE status = 'succeeded';
EXPLAIN (COSTS OFF) SELECT sum(amount_minor) FROM payments WHERE status = 'pending';
CREATE INDEX payments_pending_idx ON payments (created_at) WHERE status = 'pending';
SELECT pg_size_pretty(pg_relation_size('payments_created_idx')) AS every_payment,
       pg_size_pretty(pg_relation_size('payments_status_idx')) AS status_idx,
       pg_size_pretty(pg_relation_size('payments_pending_idx')) AS pending_only;
DROP INDEX payments_created_idx, payments_status_idx, payments_pending_idx, customers_lower_email_idx;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "store-07",
 "format": 2,
 "title": "Indexes and reading EXPLAIN",
 "minutes": 70,
 "goal": "By the end, you can read an EXPLAIN plan from the bottom up and choose the order of the columns of an index. You can also find why PostgreSQL does not use an index.",
 "before": [
  {"id": "store-04", "idea": "A B+tree finds a key in a few page reads: one page for each level, from the root to a leaf."},
  {"id": "store-02", "idea": "A table is a heap of 8 KB pages, and a ctid is the page and slot of one row version."}
 ],
 "warmup": {
  "q": "A table holds 1,000,000 payments in 23,818 pages. Card 4242 has 14 payments, spread over the table, and an index on `card_id` exists. About how many pages does PostgreSQL read to find the 14 payments?",
  "options": ["About 14: one page for each payment", "About 17: 3 index pages, then one table page for each payment",
              "About 1,100: the full index", "All 23,818: an index only sorts the rows, and the plan still reads each table page"],
  "answer": 1,
  "why": "On the test Mac, the plan read 17 buffers with warm pages. That is the root, an inner page and a leaf, then the 14 table pages. The leaf holds the 14 addresses."
 },
 "sections": [
  {"h": "An index finds 14 rows in 17 pages", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Index Types (B-tree)", "url": PG + "indexes-types.html", "kind": "docs"},
            {"title": "PostgreSQL 13: Release notes (B-tree deduplication)", "url": "https://www.postgresql.org/docs/13/release-13.html", "kind": "docs"}],
   "try": {"title": "A seek in place of a scan", "minutes": 5,
    "steps": [f"From the `labs` folder, start PostgreSQL: {UP}.",
              "Load the large data set, about 50 seconds: `docker compose -f env/postgres.yml exec db psql -U sfz -d course -f /seed/load-big.sql`.",
              f"Open psql: {PSQL}.",
              "Run the box. Compare the buffers of the two plans, then the pages of each level."],
    "code": TRY0,
    "expect": "Before the index (trimmed):\n\n```postgresql\n Gather  (cost=1000.00..30029.92 rows=11 width=32) (actual time=3.923..23.674 rows=14.00 loops=1)\n   Workers Planned: 2\n   Workers Launched: 2\n   Buffers: shared hit=483 read=23335\n   ->  Parallel Seq Scan on payments  (cost=0.00..29028.82 rows=5 width=32) (actual time=1.815..20.584 rows=4.67 loops=3)\n         Filter: (card_id = 4242)\n         Rows Removed by Filter: 333488\n Execution Time: 23.702 ms\n```\n\nAfter it (trimmed):\n\n```postgresql\n Bitmap Heap Scan on payments  (cost=4.51..47.94 rows=11 width=32) (actual time=0.031..0.045 rows=14.00 loops=1)\n   Recheck Cond: (card_id = 4242)\n   Heap Blocks: exact=14\n   Buffers: shared hit=17 read=3\n   ->  Bitmap Index Scan on payments_card_idx  (cost=0.00..4.51 rows=11 width=0) (actual time=0.024..0.024 rows=14.00 loops=1)\n         Index Cond: (card_id = 4242)\n         Index Searches: 1\n Execution Time: 0.053 ms\n```\n\n```text\n type | pages | avg_items\n------+-------+-----------\n i    |     4 |       283\n l    |  1130 |        89\n r    |     1 |         4\n```\n\n`levels` is 3. The sizes are 23,818 pages (186 MB) and 1,136 pages (9088 kB). The first run reads 3 more index pages; run the EXPLAIN again for 17. Your times are different. Keep the index for the next box."}},
  {"h": "Read a plan from the bottom up", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Release notes", "url": PG + "release-18.html", "kind": "docs"}],
   "try": {"title": "Read a plan node by node", "minutes": 4,
    "steps": ["Keep the index of the box above. Run the box: `\\g` runs the EXPLAIN again with warm pages.",
              "In the second plan, add the buffers of the two children of the Nested Loop.",
              "Compare it with the plain `EXPLAIN`, which runs nothing. The last line drops the index."],
    "code": TRY1,
    "expect": "The second run (I/O lines trimmed):\n\n```postgresql\n Sort  (cost=115.41..115.43 rows=11 width=37) (actual time=0.041..0.042 rows=14.00 loops=1)\n   Sort Key: p.created_at DESC\n   Sort Method: quicksort  Memory: 25kB\n   Buffers: shared hit=59\n   ->  Nested Loop  (cost=4.79..115.22 rows=11 width=37) (actual time=0.014..0.036 rows=14.00 loops=1)\n         Buffers: shared hit=59\n         ->  Bitmap Heap Scan on payments p  (cost=4.51..47.94 rows=11 width=32) (actual time=0.009..0.016 rows=14.00 loops=1)\n               Recheck Cond: (card_id = 4242)\n               Heap Blocks: exact=14\n               Buffers: shared hit=17\n               ->  Bitmap Index Scan on payments_card_idx  (cost=0.00..4.51 rows=11 width=0) (actual time=0.005..0.005 rows=14.00 loops=1)\n                     Index Cond: (card_id = 4242)\n                     Index Searches: 1\n                     Buffers: shared hit=3\n         ->  Index Scan using merchants_pkey on merchants m  (cost=0.28..6.12 rows=1 width=21) (actual time=0.001..0.001 rows=1.00 loops=14)\n               Index Cond: (merchant_id = p.merchant_id)\n               Index Searches: 14\n               Buffers: shared hit=42\n Execution Time: 0.050 ms\n```\n\nThe first run shows the same tree with `read=` counts. Plain `EXPLAIN` prints the same nodes with the `cost=...` estimates and no `actual` part."}},
  {"h": "Equality columns go first", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Multicolumn Indexes", "url": PG + "indexes-multicolumn.html", "kind": "docs"}],
   "try": {"title": "Swap the columns", "minutes": 5,
    "steps": ["Write which of the first two plans reads more pages, and by how much.",
              "Run the box. Each index takes some seconds to build, and the box drops each one.",
              "Find `Heap Fetches` in the third plan and `Index Searches` in the fourth."],
    "code": TRY2,
    "expect": "Four plans, trimmed to the scan and its counters:\n\n```postgresql\n-- (created_at, merchant_id)\n ->  Index Scan Backward using payments_created_merchant_idx on payments (actual time=0.081..3.026 rows=20.00 loops=1)\n       Index Searches: 1\n       Buffers: shared hit=35 read=362\n-- (merchant_id, created_at) INCLUDE (status, amount_minor)\n ->  Index Scan Backward using payments_merchant_created_idx on payments (actual time=0.018..0.038 rows=20.00 loops=1)\n       Index Searches: 1\n       Buffers: shared hit=20 read=3\n-- the monthly gross, from the same index\n ->  Index Only Scan using payments_merchant_created_idx on payments (actual time=0.008..0.010 rows=17.00 loops=1)\n       Filter: (status = 'succeeded'::text)\n       Rows Removed by Filter: 5\n       Heap Fetches: 0\n       Buffers: shared hit=4\n-- (status, created_at), queried on created_at alone\n Index Scan using payments_status_created_idx on payments (actual time=0.036..0.084 rows=12.00 loops=1)\n   Index Searches: 7\n   Buffers: shared hit=12 read=12\n```\n\nThat is 397 pages against 23 for the same 20 rows. The skip scan made 7 searches and read 24 pages. Your hit and read split is different."}},
  {"h": "An index-only scan skips the table", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Index-Only Scans and Covering Indexes", "url": PG + "indexes-index-only-scans.html", "kind": "docs"},
            {"title": "MySQL 8.4: Clustered and Secondary Indexes", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html", "kind": "docs"}],
   "try": {"title": "Pay for indexes, skip the table", "minutes": 6,
    "steps": ["Write the ratio of log that you expect for three indexes against none.",
              "Run the box. It copies 200,000 payments twice and asks for one total three times.",
              "Read the scan node and `Heap Fetches` of each plan. The last line drops the copy."],
    "code": TRY3,
    "expect": "From one run (trimmed):\n\n```postgresql\n wal_no_index\n--------------\n 42 MB\n\n wal_three_indexes\n-------------------\n 89 MB\n\n all_visible | pages\n-------------+-------\n           0 |  4759\n\n Aggregate (actual time=... rows=1.00 loops=1)\n   Buffers: shared hit=45\n   ->  Bitmap Heap Scan on pay_copy (actual time=0.021..0.071 rows=40.00 loops=1)\n         Heap Blocks: exact=39\n         ->  Bitmap Index Scan on pay_copy_merchant_idx (actual time=0.015..0.015 rows=40.00 loops=1)\n\n all_visible | pages\n-------------+-------\n        4759 |  4759\n\n Aggregate (actual time=... rows=1.00 loops=1)\n   Buffers: shared hit=4\n   ->  Index Only Scan using pay_copy_merchant_idx on pay_copy (actual time=0.009..0.011 rows=40.00 loops=1)\n         Heap Fetches: 0\n\n   ->  Index Only Scan using pay_copy_merchant_idx on pay_copy (actual time=0.008..0.011 rows=40.00 loops=1)\n         Heap Fetches: 2\n         Buffers: shared hit=6\n```\n\nOne of three runs printed 90 MB for the three indexes. Your sizes and times can be a little different."}},
  {"h": "Five ways to miss an index", "body": S4,
   "no_figure": "The five cases have the same properties (condition, plan, pages), so the part gives them as a table.",
   "refs": [{"title": "PostgreSQL 18: Indexes on Expressions", "url": PG + "indexes-expressional.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Partial Indexes", "url": PG + "indexes-partial.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Constraints (foreign keys)", "url": PG + "ddl-constraints.html", "kind": "docs"}],
   "try": {"title": "Five ways to miss an index", "minutes": 6,
    "steps": ["Run the box one statement at a time.",
              "For each plan, find `Index Cond` or `Filter`, and say why.",
              "Read the error of `CREATE INDEX payments_day_idx`. Then stop PostgreSQL: `docker compose -f env/postgres.yml down -v`."],
    "code": TRY4,
    "expect": "From one run (trimmed):\n\n```postgresql\n-- created_at::date = ...: the full index, value by value\n ->  Parallel Index Only Scan using payments_created_idx on payments (actual time=34.978..42.438 rows=1111.67 loops=3)\n       Filter: ((created_at)::date = '2026-09-01'::date)\n       Rows Removed by Filter: 332381\n       Buffers: shared hit=5 read=2736\n-- the same day as a range: a seek\n ->  Index Only Scan using payments_created_idx on payments (actual time=0.020..0.205 rows=3335.00 loops=1)\n       Index Cond: ((created_at >= '2026-09-01 00:00:00+00'::timestamp with time zone) AND (created_at < '2026-09-02 00:00:00+00'::timestamp with time zone))\n       Buffers: shared hit=12 read=1\nERROR:  functions in index expression must be marked IMMUTABLE\n-- a numeric parameter against a bigint key\n ->  Parallel Seq Scan on payments (actual time=25.432..30.690 rows=0.33 loops=3)\n       Filter: ((payment_id)::numeric = '500000'::numeric)\n       Buffers: shared hit=6237 read=17581\n```\n\n`lower(email)` reads all 532 pages of customers before its index, and 4 after. The status index serves `pending` and not `succeeded`. The sizes are `21 MB`, `6904 kB` and `232 kB`."}}
 ],
 "analogy": "An index is the index at the back of a cookbook: each ingredient in order, with the pages where it occurs. \"Lemon\" is one look, then six pages. An index on two columns is an index with sub-entries: under \"lemon\", the dishes in order. All lemon dishes are together, but the tarts are spread under each fruit. So the order of the two columns decides the question that it answers. The picture breaks at the cost: a cookbook is printed once, and a database writes each index again on each insert.",
 "in_your_world": "You meet this each time a payment API gets slow after a release. Read `pg_stat_statements` by `total_exec_time`, run `EXPLAIN (ANALYZE)` on the top query, and look for a `Filter` with a large `Rows Removed by Filter`. In Hibernate or JDBC code, check that ids go out as `Long`, not `BigDecimal`. Check `pg_stat_user_indexes` for indexes with `idx_scan = 0` that only cost writes.",
 "mistake": "The usual mistake is an index with the right columns in the wrong order. An example is `(created_at, merchant_id)` for a query on one shop and a range of time. The plan shows both columns under `Index Cond`, so it looks correct, and it reads 397 pages in place of 23. Put the equality columns first, and judge the index by its buffers.",
 "compare": {
  "title": "One dashboard query, two orders of the same two columns",
  "a": {"label": "(created_at, merchant_id)", "lang": "postgresql", "title": "time first",
        "src": "Index Scan Backward using payments_created_merchant_idx\n  Index Cond: ((created_at >= ...) AND (created_at < ...)\n               AND (merchant_id = 1000))\n  Index Searches: 1\n  Buffers: shared hit=35 read=362\n\n-- walks all of September (100,052 entries)\n-- and checks the shop of each entry"},
  "b": {"label": "(merchant_id, created_at)", "lang": "postgresql", "title": "shop first",
        "src": "Index Scan Backward using payments_merchant_created_idx\n  Index Cond: ((merchant_id = 1000) AND (created_at >= ...)\n               AND (created_at < ...))\n  Index Searches: 1\n  Buffers: shared hit=20 read=3\n\n-- jumps to shop 1000, September is one\n-- short run; LIMIT 20 stops early"},
  "note": "The two plans have the same node and the same columns under `Index Cond`. Only the buffers show the difference: 397 against 23, from the box of the part on column order."
 },
 "worked": {
  "title": "An index for the account statement",
  "steps": [
   {"say": "The statement page lists the ledger entries of one account for one month. On the large data set, `ledger_entries` has 3,398,482 rows in 33,630 pages. The plan reads all of them to return 4 rows in 55 ms.", "lang": "sql",
    "code": "SELECT created_at, entry_type, amount_minor\nFROM ledger_entries\nWHERE account_id = 4242\n  AND created_at >= '2026-09-01' AND created_at < '2026-10-01'\nORDER BY created_at;\n\n--  Sort (actual time=54.012..55.094 rows=4.00 loops=1)\n--    Buffers: shared hit=285 read=33348\n--    ->  Parallel Seq Scan on ledger_entries (... rows=1.33 loops=3)\n--          Rows Removed by Filter: 1132826"},
   {"say": "Choose the key from the conditions. `account_id` is an equality, so it goes first. `created_at` is the range and the sort, so it goes second, and the Sort goes away.", "lang": "sql",
    "code": "CREATE INDEX ledger_account_created_idx\n    ON ledger_entries (account_id, created_at)\n    INCLUDE (entry_type, amount_minor);   -- the returned columns, in the leaves"},
   {"say": "Run VACUUM, then check the plan: an Index Only Scan, both conditions under `Index Cond`, no Sort, `Heap Fetches: 0`, and 7 buffers.", "lang": "sql",
    "code": "--  Index Only Scan using ledger_account_created_idx on ledger_entries\n--    (actual time=0.029..0.030 rows=4.00 loops=1)\n--    Index Cond: ((account_id = 4242) AND (created_at >= ...) AND (created_at < ...))\n--    Heap Fetches: 0\n--    Buffers: shared hit=4 read=3"},
   {"say": "Pay the bill knowingly. The index is 161 MB next to a 263 MB table, and each new ledger entry writes it.", "lang": "text",
    "code": "ledger_account_created_idx   161 MB\nledger_entries               263 MB"}
  ]
 },
 "lab": {
  "title": "Three indexes and one rewrite, checked against the plan",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/store/l07/merchant_month_index.sql", f"{lab}/main/resources/sfz/store/l07/payments_on_day.sql", f"{lab}/main/resources/sfz/store/l07/merchant_gross_index.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.store.l07.*'",
  "steps": [
   "With Docker running, run the tests from the `labs` folder. On the test Mac, 5 of the 7 tests failed.",
   "Read a failing test: it runs your file on a 200,000-row copy and prints the plan.",
   "Fix the column order in `merchant_month_index.sql`: at most 40 buffers, and no Sort.",
   "Rewrite the condition of `payments_on_day.sql` so that an index on `created_at` can search it.",
   "Make `merchant_gross_index.sql` give an Index Only Scan. All 7 tests pass."
  ],
  "hints": [
   "Equality first: `ON payments (merchant_id, created_at)`. Read the buffers of the failing plan before and after.",
   "Use a half-open range: `created_at >= timestamptz '2026-03-12 00:00+00' AND created_at < timestamptz '2026-03-13 00:00+00'`.",
   "The query reads `merchant_id`, `created_at`, `status` and `amount_minor`. Keep the first two as the key, and add `INCLUDE (status, amount_minor)`."
  ],
  "done_when": "All 7 tests in `IndexesTest` pass."
 },
 "drill": {
  "title": "Choose the index",
  "minutes": 5,
  "prompt": "Close the lab. Write the statement of the shop dashboard, `payments_on_day` for 12 March, as an index on `created_at` can serve it. Then write the index that makes the monthly statement of a shop an Index Only Scan. Compare your answers with the reference answers.",
  "answer": {"lang": "sql", "title": "reference answers", "src": sql(SOL + "payments_on_day.sql")["src"] + "\n" + sql(SOL + "merchant_gross_index.sql")["src"]}
 },
 "recap": [
  "A B+tree index finds the 14 payments of one card in 17 pages, in place of 23,818.",
  "A plan is a tree that you read from the bottom up, and a parent counts the buffers of its children.",
  "Equality columns go first in an index: shop then time reads 23 pages, and time then shop reads 397.",
  "`INCLUDE` and VACUUM give an index-only scan of 4 pages, and each index makes writes cost more.",
  "A cast, a function or a parameter of the wrong type on the column stops an index search."
 ],
 "quiz": [
  {"q": "A plan shows `Index Scan` with both columns under `Index Cond` and `Buffers: shared hit=35 read=362` for 20 rows. What does it tell you?",
   "options": ["The index is the best possible, because each column of the query is in the condition", "The index works, but its column order makes the query read a long run",
               "The index is not used", "The query must use a Seq Scan"],
   "answer": 1,
   "why": "397 pages for 20 rows means that the scan read many entries that it did not need. With the equality column first, the same query read 23 pages."},
  {"q": "An Index Only Scan shows `Heap Fetches: 4000`. What is the most likely cause?",
   "options": ["The index lacks a column", "Many pages are not all-visible, because VACUUM did not run after recent changes",
               "The table has no primary key", "The planner made a wrong estimate of the rows, so it chose the wrong scan for the query"],
   "answer": 1,
   "why": "An Index Only Scan visits the heap for each page without the all-visible bit. VACUUM sets the bit, and a change clears it."},
  {"q": "A Java service sends `payment_id` with `setBigDecimal`. The primary key is a `bigint`. What occurs?",
   "options": ["PostgreSQL uses the primary key", "The query fails with a type error",
               "PostgreSQL casts the column to numeric, and reads the full table", "The JDBC driver changes the type of the parameter to bigint before it sends the query"],
   "answer": 2,
   "why": "PostgreSQL compares bigint and numeric as numeric. The column becomes `(payment_id)::numeric`, which the index is not sorted by, so the plan is a Seq Scan of 23,818 pages."},
  {"q": "Why does a lookup through a secondary index in InnoDB walk two trees?",
   "options": ["InnoDB has two copies of each table", "The secondary index holds the primary key, and the row is in the leaves of the primary key",
               "InnoDB has no secondary indexes", "The second tree is the visibility map, which InnoDB reads for each row that the index finds"],
   "answer": 1,
   "why": "An InnoDB table is a clustered index on the primary key. A secondary index entry holds the primary key, so the lookup walks the secondary tree, then the primary tree.",
   "from": "store-04"},
  {"q": "93% of payments are `succeeded`. An index on `status` exists. Why does the plan for `status = 'succeeded'` use a Seq Scan?",
   "options": ["The index is broken", "The planner expects to read almost each page anyway, so a scan straight through is cheaper",
               "A sequential scan is always faster than an index scan when the table has more than one page", "The index must be rebuilt"],
   "answer": 1,
   "why": "When a value matches most rows, almost each table page has one, and jumps between index and table cost more than one read straight through. For `pending`, 1%, the plan used the index."}
 ],
 "terms": [
  {"term": "Sequential scan", "plain": "A read of each page of a table, with a test of each row."},
  {"term": "ctid", "plain": "The address of a row version in PostgreSQL: its page and its slot."},
  {"term": "Plan node", "plain": "One step of a plan; it gives rows to the node above it."},
  {"term": "Index Cond and Filter", "plain": "A condition that searches the index, and a condition that tests rows after the read."},
  {"term": "Covering index (INCLUDE)", "plain": "An index that holds each column that a query reads, so the query can skip the table."},
  {"term": "Visibility map", "plain": "Bits for each heap page; one says that each row on the page is visible to all."},
  {"term": "Sargable", "plain": "A condition with the bare column on one side, which can search an index."}
 ],
 "explain_back": {
  "prompt": "A teammate added an index on `(created_at, merchant_id)` for the shop dashboard, and the plan shows both columns under `Index Cond`. Explain why the query is still slow, and what index you suggest.",
  "answer": "The index is sorted by time first. So September is one long run of all the shops, and the scan reads that run and checks the shop of each entry until it has 20: 397 pages in the box. An index on `(merchant_id, created_at)` puts all entries of one shop together, in time order, so the month is one short run, read backward, and LIMIT 20 stops early: 23 pages. The condition looks the same in the two plans, so compare the buffers."
 },
 "deeper": {
  "minutes": 10,
  "body": "The estimate of rows comes from statistics that `ANALYZE` collects. A plan with a wrong estimate, ten times or more, is the subject of the lesson \"Query optimization and cardinality estimates\".\n\nA B+tree answers equal, between and starts with. It cannot find a word in the middle of a name, the nearest shop on a map, or a text with a similar meaning. The lesson \"Indexes for text, time and vectors\" opens the indexes for those questions.\n\nThe PostgreSQL 18 release notes list the changes to EXPLAIN of this lesson. They are buffers by default, fractional row counts and the count of index lookups."
 },
 "sources": [
  {"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html"},
  {"title": "PostgreSQL 18: Index-Only Scans and Covering Indexes", "url": PG + "indexes-index-only-scans.html"},
  {"title": "PostgreSQL 18: Release notes", "url": PG + "release-18.html"},
  {"title": "MySQL 8.4: Clustered and Secondary Indexes", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html"},
  {"title": "PostgreSQL 18: Partial Indexes", "url": PG + "indexes-partial.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/store07_stage.py)
from store07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
