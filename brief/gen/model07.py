"""Lesson model-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model07.py

The running example: the referral forest of the course database `course` (labs/env/postgres.yml, PostgreSQL 18.7):
`customers.referred_by` points at the customer who invited each one. The money graph comes from `ledger_entries`.
The large data set (schema `big`, 50,000 customers) serves the timing. Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs are listed in
brief/retrofit/model-07.md. The video "Round after round of phone calls" sits on part 2 (index 1).
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, flow, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def sql(path):
    """An SQL file of the lab, read from disk, with its comment lines left out."""
    lines = read(path).splitlines()
    body = "\n".join(l for l in lines if not l.lstrip().startswith("--")).strip() + "\n"
    return {"lang": "sql", "title": path.rsplit("/", 1)[1], "src": body, "file": path}


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"
SOL = f"{lab}/solution/resources/sfz/model/l07"

# ------------------------------------------------------------------ part 1
S0 = """Write the walk down a chain of invitations as a loop, because a fixed number of joins misses each level that you did not write.

The table `customers` of the course database has 13 rows. Its column `referred_by` holds the id of the customer who invited each one, or NULL when nobody did. The pointers make trees: each customer has at most one parent and any number of children. A customer with no parent is a root. The seed data has five roots (1, 2, 7, 9 and 11), so it holds a forest of five trees. The depth of a customer is the number of steps down from the root.

One level is one query: `WHERE referred_by = 1` gives Chloe (3) and Elena (5), the two people that Asha invited. The next level is a self join, a join of `customers` with itself, from the lesson "Joins, including semi and anti joins". Each further level needs one more join. Ben (2) invited Daniel (4), who invited Hugo (8), who invited Mateo (13). On the test Mac, the query with two joins under Ben returned one row: `4 | 8 | 13`.

That query knows the depth before it runs. When Mateo invites somebody, the chain gets a fourth level, and the query with two joins misses the new customer. It gives no error. The list is one person short.

In Kotlin, you write a loop for this:

```kotlin
var frontier = listOf(1L)                         // start from Asha
val downline = mutableListOf<Long>()
while (frontier.isNotEmpty()) {
    frontier = customers.filter { it.referredBy in frontier }.map { it.id }
    downline += frontier                          // one turn = one self join
}
```

Each turn finds the children of the customers that the turn before found. The loop stops when a turn finds nobody. Nothing in it knows the depth. The next part writes the same loop in SQL.

Next action: run the three queries of the box, and count the joins that a fourth level needs."""


def forest(wide):
    nodes = {1: ("Asha", 0, 0.5), 3: ("Chloe", 1, 0), 5: ("Elena", 1, 1), 6: ("Farid", 2, 0), 10: ("Jonas", 2, 1),
             2: ("Ben", 0, 2), 4: ("Daniel", 1, 2), 8: ("Hugo", 2, 2), 13: ("Mateo", 3, 2),
             7: ("Grace", 0, 3), 12: ("Lena", 1, 3), 9: ("Ivy", 0, 4), 11: ("Kofi", 0, 5)}
    parent = {3: 1, 5: 1, 6: 3, 10: 5, 4: 2, 8: 4, 13: 8, 12: 7}
    if wide:
        s = Svg(700, 300, "The referral forest of 13 customers in five trees. Asha (1) has Chloe (3) and Elena (5), "
                          "who have Farid (6) and Jonas (10). Ben (2) has Daniel (4), Hugo (8) and Mateo (13) in one "
                          "chain, three levels deep. Grace (7) has Lena (12). Ivy (9) and Kofi (11) are alone.")
        cw, ch, x0, gap, y0, dy = 96, 40, 18, 112, 34, 66
        lab_ = lambda i: f"{nodes[i][0]} {i}"
    else:
        s = Svg(340, 300, "The referral forest of 13 customers in five trees, by id. Ben's chain 2, 4, 8, 13 is "
                          "three levels deep.")
        cw, ch, x0, gap, y0, dy = 44, 36, 12, 54, 34, 66
        lab_ = lambda i: str(i)
    pos = {}
    for i, (_, d, c) in nodes.items():
        pos[i] = (x0 + c * gap, y0 + d * dy)
    for c, p in parent.items():
        (px, py), (cx, cy) = pos[p], pos[c]
        s.line(px + cw / 2, py + ch, cx + cw / 2, cy, "ln")
    for i, (x, y) in pos.items():
        s.card(x, y, cw, ch, lab_(i), "acc" if i == 13 else ("lilac" if nodes[i][1] == 0 else "stone"))
    s.text(x0 + 2 * gap + cw / 2, 18, "depth 0", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "Five trees, and Ben's chain is three levels deep",
    "Each card is a customer, and each line goes down from the customer who invited the one below. The top row is the roots.",
    forest(True), forest(False),
    "From `SELECT customer_id, full_name, referred_by FROM customers` on the test Mac. The query with two joins under Ben reaches Mateo, and a new customer under Mateo needs a third join.")

# ------------------------------------------------------------------ part 2 (the video "recursive-cte" sits here)
S1 = """Write the loop as `WITH RECURSIVE`. An anchor gives the start rows, and a recursive term takes one step from the rows of the last round.

```sql
WITH RECURSIVE downline AS (
    SELECT customer_id, full_name, 0 AS depth          -- anchor: the start
    FROM customers WHERE customer_id = 1
  UNION ALL
    SELECT c.customer_id, c.full_name, d.depth + 1     -- recursive term: one level down
    FROM customers c
    JOIN downline d ON c.referred_by = d.customer_id
)
SELECT * FROM downline;
```

`WITH` gives a query a name, as in the lesson "Subqueries and common table expressions". `RECURSIVE` lets that named query read itself. PostgreSQL runs it with a working table, which holds the rows of the last round:

1. Run the anchor. Put its rows in the result and in the working table.
2. Run the recursive term on the working table. Where the term says `downline`, it reads that table only.
3. Add the new rows to the result. They become the new working table.
4. Do steps 2 and 3 again until a round gives no rows.

So nothing calls itself. The PostgreSQL 18 docs say that such queries "are evaluated iteratively". From the five roots, round 1 found 3, 4, 5 and 12, round 2 found 6, 8 and 10, and round 3 found Mateo. Round 4 found nobody, and the loop stopped with 13 rows. `EXPLAIN ANALYZE` shows the rounds as `loops=4` on the step `WorkTable Scan`.

On the large data set, the same walk over 50,000 customers ran the recursive term 8 times (7 rounds found rows). Three runs took 36, 38 and 51 ms on the test Mac.

Two rules follow. First, a round sees the last round only, so it cannot count. With `count(*)` in the recursive term, PostgreSQL refused: `aggregate functions are not allowed in a recursive query's recursive term`. Count in the main query, after the loop.

Second, the loop stops only on an empty round. PostgreSQL has no limit on the rounds. The SQL Server docs give a server-wide default of 100 levels (`MAXRECURSION`).

The loop can also make rows from nothing, such as one row for each day of a month. The anchor is the first day, and the recursive term adds one day until the last. A LEFT JOIN attaches the payments.

Next action: run the box, then predict the rounds that the walk from Ben needs."""

ROUNDS = [("anchor", "1, 2, 7, 9, 11", "lilac"), ("round 1", "3, 4, 5, 12", "stone"), ("round 2", "6, 8, 10", "stone"),
          ("round 3", "13", "stone"), ("round 4", "nobody: stop", "acc")]


def rounds_wide():
    s = Svg(700, 72, "Flow of five stages: the anchor finds the roots 1, 2, 7, 9 and 11; round 1 finds 3, 4, 5 and 12; "
                     "round 2 finds 6, 8 and 10; round 3 finds 13; round 4 finds nobody, and the loop stops.")
    for i, (t, sub, hue) in enumerate(ROUNDS):
        x = 10 + i * 139
        s.card(x, 8, 124, 56, t, hue, sub=sub)
        if i:
            s.line(x - 13, 36, x - 3, 36, "ln", True)
    return s.svg()


FIG1 = figure(
    "The loop stops when a round finds nobody",
    "The working table of each round, for the walk from the five roots. Each round reads only the round before it.",
    rounds_wide(),
    flow("Flow: anchor 1, 2, 7, 9, 11; round 1 finds 3, 4, 5, 12; round 2 finds 6, 8, 10; round 3 finds 13; round 4 "
         "finds nobody and the loop stops.",
         [("anchor", "1, 2, 7, 9, 11", "lilac"), ("round 1", "3, 4, 5, 12", "stone"), ("round 2", "6, 8, 10", "stone"),
          ("round 3", "13", "stone"), ("round 4", "nobody: stop", "acc")], wide=False),
    "From a GROUP BY on the depth of the walk, and `loops=4` in its plan, on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """Carry the path from the root down the walk, and sort by it. Then each customer comes right after the customer who invited them.

The rows of a recursive CTE have no order that you can trust. On the test Mac, they came out round by round: 1, then 3 and 5, then 6 and 10. That is breadth-first order, one full level after the other. A printed tree needs depth-first order: 1, 3, 6, then 5, 10. It goes down one branch to the bottom before the next branch.

A column that the recursive term computes travels down the tree. `d.depth + 1` does that for the depth. Do the same with the path, the list of ids from the root to the row:

```sql
SELECT customer_id, 0 AS depth, ARRAY[customer_id] AS path ...     -- anchor
SELECT c.customer_id, d.depth + 1, d.path || c.customer_id ...     -- recursive term
```

`ARRAY[customer_id]` makes an array with one element. `||` adds an element to its end, so Farid's path is `{1,3,6}`. PostgreSQL compares two arrays element by element, as a dictionary compares words letter by letter. So `ORDER BY path` puts `{1,3}` and `{1,3,6}` before `{1,5}`, which is depth-first. The path also gives the root: `path[1]`, because array elements start at 1.

PostgreSQL 18 also has a standard clause for the sort key. Write `SEARCH DEPTH FIRST BY customer_id SET ord` after the closing bracket of the CTE, then `ORDER BY ord`. With `BREADTH FIRST`, `ord` became pairs such as `(1,3)`: the depth, then the id. The hand-made path works in more databases, and you can read it.

The same loop walks up. Turn the join around: start from Mateo, and join each row to its inviter, `c.customer_id = u.referred_by`. The walk returned 13, 8, 4 and Ben (2), whose `referred_by` is NULL. A comparison with NULL is never true, from the lesson "The relational model, keys and NULL", so the next round was empty. A walk up finds at most one row in each round.

Next action: run the box, and check that each customer comes right after their inviter."""


def order(depth_first):
    def draw(s, x, y):
        rows = ([(1, 0), (3, 1), (6, 2), (5, 1), (10, 2)] if depth_first else [(1, 0), (3, 1), (5, 1), (6, 2), (10, 2)])
        for k, (i, d) in enumerate(rows):
            hue = "acc" if (depth_first and i == 6) else ("lilac" if d == 0 else "stone")
            s.card(x + 60 + d * 40, y + k * 34, 120, 28, f"{i}   depth {d}", hue)
    return draw


L2 = ("Two orders of Asha's tree. Breadth-first, the walk gives 1, 3, 5, 6, 10: one level after the other. Sorted by "
      "the path, it gives 1, 3, 6, 5, 10: Farid comes right after Chloe, who invited him.")
FIG2 = figure(
    "Sorted by the path, Farid comes right after Chloe",
    "Asha's tree in two orders. A card moves right with its depth.",
    compare(L2, 166, ("Round by round", order(False)), ("ORDER BY path", order(True))),
    compare(L2, 166, ("Round by round", order(False)), ("ORDER BY path", order(True)), wide=False),
    "From the walk down from Asha on the test Mac, without and with `ORDER BY path`.")

# ------------------------------------------------------------------ part 4
S3 = """Guard each walk over data that people can edit with a `CYCLE` clause or a path check. A loop in the data makes a plain walk run until something cancels it.

The table refuses a customer who invited themselves (`CHECK (referred_by <> customer_id)`). It cannot see a longer loop. One UPDATE can record Asha as invited by Farid, two levels below her. The test of the box does that inside a transaction. Then the walk goes 1, 3, 6, 1, 3, 6, and the working table is never empty. With `statement_timeout` at 3 seconds, the plain walk failed after 3 seconds: `canceling statement due to statement timeout`.

A tree is one kind of graph: nodes joined by edges. In a general graph, the edges can make a cycle, a path that comes back to its start. Money makes such a graph. In the ledger of the course database, Farid's account 106 paid the shop account 304, and 304 refunded 106.

There are three ways to stop the walk:

1. `UNION` in place of `UNION ALL`. UNION drops a new row that equals a row of the result. With the id alone in each row, the walk returned 1, 3, 5, 6 and 10, and stopped. Add a depth column, and the rows are no longer equal. With a cap of 20 levels, the same walk gave 35 rows.
2. A path check in the recursive term: `WHERE c.customer_id <> ALL (d.path)`, so the walk never steps on a node of its own path.
3. `CYCLE customer_id SET is_cycle USING path` after the closing bracket. The docs say that it adds the two columns `is_cycle` and `path`. The walk gave 6 rows. The last one was Asha again at depth 3, with `is_cycle` true, and the walk did not follow it.

The path methods stop a loop along one path. They do not remember a node that another path found. In the money graph, the walk from account 106 gave 8 rows for 5 accounts, because some accounts have more than one route. So group after the loop: `GROUP BY account_id` with `min(hops)`. The lab does that.

Next action: run the box, and find the row with `is_cycle = t`."""

FIG3 = figure(
    "CYCLE marks the row that comes back to Asha, and stops there",
    "The rows of the walk from Asha after one UPDATE makes Farid her inviter, from left to right along one path.",
    flow("Flow in four stages along one path: Asha at depth 0, Chloe at depth 1, Farid at depth 2, then Asha again at "
         "depth 3, marked is_cycle true, where the walk stops.",
         [("Asha", "depth 0", "lilac"), ("Chloe", "depth 1", "stone"), ("Farid", "depth 2", "stone"),
          ("Asha again", "is_cycle = t", "acc")]),
    flow("Flow: Asha at depth 0, Chloe at depth 1, Farid at depth 2, Asha again at depth 3 marked is_cycle true.",
         [("Asha", "depth 0", "lilac"), ("Chloe", "depth 1", "stone"), ("Farid", "depth 2", "stone"),
          ("Asha again", "depth 3, is_cycle = t: not followed", "acc")], wide=False),
    "From the CYCLE walk inside the transaction of the box on the test Mac. Elena (depth 1) and Jonas (depth 2) are on the other path.")

# ------------------------------------------------------------------ part 5
S4 = """Know that standard SQL now has a graph pattern for this walk, and that PostgreSQL 18 does not run it. On PostgreSQL, the recursive CTE is the tool.

The SQL standard of 2023 (ISO/IEC 9075:2023) added a part 16, Property Graph Queries, called SQL/PGQ. A property graph is a graph whose nodes and edges carry named values, such as the id of an account. SQL/PGQ brings two things:

1. `CREATE PROPERTY GRAPH` says which tables hold the nodes and which hold the edges. It copies no data. It is a definition over the tables, as a view is.
2. `GRAPH_TABLE` matches a pattern drawn with brackets and arrows, and returns a table that you can join and group.

The money walk of the lab reads like this in SQL/PGQ:

```sql
SELECT * FROM GRAPH_TABLE (money
    MATCH p = ANY SHORTEST (a:accounts)-[t:transfers]->{1,6}(b:accounts)
    WHERE a.account_id = 106
    COLUMNS (b.account_id AS account_id, path_length(p) AS hops)
);
```

Read it as a picture: an account `a`, an arrow that is a transfer, and an account `b`. `{1,6}` repeats the arrow one to six times. `ANY SHORTEST` keeps one shortest path to each account. That does the work of the CYCLE clause and `min(hops)`.

Who runs it? The Oracle docs say that "Effective with Oracle Database 23ai, you can create and query SQL property graphs" with `GRAPH_TABLE`. PostgreSQL 18.7 on the test Mac rejected it: `syntax error at or near "MATCH"`. The release notes of PostgreSQL 19 (released 2026-11-19) do not list SQL/PGQ. The query above was not run, because no database of the course runs it.

So on PostgreSQL, you write the walk with the five parts of the lab. They are an anchor, a recursive term, a cycle check, a filter and a GROUP BY. The lesson "Graph databases with Neo4j and Cypher" shows a database that is built for patterns.

Next action: run the box, then match each part of the money walk to a piece of the pattern."""


def parts(cte):
    def draw(s, x, y):
        if cte:
            for k, t in enumerate(["anchor: account 106", "recursive term", "CYCLE ... USING path",
                                   "WHERE NOT is_cycle", "GROUP BY, min(hops)"]):
                s.card(x + 60, y + k * 32, 200, 26, t, "sky", "code")
        else:
            s.card(x + 60, y + 40, 200, 44, "ANY SHORTEST ->{1,6}", "acc", "code")
            s.text(x + 160, y + 112, "one pattern; not in PostgreSQL 18", "cap sm mute")
    return draw


L4 = ("Two ways to write the money walk. The recursive CTE of the lab has five parts: the anchor, the recursive term, "
      "the CYCLE clause, the filter on is_cycle and the GROUP BY with min of hops. SQL/PGQ writes one pattern with "
      "ANY SHORTEST and a repeat of one to six arrows.")
FIG4 = figure(
    "Five parts of a recursive CTE become one graph pattern",
    "The money walk from account 106 in two forms. PostgreSQL 18 runs only the left one.",
    compare(L4, 156, ("WITH RECURSIVE (PostgreSQL)", parts(True)), ("SQL/PGQ pattern", parts(False))),
    compare(L4, 156, ("WITH RECURSIVE (PostgreSQL)", parts(True)), ("SQL/PGQ pattern", parts(False)), wide=False),
    "Left: `money_reach.sql` of the lab answer, run on the test Mac. Right: the SQL/PGQ form, not run.")

# ------------------------------------------------------------------ try boxes
TRY0 = psql("psql, database course", """
SELECT customer_id, full_name FROM customers WHERE referred_by = 1;

SELECT g.customer_id, g.full_name
FROM customers c
JOIN customers g ON g.referred_by = c.customer_id
WHERE c.referred_by = 1;

SELECT c.customer_id AS level1, g.customer_id AS level2, gg.customer_id AS level3
FROM customers c
LEFT JOIN customers g  ON g.referred_by = c.customer_id
LEFT JOIN customers gg ON gg.referred_by = g.customer_id
WHERE c.referred_by = 2;
""")

TRY1 = psql("psql, database course", """
WITH RECURSIVE tree AS (
    SELECT customer_id, 0 AS depth FROM customers WHERE referred_by IS NULL
  UNION ALL
    SELECT c.customer_id, t.depth + 1 FROM customers c JOIN tree t ON c.referred_by = t.customer_id
)
SELECT depth, array_agg(customer_id ORDER BY customer_id) AS found FROM tree GROUP BY depth ORDER BY depth;

EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF, TIMING OFF)
WITH RECURSIVE tree AS (
    SELECT customer_id, 0 AS depth FROM customers WHERE referred_by IS NULL
  UNION ALL
    SELECT c.customer_id, t.depth + 1 FROM customers c JOIN tree t ON c.referred_by = t.customer_id
)
SELECT * FROM tree;

WITH RECURSIVE downline AS (
    SELECT customer_id FROM customers WHERE customer_id = 1
  UNION ALL
    SELECT count(*)::bigint FROM customers c JOIN downline d ON c.referred_by = d.customer_id
)
SELECT * FROM downline;

WITH RECURSIVE days AS (
    SELECT date '2026-06-01' AS day
  UNION ALL
    SELECT day + 1 FROM days WHERE day < date '2026-06-07'
)
SELECT d.day, count(p.payment_id) AS payments, coalesce(sum(p.amount_minor), 0) AS volume
FROM days d
LEFT JOIN payments p
       ON p.status = 'succeeded'
      AND p.created_at >= d.day
      AND p.created_at <  d.day + 1
GROUP BY d.day
ORDER BY d.day;
""")

TRY2 = psql("psql, database course", r"""
\pset null '∅'
WITH RECURSIVE downline AS (
    SELECT customer_id, full_name, 0 AS depth, ARRAY[customer_id] AS path
    FROM customers WHERE customer_id = 1
  UNION ALL
    SELECT c.customer_id, c.full_name, d.depth + 1, d.path || c.customer_id
    FROM customers c JOIN downline d ON c.referred_by = d.customer_id
)
SELECT * FROM downline ORDER BY path;

WITH RECURSIVE tree AS (
    SELECT customer_id, 0 AS depth FROM customers WHERE referred_by IS NULL
  UNION ALL
    SELECT c.customer_id, t.depth + 1
    FROM customers c JOIN tree t ON c.referred_by = t.customer_id
) SEARCH DEPTH FIRST BY customer_id SET ord
SELECT customer_id, depth, ord FROM tree ORDER BY ord;

WITH RECURSIVE up AS (
    SELECT customer_id, full_name, referred_by, 0 AS hops
    FROM customers WHERE customer_id = 13
  UNION ALL
    SELECT c.customer_id, c.full_name, c.referred_by, u.hops + 1
    FROM customers c JOIN up u ON c.customer_id = u.referred_by
)
SELECT * FROM up;
""")

TRY3 = psql("psql, database course", """
BEGIN;
UPDATE customers SET referred_by = 6 WHERE customer_id = 1;   -- Asha "invited by" Farid
SET LOCAL statement_timeout = '3s';
WITH RECURSIVE downline AS (
    SELECT customer_id, 0 AS depth FROM customers WHERE customer_id = 1
  UNION ALL
    SELECT c.customer_id, d.depth + 1
    FROM customers c JOIN downline d ON c.referred_by = d.customer_id
)
SELECT count(*) FROM downline;
ROLLBACK;

BEGIN;
UPDATE customers SET referred_by = 6 WHERE customer_id = 1;
WITH RECURSIVE downline AS (
    SELECT customer_id, 0 AS depth FROM customers WHERE customer_id = 1
  UNION ALL
    SELECT c.customer_id, d.depth + 1
    FROM customers c JOIN downline d ON c.referred_by = d.customer_id
) CYCLE customer_id SET is_cycle USING path
SELECT customer_id, depth, is_cycle, path FROM downline;

WITH RECURSIVE downline AS (
    SELECT customer_id FROM customers WHERE customer_id = 1
  UNION
    SELECT c.customer_id FROM customers c JOIN downline d ON c.referred_by = d.customer_id
)
SELECT customer_id FROM downline;

WITH RECURSIVE downline AS (
    SELECT customer_id, 0 AS depth FROM customers WHERE customer_id = 1
  UNION
    SELECT c.customer_id, d.depth + 1 FROM customers c JOIN downline d ON c.referred_by = d.customer_id
    WHERE d.depth < 20
)
SELECT count(*) AS rows_with_depth FROM downline;
ROLLBACK;
""")

TRY4 = psql("psql, database course", """
SELECT * FROM GRAPH_TABLE (money MATCH (a)-[t]->(b) COLUMNS (b.account_id));
""")

START = [f"From the `labs` folder, start PostgreSQL 18: `{UP}`.", f"Open psql on the database `course`: `{PSQL}`."]

# ------------------------------------------------------------------ the record
L = {
 "id": "model-07",
 "format": 2,
 "title": "Recursive CTEs: trees and graphs in SQL",
 "minutes": 60,
 "goal": "By the end, you can walk a chain of any length with one SQL query, and carry the depth and the path down the walk. You can also stop a walk over data that loops, and make a calendar of days from nothing.",
 "before": [
  {"id": "sql-03", "idea": "A self join pairs each row of a table with a row of the same table, such as a customer and their inviter."},
  {"id": "sql-05", "idea": "`WITH` gives a query a name, and the rest of the statement reads it as a table."}
 ],
 "warmup": {
  "q": "You ask PostgreSQL to repeat one step: \"find the customers whom the last found customers invited\". Nothing in the query says how many times. What makes PostgreSQL stop?",
  "options": ["A built-in limit of 100 repeats, the same in each database", "A repeat that finds nobody",
              "The first repeat that finds a customer who is already in the result", "A LIMIT at the end of the query, which each query of this kind needs"],
  "answer": 1,
  "why": "PostgreSQL repeats the step from the rows of the last repeat, and stops when a repeat finds no rows. On the test Mac, the walk from the five roots stopped at the fourth repeat. PostgreSQL has no limit on the repeats; the SQL Server docs give a default of 100. It does not watch for a customer that it found before, so data that loops makes the walk run until something cancels it. Part 4 shows the guard."
 },
 "sections": [
  {"h": "One join for every level, and why a chain of invitations needs a loop", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Joins between tables", "url": PG + "tutorial-join.html", "kind": "docs"}],
   "try": {"title": "One join for each level", "minutes": 3,
    "steps": START + ["Run the three queries of the box. The third follows Ben's chain with two joins.",
                      "Write how many joins a customer at depth 4 needs. Then read the answer."],
    "code": TRY0,
    "expect": "The first query returns Chloe Martin (3) and Elena Petrova (5). The second returns Farid Haddad (6) and Jonas Weber (10). The third:\n\n```text\n level1 | level2 | level3\n--------+--------+--------\n      4 |      8 |     13\n(1 row)\n```\n\nA customer at depth 4 under Ben needs a third join. The depth of the data is written into the query."}},
  {"h": "WITH RECURSIVE: the loop, written as one query", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: WITH queries (recursive queries)", "url": PG + "queries-with.html#QUERIES-WITH-RECURSIVE", "kind": "docs"},
            {"title": "SQL Server: WITH common_table_expression (MAXRECURSION)", "url": "https://learn.microsoft.com/en-us/sql/t-sql/queries/with-common-table-expression-transact-sql", "kind": "docs"}],
   "try": {"title": "Rounds, a refused count, and a calendar", "minutes": 5,
    "steps": ["Keep psql open. Before you run the box, write how many times the recursive term runs from the five roots.",
              "Run the box. Find `loops` on the step `WorkTable Scan`, then read the error of the third statement.",
              "Before the last query runs, predict how many of the seven days have a payment."],
    "code": TRY1,
    "expect": "Trimmed, from the test Mac:\n\n```text\n depth |    found\n-------+--------------\n     0 | {1,2,7,9,11}\n     1 | {3,4,5,12}\n     2 | {6,8,10}\n     3 | {13}\n\n           ->  Hash Join (actual rows=2.00 loops=4)\n                 ->  WorkTable Scan on tree t (actual rows=3.25 loops=4)\n\nERROR:  aggregate functions are not allowed in a recursive query's recursive term\n\n    day     | payments | volume\n------------+----------+--------\n 2026-06-01 |        0 |      0\n 2026-06-02 |        0 |      0\n 2026-06-03 |        0 |      0\n 2026-06-04 |        1 |   5875\n 2026-06-05 |        0 |      0\n 2026-06-06 |        0 |      0\n 2026-06-07 |        0 |      0\n(7 rows)\n```\n\nThe fourth run of the recursive term found nobody. In `EXPLAIN`, `rows` is an average for each loop. One payment of that week has the status `succeeded`, so the other six days count 0."}},
  {"h": "Carrying the path down the walk, and printing the tree in order", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: WITH queries, search order", "url": PG + "queries-with.html#QUERIES-WITH-SEARCH", "kind": "docs"},
            {"title": "PostgreSQL 18: Arrays", "url": PG + "arrays.html", "kind": "docs"}],
   "try": {"title": "Depth-first, and a walk up", "minutes": 4,
    "steps": ["Keep psql open, and run the box. `\\pset null '∅'` prints NULL as ∅.",
              "In the second result, check that each customer comes right after their inviter.",
              "In the walk up from Mateo, find the row that ends the loop, and say why."],
    "code": TRY2,
    "expect": "The walk down from Asha, sorted by the path:\n\n```text\n customer_id |   full_name   | depth |   path\n-------------+---------------+-------+----------\n           1 | Asha Rao      |     0 | {1}\n           3 | Chloe Martin  |     1 | {1,3}\n           6 | Farid Haddad  |     2 | {1,3,6}\n           5 | Elena Petrova |     1 | {1,5}\n          10 | Jonas Weber   |     2 | {1,5,10}\n```\n\nSEARCH DEPTH FIRST, trimmed after Ben's tree:\n\n```text\n customer_id | depth |        ord\n-------------+-------+--------------------\n           1 |     0 | {(1)}\n           3 |     1 | {(1),(3)}\n           6 |     2 | {(1),(3),(6)}\n           5 |     1 | {(1),(5)}\n          10 |     2 | {(1),(5),(10)}\n           2 |     0 | {(2)}\n           4 |     1 | {(2),(4)}\n           8 |     2 | {(2),(4),(8)}\n          13 |     3 | {(2),(4),(8),(13)}\n```\n\nThe walk up returns 13 (0 hops), 8, 4, then Ben Carter with `referred_by` ∅ and 3 hops. The next round looks for `customer_id = NULL`, which matches no row."}},
  {"h": "When the data loops back: cycles, and three ways to stop the walk", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: WITH queries, cycle detection", "url": PG + "queries-with.html#QUERIES-WITH-CYCLE", "kind": "docs"},
            {"title": "PostgreSQL 18: statement_timeout", "url": PG + "runtime-config-client.html#GUC-STATEMENT-TIMEOUT", "kind": "docs"}],
   "try": {"title": "Make a loop, then stop it", "minutes": 5,
    "steps": ["Keep psql open, and run the first transaction. Wait 3 seconds for the error.",
              "Run the second transaction. It makes the same loop, then walks with CYCLE and with UNION.",
              "Find the row with `is_cycle = t`. Each transaction ends with ROLLBACK, so Asha has no inviter again."],
    "code": TRY3,
    "expect": "The first walk fails after 3 seconds:\n\n```text\nERROR:  canceling statement due to statement timeout\n```\n\nThe CYCLE walk stops on its own:\n\n```text\n customer_id | depth | is_cycle |       path\n-------------+-------+----------+-------------------\n           1 |     0 | f        | {(1)}\n           3 |     1 | f        | {(1),(3)}\n           5 |     1 | f        | {(1),(5)}\n           6 |     2 | f        | {(1),(3),(6)}\n          10 |     2 | f        | {(1),(5),(10)}\n           1 |     3 | t        | {(1),(3),(6),(1)}\n(6 rows)\n```\n\nThe UNION walk on the id returns 1, 3, 5, 6 and 10. The UNION walk with a depth column returns `35` rows: each lap of the loop adds new rows until the cap of 20 levels."}},
  {"h": "Graph patterns in standard SQL, and who runs them in 2026", "body": S4, "figure": FIG4,
   "refs": [{"title": "Oracle Database 23ai: SQL property graphs", "url": "https://docs.oracle.com/en/database/oracle/property-graph/23.4/spgdg/sql-property-graphs.html", "kind": "docs"},
            {"title": "PostgreSQL 19 release notes", "url": "https://www.postgresql.org/docs/release/19.0/", "kind": "read"}],
   "try": {"title": "Ask PostgreSQL 18 for a graph pattern", "minutes": 3,
    "steps": ["Keep psql open, and run the box.",
              "Read where the parser stops.",
              "Match each of the five parts of `money_reach.sql` in the lab answer to a piece of the pattern of this part."],
    "code": TRY4,
    "expect": "```text\nERROR:  syntax error at or near \"MATCH\"\nLINE 1: SELECT * FROM GRAPH_TABLE (money MATCH (a)-[t]->(b) COLUMNS ...\n```\n\nThe anchor is `(a:accounts)` with `WHERE a.account_id = 106`. The recursive term is one arrow `-[t:transfers]->(b:accounts)`. `{1,6}` is the repeat and the depth guard. `ANY SHORTEST` does the work of the CYCLE clause, the filter on `is_cycle` and `min(hops)`."}}
 ],
 "analogy": "Picture a phone tree, the chain of calls that a school or a sports club uses to pass news. You call Asha and ask whom she invited. She names Chloe and Elena, and you call each of them. In each round, you call only the people that you heard about in the round before. You stop when a round of calls names nobody new.\n\nThe list of people to call in the next round is the working table. A round of calls is one run of the recursive term. You never needed to know how deep the chain is.\n\nThe picture breaks at a loop. When Farid says that he invited Asha, a person notices the repeat and stops. PostgreSQL does not notice: it calls the same three people until something cancels it, unless you add a CYCLE clause.",
 "in_your_world": "You meet trees in each backend: an org chart with `manager_id`, product categories with `parent_id`, comment threads with `reply_to`, and a bill of materials. A recursive CTE answers \"everything under this node\" or \"the path to the top\" in one query, with no loop of queries from Kotlin. Put a `statement_timeout` and a CYCLE clause on each walk over data that users or support staff can edit.",
 "mistake": "The usual mistake is to change `UNION ALL` to `UNION` and expect it to stop a loop. UNION drops only a row that equals a full row of the result. With a depth or a path column, each lap of the loop makes new rows. On the test Mac, such a walk gave 35 rows with a cap of 20 levels, and with no cap it does not stop. Use a CYCLE clause or a path check.",
 "compare": {
  "title": "Three guards on the walk from Asha, with Farid as her inviter",
  "head": ["Guard", "Rows", "Stops by itself?"],
  "rows": [["None, `UNION ALL`", "none: cancelled after 3 s", "No"],
           ["`UNION`, the id alone in each row", "5", "Yes"],
           ["`UNION`, with a depth column (cap of 20 levels)", "35", "No, only at the cap"],
           ["`CYCLE customer_id SET is_cycle USING path`", "6, one with `is_cycle` true", "Yes"]],
  "note": "From the transaction of part 4 on the test Mac, PostgreSQL 18.7. Each transaction ends with ROLLBACK."
 },
 "worked": {
  "title": "The size of each customer's chain, in one statement",
  "steps": [
   {"say": "Start a walk from each customer at once, and carry the start down as `ancestor_id`. The anchor makes each customer their own ancestor, at depth 0.", "lang": "sql",
    "code": "WITH RECURSIVE below AS (\n    SELECT customer_id AS ancestor_id, customer_id, 0 AS depth\n    FROM customers"},
   {"say": "The recursive term steps one level down and copies `ancestor_id`. Each row says: this customer is below that ancestor, at this depth. The forest gives 26 rows: 13 starts and 13 pairs.", "lang": "sql",
    "code": "  UNION ALL\n    SELECT b.ancestor_id, c.customer_id, b.depth + 1\n    FROM customers c\n    JOIN below b ON c.referred_by = b.customer_id\n)"},
   {"say": "Count in the main query, after the loop. FILTER, from the lesson on aggregation, counts the full chain and the direct invitations in one group.", "lang": "sql",
    "code": "SELECT b.ancestor_id, cu.full_name,\n       count(*) FILTER (WHERE b.depth > 0) AS downline,\n       count(*) FILTER (WHERE b.depth = 1) AS direct,\n       max(b.depth)                        AS levels\nFROM below b\nJOIN customers cu ON cu.customer_id = b.ancestor_id\nGROUP BY b.ancestor_id, cu.full_name\nHAVING count(*) FILTER (WHERE b.depth > 0) > 0\nORDER BY downline DESC, b.ancestor_id;"},
   {"say": "Check it against the forest. Asha has 4 below her and invited 2 herself. Ben has a chain of 3 levels. Seven customers invited somebody.", "lang": "text",
    "code": " ancestor_id |   full_name   | downline | direct | levels\n-------------+---------------+----------+--------+--------\n           1 | Asha Rao      |        4 |      2 |      2\n           2 | Ben Carter    |        3 |      1 |      3\n           4 | Daniel Kim    |        2 |      1 |      2\n           3 | Chloe Martin  |        1 |      1 |      1\n           5 | Elena Petrova |        1 |      1 |      1\n           7 | Grace Lee     |        1 |      1 |      1\n           8 | Hugo Silva    |        1 |      1 |      1\n(7 rows)"}
  ]
 },
 "lab": {
  "title": "A forest of any depth, a money graph with cycles, and a calendar",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/model/l07/referral_tree.sql",
            f"{lab}/main/resources/sfz/model/l07/money_reach.sql",
            f"{lab}/main/resources/sfz/model/l07/daily_volume_march.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.model.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 6 tests failed. The tests cancel a statement after 10 seconds, so an endless walk fails.",
   "Rewrite `referral_tree.sql` with WITH RECURSIVE. Return each customer with `root_id`, `depth` and `path`, sorted by the path.",
   "In `money_reach.sql`, remove the depth cap and make the walk stop by itself. Return each account once, with its fewest hops.",
   "In `daily_volume_march.sql`, make the 31 days of March first. Then LEFT JOIN the succeeded payments to them.",
   "Run the tests until all 6 pass. Each exercise has a second test that adds rows first, such as a deeper chain."
  ],
  "hints": [
   "Carry `root_id` down without a change, as the worked example carries `ancestor_id`.",
   "With the cap of 2, the stub lists account 106 itself and misses account 302 at 3 hops.",
   "Count `p.payment_id`, not `*`, and put `p.status = 'succeeded'` in the ON clause."
  ],
  "done_when": "All 6 tests in `RecursiveCteTest` pass."
 },
 "drill": {
  "title": "The forest walk, from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the query that lists each customer with `root_id`, `depth` and `path`, in depth-first order. Then compare it with the answer.",
  "answer": sql(f"{SOL}/referral_tree.sql")
 },
 "recap": [
  "A fixed chain of self joins knows the depth before it runs, and it misses each deeper level without an error.",
  "WITH RECURSIVE runs the recursive term on the rows of the last round, and stops when a round finds nobody.",
  "A path array carried down the walk gives depth-first order, the root of each row, and a walk up in the other direction.",
  "Data that loops makes a plain walk endless, and a CYCLE clause or a path check stops it.",
  "SQL/PGQ writes the same walk as one graph pattern, and PostgreSQL 18 does not run it."
 ],
 "quiz": [
  {"q": "Mateo (13) invites a new customer, Nia (14). What must change in the recursive query that lists everybody below Ben (2), so that it includes her?",
   "options": ["Nothing, because one more round finds her", "The anchor, so that the walk starts from Mateo (13)",
               "One more self join in the recursive term, for the new level", "The depth limit at the end of the query, from 3 to 4"],
   "answer": 0,
   "why": "The recursive term finds the children of the rows of the last round. The round that starts from {13} now finds Nia, and the round after it is empty. The depth is not written in the query. A fixed chain of joins needs one more join, and the query has no depth limit to raise."},
  {"q": "A recursive CTE has the columns (account_id, hops) and uses UNION in place of UNION ALL. The money graph has a cycle. What happens?",
   "options": ["It stops, because UNION drops each account that it found before",
               "It runs until a limit stops it, because hops makes each row new",
               "PostgreSQL raises an error that names the cycle in the graph",
               "It returns the rows of the first round and then stops"],
   "answer": 1,
   "why": "UNION drops a row only when the full row equals a row of the result. Each lap adds 1 to hops, so the rows never match. On the test Mac, the same mistake on the referral loop gave 35 rows with a cap of 20 levels. Use CYCLE or a path check, then `min(hops)` after the loop."},
  {"q": "Your team runs PostgreSQL 18.7 and wants to run `GRAPH_TABLE ... MATCH` queries. What happens?",
   "options": ["The query runs, because PostgreSQL 18 has SQL/PGQ built in", "The query runs after `CREATE EXTENSION pgq`",
               "PostgreSQL rejects it with a syntax error at MATCH", "The query runs, and it ignores the `ANY SHORTEST` part"],
   "answer": 2,
   "why": "On the test Mac, PostgreSQL 18.7 stopped with `syntax error at or near \"MATCH\"`. The release notes of PostgreSQL 19 do not list SQL/PGQ either. The Oracle docs name Oracle Database 23ai as the release that runs `GRAPH_TABLE`. On PostgreSQL, write the walk as a recursive CTE."},
  {"q": "You want the size of the full tree under each root. Where does `count(*)` go?",
   "options": ["In the recursive term, so that each round counts its own rows", "In the anchor, before the first round runs",
               "In the main query, grouped by a root id that the walk carries", "Nowhere, because a recursive CTE gives no count"],
   "answer": 2,
   "why": "The recursive term sees one round, and PostgreSQL refused a count there: `aggregate functions are not allowed in a recursive query's recursive term`. Carry the root id down without a change, then `GROUP BY root_id` in the main query, where each row of the walk is present."},
  {"q": "From the lesson on MongoDB: a payment's refunds fit inside the payment document. Why not nest the people that each customer invited inside that customer's document?",
   "options": ["MongoDB cannot store a list inside another list in one document",
               "A chain has no depth limit, and one invitation changes each ancestor",
               "MongoDB cannot index a field that is inside a nested list",
               "The size limit of a document applies to each item of a list on its own"],
   "answer": 1,
   "why": "That lesson nests data that is read together, changes together, and stays small. A chain of invitations is none of those. Mateo then sits inside the documents of Hugo, Daniel and Ben, so one new invitation changes each ancestor, and the depth has no limit. Store one link for each customer and follow the links, which is this lesson.",
   "from": "model-06"}
 ],
 "terms": [
  {"term": "Tree", "plain": "Data where each node has at most one parent and any number of children."},
  {"term": "Recursive CTE", "plain": "A named query with an anchor and a term that reads the rows of the last round."},
  {"term": "Anchor", "plain": "The first part of a recursive CTE, which gives the start rows."},
  {"term": "Working table", "plain": "The rows of the last round, which the recursive term reads."},
  {"term": "Depth-first order", "plain": "One branch to the bottom before the next branch."},
  {"term": "Cycle", "plain": "A path in a graph that comes back to its start."},
  {"term": "SQL/PGQ", "plain": "The part of the SQL standard of 2023 for graph patterns over tables."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to list everybody under a manager with a Kotlin loop that sends one query for each level. Explain what a recursive CTE does in its place, and what you add before it runs on production data.",
  "answer": "A recursive CTE runs the same loop inside the database. The anchor gives the manager, and the recursive term finds the reports of the rows that the last round found. It stops when a round finds nobody, so it needs no depth and no extra round trips. Because people edit the `manager_id` column, I add a CYCLE clause or a path check, and a statement timeout. If I need a count, I put it in the main query after the loop."
 },
 "deeper": {
  "minutes": 8,
  "body": "A recursive CTE computes the tree again in each query. On the large data set, the walk over 50,000 customers took 36 to 51 ms on the test Mac. When a tree is read far more often than it changes, you can store it in a form that needs no loop:\n\n- An adjacency list is what `customers.referred_by` is: one pointer to the parent in each row. Writes are easy, and reads need the loop.\n- A closure table stores each (ancestor, descendant, depth) pair as a row. The worked example computed that table: 26 rows for this forest. A full chain is then one index lookup, `WHERE ancestor_id = 2`, and a new customer adds one row for each ancestor.\n- A materialized path stores the path in each row, such as `{2,4,8,13}`, so \"everybody under 4\" is a test on the start of the path.\n\nA recursive CTE keeps the rows of each round before the main query reads them. In the plan of the large walk, the step `Recursive Union` showed `Storage: Memory  Maximum Storage: 2419kB` for 50,000 rows. A walk that finds millions of rows spills to disk, as any large result in the middle of a query does."
 },
 "sources": [
  {"title": "PostgreSQL 18 documentation: WITH queries (recursive queries, SEARCH, CYCLE)", "url": PG + "queries-with.html"},
  {"title": "SQL Server documentation: WITH common_table_expression", "url": "https://learn.microsoft.com/en-us/sql/t-sql/queries/with-common-table-expression-transact-sql"},
  {"title": "Oracle Database 23ai: SQL property graphs", "url": "https://docs.oracle.com/en/database/oracle/property-graph/23.4/spgdg/sql-property-graphs.html"},
  {"title": "PostgreSQL 19 release notes", "url": "https://www.postgresql.org/docs/release/19.0/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/model07_stage.py)
from model07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
