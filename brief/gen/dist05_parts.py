"""The eight parts of lesson dist-05: one part for each chapter of the film (videos/films/dist-05), with Paula, Tom, the three servers, the 4,000 customers
and the same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """Three servers have the same job, so that it also runs when one of them is down. Then something must decide who does it, or all three do it.

Paula owns canteens, and her guests pay with the app Fernpay. For this, Fernpay sends her one invoice each month. Tom is a developer there. These are the parts of the night:

| Part | What it does |
|---|---|
| server one, two, three | computers that work for many people |
| timer | starts the job at two o'clock, on each server |
| job `invoices` | makes an invoice and a letter for each of 4,000 customers, 100 in a second |
| table `invoices` | one row for each invoice, in PostgreSQL |
| print company | prints the letters and sends them |

And this was the night of November in the logs:

| Time | Server | Log |
|---|---|---|
| 02:00:00 | one | begins with customer 1 |
| 02:00:30 | two | begins with customer 1 |
| 02:00:40 | one | done, 4,000 invoices |
| 02:01:10 | two | done, 4,000 invoices |

Each customer got two letters, because each server made all 4,000. In the table were 8,000 invoices. Paula is customer 1500. Server one reached her after 15 seconds, and server two at second 45. Both logs say `done`, and none has an error.

In the boxes, `docker compose` starts a small copy of these parts on your computer. The nights run ten times quicker than real life: 40 seconds are four, and the clock in the log shows the time of the night.

The programs of the servers are short. Look into `env/night/job.py` while you read.

Next action: start the parts, and let all three servers do the job with no lock."""

P1 = """A lock for many servers is one small entry in a place that all of them can reach. It needs a limit, and the limit belongs into the same command.

Redis is a program that keeps entries in memory. Each entry has a name and a value. In the texts about Redis, the name is called "key". On this page, a key is only the key of a letter, in part 6.

```text
SET lock:invoices one NX PX 30000
```

| Piece | Meaning |
|---|---|
| `SET lock:invoices one` | the entry `lock:invoices` gets the value `one` |
| `NX` | only if the entry is not there |
| `PX 30000` | Redis deletes the entry after 30,000 ms, this is 30 seconds |
| answer `OK` | you have the lock |
| answer `(nil)` | no: somebody else has it |

Redis does one command after the other. So two servers can never both get `OK` for the same entry.

Why each piece is there:

- With no `PX`, a server that dies leaves its lock for ever. In the test, the two other servers asked for 150 seconds and then gave up. 1,700 customers had no letter.
- With the limit in a command of its own (`PEXPIRE`), a crash can come between the two commands. Then the limit is missing again.
- At its end, the job writes `done` into the database, and then it deletes the lock. So the next server that gets the lock sees that it has no work.

A lock with a limit is called a lease. It answers the question "what if the holder dies?". It does not answer "what if the holder is slow?". This was the night of November:

| Second | Who has the lock | At work |
|---|---|---|
| 0 | server one | one |
| 30 | the limit is over, server two takes it | one and two |
| 40 | (see the next part) | two |

Tom had chosen 30 seconds when the job needed 15. With more customers, it needed 28 in October and 40 in November. Nobody tells a server that its lock is gone.

Next action: run the box. Guess the answer of each `SET` first."""

P2 = """Write a random text into your lock, and delete the lock only if this text is still there. Both must be one step.

This is what the night did at second 40. Server one sent `DEL lock:invoices`, and the answer was 1: one entry deleted. But its own lock was gone since second 30. It deleted the lock of server two, and then server three got `OK`.

| How server one ended | What server three did |
|---|---|
| it wrote `done` | it saw `done`, and had no work. This was luck |
| with an error at its last 100 letters | it began with customer 1. 3,900 customers got three letters |

The mark is the random text of one try to take the lock, for example `6f1e`. In books, it is called lock token.

Why not the name of the server? One server can take the lock two times. After a new start, an old program can still run beside the new one. Both have the name `one`, but not the same mark.

Now the delete. `GET`, a look in your program, and then `DEL` are two commands, and the limit can end between them:

| Step | Server one | Lock |
|---|---|---|
| 1 | `GET`: `6f1e`, this is mine | `6f1e` |
| 2 | | the 30 seconds are over, server two writes `9c22` |
| 3 | `DEL`: 1 | nobody, and it was `9c22` |

A script is a small program that Redis runs as one command. No other command comes in between:

```lua
if redis.call('GET', KEYS[1])
    == ARGV[1] then
  return redis.call('DEL', KEYS[1])
end
return 0
```

`EVAL "..." 1 lock:invoices 6f1e` runs it. The 1 says how many names of entries follow. They go into `KEYS`, and the other words go into `ARGV`. So `KEYS[1]` is `lock:invoices`, and `ARGV[1]` is `6f1e`. Since version 8.4, Redis has one command for this: `DELEX lock:invoices IFEQ 6f1e`.

What this repairs, and what not: server three stays out at second 40. But server one and server two were both at work from second 30, and each customer still got two letters.

Next action: run the box, and find the line in which the wrong lock goes away."""

P3 = """Keep the limit short, and let a helper make it new while the job works. If the helper gets no yes, the job must stop.

A long limit protects a slow job, but then a dead server blocks the work for this long time. A short limit has the other problem. The helper solves it. It is a thread: a part of the same program that runs beside the work.

```lua
if redis.call('GET', KEYS[1])
    == ARGV[1] then
  return redis.call('PEXPIRE',
    KEYS[1], ARGV[2])
end
return 0
```

`PEXPIRE` sets a new limit in milliseconds. The script changes only a lock with the own mark. Tom takes a limit of 30 seconds, and the helper runs each 10 seconds, a third of it. If the message at second 20 gets no answer, the helper asks again at second 26. The job must stop only at second 30, and the lock ends at second 40.

The night with a job of 40 seconds: server one had the lock for the full time, and each customer got one letter.

What does the helper do with the answer?

| Answer | Meaning | What the job does |
|---|---|---|
| 1 | 30 seconds again | goes on |
| 0 | the lock is gone, or has another mark | stops before the next 100 letters |
| no answer | nobody knows | stops 20 seconds after the last yes |

The program counts from the moment when it sent the last message with a yes, and not from the answer. So it is never later than Redis. Between this stop and the end of the lock are 10 seconds: the time to end the work. If one step of your job needs longer than this, the limit is too short.

A stop is only a sign that the job looks at between two steps. Do not end the program in the middle of a step.

Libraries have such a helper. In Redisson for Java, its name is watchdog, and the limit is 30 seconds if you do not choose another one. It works only if you give no limit of your own with `lock()`.

Next action: run the box. In the last night, Redis gives no answer for four seconds of real time."""

P4 = """A program can stop at each line and go on later, and it notices nothing. Then it writes with a lock that is gone. So each holder gets a higher number, and the database refuses a lower one.

The test: server one is stopped from second 22 to second 82, with its helper. This is what the log says:

| Second | Server one | Lock | Server two |
|---|---|---|---|
| 20 | helper: 30 seconds again | one | |
| 22 | stops | one | |
| 50 | | limit over, two takes it | begins |
| 82 | goes on, sends 100 letters | two | at work |
| 82 | helper: 0, the job stops | two | at work |

In real life, a program stops when it cleans its memory, when its virtual computer is moved to another one, or when a laptop sleeps. Most stops are much shorter than a minute, but a stop needs only to be longer than what is left of the limit. And it can come right after "do I still have the lock?".

So the other side must decide. Redis counts the holders in the same script that gives the lock:

```lua
if redis.call('SET', KEYS[1],
    ARGV[1], 'NX', 'PX',
    ARGV[2]) then
  return redis.call('INCR', KEYS[2])
end
return 0
```

`INCR number:invoices` adds one and gives the new number. This entry has no limit, so the count never begins again. In books, such a number is a fencing token.

Each write of the job brings its number:

```sql
BEGIN;
UPDATE jobs
SET up_to = 2400, number = 33
WHERE month = '2026-11'
  AND number <= 33;
-- UPDATE 0: ROLLBACK, and stop
-- UPDATE 1: save the 100 invoices
COMMIT;
```

`BEGIN` and `COMMIT` make one transaction: the row and the invoices are both saved, or none. `<=` and not `<`, because the same holder writes many times.

With the number, server two took 34, wrote it into the row, and only then read `up_to`. One command does both:

```sql
UPDATE jobs SET number = 34
WHERE month = '2026-11'
  AND number <= 34
RETURNING done, up_to;
```

Zero rows mean: somebody with a higher number was here, so stop. Server two got `up_to` 2,300, and went on with customer 2,301. Server one came back with 33 and got `UPDATE 0`. Each customer got one letter.

Two edges:

- The order is important, because the database knows the 34 only after this write. In a test, server two read first, and server one came back before the write. Then the customers 2,301 to 2,400 got two letters.
- A program can stop inside its transaction. Then its lock on this row stays, and the next holder waits. `idle_in_transaction_session_timeout` in PostgreSQL ends such a transaction.

Next action: run the box, and compare the letters of the two nights."""

P5 = """The number works only where somebody checks it. A letter, a bank and Redis itself need their own answer.

The print company does not know our number, and the order of the steps does not help:

| Order | A crash in between |
|---|---|
| save the invoices, then send the letters | 100 letters are missing |
| send the letters, then save | the next holder sends 100 letters again |

So each letter gets a key, for example `2026-11-1500`: month and customer. The print company keeps a list of the keys, and prints each one one time. Then you can send a letter again with no harm. Payment services have this too, often under the name idempotency key. The lesson "Partial failure" builds it up.

If the other company takes no key, save the work as open, and let a person compare the two lists.

Redis can die too, and then the lock can be lost. Two tests:

| What happened | The lock | The next number |
|---|---|---|
| Redis is killed and starts again, with its normal settings | gone | 33 again |
| Redis dies, and the copy did not get the last change | not there | 33 again |

In both tests, server one had the lock with 33. Then server two also got `OK`, and also 33. The condition `number <= 33` is true for both, so the database lets both write. Redis saves its data on the disk only from time to time, and a copy gets each change some milliseconds later. So the lock and the count can be lost.

Do five Redis programs help? Redlock is a known way with five that do not know each other. A server has the lock if at least three say `OK`, and if this was quick enough. Nothing of this is measured here. In 2016, two people wrote about it:

- Martin Kleppmann: it depends on clocks, on a quick network and on short stops, and it gives no number that grows. For double work, it is too much. For money, it is not enough.
- Salvatore Sanfilippo, who made Redis: the clocks must only run at about the same speed. A last look at the time catches a slow network. A stop after this look is a problem of each lock with a limit.

Today, the page of Redis about locks names both texts. It asks you to use fencing tokens, and it says that its limits depend on the clock of the computer.

Next action: run the box. Server one dies after its letters, and before it notes this."""

P6 = """Before you build a lock, write down what must be true. If a table can check it, you need no lock for it.

For Fernpay, this must be true: one invoice for each customer and month.

```sql
CREATE UNIQUE INDEX one_invoice
ON invoices (customer, month)
WHERE state <> 'cancelled';
```

A unique index refuses a row with the same customer and month. A cancelled invoice does not count. On a large live table, take `CREATE UNIQUE INDEX CONCURRENTLY`, because the short form stops all writes until it is ready. If the table has doubles, this long form fails too, and leaves an index that is marked invalid. Delete this index, repair the rows, and try again.

Each server saves an invoice like this:

```sql
INSERT INTO invoices
  (customer, month, amount, state)
VALUES (1500, '2026-11', 310, 'open')
ON CONFLICT (customer, month)
  WHERE state <> 'cancelled'
  DO NOTHING
RETURNING customer;
```

The rule must be there first. With no such index, this command gives an error. So add the rule, and then start the new program.

`ON CONFLICT ... DO NOTHING` means: if the invoice is there, do nothing and give no error. `RETURNING` gives a row back only for a new invoice. Three servers with no lock made 4,000 invoices and 4,000 letters. They only did the work of reading three times.

The order for each letter:

| Step | State | A crash after this step |
|---|---|---|
| 1 save the invoice, `COMMIT` | `open` | the letter is missing |
| 2 send the letter, with its key | `open` | the letter is out, and nobody noted it |
| 3 write `sent` | `sent` | all is done |

Only the server that got a row back goes on to step 2. After a crash, `open` can mean both. So a small job, `again.py`, takes each invoice that is open for too long, and sends its letter again with the same key.

Is a database there anyway? Then `SELECT pg_try_advisory_lock(11)` gives a lock with no limit. The 11 is a number that you choose for this job. The lock belongs to the connection:

| What happens to server one | The lock |
|---|---|
| its program dies | free at once |
| it stops for 60 seconds | stays, and all others wait |
| the database ends the connection | free, and the old server cannot write with this connection any more |
| its computer loses its power | stays until the database notices it. With the normal setting of Linux, the first question comes after 7,200 seconds |

Take it when one connection stays open for the full job. A program between server and database that shares connections (a pool in transaction mode) breaks it, because the next command can use another connection.

Next action: run the box."""

P7 = """Repair the old data first, then add the rule. And let a monitor call if the job is not done.

After the night, each of the 4,000 customers had two invoices. In the test, 2,500 had paid one, 140 had paid both, and 1,360 had paid none. The rule cannot go in yet: `could not create unique index`. So Tom does this:

1. Cancel one invoice of each pair, and keep a paid one. Do not delete it, because a customer can have its letter in the hand.
2. Tell each customer which invoice counts: "Invoice 1500 counts. Invoice 5500 is cancelled." Only "pay one of the two" is not enough, because then somebody pays the cancelled one.
3. Who paid both gets one payment back. Its key is `back-` and the invoice.
4. Add the rule.
5. Run step 3 each day for some weeks, because somebody can still pay a cancelled invoice. With the key, each payment goes back one time.

How long is the limit? With no helper, take two times the longest run, and look at it again each month. With a helper, the limit must be longer than a normal stop of your program, and short enough that the others can wait for it.

These signs call Tom at night:

| Sign | Why |
|---|---|
| the job is not done at 02:10 | a job that never starts writes no error |
| a helper got 0, or a write got `UPDATE 0` | two servers were at work: find the reason |

And this is what each repair is for:

| What goes wrong | What stops it | Where |
|---|---|---|
| the server dies with the lock | a limit in the same command | Redis |
| it deletes the lock of another one | a mark and one script | Redis |
| the job is longer than the limit | a helper | the server |
| the server stops, and wakes up | a number | the database |
| the lock itself is lost | a unique rule | the database |
| a crash before or after the letter | the state `open`, and a key | the database and the print company |

The first three save double work, and the last three keep the result right. Is double work cheap, and does it harm nobody? Then take no lock. Can a table check what must be true? Then begin there, and add a lock only to save work.

Next action: run the last box. Then look for a lock in your own code, and ask what happens if two have it at once."""

ANALOGY = ("You book a meeting room from two to three. At ten to three, you go out for a phone call. At three, the next team comes in and draws its plan on the board. At ten past three, you come back. Nobody told you that your hour is over, so you wipe the board.\n\n"
           "A better door helps. Each team gets a code, and each new code is higher: 33, then 34. After 34 was there, the door does not open for 33.\n\n"
           "The picture stops here. You see that the door is closed. A program gets only `UPDATE 0`, and this is no error. So it must look at the answer. And the door protects only the room, and not the letters that you already sent.")


def sections(figs, tries, refs):
    return [
        {"h": "Two letters, one invoice", "q": "Why did two servers do the same job?", "next": "How can they know that the job is taken?",
         "steps": [1, 3], "body": P0, "figure": figs["night"], "refs": refs["job"], "try": tries["start"]},
        {"h": "A lock with a limit", "q": "How does one server say: I do it?", "next": "What does server one do at second 40?",
         "steps": [4, 6], "still": "4.96", "body": P1, "figure": figs["limit"], "refs": refs["set"], "try": tries["lock"]},
        {"h": "Only your own lock", "q": "How do you delete a lock, and not the one of somebody else?", "next": "How long must the limit be?",
         "steps": [7, 11], "still": "10.96", "body": P2, "figure": figs["delete"], "refs": refs["script"], "try": tries["mark"], "box": "analogy"},
        {"h": "Still at work", "q": "What if the job needs longer than the limit?", "next": "And if the full program stops?",
         "steps": [12, 13], "still": "12.96", "body": P3, "figure": figs["helper"], "refs": refs["helper"], "try": tries["helper"]},
        {"h": "A stop, and a number", "q": "Who stops a server that does not know that its lock is gone?", "next": "What does the number not protect?",
         "steps": [14, 16], "still": "16.96", "body": P4, "figure": figs["number"], "refs": refs["number"], "try": tries["stop"], "box": "mistake"},
        {"h": "Letters, and a lost lock", "q": "What does the number not protect?", "next": "Do I need a lock at all?",
         "steps": [17, 19], "still": "17.96", "body": P5, "figure": figs["lost"], "refs": refs["lost"], "try": tries["key"]},
        {"h": "A rule, and no lock", "q": "Do I need a lock at all?", "next": "And the double invoices of November?",
         "steps": [20, 23], "still": "20.96", "body": P6, "figure": figs["rule"], "refs": refs["pg"], "try": tries["rule"]},
        {"h": "Repair November, and choose", "q": "What happens to the double invoices, and which repair do I need?", "next": "Build it in the lab",
         "steps": [24, 28], "still": "25.96", "body": P7, "figure": figs["repair"], "refs": refs["index"], "try": tries["repair"], "box": "world"},
    ]
