"""The eight parts of lesson repl-04: one part for each chapter of the film (videos/films/repl-04), with Mia, the bank accounts of 40,000 shops and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """A copy of a database makes each change that the main database makes. So it cannot bring back what a person deleted by mistake.

`DELETE` takes rows out of a table, and `WHERE` says which ones. Mia wrote this, and she ran only the first line:

```sql
DELETE FROM bank_accounts
WHERE shop_id = 7;
```

Many SQL editors run only the marked text, so this can happen to each of us. Without `WHERE`, the command takes all rows. The answer was `DELETE 40000`, and no error.

The two databases have these names:

| Here | In PostgreSQL | What it does |
|---|---|---|
| main database | primary | takes all changes |
| copy | standby, or replica | makes the same changes, and answers questions |

Two things can go wrong, and each one needs its own help:

| What happens | What helps | Why |
|---|---|---|
| A computer breaks | the copy | it has the rows of now |
| A person or a program makes a mistake | the backup | it has the rows of before |

The words of this page:

- The backup is all files of the database, as they were at one moment.
- The log is the list on the disk into which a database writes each change first, the write-ahead log (WAL).
- The stored log is the log on another computer, beside the backup.

In the boxes, `main` and `copy` open `psql`, the console of PostgreSQL. `-T` lets it read from the box, `-U sfz` is the name of the login, and `-q` hides short messages. The line with `/dev/null` keeps a command from eating the next lines that you paste.

Next action: run the box, and look at the copy after the `DELETE`."""

P1 = """A copy needs two things: all files of the main database, and then its log for ever.

Only read this command. It runs on a new computer, in a folder that is empty, and the box of this part does not need it:

```bash
pg_basebackup -h main -U sfz \\
  -D $PGDATA -R -c fast
```

| Option | Meaning |
|---|---|
| `-h main` | the computer of the main database |
| `-U sfz` | the login, which needs the right `REPLICATION` |
| `-D $PGDATA` | the folder for the files; it must be empty |
| `-R` | write the two marks of a copy |
| `-c fast` | begin at once, and do not wait for a quiet moment |

The main database goes on with its work. Changes that come in during this time are in the log, and the command takes this part of the log too.

The two marks of `-R` are:

1. An empty file, `standby.signal`. It says: you are a copy. Do not take changes, follow the log.
2. A line with `primary_conninfo`, the address of the main database. It stands in `postgresql.auto.conf`. The password can stand there too, so this file is a secret.

Then you start PostgreSQL on the new computer. In the test, its first new change was there after some milliseconds:

| What | Time in the test |
|---|---|
| All files, 1.5 GB | 3.2 s |
| One new row is visible on the copy | 1.6 to 2.6 ms, and 25 ms for the first one |
| `DELETE` of 40,000 rows, until the copy is empty | 14.7 to 18.0 ms, five tests |

Both databases were on one Mac. Between two cities, the way through the network comes on top.

`pg_stat_replication` on the main database shows its copies. Look at `state`: it must be `streaming`. If the line is missing, no copy follows.

Next action: find the two marks, and try a `DELETE` on the copy."""

P2 = """Saved is the answer of a `COMMIT`. What it waits for is your choice, and the choice says which accident can take payments away.

The setting is `synchronous_commit`. The values from `remote_write` on also need the name of the copy in `synchronous_standby_names`. With no name there, they wait only for the disk of the main database.

| Value | Saved means: the entry is | What can take it away |
|---|---|---|
| `off` | in the memory of the main database | a crash of this database |
| `local` | on its disk | the loss of this computer |
| `remote_write` | also in the memory of the copy | the loss of the main computer, and the copy loses power before it writes to its disk |
| `on` | also on the disk of the copy | the loss of both disks |
| `remote_apply` | also visible on the copy | the same as `on` |

The line `remote_write` is from the documentation. The others were tested: four programs paid without a pause, and the main database was killed.

| Saved means | We look at | Lost payments in each test |
|---|---|---|
| memory of main | main, after a new start | 767, 1,863, 3,694 |
| disk of main | main, after a new start | 0, 0, 0 |
| disk of main | the copy | 1, 3, 1, 2, 0, 1, 2, 0, 4, 4 |
| disk of the copy | the copy | 0, 0, 0 |

Each test had about 17,000 to 47,000 payments that got the word saved. We stopped the program, and not the power. A loss of power was not tested.

The price is time. One payment needed 0.16 ms with the disk of main, and 0.24 ms with the disk of the copy, both on one Mac. If the way to the copy and back takes 20 ms, one connection makes at most 1,000 : 20 = 50 payments in a second. Other connections can pay at the same time.

If the only named copy is off, each `COMMIT` waits for ever. The payment is saved on the main database already, so do not send it again. With two copies, write `ANY 1 (copy_a, copy_b)`: the quicker one is enough. If main dies, take the copy with the most log, because only this one surely has all payments.

You can also choose for one transaction: `SET LOCAL synchronous_commit = off` is fine for a click in a statistic, and wrong for a payment.

Next action: compare three times, and then lose some payments on purpose. Never set `off` for a full database with payments in it."""

P3 = """When the main computer dies, one command makes the copy the new main database. But before it, make sure that the old one can take no change any more.

1. Be sure that the main database is gone, and not only slow.
2. Lock the old one out: switch its computer off, or close its network. This is called fencing.
3. On the copy, run `SELECT pg_promote();`.
4. Give the programs the new address.
5. Build a new copy, because now you have none.

In the test, `pg_promote()` needed 104 ms, and the next payment 2 ms. The long part is step 1, and a person needs minutes for it.

Mia did step 2 too late, and for some minutes, Fernpay had two main databases:

| Payment | Old main database | New main database |
|---|---|---|
| 9001 | shop 12, 30 dollars | shop 12, 30 dollars |
| 9002 | shop 300, 75 dollars | missing |
| 9034 | shop 88, 60 dollars | shop 41, 20 dollars |

9002 was saved, but the copy did not have it yet. 9034 is two different payments. Why not 9003? PostgreSQL takes such numbers in groups of 32, and a new main database skips the rest of a group.

The repair has an order too. First compare all tables that take changes, and not only the payments. Look for new, changed and deleted rows.

Mia found two payments that only the old one has, and entered them into the new one. Only then, make the old one a copy. Only read this command. It runs on the old computer, while its database is stopped:

```bash
pg_rewind -D $PGDATA -R -P --source-server=\\
"host=copy user=sfz dbname=sfz"
```

`-D` is the folder of the old database, and `-R` writes the two marks of a copy. `-P` shows how far it is, and `--source-server` is the new main database.

`pg_rewind` needs checksums in the data, or `wal_log_hints = on`. A new PostgreSQL 18 has checksums. An upgraded one perhaps has none: ask with `SHOW data_checksums;`.

Be careful: the tool throws away all changes that only the old database has. If you are not sure, leave the old one alone, and build a new copy on an empty computer.

The program Patroni does steps 1 to 3 alone. The main database holds a key, 30 seconds long in the normal setting, and renews it. If the key ends, a copy takes it, and a database without the key takes no changes.

Next action: run the box, and compare the last payments of both databases."""

P4 = """A backup is a photo of one moment. The stored log has each change after it, and also the exact second of a mistake.

Fernpay makes the backup each night at two with the same `pg_basebackup`, but without `-R` and into a folder on another computer, the store. In the morning at 10:15, shop 12 changed its bank account. So this is what Mia can get back:

| From | Account of shop 12 |
|---|---|
| only the backup of 02:00 | `DE9502800012`, the old one |
| the backup and the stored log | `DE9900000012`, the right one |

Three settings of the main database send the log to the store:

```ini
archive_mode = on
archive_command =
  'test ! -f /store/log/%f
   && cp %p /store/log/%f'
archive_timeout = 60
```

In the file, `archive_command` is one line. `%p` is the piece of the log with its folder, and `%f` only its name. `test ! -f` refuses to write over a piece that is there.

A piece has 16 MB. `archive_timeout` closes a piece with changes after 60 seconds. So if all other computers burn, about one minute is lost.

In a live service, three things are different:

- `/store` is on another computer, and a tool such as pgBackRest sends the pieces. `cp` is for a test.
- A change of `archive_mode` needs a new start of the database.
- If the command fails, main keeps all pieces, until its disk is full and it stops. In a test with a closed store, `failed_count` in `pg_stat_archiver` went from 0 to 12, and 6 pieces waited. So a growing `failed_count` must call a person.

How long do you keep all this? Longer than your team needs to see a mistake, for example two weeks. Keep the stored log from the oldest backup on, with no hole: a backup without its log brings back only its own moment.

Now the second. People remember "about half past two". The stored log is exact, and `pg_waldump` prints it:

1. Print all pieces since the time before the mistake.
2. Count the entries with `DELETE` for each transaction. One had 40,000.
3. Look for the `COMMIT` of this transaction.

```text
tx: 811, ... desc: COMMIT
  2026-12-14 14:31:08.124922 UTC
```

So the last good second is 14:31:07. This works also for an `UPDATE` with no `WHERE`: count `UPDATE` and `HOT_UPDATE` there.

`pg_waldump` is made for people who know the files of PostgreSQL well. If the count is not clear, take a time that is surely too early, and look at the rows.

Next action: make a backup and a mistake, and find its second."""

P5 = """Build a second database beside the real one, stop it before the mistake, and take only the lost rows from it.

On an empty computer:

1. Put the files of the backup into the folder `$PGDATA`.
2. Make the empty file `recovery.signal`. It says: restore.
3. Write two lines into `postgresql.auto.conf`:

```ini
restore_command = 'cp /store/log/%f %p'
recovery_target_time =
  '2026-12-14 14:31:07+00'
```

`restore_command` gets one piece of the stored log. The time needs its distance from UTC, here `+00`. The target line is one line in the file.

4. Start PostgreSQL, and read its messages:

```text
recovery stopping before commit
  of transaction 811
pausing at the end of recovery
```

The pause is the normal action at the target (`recovery_target_action`). You can read, and nothing changes. This is the moment to count:

| Chosen time | Accounts | What to do |
|---|---|---|
| 14:00:00 | 40,000, but the last changes are missing | choose a later time, and start again: it goes on |
| 14:31:07 | 40,000, and shop 12 is right | take the rows |
| 14:31:09 | 0 | begin again with the files of the backup |

The stored log must have a `COMMIT` after the chosen time. If not, the restore ends with an error, because it cannot know that nothing is missing.

`SELECT pg_wal_replay_resume();` ends the pause, and makes it a database of its own. Do this only when you need no later time. Be careful: the backup brings the settings of main with it. In a test, the new database wrote its own log into the same store. So write `archive_mode = off` into its settings before you start it.

Why not make this one the new main database? After the mistake, 500 payments came in, and it does not have them. So only the lost rows go back, through an extra table on the main database:

```sql
INSERT INTO bank_accounts
SELECT * FROM back
ON CONFLICT (shop_id) DO NOTHING;
```

`ON CONFLICT ... DO NOTHING` leaves each shop alone that has an account already. Two shops typed theirs again after the mistake, so the answer was `INSERT 0 39998`.

Sometimes, the lost rows have foreign keys: then first bring back the rows that they point to. And look if a program did something with the empty table in the meantime.

Next action: restore one second too late, then in time, and bring the rows back."""

P6 = """Measure your restore before you need it. Then you know how long it takes, and that the stored log has no hole.

This was the test on the Mac, with 20,000,000 payments in the backup and 1,500,000 after it:

| Step | Size | Time |
|---|---|---|
| Files of the backup | 1.5 GB | 1.2 s |
| The stored log | 356 MB | 1.9 s |
| 40,000 rows back | | 0.3 s |

Your numbers are others, so do not calculate with these. A network with 100 MB in a second needs 90,000 : 100 = 900 s for 90 GB, and this is 15 minutes. In the film, the repair took 70 minutes: 20 for the computer, and 50 for the people.

Two questions need an answer from the company, and not from the database:

- How long can we wait? In other texts: recovery time objective (RTO).
- How much may we lose? This is the recovery point objective (RPO).

What can be wrong with a backup?

| Fault | Who sees it |
|---|---|
| A file of the backup is broken | `pg_verifybackup` |
| The main database cannot store a piece | `pg_stat_archiver`: `failed_count` grows, `last_archived_time` is old |
| A piece is missing in the store | a look at the list of the pieces, or a restore: `recovery ended before configured recovery target was reached` |
| Nobody knows the commands | only a restore |

So let a program restore the last backup each week on an empty computer. It counts the rows of an important table, looks for the newest payment, writes down the time, and calls a person if something is wrong.

A copy that is late on purpose is a quick help beside all this:

- On this copy, set `recovery_min_apply_delay = '1h'`. In the test, it still had 40,000 accounts nine minutes after the mistake. Then you must stop it: `SELECT pg_wal_replay_pause();`. After one hour, it makes the mistake too.
- It costs one more computer, and somebody must see the mistake in time. For a broken main computer, it is the wrong copy, because it must first make one hour of changes.

Next action: take one piece out of the store, and see which check finds the hole."""

P7 = """Make the mistake small before it happens. Three guards work in three places: in the hand, in the login, and in the script.

1. The hand: write `BEGIN` first. Then look at the number that `DELETE` gives you. If it is wrong, write `ROLLBACK`. If it is right, write `COMMIT`. Do not wait long: each program that wants to change the same rows waits for you.
2. The login: a person reads, and does not write. Mia's daily login got only the right `SELECT`, and the same command gave `permission denied for table bank_accounts`. The script then uses another login, which only the repair gets.
3. The script: for a repair, a colleague reads it first, and it counts its rows. `GET DIAGNOSTICS n = ROW_COUNT` gives the number of the last command. `RAISE EXCEPTION` stops, and the database takes all back.

Programs need the same care. A login of a program that never deletes bank accounts needs no right to do it.

Why was the table of the shops safe? Payments and bank accounts point to it with a foreign key. So `DELETE FROM shops` gave an error at the first shop. But a foreign key with `ON DELETE CASCADE` does the opposite: it deletes the rows that point there too. Look for this word in your tables.

There is also a guard in the database itself: a trigger that counts the deleted rows and stops at more than 100. In the test, it stopped the `DELETE`. But `TRUNCATE`, the command that empties a table, went around it. So it does not replace the right login.

A managed database has most of this page behind buttons. In Amazon RDS, "restore to a point in time" builds a new database beside the old one. The log goes to the store every five minutes. The way back for the lost rows is still your work.

When do you need which part?

- A small tool of your own team can wait for a night. It needs a backup, and no copy.
- A service that must be there each minute needs a copy, a backup and the stored log.

Next action: run the last box, and then ask for the date of your last restore."""

ANALOGY = ("A vase stands before a mirror. The cat pushes it down, and in the same moment it lies broken in the mirror too. The mirror is the copy. On the shelf lies an album with a photo of yesterday, and there the vase is whole: this is the backup. "
           "A camera films the room from the photo until now. This film is the stored log, and you stop it just before the cat comes.\n\n"
           "The picture stops here. From a photo, nobody can take a vase. From a backup, you get the real rows back.")


def sections(figs, tries, refs):
    return [
        {"h": "The copy deleted them too", "q": "Why does a copy not help after a mistake?", "next": "How does a change get to the copy?",
         "steps": [1, 4], "body": P0, "figure": figs["same"], "refs": refs["repl"], "try": tries["start"], "box": "analogy"},
        {"h": "Build a copy", "q": "How does a change get to the copy?", "next": "When may the database say saved?",
         "steps": [5, 6], "still": "6.96", "body": P1, "figure": figs["build"], "refs": refs["base"], "try": tries["build"]},
        {"h": "What does saved wait for?", "q": "When may the database say saved?", "next": "What if the main computer dies?",
         "steps": [7, 9], "still": "8.96", "body": P2, "figure": figs["places"], "refs": refs["sync"], "try": tries["saved"]},
        {"h": "The copy takes over", "q": "What if the main computer dies?", "next": "And who brings deleted rows back?",
         "steps": [10, 13], "still": "11.96", "body": P3, "figure": figs["two"], "refs": refs["fail"], "try": tries["take"]},
        {"h": "The backup and the stored log", "q": "Where are the rows from before the mistake?", "next": "How do we stop before the mistake?",
         "steps": [14, 16], "still": "16.96", "body": P4, "figure": figs["store"], "refs": refs["arch"], "try": tries["backup"]},
        {"h": "One second before", "q": "How do we stop before the mistake, and what goes back?", "next": "How long does this take?",
         "steps": [17, 19], "still": "17.96", "body": P5, "figure": figs["stop"], "refs": refs["pitr"], "try": tries["restore"]},
        {"h": "Try your backup", "q": "How long does it take, and does it work at all?", "next": "How do we make the mistake less likely?",
         "steps": [20, 22], "still": "22.96", "body": P6, "figure": figs["time"], "refs": refs["test"], "try": tries["hole"], "box": "mistake"},
        {"h": "Before the next DELETE", "q": "How do we make the mistake less likely?", "next": "Build the log and the restore in the lab",
         "steps": [23, 28], "still": "25.96", "body": P7, "no_figure": "Three guards in three places are a list.", "refs": refs["guard"], "try": tries["begin"], "box": "world"},
    ]
