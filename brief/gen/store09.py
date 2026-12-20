"""Lesson store-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store09.py

The running example: the tables `payments` (100,000 card payments) and `merchants` (1,000 shops) of the try boxes,
and the in-memory payments of the lab demo (labs/internals/src/demo/kotlin/sfz/store/l09/demo/VectorDemo.kt).
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, PostgreSQL 18.7 in the
container of labs/env/postgres.yml, JDK 25) or from a source that the text names. The runs are listed in
brief/retrofit/store-09.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :internals:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def part(path, start, end):
    """The lines of a lab file from the first line that contains `start` to the first later line that contains `end`."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i, len(lines)) if end in lines[k])
    body = lines[i:j + 1]
    pad = min(len(l) - len(l.lstrip()) for l in body if l.strip())
    return "\n".join(l[pad:] for l in body) + "\n"


def block(path, start):
    """A block of a lab file: the first line that starts with `start` (after its indent), to its closing brace."""
    lines = read(path).splitlines()
    first = start.split("\n")[0]
    i = next(k for k, l in enumerate(lines) if l.strip().startswith(first.strip()) and
             (len(start.split("\n")) == 1 or start.split("\n")[1].strip() in lines[k + 1]))
    pad = len(lines[i]) - len(lines[i].lstrip())
    j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith(" " * pad + "}") and len(lines[k]) - len(lines[k].lstrip()) == pad)
    return "\n".join(l[pad:] for l in lines[i:j + 1]) + "\n"


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


OPS = f"{lab}/solution/kotlin/sfz/store/l09/Operators.kt"
VEC = f"{lab}/solution/kotlin/sfz/store/l09/Vectors.kt"
VECTOR_DEMO = f"{lab}/demo/kotlin/sfz/store/l09/demo/VectorDemo.kt"
PG = "https://www.postgresql.org/docs/18/"
X100 = "https://www.cidrdb.org/cidr2005/papers/P19.pdf"
HYPER = "https://www.vldb.org/pvldb/vol4/p539-neumann.pdf"
KERSTEN = "https://www.vldb.org/pvldb/vol11/p2209-kersten.pdf"
PG_UP = "docker compose -f env/postgres.yml"

# ------------------------------------------------------------------ part 1
S0 = """Each step of a plan asks the step below it for one row, and it asks again only when it needs another row. So `LIMIT 5` stops the scan after the fifth match, and the table is not read to its end.

The executor is the part of PostgreSQL that runs a plan. A plan is a tree of operators, and each operator does one job. For `SELECT id, amount_cents FROM payments WHERE amount_cents > 90000 LIMIT 5`, a scan reads `payments`, a filter keeps the rows over 90000, and a limit stops after 5 rows. `EXPLAIN` prints the tree with the root at the top.

Each operator has the same three calls:

1. `open()` gets the operator ready.
2. `next()` returns one row, or null at the end.
3. `close()` frees what the operator holds.

An operator gets its input with `next()` on its child. The limit calls the filter, and the filter calls the scan until a row passes. That row goes up, and the next call starts the chain again. No operator keeps a list of rows. This design is the iterator model, also called the Volcano model. The PostgreSQL docs call the executor "a demand-pull pipeline".

On the test Mac, with PostgreSQL 18.7, the scan read 62 rows for `LIMIT 5`: it returned 5 and removed 57. Without the limit, it read all 100,000 rows. In the data of the box, row 20 is the first row over 90000, and row 62 is the fifth.

Kotlin gives the same difference. `payments.asSequence().filter { it > 90_000 }.take(5)` stops after five matches. The same chain on a `List` builds each full list first.

The model has a limit. Some operators must read all of their input before they return the first row: a sort, and the build side of a hash join. Such an operator is a pipeline breaker, and a limit above it does not save that work.

Next action: run the box, and write how many rows you expect the scan to read before you look."""

def fig0(wide):
    return sequence(
        "Sequence with four parties: the query calls next on Limit, Limit calls next on Filter, and Filter calls next on "
        "Scan 20 times. Rows 1 to 19 fail the filter, and row 20, with 94580, goes up to the query. After the fifth row, "
        "row 62, Limit stops and calls next no more.",
        [(("Your query", "Query"), "sky"), ("Limit", "mint"), ("Filter", "mint"), ("Scan", "mint")],
        [("call", 0, 1, "next()"), ("call", 1, 2, "next()"), ("call", 2, 3, ("next(), 20 times", "next() x20")),
         ("reply", 3, 2, ("rows 1 to 20", "rows 1-20")), ("reply", 2, 1, ("row 20: 94580", "row 20")),
         ("reply", 1, 0, "row 20"),
         ("note", 1, ("after row 62: stop", "row 62: stop"), "acc", ("no more next() calls", "no more next()"))],
        wide=wide)

FIG0 = figure(
    "LIMIT stops the pull, so the scan reads 62 rows",
    "The calls for the first row of `LIMIT 5`, from the top to the bottom. Each `next()` returns one row.",
    fig0(True), fig0(False),
    "Run of the box on the test Mac: `Rows Removed by Filter: 57` and 5 rows returned. PostgreSQL checks the filter inside the Seq Scan node, but the pull is the same.")

TRY0 = psql("psql", r"""
CREATE TABLE merchants (id int PRIMARY KEY, name text, country text);
INSERT INTO merchants
  SELECT g, 'merchant-' || g, (ARRAY['NL','DE','FR','ES','IT'])[1 + g % 5]
  FROM generate_series(1, 1000) g;
CREATE TABLE payments (id bigint PRIMARY KEY, merchant_id int, amount_cents bigint);
INSERT INTO payments
  SELECT g, 1 + (g * 7919) % 1000, (g * 104729) % 100000
  FROM generate_series(1, 100000::bigint) g;
VACUUM ANALYZE merchants, payments;
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT id, amount_cents FROM payments WHERE amount_cents > 90000 LIMIT 5;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT id, amount_cents FROM payments WHERE amount_cents > 90000;
""")

# ------------------------------------------------------------------ part 2
S1 = """A nested loop join reads the inner side one time for each outer row. With no index, that is each pair of rows. With an index on the inner key, it is one lookup for each outer row.

The join of this part gives each payment the name of its shop: `m.id = p.merchant_id`. A join is an operator with two children, the outer side and the inner side. Its `next()` returns the next pair with equal keys.

The plain nested loop is the two `for` loops that each engineer writes first. For each outer row, it closes the inner side, opens it again, and compares each inner row. The work is outer rows times inner rows.

The box forces this plan. On the test Mac, PostgreSQL put the 1,000 merchants outside and scanned `payments` 1,000 times (`loops=1000`). It compared 100 million pairs to keep 100,000, and it printed `Rows Removed by Join Filter: 99900000`. Five runs took 2.2 to 2.8 seconds. The times change with the load of the computer.

The fix is a cheap inner side. With a B+tree index on `merchants.id`, each outer row costs one index lookup of a few pages. The buffer pool holds most of those pages. That plan is the index nested loop join. For 10 payments, the box shows 10 lookups and 10 merchant rows. For a small outer side, it is the best plan.

Read the counts with one rule. EXPLAIN gives a node that ran many times as an average for each run. `actual rows=1.00 loops=10` is 10 rows in total: multiply rows by loops.

A nested loop also works for any condition, such as `p.amount_cents > m.daily_limit_cents`. The other two join methods need an equal sign.

Next action: in the box, write the `loops` value that you expect for the inner index scan, then run it."""

def nl_panel(outer, outer_sub, inner, inner_sub, top_sub, acc):
    def draw(s, x, y):
        s.card(x + 85, y, 150, 46, "Nested Loop", "mint", sub=top_sub)
        s.line(x + 130, y + 50, x + 75, y + 86, "ln", True)
        s.line(x + 190, y + 50, x + 245, y + 86, "ln", True)
        s.card(x, y + 92, 150, 46, outer, "lilac", sub=outer_sub)
        s.card(x + 170, y + 92, 150, 46, inner, "acc" if acc else "lilac", sub=inner_sub)
    return draw

def fig1(wide):
    return compare(
        "Two plan trees of a nested loop join. Left, the plain nested loop: outer merchants, one scan; inner payments, "
        "1,000 full scans, so 100 million pairs. Right, the index nested loop: outer 10 payments; inner merchants, "
        "10 index lookups, so 10 pairs.", 150,
        ("Plain nested loop", nl_panel("merchants", "outer, 1 scan", "payments", "1,000 full scans", "100M pairs", True)),
        ("Index nested loop", nl_panel("payments", "outer, 10 rows", "merchants", "10 index lookups", "10 pairs", False)),
        wide=wide)

FIG1 = figure(
    "The inner side runs once for each outer row",
    "Two plans from the box, each with the outer side on the left and the inner side on the right.",
    fig1(True), fig1(False),
    "Runs of the box on the test Mac: `loops=1000` and 99,900,000 rows removed for the plain loop, `loops=10` for the index loop.")

TRY1 = psql("psql", r"""
SET max_parallel_workers_per_gather = 0;
SET enable_hashjoin = off;
SET enable_mergejoin = off;
SET enable_memoize = off;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT p.id, m.name FROM payments p JOIN merchants m ON m.id = p.merchant_id
  WHERE p.id <= 10;

SET enable_indexscan = off;
SET enable_bitmapscan = off;
SET enable_material = off;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF)
  SELECT m.country, sum(p.amount_cents)
  FROM payments p JOIN merchants m ON m.id = p.merchant_id GROUP BY m.country;
RESET ALL;
""")

# ------------------------------------------------------------------ part 3
S2 = """A hash join reads the smaller side into a hash table first. Then it reads the other side one row at a time and looks up each key, so each side is read one time.

Picture the cloakroom clerk of the lesson on joins. The clerk hangs the coats on rails by the last digit of the ticket. Then each guest sends the clerk to one rail, not along each coat. The coats on the rails are the build phase, and each guest is one probe.

1. Build: the join pulls each row of the build side into a hash table by its join key.
2. Probe: the join pulls one row of the probe side, looks up its key, and returns each match.

The build phase ends before the first row comes out, so the build side is a pipeline breaker. The probe side streams.

On the test Mac, PostgreSQL chose this plan for the sum of payments for each country. It built a table of the 1,000 merchants in 48 kB and read the 100,000 payments one time. Three runs took 14 to 18 ms. The forced plain nested loop of the same query took 2.2 to 2.8 seconds.

A hash join has two limits:

1. It works only for an equal sign. A hash table finds key 17. It cannot find the keys below 17.
2. The table needs memory. PostgreSQL 18 gives it `work_mem` times `hash_mem_multiplier`: 4MB times 2 on the test server.

If the build side does not fit, the join cuts the two sides into batches by hash value and writes them to temporary files. In the box, the join of 30,000 refunds used `Batches: 1` and 1663 kB. With `work_mem = '256kB'`, it used `Batches: 4` and 483 kB. Three runs took 10 to 11 ms with one batch and 15 to 18 ms with four.

The third method is the merge join. It walks two inputs that are sorted on the key, as you merge two sorted piles of cards. It is good when an index gives the order. Forced here, it sorted the payments on disk (`external sort  Disk: 2552kB`) and took 29 to 34 ms.

Next action: in the box, write which table you expect on the build side, then run it."""

def fig2(wide):
    return sequence(
        "Sequence with three parties: Hash Join reads all 1,000 merchants and builds a hash table of 48 kB. Then it "
        "calls next on payments, gets one payment row, and does one lookup in the table for each payment.",
        [("Hash Join", "mint"), ("merchants", "lilac"), ("payments", "lilac")],
        [("call", 0, 1, ("build: read all rows", "read all")), ("reply", 1, 0, ("1,000 rows", "1,000")),
         ("note", 0, ("hash table, 48 kB", "table, 48 kB"), "butter", ("Batches: 1", "1 batch")),
         ("call", 0, 2, "next()"), ("reply", 2, 0, ("one payment", "1 row")),
         ("note", 0, ("one lookup", "1 lookup"), "acc", ("then the next payment", "then next row"))],
        wide=wide)

FIG2 = figure(
    "Hash join reads all merchants first",
    "The calls of the hash join in the box, from the top to the bottom.",
    fig2(True), fig2(False),
    "Run of the box on the test Mac: `Buckets: 1024  Batches: 1  Memory Usage: 48kB`, 100,000 payments read one time.")

TRY2 = psql("psql", r"""
SET max_parallel_workers_per_gather = 0;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF)
  SELECT m.country, sum(p.amount_cents)
  FROM payments p JOIN merchants m ON m.id = p.merchant_id GROUP BY m.country;

SET enable_hashjoin = off;
SET enable_nestloop = off;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF)
  SELECT m.country, sum(p.amount_cents)
  FROM payments p JOIN merchants m ON m.id = p.merchant_id GROUP BY m.country;
RESET enable_hashjoin;
RESET enable_nestloop;

CREATE TABLE refunds AS
  SELECT g AS id, g * 3 AS payment_id, 500 AS amount_cents FROM generate_series(1, 30000::bigint) g;
VACUUM ANALYZE refunds;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF)
  SELECT sum(p.amount_cents - r.amount_cents) FROM payments p JOIN refunds r ON r.payment_id = p.id;
SET work_mem = '256kB';
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF)
  SELECT sum(p.amount_cents - r.amount_cents) FROM payments p JOIN refunds r ON r.payment_id = p.id;
RESET ALL;
""")

# ------------------------------------------------------------------ part 4 (the video "volcano-vs-vector" sits here)
S3 = """Pass 1,024 values in each `next()` call, and the cost of the call goes to the batch, not to each row. On the test Mac, that made the same filter and sum about 7 times faster.

Why is one row at a time slow? The comparison `amount > 9000` takes less than one nanosecond. The work around it takes more. Each operator calls `next()` on a child that it does not know, so the CPU cannot predict where the call goes. The filter also walks a small tree of expression nodes for each row.

The lab demo shows the cost. It adds up the amounts over 9000 of 10 million payments in memory, three ways:

1. Volcano: a scan, a filter and a sum, with one `next()` call for each row and each operator.
2. Vectorized: the same three operators, but `nextBatch()` returns an array of 1,024 amounts, and the filter is one loop over it.
3. A plain loop: the code that a person writes for this one query.

On the test Mac, with JDK 25, three runs gave these times for each row:

- Volcano: 6.13 to 6.20 ns.
- Batches: 0.80 to 0.82 ns.
- The plain loop: 0.25 to 0.26 ns.

The demo prints the best of 5 runs in CPU time.

A batch stores one column in one plain array. The loop over it has no calls inside, so the CPU can work on many rows at the same time. The compiler can also use SIMD instructions, which compare several values in one step.

The MonetDB/X100 paper (Boncz, Zukowski and Nes, CIDR 2005) gave the same result on a larger scale. Not measured here. Source: the paper.

TPC-H query 1 over about 6 million order lines took 26.6 seconds on MySQL 4.1, and the real arithmetic was under 10% of the time. X100 took 0.50 seconds, and a program written by hand took 0.22 seconds. Its batch size of about 1,000 was fastest. Above 8K values, a batch no longer fit in the CPU cache.

DuckDB runs each query this way, with vectors of 2,048 values. PostgreSQL 18 keeps one row for each call. Most of its queries read a few rows through an index, and there the call cost is too small to see.

Next action: run the demo, and write the ratio of the Volcano time to the batch time."""

def fig3(wide):
    return bars([("Volcano, 1 row", 6.16, "6.16 ns", "mint"), ("Batches of 1,024", 0.81, "0.81 ns", "mint"),
                 ("Plain loop", 0.25, "0.25 ns", "stone")], 6.5,
                "Bar chart of nanoseconds for each row: Volcano 6.16, batches of 1,024 0.81, plain loop 0.25.",
                1, wide=wide)

FIG3 = figure(
    "Batches cut the cost of each row about 7 times",
    "CPU time for each row of `sum(amount) WHERE amount > 9000` over 10 million payments, in nanoseconds.",
    fig3(True), fig3(False),
    "Middle run of three on the test Mac, JDK 25. Each run prints the best of 5. Your numbers can be different, and the order stays.")

# ------------------------------------------------------------------ part 5
S4 = """Compile one plan into one loop of machine code, and the calls go away. The compile takes time, so it pays only on a query that runs long.

A compiled engine generates code for one query. It cuts the plan at each pipeline breaker. Each piece (a scan, its filters, and the hash table or sum that it feeds) becomes one loop. The loop keeps the current row in CPU registers. It is the plain loop of the demo, written by the database.

HyPer did this in 2011 (Neumann, PVLDB 2011). Not measured here. Source: the paper. On query 1 of the TPC-CH test, HyPer took 35 ms, VectorWise 98 ms, MonetDB 72 ms, and a classic database 4,221 ms. The compile took 16 ms with LLVM and 1,556 ms with generated C++.

Which design wins? Kersten and five other authors built both into one test system (PVLDB 2018). Not measured here. Source: the paper.

The two were close on report queries. Compiled code runs fewer instructions. Vectorized code hides more of the wait for memory, so it wins on joins with large hash tables. SIMD helped only when the data was in the CPU cache.

PostgreSQL 18 shows the price of the compile. Its JIT compiles the expressions of a query and the decoding of rows with LLVM. It starts when the estimated cost of the query is above `jit_above_cost`, which is 100000 by default.

On the test Mac, five runs of the box gave these times for the sum over the 100,000 payments:

- JIT off: 7.2 to 8.0 ms.
- JIT on: 17.3 to 20.4 ms.
- JIT with optimization and inlining: 55 to 73 ms. Of that time, the `JIT:` part gave 48 to 66 ms to the compile. On a query of 10 seconds, that compile is small. On a lookup of 2 ms, it is most of the time.

PostgreSQL 19, released on 19 November 2026, has `jit` off by default. Source: the PostgreSQL 19 release notes.

No executor in this lesson chooses the plan. A fast executor with a bad plan is still slow.

Next action: run the box, and write which of the three runs you expect to be fastest."""

def fig4(wide):
    return bars([("JIT off", 7.8, "7.8 ms", "mint"), ("JIT on", 18.0, "18.0 ms", "mint"),
                 ("JIT, optimize, inline", 72.6, "72.6 ms", "butter")], 80,
                "Bar chart of the execution time of one sum over 100,000 rows: JIT off 7.8 ms, JIT on 18.0 ms, JIT with "
                "optimization and inlining 72.6 ms.", 2, wide=wide)

FIG4 = figure(
    "On a small query, compiling costs more",
    "`Execution Time` of `sum(amount_cents)` over 100,000 payments in PostgreSQL 18.7, in milliseconds.",
    fig4(True), fig4(False),
    "Middle run of three on the test Mac. The times change with the load of the computer.")

TRY4 = psql("psql", r"""
SET max_parallel_workers_per_gather = 0;
SELECT sum(amount_cents) FROM payments WHERE amount_cents > 9000;   -- warms the cache

SET jit = off;
EXPLAIN (ANALYZE, BUFFERS OFF) SELECT sum(amount_cents) FROM payments WHERE amount_cents > 9000;

SET jit = on;
SET jit_above_cost = 0;             -- compile even this cheap query
EXPLAIN (ANALYZE, BUFFERS OFF) SELECT sum(amount_cents) FROM payments WHERE amount_cents > 9000;

SET jit_optimize_above_cost = 0;    -- and optimize and inline it, as for an expensive one
SET jit_inline_above_cost = 0;
EXPLAIN (ANALYZE, BUFFERS OFF) SELECT sum(amount_cents) FROM payments WHERE amount_cents > 9000;
RESET ALL;
""")

L = {
 "id": "store-09",
 "format": 2,
 "title": "Query execution: iterators, joins and vectors",
 "minutes": 65,
 "goal": "By the end, you can read in EXPLAIN ANALYZE how a plan pulls rows. You can predict the work of a nested loop, hash or merge join. You can also say when batches or a compiled query beat one row at a time.",
 "before": [
  {"id": "store-07", "idea": "EXPLAIN ANALYZE runs a query and prints its plan tree, with the real rows and loops of each node."},
  {"id": "store-04", "idea": "A B+tree finds one key in a few page reads, so a lookup costs almost nothing next to a full scan."},
  {"id": "sql-03", "idea": "A hash join puts one side in a hash table, and it looks up each row of the other side there."}
 ],
 "warmup": {
  "q": "A table of 100,000 payments has no index on `amount_cents`, and about 1 payment in 10 is over 90000. How many rows does PostgreSQL read for `SELECT id FROM payments WHERE amount_cents > 90000 LIMIT 5`?",
  "options": ["All 100,000, to check each row first", "About 60, then it stops",
              "Exactly 5", "About 10,000: each match, then it keeps 5"],
  "answer": 1,
  "why": "On the test Mac, the scan read 62 rows: it returned 5 and removed 57. The limit asks for one row at a time, and after the fifth row it asks no more. Exactly 5 needs an index that finds only the matching rows."
 },
 "sections": [
  {"h": "A plan pulls one row at a time", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Executor (a demand-pull pipeline)", "url": PG + "executor.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"}],
   "try": {"title": "Watch LIMIT stop a scan", "minutes": 4,
    "steps": [f"From the `labs` folder, start PostgreSQL 18: `{PG_UP} up -d --wait`.",
              f"Open psql: `{PG_UP} exec db psql -U sfz`.",
              "Run the box. It makes `merchants` and `payments` for each box of this lesson.",
              "Compare the two plans: the rows that the scan returned and removed."],
    "code": TRY0,
    "expect": "```text\n Limit (actual rows=5.00 loops=1)\n   ->  Seq Scan on payments (actual rows=5.00 loops=1)\n         Filter: (amount_cents > 90000)\n         Rows Removed by Filter: 57\n\n Seq Scan on payments (actual rows=9999.00 loops=1)\n   Filter: (amount_cents > 90000)\n   Rows Removed by Filter: 90001\n```\n\nWith the limit, the scan read 62 rows and stopped. Without it, the scan read 100,000 rows. `max_parallel_workers_per_gather = 0` keeps each plan in one process, so the trees stay small. The setup output is not shown."}},
  {"h": "Nested loop: each pair, or one lookup", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Planner/optimizer (the three join methods)", "url": PG + "planner-optimizer.html", "kind": "docs"}],
   "try": {"title": "Count the work of two nested loops", "minutes": 4,
    "steps": ["Run the first EXPLAIN. It turns off the other join methods and joins 10 payments to their merchants.",
              "Write the value of `Rows Removed by Join Filter` that you expect for the second EXPLAIN.",
              "Run the rest of the box. The second EXPLAIN takes some seconds."],
    "code": TRY1,
    "expect": "The index nested loop:\n\n```text\n Nested Loop (actual rows=10.00 loops=1)\n   ->  Index Scan using payments_pkey on payments p (actual rows=10.00 loops=1)\n         Index Cond: (id <= 10)\n         Index Searches: 1\n   ->  Index Scan using merchants_pkey on merchants m (actual rows=1.00 loops=10)\n         Index Cond: (id = p.merchant_id)\n         Index Searches: 10\n```\n\nThe plain nested loop, shortened:\n\n```text\n         ->  Nested Loop (actual rows=100000.00 loops=1)\n               Join Filter: (m.id = p.merchant_id)\n               Rows Removed by Join Filter: 99900000\n               ->  Seq Scan on merchants m (actual rows=1000.00 loops=1)\n               ->  Seq Scan on payments p (actual rows=100000.00 loops=1000)\n Execution Time: 2405.268 ms\n```\n\nFive runs on the test Mac took 2196 to 2805 ms. An `enable_*` setting only tells the planner to avoid a kind of plan. Do not set one on a real server: `RESET ALL` puts them back."}},
  {"h": "Hash join: build once, probe each row", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Resource consumption (work_mem, hash_mem_multiplier)", "url": PG + "runtime-config-resource.html", "kind": "docs"}],
   "try": {"title": "Hash join, merge join and a spill", "minutes": 5,
    "steps": ["Run the first two EXPLAINs: the plan of the planner, then a forced merge join.",
              "Write what the merge join must do first, and check it in the plan.",
              "Run the rest. Compare the `Batches` value of the two Hash nodes."],
    "code": TRY2,
    "expect": "The plan of the planner, shortened:\n\n```text\n   ->  Hash Join (actual rows=100000.00 loops=1)\n         Hash Cond: (p.merchant_id = m.id)\n         ->  Seq Scan on payments p (actual rows=100000.00 loops=1)\n         ->  Hash (actual rows=1000.00 loops=1)\n               Buckets: 1024  Batches: 1  Memory Usage: 48kB\n```\n\nThe merge join reads the merchants in key order through `merchants_pkey`, and it sorts the payments first: `Sort Method: external sort  Disk: 2552kB`. The refunds join shows `Buckets: 32768  Batches: 1  Memory Usage: 1663kB`, then `Buckets: 16384  Batches: 4  Memory Usage: 483kB` with 256 kB. On the test Mac, three runs took 14 to 18 ms for the hash join and 29 to 34 ms for the merge join. The rows, loops and batches do not change between runs."}},
  {"h": "Batches: one call for 1,024 rows", "body": S3, "figure": FIG3,
   "refs": [{"title": "Boncz, Zukowski, Nes: MonetDB/X100, Hyper-Pipelining Query Execution (CIDR 2005)", "url": X100, "kind": "read"},
            {"title": "DuckDB 2.0 docs: Vector (STANDARD_VECTOR_SIZE)", "url": "https://duckdb.org/docs/2.0/internals/vector.html", "kind": "docs"}],
   "try": {"title": "Time rows against batches", "minutes": 3,
    "steps": ["Read `VectorDemo.kt`: the same sum as a Volcano pipeline, as batches of 1,024, and as one plain loop.",
              "Write the ratio that you expect between the Volcano time and the batch time.",
              "From the `labs` folder, run the demo with the command of the box. It needs no Docker."],
    "code": kt(VECTOR_DEMO, "sfz.store.l09.demo.VectorDemoKt"),
    "expect": "```text\nrows: 10,000,000   matching sum: 9,490,500,000\nplan             cpu ms     ns/row\nvolcano            61.6       6.16\nvectorized          8.0       0.80\nplain loop          2.5       0.25\n```\n\nOn the test Mac, three runs gave 61.3 to 62.0 ms for Volcano and 8.0 to 8.2 ms for batches: about 7.6 times. Your CPU and your JDK give other numbers, and the order stays. The first run also compiles the demo."}},
  {"h": "Compiled queries pay to compile", "body": S4, "figure": FIG4,
   "refs": [{"title": "Neumann: Efficiently Compiling Efficient Query Plans for Modern Hardware (PVLDB 2011)", "url": HYPER, "kind": "read"},
            {"title": "Kersten et al.: Everything You Always Wanted to Know About Compiled and Vectorized Queries But Were Afraid to Ask (PVLDB 2018)", "url": KERSTEN, "kind": "read"},
            {"title": "PostgreSQL 18: Why JIT?", "url": PG + "jit-reason.html", "kind": "docs"},
            {"title": "PostgreSQL 19 release notes", "url": "https://www.postgresql.org/docs/19/release-19.html", "kind": "docs"}],
   "try": {"title": "Watch PostgreSQL compile a query", "minutes": 4,
    "steps": ["In psql, run the box: the same sum with JIT off, with JIT on, and with optimization and inlining.",
              "Write which run you expect to be fastest. Then compare each `Execution Time` with the `Total` of `Timing:`.",
              f"At the end of this lesson, stop and delete the database: `{PG_UP} down -v`."],
    "code": TRY4,
    "expect": "The plan is the same in the three runs. Shortened:\n\n```text\n Aggregate  (cost=2114.51..2114.52 rows=1 width=32) (actual time=8.001..8.001 rows=1.00 loops=1)\n   ->  Seq Scan on payments  (cost=0.00..1887.00 rows=91002 width=8) (actual time=0.008..4.792 rows=90999.00 loops=1)\n         Filter: (amount_cents > 9000)\n         Rows Removed by Filter: 9001\n Execution Time: 8.012 ms\n\n JIT:\n   Functions: 5\n   Options: Inlining false, Optimization false, Expressions true, Deforming true\n Execution Time: 20.433 ms\n\n JIT:\n   Functions: 5\n   Options: Inlining true, Optimization true, Expressions true, Deforming true\n   Timing: Generation 0.142 ms (Deform 0.057 ms), Inlining 38.037 ms, Optimization 10.295 ms, Emission 8.796 ms, Total 57.270 ms\n Execution Time: 64.288 ms\n```\n\nJIT made this small query slower. Your times can be different, and the order stays. `EXPLAIN` prints the `JIT:` part only with costs, so this box keeps them."}}
 ],
 "analogy": "Your service reads a partner API that returns items page by page, with a `next` cursor. You ask for the next page only when you need more items. A job that needs 5 items stops after the first page: that is `next()` and `LIMIT`. With a page size of 1, each item pays for a full call, and the job spends its time on calls. With a page size of 1,000, one call carries 1,000 items: that is a batch. The picture breaks at the cost: an executor call takes nanoseconds, not a network trip, and it matters only over millions of rows.",
 "in_your_world": "You meet the executor each time you read EXPLAIN ANALYZE on a slow endpoint. A `Nested Loop` with a large `loops` on its inner node frequently explains a query that is fast in a test and slow in production. A `Hash` node with `Batches` above 1 tells you that `work_mem` was too small for that join. If you run reports on DuckDB or a cloud warehouse, they run vectorized, so scans of millions of rows are fast there.",
 "mistake": "The usual mistake is to see a slow `Nested Loop` and set `enable_nestloop = off` for the full server. That one query gets faster, and many other queries lose their index nested loops and scan full tables. The real cause is frequently a bad row estimate: the planner expected 10 outer rows and got 100,000. Fix the estimate with `ANALYZE`, extended statistics or an index. If you must use the setting, use `SET LOCAL` in the one transaction.",
 "compare": {
  "title": "One filter, two ways to run it",
  "a": {"label": "Volcano", "lang": "kotlin", "title": "one row for each call",
        "src": block(OPS, "class Filter(")},
  "b": {"label": "Vectorized", "lang": "kotlin", "title": "1,024 rows for each call", "src": block(VEC, "override fun nextBatch(): Batch? {\n        while")},
  "note": "The two filters return the same rows, and a caller above pulls both. The Volcano filter makes two calls for each row and works on a list of boxed values. The vectorized filter makes one call for each batch, and it spends its time in a loop over a `LongArray`. The price is that each operator must work on batches, so LIMIT and joins are harder to write."
 },
 "worked": {
  "title": "Trace a hash join on seven rows",
  "steps": [
   {"say": "Take three shops on the build side and four payments on the probe side. One payment has a null merchant. The join is `HashJoin(build = merchants, probe = payments, buildKey = 0, probeKey = 1)`.", "lang": "text",
    "code": "merchants (id, name):    (1, Acme)  (2, Bolt)  (3, Cord)\npayments (id, merchant): (p1, 2)  (p2, null)  (p3, 1)  (p4, 2)"},
   {"say": "`open()` runs the build phase. It pulls each row of the build side into a hash table from key to rows, and then it opens the probe side. No payment is read yet.", "lang": "text",
    "code": "table = {1: [(1, Acme)], 2: [(2, Bolt)], 3: [(3, Cord)]}"},
   {"say": "Each `next()` first returns a waiting match of the current probe row. With no match left, it pulls the next probe row and looks up its key one time.", "lang": "text",
    "code": "next() -> pulls p1, key 2      -> (2, Bolt, p1, 2)\nnext() -> pulls p2, key null   -> no lookup\n          pulls p3, key 1      -> (1, Acme, p3, 1)\nnext() -> pulls p4, key 2      -> (2, Bolt, p4, 2)\nnext() -> probe returns null   -> null"},
   {"say": "Count the work. The hash join read 3 build rows and 4 probe rows, and it did 3 lookups. A nested loop on the same inputs compares 4 times 3 pairs. At the scale of the boxes, that is 101,000 rows read against 100 million pairs.", "lang": "text",
    "code": "hash join:    3 build rows + 4 probe rows, 3 lookups\nnested loop:  4 outer rows x 3 inner rows = 12 pairs"}
  ]
 },
 "lab": {
  "title": "Build a Volcano executor with joins and a vectorized filter",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l09/Operators.kt", f"{lab}/main/kotlin/sfz/store/l09/Vectors.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 11 tests failed.",
   "Read `Operator`, `Scan` and `Unary` in `Operators.kt`, and the `Counting` wrapper at the top of `ExecutorTest.kt`.",
   "Write `next()` of `Filter`, `Project` and `Limit`. Run the tests: the pipeline and limit tests pass.",
   "Write `open()` and `next()` of `NestedLoopJoin`, then of `HashJoin`. Run the tests: the join tests pass.",
   "Write `BatchFilter.nextBatch()` in `Vectors.kt`. Run the tests until all 11 pass."
  ],
  "hints": [
   "`Limit.next()` checks its count before it calls `child.next()`. If it calls first, it pulls one row too many, and the limit test counts the rows of the scan.",
   "In `NestedLoopJoin`, keep the current outer row in `outer`. When the inner side returns null, take the next outer row, then `right.close()` and `right.open()`.",
   "In `HashJoin`, keep an `Iterator<Row>` of the matches of the current probe row: one probe row can match many build rows."
  ],
  "done_when": "All 11 tests in `ExecutorTest` pass."
 },
 "drill": {
  "title": "Write a nested loop join from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `open()` and `next()` of `NestedLoopJoin(left, right, leftKey, rightKey)` on the `Operator` interface. It returns `leftRow + rightRow` for each pair with equal keys that are not null, and it scans the right side again for each left row. Then say how many times the right side opens for 100 left rows. Compare with the answer.",
  "answer": {"lang": "kotlin", "src": part(OPS, "    private var outer: Row? = null", "    override fun close()").rsplit("override fun close()", 1)[0].rstrip() + "\n\n// 100 left rows: the right side opens 100 times (one time in open, then 99 rescans).\n"}
 },
 "recap": [
  "Each operator asks its child for one row with `next()`, so `LIMIT 5` stopped the scan after 62 rows.",
  "A plain nested loop compared 100 million pairs in over 2 seconds, and an inner index gives one lookup for each outer row.",
  "A hash join reads each side one time, and it writes batches to disk when its table does not fit in memory.",
  "Batches of 1,024 values pay the cost of a call one time for each batch, and the demo ran about 7 times faster.",
  "A compiled query runs one loop with no calls, but the compile cost made a small PostgreSQL query slower."
 ],
 "quiz": [
  {"q": "An endpoint joins 20 orders to their customers. EXPLAIN shows `Nested Loop` with `Index Scan using customers_pkey ... (actual rows=1.00 loops=20)`. What is the work on `customers`?",
   "options": ["20 index lookups, 20 rows in total", "20 full scans of `customers`",
               "One lookup that returns 1 row", "One scan, because the average is 1.00"],
   "answer": 0,
   "why": "EXPLAIN gives a node that ran many times as an average for each run. Multiply rows by loops: 1.00 times 20 is 20 rows from 20 lookups. That is the index nested loop, the best plan for a small outer side."},
  {"q": "A report joins 5 million events to 2 million sessions on `session_id`, with no index. EXPLAIN shows `Hash` with `Batches: 16`. What does it tell you?",
   "options": ["The planner chose the wrong join method", "The hash join reads each side 16 times",
               "The hash table did not fit, so batches went to disk", "PostgreSQL ran the join in 16 parallel workers"],
   "answer": 2,
   "why": "A hash table gets `work_mem` times `hash_mem_multiplier`. When the build side is larger, the join cuts the two sides into batches by hash value and writes them to temporary files. The join still finishes, with more disk work. A larger `work_mem` for that query gives `Batches: 1`."},
  {"q": "A support screen finds 10 rows through an index. A teammate wants a vectorized engine for it, because batches made a report 7 times faster. What do you say?",
   "options": ["Yes, batches make each query about 7 times faster", "No, a vectorized engine cannot use an index",
               "Yes, because the CPU uses SIMD for 10 rows", "No, the call cost of 10 rows is too small to see"],
   "answer": 3,
   "why": "The gain of a batch is the cost of the calls, and that cost matters only over millions of rows. The demo saved about 5 ns for each row. For 10 rows, that is 50 ns in a request of milliseconds."},
  {"q": "A query joins `payments` to `merchants` for one day. The planner expected 10 payments and chose a nested loop. 100,000 payments came, and the query took seconds. What is the best first fix?",
   "options": ["Set `enable_nestloop = off` for the server", "Fix the estimate: run `ANALYZE` or add statistics",
               "Add an index on `merchants.name`", "Raise `work_mem` so that the join fits"],
   "answer": 1,
   "why": "The method came from a wrong row count. A server-wide `enable_nestloop = off` takes the index nested loop away from many good queries. The lesson on query optimization shows where the estimates come from."},
  {"q": "A hash join needs its hash table, and the probe side reads pages of `payments` again and again in other queries. Which part of PostgreSQL keeps those pages in memory, so that a second scan reads few blocks from disk?",
   "options": ["The hash table of the join", "The buffer pool",
               "The JIT compiler", "The write-ahead log"],
   "answer": 1,
   "why": "The buffer pool caches pages of tables and indexes in shared memory. The hash table lives only for one join, in `work_mem`. That is also why an index lookup inside a nested loop costs little: most of its pages are already in the buffer pool.",
   "from": "store-03"}
 ],
 "terms": [
  {"term": "Executor", "plain": "The part of the database that runs a plan and returns the rows."},
  {"term": "Iterator model (Volcano model)", "plain": "Each operator has `open`, `next` and `close`, and `next` pulls one row from its child."},
  {"term": "Pipeline breaker", "plain": "An operator that reads all of its input before it returns the first row, such as a sort or the build of a hash join."},
  {"term": "Nested loop join", "plain": "A join that reads the inner side one time for each outer row; with an index, one lookup for each outer row."},
  {"term": "Hash join", "plain": "A join that puts one side in a hash table (build), then looks up each row of the other side (probe)."},
  {"term": "Merge join", "plain": "A join that walks two inputs sorted on the key, side by side."},
  {"term": "Vectorized execution", "plain": "Each `next` call returns a batch of values stored by column, and operators loop over arrays."},
  {"term": "JIT compilation", "plain": "Compiling the code of one query while the database runs, to remove the cost of interpretation."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the same join took more than 2 seconds in one plan and 15 ms in another. Explain what each plan did, and what you look for in EXPLAIN ANALYZE.",
  "answer": "The slow plan was a plain nested loop. For each of the 1,000 merchants it scanned all 100,000 payments, so it compared 100 million pairs, and EXPLAIN shows `loops=1000` on the inner scan and 99,900,000 rows removed. The fast plan was a hash join. It read the 1,000 merchants into a hash table one time and read each payment one time with one lookup. In EXPLAIN ANALYZE, I multiply rows by loops on each inner node, and I check `Batches` on each Hash node."
 },
 "deeper": {
  "minutes": 10,
  "body": "GROUP BY runs as a hash aggregate (a hash table from each group to its totals) or as a sort and a group aggregate. A sort that does not fit in `work_mem` writes sorted runs to disk and merges them: `Sort Method: external merge` in the second box.\n\nMemoize, since PostgreSQL 14, puts a small cache in front of the inner side of a nested loop. When 100,000 payments share 1,000 merchants, the inner lookup runs one time for each different key. The second box turns it off to show the plain loops.\n\nA compiled pipeline pushes rows. The loop of the scan pushes each row into the filter and the hash table, and no parent asks for it. Many vectorized engines push batches too.\n\nVelox (Meta, PVLDB 2022) and Apache DataFusion are vectorized engines that other systems use as libraries. The track \"Batch processing and analytics\" meets them where Spark runs."
 },
 "sources": [
  {"title": "PostgreSQL 18: Executor", "url": PG + "executor.html"},
  {"title": "Boncz, Zukowski, Nes: MonetDB/X100 (CIDR 2005)", "url": X100},
  {"title": "Neumann: Efficiently Compiling Efficient Query Plans for Modern Hardware (PVLDB 2011)", "url": HYPER},
  {"title": "Kersten et al.: Compiled and Vectorized Queries (PVLDB 2018)", "url": KERSTEN}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/store09_stage.py)
from store09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
