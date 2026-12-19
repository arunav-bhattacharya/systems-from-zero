#!/usr/bin/env python3
"""The story video of txn-08, "Transactions in NoSQL": writes content/story/txn-08.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/txn08_stage.py) and the office of the txn-07 pilot
(brief/gen/txn07_story.py): Omar, his notebook, and the desks of Nina and Ben, and it plays alone.

A video has at most three named people, so Kim of the stage is an unnamed second clerk here ("the clerk").

The plan:
- The place: the payments office on a busy day. Many payments leave the family account A-1001 (100.00) for the bike shop A-2002 (50.00) and the grocer A-3003 (0).
- The people: Omar, one of many clerks who run payments (the coordinators), and a second clerk with no name. Nina keeps the wallets desk and Ben the payouts desk (the storage nodes). Omar's notebook is the decision log.
- The stake: two payments want A-1001 at the same moment. One must lose, nobody may stand in a queue, and a clerk who faints must not leave the rows held.
- Steps 1 to 5 (part 1): the office and its stake; plain two-phase commit with one notebook makes the desks wait; DynamoDB changes three rules (a fleet of coordinators, a clock timestamp, a desk that says yes or no at once) and the prepare checks of TwoPhaseDemo; T2 hears REJECTED and cancels; TransactionConflict, no SDK retry, the backoff of the lab, two writes for each item.
- Steps 6 to 8 (part 2): the decision goes into a shared cabinet (the ledger table); Omar faints after COMMITTING; a sequence diagram: T4 is rejected, a recovery manager finds T3, a new coordinator commits it, the total stays 15000; the limits (100 items, 4 MB, a Query can see half, a token for 10 minutes).
- Steps 9 to 11 (part 3): MongoDB: each clerk reads a photocopy (a snapshot) on a replica set; the first writer wins, WriteConflict with TransientTransactionError, and the loser runs the whole transaction again (MongoTransfers.transfer); the limits: an outside write waits 2002 to 2004 ms, 60 seconds and NoSuchTransaction, 10000 open transactions, write skew.
- Steps 12 to 14 (part 4): Cassandra has no boss desk, so last write wins loses a claim; a lightweight transaction (IF NOT EXISTS) is Paxos: a ballot, four rounds in the trace, [applied] False for the loser; 0.71 to 0.87 ms against 5.6 to 6.5 ms, cas_contention_timeout 1000 ms, Paxos v2; compareAndSet of the lab.
- Steps 15 and 16 (part 5): Accord in Cassandra 6.0 alpha: one sealed sheet reads, checks and writes four partitions, or nothing; a test release; three styles side by side.
- Steps 17 to 19 (part 6): the smallest tool: one item, one conditional write, or a saga of one-document steps (the worked example); how to do it on your computer; the return.
- The first fix that fails: plain two-phase commit with the notebook of one clerk: the desks queue, and when the clerk faints, the rows wait for him.
- The turn: the desk says no at once, and the notebook goes into a shared cabinet, so any clerk finishes. Other offices use other rules: photocopies and the first writer wins (MongoDB), a vote of the desks (a Cassandra LWT), one sealed sheet (Accord).
- The real thing: TwoPhaseDemo and its output, MongoTransfers.transfer and the mongosh output, the cqlsh trace of an LWT, PaxosRegister.compareAndSet, the Accord box and its output, the saga in mongosh, in code panels and a sequence diagram.
- The cost or the limit: a cancelled transaction and two writes per item; 100 items and 4 MB; a retry loop around your code and 60 seconds; four rounds for one claim and clashes up to 1000 ms; Accord is an alpha; a saga shows the debit before the credit.
- The return: the office at closing time, the total of the three accounts is still 15000. In your code, look for the smallest tool that keeps your rule, and retry the whole transaction from its first read.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from txn08_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-08/run")
LESSON = json.loads((ROOT / "content/lessons/txn-08.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "demo": (LAB / "demo/kotlin/sfz/txn/l08/demo/TwoPhaseDemo.kt").read_text(),
    "mongo": (LAB / "solution/kotlin/sfz/txn/l08/MongoTransfers.kt").read_text(),
    "paxos": (LAB / "solution/kotlin/sfz/txn/l08/PaxosRegister.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + "\n".join(LESSON["lab"]["steps"]) + "\n" + "\n".join(LESSON["lab"]["files"])).replace("`", ""),
    "task": "cd labs && ./gradlew :nosql:test --tests 'sfz.txn.l08.*'",
}
if RUN.exists():
    for f in RUN.glob("*.txt"):
        SRC["run_" + f.stem] = f.read_text()
RUNS = " ".join(k for k in SRC if k.startswith("run_"))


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


O_N, O_B, K_N, K_B = "on", "ob", "kn", "kb"
BASE = ["cab", "omar", "kim", "nina", "ben", "tw", "tb"]
START = {"tw": {"total": "10000"}, "tb": {"total": "5000"}}

things = json.loads(json.dumps(STAGE["things"]))
things["kim"]["name"] = "Clerk"                     # at most three named people: Omar, Nina and Ben
# from the office of the pilot (txn-07): Omar's notebook, the decision log of one clerk
things["book"] = {"kind": "Ledger", "at": [-9, 7], "phone": None, "name": "Omar's notebook",
                  "opts": {"rows": 3, "fresh": False}}
# deeper steps: the ballot of a Cassandra vote, and the sealed sheet of Accord, at the front, between Nina and the clerk
things["ballot"] = {"kind": "BallotBox", "at": [3, -11], "phone": None, "name": "Ballot"}
things["sheet"] = {"kind": "NoteCard", "at": [5, -11], "phone": None, "name": "Sealed sheet",
                   "opts": {"title": "LET, IF", "blank": False}}

ALT = STAGE["alt"].replace("Omar stands at the back and Kim at the front", "Omar stands at the back and a second clerk at the front")

SEQ_LEDGER = seq(["Omar", "Ledger", "Nina", "Clerk"], [
    {"from": "Omar", "to": "Nina", "label": "prepare T3"},
    {"from": "Nina", "to": "Omar", "label": "accepted", "kind": "reply"},
    {"from": "Omar", "to": "Ledger", "label": "T3 COMMITTING"},
    {"from": "Omar", "to": "Omar", "label": "crash"},
    {"from": "Clerk", "to": "Nina", "label": "prepare T4"},
    {"from": "Nina", "to": "Clerk", "label": "REJECTED", "kind": "reply"},
    {"from": "Clerk", "to": "Ledger", "label": "scan: T3 decided"},
    {"from": "Clerk", "to": "Nina", "label": "commit T3"},
], label="DynamoDB recovery: the decision of T3 is in the ledger, so a new coordinator finishes it")

STORY = {
    "slug": "txn-08", "lesson": "txn-08", "section": 0,
    "title": "Many clerks, no queue, a shared cabinet: transactions in NoSQL",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": ALT,
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: DynamoDB, a busy item says no at once
        {"part": 0, "title": "Many payments want one family account at once",
         "chips": ["`A-1001`, `A-2002`, `A-3003`", "Two payments on one account", "One must lose, nobody may wait"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "It is a busy day in your payments office. Many payments leave the family account `A-1001`, with 100.00.",
              "voice": "It is a busy day in your payments office. Many payments leave the family account, A one thousand one, with one hundred.",
              "mark": ["tw"], "notes": [["top", "A-1001 holds 100.00", "sand"]]},
             {"say": "The bike shop `A-2002` holds 50.00, and the grocer `A-3003` holds 0. Amounts are in cents, so 10000 is 100.00.",
              "voice": "The bike shop holds fifty, and the grocer holds zero. Amounts are in cents, so ten thousand cents is one hundred.",
              "mark": ["tb"], "notes": [["top", "cents: 10000 is 100.00", "plain"]]},
             {"say": "Omar runs payments, and so does a second clerk. Nina keeps the wallets desk, and Ben keeps the payouts desk.",
              "mark": ["omar", "kim"], "notes": [["left", "Nina: wallets", "sand"], ["right", "Ben: payouts", "sand"]]},
             {"say": "In the code, each clerk is a coordinator, and each desk is a storage node that holds some items.",
              "mark": ["nina", "ben"], "notes": [["top", "a clerk: a coordinator", "sand"]]},
             {"say": "Now two payments want `A-1001` at the same moment. One must lose, and nobody may stand in a queue.",
              "voice": "Now two payments want the family account at the same moment. One must lose, and nobody may stand in a queue.",
              "mark": ["tw"], "move": [[O_N, "msg", 0], [K_N, "msg", 300]], "notes": [["top", "one loses, nobody waits", "danger"]]},
         ]},
        {"part": 0, "title": "One clerk's notebook makes the desks wait",
         "chips": ["Plain two-phase commit", "The log of one coordinator", "A dead clerk holds the rows"],
         "show": BASE + ["book"], "set": START,
         "beats": [
             {"say": "Plain two-phase commit gives a first answer. Each desk prepares and votes yes, and Omar writes the decision in his notebook.",
              "mark": ["book"], "set": {"book": {"rows": 4, "fresh": True}},
              "move": [[O_N, "msg", 0], [O_B, "msg", 300], [O_N, "back", 1200, "back"], [O_B, "back", 1500, "back"]]},
             {"say": "In the code, the notebook is the decision log. It lives on the disk of one coordinator.",
              "mark": ["book"], "notes": [["top", "the notebook: the decision log", "sand"]]},
             {"say": "While a desk holds a row for Omar, the payment of the second clerk waits in a queue.",
              "mark": ["kim"], "move": [[K_N, "msg", 0]], "notes": [["right", "the clerk waits", "danger"]]},
             {"say": "And if Omar faints after the votes, both desks wait with their rows held until he comes back.",
              "mark": ["nina", "ben"], "dim": ["omar"], "notes": [["top", "rows held for one clerk", "danger"]]},
             {"say": "So a busy office needs other rules. What does DynamoDB change?",
              "voice": "So a busy office needs other rules. What does Dynamo D B change?",
              "mark": ["omar"]},
         ]},
        {"part": 0, "title": "A DynamoDB desk says yes or no at once",
         "chips": ["`TransactWriteItems`: all or none", "Three checks in each prepare", "No transaction waits"],
         "show": BASE, "set": START,
         "code": {"title": "TwoPhaseDemo.kt, the prepare", "lines": cut("demo",
             "val verdict = when {",
             "  item.ongoing != null -> \"REJECTED:...",
             "  tx.timestamp <= item.lastWrite ->...",
             "  !a.condition(item.balance) ->...",
             "  else -> null",
             "}",
             "if (verdict == null) item.ongoing = tx.id")},
         "beats": [
             {"say": "`TransactWriteItems` applies a list of writes to all items or to none. Inside, it is two-phase commit, with three changes.",
              "voice": "Transact write items applies a list of writes to all items or to none. Inside, it is two-phase commit, with three changes.",
              "mark": ["omar"], "notes": [["top", "two-phase commit, changed", "plain"]]},
             {"say": "First, a fleet of clerks runs the transactions, and any clerk can take any transaction.",
              "mark": ["omar", "kim"]},
             {"say": "Second, the clerk gives each transaction a timestamp from its own clock. Third, a desk never makes a transaction wait.",
              "mark": ["nina"], "notes": [["left", "yes or no, at once", "mint"]]},
             {"say": "The desk checks three things. The condition holds, the timestamp is later than the last write, and no other transaction is in flight.",
              "mark": ["nina"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "If each check passes, the desk marks the item with the transaction id. The demo of the lab models it in Kotlin.",
              "mark": ["tw"], "line": [6]},
         ]},
        {"part": 0, "title": "Nina says no to the second payment at once",
         "chips": ["T1 and T2 on `A-1001`", "T2 is REJECTED and cancels", "Nothing of T2 is written"],
         "show": BASE, "set": START,
         "code": {"title": "Output of TwoPhaseDemo", "lines": cut("box1 " + RUNS,
             "T1  prepare A-1001: accepted",
             "T2  prepare A-3003: accepted",
             "T2  prepare A-1001: REJECTED: T1 is in...",
             "T2  cancel  A-3003",
             "T2  -> cancelled; nothing was written",
             "T1  commit  A-1001: 10000 -> 7000",
             "T1  commit  A-2002: 5000 -> 8000")},
         "beats": [
             {"say": "Omar runs T1, 30.00 from `A-1001` to the bike shop. The clerk runs T2, 50.00 from `A-1001` to the grocer.",
              "voice": "Omar runs T one, thirty from the family account to the bike shop. The clerk runs T two, fifty from the family account to the grocer.",
              "mark": ["omar", "kim"]},
             {"say": "T1 prepares `A-1001` first, and Nina marks the item. T2 prepares the grocer at Ben, and Ben accepts.",
              "voice": "T one prepares the family account first, and Nina marks the item. T two prepares the grocer at Ben, and Ben accepts.",
              "mark": ["nina"], "line": [0, 1],
              "move": [[O_N, "msg", 0], [O_N, "back", 900, "back"], [K_B, "msg", 1500], [K_B, "back", 2300, "back"]]},
             {"say": "Then T2 asks Nina for `A-1001`. She says no at once, because T1 is in flight there.",
              "voice": "Then T two asks Nina for the family account. She says no at once, because T one is in flight there.",
              "mark": ["nina"], "line": [2], "move": [[K_N, "msg", 0], [K_N, "kill", 900, "back"]],
              "notes": [["left", "REJECTED: T1 in flight", "danger"]]},
             {"say": "One no cancels the whole transaction. So the clerk cancels the prepare at Ben, and nothing of T2 is written.",
              "voice": "One no cancels the whole transaction. So the clerk cancels the prepare at Ben, and nothing of T two is written.",
              "mark": ["kim"], "line": [3, 4], "move": [[K_B, "msg", 0]], "notes": [["right", "T2: nothing written", "plain"]]},
             {"say": "T1 prepares the bike shop and commits. `A-1001` goes from 10000 to 7000, and the bike shop from 5000 to 8000.",
              "voice": "T one prepares the bike shop and commits. The family account goes from ten thousand to seven thousand, and the bike shop to eight thousand.",
              "mark": ["tw", "tb"], "line": [5, 6], "set": {"tw": {"total": "7000"}, "tb": {"total": "8000"}},
              "move": [[O_N, "msg", 0], [O_B, "msg", 300]]},
         ]},
        {"part": 0, "title": "Your code retries after a short wait",
         "chips": ["`TransactionConflict`", "The SDK does not retry", "Two writes for each item"],
         "show": BASE, "set": {"tw": {"total": "7000"}, "tb": {"total": "8000"}},
         "code": {"title": "the backoff of the lab, then the demo", "lines": cut("mongo box1 " + RUNS,
             "fun backoff(attempt: Int): Long =...",
             "  minOf(10L * attempt, 100L) + (0..10)...",
             "T2  prepare A-3003: accepted",
             "T2  prepare A-1001: accepted",
             "T2  commit  A-3003: 0 -> 5000",
             "T2  commit  A-1001: 7000 -> 2000",
             "T2  -> committed")},
         "beats": [
             {"say": "The code of the clerk gets `TransactionCanceledException`, with the reason `TransactionConflict`.",
              "voice": "The code of the clerk gets a transaction canceled exception, with the reason transaction conflict.",
              "mark": ["kim"], "notes": [["right", "TransactionConflict", "danger"]]},
             {"say": "The AWS docs say that the SDK does not retry it. Your code waits and sends it again.",
              "voice": "The A W S docs say that the S D K does not retry it. Your code waits and sends it again.",
              "mark": ["kim"]},
             {"say": "The backoff of the lab waits 10 milliseconds more for each attempt, up to 100.",
              "voice": "The backoff of the lab waits ten milliseconds more for each attempt, up to one hundred.",
              "mark": ["kim"], "line": [0, 1]},
             {"say": "The retry has a new timestamp. It finds `A-1001` free with 7000, and it commits: 2000 left.",
              "voice": "The retry has a new timestamp. It finds the family account free with seven thousand, and it commits: two thousand left.",
              "mark": ["tw"], "line": [2, 3, 4, 5, 6], "set": {"tw": {"total": "2000"}},
              "move": [[K_N, "msg", 0], [K_B, "msg", 300], [K_N, "back", 1100, "back"], [K_B, "back", 1400, "back"]],
              "notes": [["right", "the retry commits", "mint"]]},
             {"say": "Each item costs two writes, one to prepare and one to commit. A cancelled transaction pays them too.",
              "mark": ["nina", "ben"], "notes": [["top", "two writes for each item", "plain"]]},
         ]},
        # ================= part 2: the ledger, so any coordinator finishes
        {"part": 1, "title": "The decision goes into a shared cabinet",
         "chips": ["A ledger table", "T3: COMMITTING, then a crash", "Both items stay held"],
         "show": BASE + ["book"], "set": {"tw": {"total": "2000"}, "tb": {"total": "8000"}},
         "code": {"title": "TwoPhaseDemo.kt, then its output", "lines": cut("demo box2 " + RUNS,
             "ledger[tx.id] = \"PREPARING\"",
             "ledger[tx.id] = \"COMMITTING\"",
             "if (crashBeforeCommit) {",
             "T3  prepare A-2002: accepted",
             "T3  prepare A-1001: accepted",
             "T3  -> coordinator crashes after deciding...")},
         "beats": [
             {"say": "Now DynamoDB moves the notebook out of the clerk. The decision goes into a shared cabinet.",
              "voice": "Now Dynamo D B moves the notebook out of the clerk. The decision goes into a shared cabinet.",
              "mark": ["cab"], "remove": ["book"], "set": {"cab": {"open": 2}}, "notes": [["top", "the notebook leaves the clerk", "sand"]]},
             {"say": "In the code, the cabinet is the ledger: a DynamoDB table, with the transaction id as its key.",
              "voice": "In the code, the cabinet is the ledger: a Dynamo D B table, with the transaction id as its key.",
              "mark": ["cab"], "line": [0, 1], "notes": [["top", "the cabinet: the ledger table", "sand"]]},
             {"say": "Omar runs T3, 20.00 from the bike shop to `A-1001`. Both desks accept.",
              "voice": "Omar runs T three, twenty from the bike shop to the family account. Both desks accept.",
              "mark": ["omar"], "line": [3, 4],
              "move": [[O_N, "msg", 0], [O_B, "msg", 300], [O_N, "back", 1100, "back"], [O_B, "back", 1400, "back"]]},
             {"say": "Omar writes COMMITTING in the cabinet. Then he faints, before any desk hears the decision.",
              "voice": "Omar writes the decision, commit, in the cabinet. Then he faints, before any desk hears the decision.",
              "mark": ["cab"], "dim": ["omar"], "line": [1, 2, 5], "notes": [["top", "T3: COMMITTING, then a crash", "danger"]]},
             {"say": "Both items stay held for T3. Who finishes it?",
              "voice": "Both items stay held for T three. Who finishes it?",
              "mark": ["nina", "ben"], "dim": ["omar"]},
         ]},
        {"part": 1, "title": "Any clerk finishes what Omar decided",
         "chips": ["A recovery manager scans the ledger", "A new coordinator commits T3", "The total stays 15000"],
         "flat": {"svg": SEQ_LEDGER},
         "code": {"title": "Output of TwoPhaseDemo", "lines": cut("box2 " + RUNS,
             "T4  prepare A-1001: REJECTED: T3 is in...",
             "recovery manager scans the ledger: [T3]...",
             "T3  commit  A-1001: 2000 -> 4000",
             "T3  -> completed by a new coordinator",
             "T4  commit  A-1001: 4000 -> 3000",
             "balances: A-1001 3000, A-2002 6000,...",
             "  A-3003 6000  (total 15000)")},
         "beats": [
             {"say": "Here is the order. Omar prepares T3, writes COMMITTING in the ledger, and crashes.",
              "voice": "Here is the order. Omar prepares T three, writes the decision in the ledger, and crashes.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "The clerk runs T4, 10.00 from `A-1001` to the grocer. Nina rejects it at once, because T3 is in flight.",
              "voice": "The clerk runs T four, ten from the family account to the grocer. Nina rejects it at once, because T three is in flight.",
              "n": 6, "hi": ["m4", "m5"], "line": [0]},
             {"say": "A recovery manager scans the ledger and finds T3 decided but not done. It hands T3 to a new clerk.",
              "voice": "A recovery manager scans the ledger and finds T three decided but not done. It hands T three to a new clerk.",
              "n": 7, "hi": ["m6"], "line": [1]},
             {"say": "That clerk commits T3, and the retry of T4 then commits too.",
              "voice": "That clerk commits T three, and the retry of T four then commits too.",
              "n": 8, "hi": ["m7"], "line": [2, 3, 4]},
             {"say": "The balances end at 3000, 6000 and 6000. The total is still 15000.",
              "voice": "The balances end at three thousand, six thousand and six thousand. The total is still fifteen thousand.",
              "n": 8, "line": [5, 6]},
         ]},
        {"part": 1, "title": "No row waits for one clerk, within limits",
         "chips": ["100 items and 4 MB", "A Query can see half", "A token for 10 minutes"],
         "callout": ["insight", "Rule", "Keep the decision where any coordinator can read it."],
         "show": BASE, "set": {"tw": {"total": "3000"}, "tb": {"total": "6000"}, "cab": {"open": 2}},
         "beats": [
             {"say": "Two clerks can finish one transaction at the same time. That is safe, because a desk ignores a duplicate write.",
              "mark": ["omar", "kim"]},
             {"say": "And a desk that finds an old transaction in flight asks a recovery manager to finish it.",
              "mark": ["nina"], "move": [[K_N, "back", 0, "back"]]},
             {"say": "So an item stays held only until some clerk finishes. No single machine decides when.",
              "mark": ["cab"], "notes": [["top", "any clerk can finish", "mint"]]},
             {"say": "The AWS docs give the limits. One transaction holds up to 100 distinct items and 4 MB, in one account and one Region.",
              "voice": "The A W S docs give the limits. One transaction holds up to one hundred distinct items and four megabytes, in one account and one region.",
              "mark": ["nina", "ben"], "notes": [["top", "100 items, 4 MB", "plain"]]},
             {"say": "A `GetItem` sees a transaction all or nothing, but a `Query` can see half of it. What if your code must read before it decides?",
              "voice": "A get item sees a transaction all or nothing, but a query can see half of it. What if your code must read before it decides?",
              "mark": ["tw"], "notes": [["top", "a Query can see half", "danger"]]},
         ]},
        # ================= part 3: MongoDB, snapshots and the first writer wins
        {"part": 2, "title": "In MongoDB, each clerk reads a photocopy",
         "chips": ["A replica set, `rs0`", "Read concern `snapshot`", "Reads do not wait"],
         "show": BASE + ["copier"], "set": START,
         "code": {"title": "nosql-10-transactions.js", "lines": cut("box3",
             "s1.startTransaction(opts)",
             "s2.startTransaction(opts)",
             "tx1 reads A-1001: 10000",
             "tx2 reads A-1001: 10000",
             "tx1 debit 3000: 1")},
         "beats": [
             {"say": "MongoDB lets your code read first and decide between statements. It runs these transactions only on a replica set.",
              "voice": "Mongo D B lets your code read first and decide between statements. It runs these transactions only on a replica set.",
              "mark": ["nina", "ben"], "notes": [["top", "a replica set, not standalone", "plain"]]},
             {"say": "Each clerk reads from a photocopy, made when the payment starts. In the code, the photocopy is a snapshot.",
              "mark": ["copier"], "set": {"copier": {"sheets": 2}}, "line": [0, 1], "notes": [["top", "a photocopy: a snapshot", "sand"]]},
             {"say": "The storage engine keeps old versions for this, as MVCC does in PostgreSQL. So a read does not wait, and it stops no writer.",
              "voice": "The storage engine keeps old versions for this, as M V C C does in Postgres. So a read does not wait, and it stops no writer.",
              "mark": ["copier"]},
             {"say": "Omar and the clerk both read `A-1001` as 10000. Then Omar debits 3000.",
              "voice": "Omar and the clerk both read the family account as ten thousand. Then Omar debits three thousand.",
              "mark": ["omar"], "line": [2, 3, 4], "set": {"copier": {"sheets": 2}},
              "move": [[O_N, "back", 0, "back"], [K_N, "back", 0, "back"], [O_N, "msg", 1300]]},
             {"say": "Now the clerk tries to debit 8000 from the same document. Make a guess: does it wait?",
              "voice": "Now the clerk tries to debit eight thousand from the same document. Make a guess: does it wait?",
              "mark": ["kim"], "move": [[K_N, "msg", 0]]},
         ]},
        {"part": 2, "title": "The first writer wins, and the loser starts over",
         "chips": ["`WriteConflict`", "Label `TransientTransactionError`", "Run the whole transaction again"],
         "show": BASE + ["copier"], "set": dict(START, copier={"sheets": 2}),
         "code": {"title": "MongoTransfers.kt", "lines": cut("mongo box3",
             "session.startTransaction(options)",
             "tx2 debit 8000: WriteConflict...",
             "} catch (e: MongoException) {",
             "  abortQuietly(session)",
             "  if (e.hasErrorLabel(MongoException...",
             "    Thread.sleep(backoff(attempt))",
             "    continue",
             "tx2 retry debit 8000: 0")},
         "beats": [
             {"say": "No wait: the clerk fails at once with `WriteConflict` and the label `TransientTransactionError`. The first writer wins.",
              "voice": "No wait: the clerk fails at once with a write conflict and the label transient transaction error. The first writer wins.",
              "mark": ["kim"], "line": [1], "move": [[K_N, "kill", 0, "back"]], "notes": [["right", "WriteConflict: first writer wins", "danger"]]},
             {"say": "A reader outside the transactions sees 10000 until Omar commits, and 7000 after the commit.",
              "voice": "A reader outside the transactions sees ten thousand until Omar commits, and seven thousand after the commit.",
              "mark": ["tw"], "set": {"tw": {"total": "7000"}}},
             {"say": "Why not retry only the failed debit? The 10000 that the clerk read is old, so each decision from it is old too.",
              "voice": "Why not retry only the failed debit? The ten thousand that the clerk read is old, so each decision from it is old too.",
              "mark": ["copier"]},
             {"say": "The label says: abort, and run the whole transaction again. In the lab, you write that loop by hand.",
              "mark": ["kim"], "line": [2, 3, 4, 5, 6]},
             {"say": "The retry takes a new photocopy and reads 7000. Its guarded debit of 8000 changes nothing.",
              "voice": "The retry takes a new photocopy and reads seven thousand. Its guarded debit of eight thousand changes nothing.",
              "mark": ["tw"], "line": [0, 7], "set": {"tw": {"total": "7000"}, "copier": {"sheets": 1}},
              "notes": [["right", "the retry debits 0", "mint"]]},
         ]},
        {"part": 2, "title": "A snapshot transaction has three limits",
         "chips": ["An outside write waits", "60 seconds, then NoSuchTransaction", "Write skew is possible"],
         "show": BASE + ["copier"], "set": {"tw": {"total": "7000"}, "tb": {"total": "5000"}, "copier": {"sheets": 1}},
         "code": {"title": "the end of the mongosh output", "lines": cut("box3",
             "outside write: MaxTimeMSExpired after...",
             "transactionLifetimeLimitSeconds: 60",
             "commit after 12 s: NoSuchTransaction",
             "A-1001 at the end: 7000")},
         "beats": [
             {"say": "The Java driver runs this loop in `withTransaction`. In driver 5.14.0, the loop stops after 120 seconds.",
              "voice": "The Java driver runs this loop in with transaction. In the driver of the lab, the loop stops after one hundred twenty seconds.",
              "mark": ["kim"]},
             {"say": "A plain update outside a transaction waits for the open transaction. With a limit of 2000 milliseconds, it failed after 2002 to 2004.",
              "voice": "A plain update outside a transaction waits for the open transaction. With a limit of two seconds, it failed after just over two seconds.",
              "mark": ["nina"], "line": [0], "notes": [["left", "an outside write waits", "danger"]]},
             {"say": "A transaction lives at most 60 seconds. With the limit at 5, a transaction that slept 12 seconds got `NoSuchTransaction` at commit.",
              "voice": "A transaction lives at most sixty seconds. With the limit at five, a transaction that slept twelve seconds got no such transaction at commit.",
              "mark": ["omar"], "line": [1, 2, 3], "notes": [["top", "past 60 s: NoSuchTransaction", "danger"]]},
             {"say": "At most 10000 transactions can be open together. And a snapshot is not serializable, so write skew can still occur.",
              "voice": "At most ten thousand transactions can be open together. And a snapshot is not serializable, so write skew can still occur.",
              "mark": ["copier"]},
             {"say": "Who keeps order when no desk is the boss?",
              "mark": ["nina", "ben"]},
         ]},
        # ================= part 4: Cassandra, a lightweight transaction is Paxos
        {"part": 3, "title": "With no boss desk, a claim gets lost",
         "chips": ["Cassandra: no leader", "Last write wins", "One claim lost, no error"],
         "show": BASE, "set": START,
         "code": {"title": "cqlsh: a claim as an LWT", "lines": cut("box4",
             "INSERT INTO payments.idempotency_keys",
             "  (idem_key, payment_id)",
             "  VALUES ('idem-c41d', 'pay-81723')",
             "  IF NOT EXISTS;")},
         "beats": [
             {"say": "In Cassandra, no desk is the boss. Each copy of a partition takes writes, and any node can run a request.",
              "mark": ["nina", "ben"], "notes": [["top", "no leader", "plain"]]},
             {"say": "Omar and the clerk both read no claim for one payment key. Both write a claim, and last write wins keeps one, with no error.",
              "mark": ["omar", "kim"], "move": [[O_N, "msg", 0], [K_N, "msg", 300]], "notes": [["top", "one claim lost, no error", "danger"]]},
             {"say": "So the clerk adds `IF NOT EXISTS` to the insert. Then the desks first agree on one order.",
              "voice": "So the clerk adds if not exists to the insert. Then the desks first agree on one order.",
              "mark": ["kim"], "line": [0, 1, 2, 3]},
             {"say": "Each attempt carries a ballot, a number that only grows. A desk promises to refuse each lower ballot.",
              "mark": ["ballot"], "add": ["ballot"], "notes": [["top", "a ballot: a growing number", "sand"]]},
             {"say": "Two majorities of three desks share one desk, so two attempts cannot both hold a majority. In the code, that is Paxos.",
              "mark": ["ballot"], "notes": [["top", "the vote: Paxos", "sand"]]},
         ]},
        {"part": 3, "title": "Four rounds: promise, read, accept, commit",
         "chips": ["A lightweight transaction", "Four rounds in the trace", "`[applied] = False` for the loser"],
         "show": BASE + ["ballot"], "set": START,
         "code": {"title": "the trace, cut down", "lines": cut("box4",
             "Promising ballot f5977bd2-fb5a-...",
             "Reading existing values for CAS precondition",
             "Accepting proposal Accepted(...",
             "Committing proposal Committed(...",
             "CAS applied successfully",
             "[applied] | idem_key  | payment_id",
             "     False | idem-c41d |  pay-81723")},
         "beats": [
             {"say": "Cassandra calls this compare-and-set a lightweight transaction, or LWT. Paxos version one, the default, sends four rounds to a majority.",
              "voice": "Cassandra calls this compare-and-set a lightweight transaction, or L W T. Paxos version one, the default, sends four rounds to a majority.",
              "mark": ["ballot"]},
             {"say": "Round one: the desks promise the ballot of the clerk. Round two: the clerk reads the row for the condition.",
              "mark": ["kim"], "line": [0, 1],
              "move": [[K_N, "msg", 0], [K_B, "msg", 0], [K_N, "back", 900, "back"], [K_B, "back", 900, "back"]]},
             {"say": "Round three: the desks accept the claim. Round four: the clerk commits it into the table.",
              "mark": ["kim"], "line": [2, 3, 4], "move": [[K_N, "msg", 0], [K_B, "msg", 0], [K_N, "msg", 1200], [K_B, "msg", 1200]],
              "notes": [["right", "promise, read, accept, commit", "plain"]]},
             {"say": "Then Omar sends a claim with the same key. He gets `[applied] = False`, with the row that won.",
              "voice": "Then Omar sends a claim with the same key. He gets applied false, with the row that won.",
              "mark": ["omar"], "line": [5, 6], "move": [[O_N, "msg", 0], [O_N, "back", 900, "back"]],
              "notes": [["left", "[applied] False", "mint"]]},
             {"say": "The insert that lost still accepted an empty proposal, and it did not commit.",
              "mark": ["nina"]},
         ]},
        {"part": 3, "title": "A claim costs about six times a plain insert",
         "chips": ["0.71 to 0.87 ms, against 5.6 to 6.5 ms", "Clashes until 1000 ms", "`compareAndSet` in the lab"],
         "show": BASE + ["ballot"], "set": START,
         "code": {"title": "PaxosRegister.kt, compareAndSet", "lines": cut("paxos",
             "// 1. prepare / promise",
             "val ballot = nextBallot(proposer)",
             "val promises = replicas.map {...",
             "// 2. read the current value...",
             "if (current != expected) return...",
             "// 3. propose / accept",
             "// 4. commit",
             "return CasResult.Applied(trips)")},
         "beats": [
             {"say": "On one warm node, a plain insert took 0.71 to 0.87 milliseconds. The claim took 5.6 to 6.5.",
              "voice": "On one warm node, a plain insert took under one millisecond. The claim took about six milliseconds.",
              "mark": ["ballot"], "notes": [["top", "LWT: 5.6 to 6.5 ms", "plain"]]},
             {"say": "On a cluster, each round also crosses the network. And two clients on one partition can beat the ballots of each other for 1000 milliseconds.",
              "voice": "On a cluster, each round also crosses the network. Two clients on one partition can beat the ballots of each other for one second.",
              "mark": ["omar", "kim"], "notes": [["top", "clashes until 1000 ms", "danger"]]},
             {"say": "Paxos version two needs two round trips for a write. The config file calls it recommended, but version one stays the default.",
              "mark": ["ballot"]},
             {"say": "In the lab, you write `compareAndSet` in Kotlin. It runs the four rounds in order and counts each round trip.",
              "voice": "In the lab, you write compare and set in Kotlin. It runs the four rounds in order and counts each round trip.",
              "mark": ["kim"], "line": [0, 1, 2, 3, 4, 5, 6, 7]},
             {"say": "But one vote covers one partition. Can one transaction cover two accounts?",
              "mark": ["tw", "tb"]},
         ]},
        # ================= part 5: Accord
        {"part": 4, "title": "One sealed sheet moves 30.00 across partitions",
         "chips": ["`BEGIN TRANSACTION` ... `COMMIT TRANSACTION`", "LET, IF, then four writes", "Cassandra 6.0 alpha"],
         "show": BASE, "set": START,
         "code": {"title": "cqlsh, Cassandra 6.0-alpha2", "lines": cut("box5",
             "BEGIN TRANSACTION",
             "  LET src = (SELECT balance_minor FROM...",
             "  IF src.balance_minor >= 3000 THEN",
             "    UPDATE payments.balances SET...",
             "    INSERT INTO payments.ledger...",
             "  END IF",
             "COMMIT TRANSACTION;")},
         "beats": [
             {"say": "Cassandra 6.0 adds Accord. Omar hands the desks one sealed sheet: read, check, and write.",
              "voice": "Cassandra six adds Accord. Omar hands the desks one sealed sheet: read, check, and write.",
              "mark": ["sheet"], "add": ["sheet"], "line": [0, 6], "move": [[O_N, "msg", 0], [O_B, "msg", 0]],
              "notes": [["top", "one sealed sheet", "sand"]]},
             {"say": "`LET` reads a row into a name. The `IF` decides inside the database.",
              "voice": "Let reads a row into a name. The if decides inside the database.",
              "mark": ["sheet"], "line": [1, 2]},
             {"say": "The four writes inside the `IF` happen together, or none happens. They touch two tables and four partitions.",
              "voice": "The four writes inside the if happen together, or none happens. They touch two tables and four partitions.",
              "mark": ["sheet"], "line": [3, 4, 5]},
             {"say": "The first sheet read 10000 and wrote all four rows. `A-1001` shows 7000, and the bike shop 8000.",
              "voice": "The first sheet read ten thousand and wrote all four rows. The family account shows seven thousand, and the bike shop eight thousand.",
              "mark": ["tw", "tb"], "set": {"tw": {"total": "7000"}, "tb": {"total": "8000"}}, "notes": [["left", "4 rows on 4 partitions", "mint"]]},
             {"say": "The second sheet asked for 90.00, read 7000, and wrote nothing. The database decides, not your code.",
              "voice": "The second sheet asked for ninety, read seven thousand, and wrote nothing. The database decides, not your code.",
              "mark": ["nina"], "move": [[O_N, "msg", 0]], "notes": [["right", "90.00: nothing written", "plain"]]},
         ]},
        {"part": 4, "title": "Accord shows the direction, not a base yet",
         "chips": ["6.0-alpha2 is a test release", "Strict serializable, no leader", "Three styles, one rule"],
         "callout": ["warn", "Rule", "Treat Accord as the direction of Cassandra, not as a base for payments now."],
         "show": BASE + ["sheet"], "set": {"tw": {"total": "7000"}, "tb": {"total": "8000"}},
         "code": {"title": "Output of the Accord box", "lines": cut("box5",
             " account_id | balance_minor",
             "     A-1001 |          7000",
             "     A-2002 |          8000",
             " account_id | transfer_id | amount_minor",
             "     A-1001 |     txf-k-1 |        -3000",
             "     A-2002 |     txf-k-1 |         3000")},
         "beats": [
             {"say": "But 6.0 is an alpha, a test release. The Apache download page lists 5.0.9 as the latest release, and the syntax can change.",
              "voice": "But version six is an alpha, a test release. The Apache download page lists five point zero point nine as the latest release, and the syntax can change.",
              "mark": ["sheet"], "line": [0, 1, 2], "notes": [["top", "6.0-alpha2: a test release", "danger"]]},
             {"say": "An article on Cassandra 6 gives the promise. It is strict serializable across partitions, with no leader, and one round trip in normal conditions.",
              "voice": "An article on Cassandra six gives the promise. It is strict serializable across partitions, with no leader, and one round trip in normal conditions.",
              "mark": ["nina", "ben"], "line": [3, 4, 5]},
             {"say": "Now compare the three offices. MongoDB lets your code decide between statements, so it needs a retry loop around your code.",
              "voice": "Now compare the three offices. Mongo D B lets your code decide between statements, so it needs a retry loop around your code.",
              "mark": ["kim"]},
             {"say": "Accord takes the whole transaction as one statement. DynamoDB sits between: one request, with conditions and no reads.",
              "voice": "Accord takes the whole transaction as one statement. Dynamo D B sits between: one request, with conditions and no reads.",
              "mark": ["sheet"]},
             {"say": "But does a payment need a transaction across partitions at all?",
              "mark": ["omar"]},
         ]},
        # ================= part 6: a better layout of the data
        {"part": 5, "title": "A saga moves the money in three small steps",
         "chips": ["One item, one conditional write, or a saga", "A second run changed 0 documents", "A reader sees the debit first"],
         "show": BASE, "set": START,
         "flat": {"code": {"title": "the saga in mongosh, on the test Mac", "lines": cut("worked",
             "db.accounts.updateOne(",
             "  { _id: \"A-1001\", balanceMinor: { $gte: 3000 },...",
             "  { $inc: { balanceMinor: -3000 }, $push: { pending:...",
             "// first run: modifiedCount 1; second run: 0",
             "db.accounts.updateOne(",
             "  { _id: \"A-2002\", credited: { $ne: \"txf-k-1\" } },",
             "  { $inc: { balanceMinor: 3000 }, $push:...",
             "between steps: A-1001 7000, A-2002 5000",
             "end:           A-1001 7000, pending [], done [txf-k-1]",
             "               A-2002 8000, credited [txf-k-1]")}},
         "beats": [
             {"say": "Each tool has a price. So first try a smaller tool: put what changes together into one item or one document.",
              "line": []},
             {"say": "An idempotency claim is one conditional write: `IF NOT EXISTS` in Cassandra, or a unique `_id` in MongoDB.",
              "voice": "An idempotency claim is one conditional write: if not exists in Cassandra, or a unique id in Mongo D B."},
             {"say": "For two accounts, use a saga of one-document steps. Step 1 debits `A-1001` and records the pending payment in the same document.",
              "voice": "For two accounts, use a saga of one-document steps. Step one debits the family account and records the pending payment in the same document.",
              "line": [0, 1, 2, 3]},
             {"say": "Step 2 credits the bike shop, guarded by the payment id. Step 3 marks the payment done, and a second run of each step changed 0 documents.",
              "voice": "Step two credits the bike shop, guarded by the payment id. Step three marks the payment done, and a second run of each step changed nothing.",
              "line": [4, 5, 6]},
             {"say": "The price is a state that readers see. Between the steps, `A-1001` read 7000 and the bike shop still 5000.",
              "voice": "The price is a state that readers see. Between the steps, the family account read seven thousand and the bike shop still five thousand.",
              "line": [7, 8, 9]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "14 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 " + RUNS,
             "cd labs",
             "./gradlew :nosql:demo -Pmain=sfz.txn.l08.demo.TwoPhaseDemoKt",
             "...A-3003 6000  (total 15000)",
             "./gradlew :nosql:test --tests 'sfz.txn.l08.*'",
             "14 tests completed, 14 failed",
             "nosql/src/main/kotlin/sfz/txn/l08/PaxosRegister.kt",
             "Write compareAndSet from its KDoc",
             "nosql/src/main/kotlin/sfz/txn/l08/MongoTransfers.kt",
             "./gradlew :nosql:test --tests 'sfz.txn.l08.*'",
             "BUILD SUCCESSFUL in 25s")}},
         "beats": [
             {"say": "Now do it on your own computer: from the `labs` folder, run `TwoPhaseDemo` with Gradle. It needs no Docker and no AWS account.",
              "voice": "Now do it on your own computer: from the labs folder, run the two phase demo with Gradle. It needs no Docker and no cloud account.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests. They start MongoDB with Docker, and on the test Mac all 14 failed at first.",
              "voice": "Then run the lab tests. They start Mongo D B with Docker, and on the test Mac all fourteen failed at first.",
              "line": [3, 4]},
             {"say": "In `PaxosRegister.kt`, write the acceptor and then `compareAndSet`, round by round.",
              "voice": "In paxos register dot K T, write the acceptor and then compare and set, round by round.",
              "line": [5, 6]},
             {"say": "In `MongoTransfers.kt`, write `transfer`: one session, and a loop that runs the whole transaction again.",
              "voice": "In mongo transfers dot K T, write transfer: one session, and a loop that runs the whole transaction again.",
              "line": [7]},
             {"say": "With the reference answer, all 14 tests passed in 25 seconds.",
              "voice": "With the reference answer, all fourteen tests passed in twenty-five seconds.",
              "line": [8, 9]},
         ]},
        {"part": 5, "title": "At closing time, the office total is still 15000",
         "chips": ["The smallest tool for the rule", "Retry from the first read", "A slow call inside a transaction"],
         "show": BASE, "set": {"tw": {"total": "3000"}, "tb": {"total": "6000"}, "cab": {"open": 2}},
         "beats": [
             {"say": "The day at the office ends. Many payments met at the same desks, and the total of the three accounts is still 15000.",
              "voice": "The day at the office ends. Many payments met at the same desks, and the total of the three accounts is still fifteen thousand.",
              "mark": ["tw", "tb"], "notes": [["top", "the total is still 15000", "mint"]]},
             {"say": "Nobody stood in a queue, and no row waited for a clerk who fainted.",
              "mark": ["cab"]},
             {"say": "Remember the usual mistake: a retry of only the failed statement. Abort, and run the whole transaction again from its first read.",
              "mark": ["kim"], "notes": [["right", "retry from the first read", "mint"]]},
             {"say": "If a transaction hits 60 seconds, look for a slow service call inside it, and move that call out.",
              "voice": "If a transaction hits sixty seconds, look for a slow service call inside it, and move that call out.",
              "mark": ["omar"]},
             {"say": "In your code, ask one question first. Which is the smallest tool that keeps your rule?",
              "mark": ["omar", "kim"], "notes": [["top", "smallest tool for the rule", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}:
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
    out = ROOT / "content/story/txn-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
