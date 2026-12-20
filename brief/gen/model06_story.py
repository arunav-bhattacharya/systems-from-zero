#!/usr/bin/env python3
"""The story video of model-06, "Document stores with MongoDB": writes content/story/model-06.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/model06_stage.py): the same bakery counter,
the same people and the same objects, and it plays alone.

The plan:
- The place: the counter of a bakery that uses your payment service. A customer paid 68.37 and brings most of it back.
- The people: Anna and Ben, at two tills. They share one paper receipt and one pen (the course picture for a shared value and its lock).
- The stake: Anna and Ben each refund 60.00 in the same second, and the bakery refunds 120.00 on a payment of 68.37.
- Steps 1 to 4 (part 1): one payment is one document; loose slips in a box (a second collection) let both refunds pass; the refunds go on the receipt, and one updateOne with the rule in its filter gives modifiedCount 1, then 0; embed what you read together, reference what grows, 16 MB at most.
- Steps 5 and 6 (part 2): BSON types; a text amount "42.50" goes in with no error and $sum counts 0; a $jsonSchema validator refuses PENDING; strict leaves old documents; constraint names pay-79999.
- Steps 7 and 8 (part 3): an index is a sorted list of keys; COLLSCAN reads 1,001 documents, the covered query 5 keys and 0 documents; a multikey index has one key for each refund; a unique index allows one null, so a partial index.
- Steps 9 and 10 (part 4): the pipeline is a list of stages; $match first lets the index read 200 documents; 29 FAILED and 171 SETTLED; $group and $sort block, 100 MB each, then disk; $lookup now and then.
- Steps 11 and 12 (part 5): the same receipt in a PostgreSQL jsonb row; UPDATE 1, then UPDATE 0; the racer waits 2.0 seconds for the row lock (the pen); a CHECK constraint with NOT VALID and VALIDATE; GIN answers containment; choose the product by what sits around the document.
- Steps 13 to 15 (part 6): three copies and one primary, the oplog is the notebook; w: 1 against w: "majority"; a failover in a sequence diagram; the OK write of w: 1 ends in a rollback file; a wtimeout is "unknown".
- Steps 16 and 17: how to do it on your own computer; the return.
- The first fix that fails: loose refund slips in a box. Each till checks the box, sees none, and drops a slip in. Both refunds pass.
- The turn: the refunds go on the receipt next to a total, and one write to one document checks the rule and writes the refund.
- The real thing: the mongosh boxes, explain output, the pipeline, the jsonb box of psql, the failover output and addRefund of the lab, in code panels.
- The cost or the limit: a text amount slips past until a validator stops it; a read with no index reads each receipt; a blocking stage holds its documents in memory; the receipt is one paper, and a replica set keeps three copies, where an OK at w: 1 is rolled back.
- The return: the next morning the refund rule still holds. In your code, look for the write concern of the connection string, and for a read, a check and a write that two requests can race.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model06_stage import STAGE          # noqa: E402
from flat import seq                     # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-model-05/m06")
LESSON = json.loads((ROOT / "content/lessons/model-06.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "lab": (LAB / "solution/kotlin/sfz/model/l06/PaymentDocs.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/model/l06/PaymentDocsTest.kt").read_text(),
    **{f"box{i + 1}": _try_text(i) for i in range(6)},
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])).replace("`", "").replace('\\"', '"'),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in list(RUN.glob("*.txt")) + list(RUN.glob("*.out")):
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


A_R, B_R, A_F, B_F = "ar", "br", "af", "bf"
BASE = ["rcpt", "pen", "anna", "ben"]
R3 = ["line", "line", "line"]
R4 = ["line", "line", "line", "new"]
START = {"rcpt": {"lines": R3}, "pen": {"state": "in"}, "anna": {"bad": False}, "ben": {"bad": False}}
DONE = dict(START, rcpt={"lines": R4})

things = json.loads(json.dumps(STAGE["things"]))
# the names of the two copies go over them, so that they do not cover the heads of Anna and Ben
for k in ("cp2", "cp3"):
    things[k]["tag"] = "over"

SEQ_FAILOVER = seq(["Anna", "mongo1", "mongo3", "mongo2"], [
    {"from": "Anna", "to": "mongo1", "label": "pay-81723, w: 1"},
    {"from": "mongo1", "to": "Anna", "label": "acknowledged", "kind": "reply"},
    {"from": "Anna", "to": "mongo1", "label": "pay-81724, majority"},
    {"from": "mongo1", "to": "Anna", "label": "timed out", "kind": "reply"},
    {"from": "mongo2", "to": "mongo3", "label": "vote: yes"},
    {"from": "mongo3", "to": "mongo3", "label": "new primary"},
    {"from": "mongo3", "to": "mongo1", "label": "rejoin"},
    {"from": "mongo1", "to": "mongo1", "label": "rollback file"},
], label="A failover: the cut-off primary says OK at w: 1, mongo3 wins the election, and the OK write is rolled back")

STORY = {
    "slug": "model-06", "lesson": "model-06", "section": 0,
    "title": "Refunds on the receipt: one document, one write, one rule",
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
        # ================= part 1: embed or reference
        {"part": 0, "title": "Two tills refund one payment in one second",
         "chips": ["One payment: one document", "Paid 68.37, two refunds of 60.00", "Rule: refunds never pass the payment"],
         "show": BASE, "set": START,
         "code": {"title": "pay-81002, one document", "lines": cut("text",
             "{ _id: \"pay-81002\", status: \"SETTLED\",",
             "  amountMinor: 6837,",
             "  refundedMinor: 6000,",
             "  refunds: [ { refundId: \"ref-1\",",
             "    amountMinor: 6000 } ] }")},
         "beats": [
             {"say": "This is the counter of a bakery that uses your payment service. A customer paid 68.37, and wants most of it back.",
              "voice": "This is the counter of a bakery that uses your payment service. A customer paid sixty-eight point three seven, and wants most of it back.",
              "mark": ["rcpt"], "notes": [["top", "paid: 68.37", "sand"]]},
             {"say": "Anna and Ben work at two tills. Each one presses refund 60.00 in the same second.",
              "voice": "Anna and Ben work at two tills. Each one presses refund sixty in the same second.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: till 1", "sand"], ["right", "Ben: till 2", "sand"]]},
             {"say": "The rule: the refunds never add up to more than the payment. So only one refund can pass.",
              "mark": ["rcpt"], "notes": [["top", "only one refund passes", "plain"]]},
             {"say": "MongoDB stores the payment as a document: one record shaped like JSON, in a collection.",
              "voice": "Mongo D B stores the payment as a document: one record shaped like Jason, in a collection.",
              "mark": ["rcpt"], "line": [0, 1], "notes": [["top", "one payment: one document", "sand"]]},
             {"say": "In the story, the paper receipt is that document. Its amount is 6837 cents.",
              "voice": "In the story, the paper receipt is that document. Its amount is six thousand eight hundred thirty-seven cents.",
              "mark": ["rcpt"], "line": [1, 2, 3, 4]},
         ]},
        {"part": 0, "title": "Loose slips in a box let both refunds pass",
         "chips": ["A `refunds` collection", "The rule covers two documents", "120.00 refunded on 68.37"],
         "show": ["rcpt", "anna", "ben", "slips"], "set": dict(START, slips={"letters": 0}),
         "beats": [
             {"say": "As a first fix, the refunds go on loose slips in a box. In the code, the box is a second collection.",
              "mark": ["slips"], "notes": [["top", "a second collection", "sand"]]},
             {"say": "Each slip holds the id of its payment. That shape is a reference.",
              "voice": "Each slip holds the ID of its payment. That shape is a reference.",
              "mark": ["slips"], "notes": [["top", "a reference", "plain"]]},
             {"say": "Make a guess: what happens when both tills check the box at once?",
              "mark": ["anna", "ben"]},
             {"say": "Each till reads the box, sees no slip, and drops one in. Both refunds pass.",
              "mark": ["slips"], "set": {"slips": {"letters": 2}}, "move": [[A_F, "req", 0], [B_F, "req", 0]]},
             {"say": "The bakery refunds 120.00 on a payment of 68.37. A safe version needs a transaction over many documents.",
              "voice": "The bakery refunds one hundred twenty on a payment of sixty-eight point three seven. A safe version needs a transaction over many documents.",
              "mark": ["slips"], "set": {"slips": {"letters": 2}}, "notes": [["top", "120.00 refunded", "danger"]]},
         ]},
        {"part": 0, "title": "One guarded update checks the rule and writes",
         "chips": ["`updateOne` with the rule in its filter", "`$push` and `$inc` in one write", "`modifiedCount` 1, then 0"],
         "show": BASE, "set": START,
         "code": {"title": "in mongosh", "lines": cut("box1",
             "db.payments.updateOne(",
             "{ _id: \"pay-81002\", status: \"SETTLED\",",
             "$expr: { $lte: [{ $add: [\"$refundedMinor\",",
             "  amount] }, \"$amountMinor\"] } },",
             "{ $push: { refunds: { refundId: id,",
             "$inc: { refundedMinor: amount } })",
             "refund(\"ref-1\", 6000).modifiedCount",
             "refund(\"ref-2\", 6000).modifiedCount")},
         "beats": [
             {"say": "The turn: the refunds go on the receipt itself, next to a total.",
              "mark": ["rcpt"], "set": {"rcpt": {"lines": R4}}, "notes": [["top", "embedded: on the receipt", "mint"]]},
             {"say": "In MongoDB, a write to one document is atomic. So one update can check the rule and write the refund.",
              "voice": "In Mongo D B, a write to one document is atomic. So one update can check the rule and write the refund.",
              "mark": ["rcpt"], "line": [0, 1], "set": {"rcpt": {"lines": R4}}},
             {"say": "The filter holds the rule: the total plus the new refund must not pass the amount.",
              "mark": ["rcpt"], "line": [2, 3], "set": {"rcpt": {"lines": R4}}},
             {"say": "The update pushes the refund into the array and raises the total, in the same step.",
              "mark": ["rcpt"], "line": [4, 5], "set": {"rcpt": {"lines": R4}}},
             {"say": "Only the till with the pen writes. Anna takes the pen, and her refund gets a modified count of one.",
              "mark": ["pen"], "line": [6], "set": {"rcpt": {"lines": R4}, "pen": {"state": "out"}},
              "move": [[A_R, "req", 0], [A_R, "back", 900, "back"]], "notes": [["left", "modifiedCount 1", "mint"]]},
             {"say": "Then Ben reads the new total. His filter no longer fits, so he gets zero, with no error.",
              "mark": ["ben"], "line": [7], "set": {"rcpt": {"lines": R4}, "pen": {"state": "in"}},
              "move": [[B_R, "kill", 0]], "notes": [["right", "modifiedCount 0", "plain"]]},
         ]},
        {"part": 0, "title": "Embed what you read together; reference what grows",
         "chips": ["`addRefund` of the lab", "A few refunds: embed", "One document: 16 MB at most"],
         "show": BASE, "set": DONE,
         "code": {"title": "PaymentDocs.kt", "lines": cut("lab",
             "val result = payments.updateOne(",
             "  Filters.and(Filters.eq(\"_id\", paymentId),",
             "    Filters.eq(\"status\", \"SETTLED\"),",
             "    fitsInAmount),",
             "  Updates.combine(",
             "    Updates.push(\"refunds\", ...",
             "    Updates.inc(\"refundedMinor\", ...",
             "return result.modifiedCount == 1L")},
         "beats": [
             {"say": "In the lab, the same write is `addRefund`, in Kotlin with the Java driver.",
              "voice": "In the lab, the same write is add refund, in Kotlin with the Java driver.",
              "mark": ["rcpt"], "line": [0, 1, 2, 3]},
             {"say": "It pushes the refund and raises the total in one update. It returns true only when the count is one.",
              "mark": ["rcpt"], "line": [4, 5, 6, 7]},
             {"say": "A test sends twenty refunds at one payment of ten thousand cents. It expects ten to win.",
              "mark": ["anna", "ben"], "move": [[A_R, "req", 0], [B_R, "req", 100]], "notes": [["top", "20 refunds, 10 win", "plain"]]},
             {"say": "So what goes inside? Embed what the app reads together, changes together, and what stays small.",
              "mark": ["rcpt"], "notes": [["top", "small and read together", "mint"]]},
             {"say": "Reference what grows with no limit, such as the payments of an account over the years. One document is at most sixteen megabytes.",
              "mark": ["rcpt"], "notes": [["top", "at most 16 MB", "plain"]]},
         ]},
        # ================= part 2: BSON types and the validator
        {"part": 1, "title": "A text amount adds zero to the sum",
         "chips": ["BSON: `int`, `long`, `Decimal128`", "`\"42.50\"` goes in, no error", "`$sum` skips it: 0"],
         "show": BASE, "set": DONE,
         "code": {"title": "in mongosh", "lines": cut("box2",
             "[ { _id: 'int', n: 1000 } ]",
             "amountMinor: \"42.50\"",
             "acknowledged: true, insertedId: 'pay-79999'",
             "total: { $sum: \"$amountMinor\" }",
             "[ { _id: null, total: 0 } ]")},
         "beats": [
             {"say": "On disk, a document is BSON, binary JSON. BSON has types that JSON lacks, such as a long and a date.",
              "voice": "On disk, a document is Bee son, binary Jason. Bee son has types that Jason lacks, such as a long and a date.",
              "mark": ["rcpt"], "notes": [["top", "BSON: binary JSON", "sand"]]},
             {"say": "The type comes from the writer. In the lab, all 1,000 seeded amounts were whole numbers of the type int.",
              "voice": "The type comes from the writer. In the lab, all one thousand seeded amounts were whole numbers of the type int.",
              "mark": ["anna"], "line": [0]},
             {"say": "Then an old import job stored one amount as text. MongoDB took it with no error.",
              "voice": "Then an old import job stored one amount as text. Mongo D B took it with no error.",
              "mark": ["rcpt"], "line": [1, 2], "set": {"rcpt": {"lines": ["line", "line", "line", "clash"]}},
              "notes": [["top", "an amount as text", "danger"]]},
             {"say": "Make a guess: what does a sum over that payment return?",
              "mark": ["rcpt"], "set": {"rcpt": {"lines": ["line", "line", "line", "clash"]}}},
             {"say": "It returns zero, because a sum skips a value that is not a number. Each report total is wrong, and nothing says so.",
              "mark": ["rcpt"], "line": [3, 4], "set": {"rcpt": {"lines": ["line", "line", "line", "clash"]}},
              "notes": [["top", "sum: 0", "danger"]]},
         ]},
        {"part": 1, "title": "A rule card refuses each bad new write",
         "chips": ["A `$jsonSchema` validator", "`strict`: new writes only", "`constraint` names `pay-79999`"],
         "show": BASE + ["rule"], "set": dict(DONE, rcpt={"lines": ["line", "line", "line", "clash"]}),
         "code": {"title": "in mongosh", "lines": cut("box2",
             "enum: [\"AUTHORIZED\", \"SETTLED\", \"FAILED\"]",
             "amountMinor: { bsonType: [\"int\", \"long\"],",
             "validationLevel: \"strict\" }).ok",
             "MongoServerError: Document failed validation",
             "reason: 'value was not found in enum'",
             "validationLevel: \"constraint\"",
             "Cannot upgrade validationLevel to",
             "First offending document _id: \"pay-79999\"")},
         "beats": [
             {"say": "So the bakery adds a rule card. In the code, it is a JSON schema validator on the collection.",
              "voice": "So the bakery adds a rule card. In the code, it is a Jason schema validator on the collection.",
              "mark": ["rule"], "line": [0, 1], "move": [["rl", "msg", 0]], "notes": [["top", "a validator", "sand"]]},
             {"say": "The level strict checks each insert and each update. A new payment with the status pending fails.",
              "mark": ["rule"], "line": [2, 3, 4], "move": [[B_R, "kill", 0]], "notes": [["left", "pending: refused", "plain"]]},
             {"say": "But strict does not check the documents that are already there. The text amount stays.",
              "mark": ["rcpt"], "notes": [["top", "old text amount stays", "danger"]]},
             {"say": "MongoDB nine adds the level constraint. To switch it on, the server scans the collection.",
              "voice": "Mongo D B nine adds the level constraint. To switch it on, the server scans the collection.",
              "mark": ["rule"], "line": [5], "move": [["rl", "msg", 0, "back"]]},
             {"say": "The switch failed, and it named the bad payment. After a fix of that amount, the switch passed.",
              "mark": ["rule"], "line": [6, 7], "set": {"rcpt": {"lines": R4}}, "notes": [["left", "names pay-79999", "mint"]]},
             {"say": "So no schema means no check until you give one. Then each write is checked.",
              "mark": ["rule"]},
         ]},
        # ================= part 3: indexes and explain
        {"part": 2, "title": "With the index, five results cost five keys",
         "chips": ["`{ merchantId, status, createdAt }`", "COLLSCAN: 1,001 documents", "Covered: 5 keys, 0 documents"],
         "show": BASE + ["idx"], "set": DONE,
         "code": {"title": "in mongosh, cost()", "lines": cut("box3",
             "{ merchantId: 1, status: 1, createdAt: -1 }",
             "plan: 'LIMIT > PROJECTION_COVERED > IXSCAN'",
             "keysExamined: 5, docsExamined: 0",
             "plan: 'PROJECTION_SIMPLE > SORT > COLLSCAN'",
             "keysExamined: 0, docsExamined: 1001")},
         "beats": [
             {"say": "The shop dashboard wants the five newest failed payments of one shop.",
              "mark": ["ben"], "move": [[B_R, "req", 0]]},
             {"say": "With no index, the plan reads each document of the collection: one thousand one documents for five results.",
              "mark": ["ben"], "line": [3, 4], "move": [[B_R, "req", 0], [B_R, "back", 1200, "back"]],
              "notes": [["right", "1,001 documents for 5", "danger"]]},
             {"say": "An index is a sorted list of keys, and each key points to one document.",
              "mark": ["idx"], "line": [0], "move": [["il", "msg", 0]], "notes": [["top", "a sorted list of keys", "sand"]]},
             {"say": "With the index, the query read five keys and zero documents. The keys hold each field that it returns.",
              "mark": ["idx"], "line": [1, 2], "move": [["il", "msg", 0, "back"]], "notes": [["top", "5 keys, 0 documents", "mint"]]},
             {"say": "That is a covered query. Read the explain output after each new query: keys, documents and results must be close.",
              "mark": ["idx"], "line": [1, 2]},
         ]},
        {"part": 2, "title": "Refunds get keys, and null breaks a unique index",
         "chips": ["A multikey index", "Duplicate key on null", "`partialFilterExpression`"],
         "show": BASE + ["idx"], "set": DONE,
         "code": {"title": "in mongosh", "lines": cut("box3",
             "createIndex({ \"refunds.refundId\": 1 })",
             "keysExamined: 1, docsExamined: 1",
             "{ idempotencyKey: 1 }, { unique: true })",
             "E11000 duplicate key error",
             "dup key: { idempotencyKey: null }",
             "partialFilterExpression",
             "dup key: { idempotencyKey: \"idem-7f3a\" }")},
         "beats": [
             {"say": "An array gets one index entry for each element. The index on the refund ids is multikey.",
              "voice": "An array gets one index entry for each element. The index on the refund IDs is multikey.",
              "mark": ["idx"], "line": [0]},
             {"say": "The lookup of one refund read one key and one document. But each write pays for each entry.",
              "mark": ["idx"], "line": [1], "notes": [["top", "1 key, 1 document", "mint"]]},
             {"say": "Now a unique index on the idempotency key. A document with no key counts as null, and a unique index allows one null.",
              "mark": ["idx"], "line": [2]},
             {"say": "So the index build failed, with a duplicate key error on null.",
              "mark": ["idx"], "line": [3, 4], "move": [[A_R, "kill", 0]], "notes": [["top", "duplicate key: null", "danger"]]},
             {"say": "With a partial filter, the index takes only the documents that have a key. A second use of one key then failed.",
              "mark": ["idx"], "line": [5, 6], "notes": [["top", "index only real keys", "mint"]]},
         ]},
        # ================= part 4: the pipeline
        {"part": 3, "title": "A pipeline is a list of stages",
         "chips": ["`$match` is WHERE", "`$group` is GROUP BY", "`$sort` is ORDER BY"],
         "show": BASE + ["fun"], "set": DONE,
         "code": {"title": "in mongosh", "lines": cut("box4",
             "{ $match: { merchantId: \"M-0042\", createdAt:",
             "{ $group: { _id: \"$status\",",
             "  payments: { $sum: 1 },",
             "  amountMinor: { $sum: \"$amountMinor\" },",
             "  largest: { $max: \"$amountMinor\" } } },",
             "{ $sort: { _id: 1 } }")},
         "beats": [
             {"say": "Finance wants the day of shop `M-0042`: the payments for each status, the total and the largest amount.",
              "voice": "Finance wants the day of one shop: the payments for each status, the total and the largest amount.",
              "mark": ["rcpt"]},
             {"say": "An aggregation pipeline is a list of stages. Each stage takes documents in and passes documents on.",
              "mark": ["fun"], "move": [["fl", "msg", 0]], "notes": [["top", "a list of stages", "sand"]]},
             {"say": "The match stage keeps the documents of the shop and the day, as WHERE does in SQL.",
              "voice": "The match stage keeps the documents of the shop and the day, as where does in S Q L.",
              "mark": ["fun"], "line": [0]},
             {"say": "The group stage is GROUP BY. Its id is the key, and sum and max give the totals.",
              "voice": "The group stage is group by. Its ID is the key, and sum and max give the totals.",
              "mark": ["fun"], "line": [1, 2, 3, 4]},
             {"say": "The sort stage is ORDER BY. Order matters, because each stage sees only what the stage before it passed on.",
              "voice": "The sort stage is order by. Order matters, because each stage sees only what the stage before it passed on.",
              "mark": ["fun"], "line": [5]},
         ]},
        {"part": 3, "title": "Match first, and the plan reads 200 documents",
         "chips": ["`GROUP > FETCH > IXSCAN`", "202 keys, 200 documents", "A blocking stage: 100 MB"],
         "show": BASE + ["fun"], "set": DONE,
         "code": {"title": "the result, and explain", "lines": cut("box4",
             "_id: 'FAILED', payments: 29,",
             "amountMinor: 155317, largest: 9913",
             "_id: 'SETTLED', payments: 171,",
             "amountMinor: 892617, largest: 9868",
             "plan: 'GROUP > FETCH > IXSCAN'",
             "keysExamined: 202, docsExamined: 200")},
         "beats": [
             {"say": "Make a guess: how many documents does the pipeline read for two results?",
              "mark": ["fun"]},
             {"say": "With match first, the planner uses the index. It read two hundred documents, the payments of the shop.",
              "mark": ["fun"], "line": [4, 5], "move": [["fl", "msg", 0]], "notes": [["top", "200 documents read", "mint"]]},
             {"say": "Twenty-nine payments failed, for one hundred fifty-five thousand three hundred seventeen cents.",
              "mark": ["fun"], "line": [0, 1], "notes": [["left", "29 failed", "plain"]]},
             {"say": "One hundred seventy-one settled, for eight hundred ninety-two thousand six hundred seventeen cents.",
              "mark": ["fun"], "line": [2, 3], "notes": [["right", "171 settled", "plain"]]},
             {"say": "Group and sort block: they hold each document in memory. Past one hundred megabytes, a stage writes to disk.",
              "mark": ["fun"], "notes": [["top", "100 MB, then disk", "danger"]]},
             {"say": "So match the smallest slice, as early as you can. Keep a join stage for a report that runs now and then.",
              "mark": ["fun"]},
         ]},
        # ================= part 5: the same receipt in PostgreSQL
        {"part": 4, "title": "PostgreSQL keeps the receipt in one jsonb row",
         "chips": ["One guarded `UPDATE`", "`UPDATE 1`, then `UPDATE 0`", "The racer waits for the row lock"],
         "show": BASE + ["pg"], "set": DONE,
         "code": {"title": "in psql", "lines": cut("box5",
             "UPDATE payment_doc",
             "   SET doc = jsonb_set(",
             " WHERE id = 'pay-81002'",
             "   AND doc->>'status' = 'SETTLED'",
             "   AND (doc->>'refundedMinor')::bigint + $2",
             "     <= (doc->>'amountMinor')::bigint;",
             "UPDATE 1",
             "UPDATE 0")},
         "beats": [
             {"say": "Now the bakery tries the receipt in PostgreSQL. Each payment is one row, with the document in a J S O N B column.",
              "voice": "Now the bakery tries the receipt in Postgres. Each payment is one row, with the document in a J S O N B column.",
              "mark": ["pg"], "move": [["pl", "msg", 0]], "notes": [["top", "a jsonb column", "sand"]]},
             {"say": "One update holds the rule in its WHERE clause, and writes the refund into the document.",
              "voice": "One update holds the rule in its where clause, and writes the refund into the document.",
              "mark": ["pg"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "The first refund gave update one, and the second gave update zero: the same result as in MongoDB.",
              "voice": "The first refund gave update one, and the second gave update zero: the same result as in Mongo D B.",
              "mark": ["anna", "ben"], "line": [6, 7], "move": [[A_R, "req", 0], [B_R, "kill", 400]],
              "notes": [["top", "UPDATE 1, then UPDATE 0", "mint"]]},
             {"say": "In a race, the second update waits for the row lock of the first. That lock is the pen.",
              "mark": ["pen"], "set": {"pen": {"state": "out"}}, "notes": [["top", "the row lock: the pen", "sand"]]},
             {"say": "In a run with two sessions, it waited two seconds. Then it checked its rule again on the new row.",
              "mark": ["ben"], "set": {"pen": {"state": "in"}}, "notes": [["right", "waited 2.0 s", "plain"]]},
         ]},
        {"part": 4, "title": "A CHECK constraint plays the validator",
         "chips": ["`NOT VALID`: like strict", "`VALIDATE`: like constraint", "GIN answers `@>`, not ranges"],
         "show": BASE + ["pg"], "set": DONE,
         "code": {"title": "in psql", "lines": cut("box5",
             "CHECK (jsonb_typeof(doc->'amountMinor')",
             "  = 'number')",
             "is violated by some row",
             "  ... = 'number') NOT VALID;",
             "violates check constraint \"amount_is_number\"",
             "VALIDATE CONSTRAINT amount_is_number;",
             "ALTER TABLE")},
         "beats": [
             {"say": "The validator maps to a CHECK constraint on the part of the document that you name.",
              "voice": "The validator maps to a check constraint on the part of the document that you name.",
              "mark": ["pg"], "line": [0, 1]},
             {"say": "With the old text amount in a row, the new constraint failed, as the level constraint does in MongoDB.",
              "voice": "With the text amount in a row, the new constraint failed, as the level constraint does in Mongo D B.",
              "mark": ["pg"], "line": [2], "notes": [["top", "violated by some row", "danger"]]},
             {"say": "With NOT VALID, it checks only new writes, as strict does. The next text amount failed.",
              "voice": "With not valid, it checks only new writes, as strict does. The next text amount failed.",
              "mark": ["pg"], "line": [3, 4], "move": [[B_R, "kill", 0]]},
             {"say": "After a fix of the old row, VALIDATE CONSTRAINT passed.",
              "voice": "After a fix of the old row, validate constraint passed.",
              "mark": ["pg"], "line": [5, 6], "notes": [["top", "validated", "mint"]]},
             {"say": "PostgreSQL adds joins and transactions over any rows, so the receipt can sit next to the ledger.",
              "voice": "Postgres adds joins and transactions over any rows, so the receipt can sit next to the ledger.",
              "mark": ["pg"]},
             {"say": "Its GIN index answers containment, not ranges. Choose MongoDB when the documents are the system, at a size that needs sharding.",
              "voice": "Its gin index answers containment, not ranges. Choose Mongo D B when the documents are the system, at a size that needs sharding.",
              "mark": ["rcpt"], "notes": [["top", "choose by the neighbours", "plain"]]},
         ]},
        # ================= part 6: three copies, and a rolled-back OK
        {"part": 5, "title": "Three copies, and one primary takes each write",
         "chips": ["A replica set: 3 members", "The oplog: the notebook", "Election after 10 seconds"],
         "show": ["rcpt", "anna", "ben", "cp2", "cp3", "log"], "set": DONE,
         "code": {"title": "the replica set, on the test Mac", "lines": cut("text box6",
             "rs.conf()",
             "electionTimeoutMillis 10000",
             "getDefaultRWConcern",
             "w: 'majority'",
             "{writeConcern: {w: 1}}",
             "{writeConcern: {w: \"majority\"}}")},
         "beats": [
             {"say": "Here the picture breaks. A receipt is one paper, but a replica set keeps three copies on three servers.",
              "mark": ["cp2", "cp3"], "move": [["c2", "msg", 0], ["c3", "msg", 0]], "notes": [["top", "three copies", "sand"]]},
             {"say": "One member, the primary, takes each write. It writes each change in its oplog, the notebook of the set.",
              "mark": ["log"], "notes": [["top", "oplog: the notebook", "sand"]]},
             {"say": "The other two copy the notebook and replay it.",
              "mark": ["cp2", "cp3"], "move": [["c2", "msg", 0], ["c3", "msg", 300]]},
             {"say": "When the copies hear nothing from the primary for ten seconds, one calls an election. It needs two votes of three.",
              "mark": ["cp3"], "line": [0, 1], "notes": [["top", "a majority: 2 of 3", "plain"]]},
             {"say": "The write concern says when the client hears OK. At W one, the primary alone has the write.",
              "voice": "The write concern says when the client hears OK. At W one, the primary alone has the write.",
              "mark": ["anna"], "line": [4]},
             {"say": "At majority, the client waits for two of three. On the test Mac, majority was the default.",
              "mark": ["anna"], "line": [2, 3, 5]},
         ]},
        {"part": 5, "title": "The cut-off primary says OK, then loses the write",
         "chips": ["`w: 1`: acknowledged", "`majority`: timed out", "mongo3 wins the election"],
         "flat": {"svg": SEQ_FAILOVER},
         "beats": [
             {"say": "The lab cuts mongo one, the primary, off the network. At once, Anna writes a payment with W one.",
              "n": 1, "hi": ["m0"]},
             {"say": "Mongo one has the write, so it answers OK.",
              "n": 2, "hi": ["m1"]},
             {"say": "Then Anna writes a second payment, at majority. It waits five seconds, and the wait times out.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "The other two hear nothing from the primary. Within fifteen seconds, they hold an election, and mongo three wins.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "The cut heals, and mongo one rejoins. Its two writes are not in the notebook of the new primary.",
              "n": 7, "hi": ["m6"]},
             {"say": "So mongo one rolls them back, into a rollback file on its disk.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 5, "title": "The OK write of w: 1 is rolled back",
         "chips": ["Two payments left", "`pay-81723`: rolled back", "A timeout means unknown"],
         "show": ["rcpt", "anna", "ben", "cp2", "cp3", "log"], "set": DONE,
         "code": {"title": "output of the failover box", "lines": cut("box6",
             "acknowledged: true, insertedId: 'pay-81723'",
             "waiting for replication timed out",
             "mongo3:27017 PRIMARY",
             "{ _id: 'pay-81701', amountMinor: 18000 },",
             "{ _id: 'pay-81730', amountMinor: 4250 }",
             "{\"_id\":\"pay-81723\",\"amountMinor\":",
             "{\"_id\":\"pay-81724\",\"amountMinor\":")},
         "beats": [
             {"say": "Anna heard OK for her first payment. Make a guess: which payments are in the collection at the end?",
              "mark": ["anna"], "line": [0, 1], "links": {"c2": "off", "c3": "off"}},
             {"say": "Only two are left: the payment before the cut, and the payment to the new primary.",
              "mark": ["cp3"], "line": [2, 3, 4], "notes": [["top", "two payments left", "plain"]]},
             {"say": "Both writes of mongo one are in the rollback file. The client that heard OK is never told.",
              "mark": ["anna"], "line": [5, 6], "notes": [["top", "OK, then rolled back", "danger"]]},
             {"say": "The failed second write is gone too, but a timeout does not undo a write. Treat a timeout as unknown.",
              "mark": ["ben"], "notes": [["top", "timeout: unknown", "danger"]]},
             {"say": "So check before a retry, and keep payments at the write concern majority.",
              "mark": ["rcpt"], "notes": [["top", "keep w: majority", "mint"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, mongosh, psql", "The lab: 9 tests", "The replica set needs 1.5 GB"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box4 box5 box6",
             "cd labs",
             "docker compose -f env/mongo.yml up -d --wait",
             "docker compose -f env/mongo.yml exec mongo mongosh sfz",
             "docker compose -f env/mongo.yml down -v",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/mongo-rs.yml up -d --wait",
             "docker compose -f env/mongo-rs.yml down -v",
             "./gradlew :nosql:test --tests 'sfz.model.l06.*'",
             "... NotImplementedError from toDocument",
             "nosql/src/main/kotlin/sfz/model/l06/PaymentDocs.kt",
             "./gradlew :nosql:test --tests 'sfz.model.l06.*'",
             "All 9 tests in PaymentDocsTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start MongoDB with Docker, and open mongosh.",
              "voice": "Now do it on your own computer. From the labs folder, start Mongo D B with Docker, and open the Mongo shell.",
              "line": [0, 1, 2]},
             {"say": "Run the first four boxes in that shell, and stop it. Start PostgreSQL for the box of the jsonb row.",
              "voice": "Run the first four boxes in that shell, and stop it. Start Postgres for the box of the J S O N B row.",
              "line": [3, 4]},
             {"say": "The failover box starts a replica set of three. It needs about one point five gigabytes of Docker memory.",
              "line": [5, 6]},
             {"say": "Then run the lab tests. At first, the test class stopped in its setup, because one function was empty.",
              "line": [7, 8]},
             {"say": "Write the document, the guarded refund, the indexes and the pipeline in `PaymentDocs.kt`.",
              "voice": "Write the document, the guarded refund, the indexes and the pipeline in payment docs dot K T.",
              "line": [9]},
             {"say": "Run the tests again, until all nine tests pass.",
              "line": [10, 11]},
         ]},
        {"part": 5, "title": "Next morning, the refund rule still holds",
         "chips": ["One document, one write", "Read `modifiedCount`", "Keep `w: majority`"],
         "show": BASE, "set": DONE,
         "code": {"title": "What to look for", "lines": cut("box6 text lab",
             "{writeConcern: {w: \"majority\"}}",
             "explain(\"executionStats\")",
             "return result.modifiedCount == 1L")},
         "beats": [
             {"say": "The next morning, Anna and Ben refund one payment at once again. Anna writes, and Ben reads the new total.",
              "mark": ["rcpt"], "set": {"pen": {"state": "out"}}, "move": [[A_R, "req", 0], [B_R, "kill", 600]],
              "notes": [["top", "one refund passes", "mint"]]},
             {"say": "The usual mistake is a read, a check in the app, and then a write. Two refunds read one total, and both pass.",
              "mark": ["anna", "ben"], "set": {"pen": {"state": "in"}}, "line": [2], "notes": [["top", "read, check, write: a race", "danger"]]},
             {"say": "In your code, put the check into the filter of one update, and read the modified count.",
              "mark": ["rcpt"], "line": [2]},
             {"say": "Check the write concern in the connection string of your services. A W one is a reason to ask why.",
              "voice": "Check the write concern in the connection string of your services. A W one is a reason to ask why.",
              "mark": ["anna"], "line": [0], "notes": [["left", "w=1? ask why", "plain"]]},
             {"say": "And run explain on your five most frequent queries. Compare the keys, the documents and the results.",
              "mark": ["ben"], "line": [1]},
         ]},
    ],
}


def _links_follow_things(story):
    """Hide each link while one of its things is off the stage (the same rule as the stage, for the scene steps)."""
    for st in story["steps"]:
        if "show" not in st:
            continue
        on = set(st["show"])
        st.setdefault("links", {})
        for lid, (a, b, *_) in story["links"].items():
            if not (a in on and b in on):
                st["links"].setdefault(lid, "hide")


_links_follow_things(STORY)


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    # technical nouns: sharding, a string (the connection string)
    ok_ing = {"morning", "nothing", "thing", "string", "setting", "sharding", "pending"}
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
    out = ROOT / "content/story/model-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
