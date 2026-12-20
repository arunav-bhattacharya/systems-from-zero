#!/usr/bin/env python3
"""The story video of model-09, "Triples, Datalog and GraphQL": writes content/story/model-09.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/model09_stage.py): the same back room, the
same people and the same objects, and it plays alone.

The plan:
- The place: the back room of your payment service, where Ivy keeps a card index of companies and shops. She wants to know who controls the shop M-0042.
- The people: Ivy, the clerk (the database, then the GraphQL server), and Leo, who builds the phone app that asks Ivy for data.
- The stake: a careless clerk repeats work that the answer does not need: 2,626,999 derivations for a chain of 200 companies, and 401 backend calls for one page of 200 payments.
- Steps 1 to 4 (part 1): a fact is a card with three boxes (a triple: subject, predicate, object); IRIs and Turtle; a blank in two cards is a variable, and a shared variable is a join; the SPARQL query as a self join of one table of triples (C-2, LU); match in the lab.
- Steps 5 to 8 (part 2): the rule on the wall is a Datalog rule, one of them recursive, until a fixpoint; the careless clerk rereads each card on each pass (naive: 2,626,999 derivations); the careful clerk joins only the tray of new cards (semi-naive: 4, 3, 1, 0 new facts; 19,900 derivations); the recursive CTE does the same.
- Steps 9 to 11 (part 3): Leo names the fields, and the answer has the shape of the query (GraphQL); the schema, with no walk to any depth; one resolver for each field of each object: 100 calls for 50 payments.
- Steps 12 to 15 (part 4): a sequence diagram of the calls field by field (1 + N + N); ResolverCallsDemo: 21, 101 and 401 calls; the loader collects the keys of one level and makes one trip (a sequence diagram: 3 calls); a test that counts the calls, and @BatchMapping.
- Steps 16 and 17: how to do it on your own computer; the return.
- The first fix that fails: read each card on each pass, and fetch each record one at a time. Both give the right answer and repeat work.
- The turn: read only the new cards of the last pass, and stop at a pass with none (semi-naive). Collect the keys of a level, and walk to the drawer one time (a batch loader).
- The real thing: the triple table and its SQL, the Datalog rules, NaiveRoundsDemo, semiNaive of Reachability.kt, NaiveResolvers and BatchedResolvers of Resolvers.kt, ResolverCallsDemo and ResolversTest, in code panels.
- The cost or the limit: an engine skips repeated work only when its code does; GraphQL has no walk to any depth; the app chooses the query, so a new nested field multiplies the calls.
- The return: back in the card room, a page of 200 payments costs 3 calls. In your code, look for a test that counts the backend calls of each query.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model09_stage import STAGE   # noqa: E402
from flat import seq              # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-model-05/m09")
LESSON = json.loads((ROOT / "content/lessons/model-09.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "triple": (LAB / "solution/kotlin/sfz/model/l09/TripleStore.kt").read_text(),
    "reach": (LAB / "solution/kotlin/sfz/model/l09/Reachability.kt").read_text(),
    "res": (LAB / "solution/kotlin/sfz/model/l09/Resolvers.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/model/l09/ResolversTest.kt").read_text(),
    "calls": (LAB / "demo/kotlin/sfz/model/l09/demo/ResolverCallsDemo.kt").read_text(),
    **{f"box{i + 1}": _try_text(i) for i in range(4)},
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"]) + "\n" + LESSON["compare"]["a"]["src"] + "\n" + LESSON["compare"]["b"]["src"]
             + "\n" + "\n".join(s["code"] for s in LESSON["worked"]["steps"])).replace("`", ""),
    # the command of the lab, as the lesson gives it ("from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("*.out"):
        SRC["run_" + f.stem] = f.read_text()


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


I_A, I_B, I_D, I_L = "ia", "ib", "id", "il"
BASE = ["ivy", "ca", "cb", "rule", "dr", "leo", "tray"]
CA = ["C-7", "owns", "M-0042"]
CB = ["C-2", "owns", "C-7"]
START = {"ca": {"rows": CA}, "cb": {"rows": CB}, "tray": {"letters": 0}, "dr": {"open": None}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_NAIVE = seq(["Ivy", "payments", "accounts", "customers"], [
    {"from": "Ivy", "to": "payments", "label": "paymentsOfMerchant"},
    {"from": "payments", "to": "Ivy", "label": "50 payments", "kind": "reply"},
    {"from": "Ivy", "to": "accounts", "label": "account(id)"},
    {"from": "Ivy", "to": "customers", "label": "customer(id)"},
    {"from": "Ivy", "to": "accounts", "label": "account(id)"},
    {"from": "Ivy", "to": "customers", "label": "customer(id)"},
    {"from": "Ivy", "to": "Ivy", "label": "once per payment"},
], label="Field by field: one call for the list, then one account call and one customer call for each payment")

SEQ_BATCH = seq(["Ivy", "payments", "accounts", "customers"], [
    {"from": "Ivy", "to": "payments", "label": "paymentsOfMerchant(M-0042, 50)"},
    {"from": "payments", "to": "Ivy", "label": "50 payments", "kind": "reply"},
    {"from": "Ivy", "to": "Ivy", "label": "collect the ids"},
    {"from": "Ivy", "to": "accounts", "label": "accounts(13 ids)"},
    {"from": "accounts", "to": "Ivy", "label": "12 accounts", "kind": "reply"},
    {"from": "Ivy", "to": "customers", "label": "customers(6 ids)"},
    {"from": "customers", "to": "Ivy", "label": "5 customers", "kind": "reply"},
], label="Batched by level: one call for the payments, one for the accounts, one for the customers")

STORY = {
    "slug": "model-09", "lesson": "model-09", "section": 0,
    "title": "A card index, a rule on the wall, and one trip to the drawer",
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
        # ================= part 1: triples, and a blank that joins
        {"part": 0, "title": "Who controls the shop? Ivy's card index knows",
         "chips": ["One card: one fact", "Shop `M-0042`", "Leo's phone app asks"],
         "show": BASE, "set": START,
         "code": {"title": "three facts about the shop", "lines": cut("text",
             "ex:M-0042 ex:name \"Northwind Bikes\"",
             "ex:C-7 ex:owns ex:M-0042",
             "ex:C-2 ex:owns ex:C-7")},
         "beats": [
             {"say": "This is the back room of your payment service. Ivy keeps a card index of companies and shops here.",
              "mark": ["ivy"], "notes": [["top", "who controls M-0042?", "sand"]]},
             {"say": "Leo builds the phone app, and the app asks Ivy for data.",
              "mark": ["leo"], "move": [[I_L, "req", 0]]},
             {"say": "Today the question is simple: who controls the shop `M-0042`, a bike shop?",
              "voice": "Today the question is simple: who controls the shop M zero zero four two, a bike shop?",
              "mark": ["ca"], "line": [0]},
             {"say": "One card says `C-7` owns the shop. Another card says `C-2` owns `C-7`, one level up.",
              "voice": "One card says the company C seven owns the shop. Another card says C two owns C seven, one level up.",
              "mark": ["ca", "cb"], "line": [1, 2], "move": [[I_A, "msg", 0], [I_B, "msg", 300]]},
             {"say": "A careless clerk does the same work again and again. A careful clerk gets the same answer with far less work.",
              "mark": ["ivy"], "notes": [["top", "same answer, less work", "plain"]]},
         ]},
        {"part": 0, "title": "A fact is a card with three boxes",
         "chips": ["Subject, predicate, object", "A value: a property; a name: an edge", "RDF, IRIs, Turtle"],
         "show": BASE, "set": START,
         "code": {"title": "the facts, in Turtle", "lines": cut("text",
             "@prefix ex: <https://example.test/pay#> .",
             "ex:M-0042 ex:name \"Northwind Bikes\"",
             "ex:C-7 ex:owns ex:M-0042",
             "ex:C-2 ex:owns ex:C-7")},
         "beats": [
             {"say": "Each card has three boxes: who, what, and to whom. In the code, a card is a triple: subject, predicate, object.",
              "mark": ["ca"], "line": [2], "notes": [["left", "a card: a triple", "sand"]]},
             {"say": "When the object is a value, such as a name, the triple is a property. When it names a thing, the triple is an edge.",
              "mark": ["cb"], "line": [1, 3], "notes": [["right", "a name: an edge", "plain"]]},
             {"say": "This model is RDF, the Resource Description Framework. A database that stores it is a triple store.",
              "voice": "This model is R D F, the resource description framework. A database that stores it is a triple store.",
              "mark": ["ivy"]},
             {"say": "Names in RDF are IRIs, global names that look like web addresses. In Turtle, a prefix makes them short.",
              "voice": "Names in R D F are I R Is, global names that look like web addresses. In Turtle, a prefix makes them short.",
              "mark": ["ca"], "line": [0]},
             {"say": "Two sets of facts that use one IRI mean one company. So you merge them when you load both into one store.",
              "voice": "Two sets of facts that use one I R I mean one company. So you merge them when you load both into one store.",
              "mark": ["ca", "cb"], "notes": [["top", "one name, one thing", "mint"]]},
         ]},
        {"part": 0, "title": "A blank in two cards is a join",
         "chips": ["SPARQL triple patterns", "`?mid` joins two patterns", "`?owner` joins two more"],
         "show": BASE, "set": dict(START, cb={"rows": ["?mid", "owns", "M-0042"]}, ca={"rows": ["?owner", "owns", "?mid"]}),
         "code": {"title": "the question, in SPARQL", "lines": cut("text",
             "SELECT ?owner ?country WHERE {",
             "  ?owner  ex:owns     ?mid .",
             "  ?mid    ex:owns     ex:M-0042 .",
             "  ?owner  ex:country  ?country .",
             "}")},
         "beats": [
             {"say": "To find the owner of the owner, Ivy lays down cards with blanks. Then she fills the blanks so that the cards agree.",
              "mark": ["ivy"], "move": [[I_A, "msg", 0], [I_B, "msg", 300]]},
             {"say": "In SPARQL, the query language of RDF, a blank is a variable. Its name starts with a question mark.",
              "voice": "In Sparkle, the query language of R D F, a blank is a variable. Its name starts with a question mark.",
              "mark": ["cb"], "line": [0]},
             {"say": "A variable in two patterns must have one value in both. So `?mid` joins the first two patterns.",
              "voice": "A variable in two patterns must have one value in both. So the blank mid joins the first two patterns.",
              "mark": ["ca", "cb"], "line": [1, 2], "notes": [["top", "?mid: one value", "plain"]]},
             {"say": "And `?owner` joins the first pattern and the third. Each shared variable is a join.",
              "voice": "And the blank owner joins the first pattern and the third. Each shared variable is a join.",
              "mark": ["ca"], "line": [1, 3], "notes": [["top", "a shared blank: a join", "mint"]]},
         ]},
        {"part": 0, "title": "Three patterns are three copies of one table",
         "chips": ["One table `triple(s, p, o)`", "1 row: `ex:C-2`, `LU`", "`C-9` has no country"],
         "show": BASE, "set": START,
         "code": {"title": "in psql", "lines": cut("box1",
             "CREATE TABLE triple (s text, p text, o text,",
             "SELECT t1.s AS owner, t3.o AS country",
             "FROM triple t1",
             "JOIN triple t2 ON t2.s = t1.o",
             "JOIN triple t3 ON t3.s = t1.s",
             "WHERE t1.p = 'ex:owns';",
             " ex:C-2 | LU",
             "(1 row)")},
         "beats": [
             {"say": "Now the real thing. The lab puts the triples in one PostgreSQL table with three columns.",
              "voice": "Now the real thing. The lab puts the triples in one Postgres table with three columns.",
              "mark": ["dr"], "line": [0]},
             {"say": "Each pattern is one copy of that table. So the query joins the table with itself, once for each pattern.",
              "mark": ["ivy"], "line": [1, 2, 3, 4, 5], "notes": [["top", "a self join per pattern", "plain"]]},
             {"say": "Make a guess: how many rows come back? The answer is one row: C-2, in L U.",
              "voice": "Make a guess: how many rows come back? The answer is one row: C two, in L U.",
              "mark": ["cb"], "line": [6, 7], "notes": [["top", "1 row: C-2, LU", "mint"]]},
             {"say": "The company C-9 also owns C-7. But it has no country card, so the third pattern drops it.",
              "voice": "The company C nine also owns C seven. But it has no country card, so the third pattern drops it.",
              "mark": ["ca"]},
         ]},
        {"part": 0, "title": "The lab fills the blanks box by box",
         "chips": ["`TripleStore.match`", "A constant must agree", "A bound blank must agree"],
         "show": BASE, "set": START,
         "code": {"title": "TripleStore.kt", "lines": cut("triple",
             "for (t in triples) {",
             "  b = unify(pattern.s, t.s, b)",
             "  b = unify(pattern.p, t.p, b)",
             "  b = unify(pattern.o, t.o, b)",
             "  if (b != null) out += b",
             "}",
             "return if (bound == value) b else null")},
         "beats": [
             {"say": "In the lab, you write `match`. It tries the pattern on each triple, box by box.",
              "voice": "In the lab, you write the match function. It tries the pattern on each triple, box by box.",
              "mark": ["ivy"], "line": [0, 1, 2, 3], "move": [[I_A, "msg", 0], [I_B, "msg", 300]]},
             {"say": "A constant must equal the value in its box. A free blank takes the value.",
              "mark": ["ca"], "line": [1]},
             {"say": "A blank with a value already must agree. If one box fails, the card does not match.",
              "mark": ["cb"], "line": [4, 6]},
             {"say": "Wikidata, the knowledge base behind Wikipedia, answers SPARQL queries. But who controls the shop at any depth?",
              "voice": "Wikidata, the knowledge base behind Wikipedia, answers Sparkle queries. But who controls the shop at any depth?",
              "mark": ["rule"], "notes": [["top", "any depth?", "sand"]]},
         ]},
        # ================= part 2: the rule on the wall, and the cards of the last pass
        {"part": 1, "title": "The rule on the wall writes new cards",
         "chips": ["Datalog: facts and rules", "`:-` is if, the comma is and", "Stop at the fixpoint"],
         "show": BASE, "set": START,
         "code": {"title": "facts and two rules, in Datalog", "lines": cut("text",
             "owns(\"C-7\", \"M-0042\").",
             "owns(\"C-2\", \"C-7\").",
             "owns(\"C-9\", \"C-7\").",
             "owns(\"C-1\", \"C-2\").",
             "controls(X, Y) :- owns(X, Y).",
             "controls(X, Z) :-",
             "  controls(X, Y), owns(Y, Z).")},
         "beats": [
             {"say": "A rule hangs on the wall. When X owns Y and Y owns Z, write a card: X controls Z.",
              "mark": ["rule"], "line": [5, 6], "notes": [["left", "a rule on the wall", "sand"]]},
             {"say": "In the code, that rule is Datalog, a database language from logic programs. Facts are rows, and rules make new tables.",
              "mark": ["rule"], "line": [0, 1, 2, 3, 4]},
             {"say": "Read the sign as if, and the comma as and. The second rule names controls on both sides, so it is recursive.",
              "mark": ["rule"], "line": [5, 6], "notes": [["left", "recursive: controls twice", "plain"]]},
             {"say": "The program has no loop. Ivy applies the rules pass after pass, until a pass writes no new card.",
              "mark": ["ivy"], "move": [[I_A, "msg", 0], [I_B, "msg", 300]]},
             {"say": "That last state is the fixpoint. But how much work does each pass do?",
              "mark": ["tray"], "notes": [["top", "the fixpoint: nothing new", "mint"]]},
         ]},
        {"part": 1, "title": "A careless clerk rereads each card on each pass",
         "chips": ["Naive evaluation", "200 companies: 2,626,999 derivations", "About eight times per doubling"],
         "show": BASE, "set": START,
         "code": {"title": "Output of NaiveRoundsDemo", "lines": cut("box2 reach",
             "for (c in controls) {",
             "companies  facts    rounds  derivations",
             "       50    1225      49       39,249",
             "      100    4950      99      323,499",
             "      200   19900     199    2,626,999",
             "      400   79800     399   21,173,999")},
         "beats": [
             {"say": "A careless clerk reads each card in the box on each pass. That method is naive evaluation.",
              "mark": ["ivy"], "line": [0], "move": [[I_A, "msg", 0], [I_B, "msg", 0], [I_A, "msg", 600], [I_B, "msg", 600]],
              "notes": [["top", "naive: each card, each pass", "danger"]]},
             {"say": "The demo uses a chain of companies, where each company owns the next one.",
              "mark": ["ca", "cb"]},
             {"say": "Two hundred companies gave nineteen thousand nine hundred facts in one hundred ninety-nine passes.",
              "mark": ["tray"], "line": [1, 4]},
             {"say": "The clerk made two million six hundred twenty-six thousand nine hundred ninety-nine derivations for them.",
              "mark": ["ivy"], "line": [4], "notes": [["top", "2,626,999 derivations", "danger"]]},
             {"say": "That is one hundred thirty-two derivations for each fact that it keeps. Make a guess: what do four hundred companies cost?",
              "mark": ["ivy"], "line": [4]},
             {"say": "About eight times more: twenty-one million one hundred seventy-three thousand nine hundred ninety-nine derivations.",
              "mark": ["ivy"], "line": [5], "notes": [["top", "x8 per doubling", "danger"]]},
         ]},
        {"part": 1, "title": "The careful clerk joins only the new cards",
         "chips": ["Semi-naive evaluation", "The delta: new last pass", "4, 3, 1, then 0 new facts"],
         "show": BASE, "set": START,
         "code": {"title": "Reachability.kt", "lines": cut("reach",
             "var delta: Set<Fact> = owns",
             "while (delta.isNotEmpty()) {",
             "  for (c in delta) {",
             "    for (z in next[c.to].orEmpty()) {",
             "      val f = Fact(c.from, z)",
             "      if (f !in controls) fresh += f",
             "  delta = fresh",
             "}")},
         "beats": [
             {"say": "A careful clerk keeps one rule: a new card needs a new part. Two old cards can only give an old card.",
              "mark": ["ivy"], "notes": [["top", "new fact, new part", "mint"]]},
             {"say": "So she puts the new cards of each pass in a tray. In the code, the tray is the delta.",
              "mark": ["tray"], "line": [0], "set": {"tray": {"letters": 3}}, "notes": [["right", "the tray: the delta", "sand"]]},
             {"say": "Each pass joins only the cards of the tray with the owns cards.",
              "mark": ["tray"], "line": [2, 3, 4, 5], "set": {"tray": {"letters": 3}}, "move": [[I_A, "msg", 0]]},
             {"say": "On the four facts, the passes wrote four, three, one, then zero new cards. Ivy stopped at eight facts.",
              "mark": ["tray"], "line": [1, 6], "set": {"tray": {"letters": 0}}, "notes": [["right", "4, 3, 1, 0 new", "mint"]]},
             {"say": "This method is semi-naive evaluation. On the chain of two hundred companies, it makes nineteen thousand nine hundred derivations, one for each fact.",
              "mark": ["ivy"], "notes": [["top", "19,900: one per fact", "mint"]]},
         ]},
        {"part": 1, "title": "A recursive CTE reads only the last round",
         "chips": ["`WITH RECURSIVE` in PostgreSQL", "19,900 facts in 47 to 59 ms", "CodeQL is based on Datalog"],
         "show": BASE, "set": START,
         "code": {"title": "the same rules, in SQL", "lines": cut("text",
             "WITH RECURSIVE controls(holder, company)",
             "  SELECT holder, company FROM owns",
             "UNION",
             "  SELECT c.holder, o.company",
             "  FROM controls c",
             "  JOIN owns o ON o.holder = c.company",
             ")")},
         "beats": [
             {"say": "PostgreSQL does the same. The first select is the first rule, and the second select is the recursive rule.",
              "voice": "Postgres does the same. The first select is the first rule, and the second select is the recursive rule.",
              "mark": ["rule"], "line": [0, 1, 3, 4, 5]},
             {"say": "The shared Y of Datalog is the join of the SQL.",
              "voice": "The shared Y of Datalog is the join of the S Q L.",
              "mark": ["rule"], "line": [5]},
             {"say": "Its recursive part reads only the rows of the round before. That is the tray of Ivy.",
              "mark": ["tray"], "line": [4], "set": {"tray": {"letters": 2}}},
             {"say": "On the test Mac, it found the same nineteen thousand nine hundred facts in forty-seven to fifty-nine milliseconds.",
              "mark": ["ivy"], "set": {"tray": {"letters": 0}}, "notes": [["top", "19,900 facts, 47-59 ms", "plain"]]},
             {"say": "CodeQL, which finds security bugs in code, uses a language based on Datalog. Then Leo calls from his phone app.",
              "mark": ["leo"]},
         ]},
        # ================= part 3: a query for an API
        {"part": 2, "title": "Leo names the fields, and gets that shape",
         "chips": ["GraphQL: a language for an API", "One query, one JSON answer", "Not a database"],
         "show": BASE, "set": START,
         "code": {"title": "the query of the phone app", "lines": cut("text",
             "query {",
             "  payments(merchant: \"M-0042\", last: 3) {",
             "    id",
             "    amountMinor",
             "    account { iban customer { name } }",
             "  }",
             "}")},
         "beats": [
             {"say": "Leo wants the last three payments of the shop, each with its account and the name of its customer.",
              "mark": ["leo"], "line": [1, 2, 3, 4], "move": [[I_L, "req", 0, "back"]]},
             {"say": "He sends one query that names each field of his screen. In the code, the query is GraphQL.",
              "voice": "He sends one query that names each field of his screen. In the code, the query is Graph Q L.",
              "mark": ["leo"], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "GraphQL is a query language for an API, not a database. An API is the set of requests that a program accepts.",
              "voice": "Graph Q L is a query language for an A P I, not a database. An A P I is the set of requests that a program accepts.",
              "mark": ["ivy"], "notes": [["top", "an API, not a database", "plain"]]},
             {"say": "The answer has the shape of the query. When two payments share an account, the account comes two times.",
              "mark": ["leo"], "move": [[I_L, "back", 0]], "notes": [["right", "the shape of the query", "mint"]]},
         ]},
        {"part": 2, "title": "The schema lists what an app can ask",
         "chips": ["`type Payment`, `type Account`", "`!` means never null", "No walk to any depth"],
         "show": BASE, "set": START,
         "code": {"title": "the schema, and one field for a walk", "lines": cut("text",
             "type Payment  { id: ID!  amountMinor: Int!",
             "  account: Account }",
             "type Account  { iban: String!",
             "  customer: Customer }",
             "type Merchant {",
             "  controllers: [Company!]!")},
         "beats": [
             {"say": "Ivy publishes a schema, a typed list of what an app can ask. The exclamation mark means never null.",
              "mark": ["ivy"], "line": [0, 1, 2, 3]},
             {"say": "An app can ask only for the fields of the schema, and follow only its links.",
              "mark": ["leo"], "line": [1, 3]},
             {"say": "So there is no walk of the owners to any depth, unless a person writes a field for it.",
              "mark": ["rule"], "notes": [["top", "no walk to any depth", "danger"]]},
             {"say": "Such a field is `controllers`. Its code runs the recursive SQL query one time on the server.",
              "voice": "Such a field is controllers. Its code runs the recursive S Q L query one time on the server.",
              "mark": ["ivy"], "line": [4, 5], "notes": [["top", "one field, one walk", "mint"]]},
             {"say": "The specification changes slowly. The edition of September twenty twenty-five was the first since October twenty twenty-one.",
              "mark": ["ivy"]},
         ]},
        {"part": 2, "title": "One resolver for each field of each object",
         "chips": ["`NaiveResolvers`", "1 + 50 + 49 calls", "The test expects 100"],
         "show": BASE, "set": START,
         "code": {"title": "Resolvers.kt, and its test", "lines": cut("res test",
             "backend.paymentsOfMerchant(merchantId, last)",
             "  .map { p ->",
             "  val account = backend.account(p.accountId)",
             "    ...backend.customer(a.customerId)",
             "assertThat(b.calls).isEqualTo(100)")},
         "beats": [
             {"say": "Behind the schema can be any store: PostgreSQL, DynamoDB, Neo4j, or three other services.",
              "voice": "Behind the schema can be any store: Postgres, Dynamo D B, Neo four J, or three other services.",
              "mark": ["dr"], "notes": [["left", "three services: drawers", "sand"]]},
             {"say": "For each field of each object, the server calls a resolver, a function that you write.",
              "mark": ["ivy"], "line": [0, 1, 2, 3]},
             {"say": "So Ivy walks to a drawer for each payment, and again for each account.",
              "mark": ["dr"], "line": [2, 3], "set": {"dr": {"open": 1}},
              "move": [[I_D, "msg", 0], [I_D, "msg", 500], [I_D, "msg", 1000]]},
             {"say": "One query for fifty payments made one hundred backend calls: one for the list, fifty for accounts, forty-nine for customers.",
              "mark": ["dr"], "line": [4], "set": {"dr": {"open": 1}}, "notes": [["top", "100 calls for 50", "danger"]]},
             {"say": "One account did not exist, so it had no customer to fetch. What does a page of two hundred cost?",
              "mark": ["leo"]},
         ]},
        # ================= part 4: N + 1, and one trip per level
        {"part": 3, "title": "Field by field, the calls grow with the page",
         "chips": ["`Query.payments`: 1 call", "`Payment.account`: N calls", "`Account.customer`: N calls"],
         "flat": {"svg": SEQ_NAIVE},
         "beats": [
             {"say": "Here is the order of the calls. Ivy asks the payments service for the list, one time.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then the account resolver runs for the first payment, and the customer resolver for its account.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Then the same two calls for the second payment, and so on, for each payment of the list.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "That is one plus N plus N calls. It is the N plus one problem of the database driver, one layer up.",
              "n": 7, "hi": ["m2", "m3", "m4", "m5"]},
         ]},
        {"part": 3, "title": "A page of 200 payments makes 401 calls",
         "chips": ["`ResolverCallsDemo`", "Each call sleeps 2 ms", "21, 101, 401 calls"],
         "show": BASE, "set": START,
         "code": {"title": "ResolverCallsDemo, one of three runs", "lines": cut("calls box4",
             "Thread.sleep(2)",
             "payments  backend calls  time",
             "      10             21  54 ms",
             "      50            101  244 ms",
             "     200            401  1003 ms")},
         "beats": [
             {"say": "The demo makes each backend call sleep two milliseconds, the time of a round trip to another service.",
              "mark": ["dr"], "line": [0], "move": [[I_D, "msg", 0], [I_D, "msg", 400], [I_D, "msg", 800], [I_D, "msg", 1200]]},
             {"say": "Ten payments made twenty-one calls, in fifty-four to fifty-five milliseconds.",
              "mark": ["dr"], "line": [1, 2]},
             {"say": "Fifty payments made one hundred one calls, in two hundred forty-four to two hundred fifty-one milliseconds.",
              "mark": ["dr"], "line": [3]},
             {"say": "Two hundred payments made four hundred one calls, in about one second.",
              "mark": ["dr"], "line": [4], "set": {"dr": {"open": 1, "bad": 1}}, "notes": [["top", "401 calls: about 1 s", "danger"]]},
             {"say": "The app chooses the query. So a new screen can add one nested field and multiply the calls, with no change on the server.",
              "mark": ["leo"], "notes": [["right", "the app chooses", "danger"]]},
         ]},
        {"part": 3, "title": "A loader makes one trip for each level",
         "chips": ["Collect the keys of one level", "`accounts(13 ids)`, `customers(6 ids)`", "3 calls for any page"],
         "flat": {"svg": SEQ_BATCH},
         "code": {"title": "Resolvers.kt", "lines": cut("res",
             "...paymentsOfMerchant(merchantId, last)",
             "val accountIds =",
             "  payments.mapTo(LinkedHashSet())",
             "    { it.accountId }",
             "if (accountIds.isEmpty()) emptyMap()",
             "  else backend.accounts(accountIds)",
             "...backend.customers(customerIds)")},
         "beats": [
             {"say": "A careful clerk reads the list first. Ivy gets the fifty payments in one call.",
              "n": 2, "hi": ["m0", "m1"], "line": [0]},
             {"say": "Then she writes down the different account numbers, with no number twice.",
              "n": 3, "hi": ["m2"], "line": [1, 2, 3]},
             {"say": "She walks to the accounts drawer one time, with thirteen ids. In the code, that is a batch loader.",
              "n": 5, "hi": ["m3", "m4"], "line": [4, 5]},
             {"say": "Then one trip for the customers, with six ids. Three calls in all, for any size of page.",
              "n": 7, "hi": ["m5", "m6"], "line": [6]},
             {"say": "In SQL, the trip is one query with a list of ids. In DynamoDB, it is one batch get.",
              "voice": "In S Q L, the trip is one query with a list of ids. In Dynamo D B, it is one batch get.",
              "n": 7, "hi": ["m3", "m5"]},
         ]},
        {"part": 3, "title": "A test that counts the calls keeps them low",
         "chips": ["`ResolversTest`", "3 calls for 5 and for 50", "`@BatchMapping` in Spring"],
         "show": BASE, "set": START,
         "code": {"title": "ResolversTest.kt", "lines": cut("test",
             "for (last in listOf(5, 50)) {",
             "  assertThat(b.calls)",
             "    .describedAs(\"calls for last = $last\")",
             "    .isEqualTo(3)",
             "assertThat(b.log).containsExactly(",
             "  \"paymentsOfMerchant(M-0042, 50)\",",
             "  \"accounts(13 ids)\", \"customers(6 ids)\")")},
         "beats": [
             {"say": "The tests of the lab expect three calls for five payments and for fifty payments, one for each level.",
              "mark": ["dr"], "line": [0, 1, 2, 3], "move": [[I_D, "heavy", 0]], "notes": [["top", "3 calls, one per level", "mint"]]},
             {"say": "Another test reads the log of the calls. Each level asks for each id only one time.",
              "mark": ["dr"], "line": [4, 5, 6]},
             {"say": "The DataLoader library collects the loads of one step of the work, and keeps a cache for one request.",
              "mark": ["ivy"]},
             {"say": "In Spring for GraphQL, a method with `@BatchMapping` gets the parents of a level and loads their children in one call.",
              "voice": "The Java framework Spring has a batch annotation. Its method gets the parents of a level, and loads their children in one call.",
              "mark": ["dr"], "move": [[I_D, "heavy", 0]]},
             {"say": "Keep a test that counts the calls of each query. Then a new field cannot bring back the problem quietly.",
              "voice": "Keep a test that counts the calls of each query. Then a new field cannot quietly add the calls again.",
              "mark": ["leo"], "notes": [["right", "count the calls", "mint"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["PostgreSQL in Docker, two demos", "15 of 17 tests fail at first", "No Docker for the lab"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box4",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew -q :nosql:demo",
             "  -Pmain=sfz.model.l09.demo.NaiveRoundsDemoKt",
             "  -Pmain=sfz.model.l09.demo.ResolverCallsDemoKt",
             "docker compose -f env/postgres.yml down -v",
             "./gradlew :nosql:test --tests 'sfz.model.l09.*'",
             "2 of 17 tests passed and 15 failed",
             "...sfz/model/l09/TripleStore.kt",
             "...sfz/model/l09/Reachability.kt",
             "...sfz/model/l09/Resolvers.kt",
             "All 17 tests in TripleStoreTest, ReachabilityTest")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and paste the triple box into psql.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and paste the triple box into P S Q L.",
              "line": [0, 1, 2]},
             {"say": "Then run the two demos with Gradle: the naive rounds, and the resolver calls. Stop PostgreSQL after them.",
              "voice": "Then run the two demos with Gradle: the naive rounds, and the resolver calls. Stop Postgres after them.",
              "line": [3, 4, 5, 6]},
             {"say": "The lab needs no Docker. On the test Mac, two of seventeen tests passed at first, and fifteen failed.",
              "line": [7, 8]},
             {"say": "Write `match`, then `semiNaive`, then the batched resolvers, one file each.",
              "voice": "Write match, then semi naive, then the batched resolvers, one file each.",
              "line": [9, 10, 11]},
             {"say": "Run the tests again, until all seventeen tests pass.",
              "line": [12]},
         ]},
        {"part": 3, "title": "Back in the card room: 200 payments, 3 calls",
         "chips": ["Triples: shared blanks join", "Datalog: join only the delta", "GraphQL: batch each level"],
         "show": BASE, "set": START,
         "code": {"title": "In your code, look for", "lines": cut("test text",
             "a test that counts the calls of each query",
             "assertThat(b.calls)",
             "  .describedAs(\"calls for last = $last\")",
             "  .isEqualTo(3)")},
         "beats": [
             {"say": "Back in the card room, Leo asks for a page of two hundred payments.",
              "mark": ["leo"], "move": [[I_L, "req", 0, "back"]]},
             {"say": "Ivy reads the list, notes each account number, and walks to each drawer one time. The page costs three calls.",
              "mark": ["dr"], "move": [[I_D, "heavy", 0], [I_L, "back", 1200]], "notes": [["top", "200 payments: 3 calls", "mint"]]},
             {"say": "Here the picture of the clerk breaks. A clerk notices a card that she saw before. An engine skips work only when its code does.",
              "voice": "Here the picture of the clerk breaks. A clerk notices a card that she saw before, and an engine skips work only when its code does.",
              "mark": ["ivy"], "notes": [["top", "code must skip the work", "danger"]]},
             {"say": "In your code, look for a test that counts the backend calls of each GraphQL query.",
              "voice": "In your code, look for a test that counts the backend calls of each Graph Q L query.",
              "mark": ["dr"], "line": [0, 1, 2, 3], "notes": [["top", "a test that counts calls", "sand"]]},
             {"say": "And give each list field a batch loader, so each level costs one trip.",
              "mark": ["ivy"]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "setting", "spring"}  # Spring: the name of a framework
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
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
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
    out = ROOT / "content/story/model-09.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
