#!/usr/bin/env python3
"""The story video of model-02, "Model the access patterns first": writes content/story/model-02.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/model02_stage.py): the same supermarket, the same
people and the same objects, and it plays alone.

The plan:
- The place: your supermarket. Each account has its own aisle, with its payments in time order along the shelf. A stand by the delivery door can hold the same payments in a second order.
- The people: Anna plans the shelves and keeps the list of questions. Ben answers at the till. A shop owner comes to the till with a question.
- The stake: the shop owner asks for the payments of shop M-0042. The shop is not in the address, so Ben walks each aisle: 200,000 entries touched for 201 answers. On 40 machines, the same question asks all 40.
- Steps 1 to 4 (part 1): one machine can always answer and 40 cannot; the key in three tries (payment id, account id, then the time); the three outcomes; the measured counts of AccessPathDemo.
- Steps 5 to 8 (part 2): Anna's list of access patterns; the verdicts against the account key; the stand by the door as a second copy (a global secondary index, a second table, an index); the two rules (no gaps, a filter costs what it reads) and the price.
- Steps 9 to 12 (part 3): Cassandra: the primary key and its clustering columns; the query by shop fails with ALLOW FILTERING; a table for each question, keyed by shop and day; a sequence diagram of the double write and the read; the no-gaps error of the server.
- Steps 13 to 15 (part 4): MongoDB: embed a short summary ($push with $slice), reference the rest; the ESR index (1,000 documents, then 5 keys); without status, 200 keys and a sort.
- Steps 16 and 17: how to do it (the access-pattern checker of the lab); the return.
- The first fix that fails: a filter at the till. It costs what the read touched, and Cassandra refuses the walk outright.
- The turn: a stand by the door with the same payments in shop order, so that each question is a key lookup or a range read.
- The real thing: AccessPathDemo, the patterns of PaymentsKeyDesign.kt, the rules of AccessPatternChecker.classify, the CQL tables and errors of Cassandra 5.0.9, and the explain plans of MongoDB 9.0.9, in code panels.
- The cost or the limit: each copy is one more write for each payment; a new question later means a new copy or a rewrite; a day in the key makes a week seven partition reads.
- The return: at the till, the shop owner gets the answer from the stand. In your code, look for ALLOW FILTERING, a Scan or a COLLSCAN: each one is a question with no stand of its own.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model02_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-model-01/m02")
RUN2 = Path("/private/tmp/claude-501/s/381706443992/scratchpad/sv-model01")
LESSON = json.loads((ROOT / "content/lessons/model-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "apd": (LAB / "demo/kotlin/sfz/model/l02/demo/AccessPathDemo.kt").read_text(),
    "check": (LAB / "solution/kotlin/sfz/model/l02/AccessPatternChecker.kt").read_text(),
    "design": (LAB / "solution/kotlin/sfz/model/l02/PaymentsKeyDesign.kt").read_text(),
    "cql": (ROOT / "labs/env/cassandra/nosql-02-payments.cql").read_text(),
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])).replace("`", "") + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for d in (RUN, RUN2):
    if d.exists():
        for f in d.glob("*.txt"):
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


D_A, D_S, A_B, S_B = "da", "ds", "ab", "sb"
BASE = ["list", "door", "aisle", "stand", "ben", "anna", "watch"]
NO_STAND = {D_S: "hide", S_B: "hide"}
STAND = {D_S: "solid", S_B: "solid"}
EMPTY = {"stand": {"items": 0}}
FULL = {"stand": {"items": 4}}

things = json.loads(json.dumps(STAGE["things"]))
# the video frame is wider than the scene of the page: the four places stand one cell further out, so that the names
# of the door, the list and Ben stay clear of each other
for k, at in {"list": [-2, 2], "door": [-7, 7], "aisle": [-7, -7], "stand": [7, 7], "ben": [7, -7],
              "anna": [-12, -12], "watch": [12, 12]}.items():
    things[k]["at"] = at
# deeper steps: the shop owner who brings the question that the key does not answer
things["owner"] = {"kind": "Person", "at": [12, -2], "phone": None, "name": "Shop owner",
                   "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "mid",
                            "hair": "#2b2b2b"}}

SEQ_TWO = seq(["Payment code", "By account", "By shop, day", "Ben"], [
    {"from": "Payment code", "to": "By account", "label": "INSERT pay-81720"},
    {"from": "Payment code", "to": "By shop, day", "label": "INSERT pay-81720"},
    {"from": "Ben", "to": "By shop, day", "label": "SELECT ... FAILED"},
    {"from": "By shop, day", "to": "Ben", "label": "2 rows", "kind": "reply"},
], label="Denormalization: the code writes each payment to two tables, and each question reads one")

STORY = {
    "slug": "model-02", "lesson": "model-02", "section": 0,
    "title": "One aisle per account, one stand per question: model the access patterns first",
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
        # ================= part 1: a store spread over machines finds data only by its key
        {"part": 0, "title": "One machine can always answer, and forty cannot",
         "chips": ["`WHERE merchant_id = 4`", "50 million payments, 40 partitions", "Each partition reads all it holds"],
         "show": BASE, "set": EMPTY, "links": NO_STAND,
         "beats": [
             {"say": "This is your supermarket. Each account has its own aisle, with its payments in time order along the shelf.",
              "mark": ["aisle"], "notes": [["top", "one aisle per account", "sand"]]},
             {"say": "Anna plans the shelves. Ben answers questions at the till.",
              "mark": ["ben"]},
             {"say": "On one machine, PostgreSQL can always answer. A query by shop reads the full table from its own disk.",
              "voice": "On one machine, Postgres can always answer. A query by shop reads the full table from its own disk.",
              "mark": ["list"]},
             {"say": "Now spread 50 million payments over 40 partitions on 40 machines. The same query must ask all 40, and each reads all that it holds.",
              "voice": "Now spread fifty million payments over forty partitions on forty machines. The same query must ask all forty, and each reads all that it holds.",
              "mark": ["aisle"], "notes": [["top", "50 million over 40 machines", "danger"]]},
             {"say": "DynamoDB and Cassandra refuse that work, unless you insist. So you design the key around the questions.",
              "voice": "Dynamo D B and Cassandra refuse that work, unless you insist. So you design the key around the questions.",
              "mark": ["list"]},
         ]},
        {"part": 0, "title": "An address in two parts: aisle, then shelf",
         "chips": ["Partition key, then sort key", "`account#time#payment`", "A partition key answers only `=`"],
         "show": BASE, "set": EMPTY, "links": NO_STAND,
         "code": {"title": "AccessPathDemo.kt", "lines": cut("apd",
             "private fun keyOf(i: Int): String {",
             "  val account = \"A-%05d\".format(i % 10_000)",
             "  val createdAt = ...",
             "  return \"$account#$createdAt#pay-$i\"",
             "}")},
         "beats": [
             {"say": "Ben needs the 20 newest payments of account `A-1001`. Anna tries three keys.",
              "voice": "Ben needs the twenty newest payments of account A one zero zero one. Anna tries three keys.",
              "mark": ["ben"]},
             {"say": "First, the payment id. One payment is one item, but the payments of `A-1001` sit on all 40 partitions.",
              "voice": "First, the payment id. One payment is one item, but the payments of A one zero zero one sit on all forty partitions.",
              "mark": ["aisle"]},
             {"say": "Second, the account id: now its payments share one aisle. In the code, that part is the partition key.",
              "mark": ["aisle"], "line": [1], "notes": [["left", "the aisle: partition key", "sand"]]},
             {"say": "The store hashes the partition key, so it answers only one question about it: equals this value.",
              "mark": ["aisle"], "line": [1]},
             {"say": "Third, the creation time, as the sort key: the place along the shelf. The 20 newest are the last 20 items of one aisle.",
              "voice": "Third, the creation time, as the sort key: the place along the shelf. The twenty newest are the last twenty items of one aisle.",
              "mark": ["aisle"], "line": [2, 3], "notes": [["left", "the aisle: partition key", "sand"], ["right", "the shelf: sort key", "sand"]]},
         ]},
        {"part": 0, "title": "Each question is a lookup, range or scan",
         "chips": ["`payments[oneKey]`, `subMap`, a full loop", "Three outcomes", "A scan reads and throws away"],
         "show": BASE, "set": EMPTY, "links": NO_STAND,
         "code": {"title": "AccessPathDemo.kt", "lines": cut("apd",
             "(if (payments[oneKey] != null) 1 else 0)",
             "payments.subMap(\"A-00042#\", true,",
             "  \"A-00042$\", false).descendingMap()",
             "for ((_, merchant) in payments) {",
             "  touched++",
             "  if (merchant == \"M-0042\") found++")},
         "beats": [
             {"say": "Now each question has one of three outcomes. A key lookup gives the full address, and it gets one item.",
              "mark": ["ben"], "line": [0], "move": [[A_B, "back", 0]]},
             {"say": "A range read gives the aisle, and a range on the shelf. It gets one run of items.",
              "mark": ["aisle"], "line": [1, 2], "move": [[A_B, "back", 0], [A_B, "back", 400]]},
             {"say": "A scan is each other question. The store reads items, and it throws some away.",
              "mark": ["aisle"], "line": [3, 4, 5], "notes": [["right", "a scan: read, throw away", "danger"]]},
             {"say": "The demo `AccessPathDemo` keeps 200,000 payments in one sorted map. The shop is only in the value, not in the key.",
              "voice": "The demo keeps two hundred thousand payments in one sorted map. The shop is only in the value, not in the key.",
              "mark": ["aisle"], "line": [5]},
             {"say": "Make a guess: how many entries does the question about shop `M-0042` touch?",
              "voice": "Make a guess: how many entries does the question about shop M zero zero four two touch?",
              "mark": ["owner"], "add": ["owner"]},
         ]},
        {"part": 0, "title": "The shop question touches all 200,000 entries",
         "chips": ["`AccessPathDemo`, three runs", "1, 20, then 200,000 touched", "Counts do not change; times do"],
         "show": BASE + ["owner"], "set": EMPTY, "links": NO_STAND,
         "code": {"title": "Output of AccessPathDemo", "lines": cut("box0 run_apd",
             "key lookup (full key)",
             "  found    1, touched       1 entries",
             "A-00042's newest 20 (range read)",
             "  found   20, touched      20 entries",
             "merchant M-0042's payments (scan)",
             "  found  201, touched 200,000 entries",
             "  about 4,410,541 ns")},
         "beats": [
             {"say": "On the test Mac, in three runs, the lookup took 625 to 791 nanoseconds.",
              "voice": "On the test Mac, in three runs, the lookup took six hundred twenty-five to seven hundred ninety-one nanoseconds.",
              "mark": ["ben"], "line": [0, 1], "set": {"watch": {"value": 0.05}}},
             {"say": "The newest 20 of one account touched 20 entries, in about 14 microseconds.",
              "voice": "The newest twenty of one account touched twenty entries, in about fourteen microseconds.",
              "mark": ["aisle"], "line": [2, 3], "move": [[A_B, "back", 0]],
              "notes": [["left", "range read: 20 touched", "mint"]]},
             {"say": "The shop question took 3.9 to 4.4 ms. Ben walked each aisle, and touched 200,000 entries for 201 answers.",
              "voice": "The shop question took three point nine to four point four milliseconds. Ben walked each aisle, and touched two hundred thousand entries for two hundred one answers.",
              "mark": ["aisle"], "line": [4, 5, 6], "set": {"watch": {"value": 0.9}},
              "move": [[A_B, "slow", 0], [A_B, "slow", 700], [A_B, "slow", 1400]],
              "notes": [["right", "scan: 200,000 touched", "danger"]]},
             {"say": "The times change with the load of the computer. The counts do not.",
              "mark": ["watch"]},
         ]},
        # ================= part 2: write the questions down before you choose the keys
        {"part": 1, "title": "Anna writes each question as the query first",
         "chips": ["An access pattern: one query", "AP1 to AP6, each with a rate", "A key chosen first misses some"],
         "show": BASE + ["owner"], "set": EMPTY, "links": NO_STAND,
         "code": {"title": "PaymentsKeyDesign.kt", "lines": cut("design",
             "\"AP1 account's payments, newest first\"",
             "  equals = setOf(\"accountId\"),",
             "  orderBy = \"createdAt\")",
             "\"AP2 payment by id\"",
             "\"AP3 merchant's payments by status and time\"",
             "  equals = setOf(\"merchantId\", \"status\"),",
             "  range = \"createdAt\")",
             "\"AP4 payment by idempotency key\"")},
         "beats": [
             {"say": "So Anna stops, and she writes each question of the app as the query that the code sends.",
              "mark": ["list"], "notes": [["top", "the questions, as queries", "plain"]]},
             {"say": "Each line of her list is an access pattern. The Cassandra docs say that data modeling is query-driven.",
              "voice": "Each line of her list is an access pattern. The Cassandra docs say that data modeling is query driven.",
              "mark": ["list"], "line": [0, 1, 2]},
             {"say": "The payments app has six. Payments of an account, a payment by id, payments of a shop by status and time, and an idempotency key.",
              "mark": ["list"], "line": [3, 4, 7]},
             {"say": "Two more are a transfer and the refunds of a payment. Each line writes equals for each known value, and a range or an order for the rest.",
              "mark": ["list"], "line": [5, 6]},
             {"say": "The rate shows where a scan is acceptable, such as a nightly export, and where it is not.",
              "mark": ["list"]},
         ]},
        {"part": 1, "title": "Against the account key, two questions are scans",
         "chips": ["`(accountId; createdAt)`", "AP1 range; AP2, AP3 scans", "The id and the shop: not in it"],
         "show": BASE + ["owner"], "set": EMPTY, "links": NO_STAND,
         "beats": [
             {"say": "Anna holds each pattern to one rule: a key lookup or a range read.",
              "mark": ["list"]},
             {"say": "Against the account key, AP1 is a range read: one aisle, newest first.",
              "voice": "Against the account key, A P one is a range read: one aisle, newest first.",
              "mark": ["aisle"], "move": [[A_B, "back", 0]], "notes": [["left", "AP1: a range read", "mint"]]},
             {"say": "AP2 and AP3 are scans. The payment id and the shop are not in the address.",
              "voice": "A P two and A P three are scans. The payment id and the shop are not in the address.",
              "mark": ["owner"], "notes": [["left", "AP1: a range read", "mint"], ["right", "AP2, AP3: scans", "danger"]]},
             {"say": "Ben tries a first fix: a filter at the till. But a filter costs what the read touched, so the walk stays.",
              "mark": ["ben"], "move": [[A_B, "slow", 0], [A_B, "slow", 700]],
              "notes": [["right", "a filter: the walk stays", "danger"]]},
         ]},
        {"part": 1, "title": "A stand by the door holds a second copy",
         "chips": ["A global secondary index", "A second table, or an index", "One more write per copy"],
         "show": BASE + ["owner"], "set": EMPTY, "links": NO_STAND,
         "beats": [
             {"say": "So Anna adds a stand by the delivery door, with the same payments in shop order.",
              "mark": ["stand"], "set": FULL, "links": STAND, "notes": [["right", "the stand: a second copy", "sand"]]},
             {"say": "In the code, the stand is a second copy of the data, under its own address.",
              "mark": ["stand"], "set": FULL, "links": STAND},
             {"say": "DynamoDB calls the copy a global secondary index, and it updates the copy for you.",
              "voice": "Dynamo D B calls the copy a global secondary index, and it updates the copy for you.",
              "mark": ["stand"], "set": FULL, "links": STAND},
             {"say": "In Cassandra, the copy is a second table that your code writes. In MongoDB, it is an index.",
              "mark": ["stand"], "set": FULL, "links": STAND},
             {"say": "Now each delivery fills two places. Each copy is one more write for each payment.",
              "mark": ["door"], "set": FULL, "links": STAND, "move": [[D_A, "write", 0], [D_S, "write", 300]],
              "notes": [["top", "one delivery, two places", "danger"]]},
         ]},
        {"part": 1, "title": "The sort key is used left to right",
         "chips": ["`(status, createdAt)`", "The rules of `classify`", "A new question: a new copy"],
         "show": BASE + ["owner"], "set": FULL, "links": STAND,
         "code": {"title": "AccessPatternChecker.kt, the lab", "lines": cut("check",
             "if (!pattern.equals.containsAll(",
             "  index.partitionKey)) return ReadKind.SCAN",
             "while (fixed < index.sortKey.size &&",
             "  index.sortKey[fixed] in pattern.equals)",
             "  fixed++",
             "val next = index.sortKey.getOrNull(fixed)",
             "if (pattern.range != null &&",
             "pattern.range != next) return ReadKind.SCAN")},
         "beats": [
             {"say": "Two rules decide if a sort key serves a pattern. The first rule: no gaps.",
              "mark": ["stand"], "line": [0, 1]},
             {"say": "The stand sorts by status, then by time. So FAILED since nine o'clock is one run.",
              "voice": "The stand sorts by status, then by time. So failed since nine o'clock is one run.",
              "mark": ["stand"], "line": [2, 3, 4], "move": [[S_B, "back", 0]],
              "notes": [["right", "FAILED since 09:00: one run", "mint"]]},
             {"say": "But any status since nine o'clock is not one run. The sort key is used from left to right.",
              "mark": ["stand"], "line": [5, 6, 7], "notes": [["right", "any status: no run", "danger"]]},
             {"say": "The second rule: a filter costs what it reads. The DynamoDB docs say that a filter runs after the query, with the same read capacity.",
              "voice": "The second rule: a filter costs what it reads. The Dynamo D B docs say that a filter runs after the query, with the same read capacity.",
              "mark": ["ben"]},
             {"say": "The price comes later: a new question means a new copy, or a rewrite of old items. And what if the store refuses the walk?",
              "mark": ["list"], "notes": [["top", "new question: new copy", "danger"]]},
         ]},
        # ================= part 3: Cassandra, one table for each question
        {"part": 2, "title": "In Cassandra, the primary key is the address",
         "chips": ["`PRIMARY KEY ((account_id), ...)`", "Clustering columns, newest first", "3 rows, no `ORDER BY`"],
         "show": BASE + ["owner"], "set": EMPTY, "links": NO_STAND,
         "code": {"title": "nosql-02-payments.cql and cqlsh", "lines": cut("cql box2 run_cql-out",
             "CREATE TABLE IF NOT EXISTS",
             "  payments_by_account (",
             "  PRIMARY KEY ((account_id), created_at,",
             "    payment_id)",
             ") WITH CLUSTERING ORDER BY (created_at DESC,",
             " 10:30:12.000000+0000 |  pay-81730",
             " 09:40:27.000000+0000 |  pay-81720",
             " 08:15:03.000000+0000 |  pay-81701")},
         "beats": [
             {"say": "Now the store is Cassandra 5.0. In its query language, CQL, the primary key is the address, in two parts.",
              "voice": "Now the store is Cassandra five point zero. In its query language, C Q L, the primary key is the address, in two parts.",
              "mark": ["aisle"], "line": [0, 1, 2, 3]},
             {"say": "The inner brackets hold the partition key, `account_id`. Cassandra hashes it onto its ring of nodes, as Dynamo does.",
              "voice": "The inner brackets hold the partition key, account id. Cassandra hashes it onto its ring of nodes, as Dynamo does.",
              "mark": ["aisle"], "line": [2], "notes": [["left", "partition key: account_id", "plain"]]},
             {"say": "The columns after it are clustering columns, the parts of the sort key. The table keeps them newest first.",
              "mark": ["aisle"], "line": [2, 3, 4]},
             {"say": "So AP1 returned 3 rows, newest first, with no order clause. The payment id keeps apart two payments of one millisecond.",
              "voice": "So A P one returned three rows, newest first, with no order clause. The payment id keeps apart two payments of one millisecond.",
              "mark": ["ben"], "line": [5, 6, 7], "move": [[A_B, "back", 0]], "notes": [["left", "AP1: 3 rows, newest first", "mint"]]},
         ]},
        {"part": 2, "title": "Cassandra refuses the walk, and names the way out",
         "chips": ["A query by `merchant_id`", "The error: `ALLOW FILTERING`", "The error is a design review"],
         "show": BASE + ["owner"], "set": EMPTY, "links": NO_STAND,
         "code": {"title": "cqlsh, keyspace payments", "lines": cut("box2 run_cql-out",
             "SELECT payment_id FROM payments_by_account",
             "  WHERE merchant_id = 'M-0042';",
             "InvalidRequest: Error from server:",
             "  code=2200 [Invalid query]",
             "  message=\"Cannot execute this query as it",
             "  might involve data filtering ...",
             "  ... use ALLOW FILTERING\"")},
         "beats": [
             {"say": "The shop owner asks again. Ben sends a query by shop to the account table.",
              "mark": ["owner"], "line": [0, 1]},
             {"say": "Cassandra refuses the walk, because the query can involve data filtering.",
              "mark": ["ben"], "line": [2, 3, 4, 5], "move": [[A_B, "kill", 0]],
              "notes": [["right", "the query fails", "danger"]]},
             {"say": "The message ends with the way out: allow filtering. That makes the query run, and it reads and filters each partition.",
              "mark": ["aisle"], "line": [6], "move": [[A_B, "slow", 0], [A_B, "slow", 700]]},
             {"say": "Treat the error as a design review: the design has no table for this question.",
              "mark": ["list"], "notes": [["top", "the error: a missing table", "mint"]]},
         ]},
        {"part": 2, "title": "The stand becomes a table, by shop and day",
         "chips": ["`((merchant_id, day), status, ...)`", "Under 100,000 values, 100 MB", "A week: seven partition reads"],
         "show": BASE + ["owner"], "set": FULL, "links": STAND,
         "code": {"title": "nosql-02-payments.cql", "lines": cut("cql",
             "CREATE TABLE IF NOT EXISTS",
             "  payments_by_merchant_day (",
             "  merchant_id  text,",
             "  day          date,",
             "  status       text,",
             "  PRIMARY KEY ((merchant_id, day), status,",
             "    created_at, payment_id)")},
         "beats": [
             {"say": "So the stand becomes its own table, `payments_by_merchant_day`. Its partition key has two parts: the shop and the day.",
              "voice": "So the stand becomes its own table, payments by merchant day. Its partition key has two parts: the shop and the day.",
              "mark": ["stand"], "line": [0, 1, 5, 6], "notes": [["right", "payments_by_merchant_day", "plain"]]},
             {"say": "Without the day, a busy shop grows one partition with no end.",
              "mark": ["stand"], "line": [3]},
             {"say": "The Cassandra docs give a guideline: fewer than 100,000 values and less than 100 MB in one partition.",
              "voice": "The Cassandra docs give a guideline: under one hundred thousand values and under one hundred megabytes in one partition.",
              "mark": ["stand"], "notes": [["top", "under 100,000 values", "plain"]]},
             {"say": "The day has a price too. A week of history is seven partition reads.",
              "mark": ["stand"], "notes": [["top", "a week: seven reads", "danger"]]},
         ]},
        {"part": 2, "title": "Two writes for each payment, one read per question",
         "chips": ["Denormalization", "2 FAILED rows after 09:00", "Duplication buys fast reads"],
         "flat": {"svg": SEQ_TWO},
         "beats": [
             {"say": "Here is the order. The payment code writes each payment to the account table.",
              "n": 1, "hi": ["m0"]},
             {"say": "Then it writes the same payment to the shop table. The Cassandra docs call this denormalization.",
              "n": 2, "hi": ["m1"]},
             {"say": "Later, Ben asks the shop table for the FAILED payments of shop `M-0042` after nine o'clock.",
              "voice": "Later, Ben asks the shop table for the failed payments of shop M zero zero four two after nine o'clock.",
              "n": 3, "hi": ["m2"]},
             {"say": "He gets 2 rows from one partition. The docs say that duplication and high write throughput buy fast reads.",
              "voice": "He gets two rows from one partition. The docs say that duplication and high write throughput buy fast reads.",
              "n": 4, "hi": ["m3"]},
         ]},
        {"part": 2, "title": "Skip the status, and the server says no",
         "chips": ["No `status` in the query", "`created_at` cannot be restricted", "The no-gaps rule, on the server"],
         "show": BASE + ["owner"], "set": FULL, "links": STAND,
         "code": {"title": "cqlsh, keyspace payments", "lines": cut("box2 run_cql-out",
             " FAILED | 2026-11-07 09:40:27.000000+0000",
             " FAILED | 2026-11-07 09:55:00.000000+0000",
             "SELECT payment_id",
             "  FROM payments_by_merchant_day",
             "  AND created_at >= '2026-11-07 09:00...",
             "message=\"PRIMARY KEY column \"created_at\"",
             "  cannot be restricted as preceding column",
             "  \"status\" is not restricted\"")},
         "beats": [
             {"say": "Here are the 2 FAILED rows after nine o'clock, from one partition of the shop table.",
              "voice": "Here are the two failed rows after nine o'clock, from one partition of the shop table.",
              "mark": ["stand"], "line": [0, 1], "move": [[S_B, "back", 0]],
              "notes": [["right", "2 FAILED rows", "mint"]]},
             {"say": "Now Ben drops the status, and asks for any payment after nine o'clock.",
              "mark": ["ben"], "line": [2, 3, 4]},
             {"say": "The server refuses. The column `created_at` cannot be restricted, because the column before it, `status`, is not.",
              "voice": "The server refuses. The column created at cannot be restricted, because the column before it, status, is not.",
              "mark": ["stand"], "line": [5, 6, 7], "move": [[S_B, "kill", 0]],
              "notes": [["right", "no gaps: refused", "danger"]]},
             {"say": "That is the no-gaps rule, checked by the server. What if the store can index any field?",
              "mark": ["stand"]},
         ]},
        # ================= part 4: MongoDB, the shape of a document and an ESR index
        {"part": 3, "title": "The account holds its last three payments",
         "chips": ["`$push` with `$slice: -3`", "Embed a summary, reference the rest", "A document stops at 16 MiB"],
         "show": BASE + ["owner"], "set": EMPTY, "links": NO_STAND,
         "code": {"title": "mongosh, database sfz", "lines": cut("box3 run_mongo-out",
             "db.accounts.updateOne({ _id: \"A-1001\" },",
             "  { $push: { recentPayments: { $each: ...",
             "  ... $slice: -3 } } })",
             "recentPayments: [",
             "  { id: 'pay-81100', amountMinor: 3817 },",
             "  { id: 'pay-81150', amountMinor: 725 },",
             "  { id: 'pay-81200', amountMinor: 7134 }")},
         "beats": [
             {"say": "Now the store is MongoDB 9.0. A document is a record of named fields, and a field can hold a list.",
              "voice": "Now the store is MongoDB nine point zero. A document is a record of named fields, and a field can hold a list.",
              "mark": ["aisle"]},
             {"say": "Here the hard question is the shape. The docs say: embed what the app reads together, and reference what grows with no end.",
              "mark": ["aisle"]},
             {"say": "Payments grow for years, and one document stops at 16 MiB. So each payment is its own document, with the id of its account.",
              "voice": "Payments grow for years, and one document stops at sixteen mebibytes. So each payment is its own document, with the id of its account.",
              "mark": ["aisle"], "notes": [["left", "one document: 16 MiB", "danger"]]},
             {"say": "The account holds only a short summary. A push with a slice of minus three adds a payment and keeps the last 3.",
              "voice": "The account holds only a short summary. A push with a slice of minus three adds a payment and keeps the last three.",
              "mark": ["aisle"], "line": [0, 1, 2, 3, 4, 5, 6], "notes": [["left", "embed the last 3", "mint"]]},
         ]},
        {"part": 3, "title": "The ESR index reads 5 keys, not 1,000 documents",
         "chips": ["`{ merchantId: 1, status: 1, createdAt: -1 }`", "`IXSCAN`: 5 keys, 5 documents", "No index: `COLLSCAN`"],
         "show": BASE + ["owner"], "set": EMPTY, "links": NO_STAND,
         "code": {"title": "mongosh, database sfz", "lines": cut("box3 run_mongo-out",
             "{ plan: 'SORT > COLLSCAN', returned: 5,",
             "  keysExamined: 0, docsExamined: 1000 }",
             "db.payments.createIndex({ merchantId: 1,",
             "  status: 1, createdAt: -1 })",
             "{ plan: 'LIMIT > FETCH > IXSCAN',",
             "  returned: 5, keysExamined: 5,",
             "  docsExamined: 5 }")},
         "beats": [
             {"say": "The shop owner wants the 5 newest FAILED payments of `M-0042`, from 1,000 payments.",
              "voice": "The shop owner wants the five newest failed payments of M zero zero four two, from one thousand payments.",
              "mark": ["owner"]},
             {"say": "With no index, the plan is a sort over a collection scan. MongoDB examined all 1,000 documents.",
              "voice": "With no index, the plan is a sort over a collection scan. MongoDB examined all one thousand documents.",
              "mark": ["aisle"], "line": [0, 1], "move": [[A_B, "slow", 0], [A_B, "slow", 700]],
              "notes": [["left", "no index: 1,000 documents", "danger"]]},
             {"say": "A compound index is a sorted list of several fields, like a sort key. The ESR guideline orders it: equality, sort, then range.",
              "voice": "A compound index is a sorted list of several fields, like a sort key. The E S R guideline orders it: equality, sort, then range.",
              "mark": ["stand"], "set": FULL, "links": STAND, "line": [2, 3]},
             {"say": "So Anna orders the stand by shop, then status, then newest first. The plan walks the index: 5 keys and 5 documents.",
              "voice": "So Anna orders the stand by shop, then status, then newest first. The plan walks the index: five keys and five documents.",
              "mark": ["stand"], "set": FULL, "links": STAND, "line": [4, 5, 6], "move": [[S_B, "back", 0]],
              "notes": [["right", "ESR index: 5 keys", "mint"]]},
         ]},
        {"part": 3, "title": "Without status, MongoDB answers and reads more",
         "chips": ["No `status` in the query", "200 keys and a sort in memory", "Cassandra refuses, MongoDB reads"],
         "show": BASE + ["owner"], "set": FULL, "links": STAND,
         "code": {"title": "mongosh, database sfz", "lines": cut("box3 run_mongo-out",
             "cost(db.payments.find(",
             "  { merchantId: \"M-0042\" })",
             "  .sort({ createdAt: -1 }).limit(5))",
             "{ plan: 'FETCH > SORT > IXSCAN',",
             "  returned: 5, keysExamined: 200,",
             "  docsExamined: 5 }")},
         "beats": [
             {"say": "Now drop the status from the question again.",
              "mark": ["owner"], "line": [0, 1, 2]},
             {"say": "MongoDB answers, but the plan has a sort in memory. It examined 200 keys for 5 payments.",
              "voice": "MongoDB answers, but the plan has a sort in memory. It examined two hundred keys for five payments.",
              "mark": ["stand"], "line": [3, 4, 5], "move": [[S_B, "slow", 0], [S_B, "slow", 600]],
              "notes": [["right", "200 keys and a sort", "danger"]]},
             {"say": "That is the no-gaps rule again. Cassandra refuses the query, and MongoDB answers it and reads more.",
              "mark": ["stand"]},
             {"say": "Each design here answers the questions on the list. A question that nobody wrote down costs a scan or a new copy.",
              "mark": ["list"], "notes": [["top", "unwritten question: a scan", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Plain Kotlin, no Docker", "9 tests fail, then pass", "Swap the sort key: a scan"],
         "flat": {"code": {"title": "Terminal and PaymentsKeyDesign.kt", "lines": cut("task text design run_stub run_sol02",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.model.l02.*'",
             "9 tests completed, 9 failed",
             "nosql/src/main/kotlin/sfz/model/l02/AccessPatternChecker.kt",
             "nosql/src/main/kotlin/sfz/model/l02/PaymentsKeyDesign.kt",
             "KeyIndex(\"byAccount\", partitionKey = listOf(\"accountId\"),",
             "  sortKey = listOf(\"createdAt\")),",
             "KeyIndex(\"byMerchantStatus\",",
             "  partitionKey = listOf(\"merchantId\"),",
             "  sortKey = listOf(\"status\", \"createdAt\")),",
             "BUILD SUCCESSFUL in 1s")}},
         "beats": [
             {"say": "From the `labs` folder, run the lab tests with Gradle, in plain Kotlin. On the test Mac, all 9 failed.",
              "voice": "From the labs folder, run the lab tests with Gradle, in plain Kotlin. On the test Mac, all nine failed.",
              "line": [0, 1, 2]},
             {"say": "First, write `classify` in `AccessPatternChecker.kt`, from the five rules in its comment. Then 8 tests pass.",
              "voice": "First, write classify in access pattern checker dot K T, from the five rules in its comment. Then eight tests pass.",
              "line": [3]},
             {"say": "Then add indexes in `PaymentsKeyDesign.kt`. AP1 and AP3 must be range reads, and AP2 and AP4 key lookups.",
              "voice": "Then add indexes in payments key design dot K T. A P one and three must be range reads, and A P two and four key lookups.",
              "line": [4, 5, 6, 7, 8, 9]},
             {"say": "With the reference answer, all 9 tests passed. Then swap the two sort attributes of the shop index, and watch AP3 turn into a scan.",
              "voice": "With the reference answer, all nine tests passed. Then swap the two sort attributes of the shop index, and watch A P three turn into a scan.",
              "line": [9, 10]},
         ]},
        {"part": 3, "title": "Back at the till, the stand answers the owner",
         "chips": ["Questions first, then keys", "One copy per unanswered question", "`ALLOW FILTERING`, `Scan`, `COLLSCAN`"],
         "show": BASE + ["owner"], "set": FULL, "links": STAND,
         "callout": ["insight", "Rule", "Write the questions down before you choose the keys."],
         "beats": [
             {"say": "Back at the till, the shop owner asks for the payments of the shop. Ben reads them from the stand, in one walk.",
              "mark": ["stand"], "move": [[S_B, "back", 0]], "notes": [["top", "the stand answers", "mint"]]},
             {"say": "Anna's list stays next to the shelves. Each new question gets a stand of its own, or it stays a scan.",
              "mark": ["list"]},
             {"say": "In your code, look for allow filtering in CQL, or a scan call in DynamoDB code. In MongoDB, look for a collection scan in the plan.",
              "voice": "In your code, look for allow filtering in C Q L, or a scan call in Dynamo D B code. In MongoDB, look for a collection scan in the plan.",
              "mark": ["ben"], "notes": [["top", "look for scans", "sand"]]},
             {"say": "Each one is a question with no stand of its own.",
              "mark": ["owner"]},
         ]},
    ],
}


ING_OK = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "ring", "filtering", "modeling", "clustering"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad, words = [], 0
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
                if w.lower() not in ING_OK:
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
    out = ROOT / "content/story/model-02.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
