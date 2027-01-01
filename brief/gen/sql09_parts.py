"""The six parts of lesson sql-09: one part for each chapter of the film (videos/films/sql-09), with Max, the coffee of Daniel and the same
numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """Two rows with the same message number mean that a check was passed two times. Look first for a unique rule in the table, and then at the code.

The code of Fernpay does this for each message:

1. `SELECT count(*) ... WHERE uid = 77`
2. Only if the answer is 0: `INSERT ...`

This is right for one worker. It is also right in a test that sends the two messages one after the other. So the test is green, and the fault is still there.

The table `messages_loose` of this lesson has no rule for `uid`. So it takes both rows:

| row_id | uid | amount, in cents |
|---|---|---|
| 1 | 77 | 450 |
| 2 | 77 | 450 |

The sum is 900. Daniel drank one coffee for 450.

A sender repeats a message when it gets no answer. This is right, because a message can get lost. So each receiver must be ready for a copy.

Next action: make the database, and play one worker."""

P1 = """A `jsonb` column stores a document with its names and values. Use `->` to open a part, and `->>` to take a value out as text.

| Expression | Answer | Type |
|---|---|---|
| `body -> 'risk'` | `{"score": 91}` | jsonb |
| `body -> 'risk' ->> 'score'` | `91` | text |
| `(body -> 'risk' ->> 'score')::int` | `91` | number |

Text compares letter by letter. So `'91' > '100'` is true as text, and false as a number. Write `::int` before you compare.

A document with no such field gives NULL, and no error. So a wrong name of a field is easy to miss.

To find documents, ask with `@>`. It means: the left document has this part in it. `body @> '{"repeat": true}'` finds all messages with the mark of a repeat.

Without an index, PostgreSQL opens each document. A GIN index works as the index of a book: for each field and value, it has the list of rows.

| 1,000,000 documents, 500 with the mark | Blocks of 8 KB | Time |
|---|---|---|
| No index | 13,794 | 58 ms |
| GIN index | 507 | 1.8 ms |

The index has a price: 68 MB beside a table of 108 MB, and work for each new row. It also helps only with its own operators, such as `@>`. The condition `body ->> 'repeat' = 'true'` reads all documents, also when the index is there.

Next action: run the box, and compare the two plans."""

P2 = """A program that looks first and then writes has a gap. Between the two steps, another worker can write.

In our run, both workers took the message 77:

| Time | Worker A | Worker B |
|---|---|---|
| 0.0 s | looks: 0 rows | |
| 0.1 s | | looks: 0 rows |
| 0.3 s | writes | |
| 0.4 s | | writes |

Both decisions were right when they were made. But the answer of a look is a picture of the past. This fault is called a race condition.

The pause in our workers is long, so that you can see the gap. In a real program, it has some milliseconds. Then the fault comes one time in many thousands, and no test finds it.

A transaction is a group of statements between `BEGIN` and `COMMIT`. Other workers see its rows only after `COMMIT`, and `ROLLBACK` takes them back.

Some cures do not work:

- Quicker code: the gap is smaller, and it never goes away.
- A lock in the program: it stops two threads in one program. Two workers on two computers do not see it.
- A transaction around both steps: at the default level, the second worker does not see the row of the first one before its `COMMIT`. So both still see 0.

The decision must be where all workers meet: in the table.

Next action: run two workers, and count the rows."""

P3 = """Make the number of the message unique in the table, and write with `INSERT ... ON CONFLICT (uid) DO NOTHING`. Then look and write are one step.

```sql
INSERT INTO messages VALUES (77, '{"uid": 77, "amount": 450}')
ON CONFLICT (uid) DO NOTHING;
```

| Statement, second time | Answer |
|---|---|
| `INSERT` | `ERROR: duplicate key value violates unique constraint` |
| `INSERT ... ON CONFLICT DO NOTHING` | `INSERT 0 0` |

The last number is the number of new rows. With 1, this message is new, so book the payment in the same transaction. Then a crash removes both, and the next copy does the work. With 0, it was here before, so only answer the sender.

What happens when both come at the same moment? The unique index has the place for 77. The first worker takes it, and its transaction is still open. The second worker finds the place, and it waits. After the `COMMIT` of the first one, it gets 0 rows. In our run, it waited one second.

If the first one ends with `ROLLBACK`, the place is free again, and the second one inserts the row. So no message is lost.

Always write the column: `(uid)`. Then PostgreSQL gives an error if the unique rule is missing. Without the column, no error comes, and the copy goes in.

Next action: run both workers of the box, and look at the time of the second answer."""

P4 = """When the second message has news, use `DO UPDATE`, with a condition that lets a status go only forward. In the table `payments`, `uid` is the number of the payment, so all news about one payment has the same `uid`.

```sql
INSERT INTO payments AS p VALUES (77, 'paid', 450)
ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status
WHERE p.status = 'open';
```

`EXCLUDED` is the row that you wanted to insert. `p` is the row that is there. People call the whole statement an upsert.

| Message | Row before | Answer | Row after |
|---|---|---|---|
| open | none | `INSERT 0 1` | open |
| paid | open | `INSERT 0 1` | paid |
| open, too late | paid | `INSERT 0 0` | paid |

Networks do not keep the order of messages. So the third case is normal. Without the `WHERE`, the late message turns a paid payment back to open.

Careful: `INSERT 0 1` stands for a new row and also for a changed one. In PostgreSQL 18, `RETURNING old.status, new.status` shows which one it was.

One statement cannot change the same row two times. If one batch has the number 77 two times, PostgreSQL stops with an error. So keep only the last message for each number first.

Next action: send the three messages of the box, and read each answer."""

P5 = """`MERGE` compares a table with a source, and has one rule for each case. Use it for a job that makes a table right.

```sql
MERGE INTO totals t
USING (SELECT shop, sum(amount) AS total FROM sales GROUP BY shop) s
ON t.shop = s.shop
WHEN MATCHED AND t.total <> s.total THEN UPDATE SET total = s.total
WHEN NOT MATCHED THEN INSERT VALUES (s.shop, s.total)
WHEN NOT MATCHED BY SOURCE THEN DELETE;
```

| Shop | In the table | In the sales | Rule |
|---|---|---|---|
| Blue Cafe | 450 | 1,350 | update |
| Book Corner | 1,200 | 1,200 | none, it is right |
| Corner Bikes | none | 7,000 | insert |
| Old Shop | 300 | none | delete |

The delete rule looks at the whole table. If the source has only the sales of March, it deletes the rows of all other months. Then add a condition for the month.

`MERGE` does not close the gap of this lesson. It decides with the rows that it sees at its start. In our run, two workers wanted to insert the number 77. The second one waited, and then got `duplicate key value`. So use `ON CONFLICT` for messages, and `MERGE` for one job that works alone.

Is it always wrong to look first? No. With only one worker, it is enough. It is also a friendly hint in a form, such as "this name is taken". But the unique rule stays in the table.

Next action: run the box, and find the three changes."""

ANALOGY = ("Two doormen stand at the two doors of a house, and they share one list (two workers and one table). Two people come with the same invitation at the same moment. Both doormen look at the list, and the number is not there. "
           "Both write it, and both people go in. The cure is a list with one line for each number (the unique rule).\n\n"
           "The picture stops here. Doormen can call to each other. Two workers on two computers cannot, and only the database sees both.")


def sections(figs, tries, refs):
    return [
        {"h": "One coffee, two payments", "q": "How can two rows pass a check?", "next": "What is in such a message?",
         "steps": [1, 4], "body": P0, "no_figure": "The film shows the two doormen. Two rows with the same number are a table.", "refs": refs["insert"], "try": tries["make"], "box": "analogy"},
        {"h": "A message as a document", "q": "What is in such a message?", "next": "What happens between the look and the write?",
         "steps": [5, 7], "still": "7.96", "body": P1, "figure": figs["gin"], "refs": refs["json"], "try": tries["doc"]},
        {"h": "Look, then write", "q": "What happens between the look and the write?", "next": "How do two steps become one?",
         "steps": [8, 10], "still": "9.96", "body": P2, "figure": figs["race"], "refs": refs["iso"], "try": tries["race"], "box": "mistake"},
        {"h": "Insert, or do nothing", "q": "How do two steps become one?", "next": "What if the second message has news?",
         "steps": [11, 13], "still": "13.96", "body": P3, "figure": figs["one"], "refs": refs["insert"], "try": tries["one"]},
        {"h": "Only forward", "q": "What if the second message has news?", "next": "What about a job that changes a whole table?",
         "steps": [14, 15], "still": "15.96", "body": P4, "no_figure": "Three messages with their answers are a table.", "refs": refs["insert"], "try": tries["forward"]},
        {"h": "One job, three changes", "q": "What about a job that changes a whole table?", "next": "Write all three statements in the lab",
         "steps": [16, 21], "still": "16.96", "body": P5, "no_figure": "Four shops with their rules are a table. The film shows both ways on one time line.", "refs": refs["merge"], "try": tries["merge"], "box": "world"},
    ]
