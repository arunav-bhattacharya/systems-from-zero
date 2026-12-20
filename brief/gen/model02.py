"""Lesson model-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model02.py

The running example: the payments app with six access patterns (AP1 to AP6), the café owner who wants the FAILED
payments of shop M-0042, and the data of env/cassandra/nosql-02-payments.cql and env/mongo/nosql-02-payments.js.
Each number and each output comes from a run on the test Mac (Apple M2 Max) or from a source that the text names.
The video `access-patterns` sits at part 2 (index 1). Runs and sources: brief/retrofit/model-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :nosql:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def box(lang, title, src):
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


DDB_KEYS = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.KeyConditionExpressions.html"
DDB_FILTER = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.FilterExpression.html"
CASS_MODEL = "https://cassandra.apache.org/doc/latest/cassandra/developing/data-modeling/intro.html"
MONGO_EMBED = "https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/"
MONGO_ESR = "https://www.mongodb.com/docs/manual/tutorial/equality-sort-range-guideline/"
MONGO_LIMITS = "https://www.mongodb.com/docs/manual/reference/limits/"

# ------------------------------------------------------------------ part 1
S0 = """Give each item an address in two parts: a partition key that picks the partition, and a sort key that orders the items inside it. A store spread over many machines finds data by that address, and only by it.

PostgreSQL on one machine can always answer. `WHERE merchant_id = 4` runs with no index: the database reads the full table from its own disk. Spread 50 million payments over 40 partitions on 40 machines. Now the same query must ask all 40, and each one reads all that it holds. DynamoDB and Cassandra refuse that work unless you insist. So you design the key around the questions.

Build a key for "the 20 newest payments of account A-1001":

1. Key each payment by its payment id. One payment by id is one item. But the payments of A-1001 sit on all 40 partitions.
2. Key each payment by its account id. The payments of A-1001 now share one partition. That part is the partition key. The store hashes it, so it answers only "equals this value".
3. Add the creation time as the sort key. Inside the partition, the store keeps the items sorted by it. "The 20 newest" is: go to the partition, start at the end, step back 20 items.

Each query now has one of three outcomes:

- A key lookup gives the full address with `=`: one item.
- A range read gives the partition key with `=`, and a range or an order on the sort key: one run of items.
- A scan is each other query: the store reads items and throws some away.

The demo `AccessPathDemo` keeps 200,000 payments in one `TreeMap` with the key `account#time#payment`. The shop is only in the value.

On the test Mac, in three runs, the lookup took 625 to 791 ns. The newest 20 of one account took 13,667 to 14,458 ns and touched 20 entries. The payments of shop M-0042 took 3.9 to 4.4 ms: 201 answers, and each of the 200,000 entries touched. The times change with the load of the computer. The counts do not.

Next action: run the demo, and predict the count of touched entries for each question first."""

TOUCH = [("key lookup", 1, "1", "mint"), ("range read", 20, "20", "mint"), ("scan by shop", 200000, "200,000", "lilac")]
L0 = "Bar chart of entries touched: key lookup 1, range read of the newest 20 is 20, scan for one shop 200,000."
FIG0 = figure(
    "A range read touches 20 entries, and a question about the shop touches all 200,000",
    "Entries that each question of `AccessPathDemo` touched in a map of 200,000 payments.",
    bars(TOUCH, 200000, L0, 2), bars(TOUCH, 200000, L0, 2, wide=False),
    "Exact counts from `AccessPathDemo` on the test Mac. The scan found 201 payments of M-0042 and read each entry to find them.")

# ------------------------------------------------------------------ part 2 (the video "access-patterns" sits here)
S1 = """Write each question of the app as the query that the code will send, before you choose any key. Each line of that list is an access pattern. The Cassandra docs say that data modeling is query-driven.

The payments app of this track has six:

| # | Access pattern | As a query | How often |
|---|---|---|---|
| AP1 | Payments of an account, newest first | account = ?, order by time | very often |
| AP2 | A payment by its id | payment id = ? | very often |
| AP3 | Payments of a shop with one status, in a time window | shop = ?, status = ?, time between ? and ? | often |
| AP4 | Is this idempotency key used? | idempotency key = ? | each new payment |
| AP5 | A transfer between two accounts | two accounts, all or nothing | often |
| AP6 | The refunds of a payment | payment id = ? | rarely |

Write `=` for each known value, and a range or an order for the rest. The rate shows where a scan is acceptable, such as a nightly export, and where it is not.

Then hold each pattern to one rule: a key lookup or a range read. Against the key of part 1, `accountId` then `createdAt`, AP1 is a range read. AP2 and AP3 are scans: the payment id and the shop are not in the address.

A pattern that the address cannot answer gets a second copy of the data, under its own address. DynamoDB calls the copy a global secondary index and updates it for you. In Cassandra it is a second table that your code writes. In MongoDB it is an index. Each copy is one more write for each payment.

Two rules decide if a sort key serves a pattern:

1. No gaps. The sort key is used from left to right. With `(status, createdAt)`, "FAILED since 09:00" is one run, and "any status since 09:00" is not.
2. A filter costs what it reads. The DynamoDB docs say that a filter runs after the Query, so the Query uses the same read capacity with or without it.

The price: a new question later means a new copy, or a rewrite of old items.

Next action: do the box on paper, before the lab does it with code."""


def design(copies):
    def draw(s, x, y):
        for k, ap in enumerate(["AP1", "AP2", "AP3"]):
            s.card(x + 4, y + 8 + k * 50, 64, 34, ap, "sky")
        s.card(x + 160, y + 8, 156, 46, "table", "lilac", sub="account, time")
        if copies:
            s.card(x + 160, y + 64, 156, 30, "copy by id", "lilac")
            s.card(x + 160, y + 104, 156, 46, "copy by shop", "acc", sub="shop, status, time")
            s.line(x + 72, y + 25, x + 154, y + 25, "ln", True)
            s.line(x + 72, y + 75, x + 154, y + 79, "ln", True)
            s.line(x + 72, y + 125, x + 154, y + 127, "ln", True)
        else:
            s.line(x + 72, y + 25, x + 154, y + 25, "ln", True)
            s.line(x + 72, y + 75, x + 154, y + 46, "ln-r", True)
            s.line(x + 72, y + 125, x + 154, y + 52, "ln-r", True)
            s.text(x + 238, y + 110, "AP2, AP3: scan", "cap sm mute")
    return draw


L1 = ("Two versions of one payments design. With the table only, keyed by account and time, AP1 is a range read and "
      "AP2 and AP3 scan the table. With two copies, AP2 goes to a copy keyed by payment id, and AP3 goes to a copy keyed "
      "by shop, status and time.")
FIG1 = figure(
    "Each pattern that the key cannot answer gets its own copy of the data",
    "Where AP1 to AP3 read. A solid arrow is a lookup or a range read; a dashed arrow is a scan.",
    compare(L1, 160, ("Table only", design(False)), ("Table and two copies", design(True))),
    compare(L1, 160, ("Table only", design(False)), ("Table and two copies", design(True)), wide=False),
    "The design of the lab test `the payments design answers every access pattern without a scan`. Each copy is one more write for each payment.")

# ------------------------------------------------------------------ part 3
S2 = """In Cassandra, make one table for each question. CQL, the query language of Cassandra, refuses a query that does not follow the key, and the error names the way out.

The primary key is the address, in two parts:

```sql
PRIMARY KEY ((account_id), created_at, payment_id)
```

The inner parentheses hold the partition key, `account_id`. Cassandra hashes it onto its ring of nodes, as Dynamo does. Cassandra calls the columns after it clustering columns: the parts of the sort key. The table `payments_by_account` stores them `created_at DESC`, so AP1 comes back newest first with no `ORDER BY`. `payment_id` keeps two payments of one millisecond apart.

AP3 gets its own table:

```sql
PRIMARY KEY ((merchant_id, day), status, created_at, payment_id)
```

The partition key has two parts. Without `day`, a busy shop grows one partition with no end. The Cassandra docs give a guideline: fewer than 100,000 values and less than 100 MB in one partition. A day in the key has a price too: a week of history is seven partition reads.

The program writes each payment to the two tables. The Cassandra docs call this denormalization, and they say that duplication and high write throughput buy fast reads.

The box runs four queries on Cassandra 5.0.9. On the test Mac:

1. AP1 on `payments_by_account` returned 3 rows, newest first.
2. A query by `merchant_id` on the same table failed: `Cannot execute this query as it might involve data filtering`. The message ends with `use ALLOW FILTERING`.
3. AP3 on `payments_by_merchant_day` returned the 2 FAILED payments after 09:00.
4. The same query without `status` failed: `PRIMARY KEY column "created_at" cannot be restricted as preceding column "status" is not restricted`. That is the no-gaps rule, checked by the server.

`ALLOW FILTERING` makes the query run, and it reads and filters partitions. Treat the error as a design review: a table is missing.

Next action: start Cassandra, and predict which of the four queries run before you send them."""


def pk_wide():
    s = Svg(700, 150, "The primary key of payments_by_merchant_day in parts: the partition key merchant_id and day, then "
                      "the clustering columns status, created_at and payment_id, used from left to right with no gaps.")
    s.text(350, 18, "PRIMARY KEY of payments_by_merchant_day", "cap mute")
    s.card(20, 34, 200, 44, "(merchant_id, day)", "lilac", "code")
    s.card(250, 34, 110, 44, "status", "acc", "code")
    s.card(390, 34, 130, 44, "created_at", "stone", "code")
    s.card(550, 34, 130, 44, "payment_id", "stone", "code")
    s.line(364, 56, 384, 56, "ln", True)
    s.line(524, 56, 544, 56, "ln", True)
    s.text(120, 104, "partition key", "lbl")
    s.text(120, 124, "hashed: give each part with =", "cap sm mute")
    s.text(465, 104, "clustering columns", "lbl")
    s.text(465, 124, "left to right: skip status, and created_at is refused", "cap sm mute")
    return s.svg()


def pk_phone():
    s = Svg(340, 300, "The primary key of payments_by_merchant_day in parts: the partition key, then the clustering "
                      "columns status, created_at and payment_id, used from top to bottom with no gaps.")
    s.text(170, 16, "PRIMARY KEY, in parts", "cap mute")
    s.card(20, 28, 186, 44, "(merchant_id, day)", "lilac", "code")
    s.text(216, 47, "partition key", "lbl", "start")
    s.text(216, 63, "give each part", "cap sm mute", "start")
    for i, (t, hue) in enumerate([("status", "acc"), ("created_at", "stone"), ("payment_id", "stone")]):
        y = 104 + i * 64
        s.card(50, y, 160, 40, t, hue, "code")
        if i:
            s.line(130, y - 20, 130, y - 5, "ln", True)
    s.text(222, 124, "clustering", "lbl", "start")
    s.text(222, 140, "top to bottom", "cap sm mute", "start")
    s.text(170, 290, "skip status, and created_at is refused", "cap sm mute")
    return s.svg()


FIG2 = figure(
    "Skip status, and CQL refuses a range on created_at",
    "The parts of the primary key of `payments_by_merchant_day`, in the order that a query must use them.",
    pk_wide(), pk_phone(),
    "Cassandra 5.0.9 on the test Mac refused query 4 of the box with `cannot be restricted as preceding column \"status\" is not restricted`.")

TRY2 = box("sql", "cqlsh, keyspace payments", """
-- 1. AP1: one partition, stored newest first
SELECT created_at, payment_id, amount_minor
FROM payments_by_account WHERE account_id = 'A-1001' LIMIT 3;

-- 2. the shop is not in the key of this table
SELECT payment_id FROM payments_by_account WHERE merchant_id = 'M-0042';

-- 3. AP3, on the table built for it
SELECT status, created_at, payment_id, amount_minor
FROM payments_by_merchant_day
WHERE merchant_id = 'M-0042' AND day = '2026-11-07'
  AND status = 'FAILED' AND created_at >= '2026-11-07 09:00:00+0000';

-- 4. the same, but skip the clustering column status
SELECT payment_id FROM payments_by_merchant_day
WHERE merchant_id = 'M-0042' AND day = '2026-11-07'
  AND created_at >= '2026-11-07 09:00:00+0000';
""")

# ------------------------------------------------------------------ part 4
S3 = """In MongoDB, decide what goes inside one document, and then build each index in the order equality, sort, range. MongoDB can index any field, so the hard question moves from the key to the shape.

A document is a record of named fields, like JSON, and a field can hold an object or a list. A collection is a group of documents. Two choices for payments:

- Embedding: the account document holds its last 3 payments, so the account screen is one read.
- Referencing: each payment is its own document, with the id of its account.

The MongoDB docs give the rule. Embed data that the app reads together, updates together, or that belongs to its parent. Reference data that grows with no end, that is written at other times, or that exists alone. Payments grow for years. Embed each one, and the account document grows toward 16 MiB, the largest BSON document. So embed a short summary: `$push` with `$slice: -3` adds a payment and keeps only the last 3, in one update.

The two-part address comes back in the index. A compound index is a sorted list of several fields, like a sort key. The ESR guideline of MongoDB says: equality fields first, then the sort field, then the range fields. For AP3, `{ merchantId: 1, status: 1, createdAt: -1 }` gives the FAILED payments of one shop, newest first, in one walk.

The box loads 1,000 payments and asks for the 5 newest FAILED payments of M-0042. On MongoDB 9.0.9 on the test Mac, `explain` showed this:

1. With no index: `SORT > COLLSCAN`, 1,000 documents examined.
2. With the ESR index: `LIMIT > FETCH > IXSCAN`, 5 keys and 5 documents.
3. Without `status` in the query: `FETCH > SORT > IXSCAN`, 200 keys and a sort in memory.

The third result is the no-gaps rule again. Cassandra refuses the query. MongoDB answers it and reads more.

Each design in this lesson answers the questions on the list. A question that nobody wrote down costs a scan or a new copy.

Next action: load the data, and predict the documents examined before each `cost(...)`."""

COST = [("no index", 1000, "1,000 docs", "lilac"), ("status left out", 200, "200 keys", "butter"),
        ("ESR index", 5, "5 keys", "mint")]
L3 = ("Bar chart of what MongoDB examined to return 5 payments: no index 1,000 documents, index without status in the "
      "query 200 index keys, ESR index 5 index keys.")
FIG3 = figure(
    "The ESR index returns 5 payments from 5 keys, and no index reads 1,000 documents",
    "What MongoDB examined to return the 5 newest FAILED payments of M-0042, from `explain`.",
    bars(COST, 1000, L3, 2), bars(COST, 1000, L3, 2, wide=False),
    "MongoDB 9.0.9 on the test Mac, 1,000 payments of `nosql-02-payments.js`. Each query returned 5 documents.")

TRY3 = box("javascript", "mongosh, database sfz", r"""
load("/sfz/nosql-02-payments.js")
for (const p of db.payments.find({ accountId: "A-1001" }).sort({ createdAt: 1 }).limit(5)) {
  db.accounts.updateOne({ _id: "A-1001" },
    { $push: { recentPayments: { $each: [{ id: p._id, amountMinor: p.amountMinor }], $slice: -3 } } })
}
db.accounts.findOne({ _id: "A-1001" })
cost(db.payments.find({ merchantId: "M-0042", status: "FAILED" }).sort({ createdAt: -1 }).limit(5))
db.payments.createIndex({ merchantId: 1, status: 1, createdAt: -1 })
cost(db.payments.find({ merchantId: "M-0042", status: "FAILED" }).sort({ createdAt: -1 }).limit(5))
cost(db.payments.find({ merchantId: "M-0042" }).sort({ createdAt: -1 }).limit(5))
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "model-02",
 "format": 2,
 "title": "Model the access patterns first",
 "minutes": 55,
 "goal": "By the end, you can turn a list of access patterns into partition and sort keys. You can also say if a query is a key lookup, a range read or a scan, in DynamoDB, Cassandra and MongoDB.",
 "before": [
  {"id": "model-01", "idea": "A store with sorted keys makes a question cheap when the question is a prefix of the key."},
  {"id": "found-02", "idea": "A request to many machines is as slow as the slowest one: the tail decides."}
 ],
 "warmup": {
  "q": "Cassandra holds a table with `PRIMARY KEY ((merchant_id, day), status, created_at)`. You ask for the payments of M-0042 on one day after 09:00, any status. What occurs?",
  "options": ["Cassandra returns the rows, sorted by time",
              "Cassandra refuses the query, and it names `status`",
              "Cassandra returns the rows of the first status only",
              "Cassandra scans the full table and returns the rows"],
  "answer": 1,
  "why": "On the test Mac, Cassandra 5.0.9 refused it: `PRIMARY KEY column \"created_at\" cannot be restricted as preceding column \"status\" is not restricted`. The rows are sorted by status first, so the rows after 09:00 are not one run. The sort key is used from left to right, with no gaps."
 },
 "sections": [
  {"h": "A store spread over many machines finds data only by its key", "body": S0, "figure": FIG0,
   "refs": [{"title": "DynamoDB Developer Guide: key condition expressions for Query", "url": DDB_KEYS, "kind": "docs"}],
   "try": {"title": "Count what each question touches", "minutes": 3,
    "steps": ["Read `AccessPathDemo.kt`. The key is `accountId#createdAt#paymentId`, and the shop is only in the value.",
              "Predict the touched entries for a full key, the newest 20 of A-00042, and the payments of M-0042.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(f"{lab}/demo/kotlin/sfz/model/l02/demo/AccessPathDemo.kt", "sfz.model.l02.demo.AccessPathDemoKt"),
    "expect": "The first of three runs on the test Mac:\n\n```text\nkey lookup (full key)              found    1, touched       1 entries, about       667 ns\nA-00042's newest 20 (range read)   found   20, touched      20 entries, about    14,250 ns\nmerchant M-0042's payments (scan)  found  201, touched 200,000 entries, about 4,410,541 ns\n```\n\nThe counts are exact. Each time is the median of 21 runs inside the demo, and it changes with your computer and the load."}},
  {"h": "Write the questions down before you choose the keys", "body": S1, "figure": FIG1,
   "refs": [{"title": "Apache Cassandra: data modeling introduction", "url": CASS_MODEL, "kind": "docs"},
            {"title": "DynamoDB Developer Guide: filter expressions for Query", "url": DDB_FILTER, "kind": "docs"}],
   "try": {"title": "Predict the verdicts before the lab does", "minutes": 4,
    "steps": ["Take the design of the figure: the table `(accountId; createdAt)`, a copy `(merchantId; status, createdAt)` and a copy `(paymentId)`. The part before the semicolon is the partition key.",
              "For each query, write key lookup, range read or scan: (a) `accountId = A-1001 AND createdAt BETWEEN 08:00 AND 12:00`; (b) `merchantId = M-0042 AND createdAt > 09:00`; (c) `merchantId = M-0042 AND status = FAILED`, newest first.",
              "Do the same for (d) `accountId = A-1001 AND currency = EUR`; (e) `paymentId = pay-81741`; (f) `status = FAILED`."],
    "expect": "(a) Range read on the table. (b) Scan: it skips `status`, so it reads the full partition of M-0042. (c) Range read on the shop copy, read backward. (d) Scan: `currency` is in no key, so it reads the full partition of A-1001 and filters. (e) Key lookup on the copy by id. (f) Scan of each partition, because `status` is never a partition key.\n\n(b) and (d) read one partition, not the table, but their cost grows with the partition and not with the answer. The lab checker calls them scans too."}},
  {"h": "Cassandra: one table for each question", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Cassandra: data modeling introduction", "url": CASS_MODEL, "kind": "docs"}],
   "try": {"title": "Make CQL refuse a query", "minutes": 5,
    "steps": ["From the `labs` folder, start Cassandra: `docker compose -f env/cassandra.yml up -d --wait`. It takes about a minute.",
              "Load the two tables: `docker compose -f env/cassandra.yml exec cassandra cqlsh -f /sfz/nosql-02-payments.cql`. No output means success.",
              "Open `docker compose -f env/cassandra.yml exec cassandra cqlsh -k payments`, and run the four queries one at a time.",
              "Stop Cassandra: `docker compose -f env/cassandra.yml down -v`."],
    "code": TRY2,
    "expect": "Queries 1 and 3 run, and 2 and 4 fail:\n\n```text\n created_at                      | payment_id | amount_minor\n---------------------------------+------------+--------------\n 2026-11-07 10:30:12.000000+0000 |  pay-81730 |         4250\n 2026-11-07 09:40:27.000000+0000 |  pay-81720 |         7300\n 2026-11-07 08:15:03.000000+0000 |  pay-81701 |        18000\n\n(3 rows)\nInvalidRequest: Error from server: code=2200 [Invalid query] message=\"Cannot execute this query as it might involve data filtering and thus may have unpredictable performance. If you want to execute this query despite the performance unpredictability, use ALLOW FILTERING\"\n\n status | created_at                      | payment_id | amount_minor\n--------+---------------------------------+------------+--------------\n FAILED | 2026-11-07 09:40:27.000000+0000 |  pay-81720 |         7300\n FAILED | 2026-11-07 09:55:00.000000+0000 |  pay-81724 |         1200\n\n(2 rows)\nInvalidRequest: Error from server: code=2200 [Invalid query] message=\"PRIMARY KEY column \"created_at\" cannot be restricted as preceding column \"status\" is not restricted\"\n```\n\nCassandra 5.0.9 on the test Mac."}},
  {"h": "MongoDB: decide what goes inside one document", "body": S3, "figure": FIG3,
   "refs": [{"title": "MongoDB: embedded data versus references", "url": MONGO_EMBED, "kind": "docs"},
            {"title": "MongoDB: the ESR (equality, sort, range) guideline", "url": MONGO_ESR, "kind": "docs"},
            {"title": "MongoDB: limits and thresholds", "url": MONGO_LIMITS, "kind": "docs"}],
   "try": {"title": "Watch an index follow the access pattern", "minutes": 5,
    "steps": ["From the `labs` folder, start MongoDB: `docker compose -f env/mongo.yml up -d --wait`.",
              "Open `docker compose -f env/mongo.yml exec mongo mongosh sfz`. The first line of the box loads 1,000 payments and defines `cost()`.",
              "Run the box one line at a time. Before each `cost(...)`, predict `docsExamined`.",
              "Stop MongoDB: `docker compose -f env/mongo.yml down -v`."],
    "code": TRY3,
    "expect": "The account keeps the last 3 of 5 payments, and the three `cost` lines print this (folded):\n\n```text\nrecentPayments: [ { id: 'pay-81100', amountMinor: 3817 },\n                  { id: 'pay-81150', amountMinor: 725 },\n                  { id: 'pay-81200', amountMinor: 7134 } ]\n\n{ plan: 'SORT > COLLSCAN', returned: 5, keysExamined: 0, docsExamined: 1000 }\n{ plan: 'LIMIT > FETCH > IXSCAN', returned: 5, keysExamined: 5, docsExamined: 5 }\n{ plan: 'FETCH > SORT > IXSCAN', returned: 5, keysExamined: 200, docsExamined: 5 }\n```\n\nRead each plan from right to left. `COLLSCAN` reads each document, `IXSCAN` walks the index, and `SORT` sorts in memory. MongoDB 9.0.9 on the test Mac."}}
 ],
 "analogy": "A supermarket keeps each kind of product in one aisle, in order along the shelf. The aisle is the partition key, and the place along the shelf is the sort key. \"All the pasta\" is one aisle: a range read. \"Everything on offer\" is a walk through each aisle: a scan. If shoppers ask for offers each day, the shop puts a stand by the door with the same products in a second order. That stand is a global secondary index, and each delivery now fills two places.\n\nThe picture breaks at copies: a tin sits in one place, and data can have as many copies as you pay for.",
 "in_your_world": "You meet this when a team moves a service from PostgreSQL to DynamoDB or Cassandra. Ask for the list of access patterns with a rate for each, before anyone writes a table. In a code review, look for `ALLOW FILTERING` in CQL, a `Scan` in DynamoDB code, or a `COLLSCAN` in a MongoDB `explain`. Each one is a question that the key does not answer. A support screen that a team adds late is the usual source of a new copy.",
 "mistake": "The usual mistake is to choose the key from the entity, such as the payment id, and to find the questions later. The first support screen then needs a scan, and the team adds `ALLOW FILTERING` or a `FilterExpression` that reads the full partition. Write the access patterns first, with `=` for each known value, and check each one against the key before the first item goes in.",
 "compare": {
  "title": "AP1 in PostgreSQL and in Cassandra",
  "a": {"label": "PostgreSQL: one table for each kind of thing", "lang": "sql",
        "src": "CREATE TABLE payment (\n    payment_id   text PRIMARY KEY,\n    account_id   text NOT NULL REFERENCES account,\n    merchant_id  text NOT NULL REFERENCES merchant,\n    amount_minor bigint NOT NULL,\n    created_at   timestamptz NOT NULL\n);\nCREATE INDEX payment_acct_time ON payment (account_id, created_at DESC);\n\nSELECT p.payment_id, p.amount_minor, m.name\nFROM payment p JOIN merchant m ON m.merchant_id = p.merchant_id\nWHERE p.account_id = 'A-1001'\nORDER BY p.created_at DESC\nLIMIT 20;\n"},
  "b": {"label": "Cassandra: one table for each query", "lang": "sql",
        "src": "-- merchant_name is copied in when the payment is written\nCREATE TABLE payments_by_account (\n    account_id    text,\n    created_at    timestamp,\n    payment_id    text,\n    merchant_name text,\n    amount_minor  bigint,\n    PRIMARY KEY ((account_id), created_at, payment_id)\n) WITH CLUSTERING ORDER BY (created_at DESC, payment_id ASC);\n\nSELECT payment_id, amount_minor, merchant_name\nFROM payments_by_account\nWHERE account_id = 'A-1001'\nLIMIT 20;\n"},
  "note": "PostgreSQL reads through an index and joins the shop name at read time. So a new shop name shows at once, and a new question needs at most a new index. Cassandra copies the shop name into each row at write time, so the read is one slice with no join. A new name then means a rewrite of old rows, and a new question means a new table."
 },
 "worked": {
  "title": "Design keys for the refunds of the app",
  "steps": [
   {"say": "Write the three questions of the refunds screen as data, the way the lab does. R3 lists the refunds of a shop that wait for approval, oldest first.", "lang": "kotlin",
    "code": "val patterns = listOf(\n    AccessPattern(\"R1 refunds of a payment, newest first\", equals = setOf(\"paymentId\"), orderBy = \"createdAt\"),\n    AccessPattern(\"R2 refund by id\", equals = setOf(\"refundId\")),\n    AccessPattern(\"R3 merchant's refunds awaiting approval, oldest first\",\n        equals = setOf(\"merchantId\", \"status\"), orderBy = \"createdAt\"),\n)"},
   {"say": "First draft: the table by `refundId`, and one copy for each other question. The shop copy sorts by time first.", "lang": "kotlin",
    "code": "KeyIndex(\"table\", partitionKey = listOf(\"refundId\"))\nKeyIndex(\"byPayment\", partitionKey = listOf(\"paymentId\"), sortKey = listOf(\"createdAt\"))\nKeyIndex(\"byMerchant\", partitionKey = listOf(\"merchantId\"), sortKey = listOf(\"createdAt\", \"status\"))"},
   {"say": "Apply the rules of `classify` by hand. R1: partition key fixed, order on the first sort attribute, so a range read. R2: the full key with `=`, so a key lookup. R3: `status` is an `=`, but it is the second sort attribute, after `createdAt`. Rule 2 fails, so a scan.", "lang": "text",
    "code": "R1  byPayment   paymentId =, order by createdAt      RANGE_READ\nR2  table       refundId =                           KEY_LOOKUP\nR3  byMerchant  status = skips createdAt (a gap)     SCAN"},
   {"say": "Put the `=` before the order: `(merchantId; status, createdAt)`. Now `status` fixes the first sort attribute, and the order is on the next one. Each refund is written three times, and each copy answers one question of the list.", "lang": "text",
    "code": "KeyIndex(\"byMerchant\", partitionKey = listOf(\"merchantId\"), sortKey = listOf(\"status\", \"createdAt\"))\nR3  byMerchant  merchantId =, status =, order by createdAt   RANGE_READ"}
  ]
 },
 "lab": {
  "title": "Build an access-pattern checker, then fix the payments key design",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/model/l02/AccessPatternChecker.kt", f"{lab}/main/kotlin/sfz/model/l02/PaymentsKeyDesign.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.model.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. The lab is plain Kotlin, with no Docker. On the test Mac, all 9 tests failed.",
   "Write `AccessPatternChecker.classify` from rules 1 to 5 in its KDoc. Then 8 tests pass, and only the design test fails.",
   "Open `PaymentsKeyDesign.kt`. Add indexes until AP1 and AP3 are range reads and AP2 and AP4 are key lookups.",
   "Run the tests: all 9 pass. Then swap the two sort attributes of your shop index, and watch AP3 turn into a scan."
  ],
  "hints": [
   "Rule 1 is one line: `if (!pattern.equals.containsAll(index.partitionKey)) return ReadKind.SCAN`.",
   "For rule 2, count from the left how many sort attributes are in `pattern.equals`. Call it `fixed`. Then `index.sortKey.getOrNull(fixed)` is the only attribute that a range or an order can use.",
   "For the design, each attribute that a pattern fixes with `=` goes into the partition key. For AP3, `status` also goes first in the sort key, before the time."
  ],
  "done_when": "All 9 tests in `AccessPatternCheckerTest` pass."
 },
 "drill": {
  "title": "AP3 in CQL from memory",
  "minutes": 5,
  "prompt": "Close the lesson. Write the CQL table that answers AP3 with one partition for each shop and day. Then write the `SELECT` for the FAILED payments of M-0042 on 2026-11-07 after 09:00 UTC. Check the order of your clustering columns against the answer.",
  "answer": {"lang": "sql", "src": "CREATE TABLE payments_by_merchant_day (\n    merchant_id  text,\n    day          date,\n    status       text,\n    created_at   timestamp,\n    payment_id   text,\n    account_id   text,\n    amount_minor bigint,\n    -- (partition key), then clustering columns: equality first, then the range\n    PRIMARY KEY ((merchant_id, day), status, created_at, payment_id)\n);\n\nSELECT status, created_at, payment_id, amount_minor\nFROM payments_by_merchant_day\nWHERE merchant_id = 'M-0042' AND day = '2026-11-07'\n  AND status = 'FAILED' AND created_at >= '2026-11-07 09:00:00+0000';\n"}
 },
 "recap": [
  "A store over many machines finds an item by its address: a partition key that picks the partition, and a sort key.",
  "Write each access pattern as a query first, and give each pattern that the key cannot answer its own copy of the data.",
  "Cassandra makes one table for each question, and CQL refuses a query that skips the key or a clustering column.",
  "MongoDB embeds what is read together, references what grows, and serves a pattern from a compound index in ESR order."
 ],
 "quiz": [
  {"q": "A table has partition key `accountId` and sort key `createdAt`. Which query is a range read?",
   "options": ["`createdAt BETWEEN 08:00 AND 12:00`", "`accountId = A-1001 AND createdAt BETWEEN 08:00 AND 12:00`",
               "`merchantId = M-0042`", "`accountId = A-1001 AND amountMinor > 5000`"],
   "answer": 1,
   "why": "It gives the partition key with `=` and one range on the sort key, so it reads one run of one partition. Without the account, the store has no partition to go to. The choice with `amountMinor` names the account, but `amountMinor` is in no key, so the store reads the full partition and filters."},
  {"q": "An index has the key `(merchantId; status, createdAt)`. A query asks for `merchantId = M-0042 AND createdAt > 09:00`, any status. What does the store do?",
   "options": ["It reads one run of the partition, because `createdAt` is in the key", "It does one key lookup for each status by itself",
               "It reads all items of M-0042 and filters, because `status` comes first", "It refuses each query that has a range"],
   "answer": 2,
   "why": "The items are sorted by status first, so the items after 09:00 sit in each run of each status. The sort key is used from left to right with no gaps. On the test Mac, Cassandra refused this query, and MongoDB answered it with 200 keys examined for 5 results."},
  {"q": "A Cassandra table has `PRIMARY KEY ((merchant_id, day), status, created_at)`. Which query runs with no `ALLOW FILTERING` and no error?",
   "options": ["`WHERE merchant_id = 'M-0042' AND status = 'FAILED'`", "`WHERE day = '2026-11-07'`",
               "`WHERE merchant_id = 'M-0042' AND day = '2026-11-07' AND status = 'FAILED'`",
               "`WHERE merchant_id = 'M-0042' AND day = '2026-11-07' AND created_at > '2026-11-07 09:00:00+0000'`"],
   "answer": 2,
   "why": "It gives the two parts of the partition key and the first clustering column. The first two choices miss a part of the partition key, so Cassandra asks for `ALLOW FILTERING`. The choice with `created_at` skips `status`, and Cassandra refuses it because an earlier clustering column has no restriction."},
  {"q": "An account document holds each payment that the account ever got. What goes wrong first as the account gets older?",
   "options": ["The document grows toward 16 MiB, and each read carries the full history", "MongoDB refuses a list with more than 1,000 entries",
               "MongoDB moves the large list to its own collection", "Reads get faster, because all data is in one document"],
   "answer": 0,
   "why": "Payments grow with no end, and the MongoDB docs say to reference such data. The largest BSON document is 16 MiB. Long before that limit, each read of the account carries data that the screen does not show. MongoDB has no 1,000-entry rule and moves nothing by itself."},
  {"q": "In a Bigtable-style store, why does the row key `M-0042#2026-11-07T08:15:03#pay-81701` make \"the payments of M-0042 today\" cheap?",
   "options": ["Bigtable builds an index on each part of the key", "The shop id is hashed, so each M-0042 row is on one node",
               "The rows are sorted by key, so the day is one range", "The column family groups the payments of a shop"],
   "answer": 2,
   "why": "Bigtable keeps rows in the order of the row key, so the prefix `M-0042#2026-11-07` is one range read. Bigtable does not hash row keys and keeps no extra index, and a column family groups columns, not rows. It is the same idea as a partition key with a sort key.",
   "from": "model-01"}
 ],
 "terms": [
  {"term": "Access pattern", "plain": "One question of the app, written as the query that the code sends, with its rate."},
  {"term": "Partition key", "plain": "The part of the key that the store hashes to pick a partition; a query gives it with `=`."},
  {"term": "Sort key (clustering columns)", "plain": "The part of the key that orders the items inside a partition, used from left to right."},
  {"term": "Key lookup, range read, scan", "plain": "One item by its full key; one run of items in one partition; a read that throws items away."},
  {"term": "Global secondary index", "plain": "In DynamoDB, a copy of the table under a different key, which the store updates for you."},
  {"term": "Denormalization", "plain": "The same data written to several tables, so that each question reads one table."},
  {"term": "Embedding and referencing", "plain": "In MongoDB, data inside its parent document, or in its own document with the id of the parent."},
  {"term": "ESR guideline", "plain": "The order of fields in a MongoDB compound index: equality, then sort, then range."}
 ],
 "explain_back": {
  "prompt": "A product manager asks for a new screen: \"all FAILED payments of all shops in the last 7 days\". The payments live in DynamoDB with the design of this lesson. Explain what the store must do, and what you suggest.",
  "answer": "No key starts with the status, so the store must scan each partition and filter, and it pays for each item that it reads. A filter does not make it cheaper. If the screen is used often, I add a copy keyed by status and day, and I accept one more write for each payment. A status has few values, so I also split each day into several partitions. If the screen is a weekly report, a scan at night is acceptable."
 },
 "deeper": {
  "minutes": 10,
  "body": "An extra index on a store over many machines comes in two kinds, and the lesson \"Secondary indexes across shards: local and global\" builds both.\n\nA local index lives with each partition and covers only that partition. A write touches one partition and its own index, so writes stay cheap. A read by the indexed field must ask each partition and merge the answers. DynamoDB local secondary indexes share the partition key of the table, so they help only queries that already know the partition.\n\nA global index is split by the indexed value itself, so a read by that value goes to one place. The cost moves to the writes: one payment can update index partitions on other machines. The DynamoDB docs say that a global secondary index is updated after the table. So a query on it can return results that are not up to date.\n\nThe lesson \"DynamoDB single-table design and transactions\" puts several of these patterns into one DynamoDB table, with a key prefix for each kind of item."
 },
 "sources": [
  {"title": "Apache Cassandra: data modeling introduction", "url": CASS_MODEL},
  {"title": "DynamoDB Developer Guide: filter expressions for Query", "url": DDB_FILTER},
  {"title": "MongoDB: embedded data versus references", "url": MONGO_EMBED},
  {"title": "MongoDB: the ESR (equality, sort, range) guideline", "url": MONGO_ESR},
  {"title": "DynamoDB Developer Guide: using global secondary indexes", "url": "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/model02_stage.py)
from model02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
