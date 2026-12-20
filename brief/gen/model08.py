"""Lesson model-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model08.py

The running example: the fraud graph of labs/env/neo4j/nosql-11-fraud.cypher (13 accounts, 15 devices and phones), and
account A-3101, which the fraud team flagged. Each number and each output comes from a run on the test Mac (Apple M2
Max; Neo4j 2026.10.1 Community from env/neo4j.yml; PostgreSQL 18.7 for the SQL of the compare) or from a source that
the text names. The runs are listed in brief/retrofit/model-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
CY = "https://neo4j.com/docs/cypher-manual/current/"


def cy(src):
    return {"lang": "cypher", "title": "in cypher-shell", "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1 (the video "graph-hops" sits here)
S0 = """In a table, each step through a shared phone is two index lookups and a self join. In a graph store, a step follows the stored links of one node.

The fraud team flagged account A-3101 at 09:12. The question: which accounts share a device or a phone with it, directly or through up to two more accounts? People who cheat together often share phones.

Store the links in a table first. `account_identifier(account_id, identifier_id)` has one row for each link: this account used this device or phone. Each column has an index. One step crosses the table two times:

1. Look up the rows of A-3101 through the index on `account_id`: its identifiers.
2. Look up the other rows of each identifier through the index on `identifier_id`: the other accounts.

That is a join of the table with itself. Two steps are four joins, and three steps are six. "Up to three steps" is the recursive CTE of the lesson "Recursive CTEs: trees and graphs in SQL". On the test Mac, that CTE on PostgreSQL 18 returned 8 accounts. The planner must guess the rows of each join, and each join makes the guess worse.

Now store the same links as a graph. Picture the pinboard of a fraud investigator. It has a photo for each account and each phone, and a string from each account to each of its phones. To take one step, you put a finger on the photo of A-3101 and follow its strings. You never search the board.

Neo4j stores each node with its relationships, so a step reads the next record. On the test Mac, the plan of a one-step query in Neo4j 2026.10.1 used an index only to find A-3101. The two `Expand(All)` steps after it, which follow the relationships, used no index.

The fan-out stays. Both designs pay for each path that they explore. A graph changes the price of a step, and how easily you say "up to N steps". Questions of one or two steps of a known shape stay in tables. Paths of unknown length, rings and cycles fit a graph.

Next action: start Neo4j with the box, and run the one-step query."""


def board(graph):
    def draw(s, x, y):
        if graph:
            s.card(x + 110, y, 100, 36, "A-3101", "acc")
            s.card(x + 10, y + 74, 100, 36, "D-77", "butter")
            s.card(x + 210, y + 74, 100, 36, "P-0177", "butter")
            s.card(x + 110, y + 148, 100, 36, "A-3102", "lilac")
            s.line(x + 130, y + 40, x + 74, y + 70, "ln", True)
            s.line(x + 190, y + 40, x + 246, y + 70, "ln", True)
            s.line(x + 74, y + 114, x + 130, y + 144, "ln", True)
            s.line(x + 246, y + 114, x + 190, y + 144, "ln", True)
            s.text(x + 160, y + 208, "follow the links: no lookup", "cap mute")
        else:
            s.card(x + 110, y, 100, 36, "A-3101", "stone")
            s.card(x + 10, y + 74, 300, 36, "account_identifier", "lilac", "lbl code")
            s.card(x + 10, y + 148, 300, 36, "account_identifier", "lilac", "lbl code")
            s.line(x + 160, y + 40, x + 160, y + 70, "ln", True)
            s.line(x + 160, y + 114, x + 160, y + 144, "ln", True)
            s.text(x + 172, y + 60, "index: account", "cap sm", "start")
            s.text(x + 172, y + 134, "index: identifier", "cap sm", "start")
            s.text(x + 160, y + 208, "2 lookups and a join per step", "cap mute")
    return draw


L0 = ("Two versions of one step from A-3101. Table: look up the rows of A-3101 in account_identifier through the index on "
      "account, then the other rows of each identifier through the index on identifier, a self join. Graph: from A-3101, "
      "follow the links to D-77 and P-0177, and from each one to A-3102.")
V0 = [("Link table", board(False)), ("Graph", board(True))]
FIG0 = figure(
    "A table finds each neighbour through two index lookups; a graph follows the links",
    "One step from A-3101 to A-3102 in the two designs. An arrow is one read.",
    compare(L0, 222, *V0), compare(L0, 222, *V0, wide=False),
    "Node names from the box below on the test Mac. In the PROFILE of the part on where a walk starts, the `Expand(All)` steps use no index.")

TRY0 = cy("""
// one step out from the flagged account: account -USES-> identifier <-USES- account
MATCH (f:Account {id: 'A-3101'})-[:USES]->(x)<-[:USES]-(other:Account)
RETURN other.id AS account, x.id AS via;
""")

EXP0 = """The load prints the node counts, then the query prints its rows:

```text
label, nodes
"Account", 13
"Device", 9
"Phone", 6

+---------------------+
| account  | via      |
+---------------------+
| "A-3102" | "P-0177" |
| "A-3102" | "D-77"   |
+---------------------+

2 rows
```

A-3101 shares two identifiers with A-3102, so one step gives two paths to one account."""

# ------------------------------------------------------------------ part 2
S1 = """Write the shape that you look for. Round brackets are nodes, arrows are relationships, and `MATCH` finds each place where the drawing fits.

A graph database stores two kinds of thing, as the pinboard does:

- A node is a thing: an account, a device, a phone. It has labels (`:Account`, `:Device`) and properties, such as `id: 'A-3101'`.
- A relationship is a string between two nodes. It has one type (`USES`, `TRANSFERRED_TO`), a direction and properties, such as `amountMinor: 95000` (950.00).

This shape is the property graph. In table terms, a node is a row, and a relationship is a row of a link table that is stored as a link.

A relationship joins exactly two nodes. So a fact about three things, such as a card used at a shop through one reader, needs a node for the payment. A new label needs no migration: add `:Card` nodes, and each old query still runs.

Cypher draws the pattern in text:

```cypher
MATCH (a:Account {id: 'A-1001'})-[:USES]->(x)
RETURN labels(x)[0] AS kind, x.id AS id
```

`MATCH` binds the names `a` and `x` to what it finds. `WHERE` filters, and `RETURN` says what comes back. An aggregate such as `count(*)` groups by the other returned columns, with no `GROUP BY`. Direction matters: `(a)<-[:TRANSFERRED_TO]-(sender)` finds who paid `a`. `CREATE` writes a pattern. `MERGE` finds a pattern, or creates it when it is missing.

On the test Mac, `dbms.components()` listed Cypher versions 5 and 25, and each `PROFILE` said `Cypher 25`. GQL (ISO/IEC 39075:2024), published on 12 April 2024, is the ISO standard graph language, and Cypher is among its influences. The Neo4j manual says that Cypher "supports the majority of mandatory GQL features", and it lists the gaps.

Next action: before each query of the box, say its rows."""


def pattern(wide):
    lab_ = ("Anatomy of the Cypher pattern (a:Account {id: 'A-1001'})-[:USES]->(x): a node a with the label Account and a "
            "property id, a relationship of type USES with its direction, and a node x with no label.")
    parts = [("(a:Account {id: 'A-1001'})", "node: label and property", "lilac"),
             ("-[:USES]->", "relationship: type, direction", "acc"),
             ("(x)", "node: any label", "lilac")]
    if wide:
        s = Svg(700, 140, lab_)
        xs = [(10, 300), (330, 170), (530, 160)]
        for (code, what, hue), (x, w) in zip(parts, xs):
            s.card(x, 10, w, 40, code, hue, "lbl code")
            s.line(x + w / 2, 54, x + w / 2, 86, "ln-b", True)
            s.text(x + w / 2, 108, what, "cap")
        s.text(350, 132, "round brackets: nodes   square brackets: relationship", "cap sm mute")
        return s.svg()
    s = Svg(340, 222, lab_)
    for i, (code, what, hue) in enumerate(parts):
        y = 8 + i * 70
        s.card(10, y, 320, 56, code, hue, "lbl sm code", sub=what)
    return s.svg()


FIG1 = figure(
    "A Cypher pattern draws the nodes and the relationship that it looks for",
    "The pattern of the first query of the box, from left to right.",
    pattern(True), pattern(False),
    "On the test Mac, this pattern found D-11, D-KIOSK and P-0111 for A-1001.")

TRY1 = cy("""
// what does A-1001 log in with? labels(x) says what kind of node x is
MATCH (a:Account {id: 'A-1001'})-[:USES]->(x)
RETURN labels(x)[0] AS kind, x.id AS id ORDER BY id;

// transfers of 900.00 or more: a property on the relationship
MATCH (from:Account)-[t:TRANSFERRED_TO]->(to:Account)
WHERE t.amountMinor >= 90000
RETURN from.id AS from, to.id AS to, t.amountMinor AS amountMinor ORDER BY amountMinor DESC;

// direction matters: who sent money TO A-1001?
MATCH (a:Account {id: 'A-1001'})<-[t:TRANSFERRED_TO]-(sender)
RETURN sender.id AS sender, t.amountMinor AS amountMinor ORDER BY sender;

// add a transfer, then read it back
MATCH (a:Account {id: 'A-4001'}), (b:Account {id: 'A-2002'})
CREATE (a)-[t:TRANSFERRED_TO {amountMinor: 2500}]->(b)
RETURN a.id AS from, type(t) AS rel, b.id AS to;
""")

EXP1 = """```text
+----------------------+
| kind     | id        |
+----------------------+
| "Device" | "D-11"    |
| "Device" | "D-KIOSK" |
| "Phone"  | "P-0111"  |
+----------------------+

+-----------------------------------+
| from     | to       | amountMinor |
+-----------------------------------+
| "A-3101" | "A-3103" | 95000       |
| "A-3103" | "A-3104" | 94000       |
| "A-3104" | "A-3101" | 93000       |
+-----------------------------------+

+------------------------+
| sender   | amountMinor |
+------------------------+
| "A-2002" | 1500        |
| "A-4001" | 2000        |
+------------------------+

+----------------------------------------+
| from     | rel              | to       |
+----------------------------------------+
| "A-4001" | "TRANSFERRED_TO" | "A-2002" |
+----------------------------------------+
Created 1 relationship, set 1 property
```

The three large transfers form a ring. Only two accounts paid A-1001, because the arrow points into it."""

# ------------------------------------------------------------------ part 3
S2 = """Write a repeated step as a quantified path pattern: the step in brackets, then the number of repeats. `{1,3}` walks one to three steps.

```cypher
MATCH (start:Account {id: 'A-3101'})
      ((:Account)-[:USES]->(x)<-[:USES]-(:Account)){1,3}
      (other:Account)
WHERE other <> start
RETURN other.id AS account, min(size(x)) AS steps
```

The start node fills the first `(:Account)` of the first repeat, and `other` is the last account of the last repeat. A name inside the brackets, `x`, becomes a list with one entry for each repeat. So `size(x)` is the number of steps, and `min(size(x))` is the fewest steps to each account. On the test Mac, the query returned 8 accounts: A-3102 at 1 step, A-3103 at 2, and six accounts at 3. The SQL CTE of the compare below returned the same 8.

The count of paths shows the cost. Step 1 gave 2 paths, step 2 gave 2 paths, and step 3 gave 14 paths to 6 accounts. A-3103 also used a store kiosk, and four customers signed in at that kiosk.

When the repeated piece is one relationship, the count goes on the relationship. Money that comes back to its start is a path of 3 to 6 transfers that ends at its first node:

```cypher
MATCH p = (a:Account)-[:TRANSFERRED_TO]->{3,6}(a)
RETURN [n IN nodes(p) | n.id] AS cycle
```

Two rules decide what comes back:

1. In one match, Cypher never follows one relationship two times. The Neo4j manual says so, also when the walk goes the other way.
2. A cycle has no first node. On the test Mac, the query returned 7 rows for 2 cycles. The cycle of 3 came once from each of its 3 accounts, and the cycle of 4 from each of its 4. The lab keeps the copy that starts at the smallest id.

Older code writes the repeat as `-[:TRANSFERRED_TO*3..6]->`. The manual says that this syntax is still available, but it does not conform to GQL, and it takes no `WHERE` inside the repeat.

Next action: guess the number of paths at step 3, then run the box."""


def fig2(wide):
    return bars([("Step 1", 2, "2 paths", "lilac"), ("Step 2", 2, "2 paths", "lilac"), ("Step 3", 14, "14 paths", "lilac")], 14,
                "Bars: the walk from A-3101 finds 2 paths at step 1, 2 at step 2 and 14 at step 3.", 2, wide=wide)


FIG2 = figure(
    "The walk from A-3101 jumps from 2 paths to 14 at step 3",
    "Paths that the quantified path pattern finds at each step, with 13 accounts in the graph.",
    fig2(True), fig2(False),
    "From the first query of the box below on the test Mac. The 14 paths at step 3 reach 6 accounts.")

TRY2 = cy("""
// one, two and three steps: how many paths, and how many accounts, at each
MATCH (f:Account {id: 'A-3101'}) ((:Account)-[:USES]->(x)<-[:USES]-(:Account)){1,3} (other:Account)
WHERE other <> f
RETURN size(x) AS steps, count(*) AS paths, count(DISTINCT other) AS accounts
ORDER BY steps;

// the fewest steps to each account
MATCH (start:Account {id: 'A-3101'}) ((:Account)-[:USES]->(x)<-[:USES]-(:Account)){1,3} (other:Account)
WHERE other <> start
RETURN other.id AS account, min(size(x)) AS steps
ORDER BY steps, account;

// money that comes back: 3 to 6 transfers that end where they started
MATCH p = (a:Account)-[:TRANSFERRED_TO]->{3,6}(a)
RETURN [n IN nodes(p) | n.id] AS cycle;
""")

EXP2 = """```text
+--------------------------+
| steps | paths | accounts |
+--------------------------+
| 1     | 2     | 1        |
| 2     | 2     | 1        |
| 3     | 14    | 6        |
+--------------------------+

+------------------+
| account  | steps |
+------------------+
| "A-3102" | 1     |
| "A-3103" | 2     |
| "A-1001" | 3     |
| "A-2002" | 3     |
| "A-3104" | 3     |
| "A-3105" | 3     |
| "A-4002" | 3     |
| "A-4003" | 3     |
+------------------+

+----------------------------------------------------+
| cycle                                              |
+----------------------------------------------------+
| ["A-3101", "A-3103", "A-3104", "A-3101"]           |
| ["A-3102", "A-3105", "A-4004", "A-3103", "A-3102"] |
| ["A-3103", "A-3104", "A-3101", "A-3103"]           |
| ["A-3103", "A-3102", "A-3105", "A-4004", "A-3103"] |
| ["A-3104", "A-3101", "A-3103", "A-3104"]           |
| ["A-3105", "A-4004", "A-3103", "A-3102", "A-3105"] |
| ["A-4004", "A-3103", "A-3102", "A-3105", "A-4004"] |
+----------------------------------------------------+
```

Seven rows for two cycles. A-4004 shares no device or phone with anyone, so the ring walk cannot find it, but the money does."""

# ------------------------------------------------------------------ part 4
S3 = """Give the start of each walk an index, and bound each walk so that a node that many accounts share cannot flood it.

The start is the one place where a graph needs an index. Without one, `MATCH (f:Account {id: 'A-3101'})` reads each `Account` node and checks its id. `PROFILE` runs the query and shows its plan with the rows and the database hits of each step, as `EXPLAIN ANALYZE` does in PostgreSQL. On the test Mac:

- With no index, the plan started with `NodeByLabelScan` (14 hits) and `Filter` (13 hits): 44 hits in all.
- After `CREATE CONSTRAINT ... REQUIRE a.id IS UNIQUE`, it started with `NodeUniqueIndexSeek` (2 hits): 19 hits in all.

The two `Expand(All)` steps, which are the walk, had the same 5 and 6 hits in the two plans. On 10 million accounts, the scan grows with the accounts, and the seek does not. On the pinboard, the index is the list by the door that says where each photo hangs. You use it one time, to find the first photo.

The second risk is the node that many accounts touch. On the test Mac, `D-KIOSK` had 5 accounts, more than any other identifier, and it gave the four extra customers at step 3. A real kiosk, an office Wi-Fi or a test card can link 50,000 accounts, and each walk through it brings in each one. That is a supernode. Here the pinboard breaks: on a board you see each string at once, and the database sees only the strings that the walk follows.

There are three ways out:

1. Filter it inside the pattern by a property, as `ring.cypher` of the lab does with the kiosk.
2. Cap its degree: `WHERE COUNT { (x)<-[:USES]-() } < 50` on the identifier.
3. Do not store it: an identifier that thousands of people share proves nothing.

Know when a graph is the wrong store. "Total payments per shop per day" visits each transfer and follows nothing: that is a `GROUP BY` on a table. The ledger stays in the payments database, and the graph is a second copy, fed from it.

Next action: compare the bottom lines of the two plans in the box."""


def fig3(wide):
    return bars([("D-KIOSK", 5, "5 accounts", "butter"), ("D-81", 3, "3 accounts", "butter"), ("D-43", 2, "2 accounts", "butter")], 5,
                "Bars: the identifiers with the most accounts. D-KIOSK has 5, D-81 has 3 and D-43 has 2.", 0, wide=wide)


FIG3 = figure(
    "The store kiosk links more accounts than any other identifier",
    "Accounts that use each identifier, the top three of the graph.",
    fig3(True), fig3(False),
    "From the first query of the box below on the test Mac. Four of the 5 kiosk accounts are the extra customers at step 3.")

TRY3 = cy("""
// which identifiers do the most accounts share?
MATCH (x)<-[:USES]-(a:Account)
RETURN labels(x)[0] AS kind, x.id AS id, count(a) AS accounts
ORDER BY accounts DESC, id LIMIT 3;

PROFILE MATCH (f:Account {id: 'A-3101'})-[:USES]->(x)<-[:USES]-(other:Account)
RETURN other.id AS account, x.id AS via;

CREATE CONSTRAINT account_id IF NOT EXISTS FOR (a:Account) REQUIRE a.id IS UNIQUE;

PROFILE MATCH (f:Account {id: 'A-3101'})-[:USES]->(x)<-[:USES]-(other:Account)
RETURN other.id AS account, x.id AS via;
""")

EXP3 = """Output trimmed to the operators and the hits (the summary lines and the columns of memory and page cache are cut):

```text
+---------------------------------+
| kind     | id        | accounts |
+---------------------------------+
| "Device" | "D-KIOSK" | 5        |
| "Device" | "D-81"    | 3        |
| "Device" | "D-43"    | 2        |
+---------------------------------+

Cypher 25 ... Runtime version 2026.10.1
| Operator         | Details                               | Rows | DB Hits |
| +ProduceResults  | account, via                          |    2 |       0 |
| +Projection      | other.id AS account, x.id AS via      |    2 |       4 |
| +Filter          | NOT anon_1 = anon_0 AND other:Account |    2 |       2 |
| +Expand(All)     | (x)<-[anon_1:USES]-(other)            |    4 |       6 |
| +Expand(All)     | (f)-[anon_0:USES]->(x)                |    2 |       5 |
| +Filter          | f.id = $autostring_0                  |    1 |      13 |
| +NodeByLabelScan | f:Account                             |   13 |      14 |
Total database accesses: 44

Added 1 constraint

| Operator             | Details                                       | Rows | DB Hits | Indexes Used  |
| +ProduceResults      | account, via                                  |    2 |       0 |               |
| +Projection          | other.id AS account, x.id AS via              |    2 |       4 |               |
| +Filter              | NOT anon_1 = anon_0 AND other:Account         |    2 |       2 |               |
| +Expand(All)         | (x)<-[anon_1:USES]-(other)                    |    4 |       6 |               |
| +Expand(All)         | (f)-[anon_0:USES]->(x)                        |    2 |       5 |               |
| +NodeUniqueIndexSeek | UNIQUE f:Account(id) WHERE id = $autostring_0 |    1 |       2 | account_id: 1 |
Total database accesses: 19
```

Read each plan from the bottom up. Stop Neo4j when you are done: `docker compose -f env/neo4j.yml down -v`."""

L = {
 "id": "model-08",
 "format": 2,
 "title": "Graph databases with Neo4j and Cypher",
 "minutes": 55,
 "goal": "By the end, you can say why a walk of many steps gets harder in tables and stays short in a graph store. You can write Cypher that finds a ring and money that comes back. You can start each walk from an index and keep a busy node out.",
 "before": [
  {"id": "model-07", "idea": "A recursive CTE walks a graph in SQL with a start row, a step that joins the link table, and a path array."},
  {"id": "model-02", "idea": "Write the questions of the app first, and choose the store whose shape answers them."}
 ],
 "warmup": {
  "q": "The links between accounts and their devices and phones are in one table, `account_identifier(account_id, identifier_id)`. You want the accounts two steps from A-3101, where one step is \"shares a device or phone with\". How many times does the query join `account_identifier`?",
  "options": ["One time, because the table holds each link",
              "Two times, one join for each step",
              "Four times, because each step goes to the identifiers and back to the accounts",
              "SQL cannot write it"],
  "answer": 2,
  "why": "One step crosses the link table two times: from the account to its identifiers, then from each identifier to its other accounts. Two steps are four joins. A graph store follows the links of a node instead."
 },
 "sections": [
  {"h": "Every step through a shared phone costs a table two joins", "body": S0, "figure": FIG0,
   "refs": [{"title": "Neo4j Operations Manual: Neo4j in Docker", "url": "https://neo4j.com/docs/operations-manual/current/docker/introduction/", "kind": "docs"}],
   "try": {"title": "Start Neo4j and take one step", "minutes": 4,
    "steps": ["From the `labs` folder, start Neo4j 2026.10 Community: `docker compose -f env/neo4j.yml up -d --wait`. On the test Mac it took 21 seconds.",
              "Load the fraud graph: `docker compose -f env/neo4j.yml exec neo4j cypher-shell -f /sfz/nosql-11-fraud.cypher`.",
              "Open a prompt: `docker compose -f env/neo4j.yml exec neo4j cypher-shell`. Paste the query, and keep the prompt for the next boxes."],
    "code": TRY0, "expect": EXP0}},
  {"h": "Nodes, relationships and properties, and a query you draw", "body": S1, "figure": FIG1,
   "refs": [{"title": "Neo4j Cypher Manual: GQL conformance", "url": CY + "appendix/gql-conformance/", "kind": "docs"},
            {"title": "Wikipedia: Graph Query Language (ISO/IEC 39075:2024)", "url": "https://en.wikipedia.org/wiki/Graph_Query_Language", "kind": "read"}],
   "try": {"title": "Read, follow and write relationships", "minutes": 4,
    "steps": ["In the same cypher-shell, paste the four queries one at a time.",
              "Before the third, say how many accounts sent money to A-1001.",
              "Say what changes if you turn its arrow round."],
    "code": TRY1, "expect": EXP1}},
  {"h": "Repeating a step: the ring, and money that comes back", "body": S2, "figure": FIG2,
   "refs": [{"title": "Neo4j Cypher Manual: variable-length patterns", "url": CY + "patterns/variable-length-patterns/", "kind": "docs"},
            {"title": "Neo4j Cypher Manual: relationship uniqueness", "url": CY + "patterns/unique-relationship-paths/", "kind": "docs"}],
   "try": {"title": "Walk the ring, then find the money cycles", "minutes": 4,
    "steps": ["Guess the paths at each step of the first query.",
              "In the same cypher-shell, run the three queries.",
              "Count the cycles in the last result: two cycles, how many rows?"],
    "code": TRY2, "expect": EXP2}},
  {"h": "Where a walk starts, and the busy node that floods it", "body": S3, "figure": FIG3,
   "refs": [{"title": "Neo4j Cypher Manual: MERGE (constraints under concurrent loads)", "url": CY + "clauses/merge/", "kind": "docs"}],
   "try": {"title": "Find the supernode, then change the start of the plan", "minutes": 4,
    "steps": ["In the same cypher-shell, run the box.",
              "Read each `PROFILE` plan from the bottom up. Find the step that changed, and its hits.",
              "Stop Neo4j: `docker compose -f env/neo4j.yml down -v`."],
    "code": TRY3, "expect": EXP3}}
 ],
 "analogy": "A fraud investigator has a pinboard with a photo for each account and each phone. A string goes from each account to each of its phones. To find the ring, the investigator puts a finger on one photo and follows strings, and never searches the board. The list by the door, which says where each photo hangs, is the index: it finds the first photo only.\n\nThe picture breaks on the busy photo. On a board you see that the kiosk has strings to half the city. A walk in the database sees only the strings that it follows.",
 "in_your_world": "You meet graph questions in fraud checks (shared devices, cards, addresses) and in access rights (who reaches this file through groups). Service maps are graphs too. Most teams keep the graph as a second copy, fed from the main database through events. Before you add a graph store, write the questions. If each one is one or two steps of a known shape, a table with two indexes is enough.",
 "mistake": "The usual mistake is a walk with no bound and no filter. It runs fast in a test graph and pulls thousands of accounts through one shared kiosk or test card in production. Give each walk an upper bound such as `{1,3}`, and filter or cap the busy identifiers inside the pattern. Give the start node a uniqueness constraint.",
 "compare": {
  "title": "The ring around A-3101, up to three steps, in SQL and in Cypher",
  "a": {"label": "PostgreSQL: recursive CTE", "lang": "sql", "title": "a link table account_identifier(account_id, identifier_id)",
        "src": "WITH RECURSIVE ring(account_id, steps, path) AS (\n    SELECT 'A-3101'::text, 0, ARRAY['A-3101']\n  UNION ALL\n    SELECT b.account_id, r.steps + 1, r.path || b.account_id\n    FROM ring r\n    JOIN account_identifier a ON a.account_id = r.account_id         -- my identifiers\n    JOIN account_identifier b ON b.identifier_id = a.identifier_id   -- their other users\n                             AND b.account_id <> ALL (r.path)      -- never walk back\n    WHERE r.steps < 3\n)\nSELECT account_id, min(steps) AS steps\nFROM ring WHERE steps > 0\nGROUP BY account_id ORDER BY steps, account_id;"},
  "b": {"label": "Neo4j: quantified path pattern", "lang": "cypher", "title": "Cypher 25",
        "src": "MATCH (start:Account {id: 'A-3101'})\n      ((:Account)-[:USES]->(x)<-[:USES]-(:Account)){1,3}\n      (other:Account)\nWHERE other <> start\nRETURN other.id AS account, min(size(x)) AS steps\nORDER BY steps, account;"},
  "note": "On the test Mac, the two returned the same 8 accounts. The SQL ran on PostgreSQL 18.7 with the 26 USES links of the lab graph, and the Cypher on Neo4j 2026.10.1. The SQL writes out the walk: a start row, a step that joins the link table two times, a path array, and a counter. The Cypher draws one step and says how often it repeats. Neither stops the kiosk: both need a filter."
 },
 "worked": {
  "title": "Feed the fraud graph from login events without copies",
  "steps": [
   {"say": "Start from the event. The login service sends one message for each login to the Kafka topic `auth.logins`, with the account as the key. Kafka delivers each message at least once, so the reader sometimes sees one login two times.", "lang": "text",
    "code": "topic auth.logins, key A-3101\n{ \"accountId\": \"A-3101\", \"deviceId\": \"D-77\", \"at\": \"2026-11-07T09:12:03Z\" }"},
   {"say": "First try: `CREATE` the account, the device and the link. With the constraint of the last box in place, the second delivery failed on the test Mac. With no constraint, it makes a second A-3101 node, and each walk counts the copy.", "lang": "text",
    "code": "CREATE (a:Account {id: 'A-3101'})-[:USES]->(d:Device {id: 'D-77'});\n\n22N79: data exception - property uniqueness constraint violated. Property uniqueness constraint\nviolated: Node(2) already exists with label `Account` and property `id` = 'A-3101'."},
   {"say": "Use `MERGE`, one piece at a time: the two nodes first, then the relationship. On the test Mac, the same login sent two times gave one link.", "lang": "cypher",
    "code": "MERGE (a:Account {id: $accountId})\nMERGE (d:Device {id: $deviceId})\nMERGE (a)-[u:USES]->(d)\n  ON CREATE SET u.firstSeen = datetime($at)\nSET u.lastSeen = datetime($at)\n\n// the same MERGE two times with D-900, then:\n// MATCH (a:Account {id: 'A-3101'})-[u:USES]->(d:Device {id: 'D-900'}) RETURN count(u) AS links\n// links: 1"},
   {"say": "Add a constraint for each label that you merge on. The Neo4j manual says that `MERGE` alone guarantees that the pattern exists, not that it is unique, under concurrent loads. The constraint also gives each `MERGE` an index seek.", "lang": "cypher",
    "code": "CREATE CONSTRAINT account_id IF NOT EXISTS FOR (a:Account) REQUIRE a.id IS UNIQUE;\nCREATE CONSTRAINT device_id  IF NOT EXISTS FOR (d:Device)  REQUIRE d.id IS UNIQUE;"}
  ]
 },
 "lab": {
  "title": "Write the four queries of the fraud team in Cypher, against a real Neo4j",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/model/l08/schema.cypher", f"{lab}/main/resources/sfz/model/l08/suspicious-pairs.cypher",
            f"{lab}/main/resources/sfz/model/l08/ring.cypher", f"{lab}/main/resources/sfz/model/l08/money-cycles.cypher"],
  "run": "./gradlew :nosql:test --tests 'sfz.model.l08.*'",
  "steps": [
   "Start Docker, and run the tests from the `labs` folder. Testcontainers starts one `neo4j:2026.10.1` container. On the test Mac, 1 test passed (it checks the seed graph) and 8 failed.",
   "Each exercise is one `.cypher` file with a placeholder query. The comment at the top gives the parameters, the columns and the order.",
   "Write `schema.cypher`: one uniqueness constraint named `account_id` on `Account.id`.",
   "Write `suspicious-pairs.cypher` and `ring.cypher`. A plan test checks that the ring starts with `NodeUniqueIndexSeek`.",
   "Write `money-cycles.cypher`, with each cycle once."
  ],
  "hints": [
   "Pairs: `(a:Account)-[:USES]->(x)<-[:USES]-(b:Account) WHERE a.id < b.id` gives each pair once. Sort with `WITH a, b, x ORDER BY x.id` before `collect(x.id)`.",
   "Ring: filter inside the repeat: `(x WHERE NOT coalesce(x.kind, '') IN $skipKinds)`. Phones have no `kind`.",
   "Cycles: `WHERE all(n IN nodes(p) WHERE a.id <= n.id)` keeps the copy that starts at the smallest id."
  ],
  "done_when": "All 9 tests in `FraudGraphTest` pass."
 },
 "drill": {
  "title": "The ring query from memory",
  "minutes": 4,
  "prompt": "Close the lesson and the lab. Write the Cypher that returns each account one to three steps from A-3101, with the fewest steps to each. Skip identifiers whose `kind` is `'store kiosk'`. Then write what makes the query start fast.",
  "answer": {"lang": "cypher",
   "src": "MATCH (start:Account {id: 'A-3101'})\n      ((:Account)-[:USES]->(x WHERE coalesce(x.kind, '') <> 'store kiosk')<-[:USES]-(:Account)){1,3}\n      (other:Account)\nWHERE other <> start\nRETURN other.id AS account, min(size(x)) AS steps   // x holds one identifier per step\nORDER BY steps, account;\n\n// Fast start: a uniqueness constraint on Account.id gives the planner an index,\n// so the walk starts with NodeUniqueIndexSeek, not a scan of each Account."}
 },
 "recap": [
  "In a table each step is two index lookups and a self join, and in a graph a step follows stored links.",
  "A property graph has nodes and relationships with labels, types and properties, and Cypher draws the pattern that `MATCH` finds.",
  "A quantified path pattern repeats a step, and a cycle comes back once from each of its nodes.",
  "A uniqueness constraint makes the walk start with an index seek, and a bound and a filter keep a supernode out."
 ],
 "quiz": [
  {"q": "A walk from a flagged account reaches 3 accounts at step 2 and 4,800 at step 3. What is the most likely cause?",
   "options": ["Neo4j has no index on the relationships",
               "Step 3 went through an identifier that thousands of accounts share",
               "The query used the older `*` syntax",
               "Cycles made the walk count accounts two times"],
   "answer": 1,
   "why": "A walk pays for the paths that it explores, and one node with thousands of relationships multiplies them. On the test Mac, the kiosk took step 3 from 2 paths to 14. Filter the identifier, cap its degree, or do not store it."},
  {"q": "A teammate says: \"GQL became an ISO standard in 2024, so we must rewrite each Cypher query.\" What is correct?",
   "options": ["Neo4j removed Cypher when GQL came out",
               "GQL is SQL with graph functions",
               "Cypher supports most mandatory GQL features, so a `MATCH ... RETURN` mostly stays",
               "GQL runs only in one cloud product"],
   "answer": 2,
   "why": "The Neo4j manual says that Cypher supports the majority of mandatory GQL features and lists the gaps. On the test Mac, Neo4j 2026.10.1 ran Cypher 25. GQL is its own language, not SQL."},
  {"q": "`PROFILE` of a ring query shows `NodeByLabelScan` reading 10 million `Account` nodes, then `Filter` keeping one. What fixes it?",
   "options": ["A uniqueness constraint or an index on `Account.id`",
               "An index on the `USES` relationship type",
               "`LIMIT 1` at the end",
               "The older `*1..3` syntax"],
   "answer": 0,
   "why": "The scan finds the start node. On the test Mac, the constraint changed the start to `NodeUniqueIndexSeek` with 2 hits, and the `Expand(All)` steps stayed the same. `LIMIT` cuts the rows that come back, not the scan."},
  {"q": "`MATCH p = (a:Account)-[:TRANSFERRED_TO]->{3,6}(a)` returns 7 rows on a graph with one cycle of 3 transfers and one of 4. Why 7?",
   "options": ["Neo4j counts each transfer of the cycles",
               "The query found each cycle once from each of its nodes",
               "The bound {3,6} added paths of 5 and 6",
               "Each relationship was followed two times"],
   "answer": 1,
   "why": "A cycle has no first node, so the pattern matches it from each of its accounts: 3 + 4 = 7. Cypher never follows one relationship two times in one match. The lab keeps the copy that starts at the smallest id."},
  {"q": "The recursive CTE of the compare finds the same 8 accounts as the Cypher. What stops the CTE from walking back along its own path?",
   "options": ["`UNION ALL` drops the repeated rows",
               "PostgreSQL stops a CTE after 3 rounds",
               "The path array, with `b.account_id <> ALL (r.path)`",
               "The index on `identifier_id`"],
   "answer": 2,
   "why": "The lesson \"Recursive CTEs: trees and graphs in SQL\" built this guard. Each row carries its path, and the step refuses an account that is already on it. `WHERE r.steps < 3` is the bound. `UNION ALL` keeps duplicates.",
   "from": "model-07"}
 ],
 "terms": [
  {"term": "Node", "plain": "A thing in a graph, with labels and properties: an account, a device, a phone."},
  {"term": "Relationship", "plain": "A link between exactly two nodes, with one type, a direction and properties."},
  {"term": "Property graph", "plain": "The data model of nodes and relationships with labels, types and properties."},
  {"term": "Quantified path pattern", "plain": "A part of a Cypher pattern in brackets with a count, such as {1,3}, that repeats a step."},
  {"term": "Supernode", "plain": "A node with very many relationships, which floods each walk that goes through it."},
  {"term": "PROFILE", "plain": "Runs a Cypher query and shows its plan, with the rows and database hits of each step."},
  {"term": "GQL", "plain": "ISO/IEC 39075:2024, the ISO standard language for property graphs."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the fraud team wants Neo4j when PostgreSQL can run a recursive CTE. Explain what each design pays for one step, what stays the same, and when you keep the table.",
  "answer": "In PostgreSQL each step goes through the link table two times, an index lookup from the account to its identifiers and one from each identifier to its other accounts, so three steps are six joins in a recursive CTE. Neo4j finds the start through an index and then follows the stored relationships of each node; on the test Mac the expand steps used no index. Both return the same 8 accounts on the lab graph, and both pay for each path: the walk went from 2 paths to 14 at step 3 because of a kiosk. So both need a bound and a filter. If the questions are one or two steps of a known shape, or totals over all payments, I keep the table. For rings and paths of unknown length, the graph is easier to write and to keep fast."
 },
 "deeper": {
  "minutes": 10,
  "body": "The lesson \"Inside Neo4j: native graph storage, memory and clustering\" opens the store. It shows how nodes and relationships sit on disk, how to size the page cache, and how Neo4j runs on several machines.\n\nCypher has match modes. The default never follows one relationship two times in one match; the manual names it `DIFFERENT RELATIONSHIPS`. `REPEATABLE ELEMENTS` lets a walk follow a relationship again, so it needs a bound, and `ACYCLIC` stops a walk from visiting a node two times."
 },
 "sources": [
  {"title": "Neo4j Cypher Manual: variable-length patterns", "url": CY + "patterns/variable-length-patterns/"},
  {"title": "Neo4j Cypher Manual: relationship uniqueness", "url": CY + "patterns/unique-relationship-paths/"},
  {"title": "Neo4j Cypher Manual: MERGE", "url": CY + "clauses/merge/"},
  {"title": "Neo4j Cypher Manual: GQL conformance", "url": CY + "appendix/gql-conformance/"},
  {"title": "Wikipedia: Graph Query Language", "url": "https://en.wikipedia.org/wiki/Graph_Query_Language"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/model08_stage.py)
from model08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print("wrote", out)
