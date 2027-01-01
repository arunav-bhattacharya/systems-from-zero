"""The eight parts of lesson txn-02: one part for each chapter of the film (videos/films/txn-02), with Oskar, Mila, Olivia, the ten roses and the same
numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """Two programs read the same number, each one calculates, and each one writes the full result. Then one of the two changes is lost, and no error comes.

Greenleaf is an app for plant shops. Oskar is a gardener and uses it in his shop. Mila helps him, and sells on the telephone. Olivia is a developer of the app.

In its database, each kind of plant is a row of the table `plants`. The column `n` says how many are left. This is what happened to the rose:

| Time | Who | What | `n` |
|---|---|---|---|
| 10:14:10 | Oskar | opens the page: 10 | 10 |
| 10:14:40 | Mila | opens the page: 10 | 10 |
| 10:16:10 | Oskar | saves 10 - 3 = 7 | 7 |
| 10:16:40 | Mila | saves 10 - 2 = 8 | 8 |

Right is 10 - 3 - 2 = 5. Both sales are in the table `sales`, so the sales are right, and only the number is wrong.

This fault has the name lost change. In books, you also find "lost update". It needs three steps in a program: read, calculate, write.

How often does it happen? This depends on the time between the read and the write:

- A program needs some milliseconds. So the fault is rare, but it does not go away.
- A person has a page open for minutes. Take one sale each 20 minutes, and a page that is open for 2. Two minutes are a tenth of 20, so about one of ten sales meets another one.

In a test with ten days of sales, it was 180 of 2,033 sales: 8.9 of 100.

Two ideas that do not help:

- Make the program quicker. The time gets shorter, but it is never zero.
- Look at the tests. They sell one after the other, and then all is right.

In the boxes, one terminal plays three consoles of PostgreSQL. `first "..."` sends one command to the first console, `second "..."` to the second one, and `third "..."` to the third one. Each console is a connection of its own, and it stays open. So the order of the lines is the order in time.

Next action: start the database, and lose three roses."""

P1 = """A lock on a row says: one transaction may change this row now, and the others wait. PostgreSQL locks a row at each `UPDATE`. But this lock comes after the calculation, so it does not stop the fault.

A transaction is a group of commands between `BEGIN` and `COMMIT`. All its changes count, or none. A row lock stays until its transaction ends.

Now the same two sales, each one in a transaction:

| Step | First console | Second console |
|---|---|---|
| 1 | reads 10 | reads 10 |
| 2 | writes 7, and has the lock | |
| 3 | | wants to write 8, and waits |
| 4 | `COMMIT`, the lock is free | |
| 5 | | writes 8 |

The lock works: the two writes do not mix, and one comes after the other. But the 8 was ready in step 1. The lock only chose the time at which the wrong number comes into the row.

So a cure must do one of these things:

1. Nobody calculates outside of the database.
2. The lock comes before the read.
3. The write checks that the number is still the old one.
4. The database checks it, and refuses the late write.

These are the four ways of this lesson, and the two cashiers in the box below use the same four.

Can you see who waits? Yes. The view `pg_stat_activity` has one row for each connection. A connection that waits for a lock has the word `Lock` in the column `wait_event_type`. A view is a stored query, and you read it like a table.

Next action: run the same two sales again, and look at the wait."""

P2 = """Send the difference, and not the result. This is the best way for each plus and minus:

```sql
UPDATE plants
SET n = n - 3, version = version + 1
WHERE id = 7 AND n >= 3;
```

- `n = n - 3` lets the database calculate. No program has an old number.
- `n >= 3` stops a sale of plants that are not there.
- `version` is for the next part: each change of the row makes it one higher.

At the normal level, Read Committed, a query reads from a snapshot: all rows as they were committed at one moment. So why does the late `UPDATE` not calculate with the old 10? Because an `UPDATE` has its own rule:

1. It finds the row, and waits for its lock.
2. After the wait, it takes the newest committed row.
3. It checks its `WHERE` again with this row, and then it calculates.

So the second console gets 7 - 2 = 5. If the first console takes its change back with `ROLLBACK`, it gets 10 - 2 = 8, and this is right too.

The answer of an `UPDATE` is the number of changed rows. `UPDATE 0` is no error, so your program must look at it:

```kotlin
val changed = take(plant, pieces)
if (changed == 0) {
  db.rollback()
  return "only a few are left"
}
saveSale(plant, pieces)
db.commit()
```

`take` is the `UPDATE` above, and it returns the number of changed rows. The sale and the number are in one transaction. So both count, or none of them.

You can also do both in one command. `WITH taken AS (UPDATE ... RETURNING id)` gives its changed rows to the `INSERT` behind it. With no changed row, no sale is saved. The box shows it.

Keep a rule in the table too: `CHECK (n >= 0)`. It refuses each number below zero, also from a program that forgot the condition. But it gives an error, and not a clear zero.

Next action: run both sales, and then try to sell six of five."""

P3 = """Sometimes `n = n - 3` is not enough, because something outside of the database needs the number first. Then lock the row before the read, or check a version at the write.

Lock the row first. Oskar has a price rule in the program: with 8 roses or more, each one costs 9 dollars, and with fewer, 10 dollars. So the program reads, calculates and writes:

```sql
BEGIN;
SELECT n FROM plants
WHERE id = 7 FOR UPDATE;
-- fewer than 3 left? ROLLBACK, and stop
-- calculate the price
UPDATE plants
SET n = n - 3, version = version + 1
WHERE id = 7;
COMMIT;
```

`FOR UPDATE` locks the row at the `SELECT`. Another sale of this plant waits, as with an `UPDATE`. The first sale reads 10: 3 x 9 = 27 dollars. The second one waits, reads 7, and takes 2 x 10 = 20 dollars.

| Who | Waits? |
|---|---|
| an `UPDATE` of this row, or a `SELECT ... FOR UPDATE` | yes |
| a plain `SELECT` | no, it reads the saved 10 |
| a sale of another plant | no, each row has its own lock |

All programs that change the number must play by this rule. One old program that reads with no lock writes its 8 again. And keep the lock short: all other sales of this plant wait.

Check a version. Oskar counts the roses by hand, and types how many he found. Here is no minus, and the page is open for minutes. No lock can stay so long. So the page remembers the version that it read, and the write has a condition:

```sql
UPDATE plants
SET n = 8, version = 2
WHERE id = 7 AND version = 1;
```

If somebody changed the row, its version is not 1 any more, and the answer is `UPDATE 0`. Then:

1. Read the row again: 7, version 2.
2. Show the person both numbers: "You saw 10. Now it is 7."
3. Save the new decision with the new version.

And do not write again with no question. After a count by hand, only the person can decide.

This works only if each change makes the version higher, also each sale. So a live service needs this order:

1. Add the column, with 1 in each row. Old programs still work.
2. All programs make it higher with each change.
3. Only then, the pages check it.

Next action: run both ways, and look for the zero."""

P4 = """At the level Repeatable Read, PostgreSQL refuses the late write. Your program then begins again.

An isolation level says how much a transaction sees from the work of others. At Repeatable Read, all commands of a transaction read from one snapshot. If a row changed after this snapshot, the transaction cannot change it any more:

```text
ERROR:  could not serialize access
  due to concurrent update
```

The code of this error is 40001. It means: nothing was saved, begin again from `BEGIN`. So each program at this level needs a loop, at most five times. The lesson "What a transaction promises: ACID and isolation levels" has this loop.

MySQL uses the same name for its normal level, and it does not refuse. In the test, MySQL 8.4 took the 8 over the 7 with no error. The ways 1 and 2 gave 5 there too.

Now the load: 1,000 sales, 20 programs, each with 2 ms between read and write. First all sales take one plant, and then they take 200 plants:

| Way | Lost, one plant | Tries | Seconds | Lost, 200 plants | Tries |
|---|---|---|---|---|---|
| no cure | 944 | 1,000 | 0.7 | 71 | 1,000 |
| `n = n - 1` | 0 | 1,000 | 0.6 | 0 | 1,000 |
| `FOR UPDATE` | 0 | 1,000 | 4.6 | 0 | 1,000 |
| version | 0 | 3,247 | 4.4 | 0 | 1,061 |
| Repeatable Read | 0 | 3,223 | 4.5 | 0 | 1,071 |

With no cure, 20 programs read the same number, and one write stays. So 19 of 20 are lost.

Why is `n = n - 1` so quick? Its lock starts after the work of the program. With `FOR UPDATE`, the lock stays during this work, so the sales stand in a line.

In this test, a refused sale begins again with no limit, and one needed 85 tries. With at most five tries, 400 to 423 of 1,000 sales were not done. So on one busy row, take one of the first two ways. With 200 plants, the sales rarely meet, and all were done, also with five tries.

| Question | Way | What waits | Your program must |
|---|---|---|---|
| only plus or minus? | `n = n - 3` | the other writer, very short | look at `UPDATE 0` |
| does the program calculate? | `FOR UPDATE` | the other writers, until `COMMIT` | be quick |
| is a person in between? | version | nobody at the read | look at 0 rows, and ask |
| do you need one snapshot anyway? | Repeatable Read | the other writer | catch 40001, and begin again |

Next action: run the same two sales in two databases, and then the load."""

P5 = """A list of jobs has the same fault. Each worker reads the first open job, does it, and marks it. So two workers can take the same one.

A job is a row in a table: here one bill that goes out by mail. A worker is a program that takes jobs. Six jobs of one second, and three workers:

| The `SELECT` ends with | Seconds | Mails |
|---|---|---|
| nothing | 6.1 | 18, each bill three times |
| `FOR UPDATE` | 6.1 | 6, but one works and the others wait |
| `FOR UPDATE SKIP LOCKED` | 2.0 | 6 |

`SKIP LOCKED` jumps over each row that another transaction holds. So each worker takes the next free job. Use it only for such a list. A report that reads its rows with `SKIP LOCKED` has rows missing, and nobody tells you. In the test, such a sum was 10 and not 20.

If a worker dies, its connection ends, and its transaction too. The lock is free, the job is still open, and the next worker takes it. This is quick if only the program dies. If its full computer dies, PostgreSQL does not see it at once, and the lock can stay for hours. The setting `tcp_keepalives_idle` makes this time shorter.

For a long job, do not hold the transaction open. It stops the clean-up of old rows in the full database. In the test, 10,000 old rows stayed until the `COMMIT`. So write a time into the row, and commit at once:

```sql
UPDATE jobs
SET worker = 'A', taken_until =
  now() + interval '15 minutes'
WHERE id = (
  SELECT id FROM jobs
  WHERE state = 'open'
  AND (taken_until IS NULL
    OR taken_until < now())
  ORDER BY id LIMIT 1
  FOR UPDATE SKIP LOCKED)
RETURNING id;
```

If the worker dies, the time goes by, and another worker takes the job. Take a time that is longer than a normal job. And give a worker a new name at each start. With its old name, it can finish a job that is not its own any more.

In a live service, change all workers first. An old worker does not look at `taken_until`, and takes the job too.

Now a job can run two times, because a slow worker looks like a dead one. This is also true for the short way: a worker can die after the mail, and before its `COMMIT`. So two more things:

- Give the mail service a key, for example `bill 1`. Then it sends one mail for each key. Not each service knows keys, so ask first. If it does not, a second mail is possible. The lesson "Rate limiting and idempotency keys" builds such a key.
- Mark the job only if it is still yours: `WHERE id = 1 AND worker = 'A'`. With `UPDATE 0`, another worker has it.

Next action: run the three ways, and then kill a worker."""

P6 = """Two transactions that lock the same two rows in different orders can wait for each other. So lock rows always in the same order.

Oskar also sells at the market, and these roses have a row of their own. Row 7 is the greenhouse, and row 8 is the market, each with 10 roses. He carries 4 to the market. At the same time, Mila brings 3 back:

| Step | Oskar | Mila |
|---|---|---|
| 1 | row 7: `n - 4`, has lock 7 | |
| 2 | | row 8: `n - 3`, has lock 8 |
| 3 | wants row 8, waits for Mila | |
| 4 | | wants row 7, waits for Oskar |

Nobody can go on. This is a deadlock: a circle of transactions, and each one waits for the next.

PostgreSQL waits one second (`deadlock_timeout`), and then it looks for a circle. It ends one of the transactions with the code 40P01. In the test, this was the transaction of Oskar, but PostgreSQL does not promise which one. Nothing of it is saved. So the loop of the program must also begin again after 40P01.

The better cure is one order for all, for example the smaller `id` first:

1. Oskar: row 7 minus 4, then row 8 plus 4.
2. Mila: row 7 plus 3, then row 8 minus 3.

Now Mila waits at row 7, and holds nothing. So no circle is possible. At the end, the greenhouse has 10 - 4 + 3 = 9, and the market has 10 + 4 - 3 = 11.

If you need both numbers first, lock both rows with one command:

```sql
SELECT id, n FROM plants
WHERE id IN (7, 8)
ORDER BY id FOR UPDATE;
```

`ORDER BY id` gives the order of the locks. This is also what you write in the lab.

A lock that stops a full table is another topic. It is in the lesson "Concurrency control: locks, deadlocks and SSI".

Next action: make a circle, and then do the same two moves in one order."""

P7 = """Not each number needs a cure, and some apps need no number at all. But after each repair of a program, somebody must repair the data.

You need no cure in these cases:

- Only one program writes the value, and it does one thing at a time.
- The new value does not come from the old one, for example "last watered: 9:00".

And a counter of views? One lost view harms nobody. But `views = views + 1` was not slower in three tests. So take it also there.

Another design has no number. The app adds up what came in, and takes away each sale:

| | One number | Add up the rows |
|---|---|---|
| A lost change | possible | not possible |
| Read it, 10 sales | 0.03 ms | 0.05 ms |
| Read it, 100,000 sales | 0.03 ms | 6 ms |
| "Not below zero" | one condition | a rule over many rows |

For the last line, see "Write skew and phantoms: when there is no row to lock". Greenleaf keeps both: the sales are the truth, and the number is a quick copy.

With the sales, Olivia finds each wrong number: what came in, minus what was sold. This is right only if each sale saves its row and its number in one transaction. In the test with ten days of the old program, 101 of 200 plants were wrong.

The order of the repair:

1. Stop the fault first. All programs that change the number use a cure.
2. Look at the list of wrong plants, and save it.
3. Add the difference, and do not write the full number. For the rose: 5 - 8 = -3, so `n = n - 3`. A sale in the same moment counts too. In a busy shop, repair each plant in a transaction of its own, so no lock stays long.
4. Count the real plants. Each difference is a row too, for example "broken: 1", in the same transaction as the number. If only the number changes, the next repair takes the count away.

In the test, a sale came in the middle. The difference gave 4, and 4 was right. The full number gave 5: the new sale was lost.

Next action: play ten old days, find the wrong plants, and repair them."""

ANALOGY = ("Anna and Ben sell tickets for a small theatre. They share one paper with the free seats: 50. Both look at it. Anna sells a ticket, and writes 49. Ben sells one too, and writes 49, because 50 is still in his head. Two seats are gone, and the paper says one.\n\n"
           "They have four ways. They write only \"minus one\". Or Anna holds the paper in her hand before she looks. Or Ben writes only if the paper still says 50. Or a third person stops Ben when his number is old.\n\n"
           "The picture stops here. Ben sees the paper in the hand of Anna. A program sees nothing, and must ask for the lock. And Ben can look, and then write too late. In the database, the check and the write are one command.")


def sections(figs, tries, refs):
    return [
        {"h": "Ten minus three minus two is eight", "q": "Why is a sale lost when both sales were saved?", "next": "Does the lock of the database not stop this?",
         "steps": [1, 5], "body": P0, "figure": figs["eight"], "refs": refs["iso"], "try": tries["lose"]},
        {"h": "The lock comes too late", "q": "Why does a lock on the row not help?", "next": "What is the best way for plus and minus?",
         "steps": [6, 8], "still": "8.96", "body": P1, "figure": figs["late"], "refs": refs["lock"], "try": tries["late"], "box": "analogy"},
        {"h": "Let the database calculate", "q": "What is the best way for plus and minus?", "next": "What if the program needs the number first?",
         "steps": [9, 11], "still": "9.96", "body": P2, "figure": figs["after"], "refs": refs["update"], "try": tries["minus"], "box": "mistake"},
        {"h": "Lock the row first, or check a version", "q": "What if a program or a person needs the number first?", "next": "Can the database do the check alone?",
         "steps": [12, 15], "still": "14.96", "body": P3, "figure": figs["version"], "refs": refs["select"], "try": tries["version"]},
        {"h": "The database refuses, and which way to take", "q": "Which of the four ways do you take, and what does it cost?", "next": "Does a list of jobs have the same fault?",
         "steps": [16, 19], "still": "18.96", "body": P4, "figure": figs["load"], "refs": refs["mysql"], "try": tries["load"]},
        {"h": "Three workers, one list of jobs", "q": "How do many workers share one list?", "next": "What if somebody needs two rows?",
         "steps": [20, 22], "still": "21.96", "body": P5, "figure": figs["jobs"], "refs": refs["select"], "try": tries["jobs"]},
        {"h": "Each one waits for the other", "q": "What happens when two transactions need the same two rows?", "next": "Do you always need a cure?",
         "steps": [23, 24], "still": "23.96", "body": P6, "figure": figs["circle"], "refs": refs["lock"], "try": tries["circle"]},
        {"h": "No cure, no number, and the repair", "q": "When do you need no cure, and how do you repair old numbers?", "next": "Repair the list of jobs in the lab",
         "steps": [25, 28], "still": "27.96", "body": P7, "figure": figs["repair"], "refs": refs["ddia"], "try": tries["repair"], "box": "world"},
    ]
