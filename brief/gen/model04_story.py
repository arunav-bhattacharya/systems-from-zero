#!/usr/bin/env python3
"""The story video of model-04, "DynamoDB single-table design and transactions": writes content/story/model-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/model04_stage.py): the same supermarket, the
same people and the same objects, and it plays alone.

The plan:
- The place: your supermarket of model-01 and model-02. Aisle A-1001 holds one account, aisle A-2002 another, a stand by the door holds a second order of the goods, and Ben runs the checkout.
- The people: Anna, who opens the account screen and moves money, and Ben, the cashier at the checkout.
- The stake: with two tables the account screen costs two requests; five separate writes of a transfer can stop after the debit, so 30.00 leaves A-1001 and never arrives.
- Steps 1 to 3 (part 1): two tables cost two requests; one item collection per account, pk and sk, a pre-join; PA sorts before PR, so one backward read between PAY# and PROFILE gives the screen.
- Steps 4 to 6 (part 2): questions with no account; the GSIs byPayment and byMerchant; left to right, sparse (13, 9, 7); three writes per payment, asynchronous, no strong read.
- Steps 7 to 11 (part 3): five writes of a transfer; five separate requests stop after the debit (a sequence diagram); one TransactWriteItems; the demo: commit, cancel with reason 0, cancel with reason 4; the limits (100 actions, one item once); a condition, not a read in Kotlin (a sequence diagram).
- Steps 12 to 14 (part 4): 10 write units for 5 items, also when cancelled; conflicts; read-committed for a Query; the client request token and the claim item.
- Steps 15 and 16: how to do it (the PaymentsTable lab); the return.
- The first fix that fails: five separate requests, or a batch, which can partly succeed.
- The turn: one basket of five writes at the checkout (TransactWriteItems), each with its condition: one false condition voids the whole basket.
- The real thing: AccountScreenDemo, IndexDemo, TransferDemo, the raw transaction limits, ClientTokenDemo and PaymentsTable.transfer, in code panels.
- The cost or the limit: the picture breaks at the cost (a void basket costs nothing; five items cost 10 write units, also when cancelled); a Query can see half a transfer; an index lags and has no strong read.
- The return: the account screen is one read again, and a retry with the same key writes nothing. In your code, look for the writes that must share one basket, and for a check in Kotlin before a write.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model04_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-model-01/m04")
RUN2 = Path("/private/tmp/claude-501/s/381706443992/scratchpad/sv-model01")
LESSON = json.loads((ROOT / "content/lessons/model-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "table": (LAB / "solution/kotlin/sfz/model/l04/PaymentsTable.kt").read_text(),
    "model": (LAB / "solution/kotlin/sfz/model/l04/PaymentsModel.kt").read_text(),
    "tdemo": (LAB / "demo/kotlin/sfz/model/l04/demo/TransferDemo.kt").read_text(),
    "ctd": (LAB / "demo/kotlin/sfz/model/l04/demo/ClientTokenDemo.kt").read_text(),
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


C_1, C_2, R_S = "c1", "c2", "rs"
BASE = ["stand", "a1", "a2", "ben", "anna", "coins"]
FIVE = {"coins": {"stacks": [5]}}
TEN = {"coins": {"stacks": [10]}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_SPLIT = seq(["Transfer code", "A-1001", "A-2002", "Ledger"], [
    {"from": "Transfer code", "to": "A-1001", "label": "debit 30.00"},
    {"from": "A-1001", "to": "Transfer code", "label": "OK", "kind": "reply"},
    {"from": "Transfer code", "to": "A-2002", "label": "credit 30.00: lost", "kind": "async"},
    {"from": "Transfer code", "to": "Ledger", "label": "two ledger lines: lost", "kind": "async"},
], label="Five separate requests: the process stops after the debit, and the money never arrives")

SEQ_RACE = seq(["Transfer 1", "A-1001 profile", "Transfer 2"], [
    {"from": "Transfer 1", "to": "A-1001 profile", "label": "read balance"},
    {"from": "A-1001 profile", "to": "Transfer 1", "label": "10000", "kind": "reply"},
    {"from": "Transfer 2", "to": "A-1001 profile", "label": "read balance"},
    {"from": "A-1001 profile", "to": "Transfer 2", "label": "10000", "kind": "reply"},
    {"from": "Transfer 1", "to": "A-1001 profile", "label": "write 7000"},
    {"from": "Transfer 2", "to": "A-1001 profile", "label": "write 7000"},
], label="A check in Kotlin: both transfers read 100.00, both pass, and both write 70.00")

STORY = {
    "slug": "model-04", "lesson": "model-04", "section": 0,
    "title": "One aisle per account, one basket per transfer: single-table design and transactions",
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
        # ================= part 1: single-table design
        {"part": 0, "title": "Two tables make the account screen cost two requests",
         "chips": ["`accounts` and `payments` tables", "Two requests for one screen", "Each new screen adds more"],
         "show": BASE, "set": FIVE,
         "beats": [
             {"say": "Back in your supermarket, aisle `A-1001` holds one account, and aisle `A-2002` holds another.",
              "voice": "Back in your supermarket, the left aisle holds account A one zero zero one. The right aisle holds another account.",
              "mark": ["a1", "a2"]},
             {"say": "Anna owns account `A-1001`. Ben runs the checkout, where each basket is paid at once.",
              "voice": "Anna owns account A one zero zero one. Ben runs the checkout, where each basket is paid at once.",
              "mark": ["anna", "ben"]},
             {"say": "Anna opens the account screen: the balance and the newest payments. In PostgreSQL, that is one query with a join.",
              "mark": ["anna"], "notes": [["top", "the account screen", "sand"]]},
             {"say": "DynamoDB has no joins. With an `accounts` table and a `payments` table, the screen costs two requests.",
              "voice": "Dynamo D B has no joins. With an accounts table and a payments table, the screen costs two requests.",
              "mark": ["anna"], "notes": [["top", "two tables: two requests", "danger"]]},
             {"say": "And when Anna moves money, five writes must all happen, or none. Today they can stop half way.",
              "mark": ["ben"], "notes": [["right", "five writes, half done", "danger"]]},
         ]},
        {"part": 0, "title": "The whole account goes in one aisle",
         "chips": ["`pk = ACCT#A-1001` on each item", "A Query returns 10 items", "Only the key tells you the type"],
         "show": BASE, "set": FIVE,
         "code": {"title": "Output of AccountScreenDemo", "lines": cut("run_AccountScreenDemo box0",
             "pk = ACCT#A-1001, forward:",
             "  (read 10, returned 10)",
             "  LEDGER#2026-11-06T17:00:00.000Z#txf-300",
             "  PAY#2026-11-06T18:40:51.004Z#pay-80911",
             "  PAY#2026-11-07T10:30:12.000Z#pay-81730",
             "  PROFILE",
             "  REFUND#2026-11-07T11:02:00.000Z#ref-12")},
         "beats": [
             {"say": "So the lab puts each kind of item in one table, with the key names `pk` and `sk`.",
              "voice": "So the lab puts each kind of item in one table, with the key names P K and S K.",
              "mark": ["a1"]},
             {"say": "Each item of the account gets `pk = ACCT#A-1001`. Together they are one aisle: one item collection, sorted by `sk`.",
              "voice": "Each item of the account gets the same partition key. Together they are one aisle: one item collection, sorted by the sort key.",
              "mark": ["a1"], "line": [0], "notes": [["left", "one aisle: one collection", "sand"]]},
             {"say": "A `type` attribute tells your code what came back. Alex DeBrie calls this a pre-join: you store the result of the join.",
              "voice": "A type attribute tells your code what came back. Alex DeBrie calls this a pre-join: you store the result of the join.",
              "mark": ["a1"]},
             {"say": "The demo writes 13 items in a mixed order. A Query on `A-1001` returned 10 items.",
              "voice": "The demo writes thirteen items in a mixed order. A Query on the account returned ten items.",
              "mark": ["a1"], "line": [1]},
             {"say": "First 2 ledger lines, then 5 payments, the profile, then 2 refunds. The order comes only from the bytes of the labels.",
              "voice": "First two ledger lines, then five payments, the profile, then two refunds. The order comes only from the bytes of the labels.",
              "mark": ["a1"], "line": [2, 3, 4, 5, 6], "notes": [["left", "LEDGER, PAY, PROFILE, REFUND", "mint"]]},
         ]},
        {"part": 0, "title": "One backward read returns the whole screen",
         "chips": ["`sk BETWEEN \"PAY#\" AND \"PROFILE\"`", "`PROFILE`, then the 3 newest", "The table reads like machine code"],
         "show": BASE, "set": FIVE,
         "code": {"title": "Output of AccountScreenDemo", "lines": cut("run_AccountScreenDemo box0",
             "backward, Limit 4, no condition on sk:",
             "  REFUND#2026-11-07T12:10:00.000Z#ref-14",
             "  REFUND#2026-11-07T11:02:00.000Z#ref-12",
             "  PROFILE",
             "backward, sk BETWEEN PAY# AND PROFILE, ...",
             "  PROFILE",
             "  PAY#2026-11-07T10:30:12.000Z#pay-81730",
             "  PAY#2026-11-07T10:15:03.120Z#pay-81723")},
         "beats": [
             {"say": "The name `PROFILE` is on purpose. `PA` sorts before `PR`, so the profile stands right after the newest payment.",
              "voice": "The name profile is on purpose. P A sorts before P R, so the profile stands right after the newest payment.",
              "mark": ["a1"]},
             {"say": "Make a guess: a backward read of four, with no condition on the label. What comes first?",
              "mark": ["anna"]},
             {"say": "Two refunds, then the profile, then one payment. The refunds stand at the end of the aisle.",
              "mark": ["anna"], "line": [0, 1, 2, 3], "move": [[R_S, "back", 0, "back"]]},
             {"say": "Now a backward read between `PAY#` and `PROFILE`. It returned the profile, then the 3 newest payments.",
              "voice": "Now a backward read between the payment prefix and profile. It returned the profile, then the three newest payments.",
              "mark": ["anna"], "line": [4, 5, 6, 7], "notes": [["left", "PROFILE, then 3 payments", "mint"]]},
             {"say": "With a limit of 21, that is the screen in one request. The price: without the key design, nobody can read the table.",
              "voice": "With a limit of twenty-one, that is the screen in one request. The price: without the key design, nobody can read the table.",
              "mark": ["a1"], "notes": [["top", "one request, hard to read", "plain"]]},
         ]},
        # ================= part 2: global secondary indexes
        {"part": 1, "title": "The stand by the door holds a second order",
         "chips": ["The GSIs `byPayment` and `byMerchant`", "A payment, then its refunds", "Without an index: a Scan"],
         "show": BASE, "set": FIVE,
         "code": {"title": "Output of IndexDemo", "lines": cut("run_IndexDemo box1",
             "byPayment, paymentId = pay-81723:",
             "  PAYMENT  PAY#2026-11-07T10:15:03.120Z#...",
             "  REFUND   REFUND#2026-11-07T11:02:00...",
             "byMerchant, M-0042, FAILED, ...",
             "  ...09:00 to 12:00, newest first:",
             "  2026-11-07T11:20:45.000Z  pay-81741  ...",
             "  2026-11-07T09:55:00.000Z  pay-81724  ...",
             "  2026-11-07T09:40:27.000Z  pay-81720  ...")},
         "beats": [
             {"say": "Two questions have no account id. Support has only a receipt number, and a shop dashboard asks for its failed payments of one morning.",
              "mark": ["stand"]},
             {"say": "Without a second order, the only way in is a Scan of the whole floor.",
              "mark": ["stand"], "notes": [["top", "no account id: a Scan", "danger"]]},
             {"say": "So a stand by the door holds copies of the items in a second order. That is a global secondary index, or GSI.",
              "voice": "So a stand by the door holds copies of the items in a second order. That is a global secondary index, or G S I.",
              "mark": ["stand"], "move": [[R_S, "slow", 0]], "notes": [["right", "the stand: an index", "sand"]]},
             {"say": "The index `byPayment` has the payment id as its key. One Query returns the payment, then its refunds.",
              "voice": "The index by payment has the payment id as its key. One Query returns the payment, then its refunds.",
              "mark": ["stand"], "line": [0, 1, 2]},
             {"say": "The index `byMerchant` sorts by status, then time. It returned the 3 failed payments of shop `M-0042`, newest first.",
              "voice": "The index by merchant sorts by status, then time. It returned the three failed payments of the shop, newest first.",
              "mark": ["stand"], "line": [3, 4, 5, 6, 7]},
         ]},
        {"part": 1, "title": "The stand keeps only items with its key",
         "chips": ["Sort key: left to right", "13 items; 9 and 7 in the indexes", "Skip `status`: refused"],
         "show": BASE, "set": FIVE,
         "code": {"title": "Output of IndexDemo", "lines": cut("run_IndexDemo box1",
             "skip status: RANGE key attributes status",
             "  must have equality conditions specified",
             "  in the query because a condition is",
             "  present on key attribute createdAt",
             "items: table 13, byPayment 9, byMerchant 7")},
         "beats": [
             {"say": "The sort key of `byMerchant` has two attributes. The docs allow up to four in each part of the key.",
              "voice": "The sort key of the merchant index has two attributes. The docs allow up to four in each part of the key.",
              "mark": ["stand"]},
             {"say": "You use them from left to right, and you cannot skip one. Make a guess: a Query on the time with no status?",
              "mark": ["stand"]},
             {"say": "DynamoDB Local refused it with a validation error: the status must have an equality condition.",
              "voice": "Dynamo D B Local refused it with a validation error: the status must have an equality condition.",
              "mark": ["stand"], "line": [0, 1, 2, 3], "notes": [["right", "skip status: refused", "danger"]]},
             {"say": "An item with no key attribute of an index stays off that stand. Profiles and ledger lines have no payment id.",
              "mark": ["a1"]},
             {"say": "The demo counted 13 items in the table, 9 in one index and 7 in the other. That is a sparse index.",
              "voice": "The demo counted thirteen items in the table, nine in one index and seven in the other. That is a sparse index.",
              "mark": ["stand"], "line": [4], "notes": [["left", "13 items: 9 and 7", "plain"]]},
         ]},
        {"part": 1, "title": "Staff refill the stand later, not at once",
         "chips": ["One write to each index too", "A payment costs three writes", "No strong read on an index"],
         "show": BASE, "set": FIVE,
         "code": {"title": "A strong read of an index, DynamoDB Local", "lines": cut("run_tx",
             "GSI consistent:",
             "  \"Consistent reads are not supported",
             "  on global secondary indexes\"")},
         "beats": [
             {"say": "The copies have a price. Each write to an indexed item is also one write to each index that holds it.",
              "mark": ["coins"]},
             {"say": "So a payment costs three writes: one to the table, and one to each index.",
              "mark": ["coins"], "set": {"coins": {"stacks": [8]}}, "notes": [["right", "a payment: three writes", "danger"]]},
             {"say": "Staff refill the stand after the aisle changes, not at once. DynamoDB updates an index asynchronously.",
              "voice": "Staff refill the stand after the aisle changes, not at once. Dynamo D B updates an index asynchronously.",
              "mark": ["stand"], "move": [[R_S, "slow", 0], [R_S, "slow", 700]]},
             {"say": "So the dashboard can show a payment a fraction of a second late. A strong read of an index failed.",
              "mark": ["stand"], "line": [0, 1, 2], "notes": [["top", "no strong read: an index", "danger"]]},
             {"say": "So the balance check before a transfer reads the aisle, not the stand. Now Anna moves money.",
              "mark": ["a1"]},
         ]},
        # ================= part 3: transactions
        {"part": 2, "title": "Five separate requests stop after the debit",
         "chips": ["A debit, a credit, two ledger lines, a claim", "The process stops after the debit", "A batch can partly succeed"],
         "flat": {"svg": SEQ_SPLIT},
         "beats": [
             {"say": "Anna moves 30.00 from `A-1001` to `A-2002`. That is five writes: a debit, a credit, two ledger lines and a claim.",
              "voice": "Anna moves thirty from her account to the other account. That is five writes: a debit, a credit, two ledger lines and a claim.",
              "n": 0},
             {"say": "First plan: five separate requests. The debit goes through, and the code gets its answer.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then the process stops. The credit and the two ledger lines are lost.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Now 30.00 has left `A-1001`, and it has not arrived.",
              "voice": "Now thirty has left Anna's account, and it has not arrived.",
              "n": 4, "hi": ["m2"]},
             {"say": "A batch write sends many writes in one request. But the docs say that some of them can succeed while others fail.",
              "n": 4},
         ]},
        {"part": 2, "title": "Ben scans all five writes in one basket",
         "chips": ["`TransactWriteItems` with 5 actions", "Each write has its condition", "One false condition: all void"],
         "show": BASE, "set": FIVE,
         "callout": ["insight", "Rule", "Put the writes that must agree in one transaction, each with its condition."],
         "code": {"title": "TransferDemo.kt, transferActions", "lines": cut("tdemo",
             ".updateExpression(\"SET balanceMinor = ...",
             "  ...balanceMinor - :amt\")",
             ".conditionExpression(\"balanceMinor >= :amt\")",
             ".conditionExpression(\"attribute_exists(pk)\")",
             "ledger(from, -amount),",
             "ledger(to, amount),",
             ".conditionExpression(",
             "  \"attribute_not_exists(pk)\")")},
         "beats": [
             {"say": "So Ben scans all five writes in one basket. If the card fails, the whole basket is void.",
              "mark": ["ben"], "move": [[C_1, "write", 0], [C_2, "write", 300]], "notes": [["top", "one basket: all or nothing", "mint"]]},
             {"say": "In the code, the basket is one `TransactWriteItems`. The docs say that DynamoDB applies all of the actions, or none of them.",
              "voice": "In the code, the basket is one transact write items call. The docs say that Dynamo D B applies all of the actions, or none of them.",
              "mark": ["ben"]},
             {"say": "The debit has the condition that the balance is enough. The server does the sum.",
              "mark": ["a1"], "line": [0, 1, 2]},
             {"say": "The credit needs an account that exists. Then come two ledger lines, one in each aisle.",
              "mark": ["a2"], "line": [3, 4, 5]},
             {"say": "Last comes the claim of the idempotency key, with the condition that it is new.",
              "mark": ["ben"], "line": [6, 7]},
         ]},
        {"part": 2, "title": "A declined card voids the whole basket",
         "chips": ["30.00 committed: 7000 and 8000", "500.00: reason 0 failed", "The retry of k-1: reason 4"],
         "show": BASE, "set": FIVE,
         "code": {"title": "Output of TransferDemo", "lines": cut("run_TransferDemo box2",
             "transfer 30.00 with key k-1: committed",
             "  balances: A-1001 7000, A-2002 8000; ...",
             "transfer 500.00 with key k-2: ...",
             "  [0] debit A-1001   ConditionalCheckFailed",
             "  [1] credit A-2002  None",
             "retry of k-1: TransactionCanceledException",
             "  [4] claim          ConditionalCheckFailed",
             "  balances: A-1001 7000, A-2002 8000; ...")},
         "beats": [
             {"say": "The demo starts with 100.00 on `A-1001`. The transfer of 30.00 with key `k-1` committed.",
              "voice": "The demo starts with one hundred on Anna's account. The transfer of thirty with the first key committed.",
              "mark": ["ben"], "line": [0], "move": [[C_1, "write", 0], [C_2, "write", 300]]},
             {"say": "The balances became 7000 and 8000 cents, and `A-1001` got a third ledger line.",
              "voice": "The balances became seven thousand and eight thousand cents, and Anna's account got a third ledger line.",
              "mark": ["a1", "a2"], "line": [1], "notes": [["top", "committed: 7000 and 8000", "mint"]]},
             {"say": "Then Anna sends 500.00, more than she has. The transaction was cancelled, and reason 0, the debit, failed its condition.",
              "voice": "Then Anna sends five hundred, more than she has. The transaction was cancelled, and reason zero, the debit, failed its condition.",
              "mark": ["ben"], "line": [2, 3], "move": [[C_1, "kill", 0]],
              "notes": [["left", "reason 0: ConditionalCheckFailed", "plain"]]},
             {"say": "The other four reasons were none. One reason comes for each action, in the order of the request.",
              "mark": ["ben"], "line": [4]},
             {"say": "Then key `k-1` again: cancelled, and reason 4, the claim, failed. After both, the balances and the ledger did not change.",
              "voice": "Then the first key again: cancelled, and reason four, the claim, failed. After both, the balances and the ledger did not change.",
              "mark": ["ben"], "line": [5, 6, 7], "move": [[C_2, "kill", 0]]},
         ]},
        {"part": 2, "title": "A basket holds 100 actions, each item once",
         "chips": ["Up to 100 actions, 4 MB", "101 actions: refused", "One item twice: refused"],
         "show": BASE, "set": FIVE,
         "code": {"title": "Raw requests to DynamoDB Local", "lines": cut("run_tx",
             "101 actions: ...",
             "  \"Member must have length less than",
             "  or equal to 100\"",
             "same item twice: ...",
             "  \"Transaction request cannot include",
             "  multiple operations on one item\"")},
         "beats": [
             {"say": "A basket has limits: up to 100 actions on 100 different items. The docs add one account, one Region, and 4 MB.",
              "voice": "A basket has limits: up to one hundred actions on one hundred different items. The docs add one account, one Region, and four megabytes.",
              "mark": ["ben"]},
             {"say": "On DynamoDB Local, a request of 101 actions failed. The member must have a length of 100 or less.",
              "voice": "On Dynamo D B Local, a request of one hundred one actions failed. The member must have a length of one hundred or less.",
              "mark": ["ben"], "line": [0, 1, 2], "notes": [["right", "101 actions: refused", "danger"]]},
             {"say": "Two actions on one item also failed. So a transfer from `A-1001` to `A-1001` cannot be one transaction.",
              "voice": "Two actions on one item also failed. So a transfer from an account to the same account cannot be one transaction.",
              "mark": ["a1"], "line": [3, 4, 5], "notes": [["left", "one item twice: refused", "danger"]]},
         ]},
        {"part": 2, "title": "A check in Kotlin lets two transfers through",
         "chips": ["Read, check, then write", "Both read 100.00", "Both write 70.00"],
         "flat": {"svg": SEQ_RACE},
         "beats": [
             {"say": "Why a condition, and not a read in Kotlin? Look at two transfers of 30.00 at the same time.",
              "voice": "Why a condition, and not a read in Kotlin? Look at two transfers of thirty at the same time.",
              "n": 0},
             {"say": "Transfer one reads the balance: 10000 cents.",
              "voice": "Transfer one reads the balance: ten thousand cents.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Transfer two reads the same balance before the first one writes.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Both pass the check, and both write 7000. One transfer of money is lost.",
              "voice": "Both pass the check, and both write seven thousand. One transfer of money is lost.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "DynamoDB checks a condition on the item as it is, in the same step as the write. The set expression does the sum on the server.",
              "voice": "Dynamo D B checks a condition on the item as it is, in the same step as the write. The set expression does the sum on the server.",
              "n": 6},
         ]},
        # ================= part 4: cost, isolation, retries
        {"part": 3, "title": "Here the picture breaks: a void basket costs",
         "chips": ["Prepare, then commit", "5 items: 10 write units", "Cancelled: the same cost"],
         "show": BASE, "set": FIVE,
         "callout": ["warn", "Limit", "Five items of a transaction cost 10 write units, also when it is cancelled."],
         "beats": [
             {"say": "Here the picture breaks. At Ben's checkout, a void basket costs nothing.",
              "mark": ["ben"]},
             {"say": "DynamoDB does two writes for each item of a transaction: one to prepare and one to commit. So five small items cost 10 write units.",
              "voice": "Dynamo D B does two writes for each item of a transaction: one to prepare and one to commit. So five small items cost ten write units.",
              "mark": ["coins"], "set": TEN, "notes": [["right", "5 items: 10 write units", "danger"]]},
             {"say": "The docs say that a cancelled transaction also uses that capacity. DynamoDB Local reported 2.0 units, so take the number from the docs.",
              "voice": "The docs say that a cancelled transaction also uses that capacity. Dynamo D B Local reported two units, so take the number from the docs.",
              "mark": ["coins"], "set": TEN},
             {"say": "Transactions also collide. If another one holds an item, DynamoDB cancels yours with a transaction conflict.",
              "voice": "Transactions also collide. If another one holds an item, Dynamo D B cancels yours with a transaction conflict.",
              "mark": ["ben"], "set": TEN, "move": [[C_1, "kill", 0]]},
             {"say": "The SDK does not retry a cancelled transaction, so your code does. Keep each transaction small.",
              "voice": "The S D K does not retry a cancelled transaction, so your code does. Keep each transaction small.",
              "mark": ["ben"], "set": TEN, "notes": [["top", "your code retries", "plain"]]},
         ]},
        {"part": 3, "title": "A Query can see half a transfer",
         "chips": ["Serializable for single-item calls", "`TransactGetItems` for one instant", "A Query sees half a transfer"],
         "show": BASE, "set": FIVE,
         "beats": [
             {"say": "Know what a transaction does not promise. Against get, put, update, delete and other transactions, it is serializable: as if it ran alone.",
              "mark": ["ben"]},
             {"say": "Against a Query, a Scan or a batch get, it is only read-committed.",
              "mark": ["anna"]},
             {"say": "So a Query in mid transfer can see the debit of `A-1001`, and not yet the credit of `A-2002`.",
              "voice": "So a Query in mid transfer can see the debit on Anna's account, and not yet the other credit.",
              "mark": ["a1", "a2"], "move": [[C_1, "write", 0]], "notes": [["left", "a Query: read-committed", "danger"]]},
             {"say": "To read both accounts at one instant, use `TransactGetItems`. Indexes and streams also get the changes one at a time.",
              "voice": "To read both accounts at one instant, use transact get items. Indexes and streams also get the changes one at a time.",
              "mark": ["stand"], "move": [[R_S, "slow", 0]]},
         ]},
        {"part": 3, "title": "A retry needs a token and a claim",
         "chips": ["`clientRequestToken(token)`", "Same token: success, 7000", "Next hour: a new token"],
         "show": BASE, "set": FIVE,
         "code": {"title": "ClientTokenDemo.kt and its output", "lines": cut("ctd run_ClientTokenDemo box3",
             "  .clientRequestToken(token)",
             "first call with the token: ...",
             "  A-1001 = 7000",
             "same request, same token again: ...",
             "  A-1001 = 7000  (success, nothing written)",
             "same token, amount 40.00: ...",
             "  IdempotentParameterMismatchException")},
         "beats": [
             {"say": "Retries need two guards. The first is the client request token on the transaction.",
              "mark": ["ben"], "line": [0]},
             {"say": "The docs say that the same request with the same token within 10 minutes returns success and writes nothing.",
              "voice": "The docs say that the same request with the same token within ten minutes returns success and writes nothing.",
              "mark": ["ben"]},
             {"say": "Anna's app sends the transfer again with the same token. It returned success, and `A-1001` stayed at 7000.",
              "voice": "Anna's app sends the transfer again with the same token. It returned success, and her account stayed at seven thousand.",
              "mark": ["anna"], "line": [1, 2, 3, 4], "notes": [["top", "same token: no write", "mint"]]},
             {"say": "The same token with 40.00 failed with a parameter mismatch error.",
              "voice": "The same token with forty failed with a parameter mismatch error.",
              "mark": ["ben"], "line": [5, 6]},
             {"say": "The second guard is the claim item. A queue that sends the transfer an hour later has a new token, and only the claim stops it.",
              "mark": ["ben"], "notes": [["right", "an hour later: the claim", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker and Testcontainers", "8 of 9 fail first", "Two transfers at once"],
         "flat": {"code": {"title": "Terminal and PaymentsTable.kt", "lines": cut("task text table run_sol04",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.model.l04.*'",
             "fun accountView(accountId: String, limit: Int)",
             "  .scanIndexForward(false)",
             "  .limit(limit + 1)",
             "  .consistentRead(true)",
             "fun transfer(cmd: Transfer): TransferResult {",
             "  ddb.transactWriteItems { it.transactItems(actions) }",
             "  failed(4) -> TransferResult.Replayed(...",
             "...concurrent transfers never overdraw and never lose...",
             "BUILD SUCCESSFUL in 3s")}},
         "beats": [
             {"say": "Now build it yourself: from the `labs` folder, run the lab tests with Gradle. On the test Mac, 8 of 9 failed first.",
              "voice": "Now build it yourself: from the labs folder, run the lab tests with Gradle. On the test Mac, eight of nine failed first.",
              "line": [0, 1]},
             {"say": "First, `accountView`: one Query between `PAY#` and `PROFILE`, backward, the limit plus one, and strongly consistent.",
              "voice": "First, account view: one Query between the payment prefix and profile, backward, the limit plus one, and strongly consistent.",
              "line": [2, 3, 4, 5]},
             {"say": "Then `merchantPayments`: one Query on the merchant index. The word status is reserved, so give it a name placeholder.",
              "voice": "Then merchant payments: one Query on the merchant index. The word status is reserved, so give it a name placeholder."},
             {"say": "Last, `transfer`: five actions in one transaction, and a `when` over the cancellation reasons.",
              "voice": "Last, transfer: five actions in one transaction, and a when block over the cancellation reasons.",
              "line": [6, 7, 8]},
             {"say": "With the reference answer, all 9 tests passed, also the test of transfers at the same time. Run them three times in a row.",
              "voice": "With the reference answer, all nine tests passed, also the test of transfers at the same time. Run them three times in a row.",
              "line": [9, 10]},
         ]},
        {"part": 3, "title": "Back at the screen, one read shows the account",
         "chips": ["One aisle per account", "One basket per transfer", "A check in Kotlin, then a write"],
         "show": BASE, "set": FIVE,
         "beats": [
             {"say": "Back at the screen, Anna sees her account with one read: the profile and the newest payments.",
              "mark": ["anna"], "move": [[R_S, "back", 0, "back"]], "notes": [["top", "one read: the screen", "mint"]]},
             {"say": "She moves 30.00 again, and the network loses the answer. The retry has the same key, and it writes nothing.",
              "voice": "She moves thirty again, and the network loses the answer. The retry has the same key, and it writes nothing.",
              "mark": ["ben"], "move": [[C_1, "write", 0], [C_2, "kill", 700]]},
             {"say": "In your code, look for writes that must agree. Do they share one basket, each with its condition?",
              "mark": ["ben"], "notes": [["top", "which writes share a basket?", "sand"]]},
             {"say": "Also look for a balance check in Kotlin before a write. Move that check into the condition.",
              "mark": ["a1"]},
         ]},
    ],
}


ING_OK = {"morning", "nothing", "thing", "string", "pending", "setting", "ring"}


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
    out = ROOT / "content/story/model-04.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
