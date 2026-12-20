#!/usr/bin/env python3
"""The story video of model-03, "Key-value stores and DynamoDB basics": writes content/story/model-03.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/model03_stage.py): the same coffee counter, the same
people and the same objects, and it plays alone.

The plan:
- The place: your coffee counter at the morning rush. Order slips hang on one rail (the DynamoDB table): one hook for each customer (the partition key), and the slips on a hook in order (the sort key).
- The people: Leo and Nina, two baristas (two workers of your code), and Ivy, a customer (the client that retries).
- The stake: Ivy's card reader hears nothing and sends the order again, and Ivy pays twice.
- Steps 1 to 3 (part 1): a closed box per key fails at "the newest payments"; items with pk and sk; one hook gives META, two PAY#, REFUND#; a time with no milliseconds sorts wrong.
- Steps 4 and 5 (part 2): the Enhanced Client and a bean class; a plain put on the same key replaces with no error (9900).
- Steps 6 to 9 (part 3): retries are normal; read, then write fails (a sequence diagram); a plain put of a claim fails; the conditional put, check and write in one step (a sequence diagram); the claim key from the idempotency key only; TTL; the gap of two writes.
- Steps 10 and 11 (part 4): one Query with begins_with and ScanIndexForward = false; 5 read, a filter reads 20, a Scan reads 2,000.
- Steps 12 to 14 (part 5): write and read units, strong and eventual reads; 1.0, 400.0, 50.0 and 100.0 units, the 400 KB limit; the partition ceiling of 1,000 write units.
- Steps 15 and 16: how to do it (the PaymentStore lab); the return.
- The first fix that fails: look at the hook first, then pin. Leo and Nina both see nothing, and both pin a slip. A plain put of a claim fails too, because a put replaces.
- The turn: check and pin in one move (a conditional write, attribute_not_exists(pk)), with the receipt number as the key. The second slip goes in the bin.
- The real thing: ItemCollectionDemo, PaymentItems.kt, ConditionalPutDemo, PaymentStore.createPayment and recentPayments, QueryCostDemo and the capacity units, in code panels.
- The cost or the limit: the claim and the payment are two writes; TTL deletes days late; a filter costs what it reads; one partition key takes at most 1,000 write units a second.
- The return: the next morning, Ivy's reader sends twice, and the second slip goes in the bin. In your code, look for the key that claims a payment, and for a put with no condition.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model03_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-model-01/m03")
RUN2 = Path("/private/tmp/claude-501/s/381706443992/scratchpad/sv-model01")
LESSON = json.loads((ROOT / "content/lessons/model-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "items": (LAB / "solution/kotlin/sfz/model/l03/PaymentItems.kt").read_text(),
    "store": (LAB / "solution/kotlin/sfz/model/l03/PaymentStore.kt").read_text(),
    "icd": (LAB / "demo/kotlin/sfz/model/l03/demo/ItemCollectionDemo.kt").read_text(),
    "cpd": (LAB / "demo/kotlin/sfz/model/l03/demo/ConditionalPutDemo.kt").read_text(),
    "qcd": (LAB / "demo/kotlin/sfz/model/l03/demo/QueryCostDemo.kt").read_text(),
    "box0": _try_text(0), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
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


I_L, L_R, N_R, L_B, N_B = "il", "lr", "nr", "lb", "nb"
BASE = ["rail", "leo", "nina", "bin", "ivy", "coins"]
CLEAN = {"bin": {"ticket": ""}, "coins": {"stacks": [1]}}
BINNED = {"bin": {"ticket": "12"}, "coins": {"stacks": [1]}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_RACE = seq(["Leo", "Order rail", "Nina"], [
    {"from": "Leo", "to": "Order rail", "label": "GetItem IDEMP#9f1c"},
    {"from": "Order rail", "to": "Leo", "label": "nothing", "kind": "reply"},
    {"from": "Nina", "to": "Order rail", "label": "GetItem IDEMP#9f1c"},
    {"from": "Order rail", "to": "Nina", "label": "nothing", "kind": "reply"},
    {"from": "Leo", "to": "Order rail", "label": "PutItem payment"},
    {"from": "Nina", "to": "Order rail", "label": "PutItem payment"},
], label="Read, then write: both baristas see nothing, and both write a payment")

SEQ_COND = seq(["Leo", "Order rail", "Nina"], [
    {"from": "Leo", "to": "Order rail", "label": "put claim, if new"},
    {"from": "Order rail", "to": "Leo", "label": "written", "kind": "reply"},
    {"from": "Nina", "to": "Order rail", "label": "put claim, if new"},
    {"from": "Order rail", "to": "Nina", "label": "ConditionalCheckFailed", "kind": "reply"},
    {"from": "Nina", "to": "Order rail", "label": "strong GetItem claim"},
    {"from": "Order rail", "to": "Nina", "label": "paymentId", "kind": "reply"},
    {"from": "Leo", "to": "Order rail", "label": "PutItem payment"},
], label="A conditional put: the store checks and writes in one step, so only the first claim wins")

STORY = {
    "slug": "model-03", "lesson": "model-03", "section": 0,
    "title": "One rail, one hook per customer, one slip per receipt: DynamoDB basics",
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
        # ================= part 1: a hash map of small sorted maps
        {"part": 0, "title": "Each customer gets a hook on one rail",
         "chips": ["`put(key, value)`, `get(key)`", "A closed box answers one question", "\"The newest\" is not one key"],
         "show": BASE, "set": CLEAN,
         "beats": [
             {"say": "It is the morning rush at your coffee counter. Ivy orders, and Leo pins her slip on the order rail.",
              "mark": ["leo"], "move": [[I_L, "req", 0], [L_R, "req", 1000]]},
             {"say": "Nina works at the second counter. Today, Ivy's card reader hears no answer, sends the order again, and Ivy pays twice.",
              "mark": ["ivy"], "move": [[I_L, "kill", 0]], "notes": [["top", "one coffee, two payments", "danger"]]},
             {"say": "In the code, the rail is one DynamoDB table. Leo and Nina are two workers of your app.",
              "voice": "In the code, the rail is one Dynamo D B table. Leo and Nina are two workers of your app.",
              "mark": ["rail"], "notes": [["top", "the rail: one DynamoDB table", "sand"]]},
             {"say": "A pure key-value store has put and get, and the value is a closed box. That answers one payment by its id.",
              "mark": ["rail"]},
             {"say": "But the newest payments of one account are not one key, and the store cannot look inside the boxes.",
              "mark": ["rail"], "notes": [["top", "a closed box per key", "danger"]]},
         ]},
        {"part": 0, "title": "One hook returns its slips in sort order",
         "chips": ["`pk = ACCT#A-1001`, `sk = PAY#...`", "META, two `PAY#`, then `REFUND#`", "Only `pk` and `sk` are declared"],
         "show": BASE, "set": CLEAN,
         "code": {"title": "Output of ItemCollectionDemo", "lines": cut("box0 run_ItemCollectionDemoKt icd",
             ".keyConditionExpression(\"pk = :pk\")",
             "Query pk = ACCT#A-1001:",
             "  META",
             "  PAY#2026-11-06T18:40:51.004Z#pay-80911",
             "  PAY#2026-11-07T10:15:03.120Z#pay-81723",
             "  REFUND#2026-11-07T11:02:00.000Z#ref-12")},
         "beats": [
             {"say": "So DynamoDB stores items: records with named, typed attributes. A table declares only its key.",
              "voice": "So Dynamo D B stores items: records with named, typed attributes. A table declares only its key.",
              "mark": ["rail"]},
             {"say": "The hook is the partition key, `pk`, such as `ACCT#A-1001`. DynamoDB hashes it, so it answers only equals.",
              "voice": "The hook is the partition key, P K, such as account A one zero zero one. Dynamo D B hashes it, so it answers only equals.",
              "mark": ["rail"], "line": [0], "notes": [["left", "the hook: pk", "sand"]]},
             {"say": "The order on the hook comes from the sort key, `sk`. The slips of one hook form an item collection.",
              "voice": "The order on the hook comes from the sort key, S K. The slips of one hook form an item collection.",
              "mark": ["rail"], "notes": [["left", "the hook: pk", "sand"], ["right", "the order: sk", "sand"]]},
             {"say": "The demo writes five slips in a mixed order. Make a guess: in what order does one hook come back?",
              "mark": ["leo"], "move": [[L_R, "req", 0], [L_R, "req", 500]]},
             {"say": "One hook returned `META`, two `PAY#` slips, then `REFUND#`, in the byte order of `sk`. The slip of `A-2002` was not there.",
              "voice": "One hook returned the meta item, two payments, then a refund, in the byte order of the sort key. The other account was not there.",
              "mark": ["leo"], "line": [1, 2, 3, 4, 5], "move": [[L_R, "back", 0, "back"]],
              "notes": [["top", "META, PAY#, PAY#, REFUND#", "mint"]]},
         ]},
        {"part": 0, "title": "A time in a key needs one fixed width",
         "chips": ["`yyyy-MM-dd'T'HH:mm:ss.SSS'Z'`", "`03Z` sorts after `03.120Z`", "DynamoDB Local has no partitions"],
         "show": BASE, "set": CLEAN,
         "code": {"title": "PaymentStore.kt, the lab", "lines": cut("store",
             "* (`Instant.toString()` drops zero millis,",
             "   and \"03Z\" sorts AFTER \"03.120Z\".)",
             "private val SORTABLE = DateTimeFormatter",
             "  .ofPattern(\"yyyy-MM-dd'T'HH:mm:ss.SSS'Z'\")",
             "fun paymentSortKey(createdAt: Instant,",
             "  paymentId: String): String =",
             "  \"PAY#${sortableTime(createdAt)}#...")},
         "beats": [
             {"say": "Sort keys compare as text. So a time in a key needs one fixed width.",
              "mark": ["rail"]},
             {"say": "On the test JDK, the standard text of a time dropped the milliseconds when they were zero.",
              "voice": "On the test J D K, the standard text of a time dropped the milliseconds when they were zero.",
              "mark": ["rail"], "line": [0]},
             {"say": "That text sorts after `10:15:03.120Z`, because the letter `Z` comes after the dot.",
              "voice": "That text sorts after the same second with milliseconds, because the letter Z comes after the dot.",
              "mark": ["rail"], "line": [1], "notes": [["top", "03Z sorts after 03.120Z", "danger"]]},
             {"say": "So the lab writes each time with milliseconds, always in UTC.",
              "voice": "So the lab writes each time with milliseconds, always in U T C.",
              "mark": ["rail"], "line": [2, 3, 4, 5, 6], "notes": [["top", "one fixed width", "mint"]]},
             {"say": "The boxes and the lab use DynamoDB Local on your computer. It does not split a table into partitions.",
              "voice": "The boxes and the lab use Dynamo D B Local on your computer. It does not split a table into partitions.",
              "mark": ["rail"]},
         ]},
        # ================= part 2: the Enhanced Client, and a put that replaces
        {"part": 1, "title": "A Kotlin class becomes a slip on the rail",
         "chips": ["`@DynamoDbBean class PaymentItem`", "Annotations on the getter", "A data class has the wrong shape"],
         "show": BASE, "set": CLEAN,
         "code": {"title": "PaymentItems.kt, the lab", "lines": cut("items",
             "@DynamoDbBean",
             "class PaymentItem {",
             "    @get:DynamoDbPartitionKey",
             "    var pk: String = \"\"",
             "    @get:DynamoDbSortKey",
             "    var sk: String = \"\"",
             "    var amountMinor: Long = 0",
             "}")},
         "beats": [
             {"say": "Leo writes each order on a printed slip. In the code, the Enhanced Client of the AWS SDK makes an item from a Kotlin class.",
              "voice": "Leo writes each order on a printed slip. In the code, the enhanced client of the A W S S D K makes an item from a class.",
              "mark": ["leo"], "notes": [["left", "a class becomes an item", "plain"]]},
             {"say": "The simplest form is a bean: a class with an empty constructor, and a getter and setter for each property.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "A Kotlin data class does not have that shape. So the lab uses plain classes with var properties and defaults.",
              "mark": ["leo"], "line": [3, 5, 6]},
             {"say": "The `@get:` prefix puts each key annotation on the getter, where the client looks for it.",
              "voice": "The get prefix puts each key annotation on the getter, where the client looks for it.",
              "mark": ["leo"], "line": [2, 4]},
             {"say": "The amount is a whole number of cents, never a decimal of the type double.",
              "mark": ["leo"], "line": [6]},
         ]},
        {"part": 1, "title": "A second put on the same key replaces",
         "chips": ["Two plain `putItem` calls", "One item, `amountMinor` 9900", "No error at all"],
         "show": BASE, "set": CLEAN,
         "code": {"title": "ConditionalPutDemo.kt and its output", "lines": cut("cpd box2 run_ConditionalPutDemoKt",
             "table.putItem(payment(\"ACCT#A-1001\",",
             "  \"PAY#pay-81723\", 4250))",
             "table.putItem(payment(\"ACCT#A-1001\",",
             "  \"PAY#pay-81723\", 9900))",
             "1. plain put twice: no error,",
             "  amountMinor is now 9900")},
         "beats": [
             {"say": "Ivy orders again with the same receipt, and Leo pins a second slip on the same place of the hook.",
              "mark": ["leo"], "line": [0, 1, 2, 3], "move": [[I_L, "kill", 0], [L_R, "req", 1000]]},
             {"say": "Make a guess: does the rail complain?",
              "mark": ["rail"]},
             {"say": "No: the new slip replaces the old one, with no error. The rail keeps one item, and its amount is 9900.",
              "voice": "No: the new slip replaces the old one, with no error. The rail keeps one item, and its amount is nine thousand nine hundred.",
              "mark": ["rail"], "line": [4, 5], "notes": [["right", "two puts, one item: 9900", "plain"]]},
             {"say": "So a payment that comes twice with the same key stays one item. With a new key each time, it becomes two items.",
              "mark": ["rail"], "notes": [["top", "a new key: two items", "danger"]]},
         ]},
        # ================= part 3: the conditional write
        {"part": 2, "title": "Look first, then pin: both baristas pin",
         "chips": ["`GetItem`, then `PutItem`", "Both see nothing", "Two payments for one order"],
         "flat": {"svg": SEQ_RACE},
         "beats": [
             {"say": "A request comes more than once for normal reasons. A card reader hears no answer, or a worker crashes after its write.",
              "n": 0},
             {"say": "Each retry carries the same idempotency key, a value that the client makes once per payment. At your counter, it is the receipt number.",
              "n": 0},
             {"say": "First plan: look, then pin. Leo reads the claim of key `9f1c`, and he finds nothing.",
              "voice": "First plan: look, then pin. Leo reads the claim of key nine F one C, and he finds nothing.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Before Leo writes, Nina reads the same key. She finds nothing too.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Both write a payment, and Ivy pays twice. A plain put of a claim fails too, because a put replaces.",
              "n": 6, "hi": ["m4", "m5"]},
         ]},
        {"part": 2, "title": "Check and pin in one move",
         "chips": ["`attribute_not_exists(pk)`", "`ConditionalCheckFailedException`", "The loser reads the winner"],
         "show": BASE, "set": CLEAN,
         "code": {"title": "PaymentStore.kt, the lab", "lines": cut("store",
             "val unclaimed = Expression.builder()",
             "  .expression(\"attribute_not_exists(pk)",
             "    OR expiresAt < :now\")",
             "claims.putItem(",
             "  PutItemEnhancedRequest.builder(...",
             "    .conditionExpression(unclaimed)",
             "catch (e: ConditionalCheckFailedException)",
             "  r.consistentRead(true)")},
         "beats": [
             {"say": "So the put of the claim carries a condition: the key must not exist yet. DynamoDB checks it and writes in one step.",
              "voice": "So the put of the claim carries a condition: the key must not exist yet. Dynamo D B checks it and writes in one step.",
              "mark": ["rail"], "line": [0, 1, 3, 4, 5], "notes": [["top", "check and write: one step", "mint"]]},
             {"say": "The check looks at one item: the item of the full key, both `pk` and `sk`.",
              "voice": "The check looks at one item: the item of the full key, both the partition key and the sort key.",
              "mark": ["rail"], "line": [1]},
             {"say": "If the condition is false, DynamoDB writes nothing. It throws a conditional check error.",
              "voice": "If the condition is false, Dynamo D B writes nothing. It throws a conditional check error.",
              "mark": ["nina"], "line": [6], "move": [[N_R, "kill", 0]]},
             {"say": "Nina's slip goes in the bin. She reads the claim with a strongly consistent read, and returns the payment id of the first request.",
              "mark": ["bin"], "line": [7], "set": BINNED, "move": [[N_B, "empty", 0]],
              "notes": [["right", "the second slip: the bin", "mint"]]},
         ]},
        {"part": 2, "title": "Only the first claim wins, in that order",
         "chips": ["Claim first, payment second", "The loser gets the first id", "A crash between: no payment"],
         "flat": {"svg": SEQ_COND},
         "beats": [
             {"say": "Here is the order with the condition. Leo puts the claim, if it is new, and the rail writes it.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Nina puts the same claim. The condition is false, so the rail refuses it.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Nina reads the claim strongly, and she gets the payment id of Leo's request.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Only then does Leo write the payment. One gap is left: if Leo dies between the two writes, a retry finds a claim and no payment.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 2, "title": "The claim key comes from the receipt only",
         "chips": ["A time in the key: no match", "A-2002 got 2 payments", "TTL: `expiresAt`, days late"],
         "show": BASE, "set": BINNED,
         "callout": ["insight", "Rule", "Make the key of the claim from the idempotency key only."],
         "code": {"title": "Output of ConditionalPutDemo", "lines": cut("box2 run_ConditionalPutDemoKt",
             "2. conditional put of pay-90001: written",
             "   again: ConditionalCheckFailedException:",
             "   The conditional request failed",
             "3. retry with a time-based key:",
             "   both conditional puts succeeded,",
             "   A-2002 now has 2 payments")},
         "beats": [
             {"say": "In the demo, the second conditional put of the same key failed, as it must.",
              "mark": ["bin"], "line": [0, 1, 2]},
             {"say": "Then a key that held the arrival time. The retry came three seconds later, so its key was new.",
              "mark": ["nina"], "line": [3]},
             {"say": "Both conditional puts succeeded, and account `A-2002` got 2 payments. Build the claim key from the idempotency key only.",
              "voice": "Both conditional puts succeeded, and the account got two payments. Build the claim key from the idempotency key only.",
              "mark": ["rail"], "line": [4, 5], "notes": [["top", "a time key: 2 payments", "danger"]]},
             {"say": "A claim cannot live for ever. Each claim stores `expiresAt` in Unix seconds, and TTL, time to live, deletes expired items.",
              "voice": "A claim cannot live for ever. Each claim stores an expiry time in Unix seconds, and T T L, time to live, deletes expired items.",
              "mark": ["bin"]},
             {"say": "The docs say that TTL deletes them within a few days. Until then the item is there, so the condition also accepts an expired claim.",
              "voice": "The docs say that T T L deletes them within a few days. Until then the item is there, so the condition also accepts an expired claim.",
              "mark": ["rail"], "notes": [["top", "TTL: within a few days", "plain"]]},
         ]},
        # ================= part 4: Query, not Scan
        {"part": 3, "title": "One Query reads the newest slips of one hook",
         "chips": ["`sortBeginsWith(\"PAY#\")`", "`scanIndexForward(false)`", "META and REFUND# stay out"],
         "show": BASE, "set": BINNED,
         "code": {"title": "PaymentStore.kt, the lab", "lines": cut("store",
             "val onlyPayments =",
             "  QueryConditional.sortBeginsWith(",
             "  Key.builder().partitionValue(...",
             "  ...sortValue(\"PAY#\").build()",
             "  .scanIndexForward(false)",
             "  .limit(limit)",
             "return payments.query(request).items()",
             "  .take(limit)")},
         "beats": [
             {"say": "Now Leo needs Ivy's newest payments. A Query must give the partition key with equals.",
              "mark": ["leo"], "line": [0, 1, 2]},
             {"say": "It can add one condition on the sort key, such as a range, or begins with. Here it is begins with `PAY#`.",
              "voice": "It can add one condition on the sort key, such as a range, or begins with. Here it is begins with the payment prefix.",
              "mark": ["rail"], "line": [3]},
             {"say": "The meta slip sorts before the payments, and the refunds sort after them. So the prefix keeps the read to payments.",
              "mark": ["rail"], "line": [3]},
             {"say": "With scan index forward set to false, DynamoDB reads backward from the end of the hook: newest first.",
              "voice": "With scan index forward set to false, Dynamo D B reads backward from the end of the hook: newest first.",
              "mark": ["leo"], "line": [4, 5, 6, 7], "move": [[L_R, "back", 0, "back"]],
              "notes": [["left", "one hook, newest first", "mint"]]},
             {"say": "A get item needs the full key, and a Scan reads the whole table. What does each of them cost?",
              "mark": ["nina"]},
         ]},
        {"part": 3, "title": "A Scan reads 2,000 slips for 20",
         "chips": ["`QueryCostDemo`, 2,000 payments", "5 read, then 20, then 2,000", "A filter costs what it reads"],
         "show": BASE, "set": BINNED,
         "code": {"title": "Output of QueryCostDemo", "lines": cut("box3 run_QueryCostDemoKt",
             "A. Query, newest 5:",
             "  returned    5, read    5, ...",
             "  capacity units 0.5",
             "B. Query + filter > 80.00:",
             "  returned    4, read   20, ...",
             "C. Scan + filter on account:",
             "  returned   20, read 2000, ...",
             "  capacity units 20.0")},
         "beats": [
             {"say": "The demo writes 2,000 payments for 100 accounts, 20 each. Make a guess: how many slips does each way read?",
              "voice": "The demo writes two thousand payments for one hundred accounts, twenty each. Make a guess: how many slips does each way read?",
              "mark": ["rail"]},
             {"say": "The Query for the newest 5 read 5 slips, for 0.5 capacity units.",
              "voice": "The Query for the newest five read five slips, for zero point five capacity units.",
              "mark": ["leo"], "line": [0, 1, 2], "move": [[L_R, "back", 0, "back"]],
              "notes": [["left", "Query: 5 read", "mint"]]},
             {"say": "With a filter for amounts over 80.00, the Query read all 20 slips of the hook, and returned 4. A filter runs after the read.",
              "voice": "With a filter for amounts over eighty, the Query read all twenty slips of the hook, and returned four. A filter runs after the read.",
              "mark": ["leo"], "line": [3, 4], "notes": [["left", "filter: 20 read, 4 kept", "danger"]]},
             {"say": "Nina's Scan with a filter on the account read all 2,000 slips for 20 answers, and 20.0 units.",
              "voice": "Nina's Scan with a filter on the account read all two thousand slips for twenty answers, and twenty units.",
              "mark": ["nina"], "line": [5, 6, 7], "move": [[N_R, "slow", 0, "back"], [N_R, "slow", 600, "back"], [N_R, "slow", 1200, "back"]],
              "notes": [["right", "Scan: 2,000 read", "danger"]]},
             {"say": "A Scan costs what the table holds, not what the answer holds. Keep it for exports and one-time repairs.",
              "mark": ["coins"]},
         ]},
        # ================= part 5: what an item costs
        {"part": 4, "title": "Each slip is priced by its size",
         "chips": ["A write unit: 1 KB", "A read unit: 4 KB, strong", "A GSI reads only eventually"],
         "show": BASE, "set": CLEAN,
         "beats": [
             {"say": "Now count what a slip costs, because DynamoDB charges by size.",
              "voice": "Now count what a slip costs, because Dynamo D B charges by size.",
              "mark": ["coins"]},
             {"say": "A write unit covers one write a second of an item up to 1 KB.",
              "voice": "A write unit covers one write a second of an item up to one kilobyte.",
              "mark": ["coins"], "notes": [["right", "write unit: 1 KB", "plain"]]},
             {"say": "A read unit covers one strongly consistent read a second of up to 4 KB, or two eventually consistent reads.",
              "voice": "A read unit covers one strongly consistent read a second of up to four kilobytes, or two eventually consistent reads.",
              "mark": ["coins"], "notes": [["right", "read unit: 4 KB", "plain"]]},
             {"say": "An eventual read can come from a copy that does not have the latest write yet. A strong read comes from the leader.",
              "mark": ["rail"]},
             {"say": "The docs say that a global secondary index supports only eventually consistent reads.",
              "mark": ["rail"], "notes": [["top", "an index: eventual only", "danger"]]},
         ]},
        {"part": 4, "title": "A big slip costs 400 units to write",
         "chips": ["`ReturnConsumedCapacity`", "399 KB: 400.0 write units", "Over 400 KB: refused"],
         "show": BASE, "set": CLEAN,
         "code": {"title": "Consumed capacity, DynamoDB Local", "lines": cut("text",
             "A small item of two attributes:",
             "  1.0 write unit.",
             "An item of 399 KB: 400.0 write units.",
             "The same item read eventually:",
             "  50.0 read units.",
             "Read strongly: 100.0 read units.",
             "ValidationException,",
             "Item size has exceeded the maximum ...")},
         "beats": [
             {"say": "The lesson asked DynamoDB Local for the consumed capacity of each request. A small slip cost 1.0 write unit.",
              "voice": "The lesson asked Dynamo D B Local for the consumed capacity of each request. A small slip cost one write unit.",
              "mark": ["coins"], "line": [0, 1]},
             {"say": "An order of 399 KB cost 400.0 write units.",
              "voice": "An order of three hundred ninety-nine kilobytes cost four hundred write units.",
              "mark": ["coins"], "line": [2], "set": {"coins": {"stacks": [10]}},
              "notes": [["right", "399 KB: 400.0 units", "danger"]]},
             {"say": "To read it cost 50.0 units, or 100.0 for a strong read. A read of one field cost the same: you pay for the item that DynamoDB reads.",
              "voice": "To read it cost fifty units, or one hundred for a strong read. A read of one field cost the same: you pay for the item that Dynamo D B reads.",
              "mark": ["coins"], "line": [3, 4, 5], "set": {"coins": {"stacks": [10]}}},
             {"say": "An item over 400 KB failed: the item size exceeded the maximum.",
              "voice": "An item over four hundred kilobytes failed: the item size exceeded the maximum.",
              "mark": ["rail"], "line": [6, 7], "set": {"coins": {"stacks": [10]}},
              "notes": [["top", "over 400 KB: refused", "danger"]]},
         ]},
        {"part": 4, "title": "One hook takes 1,000 write units a second",
         "chips": ["3,000 read, 1,000 write units", "2.5 large writes a second", "A hot key meets the ceiling"],
         "show": BASE, "set": {"bin": {"ticket": ""}, "coins": {"stacks": [10]}},
         "callout": ["warn", "Limit", "One partition key takes at most 1,000 write units a second."],
         "code": {"title": "Count the units: an answer", "lines": cut("box4",
             "(a) 1 write unit.",
             "(b) 5 read units:",
             "  20 KB is five blocks of 4 KB.",
             "(c) 2.5 read units.",
             "The partition takes 3,000 / 5 = 600",
             "  strong reads of that item each second.")},
         "beats": [
             {"say": "Each partition gives at most 3,000 read units and 1,000 write units each second.",
              "voice": "Each partition gives at most three thousand read units and one thousand write units each second.",
              "mark": ["rail"], "notes": [["top", "one hook: 1,000 write units", "danger"]]},
             {"say": "So one hook takes 2.5 large writes of 400 units a second. A small payment of 300 bytes costs 1 unit, so it takes 1,000 of them.",
              "voice": "So one hook takes two point five large writes of four hundred units a second. A small payment of three hundred bytes costs one unit, so it takes one thousand.",
              "mark": ["rail"], "line": [0]},
             {"say": "A strong read of a 20 KB item costs 5 units. So one partition takes 600 of those reads each second.",
              "voice": "A strong read of a twenty kilobyte item costs five units. So one partition takes six hundred of those reads each second.",
              "mark": ["coins"], "line": [1, 2, 4, 5]},
             {"say": "A key that each request writes, such as one large shop on a sale day, meets this limit. The table settings do not change it.",
              "mark": ["rail"], "notes": [["top", "a hot key: the ceiling", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Testcontainers", "7 tests fail, then pass", "Eight workers, one payment"],
         "flat": {"code": {"title": "Terminal and PaymentStore.kt", "lines": cut("task text store run_stub run_sol03",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.model.l03.*'",
             "7 tests completed, 7 failed",
             "nosql/src/main/kotlin/sfz/model/l03/PaymentStore.kt",
             "fun recentPayments(accountId: String, limit: Int)",
             "fun createPayment(cmd: CreatePayment): CreateResult {",
             "  pk = claimKey(cmd.idempotencyKey)",
             "  sk = CLAIM_SORT_KEY",
             "PaymentStoreTest > eight concurrent deliveries of one",
             "  request create exactly one payment() PASSED",
             "BUILD SUCCESSFUL in 5s")}},
         "beats": [
             {"say": "Now build the store yourself: from the `labs` folder, run the lab tests with Gradle. Testcontainers starts DynamoDB Local in Docker.",
              "voice": "Now build the store yourself: from the labs folder, run the lab tests with Gradle. Testcontainers starts Dynamo D B Local in Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 7 tests failed at first. You write two functions in `PaymentStore.kt`.",
              "voice": "On the test Mac, all seven tests failed at first. You write two functions in payment store dot K T.",
              "line": [2, 3]},
             {"say": "First, `recentPayments`: one Query with begins with, read backward, with a limit. Two tests pass.",
              "voice": "First, recent payments: one Query with begins with, read backward, with a limit. Two tests pass.",
              "line": [4]},
             {"say": "Then `createPayment`: the conditional put of the claim, the payment, and the catch block.",
              "voice": "Then create payment: the conditional put of the claim, the payment, and the catch block.",
              "line": [5, 6, 7]},
             {"say": "With the reference answer, all 7 tests passed, also the test with eight workers at once. Run it three times in a row.",
              "voice": "With the reference answer, all seven tests passed, also the test with eight workers at once. Run it three times in a row.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "Next morning, the second slip goes in the bin",
         "chips": ["One claim per receipt", "Query, not Scan", "A put with no condition"],
         "show": BASE, "set": CLEAN,
         "beats": [
             {"say": "The next morning, Ivy's card reader hears nothing again, and it sends the order twice.",
              "mark": ["ivy"], "move": [[I_L, "req", 0], [I_L, "kill", 700]]},
             {"say": "Leo claims the receipt number in one move. The second slip goes in the bin, and Ivy pays once.",
              "mark": ["bin"], "set": BINNED, "move": [[L_R, "req", 0], [L_B, "empty", 900]],
              "notes": [["top", "Ivy pays once", "mint"]]},
             {"say": "In your code, look for the key that claims a payment. Does it hold only the idempotency key?",
              "mark": ["rail"], "notes": [["top", "which key claims it?", "sand"]]},
             {"say": "Also look for a put with no condition on an item that you must write once. And look for a Scan in a request path.",
              "mark": ["nina"]},
         ]},
    ],
}


ING_OK = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "ring", "ceiling"}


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
    out = ROOT / "content/story/model-03.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
