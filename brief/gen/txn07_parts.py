"""The eight parts of lesson txn-07 in the film form: one part for each chapter of the film (videos/films/txn-07), with the
same person (Max), the same payment (30.00, txf-1) and the same order. The film tells the story, the stage is the map, and
these texts are the work at the desk. Measured on the test Mac on PostgreSQL 18.7: brief/retrofit/txn-07.md."""

P0 = """Two commits on two databases are two separate decisions. If a program or a connection stops between them, one change stays and the other one is lost.

The example of this lesson is one payment of 30.00, from the wallet `w-17` to the café `m-cafe`. Its id is `txf-1`. Amounts are in cents, in the column `balance_minor`, so 10000 is 100.00.

| Database and row | Before | After the fault |
|---|---|---|
| `wallets`, row `w-17` | 10000 | 7000 |
| `payouts`, row `m-cafe` | 0 | 0 |

The demo `PlainPayment` makes this fault. It commits on `wallets`. Then it ends the session on `payouts`, as a restart of that server does, and the second commit fails. Three runs on the test Mac gave the same log. SQLSTATE is the error code of the SQL standard:

```text
txf-1  wallets: committed
txf-1  payouts: commit failed, SQLSTATE 57P01
txf-1  FATAL: terminating connection due to administrator command
txf-1  answer to the app: payment failed
w-17   = 7000
m-cafe = 0
```

In the labs, one PostgreSQL server holds the two databases. PostgreSQL cannot run one transaction across two databases, so for a transaction they are as separate as two machines. On one machine, a commit is one record in the write-ahead log, the file where the database writes each change first. Two machines have two logs, and no single record covers both.

Three repairs look good, and each one leaves the gap open:

- A refund is a new transaction, and it can fail too. Before it runs, other code can use the balance of 70.00.
- A second try needs a program that still runs and knows that the first try is half done.
- Two commits at the same moment do not help. One database can still refuse, or stop.

Next action: do the setup in the box, and write the two balances that you expect before you read them."""

P1 = """This protocol is two-phase commit (2PC). The coordinator is the program that runs it, and each database that holds a part of the data is a participant. All parts of the payment have one id: `txf-1`.

1. Phase 1, prepare. The coordinator sends each participant its statements, and asks it to prepare. A participant that can commit writes its changes and a prepare record to its disk. Then it votes yes.
2. The decision. If each vote is yes, the coordinator adds `txf-1 COMMIT` to the coordinator log, and it forces the line to the disk. This line is the commit point.
3. Phase 2, commit. The coordinator tells each participant to commit. If a participant does not answer, the coordinator sends the message again, because it cannot take the decision back.

So the protocol has two points of no return:

| After this | Who can no longer stop the payment |
|---|---|
| A yes vote | This participant. It cannot abort alone, also not after a restart |
| The log line | Everybody |

Two-phase commit does not hide the payment from a reader. The two commits of phase 2 land at two moments. Between them, a reader can see 7000 in `wallets` and still 0 in `payouts`.

The price is time with locks. After its statements, each participant needs two more questions with an answer, not one. The prepare records, the decision and the commits each wait for a disk, and the row locks stay through all of it.

Next action: cover the figure with your hand, and write its messages in the right order from memory."""

P2 = """One no vote stops the payment, and a vote that does not arrive counts as a no. The coordinator writes nothing to its log, and it rolls back each participant that prepared.

A transaction with no COMMIT line counts as aborted. This rule has the name presumed abort. It is safe, because no participant commits before the line exists.

In the lab data, a participant votes no in two cases:

| Cause | SQLSTATE |
|---|---|
| `payouts` has an entry with the same payment id | 23505, unique violation |
| The wallet has less money than the payment | 23514, check violation |

PostgreSQL says no only if a statement or the PREPARE fails. In the film, `payouts` checks the account of the café. Plain SQL does not do that. We ran this on `payouts`, for a café that is not in the table:

```text
payouts=# BEGIN;
BEGIN
payouts=*# UPDATE merchant_balances SET balance_minor = balance_minor + 3000 WHERE id = 'm-gone';
UPDATE 0
payouts=*# PREPARE TRANSACTION 'txf-9@payouts';
PREPARE TRANSACTION
```

The UPDATE changed 0 rows, and that is not an error. So PostgreSQL voted yes, and the money goes nowhere. Your code must read the row count, and send `ROLLBACK` if it is not 1. A foreign key on the merchant id also turns this case into an error.

Next action: find one UPDATE in your own service, and check that the code reads the row count."""

P3 = """In PostgreSQL, `PREPARE TRANSACTION 'txf-1@wallets'` is the yes vote, and `COMMIT PREPARED 'txf-1@wallets'` is phase 2.

After `PREPARE TRANSACTION`, the transaction belongs to no session. It stays on the disk with its locks until a session sends `COMMIT PREPARED` or `ROLLBACK PREPARED` with the same id. The PostgreSQL docs give these rules:

- The id, with the short name gid, is a string of less than 200 bytes, and it must be unique on the server. So the lab adds the name of the database: `txf-1@wallets`.
- Only the user that prepared the transaction, or a superuser, can finish it, and only from its own database.
- If `PREPARE TRANSACTION` fails, it becomes a `ROLLBACK`.
- The view `pg_prepared_xacts` lists the prepared transactions of one server. Two servers need two queries.

The feature is off by default: `max_prepared_transactions` is 0, and a change needs a restart of the server. The docs say that these commands are for transaction managers, not for applications.

One result surprises many engineers. Right after its own `PREPARE TRANSACTION`, the console on `wallets` read `w-17` as 10000. The prepared debit is invisible to each session, also to the session that made it, until `COMMIT PREPARED`.

In code, the order is the full protection. `Coordinator.run` of the lab prepares on each participant, calls `log.recordCommit(txId)`, and then sends each `COMMIT PREPARED`. `recordCommit` calls `force(true)`, so it returns only when the line is on the disk. If the line comes after the first commit, a crash between the two gives half a payment again.

Next action: run the first block of the box, and read the error before you change the setting."""

P4 = """A participant that voted yes and does not know the decision is in doubt. It keeps its locks until the coordinator reads the coordinator log again. So one stopped coordinator blocks each write to the locked rows. For this reason, 2PC has the name blocking protocol.

We stopped the work after the two votes, with the wallet still at 10000. On the test Mac, the databases showed this:

- `pg_prepared_xacts` listed `txf-1@payouts` and `txf-1@wallets`, also after a restart of the server.
- Reads did not wait, and they showed the old values: `w-17` 10000, `m-cafe` 0.
- A second payment on a locked wallet waited until its `lock_timeout` of 10 seconds. Three sessions waited 10.0 seconds each, and then failed with SQLSTATE 55P03. With no `lock_timeout`, PostgreSQL waits with no limit.
- `pg_blocking_pids` gave the blocker as process 0, because no session owns the transaction.

The docs also warn about VACUUM, the job that removes old row versions: an old prepared transaction stops this cleanup.

Recovery is the first job of the coordinator after a restart. It does this for each gid:

1. If the gid does not end with `@` and the name of the participant, leave it. Another coordinator owns it.
2. If the log has the line `<txId> COMMIT`, send `COMMIT PREPARED`.
3. If not, send `ROLLBACK PREPARED`. That is presumed abort again.

A person who decides by hand can break a payment. Take another payment, `txf-5`. An administrator rolls back `txf-5@payouts`, only to free the row of the café. If the log says `txf-5 COMMIT` and `wallets` committed, the café never gets its 30.00.

Next action: leave `txf-2` in doubt with the box, and watch terminal 3 wait."""

P5 = """You meet 2PC in two places: in a library of your service, and inside a distributed database.

In Java, the library is a transaction manager, for example Narayana in Quarkus. It uses XA, the X/Open standard between a transaction manager and each resource. So one transaction can change different products, for example PostgreSQL and a message broker. JTA, the Java Transaction API, is the Java form of XA:

- Each resource gives the manager an `XAResource` with the calls `start`, `end`, `prepare`, `commit`, `rollback` and `recover`.
- An `Xid` names the share of one participant, its branch. It has a format id, a global transaction id and a branch qualifier. That is the same idea as `txf-1@wallets`.
- pgJDBC, the PostgreSQL driver, sends `PREPARE TRANSACTION` for `prepare` and `COMMIT PREPARED` for `commit`.

`recover` returns only a list of ids. The decision must come from the log of the transaction manager. The Quarkus guide says that Narayana keeps this log in the folder `ObjectStore` on the local disk by default. A container that starts with a new, empty disk loses it, and then a person must decide each branch. The guide gives a fix: keep the log in a database, through JDBC.

XA has two more costs. Each database sees only its own locks, so no detector sees a deadlock across two products, and only a timeout ends it. And many systems have no XA, for example Redis, DynamoDB and the HTTP API of a card company.

Some distributed databases run 2PC inside. Google Spanner uses it for a write that touches more than one split, a range of rows on its own group of machines. The coordinator is such a group too. While most of its machines run, one stopped machine does not leave the others in doubt.

Next action: run `XaDemo`, and decode one gid of its output with `base64 -d`."""

P6 = """Use the simplest method that fits the place of your data:

| Question | If yes |
|---|---|
| Is all the data in one database, or in one distributed database? | One normal transaction. The database does the rest |
| Can each side prepare, and must all sides commit, or none? | 2PC or XA, with a log on a disk that stays |
| Is one side a separate service or a web API? | A saga with an id for each payment |

**A saga** is a chain of local transactions, each with a step that undoes its effect. Say that `payouts` becomes a separate service with a web API. Then the payment has three steps, and each step commits alone:

1. On `wallets`: debit `w-17`, and mark `txf-1` pending.
2. On `payouts`: credit `m-cafe`, and insert the payout entry of `txf-1`.
3. On `wallets`: mark `txf-1` done.

If step 2 can never succeed, a refund gives `w-17` its money back. Why is this better than the refund of part 1? The pending mark is in the database. After a crash, a job reads it, and it repeats the step or the refund until one succeeds.

So each step must be idempotent: a second run has the same effect as the first run. In the lab data, a second insert of `txf-1` fails with 23505, so the café gets its 30.00 one time. Each step releases its locks when it commits. The price is isolation. Between the steps, each reader sees the debit without the credit, and a refund is a new line on the statement, not a rollback.

Optional: a third way keeps the decision in the data. Percolator updated the web search index of Google on Bigtable, a database on many machines. Its client is the coordinator, but it has no log of its own. The client locks each cell that it writes, and one lock is the primary. The commit point is one row write: the client replaces the primary lock with a write record. If the client stops, a later transaction that finds an old lock reads the primary, and it finishes or removes the change.

The Percolator paper gives two costs. The late cleanup can delay a commit by tens of seconds. Its isolation level allows write skew, the subject of the lesson "Write skew and phantoms: when there is no row to lock".

Next action: do the box, and choose a method for each of its three jobs."""

P7 = """Look for old prepared transactions first. One old row in this list can block payments, and the error names only a lock timeout, not the old row:

```sql
SELECT gid, database, now() - prepared AS age
FROM pg_prepared_xacts ORDER BY prepared;
```

An empty list is good. On the test Mac, ten normal prepares and ten normal commits took 0.2 to 1.2 ms each. So an alarm at one minute is far above the normal time.

The rules of the film need these things in your project:

| Rule | What you set up |
|---|---|
| The coordinator log stays | A disk that lives longer than the container, or the log in a database |
| An alarm for old rows | The query above on each server, with a limit of one minute |
| Recovery comes first | The service calls `recover` before it takes new work |
| No slow call in between | Each call to another service comes before the first prepare |

If the list has an old row, do these steps in this order:

1. Find the coordinator. The part of the gid before the `@` is the payment.
2. If the coordinator still runs, wait: it can write the COMMIT line in the next moment. If it can start again, start it, and let its recovery finish the row.
3. If it cannot start, look for the COMMIT line in its log.
4. Connect to the database of the row. Send `COMMIT PREPARED` if the line is there, and `ROLLBACK PREPARED` if it is not.

Next action: run the query on one PostgreSQL server that you use at work."""

ANALOGY = ("In the sale of the house, the signed line in the register is the commit point. The picture stops at a crash. "
           "A lawyer can call the buyer and the seller. A database in doubt can ask nobody, so it waits with its lock.")


def sections(figs, tries, refs):
    """figs: sequence, states, crash, xid, percolator. tries: lose, trace, byhand, doubt, xa, choose."""
    return [
        {"h": "Two commits, one payment", "q": "How can a payment fail and still take the money?", "next": "How can two databases agree on one result?",
         "steps": [1, 2], "body": P0, "no_figure": "The film shows the two balances and the broken connection. The log and the table give the exact values.", "refs": refs["wal"], "try": tries["lose"]},
        {"h": "Promise, line, commit", "q": "How can two databases agree on one result?", "next": "What happens when one database says no?",
         "steps": [3, 7], "still": "7.95", "body": P1, "figure": figs["sequence"], "box": "analogy"},
        {"h": "One no stops it", "q": "What happens when one database says no?", "next": "Which commands do this in PostgreSQL?",
         "steps": [8, 8], "still": "8.95", "body": P2, "no_figure": "One rule and two causes: a short table. The film shows the refused change.", "try": tries["trace"]},
        {"h": "The commands in PostgreSQL", "q": "Which commands do this in PostgreSQL?", "next": "What if the coordinator stops in the middle?",
         "steps": [9, 10], "still": "9.97", "body": P3, "figure": figs["states"], "refs": refs["prepare"], "try": tries["byhand"]},
        {"h": "In doubt after a crash", "q": "What if the coordinator stops in the middle?", "next": "Who writes the coordinator in real work?",
         "steps": [11, 13], "still": "11.97", "body": P4, "figure": figs["crash"], "refs": refs["doubt"], "try": tries["doubt"]},
        {"h": "Where you meet it", "q": "Who writes the coordinator in real work?", "next": "When is something simpler enough?",
         "steps": [14, 14], "still": "14.97", "body": P5, "figure": figs["xid"], "refs": refs["xa"], "try": tries["xa"], "box": "world"},
        {"h": "When to use it", "q": "When is something simpler enough?", "next": "Which rules keep it safe?",
         "steps": [15, 15], "still": "15.97", "body": P6, "figure": figs["percolator"], "refs": refs["ways"], "try": tries["choose"]},
        {"h": "Dos and don’ts", "q": "Which rules keep it safe?", "next": "Build a coordinator that survives its own crash",
         "steps": [16, 17], "still": "16.97", "body": P7, "no_figure": "Rules with their reasons are a table.", "box": "mistake"},
    ]
