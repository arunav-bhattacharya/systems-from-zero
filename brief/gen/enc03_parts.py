"""The seven parts of lesson enc-03: one part for each chapter of the film (videos/films/enc-03), with Olivia, the row of Edith and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """An old program that writes a full document back deletes each field that it does not know. No error comes.

Fernpay keeps one row for each customer. The column `settings` is a document (`jsonb`): a text with named fields, which the database can read and change. Two programs write it:

| Program | Team | Fields that it knows |
|---|---|---|
| Profile page, new since Monday | Olivia | `lang`, `text`, `phone` |
| Settings page | another team | `lang`, `text` |

A second table keeps each change. For Edith, customer 42, it shows who was last:

| When | Program | `text` | `phone` |
|---|---|---|---|
| Mon 10:02 | profile page | normal | 01632 960142 |
| Tue 16:40 | settings page | large | gone |
| Tue 18:15 | profile page | large | 01632 960142 |
| Thu 09:30 | settings page | normal | gone |

The settings page has a class with two fields. It reads the document into this class, changes the letters, and writes the class back:

```java
record Settings(
    String lang, String text) {}

Settings s = json.readValue(
    stored, Settings.class);
s = new Settings(s.lang(), "large");
String back =
    json.writeValueAsString(s);
```

```kotlin
data class OldSettings(
    val lang: String, val text: String)

val s: OldSettings =
    mapper.readValue(stored)
val back =
    mapper.writeValueAsString(
        s.copy(text = "large"))
```

Why does no error come? The library for JSON here is Jackson. Version 2 stops at an unknown field, and many programs switch this check off. In version 3, it is off from the start. The demo switches it off too.

This is good for reading: an old program can read new data. It is dangerous when the program writes the document back.

In the box, `q` is a short name for a long command: it runs `psql`, the console of PostgreSQL, in the container. `-T` lets it read its commands from the box.

Next action: make the table, and lose the number of Edith one time."""

P1 = """A release is not one moment. For minutes or for days, old and new programs write the same data.

There are three usual reasons:

| Reason | How long here |
|---|---|
| Each team has its own day for a release | 10 days |
| One program runs in six copies, and they change one after the other (a rolling update) | 6 x 3 minutes = 18 minutes |
| The new program has a fault, and the team takes the old one again (a rollback) | until the next release |

You know two words from the lesson on schemas that evolve. Backward compatible: a new program reads old data. Forward compatible: an old program reads new data. Here comes a third need: when an old program writes, the new data must stay.

How many numbers go? Say three of six copies are old, and each change goes to a random copy. A number stays only if a new copy gets each change:

| Changes | The number stays | Gone |
|---|---|---|
| 1 | 1/2 | 1/2 = 50% |
| 2 | 1/2 x 1/2 = 1/4 | 3/4 = 75% |
| 5 | 1/2 x 1/2 x 1/2 x 1/2 x 1/2 = 1/32 | 31/32 = 97% |

With only one old copy of six, it is 1/6 = 17% after one change, and about 60% after five. So the end of an update is not safe either.

A test with one new program does not show this fault. Run an old copy and a new copy on the same database, and let both save.

A load balancer can also send one person to the same copy for an hour. Then some people lose nothing, and others lose the field each time.

Next action: guess the last column for three of six, and run the demo."""

P2 = """Change only the field that belongs to you, and let the database do it. If you need the full document, keep what you do not know.

The first cure is one command:

```sql
UPDATE customers
SET settings = jsonb_set(
      settings, '{text}', '"large"')
WHERE id = 42;
```

| Part | Meaning |
|---|---|
| `settings` | The document that changes |
| `'{text}'` | The way to the field. `'{address,city}'` goes one level down |
| `'"large"'` | The new value, as JSON. So a text needs its own quotes inside |

One trap: if the new value is the SQL value `NULL`, the result of `jsonb_set` is `NULL`, and not a document. `NOT NULL` on the column stops such an `UPDATE` with an error. In a program, use `to_jsonb(?::text)` for the value, and check that it is there.

The second cure is a tree. It holds all fields with their names, also the unknown ones:

```java
ObjectNode s =
    (ObjectNode) json.readTree(stored);
s.put("text", "large");
String back =
    json.writeValueAsString(s);
```

```kotlin
val s =
    mapper.readTree(stored) as ObjectNode
s.put("text", "large")
val back =
    mapper.writeValueAsString(s)
```

Which one do you need? Look at two changes at the same moment: A sets the letters to large, and B sets the language to French. Both read before one of them writes:

| How they write | What is in the row after both |
|---|---|
| the small class | `fr`, `normal`, no phone |
| the tree | `fr`, `normal`, phone |
| one field each | `fr`, `large`, phone |

The tree saves the phone, but the change of A is lost. This is a lost update. The lesson "Lost updates: row locks, SKIP LOCKED and job queues" has the cures. So take the command for one field when the data is in a database. Take the tree for files and messages.

The cure must be in the old program before the new field comes. So first release the settings page, wait for its last old copy, and then show the new field.

What is lost is still in the table of changes. Put a number back only where the field is missing:

```sql
UPDATE customers c
SET settings = jsonb_set(
      c.settings, '{phone}', l.phone)
FROM (
  SELECT DISTINCT ON (customer_id)
    customer_id, after->'phone' AS phone
  FROM customer_log
  WHERE program = 'profile page'
  ORDER BY customer_id, at DESC) l
WHERE c.id = l.customer_id
  AND l.phone IS NOT NULL
  AND NOT c.settings ? 'phone';
```

`DISTINCT ON` with this order takes the last save of the profile page for each customer. If a person took the number out there, `l.phone` is `NULL`, and it stays out.

Next action: run the three ways, and then the two at the same moment."""

P3 = """Put the new place beside the old one, let both work, and take the old one away last. This is expand and contract, also called parallel change.

Olivia wants the phone in a column of its own. A program that writes the document can then not delete it. Why not in one night? Her test showed this, with the numbers moved and one old copy still at work:

| Who looks at Edith | Where it looks | What it finds |
|---|---|---|
| new copy | column `phone` | 01632 960142 |
| old copy | `settings` | nothing |

To give a column a new name is the same trap, only louder. Each old copy gets `ERROR: column "phone" does not exist` (code 42703).

So she takes five steps. Each one fits the program before it and the program after it:

1. Add the column.
2. Write both places, and read the old one.
3. Fill the old rows, and count the differences.
4. Read the new place, behind a switch.
5. Write only the new place. Then take the old one away.

Step 1 is `ALTER TABLE customers ADD COLUMN phone text`. Old copies do not name this column, so they still work. The way back is `DROP COLUMN`.

Not each `ALTER TABLE` is this small. The test table has 500,000 rows:

| Change | What PostgreSQL 18 does | Time |
|---|---|---|
| `ADD COLUMN`, empty or with a fixed value | An entry in the catalog, its own list of tables and columns | about 1 ms |
| `DROP COLUMN` | An entry too. The old values stay in the rows until each row changes | about 1 ms |
| `ADD COLUMN ... DEFAULT clock_timestamp()` | Writes the full table again, because each row gets another value | 300 to 360 ms |
| `ALTER COLUMN id TYPE numeric` | Writes the full table again | 330 to 440 ms |
| `SET NOT NULL` | Reads all rows, and writes none | grows with the table |

A change that writes or reads the full table keeps its lock for all this time. With a large table, people wait for minutes.

Next action: run the box, and compare the three file numbers. A new number means that the table was written again."""

P4 = """Set `lock_timeout` before each `ALTER TABLE` on a busy table. An `ALTER` of 1 ms can stop each reader, because readers stand behind it in the line.

A lock says who may work with a table at this moment. Each query takes one:

| Who | Its lock | Fits with |
|---|---|---|
| `SELECT` | `ACCESS SHARE` | all except an `ALTER` like this one |
| `UPDATE`, `INSERT` | `ROW EXCLUSIVE` | readers and other writers |
| most `ALTER TABLE` | `ACCESS EXCLUSIVE` | nobody |

A transaction is a package of commands. It keeps its locks until its end. Here is the line, with a report that is open for eight seconds:

| Second | Who comes | What happens |
|---|---|---|
| 0 | the report | reads the table, and stays open |
| 1 | `ALTER` | waits for the report: 7.0 s |
| 2 | a reader | waits behind `ALTER`: 6.0 s |
| 8 | - | the report ends, `ALTER` runs, and then the reader |

The reader fits with the report. But PostgreSQL gives locks in order, so that the `ALTER` gets its turn one day.

With `SET lock_timeout = '2s'`, the `ALTER` gave up after 2.0 s with `canceling statement due to lock timeout`. The same reader waited for only 1.0 s. A reader that comes just after the `ALTER` waits for up to two seconds. So take a limit that your people can live with, and try again after a pause.

Three habits for a live table:

- Look for open transactions first. `pg_stat_activity` shows them, and `pg_blocking_pids(pid)` says who stands in front of whom.
- Keep the `ALTER` alone in its transaction. In a test, one transaction had the `ALTER`, the filling and a pause of 1 s. A reader waited for 1.7 s, until its end.
- `SET lock_timeout` counts for your connection. In a file for a migration, use `SET LOCAL lock_timeout`, which ends with the transaction. A migration is a saved SQL change that a tool runs one time.

A rule that looks at all rows has two steps in PostgreSQL 18. `ADD CONSTRAINT ... NOT NULL amount NOT VALID` needs less than 1 ms. Then `VALIDATE CONSTRAINT` reads the table with a weaker lock, and people can read and write.

Next action: run the box, and read the two times. Do not try it in a live service: it stops all readers of the table."""

P5 = """Write both places with one command, fill the old rows in parts, and count the rows where the two places are different.

Step 2 is a release. The new program writes both, and still reads the document:

```sql
UPDATE customers
SET phone = '01632 960777',
  settings = jsonb_set(settings,
    '{phone}', '"01632 960777"')
WHERE id = 43;
```

It is one command, so both are written, or none. With two commands, put both into one transaction.

Step 3 fills the column, when the last old copy is gone. One `UPDATE` for all rows locks each changed row until its end:

| Customers | One command | The slowest save beside it |
|---|---|---|
| 500,000 | 0.5 to 0.6 s | 0.3 to 0.5 s |
| 10,000,000 | 21 s | 19 s, for Edith |
| 500,000 in 100 parts | 12.4 s | 0.01 to 0.03 s |

So fill in parts of 5,000 rows, each with its own `COMMIT` and a pause of 0.1 s:

```text
500,000 / 5,000 = 100 parts
100 x 0.1 s     = 10 s of pauses
work            = 2.4 s
```

The loop of the box goes by the primary key, from 1 to 5,000, and then from 5,001 to 10,000. So no part searches the full table. If it stops in the middle, start it again: it changes only rows that are different. In a live service, watch the disk and the replicas, and take a longer pause if they fall behind.

Then count:

| Question | After a good filling | After a filling that came too early |
|---|---|---|
| `phone IS NULL`, and the document has one | 0 | 0 |
| `phone IS DISTINCT FROM settings->>'phone'` | 0 | 1 |

`settings->>'phone'` reads the field as a text. `IS DISTINCT FROM` means "is different", and it also works with `NULL`. With `<>`, a row with an empty place is not counted.

Why too early? One old copy still runs, and saves a new number for customer 44. It writes only the document. The column keeps the old number, and it is not empty. So wait for the last old copy, fill, and count.

Next action: run the box, and guess each count."""

P6 = """Read the new place behind a switch, so that you can go back in seconds. Take the old place away when no program reads or writes it.

Step 4 is the first step that a customer can see. A release back takes 18 minutes here. A feature flag is quicker: a value outside the program says which way the program takes. Here, it is one row in the table `switches`, and each copy asks for it every five seconds. In three tests, all six copies were back after 4.0 to 4.5 s.

"Off" is safe only as long as the program writes both places.

A switch has a price: two ways through your program, and both need tests. So write a date on it, and take it out with its old code. Knight Capital shows why, in the order of the SEC, the office that controls the stock market:

1. An old switch started a program with the name Power Peg. Nobody used it since 2003, but its code was still there.
2. In 2012, a new program used the same switch. One of eight servers did not get it.
3. On this server, Power Peg started. In 45 minutes, 212 orders became 4 million trades. The loss was more than 460 million dollars.

A column can have the same trap. In a test, `amount` changed from euros to cents. An old program then saved 40.00 euros, and now this means 40 cents. So give a new meaning a new name.

Step 5 has two halves. First, a release stops the write into the document. From here, the document keeps old numbers, so "off" shows old numbers. So take the switch out in the same release. Later, take the field away, in parts. For a plain column, it is `DROP COLUMN`, one release after the last program that names it.

| Step | If you leave it out, or go too early | The way back |
|---|---|---|
| 1 Add | The new program stops with an error | Delete the empty column |
| 2 Write both | New numbers are only in one place | Run the old program again. Fill again later |
| 3 Fill, count | Old customers have no number | Stop. Nobody reads the column |
| 4 Read new | You see a fault only when the old place is gone | Switch off: 5 s |
| 5 Take away | Old copies find nothing | No quick one: the same steps in the other direction |

You do not need the five steps when a short stop is fine, as for a tool with five users. For a new field, a switch is often enough: show it when the last old program is gone.

Next action: run the last box. Then search your own code for a place that loads a full document and saves all of it."""

ANALOGY = ("A city has one old bridge (the phone in the document) and needs a new one (the column `phone`). It does not take the old one away first, because then no car comes over the river. It builds the new bridge beside it, and both are open. Drivers with an old map (old copies) take the old bridge, and drivers with a new map take the new one. "
           "If the new one has a fault, a sign (the switch) sends all cars back. When nobody uses the old bridge any more, the city takes it away.\n\n"
           "The picture stops here. A car uses one bridge. But a new number must go into both places, or one of them is old. And a bridge keeps no cars: the old rows must be filled.")


def sections(figs, tries, refs):
    return [
        {"h": "Who deleted the number?", "q": "How can a program delete a field that it does not know?", "next": "Why does an old program still run?",
         "steps": [1, 5], "body": P0, "figure": figs["lost"], "refs": refs["json"], "try": tries["start"]},
        {"h": "Two programs, one record", "q": "Why does an old program run beside a new one?", "next": "How can both write without a loss?",
         "steps": [6, 7], "still": "7.96", "body": P1, "figure": figs["gone"], "try": tries["copies"], "box": "mistake"},
        {"h": "Touch only your field", "q": "How can both write without a loss?", "next": "How do you move data while people use it?",
         "steps": [8, 10], "still": "8.96", "body": P2, "figure": figs["field"], "refs": refs["set"], "try": tries["field"]},
        {"h": "The bridge beside the bridge", "q": "How do you move data while people use it?", "next": "Can an ALTER of 1 ms do harm?",
         "steps": [11, 15], "still": "14.96", "body": P3, "figure": figs["five"], "refs": refs["alter"], "try": tries["add"], "box": "analogy"},
        {"h": "One millisecond, seven seconds", "q": "Can an ALTER of 1 ms do harm?", "next": "How do the old rows get the new value?",
         "steps": [16, 17], "still": "16.96", "body": P4, "figure": figs["line"], "refs": refs["lock"], "try": tries["line"]},
        {"h": "Write both, fill, and count", "q": "How do the old rows get the new value?", "next": "How do you go back when something is wrong?",
         "steps": [18, 20], "still": "19.96", "body": P5, "figure": figs["fill"], "refs": refs["update"], "try": tries["fill"]},
        {"h": "A switch, and the last step", "q": "How do you go back when something is wrong?", "next": "Move a live table in the lab",
         "steps": [21, 28], "still": "25.96", "body": P6, "figure": figs["knight"], "refs": refs["flag"], "try": tries["switch"], "box": "world"},
    ]
