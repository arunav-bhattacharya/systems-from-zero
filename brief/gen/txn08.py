"""Lesson txn-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn08.py

The running example: a family account A-1001 (100.00) pays the bike shop A-2002 (50.00) and the grocer A-3003 (0),
the data of TwoPhaseDemo, MongoTransfersTest and the mongosh script. Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs and the sources are listed in
brief/retrofit/txn-08.md. No stage: another agent adds it later.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :nosql:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def js(path):
    """A mongosh script of the lab, read from disk."""
    return {"lang": "javascript", "title": path.split("labs/", 1)[1], "src": read(path), "file": path}


def cql(title, src):
    """The CQL of a try box: the learner pastes it into cqlsh, so it lives here and not in the lab."""
    return {"lang": "sql", "title": title, "src": src.strip() + "\n"}


def funs(path, *names):
    """Some functions of a Kotlin file, cut from disk with their KDoc comment."""
    src, out = read(path), []
    for n in names:
        m = re.search(rf"\n((?:    /\*\*.*?\*/\n)?    fun {n}\(.*?\n    }}\n)", src, re.S)
        out.append(m.group(1).rstrip())
    return "\n\n".join(out) + "\n"


DEMO = f"{lab}/demo/kotlin/sfz/txn/l08/demo/TwoPhaseDemo.kt"
MONGO_JS = "labs/env/mongo/nosql-10-transactions.js"
PAXOS_SOLUTION = f"{lab}/solution/kotlin/sfz/txn/l08/PaxosRegister.kt"
DDB_PAPER = "https://www.usenix.org/conference/atc23/presentation/idziorek"
DDB_DOCS = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html"
ACCORD = "https://www.instaclustr.com/blog/apache-cassandra-6-accord-transactions-what-you-need-to-know/"

# ------------------------------------------------------------------ part 1 (the video "nosql-transactions" sits here)
S0 = """Send two `TransactWriteItems` on one account at the same moment, and DynamoDB cancels one of them at once. Nothing waits in a queue. The demo below shows each message.

The example of this lesson is a family account in a payments app. `A-1001` holds 100.00, the bike shop `A-2002` holds 50.00, and the grocer `A-3003` holds 0. Amounts are in cents, so 10000 is 100.00. In DynamoDB, each item can live in a different partition, on a different storage node.

`TransactWriteItems` applies a list of writes to all items or to none. The DynamoDB paper (USENIX ATC 2023) describes the protocol inside. It is two-phase commit, as in the lesson on two-phase commit, with three changes:

1. A fleet of coordinators runs the transactions. Any coordinator can take any transaction.
2. The coordinator gives the transaction a timestamp from its own clock.
3. A storage node does not make a transaction wait. It accepts or rejects a prepare at once.

The paper lists the checks of a prepare. The condition on the item is true, for example "balance at least 3000". The timestamp is later than the last write of the item. No other transaction is in flight on the item. If each check passes, the node marks the item with the transaction id.

In the demo, T1 moves 30.00 from `A-1001` to the bike shop, and T2 moves 50.00 from `A-1001` to the grocer. T1 prepares `A-1001` first. T2 prepares `A-3003`, and then `A-1001` rejects it, because T1 is in flight there. One rejection cancels the whole transaction, so T2 cancels its prepare on `A-3003`.

Your code gets `TransactionCanceledException` with the reason `TransactionConflict`. The AWS docs say that the SDK does not retry it. Your code waits and sends it again. The lab's `backoff` waits 10 ms more for each attempt, up to 100 ms.

Each item costs two writes: one to prepare and one to commit. The AWS docs say that a cancelled transaction pays them too.

Next action: read the demo, and write which prepare of T2 fails before you run it."""


def fig0(wide):
    return sequence(
        "Sequence with four parties: the coordinator of T1 prepares A-1001, and the node accepts. The coordinator of T2 "
        "prepares A-3003, and that node accepts. Then T2 prepares A-1001, and the node rejects it at once, because T1 is "
        "in flight. T2 sends cancel to A-3003.",
        [(("T1 coordinator", "T1"), "sky"), (("A-1001 node", "A-1001"), "lilac"), (("T2 coordinator", "T2"), "sky"),
         (("A-3003 node", "A-3003"), "lilac")],
        [("call", 0, 1, "prepare T1"), ("reply", 1, 0, "accepted"),
         ("call", 2, 3, "prepare T2"), ("reply", 3, 2, "accepted"),
         ("call", 2, 1, "prepare T2"), ("reply*", 1, 2, ("rejected: T1 in flight", "rejected")),
         ("call", 2, 3, "cancel T2")], wide=wide)


FIG0 = figure(
    "A-1001 is in flight for T1, so T2 hears no at once and cancels",
    "The messages of the first half of `TwoPhaseDemo`, from the top to the bottom.",
    fig0(True), fig0(False),
    "The order of the demo on the test Mac. The checks come from the prepare listing of the DynamoDB paper, section 3.3.")

DEMO_OUT_1 = """== two transfers out of A-1001 collide
T1  prepare A-1001: accepted
T2  prepare A-3003: accepted
T2  prepare A-1001: REJECTED: T1 is in flight on this item
T2  cancel  A-3003
T2  -> cancelled; nothing was written
T1  prepare A-2002: accepted
T1  commit  A-1001: 10000 -> 7000
T1  commit  A-2002: 5000 -> 8000
T1  -> committed
T2 gets TransactionConflict. The SDK doesn't retry a cancelled transaction: your code does,
with a new timestamp and the same idempotency key, after a short backoff.
T2  prepare A-3003: accepted
T2  prepare A-1001: accepted
T2  commit  A-3003: 0 -> 5000
T2  commit  A-1001: 7000 -> 2000
T2  -> committed"""

DEMO_OUT_2 = """== a coordinator dies between its decision and the commits
T3  prepare A-2002: accepted
T3  prepare A-1001: accepted
T3  -> coordinator crashes after deciding COMMIT; both items stay held
T4  prepare A-1001: REJECTED: T3 is in flight on this item
T4  -> cancelled; nothing was written
recovery manager scans the ledger: [T3] decided but not completed
T3  commit  A-2002: 8000 -> 6000
T3  commit  A-1001: 2000 -> 4000
T3  -> completed by a new coordinator
T4  prepare A-1001: accepted
T4  prepare A-3003: accepted
T4  commit  A-1001: 4000 -> 3000
T4  commit  A-3003: 5000 -> 6000
T4  -> committed

balances: A-1001 3000, A-2002 6000, A-3003 6000  (total 15000)"""

# ------------------------------------------------------------------ part 2
S1 = """If a DynamoDB coordinator dies after its decision, a recovery manager gives the transaction to another coordinator, which finishes it. No item waits for one machine to come back.

In the lesson on two-phase commit, the decision line lived in the log of one coordinator, on one disk. A dead coordinator left `wallets` and `payouts` in doubt, with their locks, until it came back. DynamoDB moves that log out of the coordinator.

Section 3.5 of the paper gives the parts:

- Each coordinator writes the state of each transaction and its outcome to a ledger. The ledger is a DynamoDB table, with the transaction id as its key.
- Recovery managers scan the ledger for transactions that did not complete in a reasonable time. Each one goes to a new coordinator, which runs the protocol to its end.
- Two coordinators can finish one transaction at the same time. That is safe, because a storage node ignores a duplicate write.
- A storage node that finds an old transaction in flight on an item asks a recovery manager to finish it.

The second half of the demo shows the order. T3 moves 20.00 from the bike shop to `A-1001`. Both prepares pass, the ledger says COMMITTING, and the coordinator crashes. T4 then wants `A-1001`, and the node rejects it at once. The recovery manager finds T3 in the ledger, a new coordinator commits it, and the retry of T4 succeeds.

So an item stays held only until some coordinator finishes, and no single machine decides when. The paper adds a shortcut: if all items are in one partition, one storage node checks and writes them in one round.

These limits come from the AWS docs, not from a run:

1. One transaction holds up to 100 distinct items and 4 MB, in one account and one Region.
2. A `GetItem` sees a transaction all or nothing. A `Query` or a `Scan` can see the new state of some items and the old state of others.
3. A client token makes a repeat of the same request safe for 10 minutes after the first request finishes.

Next action: trace T3 and T4 on paper with the box, and then compare your trace with the demo output."""


def ledger_panel(dynamo):
    def draw(s, x, y):
        s.card(x + 10, y + 10, 130, 46, "Coordinator", "stone", sub="crashed")
        s.card(x + 180, y + 10, 130, 46, "A-1001", "lilac", sub="held for T3")
        if dynamo:
            s.card(x + 10, y + 96, 130, 46, "Ledger table", "acc", sub="read by all")
            s.card(x + 180, y + 96, 130, 46, "Coordinator 2", "mint", sub="commits T3")
            s.line(x + 144, y + 119, x + 176, y + 119, "ln", True)
            s.line(x + 245, y + 92, x + 245, y + 60, "ln", True)
        else:
            s.card(x + 10, y + 96, 130, 46, "Its own log", "butter", sub="on one disk")
            s.card(x + 180, y + 96, 130, 46, "Next payment", "peach", sub="waits")
            s.line(x + 75, y + 60, x + 75, y + 92, "ln-b")
            s.line(x + 245, y + 92, x + 245, y + 60, "ln", True)
    return draw


L1 = ("Two versions of one coordinator crash. In two-phase commit, the decision is in the log of the dead coordinator, "
      "so A-1001 stays held and the next payment waits. In DynamoDB, the decision is in a ledger table, so a new "
      "coordinator reads it and commits T3.")
V1 = [("Two-phase commit", ledger_panel(False)), ("DynamoDB", ledger_panel(True))]
FIG1 = figure(
    "The decision is in a ledger table, so a new coordinator can finish T3",
    "The same crash in two versions. A card is one program or one store of data.",
    compare(L1, 150, *V1), compare(L1, 150, *V1, wide=False),
    "Left: the lesson on two-phase commit. Right: section 3.5 of the DynamoDB paper, and the second half of `TwoPhaseDemo`.")

# ------------------------------------------------------------------ part 3
S2 = """Change one document in two open MongoDB transactions, and the second change fails at once with `WriteConflict`. The first writer wins. The loser must run the whole transaction again, from its first read.

MongoDB runs multi-document transactions on a replica set or a sharded cluster. The MongoDB docs say that a standalone server does not support them. That is why `env/mongo.yml` runs one server as a replica set named `rs0`.

Each transaction reads from a snapshot: the data as it was when the transaction started. The storage engine keeps old versions for this, as MVCC does in PostgreSQL. So a read does not wait, and it does not stop a writer.

Writes need a rule. The box ran this order on the test Mac, on MongoDB 9.0.9:

1. tx1 and tx2 both read `A-1001` as 10000.
2. tx1 debits 3000. tx2 then tries to debit 8000 from the same document. It fails at once with `WriteConflict` and the label `TransientTransactionError`.
3. A read outside the transactions sees 10000 until tx1 commits, and 7000 after the commit.
4. The retry of tx2 is a new transaction with a new snapshot. It reads 7000, and its guarded debit of 8000 changes nothing.

Why not retry only the failed update? The 10000 that tx2 read is old, so each decision from it is old too. The label tells your code to abort and run the whole transaction again.

The Java driver runs this loop in `session.withTransaction`. In driver 5.14.0, the version of the lab, the loop stops after 120 seconds: the constant `MAX_RETRY_TIME_LIMIT_MS` is 120000. The lab makes you write the loop by hand.

The box gives three limits:

- A plain update outside a transaction waits for the open transaction. With `maxTimeMS: 2000`, it failed with `MaxTimeMSExpired` after 2002 to 2004 ms in three runs.
- `transactionLifetimeLimitSeconds` is 60. With the limit at 5, a transaction that slept 12 seconds got `NoSuchTransaction` at commit, and its debit was gone.
- `maxConcurrentMultiDocumentTransactions` is 10000. In a separate run with the limit at 1, a second open transaction failed with `TooManyOpenTransactions`.

A snapshot is not serializable. Two transactions that read two balances and each change a different one do not conflict. That is write skew.

Next action: start MongoDB with the box, and guess what the debit of tx2 prints."""


def fig2(wide):
    return sequence(
        "Sequence with four parties: tx1 debits 3000 from the document A-1001. tx2 then tries to debit 8000 from the same "
        "document and gets WriteConflict at once. A read from outside still sees 10000 while tx1 is open. tx1 commits. "
        "tx2 starts again with a new snapshot and reads 7000.",
        [("tx1", "sky"), (("A-1001 document", "A-1001"), "lilac"), ("tx2", "sky"), (("Outside read", "Outside"), "peach")],
        [("call", 0, 1, "debit 3000"), ("reply", 1, 0, "modified 1"),
         ("call", 2, 1, "debit 8000"), ("reply*", 1, 2, "WriteConflict"),
         ("call", 3, 1, "read"), ("reply", 1, 3, ("10000, tx1 open", "10000")),
         ("call", 0, 1, "commit"),
         ("note", 2, ("new transaction", "retry"), "sky", ("reads 7000", "reads 7000"))], wide=wide)


FIG2 = figure(
    "The first writer of A-1001 wins, and tx2 fails at once with WriteConflict",
    "The order of the mongosh script of the box, from the top to the bottom.",
    fig2(True), fig2(False),
    "Run of the box on the test Mac, MongoDB 9.0.9. The retry of tx2 is a new transaction with a new snapshot.")

# ------------------------------------------------------------------ part 4
S3 = """Write `IF NOT EXISTS` at the end of a Cassandra insert, and the replicas of that partition first agree on one order with Paxos. The trace shows four rounds where a plain insert shows one write.

Cassandra has no leader. Each replica of a partition takes writes, and any node can coordinate a request. The lesson on leaderless replication showed the problem. Two clients both read "no row" at `QUORUM`, both write, and last write wins keeps one claim with no error. A check and a write need one agreed order.

Paxos gives that order. Each attempt carries a ballot, a number that only grows. Cassandra uses a time-based UUID. A replica promises to refuse each lower ballot. Two majorities of three replicas share one replica, so two attempts cannot both hold the promise of a majority.

One more rule makes it safe after a crash. A promise also reports a value that the replica accepted and did not see committed. The new attempt must finish that value first, and then start again. A lab test checks this case.

Cassandra calls this compare-and-set a lightweight transaction (LWT). Paxos v1, the default of 5.0.9, sends four rounds to a majority. Each round is a line of the trace:

1. Prepare and promise: `Promising ballot`.
2. Read the row for the `IF`: `Reading existing values for CAS precondition`.
3. Propose and accept: `Accepting proposal`.
4. Commit into the table: `Committing proposal`.

A false condition returns `[applied] = False` with the row that won. The losing insert still accepted an empty proposal, and it did not commit.

On the test Mac, one warm node, three runs: a plain insert took 0.71 to 0.87 ms, and the LWT took 5.6 to 6.5 ms. The times change with the load of the computer. On a cluster, each round also crosses the network.

The `cassandra.yaml` of 5.0.9 gives two more facts. `cas_contention_timeout` is 1000 ms: two clients on one partition can beat the ballots of each other until then. Paxos v2 needs two round trips for a write, and the file calls it the recommended variant, but v1 stays the default.

Next action: start Cassandra with the box, and predict which rounds the losing insert shows."""


def rounds(lwt):
    def draw(s, x, y):
        s.card(x, y + 4, 112, 130, "Coordinator", "sky")
        s.card(x + 220, y + 4, 100, 130, "Replicas", "lilac")
        labels = ["1 promise", "2 read", "3 accept", "4 commit"] if lwt else ["write"]
        for k, t in enumerate(labels):
            ly = y + 30 + k * 30
            s.text(x + 166, ly - 5, t, "cap sm")
            s.line(x + 116, ly, x + 216, ly, "ln", True)
        s.card(x + 110, y + 146, 100, 30, "4 rounds" if lwt else "1 round", "acc" if lwt else "stone")
    return draw


L3 = ("Two versions of one insert. A plain INSERT sends one write from the coordinator to the replicas. INSERT IF NOT "
      "EXISTS sends four rounds: prepare and promise, read for the condition, propose and accept, and commit.")
V3 = [("Plain INSERT", rounds(False)), ("INSERT ... IF NOT EXISTS", rounds(True))]
FIG3 = figure(
    "A plain insert is one write, and an LWT is four rounds to a majority",
    "The messages of one insert from the coordinator to the replicas of one partition, in Paxos v1.",
    compare(L3, 180, *V3), compare(L3, 180, *V3, wide=False),
    "The four rounds are the four trace lines of the box, on Cassandra 5.0.9. The file `cassandra.yaml` says the same for v1.")

TRY3 = cql("in cqlsh", """
CREATE KEYSPACE IF NOT EXISTS payments WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};
CREATE TABLE IF NOT EXISTS payments.idempotency_keys (idem_key text PRIMARY KEY, payment_id text);

-- a plain insert, traced
TRACING ON;
INSERT INTO payments.idempotency_keys (idem_key, payment_id) VALUES ('idem-0001', 'pay-81700');

-- the same kind of insert as a lightweight transaction, traced
INSERT INTO payments.idempotency_keys (idem_key, payment_id) VALUES ('idem-c41d', 'pay-81723') IF NOT EXISTS;

-- a retry with the same key loses: [applied] = False, and the row that won
INSERT INTO payments.idempotency_keys (idem_key, payment_id) VALUES ('idem-c41d', 'pay-81799') IF NOT EXISTS;
TRACING OFF;

-- read it through Paxos, at SERIAL
CONSISTENCY SERIAL;
SELECT * FROM payments.idempotency_keys WHERE idem_key = 'idem-c41d';
""")

LWT_OUT = """-- plain INSERT (activity, microseconds since the start)
 Determining replicas for mutation               20389
 Appending to commitlog                          20756
 Adding to idempotency_keys memtable             21127
 Request complete                                21954

-- INSERT ... IF NOT EXISTS
 Promising ballot f5977bd2-fb5a-...              14882
 Adding to paxos memtable                        15452
 Reading existing values for CAS precondition    21244
 CAS precondition is met; proposing ...          29739
 Accepting proposal Accepted(... payment_id=pay-81723)   32888
 Committing proposal Committed(... payment_id=pay-81723) 48744
 CAS applied successfully                        52691
 Request complete                                53073

-- the retry with the same key
 [applied] | idem_key  | payment_id
-----------+-----------+------------
     False | idem-c41d |  pay-81723

 Promising ballot f5a18df2-fb5a-...               3239
 Reading existing values for CAS precondition     5517
 CAS precondition does not match current values ...
 Accepting proposal Accepted(...)                11686
 CAS did not apply                               13813

-- SERIAL read
 idem_key  | payment_id
-----------+------------
 idem-c41d |  pay-81723"""

# ------------------------------------------------------------------ part 5
S4 = """Put reads, a condition and writes between `BEGIN TRANSACTION` and `COMMIT TRANSACTION`, and Cassandra 6.0 runs them as one transaction across partitions and tables. The engine is Accord. On the test Mac, it ran in the image `cassandra:6.0-alpha2`, a test release.

The Apache download page lists 5.0.9 as the latest GA release, and 6.0 is not on it. So treat Accord as the direction of Cassandra, not as a base for payments now. The syntax can change before the release.

The box moves 30.00 from `A-1001` to `A-2002`. One statement writes two partitions of `balances` and two partitions of `ledger`:

- `LET src = (SELECT ...)` reads a row into a name.
- `IF src.balance_minor >= 3000 THEN ... END IF` decides in the database.
- The four writes inside the `IF` happen together, or none happens.

On the test Mac, the first transaction read 10000 and wrote all four rows. The second asked for 90.00, read 7000, and wrote nothing. cqlsh also printed a warning: it was built for 6.0-alpha2, and the server said 6.0.

What does Accord promise? This list comes from the Instaclustr article on Cassandra 6 (April 2026), not from a run:

- Strict serializable isolation across partitions and tables.
- No leader: any node can coordinate any transaction.
- Agreement in a single round trip under normal conditions.
- A new cluster metadata service, which an operator activates with `nodetool cms initialize` on one node.

The lab switches Accord on in two places. `env/cassandra6.yml` appends `accord: enabled: true` to `cassandra.yaml`. Each table opts in with `transactional_mode = 'full'`, in `env/cassandra/nosql-10-accord.cql`. The run shows that the two settings work in the alpha.

Compare the three styles. MongoDB lets your Kotlin code read and decide between statements, so it needs a retry loop around your code. Accord takes the whole transaction as one statement, and the database decides. DynamoDB is between the two: one request, with conditions and no reads.

Next action: if Docker has 1.8 GB of memory free, run the box. If not, read its expected output."""


def accord_wide():
    s = Svg(700, 236, "One Accord transaction in four parts: LET reads the balance of A-1001 into src. IF checks that "
                      "src is at least 3000. Two UPDATEs and two INSERTs write four partitions. COMMIT TRANSACTION ends it.")
    rows = [("BEGIN TRANSACTION", "stone", "start", "one statement"),
            ("LET src = (SELECT ...)", "lilac", "read", "balance of A-1001"),
            ("IF src.balance_minor >= 3000", "acc", "decide", "in the database"),
            ("2 UPDATE, 2 INSERT", "lilac", "write", "4 partitions"),
            ("COMMIT TRANSACTION", "stone", "end", "all or none")]
    for i, (t, hue, a, b) in enumerate(rows):
        y = 8 + i * 45
        s.card(68, y, 300, 36, t, hue, "code")
        s.line(374, y + 18, 428, y + 18, "ln-b")
        s.text(440, y + 23, a, "lbl", "start")
        s.text(518, y + 23, b, "cap mute", "start")
    return s.svg()


def accord_phone():
    s = Svg(340, 300, "One Accord transaction in parts: LET reads, IF decides, four writes on four partitions, COMMIT "
                      "TRANSACTION ends it.")
    rows = [("BEGIN TRANSACTION", "stone", "start"), ("LET src = (SELECT ...)", "lilac", "read A-1001"),
            ("IF src.balance >= 3000", "acc", "decide"), ("2 UPDATE, 2 INSERT", "lilac", "write 4 partitions"),
            ("COMMIT TRANSACTION", "stone", "end")]
    for i, (t, hue, a) in enumerate(rows):
        y = 6 + i * 59
        s.card(10, y, 320, 34, t, hue, "code")
        s.text(170, y + 50, a, "cap sm mute")
    return s.svg()


FIG4 = figure(
    "One Accord statement reads, decides and writes four partitions",
    "The parts of the first transaction of the box, from the top to the bottom.",
    accord_wide(), accord_phone(),
    "Run on the test Mac with `cassandra:6.0-alpha2`. The phone drawing shortens `src.balance_minor`.")

TRY4 = cql("in cqlsh, Cassandra 6.0-alpha2", """
-- transfer 30.00 from A-1001 to A-2002: two partitions, two tables, one transaction
BEGIN TRANSACTION
  LET src = (SELECT balance_minor FROM payments.balances WHERE account_id = 'A-1001');
  SELECT src.balance_minor;
  IF src.balance_minor >= 3000 THEN
    UPDATE payments.balances SET balance_minor -= 3000 WHERE account_id = 'A-1001';
    UPDATE payments.balances SET balance_minor += 3000 WHERE account_id = 'A-2002';
    INSERT INTO payments.ledger (account_id, transfer_id, amount_minor) VALUES ('A-1001', 'txf-k-1', -3000);
    INSERT INTO payments.ledger (account_id, transfer_id, amount_minor) VALUES ('A-2002', 'txf-k-1', 3000);
  END IF
COMMIT TRANSACTION;

-- transfer 90.00: the condition is false, so nothing is written
BEGIN TRANSACTION
  LET src = (SELECT balance_minor FROM payments.balances WHERE account_id = 'A-1001');
  SELECT src.balance_minor;
  IF src.balance_minor >= 9000 THEN
    UPDATE payments.balances SET balance_minor -= 9000 WHERE account_id = 'A-1001';
    UPDATE payments.balances SET balance_minor += 9000 WHERE account_id = 'A-2002';
    INSERT INTO payments.ledger (account_id, transfer_id, amount_minor) VALUES ('A-1001', 'txf-k-2', -9000);
    INSERT INTO payments.ledger (account_id, transfer_id, amount_minor) VALUES ('A-2002', 'txf-k-2', 9000);
  END IF
COMMIT TRANSACTION;

SELECT * FROM payments.balances;
SELECT * FROM payments.ledger;
""")

# ------------------------------------------------------------------ part 6
S5 = """Before you use a transaction across partitions, try a smaller tool: one document, one conditional write, or a saga of one-document steps. Each tool of this lesson has a price:

- DynamoDB charges two writes for each item, and it cancels a transaction that meets another.
- MongoDB aborts on a write conflict, and after 60 seconds.
- A Cassandra LWT costs four rounds, and Accord is an alpha.
- Two separate services, each with its own database, share no transaction at all.

Three layouts remove the need:

1. Put what changes together into one item or one document. The lesson on document stores kept the refunds inside the payment document, so one guarded update kept the rule.
2. Use one conditional write. An idempotency claim is one `IF NOT EXISTS` in Cassandra, as in the box of the LWT. In MongoDB it is one insert with a unique `_id`, as the ledger document of the lab.
3. Split a payment between two accounts into steps that each touch one document. That is the saga of the lesson on two-phase commit.

The worked example below runs the saga on `A-1001` and `A-2002` in mongosh. Step 1 debits `A-1001` and records the pending payment in the same document. Step 2 credits `A-2002`, guarded by the payment id. Step 3 marks the payment done. If the credit can never succeed, a compensating step refunds `A-1001`. On the test Mac, a second run of each step changed 0 documents.

The price of the saga is a visible state between the steps: a reader sees the debit before the credit. A workflow engine, as in the lesson on durable execution, runs the steps to the end after a crash. Each step must be idempotent, so a second run has no new effect.

Choose the smallest tool that keeps the rule. If the business already shows a payment as pending, use the saga. Use a transaction when two writes must be one step, for example an idempotency claim and the payment that it guards. Keep that transaction in one partition or one document when you can.

Next action: do the box below, and choose a tool for each of its three jobs."""


def layout(saga):
    def draw(s, x, y):
        s.card(x + 10, y + 10, 130, 46, "A-1001", "lilac", sub="document")
        s.card(x + 180, y + 10, 130, 46, "A-2002", "lilac", sub="document")
        if saga:
            s.card(x + 80, y + 96, 160, 46, "3 steps", "acc", sub="one document each")
            s.line(x + 110, y + 92, x + 85, y + 60, "ln", True)
            s.text(x + 72, y + 82, "1, 3", "cap sm")
            s.line(x + 210, y + 92, x + 235, y + 60, "ln", True)
            s.text(x + 250, y + 82, "2", "cap sm")
        else:
            s.card(x + 80, y + 96, 160, 46, "One transaction", "sky", sub="holds both")
            s.line(x + 75, y + 60, x + 112, y + 92, "ln-b")
            s.line(x + 245, y + 60, x + 208, y + 92, "ln-b")
    return draw


L5 = ("Two versions of one payment. On the left, one transaction holds the documents A-1001 and A-2002 together. On "
      "the right, a saga of three steps writes one document at a time: steps 1 and 3 on A-1001, step 2 on A-2002.")
V5 = [("One transaction", layout(False)), ("Saga", layout(True))]
FIG5 = figure(
    "Three one-document steps replace one transaction across two documents",
    "The same payment of 30.00 in two layouts. A card is one document or one unit of work.",
    compare(L5, 150, *V5), compare(L5, 150, *V5, wide=False),
    "The steps of the worked example below, run in mongosh on the test Mac. Between the steps, a reader sees the debit.")

# ------------------------------------------------------------------ the record
L = {
 "id": "txn-08",
 "format": 2,
 "title": "Transactions in NoSQL",
 "minutes": 70,
 "goal": "By the end, you can say what one transaction covers in DynamoDB, MongoDB 9.0 and Cassandra. You can say what each does when two transactions want one account. You can also say when a better layout of the data beats a transaction.",
 "before": [
  {"id": "txn-07", "idea": "In two-phase commit, a participant that voted yes keeps its locks until the coordinator reads its decision log."},
  {"id": "txn-04", "idea": "With MVCC, each transaction reads a snapshot, so a read does not wait for a writer."},
  {"id": "repl-07", "idea": "Two clients that read and write at `QUORUM` can both read \"no row\", and last write wins keeps one of the two writes."}
 ],
 "warmup": {
  "q": "Two MongoDB transactions both read `A-1001` as 10000. The first debits 3000 and stays open. The second then tries to debit 8000 from the same document. What occurs?",
  "options": ["It waits until the first commits, then debits 8000 from 7000",
              "It fails at once with `WriteConflict`",
              "Both debits go through, and the balance ends at -1000",
              "It succeeds, and the first transaction aborts"],
  "answer": 1,
  "why": "On the test Mac, MongoDB 9.0.9 failed the second update at once with `WriteConflict` and the label `TransientTransactionError`. The first writer of a document wins. The second transaction read 10000 from its snapshot, and that value is old now, so it must abort and run again from its first read."
 },
 "sections": [
  {"h": "DynamoDB: a busy item says no at once, so nothing waits", "body": S0, "figure": FIG0,
   "refs": [{"title": "Idziorek et al.: Distributed Transactions at Scale in Amazon DynamoDB (USENIX ATC 2023)", "url": DDB_PAPER, "kind": "read"},
            {"title": "Amazon DynamoDB: transactions", "url": DDB_DOCS, "kind": "docs"}],
   "try": {"title": "Collide two transactions in a model of DynamoDB", "minutes": 4,
    "steps": ["Read `TwoPhaseDemo.kt`. It is a small model of the protocol of the paper, with no Docker and no AWS account.",
              "Write which prepare of T2 fails, and what the node of `A-3003` keeps from T2.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Read the first half of the output, up to the commit of the retry of T2."],
    "code": kt(DEMO, "sfz.txn.l08.demo.TwoPhaseDemoKt"),
    "expect": "```text\n" + DEMO_OUT_1 + "\n```\n\nThe prepare of T2 on `A-1001` fails, because T1 is in flight there. T2 cancels its prepare on `A-3003`, so that node keeps nothing from T2. The retry of T2 has a new timestamp, finds `A-1001` free with 7000, and commits. The demo gave the same output in each run on the test Mac."}},
  {"h": "DynamoDB: the decision lives in a ledger, so any coordinator can finish", "body": S1, "figure": FIG1,
   "refs": [{"title": "Idziorek et al.: Distributed Transactions at Scale in Amazon DynamoDB (USENIX ATC 2023)", "url": DDB_PAPER, "kind": "read"}],
   "try": {"title": "Trace a coordinator crash on paper", "minutes": 3,
    "steps": ["Start from the balances after T2: `A-1001` 2000, `A-2002` 8000, `A-3003` 5000.",
              "T3 moves 20.00 from `A-2002` to `A-1001`. Its coordinator crashes after the ledger says COMMITTING.",
              "T4 moves 10.00 from `A-1001` to `A-3003`. Write each prepare and each balance until T3 and T4 commit."],
    "expect": "The second half of the demo output:\n\n```text\n" + DEMO_OUT_2 + "\n```\n\nT4 is rejected while T3 holds `A-1001`. The recovery manager finds T3 in the ledger, a new coordinator commits it, and the retry of T4 commits. The total stays 15000."}},
  {"h": "MongoDB: each transaction reads a snapshot, and the first writer wins", "body": S2, "figure": FIG2,
   "refs": [{"title": "MongoDB: production considerations for transactions", "url": "https://www.mongodb.com/docs/manual/core/transactions-production-consideration/", "kind": "docs"},
            {"title": "MongoDB: transactions", "url": "https://www.mongodb.com/docs/manual/core/transactions/", "kind": "docs"}],
   "try": {"title": "Collide two transactions, then outlive the time limit", "minutes": 5,
    "steps": ["From the `labs` folder, start MongoDB 9.0: `docker compose -f env/mongo.yml up -d --wait`.",
              "Read the script. It sleeps 12 seconds at the end on purpose.",
              "Run it: `docker compose -f env/mongo.yml exec mongo mongosh sfz --quiet /sfz/nosql-10-transactions.js`.",
              "Stop MongoDB: `docker compose -f env/mongo.yml down -v`."],
    "code": js(MONGO_JS),
    "expect": "```text\ntx1 reads A-1001: 10000\ntx2 reads A-1001: 10000\ntx1 debit 3000: 1\ntx2 debit 8000: WriteConflict [\"TransientTransactionError\"]\noutside, before tx1 commits: 10000\noutside, after tx1 commits: 7000\ntx2 retry reads A-1001: 7000\ntx2 retry debit 8000: 0\noutside write: MaxTimeMSExpired after 2004 ms\ntransactionLifetimeLimitSeconds: 60\ncommit after 12 s: NoSuchTransaction\nA-1001 at the end: 7000\n```\n\nThe three runs on the test Mac differed only in the milliseconds of the outside write: 2002, 2003 and 2004. Your milliseconds can be different. The commit after 12 seconds finds no transaction, so its debit of 100 never happened, and `A-1001` stays 7000."}},
  {"h": "Cassandra: a lightweight transaction is Paxos on one partition", "body": S3, "figure": FIG3,
   "refs": [{"title": "Apache Cassandra: CQL data manipulation", "url": "https://cassandra.apache.org/doc/latest/cassandra/developing/cql/dml.html", "kind": "docs"},
            {"title": "Lamport: Paxos Made Simple (2001)", "url": "https://lamport.azurewebsites.net/pubs/paxos-simple.pdf", "kind": "read"}],
   "try": {"title": "Trace a plain insert and two lightweight transactions", "minutes": 5,
    "steps": ["From the `labs` folder, start Cassandra 5.0.9: `docker compose -f env/cassandra.yml up -d --wait`.",
              "Open cqlsh: `docker compose -f env/cassandra.yml exec cassandra cqlsh`. Paste the box.",
              "Before each traced statement, write which of the four rounds its trace shows.",
              "Stop Cassandra: `docker compose -f env/cassandra.yml down -v`."],
    "code": TRY3,
    "expect": "Cassandra was healthy after 64 seconds on the test Mac. The traces, trimmed to some activities and the microseconds since the start of the request:\n\n```text\n" + LWT_OUT + "\n```\n\nThe plain insert goes to the commit log and the memtable. The LWT shows the four rounds in order. The retry reads the row that won, accepts an empty proposal and does not commit. This first run on a new node took 22.0 ms and 53.1 ms. Three later runs on the warm node took 0.71 to 0.87 ms and 5.6 to 6.5 ms. Your ballots and times are different."}},
  {"h": "Cassandra 6.0 alpha: Accord runs one transaction across partitions", "body": S4, "figure": FIG4,
   "refs": [{"title": "Instaclustr: Apache Cassandra 6 Accord transactions, what you need to know", "url": ACCORD, "kind": "read"},
            {"title": "Apache Cassandra: downloads", "url": "https://cassandra.apache.org/_/download.html", "kind": "docs"}],
   "try": {"title": "Optional: move money across two partitions with Accord", "minutes": 5,
    "steps": ["From the `labs` folder, start the alpha: `docker compose -f env/cassandra6.yml up -d --wait`. It took 59 seconds on the test Mac.",
              "Create the tables: `docker compose -f env/cassandra6.yml exec cassandra6 cqlsh -f /sfz/nosql-10-accord.cql`.",
              "Open `docker compose -f env/cassandra6.yml exec cassandra6 cqlsh`, and paste the box.",
              "Stop it: `docker compose -f env/cassandra6.yml down -v`."],
    "code": TRY4,
    "expect": "```text\n src.balance_minor\n-------------------\n             10000\n\n src.balance_minor\n-------------------\n              7000\n\n account_id | balance_minor\n------------+---------------\n     A-1001 |          7000\n     A-2002 |          8000\n\n(2 rows)\n\n account_id | transfer_id | amount_minor\n------------+-------------+--------------\n     A-1001 |     txf-k-1 |        -3000\n     A-2002 |     txf-k-1 |         3000\n\n(2 rows)\n```\n\nThe first transaction read 10000 and wrote four rows on four partitions. The second read 7000, its condition was false, and it wrote nothing. Each cqlsh call also printed `WARNING: cqlsh was built against 6.0-alpha2, but this server is 6.0.`"}},
  {"h": "When a better layout of the data beats a transaction", "body": S5, "figure": FIG5,
   "refs": [{"title": "MongoDB: transactions, and data modeling first", "url": "https://www.mongodb.com/docs/manual/core/transactions/", "kind": "docs"}],
   "try": {"title": "Choose a tool for three jobs", "minutes": 3,
    "steps": ["Job 1 claims the idempotency key `idem-c41d` in Cassandra, one time for each payment.",
              "Job 2 moves 30.00 between two account documents in MongoDB. The app already shows payments as pending.",
              "Job 3 writes an order and its 3 line items in DynamoDB, under one partition key. For each job, write a tool."],
    "expect": "Job 1: one LWT with `IF NOT EXISTS`. It needs no transaction across partitions. Job 2: a saga of guarded one-document writes, run by a workflow engine. The pending state already exists in the business. Job 3: one `TransactWriteItems`. All items are in one partition, so the paper says that one storage node can do it in one round."}}
 ],
 "analogy": "In the office of the lesson on two-phase commit, Omar runs each payment, and Nina and Ben keep the wallets and payouts desks. In DynamoDB, the office has many clerks like Omar. The notebook sits in a shared cabinet, so if Omar faints, any clerk finishes his payment. A desk that holds a row for one payment says no at once to a second payment, so nobody stands in a queue.\n\nIn MongoDB, each clerk works from a photocopy of the balance sheet, made when the payment started. The first clerk who writes a row wins, and the second clerk starts again with a new photocopy. The picture breaks on time: a clerk takes minutes, and the database takes milliseconds.",
 "in_your_world": "You meet these errors in a payment service with retries. In DynamoDB, count `TransactionCanceledException` with the reason `TransactionConflict` for each hot account, and retry with a short random wait. In MongoDB, a `WriteConflict` in the logs is normal under load. A transaction that fails with `NoSuchTransaction` at commit usually ran past 60 seconds, often because it called a slow service inside the transaction. Move that call out of the transaction.",
 "mistake": "The usual mistake is to retry only the statement that failed. After `WriteConflict` in MongoDB, the transaction is aborted, and its snapshot is old. A retry of one update in a new transaction can debit a balance that your code checked against an old value. Abort, and run the whole transaction again from its first read. The same rule holds for a cancelled `TransactWriteItems`: build the request again from fresh reads.",
 "compare": {
  "title": "What one transaction covers, and what occurs when two meet",
  "head": ["", "DynamoDB", "MongoDB 9.0", "Cassandra 5.0 LWT", "Cassandra 6.0 Accord"],
  "rows": [
   ["One transaction covers", "100 distinct items, 4 MB, one Region (AWS docs)", "Many documents, on a replica set or a sharded cluster", "One partition", "Many partitions and tables (alpha)"],
   ["Two writers on one item", "The prepare is rejected: `TransactionConflict`", "The second write fails: `WriteConflict`", "A higher ballot wins; the other retries", "Not tested"],
   ["Who retries", "Your code", "Your code, or `withTransaction`", "Your code", "Not tested"],
   ["Cost on the test Mac", "Two writes per item (AWS docs, not run)", "60 s limit, 10000 open at most", "4 rounds; 5.6 to 6.5 ms against 0.71 to 0.87 ms", "One statement; the alpha ran it"]
  ],
  "note": "MongoDB lets your code read and decide between statements, so your code needs a retry loop. DynamoDB and Accord take the whole transaction as one request, and the database decides. Each row of the table comes from a run on the test Mac or from the source that the cell names."
 },
 "worked": {
  "title": "A payment between two accounts without a transaction across documents",
  "steps": [
   {"say": "Write the rule, and what the business accepts. A payment can show as pending between two steps. It must never move money twice, and it must never lose money.", "lang": "text",
    "code": "transfer txf-k-1: 30.00 from A-1001 to A-2002\nmust hold:  never debited twice, never credited twice, never debited without a credit at the end\nmay happen: A-1001 shows the debit before A-2002 shows the credit"},
   {"say": "Step 1 is one write on the document of `A-1001`. It debits the balance and records the pending payment in the same document. The filter checks the balance and that the payment id is not there yet, so a second run changes nothing.", "lang": "javascript",
    "code": "db.accounts.updateOne(\n  { _id: \"A-1001\", balanceMinor: { $gte: 3000 }, \"pending.id\": { $ne: \"txf-k-1\" } },\n  { $inc: { balanceMinor: -3000 }, $push: { pending: { id: \"txf-k-1\", to: \"A-2002\", amountMinor: 3000 } } })\n// first run: modifiedCount 1; second run: 0"},
   {"say": "Step 2 is one write on the document of `A-2002`. It credits the balance, guarded by the same id, so a second run credits nothing.", "lang": "javascript",
    "code": "db.accounts.updateOne(\n  { _id: \"A-2002\", credited: { $ne: \"txf-k-1\" } },\n  { $inc: { balanceMinor: 3000 }, $push: { credited: \"txf-k-1\" } })\n// first run: modifiedCount 1; second run: 0"},
   {"say": "Step 3 closes the payment on `A-1001`. If step 2 can never succeed, for example because the account is closed, a compensating step refunds `A-1001` in place of steps 2 and 3.", "lang": "javascript",
    "code": "db.accounts.updateOne(\n  { _id: \"A-1001\", \"pending.id\": \"txf-k-1\" },\n  { $pull: { pending: { id: \"txf-k-1\" } }, $push: { done: \"txf-k-1\" } })\n// compensation: filter { _id: \"A-1001\", \"pending.id\": \"txf-k-1\" }, then $inc +3000 and $pull the entry"},
   {"say": "Read the result of the run on the test Mac. Between step 1 and step 2, `A-1001` read 7000 and `A-2002` read 5000. That is the visible state of a saga. At the end, the money moved one time.", "lang": "text",
    "code": "between steps: A-1001 7000, A-2002 5000\nend:           A-1001 7000, pending [], done [txf-k-1]\n               A-2002 8000, credited [txf-k-1]"},
   {"say": "Give the three steps to a workflow engine, as in the lesson on durable execution. It runs each step as an activity and retries it until it answers. Each retry is safe, because the payment id guards each step.", "lang": "text",
    "code": "workflow transfer(txf-k-1):\n  debit(A-1001)     activity, retried: done or insufficient\n  credit(A-2002)    activity, retried; on a permanent failure -> refund(A-1001)\n  close(A-1001)     activity, retried\n# no step holds two documents; after a crash, the workflow continues at the next step"}
  ]
 },
 "lab": {
  "title": "Build Paxos compare-and-set, then a MongoDB transfer that survives write conflicts",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/txn/l08/PaxosRegister.kt", f"{lab}/main/kotlin/sfz/txn/l08/MongoTransfers.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.txn.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. `MongoTransfersTest` starts a MongoDB replica set of one with Testcontainers. On the test Mac, all 14 tests failed.",
   "In `PaxosRegister.kt`, write `Acceptor.prepare` and `Acceptor.accept`. Then the two acceptor tests pass.",
   "Write `compareAndSet` from its KDoc: majority, prepare, finish an unfinished proposal, read, propose, commit. Count each round trip.",
   "In `MongoTransfers.kt`, write `transfer`: one session, and a loop that runs the whole transaction again on `TransientTransactionError`.",
   "Run the tests again. The conflict test holds a rival transaction open on `A-1001` for 300 ms."
  ],
  "hints": [
   "`prepare` rejects a ballot that is not higher than `promised`. `accept` refuses only a ballot lower than `promised`: an equal ballot comes from the proposer that prepared.",
   "In `compareAndSet`, keep the count of round trips outside a `while (true)` loop, and `continue` after you finish the proposal of another proposer.",
   "MongoDB: pass the session first, as in `accounts.updateOne(session, filter, update)`. A duplicate ledger id is a `MongoWriteException` with `ErrorCategory.DUPLICATE_KEY`."
  ],
  "done_when": "All 14 tests in `PaxosRegisterTest` and `MongoTransfersTest` pass."
 },
 "drill": {
  "title": "Write the two rules of an acceptor",
  "minutes": 5,
  "prompt": "Close the lab. Write `Acceptor.prepare` and `Acceptor.accept` from memory. `prepare` promises a ballot or rejects it. `accept` takes a proposal or refuses it. Then compare your code with the answer, and say why `accept` takes an equal ballot and `prepare` does not.",
  "answer": {"lang": "kotlin", "title": "PaxosRegister.kt (solution)", "src": funs(PAXOS_SOLUTION, "prepare", "accept"), "file": PAXOS_SOLUTION}
 },
 "recap": [
  "DynamoDB runs two-phase commit with a fleet of coordinators, and a busy item rejects a prepare at once with `TransactionConflict`.",
  "DynamoDB keeps each decision in a ledger table, so a recovery manager gives a stalled transaction to another coordinator.",
  "MongoDB reads a snapshot, the first writer of a document wins, and the loser runs the whole transaction again, within 60 seconds.",
  "A Cassandra LWT runs Paxos on one partition, in four rounds where a plain write needs one.",
  "Accord in the Cassandra 6.0 alpha runs one statement across partitions, and the latest GA release is still 5.0.9.",
  "Before a transaction across partitions, try one document, one conditional write or a saga of one-document steps."
 ],
 "quiz": [
  {"q": "A `TransactWriteItems` that debits a busy account fails with `TransactionCanceledException`, reason `TransactionConflict`, on that debit. What occurred?",
   "options": ["The condition on the debit was false",
               "Another transaction was in flight on the item, so its node rejected the prepare",
               "The transaction waited behind a lock on the item until its own timeout ran out",
               "The debit was applied on its node, and the other writes of the transaction were not"],
   "answer": 1,
   "why": "A storage node accepts a prepare only if the condition holds and the timestamp is later than the last write. Also, no other transaction can be in flight on the item. One rejection cancels the whole transaction, and nothing is written. A false condition gives the reason `ConditionalCheckFailed`. DynamoDB does not queue one transaction behind another, so retry after a short random wait."},
  {"q": "A MongoDB transaction reads `A-1001` as 10000, decides to debit 8000, and its update fails with `WriteConflict`. A developer retries only that update. What is wrong?",
   "options": ["Nothing, because the update has a guard",
               "The update must run again outside the transaction, so it does not conflict with others",
               "The read is old, so the whole transaction must run again",
               "A write conflict is permanent, so the payment must stop"],
   "answer": 2,
   "why": "`TransientTransactionError` means: abort, and run the whole transaction again. Another transaction changed `A-1001` after the snapshot, so the 10000 is old, and each decision from it is old too. A retry outside the transaction cuts the debit loose from the credit and the ledger insert."},
  {"q": "In two-phase commit, a participant whose coordinator died waits with its locks. What does DynamoDB do so that a dead coordinator does not leave items held?",
   "options": ["It rolls back each prepared item after a fixed timeout",
               "It keeps the decision in a ledger table, and another coordinator finishes the transaction",
               "It runs only one coordinator, and it copies that coordinator to other machines with Paxos",
               "The storage nodes ask each other for the outcome"],
   "answer": 1,
   "why": "The ledger is a DynamoDB table, not the disk of one coordinator. A recovery manager scans it and gives a stalled transaction to a new coordinator, which commits a decided transaction or cancels an undecided one. A blind rollback after a timeout breaks a transaction that was already decided as commit.",
   "from": "txn-07"},
  {"q": "During the prepare of an LWT, one replica reports a value that it accepted under an older ballot and did not see committed. What must the new attempt do?",
   "options": ["Ignore it, because the value is not committed",
               "Merge the old value with its own value, and propose the result under its new ballot",
               "Finish that value first, then start its own attempt again",
               "Return an error to the client"],
   "answer": 2,
   "why": "A majority possibly accepted that value already, which makes it the decision, and the new attempt cannot tell. Paxos makes it finish the value. To ignore it can let two different values win. The lab test with a crashed proposer checks this case: the next proposer commits `pay-1` and reports `NotApplied`."},
  {"q": "A transaction in MongoDB 9.0 calls a slow card service and commits 70 seconds after it started. The limit is the default. What does the commit get?",
   "options": ["`NoSuchTransaction`, because the server aborted it after 60 seconds",
               "Success, because the limit counts only idle time",
               "`WriteConflict`, because the snapshot is old",
               "A wait until the card service answers, because the server keeps the transaction open"],
   "answer": 0,
   "why": "`transactionLifetimeLimitSeconds` is 60 on the test Mac, and the MongoDB docs say that a periodic cleanup aborts an expired transaction. With the limit at 5, the box got `NoSuchTransaction` after a sleep of 12 seconds, and the debit was gone. Call the slow service before or after the transaction."}
 ],
 "terms": [
  {"term": "Transaction coordinator", "plain": "The program that runs a transaction across machines and decides its outcome. DynamoDB has a fleet of them."},
  {"term": "Transaction ledger", "plain": "The DynamoDB table where coordinators record the state and the outcome of each transaction."},
  {"term": "Snapshot", "plain": "The data as it was when a transaction started. MongoDB reads each transaction from one."},
  {"term": "Write conflict", "plain": "Two open transactions that change one document. MongoDB fails the second change at once."},
  {"term": "Paxos", "plain": "A consensus protocol: replicas promise ballots and accept proposals, so only one value wins."},
  {"term": "Ballot", "plain": "The number that a Paxos attempt carries. A replica refuses a ballot lower than its promise."},
  {"term": "Lightweight transaction (LWT)", "plain": "The compare-and-set of Cassandra on one partition, with `IF NOT EXISTS` or `IF`, run with Paxos."},
  {"term": "Accord", "plain": "The transaction protocol of Cassandra 6.0: one transaction across partitions, alpha in the image of the lab."}
 ],
 "explain_back": {
  "prompt": "A friend says: \"NoSQL databases have transactions now, so we put the payment in one and stop there.\" Explain what DynamoDB, MongoDB and Cassandra each do when two writers meet, and when you lay out the payment in a different way.",
  "answer": "Across partitions, no single machine makes a change all or nothing, so each store makes each participant promise first and records one decision. DynamoDB rejects the prepare of a second transaction on a busy item, cancels it with TransactionConflict, and leaves the retry to our code. Its decisions live in a ledger table, so another coordinator can finish a transaction. MongoDB reads a snapshot and fails the second writer of a document with WriteConflict, so we run the whole transaction again, reads included, and it aborts a transaction after 60 seconds. Cassandra 5.0 has only compare-and-set on one partition: an LWT, four Paxos rounds. Accord, for many partitions, is alpha in 6.0. So transactions exist, but they cost writes, retries and time, and none spans two separate services. For a payment between two accounts, I use a saga of one-document writes, guarded by the payment id and run by a workflow engine, with a refund as compensation. I keep a transaction for writes that must be one step, inside one partition if I can."
 },
 "deeper": {
  "minutes": 10,
  "body": "The DynamoDB paper has more ideas than this lesson uses. A `GetItem` does not wait for a prepared transaction: it returns the last committed value. A storage node can also buffer a plain write until a prepared transaction completes, in place of a rejection. `TransactGetItems` reads each item two times and succeeds only if nothing changed between the two reads. For deleted items, a node keeps one maximum delete timestamp for each partition. Read sections 3 and 4.\n\nJepsen tested MongoDB 4.2.6 in 2020. Its report says that the transactions failed to keep snapshot isolation, even with the strongest settings. It also tells users to take care to use write concern `majority`. The lab sets `readConcern` snapshot and `writeConcern` majority on each transaction for that reason. The report also shows how a test harness finds lost writes.\n\nThe `cassandra.yaml` of 5.0.9 explains the switch to Paxos v2. Run a full repair on each node, set `paxos_variant: v2`, and restart one node at a time. The file says that a rollback to v1 is safe.\n\nThe lesson \"Distributed SQL: Spanner, CockroachDB and Aurora DSQL\" takes the next step. There, each participant of two-phase commit is a group of replicas with consensus."
 },
 "sources": [
  {"title": "Idziorek et al.: Distributed Transactions at Scale in Amazon DynamoDB, USENIX ATC 2023", "url": DDB_PAPER},
  {"title": "Amazon DynamoDB: transactions", "url": DDB_DOCS},
  {"title": "MongoDB: production considerations for transactions", "url": "https://www.mongodb.com/docs/manual/core/transactions-production-consideration/"},
  {"title": "Jepsen: MongoDB 4.2.6 (2020)", "url": "https://jepsen.io/analyses/mongodb-4.2.6"},
  {"title": "Instaclustr: Apache Cassandra 6 Accord transactions, what you need to know (2026)", "url": ACCORD}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/txn08_stage.py), added by another agent
from txn08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/txn-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
