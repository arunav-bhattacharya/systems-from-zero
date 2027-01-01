"""The eight parts of lesson txn-01: one part for each chapter of the film (videos/films/txn-01), with Grace, the two accounts of Ivy and the same
numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """A report that reads in many queries adds up numbers of different moments. If money moves in between, the sum is wrong, and no error comes.

An account is one row in a table, and its balance is the money in it. The test has 1,000 customers with two accounts each, a main account and savings, and 50 dollars in each account. So the right sum is 2,000 x 50 = 100,000 dollars.

The report prints a page for each account, so it has one query for each account. First come all main accounts, then all savings. With 2 ms for each one, it needs 2,000 x 2 ms = 4 s. So two seconds lie between the main account of a customer and the savings.

Fernpay starts the planned transfers of its customers at two in the night, and the report too. In the morning, no planned transfer runs, so nobody sees the fault. This is how one transfer makes the sum wrong:

| Step | Who | What | Main | Savings |
|---|---|---|---|---|
| 1 | report | reads main: 50 | 50 | 50 |
| 2 | Ivy | moves 20 from savings to main | 70 | 30 |
| 3 | report | reads savings: 30 | 70 | 30 |

The report says 50 + 30 = 80, but both accounts have 100 all the time. In the other direction, it reads 50 and then 70, so 120.

In the test, ten mornings with no transfers were right. Of one hundred nights with transfers, NWRONG were wrong: NLOW too low and NHIGH too high.

Two ideas that do not help:

- Start the report at another time. Customers also move money by hand, all day. Then the fault comes less often, and it is harder to find.
- Make the report quicker. The time between two reads gets shorter, but it does not go away.

In the boxes, one terminal plays two consoles of PostgreSQL. `first "..."` sends one command to the first console, and `second "..."` sends one to the second console. Each console is a connection of its own, and it stays open. So the order of the lines is the order in time.

Next action: start the database, and make the sum wrong by hand."""

P1 = """Put changes that belong together between `BEGIN` and `COMMIT`. Then all of them happen, or none of them.

For the database, a transfer is two changes:

```sql
UPDATE ivy SET balance = balance - 20
WHERE name = 'savings';
UPDATE ivy SET balance = balance + 20
WHERE name = 'main';
```

With no `BEGIN`, each change is saved alone. This is called autocommit. If the program dies between the two, 20 dollars are gone.

| Word | Meaning |
|---|---|
| transaction | a group of changes: all of them count, or none |
| `BEGIN` | the group starts here |
| `COMMIT` | the group is complete: save it, and show it to all |
| `ROLLBACK` | throw the group away |
| atomic | all or nothing |

Who takes the change back, when the program is dead?

- The program dies: the connection ends with no `COMMIT`, and the database throws the changes away.
- The database dies: after the new start, it reads its log, the list on the disk with all changes. With no `COMMIT` in the log, a change does not count. In the test, the changed row was on the disk already, and it did not count either.

Then make the transfer again, from `BEGIN`.

One case is harder. The program sends `COMMIT`, and the connection breaks before the answer comes. In the program, this is an error with a code that begins with 08. The transfer is saved, or it is not: the program does not know. So give each transfer a number, and let a `UNIQUE` rule refuse this number when it comes again. The lesson "Rate limiting and idempotency keys" is about such a key.

What do others see in the middle? Nothing. In the box, the second console has taken 20 dollars out of the savings, and the first one still reads 50 and 50. After `COMMIT`, it reads both new numbers at once. PostgreSQL does not show a change before its `COMMIT` at any level.

Next action: kill a transfer in the middle, two times."""

P2 = """`BEGIN` alone does not make a report right. Take the level Repeatable Read, and all queries of the transaction read from one snapshot.

A snapshot is what was committed at one moment. An isolation level says how much a transaction sees from the work of others. The first difference between the levels is the time of the snapshot:

| Level | A new snapshot | The sum of Ivy |
|---|---|---|
| Read Committed, the normal one | for each query | 50 + 30 = 80 |
| Repeatable Read | one time, with the first query | 50 + 50 = 100 |

This is the full cure for the report:

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
-- all queries of the report
COMMIT;
```

In a program, set the level before the first query. The constant is in `java.sql.Connection`:

```java
db.setTransactionIsolation(
  TRANSACTION_REPEATABLE_READ);
db.setAutoCommit(false);
```

```kotlin
db.transactionIsolation =
  TRANSACTION_REPEATABLE_READ
db.autoCommit = false
```

The snapshot does not come with `BEGIN`. It comes with the first query after it. A transfer between the two is in the snapshot, with both its changes. So the sum is right.

The full report, one hundred nights, two reports side by side with the same transfers:

| | Right | Too low | Too high |
|---|---|---|---|
| Read Committed | NRIGHT | NLOW | NHIGH |
| Repeatable Read | 100 | 0 | 0 |

The price is hidden. To show old values, PostgreSQL keeps old versions of changed rows. A transaction at Repeatable Read holds all versions since its snapshot.

In a test, each of 2,000 rows was changed five times, while such a transaction was open. The command that cleans up, `VACUUM`, said: 10,000 are dead but not yet removable. After the `COMMIT`, it removed all of them. Four seconds do no harm, but six hours do. See "MVCC: versions, snapshots and VACUUM".

Next action: run the same two reads at both levels, and then five nights."""

P3 = """ACID is four promises. For each one, know what it does not promise.

| Letter | It promises | It does not promise |
|---|---|---|
| A, atomic | all changes, or none | that the transfer happens. Somebody must try again |
| C, consistent | the rules that you wrote hold | rules that nobody wrote |
| I, isolated | others do not disturb you | more than your level says |
| D, durable | after the answer to `COMMIT`, the change stays | anything, if the disk is lost |

C is mostly your own work. The table has the rule `CHECK (balance >= 0)`. So the database refuses to take 60 out of 50. But take 20 out of the savings and put 30 into main: this is saved, and the sum is 110. Nobody wrote a rule for the sum. A `CHECK` sees only one row.

After an error, a transaction is broken. PostgreSQL refuses each more command in it, and a `COMMIT` at the end answers `ROLLBACK`. So read the answer of `COMMIT`. In Java and Kotlin, each error is an exception: call `rollback()` there.

D has a setting. With `synchronous_commit = on`, the normal value, the answer to `COMMIT` comes after its line is on the disk. With `off`, the answer comes before, and a crash can take the last transactions away. They are lost completely, and never half. What a copy on another computer adds is in the lesson "PostgreSQL replication, backups and failover".

So "our database has ACID" does not answer the question of the report. Ask for the level.

Next action: break a rule that is written, and one that is not. Then kill the database."""

P4 = """A report only reads. When two programs read and then write, a snapshot alone is not enough.

Lost change. Main has 50. One program adds 20, and another one takes 10 away, so 60 is right. Both read 50. One writes 70, and then the other one writes 40:

| Level | Main at the end | |
|---|---|---|
| Read Committed | 40 | 20 dollars are lost, with no error |
| Repeatable Read | 70 | the late program gets error 40001 |

At Repeatable Read, PostgreSQL refuses to change a row that somebody else changed after your snapshot.

A rule over two rows. The card of Ivy says: both accounts together must keep at least 50 dollars. Two payments of 40 come at the same moment. Each one reads 100, and 100 - 40 = 60 is allowed. One takes from main, and the other one from savings. No row has two writers, so Repeatable Read finds nothing. 20 dollars are left, and the rule is broken.

Serializable promises more: the result is as if the transactions ran one after the other, in some order. Payment one reads what payment two changes, and payment two reads what payment one changes. No order explains both. So PostgreSQL refuses one:

```text
ERROR:  could not serialize access
  due to read/write dependencies
  among transactions
```

The refused payment begins again, reads 60, and says no: 60 - 40 = 20.

This is the full table, measured with PostgreSQL 18:

| | Read Committed | Repeatable Read | Serializable |
|---|---|---|---|
| Sees changes before `COMMIT` | no | no | no |
| A later query sees new values or rows | yes | no | no |
| A lost change | yes | 40001 | 40001 |
| Two payments break a rule together | yes | yes | 40001 |

The fourth name of the SQL standard, Read Uncommitted, works like Read Committed in PostgreSQL.

More ways against a lost change are in "Lost updates: row locks, SKIP LOCKED and job queues". More about rules over many rows is in "Write skew and phantoms: when there is no row to lock".

Next action: run both cases, and guess before each `COMMIT` if it works."""

P5 = """The error 40001 means: nothing was saved, try again. So a program at Repeatable Read or Serializable that writes needs a loop.

```kotlin
for (number in 1..5) {
  try {
    val answer = work()
    db.commit()
    return answer
  } catch (e: SQLException) {
    db.rollback()
    val again = e.sqlState == "40001"
    if (!again || number == 5) throw e
    val most = 10L * number // ms
    Thread.sleep(Random.nextLong(most))
  }
}
```

- `work()` has all queries and all changes. Only the last command again is wrong, because its numbers come from the old snapshot.
- `commit()` stands inside the `try`, because the error can come there.
- The wait is random, so two programs meet less often.
- After five tries, the error goes to the caller. Nothing is saved. Say this to the customer, and write it into the log of the team. If it happens often, many programs work on the same rows.
- Add 40P01, a deadlock: two transactions that wait for each other. Other errors, for example a broken `CHECK`, come again each time. Do not repeat them.

How often does it happen? Eight programs, 8,000 payments, three tests:

| Customers | Refused one time or more | Not done after five tries |
|---|---|---|
| 1,000 | MANY | 0 |
| 10 | FEW | FEWLOST |

Now the trap. Each try runs all lines of `work()` again. A call to a bank or a mail in there goes out again, and no `ROLLBACK` takes it back. In the test, the bank got two calls and sent 40 dollars, for one payment of 20.

So call after `COMMIT`. But a program can die between the two, and then nobody calls. Walk through each step:

| Step | If the program dies after it |
|---|---|
| 1 the payment and an order `7001, 20, not sent` are saved in one transaction | the order is open, and the next start finds it |
| 2 call the bank with the number 7001 | the order is still open. The next call has the same number, and the bank pays one time |
| 3 write `sent` | all is done |

This works only if the bank knows the number of an order and pays it one time. The number also helps when two programs read the same open order, and both call. And if the bank says no, a new transaction gives Ivy her money back, and closes the order.

Such a table of open orders is called an outbox.

Next action: run the demo, and compare the two last lines."""

P6 = """The normal level is enough for most work. Take a stronger one for a reason.

| Your work | Level | Because |
|---|---|---|
| one query, also a sum over all rows | Read Committed | one query has one snapshot |
| `SET balance = balance - 10` on one row | Read Committed | the database calculates with the newest value, and a later program waits |
| many queries that must fit together | Repeatable Read | one snapshot for all. If you only read, 40001 never comes |
| a rule over more than one row | Serializable, with the loop | only this level sees it. Or a lock, in a later lesson |

Both first lines were tested: 2,000 sums were right, while four programs moved money 94,270 times. And 2,000 rounds of plus 20 and minus 10 by eight programs gave exactly 50 + 20,000.

So the report has another cure too: one query for all accounts. But a program does not want all rows in its memory at one time. A cursor helps: it is one open query that gives its rows in portions. All portions come from one snapshot, also at Read Committed. But this report asks for the bookings of each account too, so it has many queries.

The names of the levels are the same in other databases, and the work is not. This is from their manuals, and from Hermitage, a set of tests for many databases:

- MySQL InnoDB: the normal level is Repeatable Read. Its queries read from one snapshot, but an `UPDATE` also works on rows that changed after it. So a lost change passes with no error, as the tests of Hermitage show.
- Oracle: it has only Read Committed and Serializable. Its Serializable reads from one snapshot of the start, and refuses a change of a row that changed after it. In Hermitage, two payments on two different rows both pass.
- SQL Server: the normal Read Committed works with locks, so a reader can wait for a writer. Repeatable Read still lets new rows in.

Two more rules:

- Keep a transaction short. Do not wait for a person or a web service in it.
- Write the level into the code of each transaction that needs it, so the next person sees it.

Next action: run the box, and look at the cursor."""

P7 = """The report is right from now on. The old reports are still wrong, and somebody believes them. So repair them, and prove that no money was lost.

At Fernpay, each transfer writes two bookings in the same transaction:

| transfer | customer | name | amount |
|---|---|---|---|
| 311 | 9 | savings | -20 |
| 311 | 9 | main | 20 |

The first 50 dollars of each account are a booking too. So three questions are enough:

1. Is a transfer only half there? The two bookings of each transfer must make 0. In the test, all NTRANS transfers did.
2. Is a balance wrong? Each balance must be the sum of its bookings. All 2,000 were.
3. What was the right sum of an old night? Add up all bookings before the report began. Each old night gave 100,000.

With the same list, Grace finds the reason for each wrong night. In one night, the sum was 99,980. Customer GAPC had GAPREAD dollars in the savings in the report, and GAPSTART at two o'clock. So a transfer of 20 dollars came before the report read this row, and after it had read the main account.

Then she prints the wrong reports again, marks them as corrected, and tells the office what happened. She does not change the old files in silence, because people worked with these numbers.

The time of a booking is the moment when its transaction began. Both bookings have the same time. So each sum has both of them, or none.

Next action: run the last box, and repair your own nights."""

ANALOGY = ("A house has a front room and a back room, with five boxes in each. You count the front room: five. While you walk, a helper carries two boxes from the back room to the front. You count the back room: three. Your sum is eight, and the house has ten.\n\n"
           "A photo of both rooms from above shows one moment, and you can count in it slowly. But no box may be on its way in it. So each move must be complete in the photo, or not there at all.\n\n"
           "The picture stops here. A photo is only for your eyes. A transaction also changes rows, and then the database must sometimes refuse it.")


def sections(figs, tries, refs):
    return [
        {"h": "The sum is wrong only at night", "q": "Why is a sum wrong when nobody took money?", "next": "How does a move stay complete?",
         "steps": [1, 5], "body": P0, "figure": figs["eighty"], "refs": refs["tutorial"], "try": tries["start"]},
        {"h": "Both changes, or none", "q": "What happens when a program dies in the middle?", "next": "Does this help the report?",
         "steps": [6, 11], "still": "9.96", "body": P1, "figure": figs["killed"], "refs": refs["tutorial2"], "try": tries["kill"], "box": "analogy"},
        {"h": "One snapshot for all queries", "q": "How does a report read many rows as they are at one moment?", "next": "What else does a transaction promise?",
         "steps": [12, 14], "still": "13.96", "body": P2, "figure": figs["nights"], "refs": refs["iso"], "try": tries["nights"]},
        {"h": "Four promises", "q": "What does ACID promise, and what does it not promise?", "next": "What if two programs write?",
         "steps": [15, 16], "still": "16.96", "body": P3, "no_figure": "Four promises with their limits are a table, and the box shows a written rule and a missing one.", "refs": refs["commit"], "try": tries["acid"]},
        {"h": "What each level lets through", "q": "What can go wrong when two programs write?", "next": "What does the program do with the error?",
         "steps": [17, 20], "still": "20.96", "body": P4, "figure": figs["refuse"], "refs": refs["iso"], "try": tries["levels"]},
        {"h": "Refused, so try again", "q": "How does a program repeat a transaction, and what must not be repeated?", "next": "Do you always need a stronger level?",
         "steps": [21, 23], "still": "23.96", "body": P5, "figure": figs["order"], "refs": refs["retry"], "try": tries["bank"], "box": "mistake"},
        {"h": "When the normal level is enough", "q": "Which level does your work need?", "next": "Who repairs the old reports?",
         "steps": [24, 26], "still": "24.96", "body": P6, "figure": figs["map"], "refs": refs["others"], "try": tries["normal"], "box": "world"},
        {"h": "The old nights", "q": "How do you prove that no money was lost?", "next": "Write the loop in the lab",
         "steps": [27, 28], "still": "27.96", "body": P7, "no_figure": "The proof is three counts, and the box prints them.", "refs": refs["ddia"], "try": tries["old"]},
    ]
