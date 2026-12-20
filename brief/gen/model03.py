"""Lesson model-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model03.py

The running example: account A-1001 and its payments in one DynamoDB table (pk, sk), and the retried payment request
with idempotency key 9f1c. Each number and each output comes from a run on the test Mac (Apple M2 Max), against
DynamoDB Local 3.3.2, or from a source that the text names. Runs and sources: brief/retrofit/model-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :nosql:demo -Pmain={main}"
D = f"{lab}/demo/kotlin/sfz/model/l03/demo/"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


DG = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/"
CORE = DG + "HowItWorks.CoreComponents.html"
PARTKEY = DG + "bp-partition-key-design.html"
COND = DG + "Expressions.ConditionExpressions.html"
TTL = DG + "howitworks-ttl.html"
KEYS = DG + "Query.KeyConditionExpressions.html"
FILTER = DG + "Query.FilterExpression.html"
GSI = DG + "GSI.html"
ENH = "https://docs.aws.amazon.com/sdk-for-java/latest/developer-guide/dynamodb-enhanced-client.html"
START = "From the `labs` folder, start DynamoDB Local: `docker compose -f env/dynamodb.yml up -d`."

# ------------------------------------------------------------------ part 1
S0 = """Picture DynamoDB as a hash map from a partition key to a small sorted map. The partition key picks the partition. Inside it, the items of that key sit sorted by the sort key.

A pure key-value store has `put(key, value)` and `get(key)`, and the value is a closed box. That answers "payment by id". It fails at "the newest payments of A-1001": that is not one key, and the store cannot look inside the values.

So DynamoDB stores items: records with named, typed attributes. A table declares only its key. Each other attribute is up to each item. The lab table has two key attributes:

- `pk`, the partition key, such as `ACCT#A-1001`. DynamoDB hashes it, so it answers only "equals".
- `sk`, the sort key, such as `PAY#2026-11-07T10:15:03.120Z#pay-81723`. DynamoDB keeps the items of one `pk` sorted by it.

The items of one partition key form an item collection. It is the two-part address of the lesson on access patterns, in one table. The prefixes `ACCT#`, `PAY#` and `REFUND#` let several kinds of item share one collection.

The demo `ItemCollectionDemo` writes five items in a mixed order: four for A-1001 and one for A-2002. On the test Mac, a Query on `ACCT#A-1001` returned four sort keys in this order: `META`, two `PAY#` items, then `REFUND#`. DynamoDB sorted them by the bytes of `sk`, and the item of A-2002 was not in the answer.

Sort keys compare as text, so a time in a key needs one fixed width. On the test JDK, `Instant.toString()` printed `2026-11-07T10:15:03Z` with no milliseconds. That text sorts after `10:15:03.120Z`, because `Z` comes after `.`. The lab formats each time as `yyyy-MM-dd'T'HH:mm:ss.SSS'Z'` for that reason.

DynamoDB Local, which the boxes and the lab use, answers the DynamoDB API on your computer. It does not split a table into partitions, so the limits of part 5 do not show on it.

Next action: start DynamoDB Local, and predict the order of the four sort keys before you run the demo."""


def coll_wide():
    s = Svg(700, 196, "The item collection of ACCT#A-1001: the partition key picks the partition, and inside it four items "
                      "sit sorted by sort key: META, two PAY items, and a REFUND item.")
    s.card(20, 52, 190, 46, "ACCT#A-1001", "acc", sub="pk: hashed, = only")
    s.card(20, 120, 190, 46, "ACCT#A-2002", "stone", sub="another collection")
    s.text(260, 22, "sk, sorted by bytes", "cap mute", "start")
    s.rect(250, 34, 430, 118, "card lilac")
    for i, t in enumerate(["META", "PAY#2026-11-06T18:40:51.004Z#pay-80911",
                           "PAY#2026-11-07T10:15:03.120Z#pay-81723", "REFUND#2026-11-07T11:02:00.000Z#ref-12"]):
        s.text(264, 58 + i * 26, t, "code", "start")
    s.line(214, 75, 244, 75, "ln", True)
    return s.svg()


def coll_phone():
    s = Svg(340, 268, "The item collection of ACCT#A-1001: four items sorted by sort key: META, two PAY items and a REFUND.")
    s.card(75, 6, 190, 46, "ACCT#A-1001", "acc", sub="pk: hashed, = only")
    s.line(170, 56, 170, 78, "ln", True)
    s.text(170, 98, "sk, sorted by bytes", "cap mute")
    s.rect(10, 108, 320, 118, "card lilac")
    for i, t in enumerate(["META", "PAY#2026-11-06T18:40...", "PAY#2026-11-07T10:15...", "REFUND#2026-11-07T11:02..."]):
        s.text(22, 132 + i * 26, t, "code", "start")
    s.text(170, 252, "ACCT#A-2002 is another collection", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "One partition key holds a small map, sorted by sort key",
    "The item collection of `ACCT#A-1001` after `ItemCollectionDemo`. On a phone, `...` cuts the time.",
    coll_wide(), coll_phone(),
    "Query output of `ItemCollectionDemo` on DynamoDB Local 3.3.2, test Mac. The items went in out of order.")

# ------------------------------------------------------------------ part 2
S1 = """Write a Kotlin class, and let the Enhanced Client of the AWS SDK for Java 2.x turn it into an item. The low-level `DynamoDbClient` makes you build a `Map<String, AttributeValue>` by hand.

Point the client at DynamoDB Local with an endpoint override. The SDK needs credentials and a Region, and the local server accepts any:

```kotlin
val low = DynamoDbClient.builder()
    .endpointOverride(URI.create("http://localhost:8000"))
    .region(Region.US_EAST_1)
    .credentialsProvider(StaticCredentialsProvider.create(AwsBasicCredentials.create("sfz", "sfz")))
    .build()
val enhanced = DynamoDbEnhancedClient.builder().dynamoDbClient(low).build()
```

The demos of this lesson read the endpoint from the variable `DYNAMODB_ENDPOINT`, with `http://localhost:8000` as the default.

The simplest mapping is a bean: a class with a constructor that takes no arguments, and a getter and a setter for each property. A Kotlin data class does not have that shape. So the lab uses plain classes with `var` properties and default values. `@get:` puts each key annotation on the getter, where the Enhanced Client looks for it:

```kotlin
@DynamoDbBean
class PaymentItem {
    @get:DynamoDbPartitionKey
    var pk: String = ""

    @get:DynamoDbSortKey
    var sk: String = ""

    var amountMinor: Long = 0   // cents: a whole number, never a Double
}
```

The lab maps two classes, `PaymentItem` and `IdempotencyItem`, onto one table. Each class needs only key attributes that match the table.

One habit of `putItem` matters for payments. If an item with the same key exists, the put replaces it, with no error. In the demo `ConditionalPutDemo`, two plain puts of one key left one item, and its `amountMinor` was the second value, 9900. A payment that comes twice with the same key stays one item. A payment that comes twice with a new key each time becomes two items. Part 3 uses that habit on purpose.

Next action: read `PaymentItems.kt` of the lab, and find the two classes that share one table."""

# ------------------------------------------------------------------ part 3
S2 = """Put the claim of an idempotency key with the condition `attribute_not_exists(pk)`. DynamoDB checks the condition and applies the write in one step, so only the first of two retries creates the payment.

A payment request comes more than once for normal reasons. The card reader hears no answer and sends again. A worker crashes after its write and handles the request again. Each retry carries the same idempotency key: a value that the client makes once for each payment.

Two plans fail:

1. Read, then write. Two workers each `GetItem` the key, both see nothing, and both write a payment.
2. A plain put of a claim with `pk = IDEMP#9f1c`. Both puts succeed, because a put replaces, and both workers go on.

The fix is a condition on the put:

```kotlin
val unclaimed = Expression.builder()
    .expression("attribute_not_exists(pk) OR expiresAt < :now")
    .putExpressionValue(":now", AttributeValue.fromN(now.toString()))
    .build()
```

The DynamoDB docs say that the condition is checked against the one item of the full key of the request, `pk` and `sk`. If the condition is false, DynamoDB writes nothing and throws `ConditionalCheckFailedException`. The worker that lost reads the claim with a strongly consistent read, and it returns the payment id of the first request.

The key of the claim must come from the idempotency key only. In `ConditionalPutDemo` on the test Mac, a key that held the arrival time let both conditional puts succeed, and A-2002 got 2 payments.

A claim cannot live for ever. So each claim stores `expiresAt` in Unix seconds, and TTL (time to live) deletes expired items. The docs say that TTL deletes them within a few days, with no write units. Until then the item is still there, so the condition also accepts `expiresAt < :now`.

One gap is left. The claim and the payment are two writes. If the worker dies between them, a retry finds a claim and no payment. The lesson on DynamoDB transactions closes that gap.

Next action: run the demo, and predict which of the three second writes fails."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: worker 1 puts the claim IDEMP#9f1c with the condition, and DynamoDB writes it. "
        "Worker 2 puts the same claim, and DynamoDB answers ConditionalCheckFailedException. Worker 2 reads the claim "
        "with a consistent read and gets pay-81723, so it answers Replayed.",
        [(("Worker 1", "Worker 1"), "mint"), ("DynamoDB", "lilac"), (("Worker 2", "Worker 2"), "mint")],
        [("call", 0, 1, ("put IDEMP#9f1c, if not exists", "put claim, if absent")), ("reply", 1, 0, "written"),
         ("call", 2, 1, ("put IDEMP#9f1c, if not exists", "put claim, if absent")),
         ("reply*", 1, 2, ("ConditionalCheckFailed", "check failed")),
         ("call", 2, 1, ("get claim, consistent", "get, consistent")), ("reply", 1, 2, "pay-81723"),
         ("note", 2, "Replayed", "stone", ("same payment id", "same id"))], wide=wide)


FIG2 = figure(
    "The second put of the same claim fails, so only one worker writes the payment",
    "Two workers handle one request with idempotency key `9f1c`, from the top to the bottom.",
    fig2(True), fig2(False),
    "The order of `createPayment` in the lab. The lab test with eight workers at once found one payment in three runs on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """Read the newest payments of an account with one Query: the partition key with `=`, `begins_with(sk, "PAY#")`, and `ScanIndexForward = false`. `GetItem` needs the full key, and a Scan reads the table.

A Query must give the partition key with `=`. It can add one condition on the sort key: `=`, `<`, `<=`, `>`, `>=`, `BETWEEN` or `begins_with`. DynamoDB goes to the partition, finds the first item that matches, and reads forward, or backward with `ScanIndexForward = false`:

```kotlin
val onlyPayments = QueryConditional.sortBeginsWith(
    Key.builder().partitionValue("ACCT#A-1001").sortValue("PAY#").build()
)
val newest = payments.query(
    QueryEnhancedRequest.builder()
        .queryConditional(onlyPayments)
        .scanIndexForward(false)   // newest first
        .limit(20)
        .build()
).items().take(20)
```

`begins_with` keeps the read to payments: `META` sorts before them, and `REFUND#` sorts after them.

The docs give two more rules. One Query returns at most 1 MB, counted before any filter, and `LastEvaluatedKey` marks where the next page starts. A filter runs after the read, so it costs the same read capacity as the Query without it. The Enhanced Client `items()` follows the pages when you ask for more.

The demo `QueryCostDemo` writes 2,000 payments for 100 accounts, 20 each, and asks for the payments of A-0042 three ways. DynamoDB Local reported this on the test Mac:

1. Query, newest 5: 5 items read, 5 returned, 0.5 capacity units.
2. Query with a filter `> 80.00`: 20 items read, 4 returned.
3. Scan with a filter on the account: 2,000 items read, 20 returned, 20.0 capacity units.

The Query with a filter read the full collection of one account. The Scan read each item of the table, and its cost grows with the table, not with the answer. Keep a Scan for exports and one-time repairs.

Next action: run the demo, and predict the items read by each of the three ways."""

COST = [("Query, newest 5", 5, "5", "mint"), ("Query with a filter", 20, "20", "butter"),
        ("Scan with a filter", 2000, "2,000", "lilac")]
L3 = "Bar chart of items read for one account: Query 5, Query with a filter 20, Scan with a filter 2,000."
FIG3 = figure(
    "A Scan reads 2,000 items to find the 20 payments of one account",
    "Items that DynamoDB read for each way to ask for the payments of A-0042, from `ScannedCount`.",
    bars(COST, 2000, L3, 2), bars(COST, 2000, L3, 2, wide=False),
    "`QueryCostDemo` on DynamoDB Local 3.3.2, test Mac. Returned: 5, 4 and 20 items. The capacity units are the count of DynamoDB Local.")

# ------------------------------------------------------------------ part 5
S4 = """Count the size of each item, because DynamoDB charges by size, and one partition has a ceiling. The docs give the units:

- A write unit covers one write per second of an item up to 1 KB.
- A read unit covers one strongly consistent read per second of an item up to 4 KB, or two eventually consistent reads.
- Each partition gives at most 3,000 read units and 1,000 write units each second.

An eventually consistent read can come from any copy, also from a copy that does not have the latest write yet. A strongly consistent read, with `ConsistentRead = true`, comes from the leader and sees each write that finished. The GSI docs say that a global secondary index supports only eventually consistent reads.

I checked the arithmetic on DynamoDB Local with raw requests that ask for `ReturnConsumedCapacity`:

1. A small item of two attributes: 1.0 write unit.
2. An item of 399 KB: 400.0 write units.
3. The same item read eventually: 50.0 read units. Read strongly: 100.0 read units.
4. An item over 400 KB: `ValidationException`, `Item size has exceeded the maximum allowed size`.

A projection of one attribute did not make the read cheaper: the read of the 399 KB item cost 50 units with `ProjectionExpression = pk`. You pay for the item that DynamoDB reads, not for what it returns.

Now the ceiling. 1,000 write units divided by 400 units for each large write is 2.5 large writes a second on one partition key. A small payment of 300 bytes costs 1 unit, so the same partition takes 1,000 of them. A key that everyone writes to, such as one large shop on a sale day, meets the ceiling whatever the table settings say. The lesson \"DynamoDB under the hood: partitions, routers and capacity\" spreads such a key.

Next action: do the box, and compute the units of three requests before you read the answer."""

UNITS = [("write, small item", 1, "1", "mint"), ("read 399 KB, eventual", 50, "50", "butter"),
         ("read 399 KB, strong", 100, "100", "butter"), ("write 399 KB", 400, "400", "lilac")]
L4 = ("Bar chart of capacity units: write of a small item 1, eventual read of a 399 KB item 50, strong read 100, "
      "write of the 399 KB item 400.")
FIG4 = figure(
    "A 399 KB item costs 400 write units, and a strong read costs twice an eventual one",
    "Capacity units that DynamoDB Local reported for each request, with `ReturnConsumedCapacity = TOTAL`.",
    bars(UNITS, 400, L4, 3), bars(UNITS, 400, L4, 3, wide=False),
    "Raw requests to DynamoDB Local 3.3.2 on the test Mac. The rules (1 KB a write unit, 4 KB a read unit) come from the DynamoDB docs.")

# ------------------------------------------------------------------ the record
L = {
 "id": "model-03",
 "format": 2,
 "title": "Key-value stores and DynamoDB basics",
 "minutes": 70,
 "goal": "By the end, you can store payments in DynamoDB from a Kotlin class. A payment that comes twice lands once, with a conditional write. You can also read the newest payments of an account with one Query, and count what each request costs.",
 "before": [
  {"id": "model-02", "idea": "An item has a two-part address: the partition key picks the partition, and the sort key orders the items in it."},
  {"id": "found-03", "idea": "A client that hears no answer sends the request again, so each request can come twice."}
 ],
 "warmup": {
  "q": "Two workers handle the same payment request. Each one puts the claim `IDEMP#9f1c` with the condition `attribute_not_exists(pk)`. The puts come 2 ms apart. What occurs?",
  "options": ["Both puts succeed, and the second replaces the first",
              "The first put succeeds, and the second fails with a condition error",
              "Both puts fail, because the two requests clash",
              "DynamoDB queues the second put until the first worker ends"],
  "answer": 1,
  "why": "DynamoDB checks the condition and writes in one step, on the item of the full key. The second put finds the claim and throws `ConditionalCheckFailedException`. On the test Mac, the lab test with eight workers at once created one payment in each of three runs."
 },
 "sections": [
  {"h": "DynamoDB is a hash map of small sorted maps", "body": S0, "figure": FIG0,
   "refs": [{"title": "DynamoDB Developer Guide: core components", "url": CORE, "kind": "docs"}],
   "try": {"title": "Look inside an item collection", "minutes": 4,
    "steps": [START + " Leave it running for the other boxes.",
              "Read `ItemCollectionDemo.kt`. It writes five items in a mixed order.",
              "Predict the order of the sort keys of A-1001, and run the demo with the command of the box."],
    "code": kt(D + "ItemCollectionDemo.kt", "sfz.model.l03.demo.ItemCollectionDemoKt"),
    "expect": "```text\nQuery pk = ACCT#A-1001:\n  META\n  PAY#2026-11-06T18:40:51.004Z#pay-80911\n  PAY#2026-11-07T10:15:03.120Z#pay-81723\n  REFUND#2026-11-07T11:02:00.000Z#ref-12\nGetItem (ACCT#A-1001, META): {sk=AttributeValue(S=META), customerId=AttributeValue(S=C-77), currency=AttributeValue(S=EUR), pk=AttributeValue(S=ACCT#A-1001)}\n```\n\nThe order of the attributes in the `GetItem` map can be different on your computer: it is a map."}},
  {"h": "From a Kotlin class to an item: the Enhanced Client", "body": S1,
   "no_figure": "The part is about code: the client set-up and the mapped class are code blocks, and the section \"Compare\" shows the raw and the mapped put side by side.",
   "refs": [{"title": "AWS SDK for Java 2.x: DynamoDB Enhanced Client API", "url": ENH, "kind": "docs"}]},
  {"h": "Storing a payment once when it arrives twice: a conditional write", "body": S2, "figure": FIG2,
   "refs": [{"title": "DynamoDB Developer Guide: condition expressions", "url": COND, "kind": "docs"},
            {"title": "DynamoDB Developer Guide: time to live", "url": TTL, "kind": "docs"}],
   "try": {"title": "Write the same payment three ways", "minutes": 4,
    "steps": ["Keep DynamoDB Local running. Read `ConditionalPutDemo.kt`: a plain put, a conditional put, and a conditional put with the time in the key.",
              "For each way, predict if the second write fails, and how many items stay.",
              "Run the demo with the command of the box."],
    "code": kt(D + "ConditionalPutDemo.kt", "sfz.model.l03.demo.ConditionalPutDemoKt"),
    "expect": "```text\n1. plain put twice: no error, amountMinor is now 9900\n2. conditional put of pay-90001: written\n   again: ConditionalCheckFailedException: The conditional request failed\n3. retry with a time-based key: both conditional puts succeeded, A-2002 now has 2 payments\n```"}},
  {"h": "Reading an account's newest payments: Query, not Scan", "body": S3, "figure": FIG3,
   "refs": [{"title": "DynamoDB Developer Guide: key condition expressions", "url": KEYS, "kind": "docs"},
            {"title": "DynamoDB Developer Guide: filter expressions for Query", "url": FILTER, "kind": "docs"}],
   "try": {"title": "Compare what Query, a filter and Scan read", "minutes": 4,
    "steps": ["Keep DynamoDB Local running. Read `QueryCostDemo.kt`. It asks for the payments of A-0042 three ways.",
              "Predict the items read by each way.",
              "Run the demo. Then stop DynamoDB Local: `docker compose -f env/dynamodb.yml down -v`."],
    "code": kt(D + "QueryCostDemo.kt", "sfz.model.l03.demo.QueryCostDemoKt"),
    "expect": "```text\nA. Query, newest 5:          returned    5, read    5, capacity units 0.5\n     PAY#2026-11-04T12:41:34.000Z#pay-1942\n     PAY#2026-11-04T08:19:54.000Z#pay-1842\nB. Query + filter > 80.00:   returned    4, read   20, capacity units 0.5\nC. Scan + filter on account: returned   20, read 2000, capacity units 20.0\n```\n\nThe counts come from DynamoDB Local 3.3.2 on the test Mac. The units of B are small because 20 small items fit in one 4 KB unit."}},
  {"h": "What an item costs: size, consistency and the partition ceiling", "body": S4, "figure": FIG4,
   "refs": [{"title": "DynamoDB Developer Guide: best practices for partition keys", "url": PARTKEY, "kind": "docs"},
            {"title": "DynamoDB Developer Guide: global secondary indexes", "url": GSI, "kind": "docs"}],
   "try": {"title": "Count the units of three requests", "minutes": 3,
    "steps": ["Use the rules of the part: a write unit is 1 KB, and a read unit is 4 KB.",
              "Compute (a) a put of 300 bytes, (b) a strong `GetItem` of 20 KB, and (c) an eventual `GetItem` of 20 KB.",
              "Compute how many strong reads of the 20 KB item one partition takes each second."],
    "expect": "(a) 1 write unit. (b) 5 read units: 20 KB is five blocks of 4 KB. (c) 2.5 read units. The partition takes 3,000 / 5 = 600 strong reads of that item each second. The DynamoDB docs on partition keys give the same example of 20 KB and 600 reads."}}
 ],
 "analogy": "At a coffee counter, a customer who hears nothing orders again. Each order slip carries the number on the receipt of the customer. Before the barista makes a coffee, the barista looks for that number on the rail and puts the slip there in one move. A second slip with the same number goes in the bin, and the customer gets the first coffee. The receipt number is the idempotency key, and the check and the put in one move is a conditional write. The picture breaks at expiry: a rail keeps no slip for 24 hours, and TTL deletes a claim days late.",
 "in_your_world": "You meet this in each payment API that takes an `Idempotency-Key` header, and in each consumer of a queue that can deliver a message twice. Look for a read followed by a write of the same key in two calls: that is the race of part 3. In DynamoDB code, look for `putItem` with no condition on an item that must be written once, and for a `Scan` in a request path.",
 "mistake": "The usual mistake is a claim key that holds a new value on each retry, such as the arrival time or a fresh UUID. The condition then never sees the first claim, and each retry creates a payment. The demo showed it: two conditional puts both succeeded. Build the claim key from the idempotency key that the client sends, and nothing else.",
 "compare": {
  "title": "One conditional put, two clients",
  "a": {"label": "DynamoDbClient: raw items", "lang": "kotlin",
        "src": "// each value is a typed AttributeValue; numbers go as strings\nlow.putItem { r ->\n    r.tableName(\"payments\")\n        .item(mapOf(\n            \"pk\" to AttributeValue.fromS(\"IDEMP#9f1c\"),\n            \"sk\" to AttributeValue.fromS(\"IDEMP\"),\n            \"paymentId\" to AttributeValue.fromS(\"pay-81723\"),\n            \"expiresAt\" to AttributeValue.fromN(\"1794132000\"),\n        ))\n        .conditionExpression(\"attribute_not_exists(pk) OR expiresAt < :now\")\n        .expressionAttributeValues(mapOf(\":now\" to AttributeValue.fromN(\"1794045600\")))\n}\n"},
  "b": {"label": "Enhanced Client: a mapped class", "lang": "kotlin",
        "src": "// the bean schema turns the object into the same map\nval claim = IdempotencyItem().apply {\n    pk = \"IDEMP#9f1c\"; sk = \"IDEMP\"\n    paymentId = \"pay-81723\"; expiresAt = 1794132000\n}\nclaims.putItem(\n    PutItemEnhancedRequest.builder(IdempotencyItem::class.java)\n        .item(claim)\n        .conditionExpression(\n            Expression.builder()\n                .expression(\"attribute_not_exists(pk) OR expiresAt < :now\")\n                .putExpressionValue(\":now\", AttributeValue.fromN(\"1794045600\"))\n                .build()\n        )\n        .build()\n)\n"},
  "note": "Both send the same PutItem request with the same condition. The Enhanced Client turns the object into attributes and hides nothing else: keys, conditions and pages work the same way. In both, `ConditionalCheckFailedException` says that an item with that key is already there."
 },
 "worked": {
  "title": "Trace a retried payment through createPayment",
  "steps": [
   {"say": "A request comes at 10:00:00 UTC with idempotency key `9f1c` and payment id `pay-81723`. The claim key comes only from the idempotency key. The time goes into `expiresAt`. The fingerprint sums up the request, so a second request that reuses the key with a new body is caught.", "lang": "kotlin",
    "code": "val now = cmd.at.epochSecond                       // 1794045600\nval claim = IdempotencyItem().apply {\n    pk = claimKey(cmd.idempotencyKey)             // IDEMP#9f1c\n    sk = CLAIM_SORT_KEY                           // IDEMP\n    paymentId = cmd.paymentId                     // pay-81723\n    fingerprint = cmd.fingerprint()               // A-1001|M-0042|4250|EUR\n    expiresAt = now + CLAIM_TTL_SECONDS           // 1794132000\n}"},
   {"say": "The conditional put succeeds, so the code writes the payment next. The table holds two items, in two partitions.", "lang": "text",
    "code": "pk            sk                                       attributes\nIDEMP#9f1c    IDEMP                                    paymentId=pay-81723, expiresAt=1794132000\nACCT#A-1001   PAY#2026-11-07T10:00:00.000Z#pay-81723   amountMinor=4250, status=AUTHORIZED"},
   {"say": "The card reader heard nothing, so it sends the same request 3 seconds later. The claim key is the same, the condition finds the live claim, and DynamoDB throws. The catch block reads the claim with a consistent read and compares the fingerprints.", "lang": "kotlin",
    "code": "} catch (e: ConditionalCheckFailedException) {\n    val existing = claims.getItem { r ->\n        r.key(Key.builder().partitionValue(claimKey(cmd.idempotencyKey)).sortValue(CLAIM_SORT_KEY).build())\n        r.consistentRead(true)                    // see the write of the winner\n    }\n    return if (existing.fingerprint == cmd.fingerprint()) CreateResult.Replayed(existing.paymentId)\n           else CreateResult.Mismatch(existing.paymentId)\n}"},
   {"say": "Two more cases, each one a lab test that passed on the test Mac. The same key with a new amount is a `Mismatch`: refuse it. After 25 hours the claim is dead, and `expiresAt < :now` is true, also before TTL deletes it.", "lang": "text",
    "code": "retry, same body, 3 s later    -> Replayed(pay-81723)   nothing written\nsame key, amount 9900          -> Mismatch(pay-81723)   nothing written\nsame key, 25 hours later       -> Created               claim replaced"}
  ]
 },
 "lab": {
  "title": "Store payments in DynamoDB Local, once per idempotency key",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/model/l03/PaymentStore.kt", f"{lab}/main/kotlin/sfz/model/l03/PaymentItems.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.model.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts DynamoDB Local 3.3.2. On the test Mac, all 7 tests failed with `NotImplementedError`.",
   "Read `PaymentItems.kt`: the two item classes, the request and the three results. Change nothing there.",
   "Write `recentPayments` as one Query: `begins_with` on `PAY#`, `scanIndexForward(false)`, and a limit. Two tests pass.",
   "Write `createPayment`: the conditional put of the claim, the payment, and the catch block. All 7 tests pass.",
   "Run the tests two more times. The test with eight workers at once must pass each time."
  ],
  "hints": [
   "The Query condition: `QueryConditional.sortBeginsWith(Key.builder().partitionValue(accountKey(accountId)).sortValue(\"PAY#\").build())`.",
   "`payments.query(request).items()` fetches pages only as you walk it, so `.take(limit)` stops after `limit` items.",
   "If the test with eight workers finds two payments, your claim key holds more than the idempotency key."
  ],
  "done_when": "All 7 tests in `PaymentStoreTest` pass, three runs in a row."
 },
 "drill": {
  "title": "The conditional put of a claim from memory",
  "minutes": 5,
  "prompt": "Close the lesson and the lab. Write the Kotlin that puts the `IdempotencyItem` `claim` into `claims` only if no live claim exists. A live claim has `expiresAt` after `now`. Return `true` if this caller won and `false` if another caller holds the key.",
  "answer": {"lang": "kotlin", "src": "fun tryClaim(claims: DynamoDbTable<IdempotencyItem>, claim: IdempotencyItem, now: Long): Boolean {\n    val unclaimed = Expression.builder()\n        .expression(\"attribute_not_exists(pk) OR expiresAt < :now\")\n        .putExpressionValue(\":now\", AttributeValue.fromN(now.toString()))\n        .build()\n    return try {\n        claims.putItem(\n            PutItemEnhancedRequest.builder(IdempotencyItem::class.java)\n                .item(claim)\n                .conditionExpression(unclaimed)\n                .build()\n        )\n        true                                   // the condition held: the write happened\n    } catch (e: ConditionalCheckFailedException) {\n        false                                  // a live claim exists: nothing was written\n    }\n}\n"}
 },
 "recap": [
  "DynamoDB is a hash map from a partition key to a small map sorted by the sort key: an item collection.",
  "The Enhanced Client maps a Kotlin bean class to an item, and a plain `putItem` replaces an item with the same key.",
  "A conditional put of a claim keyed by the idempotency key lets only the first retry create the payment.",
  "One Query with `begins_with` and `ScanIndexForward = false` reads the newest payments; a filter and a Scan pay for each item that they read.",
  "DynamoDB charges by item size and consistency, and one partition takes at most 1,000 write units a second."
 ],
 "quiz": [
  {"q": "A table has the key `pk` and `sk`. You put (`ACCT#A-1001`, `PAY#...#pay-81723`) with `attribute_not_exists(pk)`. An item with the same `pk` and another `sk` exists. What occurs?",
   "options": ["The write fails, because the `pk` exists in the partition", "The write succeeds: the condition checks only the item of this full key",
               "The write fails, because `pk` is a key and always exists", "The write succeeds and replaces the other item"],
   "answer": 1,
   "why": "The DynamoDB docs say that a condition is checked against the one item of the full key, `pk` and `sk`. No item has this pair, so the condition is true. Other items of the collection share the `pk`, but the condition does not look at them. A put never touches an item with another key."},
  {"q": "An account has 20 payments. A Query on its partition with the filter `amountMinor > 8000` returns 4 items. What did it read?",
   "options": ["4 items, because the filter runs inside the index", "Each item of the table",
               "Nothing until the filter matched, then 4 items", "The 20 items of the account; the filter dropped 16"],
   "answer": 3,
   "why": "A filter runs after the Query reads its run of items. On the test Mac, `QueryCostDemo` read 20 and returned 4. It is not a read of the table: the key condition still keeps the read to one item collection."},
  {"q": "The `expiresAt` of a claim passed two hours ago, and TTL is on. What does a `GetItem` of the claim return now?",
   "options": ["Nothing: TTL deletes an item when it expires", "Perhaps the item: TTL deletes within a few days, so check `expiresAt`",
               "An error that says that the item expired", "The item, with only its key attributes"],
   "answer": 1,
   "why": "The TTL docs say that DynamoDB deletes expired items within a few days. Until then the item is a normal item. So the lab condition accepts `expiresAt < :now`, and the docs suggest a filter to leave expired items out of reads."},
  {"q": "A payment item is 399 KB because it holds a scanned receipt. How many writes of such items can one partition take each second?",
   "options": ["About 1,000, because one write is one unit", "About 400, the units of one write",
               "About 2.5: 1,000 units divided by 400 units", "No limit, because the table is on demand"],
   "answer": 2,
   "why": "On DynamoDB Local, a put of a 399 KB item reported 400 write units. The docs give each partition 1,000 write units a second, so one partition key takes about 2.5 such writes. Store the receipt elsewhere and keep a small item.",
   "from": "model-02"},
  {"q": "Which read can be strongly consistent?",
   "options": ["A Query on a global secondary index with `ConsistentRead` true", "Any read on a table that you pay for by request",
               "A `GetItem` on the table with `ConsistentRead` true", "A Scan with a filter on the sort key"],
   "answer": 2,
   "why": "The table answers a strongly consistent read from the leader. The GSI docs say that a global secondary index supports only eventually consistent reads, because DynamoDB updates it after the table. The way you pay does not change consistency. On DynamoDB Local, the strong read cost twice the eventual one."}
 ],
 "terms": [
  {"term": "Item and attribute", "plain": "A record in DynamoDB, and one named, typed field of it."},
  {"term": "Item collection", "plain": "The items of one partition key, kept sorted by the sort key."},
  {"term": "Enhanced Client", "plain": "The part of the AWS SDK for Java 2.x that maps a class to an item."},
  {"term": "Idempotency key", "plain": "A value that the client makes once for each request and sends again with each retry."},
  {"term": "Condition expression", "plain": "A check on the item of the full key that DynamoDB applies in the same step as the write."},
  {"term": "TTL (time to live)", "plain": "An attribute in Unix seconds after which DynamoDB deletes the item, within a few days."},
  {"term": "Query and Scan", "plain": "A read of one item collection by its key; a read of each item of the table."},
  {"term": "Read and write unit", "plain": "The price of a read of up to 4 KB, or a write of up to 1 KB."}
 ],
 "explain_back": {
  "prompt": "A teammate checks an idempotency key with `getItem` and writes the payment with `putItem` if nothing came back. Explain the problem and the fix.",
  "answer": "Two workers can handle the same request at the same time. Both read, both see no claim, and both write a payment, because the read and the write are two calls. The fix is one call: put a claim keyed by the idempotency key with the condition `attribute_not_exists(pk)`. The second worker gets `ConditionalCheckFailedException`, reads the claim, and returns the first payment id."
 },
 "deeper": {
  "minutes": 10,
  "body": "The lab reads the claim again after a failed condition. PutItem can save that read. With `ReturnValuesOnConditionCheckFailure = ALL_OLD`, the exception carries the item that made the condition fail. The PutItem page of the API reference says that this uses no read units.\n\nA local secondary index keeps the partition key of the table and adds another sort key. It is a second order of the same item collection. A global secondary index has its own partition key and is updated after the table. The lesson \"DynamoDB single-table design and transactions\" builds the indexes of the payments table. It also closes the gap between the claim and the payment."
 },
 "sources": [
  {"title": "DynamoDB Developer Guide: core components", "url": CORE},
  {"title": "DynamoDB Developer Guide: condition expressions", "url": COND},
  {"title": "DynamoDB Developer Guide: time to live", "url": TTL},
  {"title": "DynamoDB Developer Guide: best practices for partition keys", "url": PARTKEY},
  {"title": "AWS SDK for Java 2.x: DynamoDB Enhanced Client API", "url": ENH}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/model03_stage.py)
from model03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
