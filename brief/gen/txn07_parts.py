"""The eight parts of lesson txn-07: one part for each chapter of the film (videos/films/txn-07), with the same person (Max), the
same payment (30.00, txf-1) and the same order. The film tells the story, the stage is the map, and these texts are the work at
the desk. Each number is from a run on the test Mac with PostgreSQL 18.7 (brief/runs/txn-07) or from a source in `refs`."""

P0 = """Two commits on two databases are two separate decisions. If a program or a connection stops between them, one change stays and the other one is lost.

The example of this lesson is one payment of 30.00, from the wallet `w-17` to the café `m-cafe`. Its number is `txf-1`. The column `balance_minor` counts in cents, so 10000 is 100.00. A whole number of cents has no rounding error.

| Database and row | Before | After the fault |
|---|---|---|
| `wallets`, row `w-17` | 10000 | 7000 |
| `payouts`, row `m-cafe` | 0 | 0 |

The demo `PlainPayment` makes this fault. It commits on `wallets`. Then it ends the session on `payouts`, as a restart of that server does, and the second commit fails. This is the log of the program:

```text
$ grep txf-1 payments.log
txf-1  wallets: committed
txf-1  payouts: commit failed, SQLSTATE 57P01
txf-1  FATAL: terminating connection due to administrator command
txf-1  answer to the app: payment failed
```

SQLSTATE is the error code of the SQL standard. 57P01 means that somebody ended the session.

Three repairs look good, and each one leaves the gap open:

- A refund is a new payment, and it can fail too. Before it runs, other code can use the balance of 70.00.
- A second try needs a program that still runs, and that knows that the first try is half done.
- Two commits at the same moment do not help. One database can still refuse, or stop.

Next action: do the setup in the box, and write the two balances that you expect before you read them."""

P1 = """A transaction is a group of changes that happen all together, or not at all. Three commands control it:

| Command | What it does |
|---|---|
| `BEGIN` | It opens the package. The prompt gets a star: `wallets=*#` |
| `COMMIT` | It makes the changes final, and each session can see them |
| `ROLLBACK` | It removes each change of the package |

The example of the film moves 10.00 between two wallets:

| Moment | `w-17` | `w-18` | Sum |
|---|---|---|---|
| Before | 100.00 | 50.00 | 150.00 |
| Between the two changes | 90.00 | 50.00 | 140.00 |
| After | 90.00 | 60.00 | 150.00 |

With no `BEGIN`, a stop between the two changes left 9000 and 5000 in the table: 10.00 were nowhere. With `BEGIN`, the same stop left 10000 and 5000.

Three details matter in your own code:

- No `BEGIN` means that each statement is a transaction of its own, and PostgreSQL commits it at once. A `ROLLBACK` after it does nothing, and it prints `WARNING:  there is no transaction in progress`.
- An error stops the full package. The prompt changes to `wallets=!#`, and PostgreSQL refuses each statement until the end of the transaction. If you send `COMMIT` now, the answer is `ROLLBACK`.
- A closed connection ends an open transaction, and PostgreSQL rolls it back. So an open transaction lives only as long as its session.

Before the commit, another session reads the old values. It does not wait, because PostgreSQL keeps the old version of the row for it. The lesson "MVCC: versions, snapshots and VACUUM" shows how.

Next action: open two consoles with the box, and look at the same two rows from both sides."""

P2 = """PostgreSQL writes each change to a log on the disk before it answers "commit". The name of this file is write-ahead log, with the short name WAL.

The tool `pg_waldump` shows its lines. This is the full record of one transaction with two changes, shortened:

```text
Heap         len  72, tx: 767, desc: HOT_UPDATE ... blk 0
Heap         len  72, tx: 767, desc: HOT_UPDATE ... blk 0
Transaction  len  34, tx: 767, desc: COMMIT
```

`HOT_UPDATE` is a kind of row change, and `blk 0` is the number of its page. Two lines are the two changes, and the last line decides. It has 34 bytes. Each line has a check value (CRC), so a line that is only half there does not count.

Why not write the rows to their places at once? PostgreSQL keeps a table in pages of 8 kB, and one transaction can change pages at many places of the disk. The log gets all lines at its end, in one go. The pages follow later.

After a crash, the server reads the log and makes the changes again. Its messages say so. `0/1BC6F30` is a position in the log:

```text
LOG:  database system was not properly shut down; automatic recovery in progress
LOG:  redo starts at 0/1BC6F30
LOG:  redo done at 0/2479EE0
```

An `UPDATE` locks its row until the end of the transaction. You write no command for it. The second payment on the same wallet waits, and then it uses the new value: 10000, then 7000, then 6500. With `lock_timeout` at its default of 0, it waits with no limit.

One setting changes the promise. With `synchronous_commit = off`, PostgreSQL answers before the line is on the disk. A crash can then lose the newest payments, but never a half one.

Next action: kill the server in the box, and predict the two balances first."""

P3 = """Two-phase commit (2PC) gives the payment one decision in one place. The coordinator is the program that runs it. Each database that holds a part of the data is a participant.

1. Phase 1, prepare. The coordinator sends each participant its statements, and asks it to prepare. A participant that can commit writes its changes and a prepare record to its disk. Then it votes yes.
2. The decision. If each vote is yes, the coordinator adds `txf-1 COMMIT` to its own log, and it forces the line to the disk. This line is the commit point.
3. Phase 2, commit. The coordinator tells each participant to commit. If a participant does not answer, the coordinator sends the message again, because it cannot take the decision back.

So the protocol has two points of no return:

| After this | Who can no longer stop the payment |
|---|---|
| A yes vote | This participant. It cannot abort alone, also not after a restart |
| The log line | Everybody |

One no vote stops the payment, and a vote that does not arrive counts as a no. In the film, `payouts` has a rule for closed accounts. The coordinator writes nothing to its log. It sends a rollback to each participant, also to one that did not answer.

A payment with no COMMIT line counts as aborted. This rule has the name presumed abort. It is safe, because no participant commits before the line exists.

Two-phase commit does not hide the payment from a reader. The two commits of phase 2 land at two moments. Between them, a reader can see 7000 in `wallets` and still 0 in `payouts`.

Next action: cover the figure with your hand, and write its messages in the right order from memory."""

P4 = """In PostgreSQL, `PREPARE TRANSACTION 'txf-1@wallets'` is the yes vote, and `COMMIT PREPARED 'txf-1@wallets'` is phase 2.

The promise is a line in the write-ahead log. This is what `pg_waldump` shows for the two commands, shortened:

```text
Transaction  len 301, desc: PREPARE gid txf-1@wallets
Transaction  len  42, desc: COMMIT_PREPARED 757
```

After `PREPARE TRANSACTION`, the change belongs to no session. It stays on the disk with its locks until a session sends `COMMIT PREPARED` or `ROLLBACK PREPARED` with the same id. These rules apply:

- The id has less than 200 bytes, and it is unique on the server. So the lab adds the name of the database: `txf-1@wallets`.
- Only the user that prepared the change, or a superuser, can finish it, and only from its own database.
- If `PREPARE TRANSACTION` fails, it becomes a `ROLLBACK`.
- `max_prepared_transactions` is 0 by default. A new value needs a restart of the server. The docs recommend at least the value of `max_connections`.

The docs also say that these commands are for transaction managers, not for applications. You use them by hand only to learn, or to repair.

Look out for one trap. PostgreSQL says no only if a statement or the PREPARE fails. An UPDATE of a row that does not exist is no error:

```text
payouts=*# UPDATE merchant_balances SET balance_minor = balance_minor + 3000 WHERE id = 'm-gone';
UPDATE 0
payouts=*# PREPARE TRANSACTION 'txf-9@payouts';
PREPARE TRANSACTION
```

PostgreSQL voted yes, and the money goes nowhere. So your code must read the row count, and send `ROLLBACK` if it is not 1.

In code, the order and the recovery together protect the payment. `recordCommit` of the lab calls `force(true)`, so it returns only when the line is on the disk.

Next action: run the first block of the box line by line, and read the error before `ALTER SYSTEM`."""

P5 = """A participant that voted yes and does not know the decision is in doubt. It keeps its locks until the coordinator reads its log again. So one stopped coordinator blocks each write to the locked rows. For this reason, 2PC has the name blocking protocol.

We stopped the work after the two votes, with the wallet still at 10000. On the test Mac, the databases showed this:

- `pg_prepared_xacts`, the view of all prepared transactions of the server, listed `txf-1@payouts` and `txf-1@wallets`, also after a restart of the server.
- Reads did not wait, and they showed the old value: `w-17` 10000.
- A second payment on the locked wallet waited until its `lock_timeout` of 10 seconds, and then failed with SQLSTATE 55P03.
- `pg_blocking_pids` gave the blocker as process 0, because no session owns the transaction.

The docs also warn about VACUUM, the job that removes old row versions. It cannot remove a version that died after the prepared transaction started.

Recovery is the first job of the coordinator after a restart. It does this for each id:

1. If the id does not end with `@` and the name of the participant, leave it. Another coordinator owns it.
2. If the log has the line `<txId> COMMIT`, send `COMMIT PREPARED`.
3. If not, send `ROLLBACK PREPARED`. That is presumed abort again.

So a person must never decide from the age of a row. Only the log says how the payment ends.

Next action: leave `txf-2` in doubt with the box, and watch terminal 3 wait."""

P6 = """You meet 2PC in two places: in a library of your service, and inside a distributed database.

In Java, the library is a transaction manager, for example Narayana in Quarkus. It uses XA, a standard list of calls. The transaction manager sends `prepare` and `commit` to each database, as you did by hand.

So one transaction can change different products, for example PostgreSQL and a message broker, a program that keeps messages until another program reads them. Each of them is a resource. JTA, the Java Transaction API, is the Java form of XA:

- Each resource gives the manager an `XAResource` with the calls `start`, `end`, `prepare`, `commit`, `rollback` and `recover`.
- An `Xid` names the share of one participant, its branch. That is the same idea as `txf-1@wallets`.
- pgJDBC, the PostgreSQL driver, sends `PREPARE TRANSACTION` for `prepare` and `COMMIT PREPARED` for `commit`.

pgJDBC joins the three parts of an `Xid` with `_`. It writes two of them in Base64, bytes as plain letters and digits. So an operator sees this id in `pg_prepared_xacts`:

| Part of `1001_dHhmLTc=_d2FsbGV0cw==` | Meaning |
|---|---|
| `1001` | The format id, a number |
| `dHhmLTc=` | The global id: `txf-7` |
| `d2FsbGV0cw==` | The branch: `wallets` |

`recover` returns only a list of ids. The decision must come from the log of the transaction manager. Narayana keeps this log in the folder `ObjectStore` on the local disk by default. A container that starts with a new, empty disk loses it, and then nobody knows the decision. The Quarkus guide gives a fix: keep the log in a database, through JDBC.

XA has two more costs. No detector sees a deadlock across two products, so only a timeout ends it. And many systems have no XA, for example Redis, DynamoDB and the HTTP API of a card company.

Some distributed databases run 2PC inside. Google Spanner uses it for a write that touches more than one split, a range of rows on its own group of machines. The coordinator is such a group too, so one stopped machine does not leave the others in doubt.

Next action: run `XaDemo`, and decode one id of its output with `base64 -d`."""

P7 = """Use the simplest method that fits the place of your data:

| Question | If yes |
|---|---|
| Is all the data in one database, or in one distributed database? | One normal transaction |
| Can each side prepare, and must all sides commit, or none? | 2PC or XA, with a log on a disk that stays |
| Is one side a separate service or a web API? | A saga, with an id for each payment |

A saga is a chain of local transactions, each with a step that undoes its effect. Say that `payouts` becomes a separate service with a web API. Then the payment has three steps, and each step commits alone:

1. On `wallets`: debit `w-17`, and mark `txf-1` pending.
2. On `payouts`: credit `m-cafe`, and insert the entry of `txf-1`.
3. On `wallets`: mark `txf-1` done.

If step 2 can never succeed, a refund gives `w-17` its money back. After a crash, a job reads the pending mark and repeats the step. So a second run must have the same effect as the first one. The price: between the steps, each reader sees the debit without the credit.

If you use 2PC, set up these four things:

| Rule | What you set up |
|---|---|
| The log of the coordinator stays | A disk that lives longer than the container, or the log in a database |
| An alarm for old rows | The query below on each server, with a limit of one minute |
| Recovery comes first | The service calls `recover` before it takes new work |
| No slow call in between | Each call to another service comes before the first `BEGIN` |

```sql old_prepared.sql
SELECT gid, database, now() - prepared AS age
FROM pg_prepared_xacts ORDER BY prepared;
```

An empty list is good. Why one minute? A prepare and a commit took between 0.6 and 2.2 ms each on the test Mac, so one minute is far above the normal time.

If the list has an old row, do these steps in this order:

1. Find the coordinator. The part of the id before the `@` is the payment.
2. If the coordinator still runs, wait: it can write the COMMIT line in the next moment. If it can start again, start it.
3. If it cannot start, look for the COMMIT line in its log.
4. Connect to the database of the row. Send `COMMIT PREPARED` if the line is there, and `ROLLBACK PREPARED` if it is not.

Next action: run the query on one PostgreSQL server that you use at work."""

ANALOGY = ("In the sale of the house, the signed line in the register is the commit point. The picture stops at a crash. "
           "A lawyer can call the buyer and the seller. A database in doubt can ask nobody, so it waits with its lock.")


def sections(figs, tries, refs, zoom):
    """figs: sequence, crash, map. tries: lose, package, kill, trace, byhand, doubt, xa, choose. zoom: the big picture that the reader goes into."""
    return [
        {"h": "Two commits, one payment", "q": "How can a payment fail and still take the money?", "next": "How does one database keep two changes together?",
         "steps": [1, 5], "body": P0, "no_figure": "The film shows the two balances and the broken connection. The log and the table give the exact values.", "try": tries["lose"], "box": "analogy"},
        {"h": "One package of changes", "q": "How does one database keep two changes together?", "next": "How does the package survive a crash?",
         "steps": [6, 8], "still": "8.96", "body": P1, "no_figure": "Three commands and what they do: a table. The film shows the two consoles.", "refs": refs["begin"], "try": tries["package"]},
        {"h": "The log, a crash and a lock", "q": "How does the package survive a crash?", "next": "How can two databases agree on one result?",
         "steps": [9, 11], "still": "10.96", "body": P2, "no_figure": "The real lines of the log show it. The film draws the memory and the disk.", "refs": refs["wal"], "try": tries["kill"]},
        {"h": "Promise, line, commit", "q": "How can two databases agree on one result?", "next": "Which commands do this in PostgreSQL?",
         "steps": [12, 17], "still": "16.95", "body": P3, **({"zoom": zoom} if zoom else {}), "figure": figs["sequence"], "try": tries["trace"]},
        {"h": "The commands in PostgreSQL", "q": "Which commands do this in PostgreSQL?", "next": "What if the coordinator stops in the middle?",
         "steps": [18, 20], "still": "19.96", "body": P4, "no_figure": "Commands, their rules and one trap. The film shows the two consoles.", "refs": refs["prepare"], "try": tries["byhand"]},
        {"h": "In doubt after a crash", "q": "What if the coordinator stops in the middle?", "next": "Who writes the coordinator in real work?",
         "steps": [21, 24], "still": "21.96", "body": P5, "figure": figs["crash"], "refs": refs["doubt"], "try": tries["doubt"]},
        {"h": "The map, and where you meet it", "q": "Who writes the coordinator in real work?", "next": "When is something simpler enough?",
         "steps": [25, 26], "still": "25.96", "body": P6, "figure": figs["map"], "refs": refs["xa"], "try": tries["xa"], "box": "world"},
        {"h": "When to use it, and how", "q": "When is something simpler enough?", "next": "Build a coordinator that survives its own crash",
         "steps": [27, 29], "still": "28.96", "body": P7, "no_figure": "Questions with an answer and rules with a reason are tables.", "refs": refs["ways"], "try": tries["choose"], "box": "mistake"},
    ]
