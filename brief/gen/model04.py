"""Lesson model-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model04.py

The running example: accounts A-1001 and A-2002 in one DynamoDB table (pk, sk, two GSIs), and a transfer of 30.00
between them as one TransactWriteItems. Each output comes from a run on the test Mac (Apple M2 Max) against
DynamoDB Local 3.3.2, or from a source that the text names. Runs and sources: brief/retrofit/model-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
D = f"{lab}/demo/kotlin/sfz/model/l04/demo/"


def kt(name):
    path = D + name + ".kt"
    return {"lang": "kotlin", "title": name + ".kt", "src": read(path), "file": path,
            "run": f"./gradlew :nosql:demo -Pmain=sfz.model.l04.demo.{name}Kt"}


DG = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/"
DEBRIE = "https://www.alexdebrie.com/posts/dynamodb-single-table/"
GSI = DG + "GSI.html"
TXN = DG + "transaction-apis.html"
TWI = "https://docs.aws.amazon.com/amazondynamodb/latest/APIReference/API_TransactWriteItems.html"

# ------------------------------------------------------------------ part 1
S0 = """Keep the account, its payments, its refunds and its ledger lines under one partition key. Then name the sort keys so that one Query returns the account screen.

The account screen of the payments app shows the balance and the newest payments. In PostgreSQL, that is one query with a join. DynamoDB has no joins. With an `accounts` table and a `payments` table, the screen costs two requests, and each new screen adds more.

So the lab puts each kind of item in one table, with the key names `pk` and `sk`. Each item of A-1001 gets `pk = ACCT#A-1001`. Together they are one item collection, kept sorted by `sk`. A `type` attribute tells your code what came back. Alex DeBrie calls this a pre-join: you store the result of the join, and you do not compute it on each read.

The order of the collection comes only from the bytes of the sort keys. The demo `AccountScreenDemo` writes 13 items in a mixed order. A Query on A-1001 returned 10 items: 2 `LEDGER#`, 5 `PAY#`, the `PROFILE` item, then 2 `REFUND#`.

The name `PROFILE` is on purpose. `PA` sorts before `PR`, so the profile sits right after the newest payment. The lesson on DynamoDB basics named the account item `META`, and `M` sorts before `P`. A backward read then meets the account item after each payment.

The demo showed both reads, with `Limit 4`:

1. Backward, no condition on `sk`: `REFUND`, `REFUND`, `PROFILE`, then one payment.
2. Backward, `sk BETWEEN "PAY#" AND "PROFILE"`: `PROFILE`, then the 3 newest payments.

The second read is the screen in one request. With `Limit 21`, it returns the profile and 20 payments. DeBrie is plain about the price: such a table looks "more like machine code than a simple spreadsheet". You cannot read it without the key design next to it.

Next action: start DynamoDB Local, and predict the first item of each backward read before you run the demo."""


def rows(phone):
    ks = ["LEDGER#2026-11-06T17:00:00.000Z#txf-300", "LEDGER#2026-11-07T09:00:00.000Z#txf-301",
          "PAY#2026-11-06T18:40:51.004Z#pay-80911", "PAY#2026-11-07T08:15:03.000Z#pay-81701",
          "PAY#2026-11-07T09:40:27.000Z#pay-81720", "PAY#2026-11-07T10:15:03.120Z#pay-81723",
          "PAY#2026-11-07T10:30:12.000Z#pay-81730", "PROFILE",
          "REFUND#2026-11-07T11:02:00.000Z#ref-12", "REFUND#2026-11-07T12:10:00.000Z#ref-14"]
    if phone:
        ks = [k if k == "PROFILE" else k.split("#")[0] + "#...#" + k.rsplit("#", 1)[1] for k in ks]
    return ks


def coll(wide):
    lab = ("The item collection of ACCT#A-1001: ten sort keys in byte order, LEDGER, PAY, PROFILE, REFUND. "
           "A backward Query with sk BETWEEN PAY# AND PROFILE and Limit 4 reads PROFILE and the three newest payments.")
    W, x0, bw = (700, 60, 440) if wide else (340, 10, 220)
    s = Svg(W, 296, lab)
    s.text(x0, 20, "pk = ACCT#A-1001, sorted by sk", "cap mute", "start")
    s.rect(x0, 30, bw, 256, "card lilac")
    s.rect(x0 + 6, 30 + 4 + 4 * 25, bw - 12, 4 * 25, "card acc")
    for i, k in enumerate(rows(not wide)):
        s.text(x0 + 14, 30 + 21 + i * 25, k, "code", "start")
    ax = x0 + bw + 30
    s.line(ax, 30 + 4 + 8 * 25, ax, 30 + 8 + 4 * 25, "ln", True)
    if wide:
        s.text(ax + 16, 30 + 4 + 6 * 25 - 8, "read backward,", "lbl sm", "start")
        s.text(ax + 16, 30 + 4 + 6 * 25 + 12, "Limit 4", "lbl sm", "start")
    else:
        s.text(ax + 12, 30 + 4 + 6 * 25 - 8, "back-", "lbl sm", "start")
        s.text(ax + 12, 30 + 4 + 6 * 25 + 12, "ward", "lbl sm", "start")
    return s.svg()


FIG0 = figure(
    "PROFILE sorts right after the newest payment, so one backward Query reads the screen",
    "The ten items of A-1001 in the order DynamoDB keeps them. The marked run is what the Query reads, from the bottom up.",
    coll(True), coll(False),
    "`AccountScreenDemo` on DynamoDB Local 3.3.2, test Mac: the read returned PROFILE, pay-81730, pay-81723, pay-81720.")

# ------------------------------------------------------------------ part 2
S1 = """Give a second address to the questions that do not know the account: a global secondary index (GSI). It is a copy of the items under another partition key and sort key.

Two questions of the app have no account id. Support looks up a payment by the number on a receipt. A shop dashboard asks for the FAILED payments of shop M-0042 between 09:00 and 12:00. Without an index, the only way in is a Scan. The lab table has two indexes:

- `byPayment`: partition key `paymentId`, sort key `sk`. Payments and refunds both carry `paymentId`, and `PAY#` sorts before `REFUND#`. One Query returns a payment, then its refunds.
- `byMerchant`: partition key `merchantId`, sort key `status` and then `createdAt`. The query gives the shop and the status with `=`, and a range of `createdAt`.

The second index uses two attributes in its sort key. The GSI docs allow up to four attributes in the partition key and four in the sort key. The docs also give the rule of use: sort key attributes go from left to right, and you cannot skip one. `IndexDemo` asked for `createdAt` with no `status`, and DynamoDB Local refused the Query with a `ValidationException`.

An item that does not have the key attributes of an index is not in that index. Profiles and ledger lines have no `paymentId` and no `merchantId`. The demo counted 13 items in the table, 9 in `byPayment`, and 7 in `byMerchant`. That is a sparse index, and you can use it on purpose.

The copies have a price. The docs say that each write to an indexed item is also one write to each index that holds it. So a payment costs three writes.

DynamoDB updates an index asynchronously, so a payment can be missing from the dashboard for a fraction of a second. A strongly consistent read of an index is not possible. On DynamoDB Local, the request failed with `Consistent reads are not supported on global secondary indexes`. The balance check before a transfer reads the table.

Next action: run `IndexDemo`, and predict how many of the 13 items each index holds."""

IDX = [("table", 13, "13", "mint"), ("byPayment", 9, "9", "butter"), ("byMerchant", 7, "7", "lilac")]
L1 = "Bar chart of items held: the table 13, byPayment 9 (payments and refunds), byMerchant 7 (payments only)."
FIG1 = figure(
    "An index holds only the items that have its key attributes",
    "Items in the table and in each index after the demo wrote 13 items: 2 profiles, 7 payments, 2 refunds, 2 ledger lines.",
    bars(IDX, 13, L1, 2), bars(IDX, 13, L1, 2, wide=False),
    "`IndexDemo` on DynamoDB Local 3.3.2, test Mac. Profiles and ledger lines have no `paymentId` and no `merchantId`.")

# ------------------------------------------------------------------ part 3
S2 = """Send the five writes of a transfer in one `TransactWriteItems`. The docs say that DynamoDB applies all of the actions, or none of them.

A transfer of 30.00 from A-1001 to A-2002 is five writes:

1. The debit: an Update of the A-1001 `PROFILE`, with the condition `balanceMinor >= :amt`.
2. The credit: an Update of the A-2002 `PROFILE`, with the condition `attribute_exists(pk)`.
3. A `LEDGER#` item in the collection of A-1001.
4. A `LEDGER#` item in the collection of A-2002.
5. The claim of the idempotency key, with the condition `attribute_not_exists(pk)`.

Five separate requests can stop after the debit. Then 30.00 has left A-1001 and has not arrived. A `BatchWriteItem` sends many writes in one request, but the docs say that some of them can succeed while others fail.

`TransactWriteItems` takes up to 100 actions on 100 different items. The docs add one account and one Region, and 4 MB for the request. On DynamoDB Local, a request of 101 actions failed with `Member must have length less than or equal to 100`. Two actions on one item failed with `Transaction request cannot include multiple operations on one item`. So a transfer from A-1001 to A-1001 cannot be one transaction.

`TransferDemo` started with 100.00 on A-1001 and sent three transfers:

1. 30.00 with key `k-1`: committed. Balances 7000 and 8000, and A-1001 has 3 ledger lines.
2. 500.00 with key `k-2`: `TransactionCanceledException`. Reason 0, the debit, was `ConditionalCheckFailed`. The other four were `None`.
3. `k-1` again: cancelled, and reason 4, the claim, was `ConditionalCheckFailed`.

After 2 and 3, the balances and the ledger did not change. `cancellationReasons()` has one entry for each action, in the order of the request.

Why a condition, and not a read in Kotlin? Two transfers can both read 100.00, both pass the check, and both write 70.00. DynamoDB checks a condition on the item as it is, in the same step as the write. `SET balanceMinor = balanceMinor - :amt` does the sum on the server.

The same tool closes the gap of the lesson on DynamoDB basics. Put the claim and the payment in one transaction, and a crash cannot leave a claim with no payment.

Next action: run `TransferDemo`, and predict the reason codes of the second and third transfer."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: the payments app sends one TransactWriteItems with five actions to DynamoDB. "
        "DynamoDB checks the five conditions on the items. The debit condition fails because 7000 is less than 50000. "
        "DynamoDB answers TransactionCanceledException with reason ConditionalCheckFailed at index 0, and writes none of the five items.",
        [(("Payments app", "App"), "mint"), ("DynamoDB", "lilac"), (("Five items", "Items"), "butter")],
        [("call", 0, 1, ("TransactWriteItems, 5 actions", "5 actions")),
         ("call", 1, 2, ("check the 5 conditions", "check 5")),
         ("reply*", 2, 1, ("[0] debit: 7000 < 50000", "[0] fails")),
         ("reply", 1, 0, ("TransactionCanceled", "Canceled")),
         ("note", 2, "Nothing written", "stone", ("balances unchanged", "no change"))], wide=wide)


FIG2 = figure(
    "One false condition cancels all five writes",
    "The second transfer of `TransferDemo`: 500.00 from A-1001, which holds 70.00. Time runs from the top to the bottom.",
    fig2(True), fig2(False),
    "`TransferDemo` on DynamoDB Local 3.3.2, test Mac: reasons [ConditionalCheckFailed, None, None, None, None], balances 7000 and 8000 before and after.")

# ------------------------------------------------------------------ part 4
S3 = """Count each item of a transaction twice, and retry with care. The transactions docs give both rules.

The cost first. DynamoDB does two writes underneath for each item of a transaction: one to prepare and one to commit. So the five items of a transfer, each under 1 KB, cost 10 write units, not 5. The docs say that a cancelled transaction also uses that capacity. DynamoDB Local does not copy this: it reported 2.0 units for a transaction of 100 small puts and 2.0 for one of 5. Take the number from the docs.

Transactions collide. If another transaction holds one of the items, DynamoDB cancels yours with the reason `TransactionConflict`. The docs say that the SDK does not retry a cancelled transaction, so your code does. The docs also advise against a transaction that correctness does not need: a small transaction is more likely to succeed.

Know what a transaction does not promise. The docs give two levels:

1. Serializable against `GetItem`, `PutItem`, `UpdateItem`, `DeleteItem` and other transactions: as if it ran alone.
2. Read-committed against `Query`, `Scan` and `BatchGetItem`. A Query during a transfer can see some items changed and others not yet.

To read both accounts at one instant, use `TransactGetItems`. Indexes and DynamoDB Streams get the changes one at a time, the docs say. A stream reader cannot expect the five writes together.

Retries need two guards. The first is the client request token. The docs say that the same request with the same token within 10 minutes returns success and writes nothing. `ClientTokenDemo` showed it: the second call left A-1001 at 7000. The same token with 40.00 instead of 30.00 threw `IdempotentParameterMismatchException`.

The second guard is the claim item. A queue that delivers the transfer again an hour later sends a new request with a new token. Only the condition on the claim stops it.

DeBrie names two cases for more tables. One is a new app whose questions change. The other is GraphQL, where each field makes its own request anyway. The six questions of the payments app are written down, so the lab uses one table.

Next action: run `ClientTokenDemo`, and predict the balance after the second call."""

COSTS = [("5 separate puts", 5, "5", "mint"), ("1 transaction, 5 items", 10, "10", "lilac")]
L3 = "Bar chart of write units for five items under 1 KB: five separate puts 5, one transaction 10."
FIG3 = figure(
    "A transaction of five items costs 10 write units, twice the separate writes",
    "Write units for five items under 1 KB, by the rule of the transactions docs: one prepare and one commit for each item.",
    bars(COSTS, 10, L3, 1), bars(COSTS, 10, L3, 1, wide=False),
    "Arithmetic from the AWS docs, not a run: DynamoDB Local reports 2.0 units for each transaction. A cancelled transaction pays the same.")

# ------------------------------------------------------------------ the record
L = {
 "id": "model-04",
 "format": 2,
 "title": "DynamoDB single-table design and transactions",
 "minutes": 65,
 "goal": "By the end, you can load an account screen with one DynamoDB Query, and add an index for questions that do not know the account. You can also move money between two accounts so that each write happens, or none.",
 "before": [
  {"id": "model-03", "idea": "An item collection is the items of one partition key, sorted by sort key, and a conditional put writes only if its condition holds."},
  {"id": "model-02", "idea": "A second access path is a copy of the data under another key, and each copy costs a write."}
 ],
 "warmup": {
  "q": "The app moves 30.00 from A-1001 to A-2002 with two separate UpdateItem requests. It crashes after the first. What does the table hold?",
  "options": ["Neither change: DynamoDB undoes the first request",
              "Only the debit: each request is saved alone",
              "Both changes: DynamoDB finishes the second request later",
              "Neither change, if both requests carried one transfer id"],
  "answer": 1,
  "why": "Each request is atomic for its own item and for nothing else. DynamoDB does not know that the two belong together, so the debit stays. A group of writes that happen together or not at all is a transaction: `TransactWriteItems` in part 3."
 },
 "sections": [
  {"h": "One request for the whole account screen: single-table design", "body": S0, "figure": FIG0,
   "refs": [{"title": "Alex DeBrie: The What, Why, and When of Single-Table Design with DynamoDB", "url": DEBRIE, "kind": "read"}],
   "try": {"title": "Find the Query that returns the account screen", "minutes": 4,
    "steps": ["From the `labs` folder, start DynamoDB Local: `docker compose -f env/dynamodb.yml up -d`. Leave it running for the other boxes.",
              "Read `AccountScreenDemo.kt`. The table and the 13 items are in `DemoTable.kt`, next to it.",
              "Predict the four sort keys of each backward read, and run the demo with the command of the box."],
    "code": kt("AccountScreenDemo"),
    "expect": "```text\npk = ACCT#A-1001, forward:  (read 10, returned 10)\n  LEDGER#2026-11-06T17:00:00.000Z#txf-300      LEDGER\n  LEDGER#2026-11-07T09:00:00.000Z#txf-301      LEDGER\n  PAY#2026-11-06T18:40:51.004Z#pay-80911       PAYMENT\n  PAY#2026-11-07T08:15:03.000Z#pay-81701       PAYMENT\n  PAY#2026-11-07T09:40:27.000Z#pay-81720       PAYMENT\n  PAY#2026-11-07T10:15:03.120Z#pay-81723       PAYMENT\n  PAY#2026-11-07T10:30:12.000Z#pay-81730       PAYMENT\n  PROFILE                                      ACCOUNT\n  REFUND#2026-11-07T11:02:00.000Z#ref-12       REFUND\n  REFUND#2026-11-07T12:10:00.000Z#ref-14       REFUND\nbackward, Limit 4, no condition on sk:  (read 4, returned 4)\n  REFUND#2026-11-07T12:10:00.000Z#ref-14       REFUND\n  REFUND#2026-11-07T11:02:00.000Z#ref-12       REFUND\n  PROFILE                                      ACCOUNT\n  PAY#2026-11-07T10:30:12.000Z#pay-81730       PAYMENT\nbackward, sk BETWEEN PAY# AND PROFILE, Limit 4:  (read 4, returned 4)\n  PROFILE                                      ACCOUNT\n  PAY#2026-11-07T10:30:12.000Z#pay-81730       PAYMENT\n  PAY#2026-11-07T10:15:03.120Z#pay-81723       PAYMENT\n  PAY#2026-11-07T09:40:27.000Z#pay-81720       PAYMENT\n```"}},
  {"h": "A second address for the same items: global secondary indexes", "body": S1, "figure": FIG1,
   "refs": [{"title": "DynamoDB Developer Guide: global secondary indexes", "url": GSI, "kind": "docs"}],
   "try": {"title": "Read the same items through two indexes", "minutes": 4,
    "steps": ["Keep DynamoDB Local running. Read `IndexDemo.kt`. It queries both indexes and breaks the left-to-right rule on purpose.",
              "Predict the three FAILED payments of M-0042 between 09:00 and 12:00, newest first.",
              "Run the demo with the command of the box."],
    "code": kt("IndexDemo"),
    "expect": "```text\nbyPayment, paymentId = pay-81723:\n  PAYMENT  PAY#2026-11-07T10:15:03.120Z#pay-81723\n  REFUND   REFUND#2026-11-07T11:02:00.000Z#ref-12\n  REFUND   REFUND#2026-11-07T12:10:00.000Z#ref-14\nbyMerchant, M-0042, FAILED, 09:00 to 12:00, newest first:\n  2026-11-07T11:20:45.000Z  pay-81741  A-2002  990\n  2026-11-07T09:55:00.000Z  pay-81724  A-2002  1200\n  2026-11-07T09:40:27.000Z  pay-81720  A-1001  7300\nskip status: RANGE key attributes status must have equality conditions specified in the query because a condition is present on key attribute createdAt\nitems: table 13, byPayment 9, byMerchant 7\n```\n\nThe text of the error comes from DynamoDB Local 3.3.2. The DynamoDB service can word it differently."}},
  {"h": "Moving money: five writes that happen together or not at all", "body": S2, "figure": FIG2,
   "refs": [{"title": "DynamoDB Developer Guide: transactions, how it works", "url": TXN, "kind": "docs"}],
   "try": {"title": "Watch a transfer commit, then fail as a whole", "minutes": 4,
    "steps": ["Keep DynamoDB Local running. Read `TransferDemo.kt`: `transferActions` builds the five actions.",
              "A-1001 starts with 100.00. For each of the three transfers, predict the reason that is not `None`.",
              "Run the demo with the command of the box."],
    "code": kt("TransferDemo"),
    "expect": "```text\nbefore: A-1001 10000, A-2002 5000; A-1001 ledger entries: 2\ntransfer 30.00 with key k-1: committed\n  balances: A-1001 7000, A-2002 8000; A-1001 ledger entries: 3\ntransfer 500.00 with key k-2: TransactionCanceledException\n  [0] debit A-1001   ConditionalCheckFailed\n  [1] credit A-2002  None\n  [2] ledger A-1001  None\n  [3] ledger A-2002  None\n  [4] claim          None\n  balances: A-1001 7000, A-2002 8000; A-1001 ledger entries: 3\nretry of k-1: TransactionCanceledException\n  [0] debit A-1001   None\n  [1] credit A-2002  None\n  [2] ledger A-1001  None\n  [3] ledger A-2002  None\n  [4] claim          ConditionalCheckFailed\n  balances: A-1001 7000, A-2002 8000; A-1001 ledger entries: 3\n```"}},
  {"h": "What a transaction costs, and what it does not promise", "body": S3, "figure": FIG3,
   "refs": [{"title": "DynamoDB API Reference: TransactWriteItems", "url": TWI, "kind": "docs"}],
   "try": {"title": "Send one transaction twice with the same token", "minutes": 3,
    "steps": ["Keep DynamoDB Local running. Read `ClientTokenDemo.kt`: one transfer, sent three times with one token.",
              "Predict the balance of A-1001 after the second call, and what the third call does.",
              "Run the demo. Then stop DynamoDB Local: `docker compose -f env/dynamodb.yml down -v`."],
    "code": kt("ClientTokenDemo"),
    "expect": "```text\nfirst call with the token:        A-1001 = 7000\nsame request, same token again:   A-1001 = 7000  (success, nothing written)\nsame token, amount 40.00:         IdempotentParameterMismatchException\n```"}}
 ],
 "analogy": "Use the supermarket of the lesson on access patterns. One aisle is one account, and the shelf order is the sort key: the store puts the profile shelf right after the newest payments. The stand by the door is an index: staff refill it after the aisle changes, not at once. The checkout is the transaction. The cashier scans five items, and if the card is declined, the whole basket is void and you take nothing home. The picture breaks at the cost: a void basket costs you nothing, and a cancelled transaction still uses write units.",
 "in_your_world": "You meet this in each DynamoDB service that loads a screen with one Query, and in each money move that touches two records. Look for two `updateItem` calls that must happen together: that is the crash of the warm-up. Look for a balance read in code followed by a write: put the check into a condition. Look for code that queries a GSI and expects to see a write that just finished.",
 "mistake": "The usual mistake is a balance check in code before the transaction. Two transfers read the same balance, both pass, and both debit. The fix is the condition `balanceMinor >= :amt` on the debit action, with the sum in the update expression. DynamoDB then checks and changes the item in one step.",
 "compare": {
  "title": "The same transfer: five requests, or one",
  "a": {"label": "Five separate requests", "lang": "kotlin",
        "src": "// each call is atomic for its own item only\nddb.updateItem(debitRequest)        // A-1001 - 3000\n// a crash here: 30.00 has left A-1001 and arrived nowhere\nddb.updateItem(creditRequest)       // A-2002 + 3000\nddb.putItem(ledgerFromRequest)\nddb.putItem(ledgerToRequest)\nddb.putItem(claimRequest)           // a retry cannot tell which steps ran\n"},
  "b": {"label": "One TransactWriteItems", "lang": "kotlin",
        "src": "// all five actions are known before the request is sent\nddb.transactWriteItems {\n    it.transactItems(\n        debit,       // Update A-1001 PROFILE, if balanceMinor >= :amt\n        credit,      // Update A-2002 PROFILE, if attribute_exists(pk)\n        ledgerFrom,  // Put LEDGER#...#txf-k-1 for A-1001\n        ledgerTo,    // Put LEDGER#...#txf-k-1 for A-2002\n        claim,       // Put IDEMP#k-1, if attribute_not_exists(pk)\n    )\n}   // one false condition: TransactionCanceledException, nothing written\n"},
  "note": "The left side can stop between any two calls, and each stop leaves a different state. The right side has two outcomes only: all five items, or none. It has no reads in the middle, only conditions that DynamoDB checks, and at most 100 actions. It costs two write units for each small item."
 },
 "worked": {
  "title": "Read the cancellation reasons of three transfers",
  "steps": [
   {"say": "A-1001 holds 10000 cents and A-2002 holds 5000. The first transfer moves 3000 with key `k-1`. Each condition holds, so DynamoDB writes the five items.", "lang": "text",
    "code": "transfer 30.00 with key k-1: committed\n  balances: A-1001 7000, A-2002 8000; A-1001 ledger entries: 3"},
   {"say": "The second asks for 50000 with key `k-2`. The debit condition `balanceMinor >= :amt` is false, because 7000 is less than 50000. Reason 0 says so. The other four actions were fine, and they are not written either.", "lang": "text",
    "code": "transfer 500.00 with key k-2: TransactionCanceledException\n  [0] debit A-1001   ConditionalCheckFailed\n  [1] credit A-2002  None   ... [4] claim None"},
   {"say": "The third sends `k-1` again, as a client that heard no answer. The claim `IDEMP#k-1` exists, so reason 4 fails. The debit passes this time, because 7000 covers 3000, but the transaction writes nothing.", "lang": "text",
    "code": "retry of k-1: TransactionCanceledException\n  [0] debit A-1001   None   ... [4] claim ConditionalCheckFailed"},
   {"say": "The lab solution of `transfer` turns the reasons into a result, in this order. Check the claim first: a retry can fail the debit too, and it is still a replay.", "lang": "kotlin",
    "code": "val reasons = e.cancellationReasons()\nfun failed(i: Int) = reasons.getOrNull(i)?.code() == \"ConditionalCheckFailed\"\nreturn when {\n    failed(4) -> TransferResult.Replayed(reasons[4].item().getValue(\"transferId\").s())\n    failed(0) -> if (reasons[0].item().isNullOrEmpty()) TransferResult.UnknownAccount else TransferResult.InsufficientFunds\n    failed(1) -> TransferResult.UnknownAccount\n    reasons.any { it.code() == \"TransactionConflict\" } -> TransferResult.Conflict\n    else -> throw e\n}"}
  ]
 },
 "lab": {
  "title": "Put the payments app in one table, then move money all at once",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/model/l04/PaymentsTable.kt", f"{lab}/main/kotlin/sfz/model/l04/PaymentsModel.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.model.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts DynamoDB Local 3.3.2. On the test Mac, 8 of 9 failed with `NotImplementedError`, and the given test passed.",
   "Read `PaymentsModel.kt` and `paymentWithRefunds` in `PaymentsTable.kt`. That Query on an index is the model for yours.",
   "Write `accountView`: one Query, `sk BETWEEN \"PAY#\" AND \"PROFILE\"`, backward, `limit + 1`, strongly consistent. Two tests pass.",
   "Write `merchantPayments`: one Query on `byMerchant`, `=` on shop and status, a range on `createdAt`, newest first.",
   "Write `transfer`: five actions in the order of its KDoc, one `transactWriteItems`, and a `when` over the reasons. Run all 9 tests three times."
  ],
  "hints": [
   "The key condition of `accountView` is `pk = :pk AND sk BETWEEN :first AND :last`. `Keys.s(...)` and `Keys.n(...)` build values.",
   "`status` is a reserved word. Write `#status` and add `.expressionAttributeNames(mapOf(\"#status\" to \"status\"))`.",
   "If the overdraw test finds a claim item, the claim went in its own request, not in the transaction."
  ],
  "done_when": "All 9 tests in `PaymentsTableTest` pass, three runs in a row."
 },
 "drill": {
  "title": "The debit action from memory",
  "minutes": 4,
  "prompt": "Close the lesson and the lab. Write the `TransactWriteItem` that takes 30.00 from the A-1001 `PROFILE` only if the balance covers it. Return the old item when the condition fails.",
  "answer": {"lang": "kotlin", "src": "val debit = TransactWriteItem.builder().update(\n    Update.builder().tableName(\"payments\")\n        .key(mapOf(\"pk\" to AttributeValue.fromS(\"ACCT#A-1001\"), \"sk\" to AttributeValue.fromS(\"PROFILE\")))\n        .updateExpression(\"SET balanceMinor = balanceMinor - :amt\")   // the sum happens on the server\n        .conditionExpression(\"balanceMinor >= :amt\")                 // checked in the same step\n        .expressionAttributeValues(mapOf(\":amt\" to AttributeValue.fromN(\"3000\")))\n        .returnValuesOnConditionCheckFailure(ReturnValuesOnConditionCheckFailure.ALL_OLD)\n        .build()\n).build()\n"}
 },
 "recap": [
  "One partition key holds the account, its payments, refunds and ledger lines, and `PROFILE` sorts after `PAY#`, so one backward Query reads the screen.",
  "A global secondary index copies the items that have its key attributes, costs a write for each, lags, and gives no strong reads.",
  "`TransactWriteItems` applies up to 100 actions on different items, all or none, and `cancellationReasons()` names the action that failed.",
  "A transaction costs two writes for each item, also when cancelled, and a token and a claim together make its retries safe."
 ],
 "quiz": [
  {"q": "The collection of A-1001 holds `LEDGER#`, `PAY#`, `PROFILE` and `REFUND#` items. A backward Query with no condition on `sk` and `Limit 4` runs. Which item comes back first?",
   "options": ["The PROFILE item", "The newest payment", "The oldest ledger line", "The newest refund"],
   "answer": 3,
   "why": "A backward Query starts at the largest sort key, and `R` sorts after `P`. On the test Mac, `AccountScreenDemo` returned `REFUND#...ref-14` first. Only the condition `BETWEEN \"PAY#\" AND \"PROFILE\"` cuts the refunds off."},
  {"q": "A `TransactWriteItems` has five actions, and the condition of action 0 is false. What did DynamoDB write?",
   "options": ["Actions 1 to 4", "Nothing; the reasons say ConditionalCheckFailed at 0 and None for the rest",
               "Nothing yet; the SDK retries until the condition holds", "Action 0 with its old value, and 1 to 4 as sent"],
   "answer": 1,
   "why": "One false condition cancels the transaction. `TransferDemo` showed it: the 500.00 transfer left both balances and the ledger as they were. The docs say that the SDK does not retry a cancelled transaction."},
  {"q": "A shop dashboard queries `byMerchant` right after a payment was written, and the payment is missing. What helps?",
   "options": ["Read again shortly, or read the table if the caller must see the write", "Set `ConsistentRead` to true on the index Query",
               "Write the payment again", "Add the profile items to the index"],
   "answer": 0,
   "why": "DynamoDB updates an index asynchronously. A strong read of an index fails: DynamoDB Local answered `Consistent reads are not supported on global secondary indexes`. Only the table gives a strong read."},
  {"q": "A transfer is one transaction of five items under 1 KB. Its debit condition fails. How many write units does it use?",
   "options": ["0, because nothing was written", "5, one for each item", "10, two for each item, also when cancelled", "10 if it commits, and 5 if not"],
   "answer": 2,
   "why": "The transactions docs say that each item costs a prepare and a commit, and that a cancelled transaction uses the same capacity. DynamoDB Local does not show this: it reports 2.0 for each transaction."},
  {"q": "In the lesson on DynamoDB basics, the claim and the payment were two puts. Which change stops a crash from leaving a claim with no payment?",
   "options": ["Make the payment put conditional too", "Put both in one `TransactWriteItems`",
               "Write the payment first, then the claim", "Set a TTL on the payment"],
   "answer": 1,
   "why": "Two puts are two requests, and a crash can fall between them in either order. One transaction writes both items or neither. The claim keeps its condition inside the transaction.",
   "from": "model-03"}
 ],
 "terms": [
  {"term": "Single-table design", "plain": "Several kinds of item in one table, with sort keys named so that each screen is one Query."},
  {"term": "Global secondary index (GSI)", "plain": "A copy of the items under another key, which DynamoDB updates after each write."},
  {"term": "Sparse index", "plain": "An index that holds only the items that have its key attributes."},
  {"term": "Transaction", "plain": "A group of writes that happen together or not at all: `TransactWriteItems`, up to 100 actions."},
  {"term": "Cancellation reasons", "plain": "The list in `TransactionCanceledException`, one entry for each action, in the order sent."},
  {"term": "Client request token", "plain": "An id that makes DynamoDB answer an identical repeat within 10 minutes without writing again."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the payments app keeps four kinds of item in one table, and why a transfer cannot be two updates. Explain both.",
  "answer": "DynamoDB has no joins, so each table that a screen reads is one more request. In one table, the items of an account share one partition key, and the sort keys put the profile right after the newest payments. One backward Query reads the screen. A transfer as two updates is two requests, and a crash between them loses the money. One `TransactWriteItems` writes the debit, the credit, both ledger lines and the claim, or none of them. It costs two write units for each item."
 },
 "deeper": {
  "minutes": 10,
  "body": "Before multi-attribute keys, a design glued two values into one attribute, such as `FAILED#2026-11-07T09:40:27Z`. Code then had to keep it in step with `status`. The GSI docs now let you name up to four attributes in each half of an index key.\n\n`TransactGetItems` is the read side: up to 100 Get actions, read at one instant. Use it for a statement that must show both sides of a transfer in one state.\n\nThe docs also say that a transaction gives its guarantees only in the Region where you called it. With global tables, another Region can see part of a transaction while it copies the changes. The lesson \"DynamoDB under the hood: partitions, routers and capacity\" opens up the machines behind these requests."
 },
 "sources": [
  {"title": "Alex DeBrie, The What, Why, and When of Single-Table Design with DynamoDB", "url": DEBRIE},
  {"title": "DynamoDB Developer Guide: transactions, how it works", "url": TXN},
  {"title": "DynamoDB Developer Guide: global secondary indexes", "url": GSI},
  {"title": "DynamoDB API Reference: TransactWriteItems", "url": TWI}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/model04_stage.py)
from model04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
