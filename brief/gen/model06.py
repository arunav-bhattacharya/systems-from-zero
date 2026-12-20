"""Lesson model-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model06.py

The running example: payment pay-81002 (68.37) of the seed labs/env/mongo/nosql-02-payments.js, refunded from two
tills. Each number and each output comes from a run on the test Mac (Apple M2 Max; MongoDB 9.0.9 from env/mongo.yml
and env/mongo-rs.yml, PostgreSQL 18.7 from env/postgres.yml) or from a source that the text names. The runs are listed
in brief/retrofit/model-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
MDB = "https://www.mongodb.com/docs/manual/"
PG = "https://www.postgresql.org/docs/18/"


def js(title, src):
    return {"lang": "javascript", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1 (the video "embed-vs-reference" sits here)
S0 = """Put the refunds inside the payment document, and one `updateOne` checks the refund rule and writes the refund in one atomic step.

A bakery customer paid 68.37 and brings most of it back. Anna and Ben, at two tills, each press "refund 60.00" in the same second. The rule: the refunds never add up to more than the payment. Only one refund may pass.

MongoDB stores a payment as a document: one record shaped like JSON, in a collection. Each document has an `_id`, unique in its collection. Here is pay-81002 after the box below:

```javascript
{ _id: "pay-81002", status: "SETTLED", amountMinor: 6837,   // other fields left out
  refundedMinor: 6000,
  refunds: [ { refundId: "ref-1", amountMinor: 6000 } ] }
```

There are two shapes:

1. Reference: a `refunds` collection, where each refund holds the id of its payment. The rule now covers two documents. Each till reads the refunds, sees none, and writes. Both pass, and the bakery refunds 120.00. A safe version needs a multi-document transaction.
2. Embed: the refunds are an array inside the payment, next to a running total `refundedMinor`. A write to one document is atomic in MongoDB. So the filter of one `updateOne` can hold the rule, and its update can push the refund and raise the total.

On the test Mac, the first refund of 6000 returned `modifiedCount` 1. The second returned 0, with no error: its filter no longer matched, because 6000 + 6000 is more than 6837. That is the paper receipt of Anna and Ben, with one pen. The till that holds the receipt writes, and the other till then reads the new total.

What goes inside? Embed what the app reads together, changes together, and what stays small: a payment has a few refunds. Reference what grows with no limit, such as the payments of an account over the years. The server of the test Mac reported `maxBsonObjectSize` 16777216, so one document is at most 16 MB.

Next action: guess the two `modifiedCount` values, then run the box."""


def shape(embed):
    def draw(s, x, y):
        if embed:
            s.rect(x + 10, y, 300, 150, "card lilac")
            s.text(x + 160, y + 22, "payment pay-81002", "lbl")
            s.text(x + 160, y + 44, "refundedMinor: 6000", "cap")
            s.card(x + 40, y + 60, 240, 34, "refund ref-1", "acc")
            s.card(x + 40, y + 102, 240, 34, "room for more", "stone", "cap")
            s.text(x + 160, y + 174, "1 document: 1 atomic write", "cap mute")
        else:
            s.card(x + 10, y, 140, 46, "payment", "lilac", sub="pay-81002")
            s.card(x + 170, y + 104, 140, 46, "refund ref-1", "lilac", sub="holds payment id")
            s.line(x + 220, y + 100, x + 110, y + 50, "ln-b", True)
            s.text(x + 160, y + 174, "2 documents: rule needs a transaction", "cap mute")
    return draw


L0 = ("Two versions of one payment with one refund. Reference: the payment and the refund are two documents, and the "
      "refund points to its payment, so the rule covers two documents. Embed: the refund is inside the payment document "
      "next to the total refundedMinor, so one write changes both.")
V0 = [("Reference", shape(False)), ("Embed", shape(True))]
FIG0 = figure(
    "Embedded, the refund and the total are in one document, so one write covers the rule",
    "Payment pay-81002 and its first refund in two shapes. A dotted arrow is a reference.",
    compare(L0, 186, *V0), compare(L0, 186, *V0, wide=False),
    "Values from the box below on the test Mac, MongoDB 9.0.9.")

TRY0 = js("in mongosh", """
load("/sfz/nosql-02-payments.js")

// one payment, with room for its refunds inside it
db.payments.updateOne({ _id: "pay-81002" }, { $set: { refundedMinor: 0, refunds: [] } })

// a refund is ONE update: the filter is the guard, and one document changes atomically
const refund = (id, amount) => db.payments.updateOne(
  { _id: "pay-81002", status: "SETTLED", $expr: { $lte: [{ $add: ["$refundedMinor", amount] }, "$amountMinor"] } },
  { $push: { refunds: { refundId: id, amountMinor: amount, at: new Date() } }, $inc: { refundedMinor: amount } })
refund("ref-1", 6000).modifiedCount
refund("ref-2", 6000).modifiedCount
db.payments.findOne({ _id: "pay-81002" }, { amountMinor: 1, refundedMinor: 1, "refunds.refundId": 1 })
""")

EXP0 = """Output trimmed to the results:

```text
payments: 1000, accounts: 1
1
0
{
  _id: 'pay-81002',
  amountMinor: 6837,
  refundedMinor: 6000,
  refunds: [ { refundId: 'ref-1' } ]
}
```

The second refund changed nothing, and nothing failed. The check and the change are one step on one document."""

# ------------------------------------------------------------------ part 2
S1 = """A collection has no fixed columns, so each document keeps the type that its writer sent. Add a `$jsonSchema` validator, and MongoDB refuses a write that breaks the rule.

On disk and on the network, a document is BSON, binary JSON. BSON has the types that JSON lacks: a 32-bit `int`, a 64-bit `long`, `Decimal128`, a date, an `ObjectId`. The type comes from the writer. On the test Mac, all 1,000 seeded amounts were `int`, because mongosh stores a small whole number as an `int`. A Kotlin `Long` sent through the Java driver becomes a `long`.

An old import job once stored an amount as the text `"42.50"`. MongoDB took it with no error. A `$sum` over that one payment returned 0, because `$sum` skips a value that is not a number. Each report total is now wrong by 42.50, and nothing says so.

A validator is the fix. It is a `$jsonSchema` rule on the collection:

1. `validationLevel: "strict"` checks each insert and each update. On the test Mac, an insert with `status: "PENDING"` failed with `Document failed validation`, and the error named the field and the rule: `value was not found in enum`.
2. `strict` does not check the documents that are already there. The text amount stayed.
3. MongoDB 9.0 adds the level `constraint`. To switch it on, MongoDB scans the collection. On the test Mac, the switch failed with `Cannot upgrade validationLevel to 'constraint'` and named `pay-79999`. After a fix of that amount, the switch passed.

So "NoSQL means no schema" is half true. MongoDB checks no schema until you give it one. Then it checks each write, and with `constraint` each stored document too.

Next action: guess which statements of the box fail, then run it."""


def anatomy(wide):
    lab_ = ("Anatomy of the document pay-79999 with the BSON type of each field: _id string, merchantId string, status "
            "string, amountMinor string 42.50 where the rule wants int or long, createdAt date.")
    fields = [("_id", '"pay-79999"', "string"), ("status", '"SETTLED"', "string"),
              ("amountMinor", '"42.50"', "string, not int"), ("createdAt", "2026-11-06", "date")]
    if wide:
        s = Svg(700, 214, lab_)
        s.text(350, 20, "document pay-79999", "lbl")
        for i, (k, v, t) in enumerate(fields):
            y = 34 + i * 44
            acc = k == "amountMinor"
            s.card(123, y, 150, 34, k, "lilac", "lbl code")
            s.card(289, y, 150, 34, v, "acc" if acc else "stone", "lbl code")
            s.line(443, y + 17, 483, y + 17, "ln-b", True)
            s.text(493, y + 22, t, "cap" if acc else "cap mute", "start")
        return s.svg()
    s = Svg(340, 230, lab_)
    s.text(170, 18, "document pay-79999", "lbl")
    for i, (k, v, t) in enumerate(fields):
        y = 30 + i * 50
        acc = k == "amountMinor"
        s.card(10, y, 130, 40, k, "lilac", "lbl sm code")
        s.card(150, y, 180, 40, v, "acc" if acc else "stone", "lbl sm code", sub=t)
    return s.svg()


FIG1 = figure(
    "The stored type decides if a sum counts the amount",
    "The fields of pay-79999 and the BSON type that each one holds.",
    anatomy(True), anatomy(False),
    "On the test Mac, `$sum` of this amount returned 0, and the `constraint` switch named `pay-79999`.")

TRY1 = js("in mongosh, same session", """
// the BSON types of the amounts, counted
db.payments.aggregate([{ $group: { _id: { $type: "$amountMinor" }, n: { $sum: 1 } } }]).toArray()

// an old import job once stored an amount as text, and a sum skips it
db.payments.insertOne({ _id: "pay-79999", accountId: "A-1001", merchantId: "M-0042", status: "SETTLED", amountMinor: "42.50", currency: "EUR", createdAt: new Date("2026-11-06T12:00:00Z") })
db.payments.aggregate([{ $match: { _id: "pay-79999" } }, { $group: { _id: null, total: { $sum: "$amountMinor" } } }]).toArray()

// the rule from now on: whole-number amounts of at least 1, one of three statuses, a real date
const rule = { $jsonSchema: { bsonType: "object", required: ["accountId", "merchantId", "status", "amountMinor", "createdAt"],
  properties: { status: { enum: ["AUTHORIZED", "SETTLED", "FAILED"] },
                amountMinor: { bsonType: ["int", "long"], minimum: 1 },
                createdAt: { bsonType: "date" } } } }
db.runCommand({ collMod: "payments", validator: rule, validationLevel: "strict" }).ok

// strict checks each new write...
db.payments.insertOne({ _id: "pay-90001", accountId: "A-1001", merchantId: "M-0042", status: "PENDING", amountMinor: 4250, createdAt: new Date() })

// ...but not the documents that are there. constraint (new in 9.0) checks those too
db.runCommand({ collMod: "payments", prepareConstraintValidationLevel: true }).ok
db.runCommand({ collMod: "payments", validationLevel: "constraint", validationAction: "error" })
db.payments.updateOne({ _id: "pay-79999" }, { $set: { amountMinor: 4250 } }).modifiedCount
db.runCommand({ collMod: "payments", validationLevel: "constraint", validationAction: "error" }).ok
""")

EXP1 = """Output trimmed to the results:

```text
[ { _id: 'int', n: 1000 } ]
{ acknowledged: true, insertedId: 'pay-79999' }
[ { _id: null, total: 0 } ]
1
MongoServerError: Document failed validation
Additional information: {
  failingDocumentId: 'pay-90001',
  details: { ... propertyName: 'status', ... reason: 'value was not found in enum', consideredValue: 'PENDING' ... }
}
1
MongoServerError[Location12370902]: Cannot upgrade validationLevel to 'constraint': the collection contains documents
that do not satisfy the validator. First offending document _id: "pay-79999" ...
1
1
```

The text amount went in with no error and counted as 0. `strict` refused the PENDING payment. The switch to `constraint` found the old text amount, and after the fix it passed."""

# ------------------------------------------------------------------ part 3
S2 = """Read `explain("executionStats")` after each new query: the keys examined, the documents examined and the documents returned must be close.

The shop dashboard asks for the newest FAILED payments of shop M-0042. The lesson "Model the access patterns first" built an index for it: `{ merchantId: 1, status: 1, createdAt: -1 }`. An index is a sorted list of keys, and each key points to one document. The seed file defines a helper, `cost()`, that keeps four numbers of the report.

The plan is a chain of stages:

- `IXSCAN` walks a range of the index. `keysExamined` counts the keys.
- `FETCH` loads the document behind each key. `docsExamined` counts the documents.
- `COLLSCAN` reads each document of the collection. `SORT` sorts in memory.

On the test Mac, the query that asks only for `createdAt` gave `LIMIT > PROJECTION_COVERED > IXSCAN`: 5 keys, 0 documents, 5 results. It read no document, because the index holds each field that it returns. That is a covered query. Without the index, the same query gave `PROJECTION_SIMPLE > SORT > COLLSCAN`: 0 keys, 1,001 documents, 5 results.

An array gets one index entry for each element. The index on `refunds.refundId` is multikey, and the lookup of `ref-1` read 1 key and 1 document. Each write pays for each entry: a payment with 20 refunds changes 20 entries of that index.

A unique index has a trap. A document without the field is indexed as null, and a unique index allows one null. On the test Mac, `createIndex({ idempotencyKey: 1 }, { unique: true })` failed with `E11000 duplicate key error ... dup key: { idempotencyKey: null }`. With `partialFilterExpression`, it indexes only the documents that have a key. A second use of `idem-7f3a` then failed with E11000.

Next action: guess `docsExamined` before each `cost(...)` of the box."""


def fig2(wide):
    return bars([("No index: documents", 1001, "1,001", "stone"),
                 ("Index: keys", 5, "5", "sky"),
                 ("Index: documents", 0, "0", "sky")], 1001,
                "Bars: the query for the 5 newest FAILED payments of M-0042 read 1,001 documents with no index. With the "
                "index it read 5 keys and 0 documents.", 0, wide=wide)


FIG2 = figure(
    "With the index, 5 results cost 5 keys and no document",
    "What one query read to return 5 payments, as `cost()` reports it.",
    fig2(True), fig2(False),
    "From the box below on the test Mac, 1,001 payments in the collection.")

TRY2 = js("in mongosh, same session", """
// the index of the shop dashboard, then a query that asks only for fields of the index
db.payments.createIndex({ merchantId: 1, status: 1, createdAt: -1 })
cost(db.payments.find({ merchantId: "M-0042", status: "FAILED" }, { _id: 0, createdAt: 1 }).sort({ createdAt: -1 }).limit(5))

// the same query without the index: drop it, run again, put it back
db.payments.dropIndex("merchantId_1_status_1_createdAt_-1")
cost(db.payments.find({ merchantId: "M-0042", status: "FAILED" }, { _id: 0, createdAt: 1 }).sort({ createdAt: -1 }).limit(5))
db.payments.createIndex({ merchantId: 1, status: 1, createdAt: -1 })

// refunds sit in an array: one index entry for each refund
db.payments.createIndex({ "refunds.refundId": 1 })
cost(db.payments.find({ "refunds.refundId": "ref-1" }))

// an idempotency key may be used one time: index only the payments that have one
db.payments.createIndex({ idempotencyKey: 1 }, { unique: true })
db.payments.createIndex({ idempotencyKey: 1 }, { unique: true, partialFilterExpression: { idempotencyKey: { $type: "string" } } })
db.payments.updateOne({ _id: "pay-81004" }, { $set: { idempotencyKey: "idem-7f3a" } }).modifiedCount
db.payments.updateOne({ _id: "pay-81005" }, { $set: { idempotencyKey: "idem-7f3a" } })
""")

EXP2 = """Output trimmed to the results:

```text
merchantId_1_status_1_createdAt_-1
{ plan: 'LIMIT > PROJECTION_COVERED > IXSCAN', returned: 5, keysExamined: 5, docsExamined: 0 }
{ plan: 'PROJECTION_SIMPLE > SORT > COLLSCAN', returned: 5, keysExamined: 0, docsExamined: 1001 }
merchantId_1_status_1_createdAt_-1
refunds.refundId_1
{ plan: 'FETCH > IXSCAN', returned: 1, keysExamined: 1, docsExamined: 1 }
MongoServerError[DuplicateKey]: Index build failed: ... E11000 duplicate key error collection: sfz.payments index: idempotencyKey_1 dup key: { idempotencyKey: null }
idempotencyKey_1
1
MongoServerError: Plan executor error during update :: caused by :: E11000 duplicate key error collection: sfz.payments index: idempotencyKey_1 dup key: { idempotencyKey: "idem-7f3a" }
```

The collection holds 1,001 payments: the seed and pay-79999."""

# ------------------------------------------------------------------ part 4
S3 = """Total a day of one shop with an aggregation pipeline. It is a list of stages, and each stage takes documents in and passes documents on, in the written order.

The finance team wants the day of shop M-0042: the payments for each status, the total and the largest amount. In SQL that is a `GROUP BY`. The stages map to SQL:

- `$match` keeps the matching documents, as `WHERE` does.
- `$group` is `GROUP BY`. Its `_id` is the key, and `$sum` and `$max` give the totals.
- `$sort` is `ORDER BY`, `$project` picks fields, and `$limit` stops early.
- `$unwind` makes one document for each element of an array. `$lookup` joins another collection.

Order matters, because each stage sees only what the stage before it passed on. Put `$match` first, and the query planner can use an index for it. On the test Mac, the plan was `GROUP > FETCH > IXSCAN`: 202 keys and 200 documents for the 200 payments of M-0042, and 2 result documents. The index of the dashboard served the match on `merchantId`, and stepped over the `status` part of its keys: two more keys.

The result was 29 FAILED payments for 155,317 and 171 SETTLED payments for 892,617, in cents. The pay-79999 of the box before is from the day before, so the `$match` left it out.

`$group` and `$sort` block: they must see each document before they pass one on, so they hold them in memory. The MongoDB docs give each stage 100 MB, and then it writes temporary files to disk. So a report over a year must `$match` the smallest slice that it can, as early as it can.

Use `$lookup` for a report that runs now and then. If a busy screen joins on each read, the document has the wrong shape. Embed the data, or copy the few fields that the screen needs.

Next action: guess how many documents the pipeline reads, then run the box."""


def fig3(wide):
    return flow("Flow in four stages: 1,001 payments in the collection; $match through the index keeps the 200 payments "
                "of M-0042 on 7 November; $group by status gives 2 documents; $sort gives the 2 documents in order.",
                [(("collection", "collection"), ("1,001 payments", "1,001 payments"), "lilac"),
                 (("$match, index", "$match through the index"), ("200 documents", "200 documents of M-0042"), "acc"),
                 (("$group status", "$group by status"), ("2 documents", "FAILED and SETTLED"), "mint"),
                 (("$sort", "$sort by _id"), ("2 documents", "2 documents in order"), "mint")], wide=wide)


FIG3 = figure(
    "The $match at the front keeps 200 of 1,001 payments, through the index",
    "The documents that each stage of the daily pipeline passes on, from left to right.",
    fig3(True), fig3(False),
    "Counts from `explain(\"executionStats\")` in the box below on the test Mac: 202 keys, 200 documents.")

TRY3 = js("in mongosh, same session", """
// the day of M-0042, by status: WHERE, then GROUP BY, then ORDER BY
const daily = [
  { $match: { merchantId: "M-0042", createdAt: { $gte: ISODate("2026-11-07T00:00:00Z"), $lt: ISODate("2026-11-08T00:00:00Z") } } },
  { $group: { _id: "$status", payments: { $sum: 1 }, amountMinor: { $sum: "$amountMinor" }, largest: { $max: "$amountMinor" } } },
  { $sort: { _id: 1 } }
]
db.payments.aggregate(daily)

// what did it read? the first stage gives the $match to the query planner
const c = db.payments.explain("executionStats").aggregate(daily).stages[0].$cursor
const chain = (s) => s ? [s.stage, ...chain(s.inputStage)] : []
({ plan: chain(c.queryPlanner.winningPlan.queryPlan).join(" > "), keysExamined: c.executionStats.totalKeysExamined, docsExamined: c.executionStats.totalDocsExamined })
""")

EXP3 = """```text
[
  { _id: 'FAILED', payments: 29, amountMinor: 155317, largest: 9913 },
  { _id: 'SETTLED', payments: 171, amountMinor: 892617, largest: 9868 }
]
{ plan: 'GROUP > FETCH > IXSCAN', keysExamined: 202, docsExamined: 200 }
```

29 + 171 = 200: each fifth payment of the seed is a payment of M-0042. Stop MongoDB when you are done: `docker compose -f env/mongo.yml down -v`."""

# ------------------------------------------------------------------ part 5
S4 = """PostgreSQL stores the same document in a `jsonb` column, and one guarded `UPDATE` keeps the refund rule. Choose the product by what sits around the document.

The lesson "JSONB, upserts and MERGE" showed the column type. Store each payment as one row of `payment_doc(id text PRIMARY KEY, doc jsonb NOT NULL)`, with the refunds inside `doc`. `jsonb_set` replaces one value inside the document, and `||` adds the new refund to the array. The `WHERE` clause holds the rule.

On the test Mac, the first refund of 6000 gave `UPDATE 1`, and the second gave `UPDATE 0`: the same result as `modifiedCount`. In a race, the second `UPDATE` waits for the row lock of the first. In a run with two sessions, it waited 2.0 seconds, until the first session committed. Then PostgreSQL checked its `WHERE` again on the new row, and it gave `UPDATE 0`.

The validator maps to a `CHECK` constraint on the part of the document that you name:

1. `ADD CONSTRAINT ... CHECK (jsonb_typeof(doc->'amountMinor') = 'number')` scans the table. With the text amount in a row, it failed with `violated by some row`, as `constraint` does in MongoDB.
2. With `NOT VALID`, it checks only new writes, as `strict` does. The next text amount failed.
3. After a fix of the old row, `VALIDATE CONSTRAINT` passed.

The difference is the product around the document. PostgreSQL has joins, a cost-based planner and transactions over any rows. So the document can sit next to the ledger. Its GIN index answers containment (`@>`), not ranges or order, so the fields that you sort by stay in plain columns. MongoDB indexes paths inside the document in sorted order, caps a document at 16 MB, and splits a collection across machines by itself.

If the documents live next to relational data, a `jsonb` column in the database that you run is usually the better choice. Choose MongoDB when the documents are the system, at a size or a write rate that needs sharding.

Next action: guess the two `UPDATE` counts and the failing statements, then run the box."""

TRY4 = {"lang": "postgresql", "title": "psql, database course", "src": """-- one payment per row, refunds inside the document
CREATE TEMP TABLE payment_doc (id text PRIMARY KEY, doc jsonb NOT NULL);
INSERT INTO payment_doc VALUES
  ('pay-81002', '{"status": "SETTLED", "amountMinor": 6837, "refundedMinor": 0, "refunds": []}');

-- the guarded refund: checked and applied to one row in one statement
PREPARE refund(text, bigint) AS
UPDATE payment_doc
   SET doc = jsonb_set(
               jsonb_set(doc, '{refundedMinor}', to_jsonb((doc->>'refundedMinor')::bigint + $2)),
               '{refunds}', doc->'refunds' || jsonb_build_object('refundId', $1, 'amountMinor', $2))
 WHERE id = 'pay-81002'
   AND doc->>'status' = 'SETTLED'
   AND (doc->>'refundedMinor')::bigint + $2 <= (doc->>'amountMinor')::bigint;
EXECUTE refund('ref-1', 6000);
EXECUTE refund('ref-2', 6000);
SELECT doc->'refundedMinor' AS refunded, jsonb_array_length(doc->'refunds') AS refunds FROM payment_doc;

-- an old import left a text amount behind
INSERT INTO payment_doc VALUES ('pay-79999', '{"status": "SETTLED", "amountMinor": "42.50", "refundedMinor": 0, "refunds": []}');

-- check each row, like the constraint level of MongoDB 9.0
ALTER TABLE payment_doc ADD CONSTRAINT amount_is_number CHECK (jsonb_typeof(doc->'amountMinor') = 'number');
-- new writes only, like strict
ALTER TABLE payment_doc ADD CONSTRAINT amount_is_number CHECK (jsonb_typeof(doc->'amountMinor') = 'number') NOT VALID;
INSERT INTO payment_doc VALUES ('pay-90001', '{"status": "SETTLED", "amountMinor": "99.00", "refundedMinor": 0, "refunds": []}');
-- fix the old row, then check each row
UPDATE payment_doc SET doc = jsonb_set(doc, '{amountMinor}', '4250') WHERE id = 'pay-79999';
ALTER TABLE payment_doc VALIDATE CONSTRAINT amount_is_number;
"""}

EXP4 = """```text
CREATE TABLE
INSERT 0 1
PREPARE
UPDATE 1
UPDATE 0
 refunded | refunds
----------+---------
 6000     |       1
(1 row)

INSERT 0 1
ERROR:  check constraint "amount_is_number" of relation "payment_doc" is violated by some row
ALTER TABLE
ERROR:  new row for relation "payment_doc" violates check constraint "amount_is_number"
DETAIL:  Failing row contains (pay-90001, {"status": "SETTLED", "refunds": [], "amountMinor": "99.00", "re...).
UPDATE 1
ALTER TABLE
```

The keys of the failing row come back in another order than you wrote them: `jsonb` stores keys in its own order."""

# ------------------------------------------------------------------ part 6
S5 = """Keep payments at the write concern `w: "majority"`. A write that only the old primary had is rolled back after a failover, and the client that got "OK" is never told.

In real use, MongoDB runs as a replica set: three servers, the members, each with a copy. One member, the primary, takes each write and records it in its oplog, the notebook of the set. The secondaries copy the oplog and replay it. Cassandra, in the lesson "Wide-column stores with Cassandra", lets each replica take writes. Here, one copy decides the order.

On the test Mac, `rs.conf()` gave `electionTimeoutMillis` 10000. When the secondaries hear nothing from the primary for 10 seconds, one calls an election. It needs the votes of a majority, 2 of 3.

The write concern says when the client hears "OK". `w: 1` answers when the primary has the write. `w: "majority"` waits for a majority of members. `getDefaultRWConcern` on the test Mac gave `w: 'majority'`.

The box cuts mongo1, the primary, off the network and writes to it at once:

1. `pay-81723` with `w: 1` returned `acknowledged: true`.
2. `pay-81724` with `w: "majority", wtimeout: 5000` failed with `waiting for replication timed out`.
3. Within 15 seconds, mongo3 was primary, and mongo1 said `isWritablePrimary: false`.
4. After the cut healed, the collection held only `pay-81701` and `pay-81730`. Both acknowledged writes of mongo1 were in a rollback file under `/data/db/rollback`.

So the client of pay-81723 heard "OK", and the payment is gone. The "failed" pay-81724 is gone too, but a `wtimeout` error does not undo a write. A write that reached a majority before the failover can survive. Treat a `wtimeout` as "unknown", and check before a retry.

Next action: say which of the four payments are left at the end, then run the box."""


def fig5(wide):
    return sequence(
        "Sequence with three parties: the client writes pay-81723 with w 1 to mongo1, which is cut off, and mongo1 replies "
        "acknowledged. mongo2 and mongo3 elect mongo3, and the client writes pay-81730 to them. When mongo1 rejoins, it "
        "rolls back pay-81723 to a file.",
        [("Client", "sky"), (("mongo1, cut off", "mongo1"), "lilac"), (("mongo2, mongo3", "mongo2, 3"), "lilac")],
        [("call", 0, 1, ("pay-81723, w: 1", "w: 1")), ("reply", 1, 0, ("acknowledged: true", "OK")),
         ("note", 2, ("election: mongo3 primary", "mongo3 primary"), "stone"),
         ("call", 0, 2, ("pay-81730, majority", "pay-81730")), ("reply", 2, 0, ("acknowledged: true", "OK")),
         ("note", 1, ("pay-81723 rolled back", "rolled back"), "acc", ("to /data/db/rollback", "to a file"))], wide=wide)


FIG5 = figure(
    "The primary that was cut off said OK, and then it rolled the write back",
    "The writes of the failover box, from the top to the bottom.",
    fig5(True), fig5(False),
    "From the box below on the test Mac, MongoDB 9.0.9. In the run of the old lesson, mongo2 won the election.")

TRY5 = {"lang": "bash", "title": "from the labs folder", "src": """docker compose -f env/mongo-rs.yml up -d --wait

# 1. a payment that each member gets: w:"majority"
docker compose -f env/mongo-rs.yml exec mongo1 mongosh sfz --quiet --eval 'db.payments.insertOne({_id: "pay-81701", amountMinor: 18000}, {writeConcern: {w: "majority"}})'

# 2. cut mongo1 off, then at once write to it: one w:1 write, one w:"majority" write
docker network disconnect sfz-mongo-rs_default sfz-mongo-rs-mongo1-1
docker compose -f env/mongo-rs.yml exec mongo1 mongosh sfz --quiet --eval 'db.payments.insertOne({_id: "pay-81723", amountMinor: 2500}, {writeConcern: {w: 1}})'
docker compose -f env/mongo-rs.yml exec mongo1 mongosh sfz --quiet --eval 'db.payments.insertOne({_id: "pay-81724", amountMinor: 1200}, {writeConcern: {w: "majority", wtimeout: 5000}})'

# 3. wait for the election, look from both sides, write to the new primary
sleep 15
docker compose -f env/mongo-rs.yml exec mongo2 mongosh --quiet --eval 'rs.status().members.map(m => m.name + " " + m.stateStr).join("\\n")'
docker compose -f env/mongo-rs.yml exec mongo1 mongosh --quiet --eval 'const h = db.hello(); ({isWritablePrimary: h.isWritablePrimary, primary: h.primary})'
docker compose -f env/mongo-rs.yml exec mongo2 mongosh "mongodb://mongo2:27017,mongo3:27017/sfz?replicaSet=rs0" --quiet --eval 'db.payments.insertOne({_id: "pay-81730", amountMinor: 4250}, {writeConcern: {w: "majority"}})'

# 4. heal the cut, give mongo1 time to rejoin, then see what is left
docker network connect --alias mongo1 sfz-mongo-rs_default sfz-mongo-rs-mongo1-1
sleep 25
docker compose -f env/mongo-rs.yml exec mongo1 mongosh --quiet --eval 'rs.status().members.map(m => m.name + " " + m.stateStr).join("\\n")'
docker compose -f env/mongo-rs.yml exec mongo1 mongosh "mongodb://mongo1:27017,mongo2:27017,mongo3:27017/sfz?replicaSet=rs0" --quiet --eval 'db.payments.find().toArray()'
docker compose -f env/mongo-rs.yml exec mongo1 bash -c 'ls -R /data/db/rollback; bsondump --quiet /data/db/rollback/*-*/removed.*.bson'

docker compose -f env/mongo-rs.yml down -v
"""}

EXP5 = """```text
{ acknowledged: true, insertedId: 'pay-81701' }
{ acknowledged: true, insertedId: 'pay-81723' }
MongoWriteConcernError: waiting for replication timed out

mongo1:27017 (not reachable/healthy)
mongo2:27017 SECONDARY
mongo3:27017 PRIMARY
{ isWritablePrimary: false, primary: undefined }
{ acknowledged: true, insertedId: 'pay-81730' }

mongo1:27017 PRIMARY
mongo2:27017 SECONDARY
mongo3:27017 SECONDARY
[
  { _id: 'pay-81701', amountMinor: 18000 },
  { _id: 'pay-81730', amountMinor: 4250 }
]
/data/db/rollback:
a941d19e-45ce-4466-8fa7-354d47d6fa9e
local.oplog.rs
...
{"_id":"pay-81723","amountMinor":{"$numberInt":"2500"}}
{"_id":"pay-81724","amountMinor":{"$numberInt":"1200"}}
```

mongo2 or mongo3 can win the election. The folder name is the id of the collection, and it is different on your machine. mongo1 is primary again at the end, because `env/mongo-rs.yml` gives it priority 2. The full run took 83 seconds on the test Mac."""

L = {
 "id": "model-06",
 "format": 2,
 "title": "Document stores with MongoDB",
 "minutes": 70,
 "goal": "By the end, you can shape a payment as one MongoDB document and change it safely with one write. You can read explain(), write a pipeline, compare the document with jsonb in PostgreSQL, and say which writes survive a failover.",
 "before": [
  {"id": "model-02", "idea": "MongoDB embeds what the app reads together and keeps small, and an index follows the access pattern: exact matches, then the sort, then ranges."},
  {"id": "model-05", "idea": "A plain Cassandra write is an upsert with no read first, so a rule over two values needs a lightweight transaction."}
 ],
 "warmup": {
  "q": "Payment pay-81002 is for 68.37 and holds its refunds in an array. Two guarded `updateOne` calls each try to refund 60.00. What do the two `modifiedCount` values show?",
  "options": ["1 and 1, because MongoDB has no transaction here",
              "1, then an error about a write conflict",
              "1 and 0, with no error",
              "0 and 0, because the two writes block each other"],
  "answer": 2,
  "why": "On the test Mac, the first refund returned `modifiedCount` 1 and the second returned 0. One update checks its filter and changes one document in one atomic step, so the second filter no longer matched."
 },
 "sections": [
  {"h": "A document holds one payment and everything read with it", "body": S0, "figure": FIG0,
   "refs": [{"title": "MongoDB: data modeling, embedded and referenced data", "url": MDB + "data-modeling/", "kind": "docs"}],
   "try": {"title": "Refund one payment from two tills", "minutes": 4,
    "steps": ["From the `labs` folder, start MongoDB 9.0: `docker compose -f env/mongo.yml up -d --wait`. On the test Mac it took 6 seconds.",
              "Open mongosh: `docker compose -f env/mongo.yml exec mongo mongosh sfz`.",
              "Paste the box. Keep the prompt open for the next three boxes."],
    "code": TRY0, "expect": EXP0}},
  {"h": "Types and the validator: the schema that you give MongoDB", "body": S1, "figure": FIG1,
   "refs": [{"title": "MongoDB: specify a validation level (strict, moderate, constraint)", "url": MDB + "core/schema-validation/specify-validation-level/", "kind": "docs"}],
   "try": {"title": "Trip the validator on an old text amount", "minutes": 4,
    "steps": ["In the same mongosh session, paste the box one statement at a time.",
              "Before each statement, say if it fails.",
              "Read the error of the `constraint` switch: it names the bad document."],
    "code": TRY1, "expect": EXP1}},
  {"h": "An index is a sorted list of keys, and explain() shows what it did", "body": S2, "figure": FIG2,
   "refs": [{"title": "MongoDB: explain results", "url": MDB + "reference/explain-results/", "kind": "docs"}],
   "try": {"title": "A covered query, a multikey index and a unique key", "minutes": 4,
    "steps": ["In the same session, run the box one statement at a time.",
              "Before each `cost(...)`, guess `docsExamined`.",
              "Before the last update, guess what occurs."],
    "code": TRY2, "expect": EXP2}},
  {"h": "Adding up a shop's day: the aggregation pipeline", "body": S3, "figure": FIG3,
   "refs": [{"title": "MongoDB: aggregation pipeline (limits, $match first)", "url": MDB + "core/aggregation-pipeline/", "kind": "docs"}],
   "try": {"title": "Group the day of a shop and read the plan", "minutes": 3,
    "steps": ["In the same session, run the box.",
              "Before the `explain`, guess how many documents the pipeline reads for 2 results.",
              "Stop MongoDB: `docker compose -f env/mongo.yml down -v`."],
    "code": TRY3, "expect": EXP3}},
  {"h": "The same document in PostgreSQL: a jsonb column", "body": S4,
   "no_figure": "The part compares properties of two products: a list. The guarded update is code, in the box, and the compare of the page shows the SQL and the pipeline side by side.",
   "refs": [{"title": "PostgreSQL 18: JSON types (jsonb, containment, GIN)", "url": PG + "datatype-json.html", "kind": "docs"},
            {"title": "PostgreSQL 18: ALTER TABLE (NOT VALID, VALIDATE CONSTRAINT)", "url": PG + "sql-altertable.html", "kind": "docs"}],
   "try": {"title": "Refund a jsonb document, then validate it", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL 18: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz -d course`.",
              "Paste the box. It uses a temporary table, which goes away when you quit.",
              "Quit with `\\q`, and stop PostgreSQL: `docker compose -f env/postgres.yml down -v`."],
    "code": TRY4, "expect": EXP4}},
  {"h": "When the main server fails: replica sets and which writes survive", "body": S5, "figure": FIG5,
   "refs": [{"title": "MongoDB: rollbacks during replica set failover", "url": MDB + "core/replica-set-rollbacks/", "kind": "docs"},
            {"title": "MongoDB: write concern", "url": MDB + "reference/write-concern/", "kind": "docs"}],
   "try": {"title": "Lose an acknowledged write in a failover", "minutes": 6,
    "steps": ["Make sure that `env/mongo.yml` is down. The set needs about 1.5 GB of Docker memory.",
              "Run the commands of the box in order. Step 2 must run within 10 seconds of the disconnect.",
              "Read the rollback file: it holds the payments that the collection lost."],
    "code": TRY5, "expect": EXP5}}
 ],
 "analogy": "Anna and Ben refund at two tills, and the refunds are written on the paper receipt itself, with a total at the bottom. To write, a cashier must hold the receipt, so the second cashier sees the new total and stops. Loose refund slips in a separate box are the referenced shape: each cashier checks the box, and both drop a slip in. The picture breaks on copies. A receipt is one paper, and a replica set keeps three copies, where a copy that missed a write can win the next election.",
 "in_your_world": "You meet the document shape in each service that stores an order, a cart or a payment with its lines. Check the write concern in the connection string of your services: `w=1` is a reason to ask why. Run `explain(\"executionStats\")` on the five most frequent queries, and compare keys, documents and results. Before you add a validator to an old collection, try the `constraint` switch: its error names the first bad document.",
 "mistake": "The usual mistake is a read, a check in the app, and then a write: two refunds read the same total, and both pass. Put the check into the filter of one `updateOne` on one document, and read `modifiedCount`. A 0 means that the rule refused the change.",
 "compare": {
  "title": "The day of one shop: SQL and the aggregation pipeline",
  "a": {"label": "SQL (PostgreSQL)", "lang": "sql",
        "src": "SELECT status,\n       COUNT(*)          AS payments,\n       SUM(amount_minor) AS amount_minor,\n       MAX(amount_minor) AS largest\nFROM payment\nWHERE merchant_id = 'M-0042'\n  AND created_at >= TIMESTAMP '2026-11-07 00:00:00'\n  AND created_at <  TIMESTAMP '2026-11-08 00:00:00'\nGROUP BY status\nORDER BY status;"},
  "b": {"label": "MongoDB aggregation", "lang": "javascript",
        "src": "db.payments.aggregate([\n  { $match: { merchantId: \"M-0042\",                       // WHERE\n              createdAt: { $gte: ISODate(\"2026-11-07T00:00:00Z\"),\n                           $lt:  ISODate(\"2026-11-08T00:00:00Z\") } } },\n  { $group: { _id: \"$status\",                              // GROUP BY\n              payments:    { $sum: 1 },                     // COUNT(*)\n              amountMinor: { $sum: \"$amountMinor\" },        // SUM\n              largest:     { $max: \"$amountMinor\" } } },    // MAX\n  { $sort: { _id: 1 } }                                    // ORDER BY\n])"},
  "note": "The two say the same thing, and both use an index for the `WHERE` part. SQL lets the planner choose when to filter, group and sort. A pipeline runs its stages in the order that you write them, so `$match` goes first. A pipeline also passes documents, so `$group` can build arrays with `$push`."
 },
 "worked": {
  "title": "Shape the payment document and its indexes from the access patterns",
  "steps": [
   {"say": "Start from the access patterns of the lesson \"Model the access patterns first\", and mark which document or index answers each one.", "lang": "text",
    "code": "AP2  payment by id                payments._id\nAP3  shop + status, newest        index { merchantId: 1, status: 1, createdAt: -1 }\nAP4  idempotency key used once    unique partial index on idempotencyKey\nAP6  refunds of a payment         embedded in the payment (a few)"},
   {"say": "Write one payment the way it is stored. Amounts are 64-bit whole numbers in cents, times are dates, and the refunds are inside, next to their total.", "lang": "javascript",
    "code": "{\n  _id: \"pay-81723\", accountId: \"A-1001\", merchantId: \"M-0042\",\n  status: \"SETTLED\", amountMinor: NumberLong(4250), currency: \"EUR\",\n  createdAt: ISODate(\"2026-11-07T09:00:00Z\"), idempotencyKey: \"idem-7f3a\",\n  refundedMinor: NumberLong(1250),\n  refunds: [ { refundId: \"ref-1\", amountMinor: NumberLong(1250), at: ISODate(\"2026-11-07T10:02:00Z\") } ]\n}"},
   {"say": "Make the shape a rule. The validator fixes the types and caps the array at 20 refunds, which keeps the embedded array small.", "lang": "javascript",
    "code": "db.createCollection(\"payments\", { validator: { $jsonSchema: {\n  bsonType: \"object\",\n  required: [\"accountId\", \"merchantId\", \"status\", \"amountMinor\", \"createdAt\", \"refundedMinor\", \"refunds\"],\n  properties: {\n    status:        { enum: [\"AUTHORIZED\", \"SETTLED\", \"FAILED\"] },\n    amountMinor:   { bsonType: \"long\", minimum: 1 },\n    refundedMinor: { bsonType: \"long\", minimum: 0 },\n    refunds:       { bsonType: \"array\", maxItems: 20 } } } } })"},
   {"say": "Create one index for each question that `_id` does not answer, and no other. Each index is one more sorted list that each write changes.", "lang": "javascript",
    "code": "db.payments.createIndex({ merchantId: 1, status: 1, createdAt: -1 })   // AP3\ndb.payments.createIndex({ idempotencyKey: 1 },                           // AP4\n  { unique: true, partialFilterExpression: { idempotencyKey: { $type: \"string\" } } })\ndb.payments.createIndex({ \"refunds.refundId\": 1 })                       // a refund id finds its payment"}
  ]
 },
 "lab": {
  "title": "Store payments as documents: embed, guard, index, aggregate",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/model/l06/PaymentDocs.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.model.l06.*'",
  "steps": [
   "Start Docker, and run the tests from the `labs` folder. Testcontainers starts one `mongo:9.0` container. On the test Mac, the test class stopped in its setup with `NotImplementedError` from `toDocument`.",
   "Read `PaymentDocs.kt`. The schema and `createCollection` are given. Each test writes into a collection with that validator.",
   "Write `toDocument` first, because each test loads its data with it. Run the tests: the first two check the BSON types and the validator.",
   "Write `addRefund` as one `updateOne` with a guarded filter. The race test sends twenty refunds at one payment of 10,000 and expects ten to win.",
   "Write `createIndexes`, `recentByMerchantStatus` and `dailyTotalsPipeline`. The tests run `explain()` and want an `IXSCAN`, no `SORT`, and 5 keys and 5 documents for 5 results."
  ],
  "hints": [
   "A Kotlin `Long` becomes a BSON `long`, and `Date.from(instant)` becomes a BSON date. The refunds are `p.refunds.map(::refundDocument)`.",
   "The guard compares two fields of one document, so it needs `Filters.expr` with `$lte` and `$add`. Return `modifiedCount == 1L`.",
   "`Indexes.compoundIndex(Indexes.ascending(\"merchantId\", \"status\"), Indexes.descending(\"createdAt\"))`, with `IndexOptions().name(AP3_INDEX)`."
  ],
  "done_when": "All 9 tests in `PaymentDocsTest` pass."
 },
 "drill": {
  "title": "The guarded refund and the write concerns",
  "minutes": 5,
  "prompt": "Close the lesson. Write the mongosh `updateOne` that adds a refund `ref-2` of 1,250 to pay-81723. It applies only to a SETTLED payment, within its amount. Then write what `w: 1` and `w: \"majority\"` promise, and what occurs to each in a failover.",
  "answer": {"lang": "javascript",
   "src": "db.payments.updateOne(\n  { _id: \"pay-81723\", status: \"SETTLED\",\n    $expr: { $lte: [{ $add: [\"$refundedMinor\", 1250] }, \"$amountMinor\"] } },   // the guard\n  { $push: { refunds: { refundId: \"ref-2\", amountMinor: NumberLong(1250), at: new Date() } },\n    $inc:  { refundedMinor: NumberLong(1250) } })                                // one document: atomic\n// modifiedCount 1: applied. 0: not settled, or too much.\n\n// w: 1          the primary has it. Primary cut off: rolled back when it rejoins, client not told.\n// w: \"majority\" 2 of 3 members have it. A new primary has it too: it survives.\n// wtimeout      an error, but the write is not undone: treat it as unknown."}
 },
 "recap": [
  "Embed what changes together, and one guarded `updateOne` checks the rule and writes the change in one atomic step.",
  "Each document keeps the BSON type of its writer, and a `$jsonSchema` validator refuses new bad writes or, with `constraint`, each bad document.",
  "An index is a sorted list of keys, and `explain()` must show keys, documents and results close together.",
  "A pipeline runs its stages in order, so a `$match` at the front can use an index and keep the rest of the work small.",
  "A `jsonb` row with a guarded `UPDATE` keeps the same rule in PostgreSQL, next to joins and transactions.",
  "In a replica set, a `w: 1` write on a primary that is cut off can be rolled back, so payments use `w: \"majority\"`."
 ],
 "quiz": [
  {"q": "Two staff members refund the last 10.00 of a payment at the same moment, each with the guarded `updateOne` of this lesson. What occurs?",
   "options": ["Both refunds apply, because there is no transaction",
               "MongoDB reports a write conflict, and both fail",
               "One applies, and the filter of the other no longer matches",
               "The second waits for a lock, then applies too"],
   "answer": 2,
   "why": "MongoDB checks the filter and applies the update to one document as one step. After the first refund, the guard is false, so the second returns `modifiedCount` 0. The lab race test sends twenty at once and expects ten wins."},
  {"q": "`explain(\"executionStats\")` on a query that returns 5 payments shows `keysExamined: 4800, docsExamined: 4800`. What does it tell you?",
   "options": ["The query is fine, because it used an index",
               "An index served part of the filter, and MongoDB checked 4,800 documents to keep 5",
               "The collection needs a compaction",
               "MongoDB counted each document two times"],
   "answer": 1,
   "why": "Keys, documents and results must be close. Here an index matched only a part of the filter, for example `merchantId`. Extend or reorder the index: exact matches first, then the sort, then ranges."},
  {"q": "`createIndex({ idempotencyKey: 1 }, { unique: true })` fails with E11000 on `{ idempotencyKey: null }`. No payment has a key yet. Why?",
   "options": ["Each payment without the field is indexed as null, and a unique index allows one null",
               "A unique index cannot be built on a collection with documents",
               "Two keys are the same",
               "The field name is reserved"],
   "answer": 0,
   "why": "On the test Mac, the build failed on `{ idempotencyKey: null }`: a missing field is indexed as null, so 1,001 payments share the key null. A `partialFilterExpression` with `$type: \"string\"` indexes only the payments that have a key."},
  {"q": "A primary is cut off. Before it steps down, it answers OK to one `w: 1` insert. The other two elect a new primary, and the old one rejoins. Where is the insert?",
   "options": ["In the collection, because the client got OK",
               "In the oplog of the new primary",
               "Nowhere, because MongoDB refuses a write on a member that is cut off",
               "In a rollback file on the old primary, and not in the collection"],
   "answer": 3,
   "why": "On the test Mac, pay-81723 got `acknowledged: true` and then was only in `/data/db/rollback` after the cut healed. No member of the majority had it, so the new primary never had it."},
  {"q": "A Cassandra table and a MongoDB collection each get two plain writes of one key, with no condition. Which earlier fact explains the result in Cassandra?",
   "options": ["Cassandra keeps both values for the app",
               "Each write is an upsert with a timestamp, and the later timestamp wins",
               "Cassandra refuses the second write with a duplicate-key error",
               "Cassandra applies the first write and drops the second"],
   "answer": 1,
   "why": "The lesson \"Wide-column stores with Cassandra\" showed it: two plain inserts of `idem-c400` both returned with no error, and a read gave the second value. MongoDB with a unique index refuses the second insert with E11000.",
   "from": "model-05"}
 ],
 "terms": [
  {"term": "Document", "plain": "One record shaped like JSON, stored as BSON, with a unique `_id` in its collection. At most 16 MB."},
  {"term": "Embedding", "plain": "Keeping related data, such as refunds, inside the document that the app reads with it."},
  {"term": "Validator", "plain": "A `$jsonSchema` rule on a collection that MongoDB checks on writes, and with `constraint` on each stored document."},
  {"term": "Covered query", "plain": "A query that the index answers alone: `PROJECTION_COVERED`, and 0 documents examined."},
  {"term": "Multikey index", "plain": "An index on an array field, with one entry for each element."},
  {"term": "Aggregation pipeline", "plain": "A list of stages that each take documents and pass documents on, in the written order."},
  {"term": "Replica set", "plain": "Three or more members with a copy each. One primary takes the writes; the secondaries copy its oplog."},
  {"term": "Write concern", "plain": "When the client hears OK: `w: 1` after the primary, `w: \"majority\"` after a majority of members."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to read the refunds, check the total in Kotlin, and insert the new refund in a `refunds` collection. The writes use `w: 1` \"for speed\". Explain the two risks and what you suggest.",
  "answer": "The read and the write are two steps on two documents, so two refunds can both read the old total and both pass. I suggest to embed the refunds in the payment and to write one `updateOne` whose filter holds the rule and whose update pushes the refund and raises the total. One write to one document is atomic, so the second refund gets `modifiedCount` 0. With `w: 1`, a primary that is cut off still says OK, and when it rejoins it rolls the write back to a file. The client is not told. On the test Mac, that took a payment out of the collection. I suggest to keep the default `w: \"majority\"`, and to treat a `wtimeout` as unknown and check before a retry."
 },
 "deeper": {
  "minutes": 10,
  "body": "Multi-document transactions exist in MongoDB, for the case where two documents must change together, such as a transfer between two accounts. The lesson \"Transactions in NoSQL\" runs one.\n\nA change stream gives each change of a collection to a program, in order, from the oplog. It needs a replica set, which is why `env/mongo.yml` runs one member as the set `rs0`.\n\nThe lesson \"Running MongoDB: replica sets, sharding and the balancer\" sets up a sharded cluster and shows how the balancer moves data between shards."
 },
 "sources": [
  {"title": "MongoDB manual: specify a validation level", "url": MDB + "core/schema-validation/specify-validation-level/"},
  {"title": "MongoDB manual: explain results", "url": MDB + "reference/explain-results/"},
  {"title": "MongoDB manual: aggregation pipeline", "url": MDB + "core/aggregation-pipeline/"},
  {"title": "MongoDB manual: rollbacks during replica set failover", "url": MDB + "core/replica-set-rollbacks/"},
  {"title": "MongoDB manual: write concern", "url": MDB + "reference/write-concern/"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/model06_stage.py)
from model06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print("wrote", out)
