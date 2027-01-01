"""The eight parts of lesson repl-03: one part for each chapter of the film (videos/films/repl-03), with Rosa, the card of Ivo and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """A copy of a database gets each change a little after the main database. A page that reads from the copy can miss the payment that was just confirmed.

Cityline has three databases with the same rows:

| Here | In PostgreSQL | What it does |
|---|---|---|
| main database | primary | takes all changes |
| copy A, copy B | standby, or replica | answer questions, and refuse each change |

Other texts say leader and follower. The reason for the copies is load: people open about twenty pages for each payment.

The copies follow the log of the main database, the write-ahead log (WAL). Each change is an entry in this list on the disk. Each place in the list has a position. The copies make the same changes in the same order.

Ivo's evening, with small positions:

| What happens | Main database | Copy A |
|---|---|---|
| Two other people pay | 40 | 38 |
| Ivo pays 50 dollars | 41, and the app says "paid" | 38 |
| Ivo opens his card | 41 | 38, so the page says 0 |
| Three seconds after the payment | 41 | 41 |

The app says "paid" before the copy has the payment. This is asynchronous replication, and it is the normal setting. So people can still pay when a copy is slow or off.

Without new changes, each copy becomes equal to the main database at some point. This is called eventual consistency. The word "eventual" has no number in it.

In the box, `main` and `copy` are short names for long commands. They run `psql`, the console of PostgreSQL, in two containers. `-T` lets it read its commands from the box, and `-q` hides messages such as `INSERT 0 1`. The line with `/dev/null` keeps a command from eating the next lines that you paste.

Next action: start the two databases, and try to change a row on the copy."""

P1 = """Make one copy slow on purpose. Then you can see the old balance with your own eyes, and the two positions that explain it.

On the copy, two commands are enough:

```sql
ALTER SYSTEM SET
  recovery_min_apply_delay = '3s';
SELECT pg_reload_conf();
```

`ALTER SYSTEM` writes the setting into a file of this database. `pg_reload_conf()` tells the database to read its settings again. From now on, each `COMMIT` counts on the copy three seconds after its time on the main database. The entries still arrive at once.

Do this only in a test: on a copy that your pages read, each balance gets three seconds older. To take it back, use `ALTER SYSTEM RESET recovery_min_apply_delay`. Never use `RESET ALL` on a copy. In this test it also removed `primary_conninfo`, the address of the main database, and the copy got no more changes.

Three questions show where each database is:

1. On main, `pg_current_wal_insert_lsn()` gives the end of the log. In the film: `0/16742E90`.
2. On the copy, `pg_last_wal_receive_lsn()` gives the end of the log that it received. In the film: `0/16742E90`.
3. On the copy, `pg_last_wal_replay_lsn()` says how far the changes are made. In the film: `0/16742E68`.

LSN means log sequence number: the position in the log, counted in bytes and written in two parts. A larger one is later. With the type `pg_lsn`, PostgreSQL compares two of them, and it can subtract them: here, 40 bytes are missing. This is the entry of the `COMMIT`.

A query sees only changes that are made. So the second answer says that copy A has the full log, and the balance is still 0.

Why `insert`, and not `pg_current_wal_lsn()`? That one gives the part of the log that is already written out. After a normal `COMMIT`, both were equal. With `synchronous_commit = off`, the written part ended before the payment, 192 bytes too early. The end of the log is right in both cases. Ask for it after the `COMMIT`.

Next action: pay, look, and compare the three positions."""

P2 = """A quiet test says nothing about the worst minute. A copy makes the changes one after the other, so each payment waits for all that stands before it.

This is how long payments needed until copy A showed them:

| Situation | Middle | Longest |
|---|---|---|
| quiet, 20 payments in a second | QMID ms | QMAX ms |
| one `UPDATE` of 2,000,000 rows | BMID ms | BIGS |
| a report of 6 s on the copy | R6MID ms | R6MAX s |
| a report of 60 s on the copy | R60MID s | R60MAX s |

Why does a report hold the payments? When a row changes, PostgreSQL keeps the old version, and `VACUUM` removes it later. This removal is also in the log. But the report on the copy still needs the old rows. So the copy waits, and everything behind it waits too.

`max_standby_streaming_delay` is the limit for this wait, and its normal value is 30 seconds. Then the report ends with `canceling statement due to conflict with recovery`. With `-1`, the copy waits with no limit. In the lab, the value is 5 seconds.

Three ways help:

- Give long reports a copy of their own.
- Set a smaller limit on the copies that your pages read. Then a report there ends sooner with an error.
- Set `hot_standby_feedback = on`. The copy then tells the main database which old versions it needs. In the test, payments came within FBMAX ms. The price: the main database must keep the old rows for longer, and its tables grow.

How do you watch it? This question is a trap:

```sql
SELECT now() -
  pg_last_xact_replay_timestamp();
```

It gives the age of the last transaction on the copy. When nobody pays, it grows: 1.1 s, and ten seconds later 11.2 s, with equal positions. So let a small program write the time into one row of the main database each second, a heartbeat. Its age on the copy was 1.0 s, and 4.0 s with a delay of three seconds. It can be one second too high, because the row is up to one second old.

Next action: run the box, and watch the balance wait for a report."""

P3 = """Here are three simple ideas. Look at the price of each one before you take it.

The first idea: read from the main database. It is always right. Here is what the main database saved in one second, with one processor:

| Who reads, without a pause | Payments in a second |
|---|---|
| nobody | TALONE |
| 16 clients, on the main database | TFULL |
| the same 16, on copy A | TCOPY |

This is a full test, and not a normal day. For one page with few readers, the idea is good. It stops when people can change something on nearly each page.

The second idea: read from the main database for one minute after a change. This is a guess about the copy. With a report of 80 seconds and no limit for the wait, it failed:

| Seconds after the payment | Main | Copy A |
|---|---|---|
| 1 | 50 | 0 |
| 61 | 50 | 0 |
| 90 | 50 | 50 |

On a normal day, the copy is ready after milliseconds. Then the main database works for the rest of the minute for nothing.

The third idea: the payment waits for the copy. You name the copy in `synchronous_standby_names`, and choose with `synchronous_commit` how long a `COMMIT` waits:

| Value | "Saved" means | Middle time |
|---|---|---|
| `on`, with no copy named | on the disk of main | SMAIN ms |
| `on`, with copy A named | also on the disk of copy A | SON ms |
| `remote_apply` | copy A also shows it | SAPPLY ms |

With `remote_apply`, each payment depends on the copy. Beside a report of 20 seconds, one payment took WAITEDX s. With the copy switched off, it waited until somebody stopped it.

Be careful: the payment was already saved on the main database. A stop ends only the wait. Do not send the payment again.

`remote_apply` helps only for the named copies. If a page can read from two copies, write `2 (copy_a, copy_b)`.

`on` with a named copy has another use: a payment is safe when the main database breaks. But it does not promise that a page on the copy shows it.

Next action: run the box, and compare three times. It changes the settings of the full database, so do not try it in a live service: each `COMMIT` there can stop."""

P4 = """Do not ask how many seconds a copy is behind. Ask if it has the change of this person. For this, the page needs one value: the position after the payment.

1. Save the payment, with its `COMMIT`.
2. Ask the main database for `pg_current_wal_insert_lsn()`. This is the token.
3. Send the token with the answer. The app sends it back with each page.
4. Before a look, ask the copy if it is at the token or later.
5. If not, wait a little. After the limit, ask the main database.

```java
int page(long card, String token)
    throws Exception {
  long start = System.nanoTime();
  while (!ready(token)) {
    long ms = (System.nanoTime()
        - start) / 1_000_000;
    if (ms > 200)
      return balance(main, card);
    Thread.sleep(10);
  }
  return balance(copy, card);
}
```

```kotlin
fun page(card: Long,
         token: String): Int {
  val start = System.nanoTime()
  while (!ready(token)) {
    val ms = (System.nanoTime()
        - start) / 1_000_000
    if (ms > 200)
      return balance(main, card)
    Thread.sleep(10)
  }
  return balance(copy, card)
}
```

`ready` sends one question to the copy: `SELECT pg_last_wal_replay_lsn() >= ?::pg_lsn`. Use the same copy for this question and for the balance.

A program did this with real payments, and looked at once after each one:

| Copy A | Old balances with no token | With the token | Answers from main |
|---|---|---|---|
PAGEROWS

So the main database gets a question only from people whose copy is below their token. When a copy is behind for long, these can be many. Watch this number.

The 200 ms are a choice: much longer than a normal copy needs, and short for a person. Without a limit, a page waits as long as the copy is behind.

Why 11 answers from main in a quiet time? The log is cut into blocks of 8 KB, and each block begins with 24 bytes of its own. When a payment ends exactly at the end of a block, the token lies behind these 24 bytes. The copy gets there only with the next change. So also in a quiet time, the limit is needed.

Since version 19, PostgreSQL has a command for the wait. Only read it here, because the lab runs version 18:

```sql
WAIT FOR LSN '0/16742E90' WITH (
  TIMEOUT '200ms', NO_THROW);
```

It answers `success`, `timeout` or `not in recovery`. The last one means: this database is not a copy, or it has just become the main database. `TIMEOUT` is the limit. Without it, the command has no end of its own. `NO_THROW` gives the answer `timeout` as a text, and not as an error.

The test: PostgreSQL 19.0, one main database and one copy. First the copy was three seconds behind. With no wait, 50 of 50 looks showed an old balance. With the command, each look got `timeout` after 200 ms and went to the main database, and 0 of 50 were old. Then the copy had no delay. For 1,000 payments, the wait was 0.23 ms in the middle, and 998 answers were `success`.

Send it as a command of its own, before the query. Inside a transaction at Repeatable Read, it gives an error after the first query. After each answer that is not `success`, ask the main database.

Where does the token live? In the app, as in the film, or in the session on your server. Then a phone and a laptop share it. In MySQL, `WAIT_FOR_EXECUTED_GTID_SET` waits for a set of transactions. In MongoDB, sessions with causal consistency carry such a value for you.

Next action: build the wait on the copy, and try it with and without the delay."""

P5 = """Give a token also to a person who only reads. Then no later look can show an older balance.

Ivo's wife opens the same card four times in her own app. She paid nothing, so she has no token. The load balancer sends her to copy A and copy B in turn. In the test, copy B was three seconds behind:

| Look | Copy | Position | Balance |
|---|---|---|---|
| 1 | A | `APOS` | 50 |
| 2 | B | `BPOS` | 0 |
| 3 | A | `APOS` | 50 |
| 4 | B | `BPOS` | 0 |

The money comes and goes, and nobody changed anything between the looks.

The cure has two rules:

1. Each answer brings the position of the copy that gave it. Ask for the position after you read the rows. Then it is never lower than what the person saw. If the main database gave the answer, take its `pg_current_wal_insert_lsn()`, also after the rows. In a test, somebody paid between the two questions: the position from before was too low for the balance that was read.
2. The app keeps the highest token, from a payment or from a look. No copy below it may answer.

One value keeps two promises:

| Promise | Meaning | The token comes from |
|---|---|---|
| read your writes | you see your own change | your payment |
| monotonic reads | you never see something older than before | your last look |

Monotonic means: it goes only in one direction.

There is a simpler way: always send the same person to the same copy (sticky routing). The position of one copy only grows, so time does not go back. It has two limits. When this copy fails, the person moves to another one, which can be behind. And it does not help after a payment, because this one copy can be behind too.

The demo of this box plays with two copies in memory and no database. Here, `r1` is 20 ms behind and `r2` 900 ms. A payment goes from "authorized" (the bank agreed) to "captured" (the money is taken).

Next action: guess how many of six looks go back in time, and then run the box."""

P6 = """One log keeps the order of its entries. Two logs know nothing about each other. So put changes that belong together into one log.

A rider pays 20 dollars, and one second later a program gives the money back. Cityline keeps payments and refunds in two main databases, and each has its own copy. The copy of the payments is three seconds behind. The help desk saw this:

| Seconds after the payment | Payment | Refund |
|---|---|---|
| 1.5 | not there | 20 dollars |
| 4.8 | 20 dollars | 20 dollars |

An effect stands there without its cause. With both tables in one database, the same look gave only these three answers, in this order:

```text
0 payment, 0 refund
1 payment, 0 refund
1 payment, 1 refund
```

A copy always has the first part of the log with no hole in it. This is a consistent prefix.

The edges of this rule:

- It is a promise about one log, and not about one company. Large companies split their rows over many databases, and each has its own log. So let the number of the card choose the database. Then all entries of one card are in one log.
- It is a promise about one copy. If a page reads the payments from copy A and the refunds from copy B, it can still see only the refund. A token alone does not help: both copies can be at the token, and B further than A. So read both from the same copy.
- Two queries see two moments. If a page first asks for the payments and then for the refunds, a new payment with its refund can arrive between them. In the test, this gave 0 payments and 1 refund on one copy. So ask in one query, or put both into one transaction with `REPEATABLE READ`. Then both queries see the same moment.
- A token counts for one log. A page that reads from two main databases needs two tokens.

Kafka has the same rule: it keeps the order inside one partition. So events of one payment get the same key.

In the box, a payment has two events, "authorized" and "captured". First, each kind of event has its own log, and then each payment stays in one log. The demo looks 201 times. One look can show many payments with this fault, so the sum can be larger than 201.

Next action: guess the count for two equal copies, and run the box."""

P7 = """A repaired page does not give the money back. Search for the people who paid two times, ask them, and repair their cards.

Why does the idempotency key not help? It is a name for one wish to pay. If a phone sends one payment two times, both have the same key, and the database saves one. But Ivo tapped two times on purpose. So his second payment has a new key, and it is correct for the program.

The search uses what we know about the harm: the same card and the same amount in two minutes. The copy was behind at this time.

| Card | Amount | Payments | Apart |
|---|---|---|---|
| 7 | 50 | 9001, 9002 | 40 s |
| 88 | 20 | 9003, 9004 | 50 s |

This is a list of questions, and not a list of faults. Somebody can want two payments. So ask each person first. Then write the refund as a new row, and leave the old payments as they are. The primary key on `payment` lets each payment go back only once.

The three surprises and their cures:

| What a person sees | Name of the promise | Cure |
|---|---|---|
| My own change is missing | read your writes | a token from the payment |
| The balance goes back | monotonic reads | a token from each look |
| A refund with no payment | consistent prefix | one log for both |

You do not need the token on each page:

- A list of stations or a report of last month may be some seconds old.
- The payment already knows the new balance: `UPDATE ... RETURNING balance`. Show this value at once, and do not read it again. It helps for this one page. The next page reads again, and there you need the token.

Never decide about money with a value from a copy. The ticket gate must ask the main database if the balance is high enough, in the transaction that takes the money.

Next action: run the last box. Then write down each page of your app that opens right after "save", and look which database it reads."""

ANALOGY = ("You have seen episode six of a series at home. At the home of a friend, the television has only five episodes yet, and a dead man opens the door again. The studio that sends the episodes is the main database, and the two televisions are the copies. "
           "One sentence helps: \"I have seen episode six\" (the token). Then you wait for number six, or you go to a television that has it.\n\n"
           "The picture stops here. An old episode costs nothing, but an old balance cost Ivo 50 dollars. And a television shows the number of the episode. An answer from a copy has no position in it, unless your program asks for one.")


def sections(figs, tries, refs, v):
    def f(t):
        for k in sorted(v, key=len, reverse=True): t = t.replace(k, v[k])
        return t
    return [
        {"h": "Paid, and the page says zero", "q": "Why does a page not show a payment that is saved?", "next": "Can you see this with your own eyes?",
         "steps": [1, 7], "body": P0, "figure": figs["gap"], "refs": refs["repl"], "try": tries["start"], "box": "analogy"},
        {"h": "Three seconds behind, on purpose", "q": "Can you see this with your own eyes?", "next": "Why is a real copy behind?",
         "steps": [8, 10], "still": "9.96", "body": f(P1), "figure": figs["sides"], "refs": refs["pos"], "try": tries["look"]},
        {"h": "Why a copy falls behind", "q": "Why is a real copy behind, and for how long?", "next": "How can the page be right?",
         "steps": [11, 13], "still": "13.96", "body": f(P2), "figure": figs["behind"], "refs": refs["lag"], "try": tries["report"]},
        {"h": "Three simple ideas, and their price", "q": "How can the page be right?", "next": "Can we ask a better question?",
         "steps": [14, 16], "still": "16.96", "body": f(P3), "figure": figs["price"], "refs": refs["sync"], "try": tries["waits"], "box": "mistake"},
        {"h": "The position goes with you", "q": "Does this copy have the change of this person?", "next": "What about a person who only reads?",
         "steps": [17, 18], "still": "18.96", "body": f(P4), "figure": figs["token"], "refs": refs["wait"], "try": tries["token"]},
        {"h": "Never go back", "q": "What about a person who only reads?", "next": "Can a copy mix up cause and effect?",
         "steps": [19, 20], "still": "20.96", "body": f(P5), "figure": figs["again"], "refs": refs["mono"], "try": tries["back"]},
        {"h": "A refund with no payment", "q": "Can a copy mix up cause and effect?", "next": "Who repairs the harm?",
         "steps": [21, 22], "still": "21.96", "body": P6, "figure": figs["logs"], "refs": refs["kafka"], "try": tries["logs"]},
        {"h": "Repair the harm", "q": "Who repairs the harm, and when is an old value fine?", "next": "Build the rules in the lab",
         "steps": [23, 27], "still": "24.96", "body": P7, "no_figure": "Three surprises with three cures are a table.", "refs": refs["key"], "try": tries["repair"], "box": "world"},
    ]
