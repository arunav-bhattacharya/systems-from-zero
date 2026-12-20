"""Lesson model-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model09.py

The running example: who owns the shop M-0042 (Northwind Bikes), through holding companies C-7, C-2, C-9 and C-1.
Each number and each output comes from a run on the test Mac (Apple M2 Max; PostgreSQL 18.7 from env/postgres.yml;
the Kotlin demos and tests of labs/nosql, model l09) or from a source that the text names. The runs are listed in
brief/retrofit/model-09.md. No SPARQL engine, Datalog engine or GraphQL server ran: those facts have a source.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()

# ------------------------------------------------------------------ part 1
S0 = """Write each fact as three parts: subject, predicate, object. A question is then a set of patterns, and each shared variable is a join.

Three facts about the shop M-0042:

- `ex:M-0042 ex:name "Northwind Bikes"`: the shop has a name.
- `ex:C-7 ex:owns ex:M-0042`: the company C-7 owns it.
- `ex:C-2 ex:owns ex:C-7`: C-2 owns C-7, one level up.

The first part is the subject, the second is the predicate, the third is the object. When the object is a value, the triple is a property. When it names another thing, the triple is an edge. That is the data model of RDF, the Resource Description Framework, and a database that stores it is a triple store.

Names in RDF are IRIs, global names that look like web addresses, such as `https://example.test/pay#C-7`. In Turtle, a text format of RDF, `@prefix ex: <https://example.test/pay#> .` lets you write `ex:C-7`. Two sets of facts that use one IRI mean one company, so you merge them by loading both into one store.

SPARQL, the query language of RDF, asks with triple patterns. A name that starts with `?` is a variable:

```text
SELECT ?owner ?country WHERE {
    ?owner  ex:owns     ?mid .
    ?mid    ex:owns     ex:M-0042 .
    ?owner  ex:country  ?country .
}
```

A variable in two patterns must have one value in both. So `?mid` joins the first two patterns, and `?owner` joins the first and the third. The box puts the triples in one PostgreSQL table with three columns. It writes the query as a join of that table with itself, once for each pattern. On the test Mac it returned C-2 and LU.

Wikidata, the knowledge base behind Wikipedia, answers SPARQL queries. RDF 1.2 adds the triple term: a triple used as a term inside another triple, so a store can say who reported an ownership. RDF 1.2 Concepts is a W3C Candidate Recommendation Draft of 16 November 2026. SPARQL 1.2 Query is a Working Draft of 19 December 2026.

Next action: run the box, and say which line of the SQL is `?mid`."""


def views(graph):
    def draw(s, x, y):
        if graph:
            s.card(x + 10, y, 90, 34, "C-2", "lilac")
            s.card(x + 220, y, 90, 34, "C-9", "lilac")
            s.card(x + 115, y + 72, 90, 34, "C-7", "acc")
            s.card(x + 115, y + 144, 90, 34, "M-0042", "butter")
            s.line(x + 70, y + 38, x + 130, y + 68, "ln", True)
            s.line(x + 250, y + 38, x + 190, y + 68, "ln", True)
            s.line(x + 160, y + 110, x + 160, y + 140, "ln", True)
            s.text(x + 160, y + 204, "each owns triple is an edge", "cap mute")
        else:
            rows = [("C-7", "owns", "M-0042", "stone"), ("C-2", "owns", "C-7", "stone"),
                    ("C-9", "owns", "C-7", "stone"), ("M-0042", "name", "Northwind", "stone")]
            for i, h in enumerate(("s", "p", "o")):
                s.text(x + 55 + i * 105, y + 14, h, "cap sm mute")
            for r, (a, b, c, hue) in enumerate(rows):
                yy = y + 24 + r * 40
                for i, v in enumerate((a, b, c)):
                    s.card(x + 10 + i * 105, yy, 95, 32, v, "lilac" if i == 1 else hue)
            s.text(x + 160, y + 204, "one table, three columns", "cap mute")
    return draw


L0 = ("Four triples in two views. Table: rows C-7 owns M-0042, C-2 owns C-7, C-9 owns C-7, M-0042 name Northwind, in "
      "columns s, p, o. Graph: C-2 and C-9 point to C-7, and C-7 points to M-0042.")
V0 = [("Rows of one table", views(False)), ("The same rows as a graph", views(True))]
FIG0 = figure(
    "One table of triples is also a graph",
    "Four triples about M-0042. A row with a name as its object is a property; a row with a thing as its object is an edge.",
    compare(L0, 218, *V0), compare(L0, 218, *V0, wide=False),
    "The triples of the box below. C-7 is the node that the query of the text joins on (`?mid`).")

TRY0 = {"lang": "sql", "title": "in psql", "src": """-- a triple store as one table of three columns
CREATE TABLE triple (s text, p text, o text, PRIMARY KEY (s, p, o));
INSERT INTO triple VALUES
  ('ex:M-0042', 'ex:name',    'Northwind Bikes'),
  ('ex:C-7',    'ex:owns',    'ex:M-0042'),
  ('ex:C-2',    'ex:owns',    'ex:C-7'),
  ('ex:C-9',    'ex:owns',    'ex:C-7'),
  ('ex:C-2',    'ex:country', 'LU');

-- SELECT ?owner ?country WHERE { ?owner ex:owns ?mid . ?mid ex:owns ex:M-0042 . ?owner ex:country ?country . }
SELECT t1.s AS owner, t3.o AS country
FROM triple t1
JOIN triple t2 ON t2.s = t1.o   AND t2.p = 'ex:owns' AND t2.o = 'ex:M-0042'   -- ?mid
JOIN triple t3 ON t3.s = t1.s   AND t3.p = 'ex:country'                        -- ?owner
WHERE t1.p = 'ex:owns';
"""}

EXP0 = """```text
CREATE TABLE
INSERT 0 5
 owner  | country
--------+---------
 ex:C-2 | LU
(1 row)
```

C-9 also owns C-7, but it has no `ex:country` triple, so the third pattern drops it. Three patterns, three copies of one table."""

# ------------------------------------------------------------------ part 2
S1 = """Define a walk of any length with two rules, and evaluate them semi-naively. Each round joins only the facts that were new in the round before.

Datalog is a database language from logic programming. A program has facts, which are rows, and rules, which define new tables from old ones:

```text
owns("C-7", "M-0042").   owns("C-2", "C-7").   owns("C-9", "C-7").   owns("C-1", "C-2").

controls(X, Y) :- owns(X, Y).
controls(X, Z) :- controls(X, Y), owns(Y, Z).
```

Read `:-` as "if" and the comma as "and". A name with a capital letter is a variable. The second rule names `controls` on both sides, so it is recursive, and the shared `Y` is a join. The program has no loop. The engine applies the rules round after round, until a round derives nothing new: the fixpoint.

Naive evaluation joins all known facts in each round. The demo of the box counts its work on a chain C-1, C-2, ... C-n, where each company owns the next. On the test Mac, 200 companies gave 19,900 facts in 199 rounds and 2,626,999 derivations. Each doubling of the chain made about eight times the work.

Semi-naive evaluation uses one rule: a new fact needs a new part. A join of two old facts can only find an old fact. So each round joins only the delta, the facts that were new in the round before. The figure shows the rounds on the four facts above. The `semiNaive` of the lab makes 19,900 derivations on the 200-company chain, one for each fact.

You know this from the lesson "Recursive CTEs: trees and graphs in SQL". The recursive term of a PostgreSQL CTE reads only the working table, the rows of the round before. On the test Mac, the CTE of the compare below found the same 19,900 facts in 47 to 59 ms over three runs.

CodeQL, which finds security bugs in code, uses the language QL, and its manual says that the semantics of QL are based on Datalog.

Next action: predict the derivations for 400 companies, then run the demo."""


def fig1(wide):
    return flow("Semi-naive rounds on four owns facts. Round 0: the 4 owns facts. Round 1: 3 new facts, C-1 controls C-7, "
                "C-2 and C-9 control M-0042. Round 2: 1 new fact, C-1 controls M-0042. Round 3: nothing new, the fixpoint.",
                [(("Round 0", "Round 0"), ("4 owns facts", "4 owns facts"), "lilac"),
                 (("Round 1", "Round 1"), ("3 new facts", "3 new facts"), "lilac"),
                 (("Round 2", "Round 2"), ("1 new fact", "1 new fact"), "lilac"),
                 (("Round 3", "Round 3"), ("0 new: stop", "0 new: stop"), "acc")], wide=wide)


FIG1 = figure(
    "Each round joins only the facts that the round before found, until a round finds none",
    "Semi-naive evaluation of the two controls rules on the four owns facts of the text.",
    fig1(True), fig1(False),
    "Counted on the test Mac with a short Python script of the same rules: 8 facts, 4 rounds. The PostgreSQL CTE found the same four holders of M-0042.")

TRY1 = {"lang": "text", "title": "from the labs folder",
        "src": "./gradlew -q :nosql:demo -Pmain=sfz.model.l09.demo.NaiveRoundsDemoKt\n"}

EXP1 = """```text
companies  facts    rounds  derivations
       50    1225      49       39,249
      100    4950      99      323,499
      200   19900     199    2,626,999
      400   79800     399   21,173,999
```

The facts are n(n-1)/2, one for each pair on the chain, and the rounds are n - 1. At 200 companies, naive evaluation makes 132 derivations for each fact that it keeps. The counts are exact, so your run gives the same numbers."""

# ------------------------------------------------------------------ part 3
S2 = """GraphQL is a query language for an API, not a database. An app names the fields that it wants, and the server answers with JSON in that shape.

An API is the set of requests that one program accepts from others. With GraphQL, a phone app sends one query:

```text
query {
  payments(merchant: "M-0042", last: 3) {
    id
    amountMinor
    account { iban customer { name } }
  }
}
```

The answer has the shape of the query: a list of payments, each with its account, and each account with the name of its customer. When two payments share an account, the account comes two times. The app gets what it shows on the screen with no join.

The server publishes a schema, a typed list of what an app can ask:

```text
type Payment  { id: ID!  amountMinor: Int!  account: Account }
type Account  { iban: String!  customer: Customer }
```

`!` means never null. An app can ask only for the fields of the schema and follow only its links. There is no "each owner at any depth" unless a person writes a field for it, so GraphQL has no `+` as SPARQL has. A walk of the owners of M-0042 is a field such as `controllers`, whose code runs the recursive CTE one time on the server.

Behind the schema can be anything: PostgreSQL, DynamoDB, Neo4j or three other services. For each field of each object, the server calls a resolver, a function that you write. The lab gives you `NaiveResolvers`, which does that over three services. On the test Mac, its test passed with 100 backend calls for one query of 50 payments. That is 1 for the list, 50 for the accounts and 49 for the customers. One account did not exist.

The specification changes slowly. The September 2025 edition was the first since October 2021, and it added OneOf input objects and schema coordinates, standard names such as `Payment.account`.

Next action: run the one test of the box, and read the call count in `ResolversTest.kt`."""

TRY2 = {"lang": "text", "title": "from the labs folder",
        "src": "./gradlew :nosql:test --tests 'sfz.model.l09.ResolversTest'\n"}

EXP2 = """With the stubs of the lab, the given naive resolvers pass and the batched ones fail:

```text
ResolversTest > naive resolvers make one call for the list plus one per payment and one per account() PASSED
ResolversTest > batched resolvers make one call per level, whatever the number of payments() FAILED
...
6 tests completed, 5 failed
```

The passed test checks `b.calls` = 100 for 50 payments. The failed tests are the part of the lab that you write."""

# ------------------------------------------------------------------ part 4
S3 = """Batch the resolvers by level: collect the keys of one level, and fetch them in one call. A query then costs one call per level, for any page size.

A resolver that fetches its own record makes one call for each object. `Query.payments` runs one time and returns N payments. `Payment.account` runs N times, and `Account.customer` runs N more times. That is 1 + N + N calls. It is the N+1 problem of the lesson "SQL from the JVM: JDBC, pools, batching and migrations", one layer up.

The demo of the box makes each backend call sleep 2 ms, a round trip to another service. On the test Mac, over three runs:

1. 10 payments: 21 calls, 54 to 55 ms.
2. 50 payments: 101 calls, 244 to 251 ms.
3. 200 payments: 401 calls, 994 to 1003 ms.

The app chooses the query. So a new screen can add one nested field and multiply the calls, with no change on the server.

The fix is a loader. A resolver gives its key to the loader and gets back a promise. After each resolver of the level asks, the loader makes one call with all the different keys: `WHERE account_id = ANY(?)` in SQL, or one `BatchGetItem` in DynamoDB. The DataLoader README says that it coalesces the loads of one frame of execution, and keeps a cache for one request. The tests of the lab expect `BatchedResolvers` to make 3 calls for 5 and for 50 payments, one per level. A shop with no payments costs 1.

In Spring for GraphQL, a `@BatchMapping` method gets the list of parent objects of a level and loads their children in one call.

Picture the clerk of a card index in a back room. A careless clerk walks to the accounts drawer once for each payment. A careful clerk reads the list first, writes down the different account numbers, and walks one time.

Write a test that counts the calls of each query, as `ResolversTest` does. Then a new field cannot bring the N+1 back quietly.

Next action: predict the calls for 200 payments, then run the demo three times."""


def fig3(wide):
    return bars([("10 payments", 21, "21 calls", "lilac"), ("50 payments", 101, "101 calls", "lilac"),
                 ("200 payments", 401, "401 calls", "lilac"), ("Batched, any page", 3, "3 calls", "butter")], 401,
                "Bars: backend calls of one GraphQL query. Field by field: 21 calls for 10 payments, 101 for 50, 401 for 200. "
                "Batched by level: 3 calls for any page size.", 2, wide=wide)


FIG3 = figure(
    "Field by field, 200 payments cost 401 calls; batched by level, 3",
    "Backend calls of one query for a page of payments, each with its account and customer.",
    fig3(True), fig3(False),
    "Field by field: ResolverCallsDemo on the test Mac. Batched: the BatchedResolvers tests of the lab, which check 3 calls.")

TRY3 = {"lang": "text", "title": "from the labs folder",
        "src": "./gradlew -q :nosql:demo -Pmain=sfz.model.l09.demo.ResolverCallsDemoKt\n"}

EXP3 = """One of three runs on the test Mac:

```text
payments  backend calls  time
      10             21  54 ms
      50            101  244 ms
     200            401  1003 ms
```

The calls are exact: 1 + N + N. The times are about 2.5 ms a call, because `Thread.sleep(2)` sleeps at least 2 ms. Your times can be a little different."""

L = {
 "id": "model-09",
 "format": 2,
 "title": "Triples, Datalog and GraphQL",
 "minutes": 45,
 "goal": "By the end, you can write facts as triples and read a SPARQL query as a join. You can run recursive rules the semi-naive way, and keep a GraphQL server at one call per level.",
 "before": [
  {"id": "model-08", "idea": "A property graph stores nodes and relationships, and Cypher draws the pattern that it finds."},
  {"id": "model-07", "idea": "A recursive CTE repeats a join on the rows of the round before, until a round adds none."}
 ],
 "warmup": {
  "q": "A team puts GraphQL in front of its services. An app asks for 50 payments, each with its account, in one request. In the simplest server, each field has its own fetch. How many calls reach the accounts service?",
  "options": ["One, because GraphQL joins the data in the database",
              "50, because the account resolver runs once for each payment",
              "None, because GraphQL keeps a copy of each account",
              "Two, one for each level of the request"],
  "answer": 1,
  "why": "GraphQL asks a server for data; it is not a database. The server runs a resolver for each field of each object, so the account resolver runs 50 times. One call per level needs batching, and batching is not the default."
 },
 "sections": [
  {"h": "A fact in three parts: subject, predicate, object", "body": S0, "figure": FIG0,
   "refs": [{"title": "W3C: RDF 1.2 Concepts and Abstract Data Model", "url": "https://www.w3.org/TR/rdf12-concepts/", "kind": "docs"},
            {"title": "W3C: SPARQL 1.2 Query Language (Working Draft)", "url": "https://www.w3.org/TR/sparql12-query/", "kind": "docs"}],
   "try": {"title": "Store triples in one table, and run a SPARQL query as SQL", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL 18: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz -d course`.",
              "Paste the box. Say which join is `?mid` and which is `?owner`."],
    "code": TRY0, "expect": EXP0}},
  {"h": "Rules that name themselves: Datalog, and the work a careless engine repeats", "body": S1, "figure": FIG1,
   "refs": [{"title": "CodeQL: About the QL language", "url": "https://codeql.github.com/docs/ql-language-reference/about-the-ql-language/", "kind": "docs"}],
   "try": {"title": "Count the work of naive evaluation", "minutes": 3,
    "steps": ["Read `labs/nosql/src/demo/kotlin/sfz/model/l09/demo/NaiveRoundsDemo.kt`.",
              "Predict the facts and the rounds for a chain of n companies.",
              "Run the demo from the `labs` folder."],
    "code": TRY1, "expect": EXP1}},
  {"h": "GraphQL: a way to ask a server for data, not a graph database", "body": S2,
   "no_figure": "The query, its schema and its answer are code, in the text and the box. A drawing of their shape repeats the code.",
   "refs": [{"title": "GraphQL: the September 2025 edition of the specification", "url": "https://graphql.org/blog/2025-09-08-september-edition/", "kind": "docs"}],
   "try": {"title": "Count the calls of the naive resolvers", "minutes": 3,
    "steps": ["Read `NaiveResolvers` in `labs/nosql/src/main/kotlin/sfz/model/l09/Resolvers.kt`.",
              "Predict its calls for 50 payments, with one account missing.",
              "Run the test of the box from the `labs` folder."],
    "code": TRY2, "expect": EXP2}},
  {"h": "One call per field adds up to N+1 calls, and batching makes one call per level", "body": S3, "figure": FIG3,
   "refs": [{"title": "DataLoader README", "url": "https://github.com/graphql/dataloader", "kind": "read"},
            {"title": "Spring for GraphQL: annotated controllers (@BatchMapping)", "url": "https://docs.spring.io/spring-graphql/reference/controllers.html", "kind": "docs"}],
   "try": {"title": "Count the calls of one query", "minutes": 3,
    "steps": ["Read `labs/nosql/src/demo/kotlin/sfz/model/l09/demo/ResolverCallsDemo.kt`.",
              "Predict the calls for each page size, and the time for 200 payments.",
              "Run the demo from the `labs` folder. Stop PostgreSQL: `docker compose -f env/postgres.yml down -v`."],
    "code": TRY3, "expect": EXP3}}
 ],
 "analogy": "A clerk keeps a card index in a back room. Each card has three boxes: who, what, and to whom. To find who controls a shop, the clerk lays down cards with blanks and fills the blanks so that the cards agree.\n\nA rule on the wall says: when X owns Y and Y owns Z, write a card that says X controls Z. A careless clerk reads each card in the box on each pass. A careful clerk reads only the cards from the last pass, and stops after a pass that writes no card.\n\nThe picture breaks at the end. A clerk notices a card already seen, and an engine skips repeated work only when its code does.",
 "in_your_world": "You meet RDF in the JSON-LD labels of web pages and in Wikidata. You meet Datalog under CodeQL scans on your pull requests. You meet GraphQL in front of services, often your own. Count the backend calls of each GraphQL query in a test, and give each list field a batch loader.",
 "mistake": "The usual mistake is a GraphQL server whose resolvers each fetch one record. It is fast with 10 rows in a test, and a page of 200 payments makes 401 calls in production. Batch each level, and keep a test that counts the calls.",
 "compare": {
  "title": "Who controls M-0042: Datalog and a recursive CTE",
  "a": {"label": "Datalog", "lang": "text", "title": "two rules and a query",
        "src": "controls(X, Y) :- owns(X, Y).\ncontrols(X, Z) :- controls(X, Y), owns(Y, Z).\n\n?- controls(Who, \"M-0042\")."},
  "b": {"label": "PostgreSQL WITH RECURSIVE", "lang": "sql", "title": "the same rules as SQL",
        "src": "WITH RECURSIVE controls(holder, company) AS (\n    SELECT holder, company FROM owns            -- controls(X, Y) :- owns(X, Y).\n  UNION\n    SELECT c.holder, o.company                  -- controls(X, Z) :-\n    FROM controls c                             --   controls(X, Y),\n    JOIN owns o ON o.holder = c.company         --   owns(Y, Z).\n)\nSELECT holder FROM controls WHERE company = 'M-0042' ORDER BY holder;"},
  "note": "On the test Mac, the SQL on PostgreSQL 18.7 returned C-1, C-2, C-7 and C-9. With a cycle of ownership added, UNION dropped the rows already found, and the walk stopped at 11 facts. The Datalog was not run: no Datalog engine is in the labs. Both say the same rule, and the shared Y of Datalog is the join of the SQL."
 },
 "worked": {
  "title": "Who is at the top of Northwind Bikes, asked three ways",
  "steps": [
   {"say": "Start from the facts as triples. Two companies own C-7, C-7 owns the shop, and C-1 is one level higher.", "lang": "text",
    "code": "ex:C-7  ex:owns  ex:M-0042 .\nex:C-2  ex:owns  ex:C-7 .\nex:C-9  ex:owns  ex:C-7 .\nex:C-1  ex:owns  ex:C-2 ."},
   {"say": "SPARQL says \"one or more owns steps\" with the property path `ex:owns+`. The SPARQL 1.1 standard defines `+` as one or more matches. No SPARQL engine ran; the answer comes from the CTE of the compare.", "lang": "text",
    "code": "PREFIX ex: <https://example.test/pay#>\nSELECT ?c WHERE { ?c ex:owns+ ex:M-0042 . }\n# the CTE gave C-1, C-2, C-7, C-9"},
   {"say": "Datalog says it with the two rules and a query. Semi-naive evaluation finds C-7 in round 0, C-2 and C-9 in round 1, and C-1 in round 2, then stops in round 3.", "lang": "text",
    "code": "controls(X, Y) :- owns(X, Y).\ncontrols(X, Z) :- controls(X, Y), owns(Y, Z).\n?- controls(C, \"M-0042\")."},
   {"say": "GraphQL has no recursion. The schema offers a field, and its resolver runs the recursive CTE one time on the server. The app makes one request for any depth.", "lang": "text",
    "code": "type Merchant {\n  id: ID!\n  controllers: [Company!]!   # resolver runs WITH RECURSIVE once\n}\n\nquery { merchant(id: \"M-0042\") { controllers { id } } }"}
  ]
 },
 "lab": {
  "title": "A triple store, a semi-naive evaluator and a batched resolver",
  "minutes": 15,
  "files": [f"{lab}/main/kotlin/sfz/model/l09/TripleStore.kt", f"{lab}/main/kotlin/sfz/model/l09/Reachability.kt",
            f"{lab}/main/kotlin/sfz/model/l09/Resolvers.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.model.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder; no Docker is needed. On the test Mac, 2 of 17 tests passed and 15 failed.",
   "In `TripleStore.kt`, write `match`: unify the subject, the predicate and the object of the pattern with each triple.",
   "In `Reachability.kt`, write `semiNaive`: join only the delta with `owns` each round, and count each join as a derivation.",
   "In `Resolvers.kt`, write `BatchedResolvers.resolve` with one backend call per level."
  ],
  "hints": [
   "A helper `unify(term, value, bindings): Bindings?` that returns null on a mismatch keeps `match` short. Run it for s, then p, then o.",
   "In `semiNaive`, test each derived fact against all known facts, not only the delta, or a cycle never ends.",
   "`payments.mapTo(LinkedHashSet()) { it.accountId }` gives the different ids in order. Skip the call when the set is empty."
  ],
  "done_when": "All 17 tests in `TripleStoreTest`, `ReachabilityTest` and `ResolversTest` pass."
 },
 "drill": {
  "title": "Rules, a path and a batch from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write the two Datalog rules for `controls` over `owns`, and the SPARQL query for each company that controls `ex:M-0042` at any depth. Then write what semi-naive evaluation joins in a round, and what a batched resolver sends for each level.",
  "answer": {"lang": "text",
   "src": "controls(X, Y) :- owns(X, Y).\ncontrols(X, Z) :- controls(X, Y), owns(Y, Z).\n\nPREFIX ex: <https://example.test/pay#>\nSELECT ?c WHERE { ?c ex:owns+ ex:M-0042 . }\n\nSemi-naive: each round joins only the facts that were new in the round before\n(the delta) with owns, and stops when a round adds nothing (the fixpoint).\nBatched resolver: one call per level, with the different keys\nthat each resolver of that level asked for."}
 },
 "recap": [
  "A triple is subject, predicate, object, and a SPARQL query is a join of one three-column table with itself.",
  "Semi-naive evaluation joins only the new facts of the round before, so each fact of a chain costs one derivation.",
  "GraphQL is a query language for an API: the answer has the shape of the query, and the schema has no recursion.",
  "One resolver call per object costs 1 + N + N calls, and a loader per level costs one call per level."
 ],
 "quiz": [
  {"q": "A triple store holds facts such as `ex:A-1001 ex:paid ex:pay-81723`. How does it answer `SELECT ?m WHERE { ex:A-1001 ex:paid ?p . ?p ex:merchant ?m . }`?",
   "options": ["It reads a shop index that each triple store keeps",
               "It matches the first pattern, then the second for each value of `?p`: a join on `?p`",
               "It reads each triple whose subject is `?m`",
               "It refuses the query until a schema declares `ex:paid`"],
   "answer": 1,
   "why": "A variable in two patterns must have one value in both: a join. The box ran the same shape as a self join in PostgreSQL. `?m` is a variable, not a subject to look up."},
  {"q": "Semi-naive evaluation of the `controls` rules is in round 12. Which facts does it join with `owns`?",
   "options": ["Each `controls` fact found so far",
               "Only the `owns` facts added in round 11",
               "A sample of the facts, to save time",
               "Only the `controls` facts that were new in round 11"],
   "answer": 3,
   "why": "A new fact needs a new part. A join of older facts finds only older facts. Joining everything is naive evaluation, which made 2,626,999 derivations on the 200-company chain against 19,900."},
  {"q": "A GraphQL query asks for 20 shops, each with its 10 newest payments, and each payment with its account. One resolver per field, no batching. How many backend calls?",
   "options": ["3", "31", "221", "2,001"],
   "answer": 2,
   "why": "One call for the 20 shops, 20 for their payments, and 200 for the accounts: 221. With a loader per level it is 3. 31 forgets that the account resolver runs once for each payment."},
  {"q": "Which statement about GraphQL is true?",
   "options": ["It is a query language for APIs, and its resolvers can read from any store",
               "It is the query language of graph databases, standard as GQL",
               "Apps can send recursive queries such as \"all accounts within three steps\"",
               "It returns each object once, with no repeats"],
   "answer": 0,
   "why": "GraphQL sits in the API, over any store. GQL is the graph language of the lesson \"Graph databases with Neo4j and Cypher\". GraphQL has no recursion, and its answers repeat an account under each of its payments."},
  {"q": "In a PostgreSQL recursive CTE, the recursive term reads only the working table, the rows of the round before. In Datalog terms, which evaluation is that?",
   "options": ["Naive evaluation",
               "Top-down evaluation, as in Prolog",
               "No evaluation: PostgreSQL rewrites it into a fixed number of joins",
               "Semi-naive evaluation: each round joins only the new rows of the round before"],
   "answer": 3,
   "why": "The working table is the delta. Each round joins it with the base table, until a round makes no rows. On the test Mac, the CTE found the same 19,900 facts as the semi-naive count of the lab.",
   "from": "model-07"}
 ],
 "terms": [
  {"term": "Triple", "plain": "One RDF fact: subject, predicate, object."},
  {"term": "IRI", "plain": "A global name in RDF that looks like a web address, such as `https://example.test/pay#C-7`."},
  {"term": "SPARQL", "plain": "The query language of RDF: triple patterns with variables, joined on the shared variables."},
  {"term": "Fixpoint", "plain": "The round where the rules derive nothing new."},
  {"term": "Semi-naive evaluation", "plain": "Recursive rules evaluated by joining, each round, only the facts that were new in the round before."},
  {"term": "Resolver", "plain": "The function that a GraphQL server runs for one field of one object."},
  {"term": "DataLoader", "plain": "A loader that collects the keys of one level, fetches them in one call, and caches them for the request."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"SPARQL, Datalog and GraphQL are three graph databases.\" Explain what each one is, and where each one keeps its cost down.",
  "answer": "SPARQL is the query language of RDF triple stores: each pattern matches triples, and each shared variable is a join of the one triple table with itself. Datalog is a rule language: two rules define controls at any depth, and semi-naive evaluation keeps the cost to one derivation per fact on a chain, 19,900 against 2,626,999 for naive. A PostgreSQL recursive CTE runs the same way. GraphQL is not a database: it is a query language for an API over any store. Its cost is in the resolvers: field by field, 200 payments made 401 backend calls in the demo, and a loader per level makes 3."
 },
 "deeper": {
  "minutes": 10,
  "body": "Datalog gets harder when a rule says \"not\". `idle(X) :- company(X), not controls_merchant(X).` is safe only after `controls_merchant` is complete, so engines run the rules in layers, and a recursion through a \"not\" has no layers. PostgreSQL has a similar rule. On the test Mac, a recursive reference inside `NOT EXISTS` failed:\n\n```text\nERROR:  recursive reference to query \"controls\" must not appear within a subquery\n```\n\nRDF and property graphs differ most on links that have properties. A property graph puts `since` on the `OWNS` relationship. Classic RDF made the link a node of its own. The triple term of RDF 1.2 lets a triple be a term of another triple."
 },
 "sources": [
  {"title": "W3C: RDF 1.2 Concepts and Abstract Data Model", "url": "https://www.w3.org/TR/rdf12-concepts/"},
  {"title": "W3C: SPARQL 1.1 Query Language (property paths)", "url": "https://www.w3.org/TR/sparql11-query/#propertypaths"},
  {"title": "CodeQL: About the QL language", "url": "https://codeql.github.com/docs/ql-language-reference/about-the-ql-language/"},
  {"title": "GraphQL: the September 2025 edition of the specification", "url": "https://graphql.org/blog/2025-09-08-september-edition/"},
  {"title": "DataLoader README", "url": "https://github.com/graphql/dataloader"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/model09_stage.py)
from model09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print("wrote", out)
