"""The seven parts of lesson store-07: one part for each chapter of the film (videos/films/store-07), with Grace, the statement of shop 1000 and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """An index on several columns is sorted by the first one. If your question does not name this column, the rows that you want lie all over the index.

An index is a sorted list beside the table: each entry has the values of some columns, and the address of its row. The table of this lesson is `payments`:

| The table | |
|---|---|
| Rows | 10,000,000 payments of the year 2026 |
| Customers, shops | 500,000 and 2,000 |
| Size | 222,272 pages of 8 KB, 1,737 MB |
| Index `payments_pkey` | `(payment_no)` |
| Index `payments_customer_idx` | `(customer_id, shop_id, paid_at)` |

The question is the statement of one shop for one month:

```sql
SELECT paid_at, amount FROM payments
WHERE shop_id = 1000 AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01'
ORDER BY paid_at DESC;
```

It gives 400 rows. They come from 400 different customers. So in the second index, they lie in 400 places.

With the disk of the film, 500 MB in a second at most, the statement took 2.6 s in each of three runs.

Next action: make the tables, and look at the two indexes. You use this console for all boxes."""

P1 = """Write `EXPLAIN (ANALYZE, COSTS OFF)` before a query. You get its plan. Read the plan from the step that is furthest to the right, and go up.

What the words do:

| Word | What you get |
|---|---|
| `EXPLAIN` alone | The plan with the guesses of the database. The query does not run |
| `ANALYZE` | The query runs. Each step shows its real rows, loops, time and pages |
| `COSTS OFF` | The guesses (`cost=... rows=...`) are left out |
| `BUFFERS` | The count of pages. Since version 18, `ANALYZE` shows it without this word |

`ANALYZE` also runs an `UPDATE` or a `DELETE`. To look at such a plan, write `BEGIN` before it and `ROLLBACK` after it. `ROLLBACK` takes the change back.

Each step begins with an arrow `->`, and a step gives its rows to the step above. If two steps stand on the same level under one step, this step uses both. Under a `Nested Loop`, two steps stand equally far to the right. There, the upper one begins.

The box has a plan with such a pair. The support team wants the payments of customer 4242 since June, with the names of the shops. A `Nested Loop` takes each row from its first child, and runs its second child one time for it.

`Buffers` counts looks at pages. `hit` means that the page was in the memory of the database, and `read` means that it was not. The number of a step includes all steps below it. So do not add the numbers of the whole plan: the top step has the sum already.

Next action: run the box two times, and check in the last plan that 13 and 27 make 40."""

P2 = """Look at four numbers in each step: `rows`, `loops`, `Rows Removed by Filter` and `Buffers`. In the plan of the statement, two of them are very large.

| Number | Customer 4242 | Statement of shop 1000 |
|---|---|---|
| `rows` x `loops`, the rows that come out | 14 x 1 = 14 | 133.33 x 3 = 400 |
| `Rows Removed by Filter` x `loops` | no such line | 3,333,200 x 3 = 9,999,600 |
| `Buffers` of the lowest step | 18 | 222,272 |

`rows` and `Rows Removed by Filter` are averages for one loop, so multiply them. `Buffers` is already the sum of all loops.

The three loops come from three processes. For a large table, PostgreSQL starts two helpers, and the step is called `Parallel Seq Scan`. `Gather Merge` at the top joins the sorted parts.

Two words look alike and mean different things:

- `Index Cond`: this condition is tested on the entries of the index. It makes the piece that is read small only if the order of the columns fits.
- `Filter`: this condition is tested after the row is read. The rows that fail are counted in `Rows Removed by Filter`.

Why does the database not use `payments_customer_idx`? It compares two guesses. `EXPLAIN` without `COSTS OFF` shows them: about 296,000 for the scan and 325,000 for the index. One page that is read in order counts as 1, and a jump as 4. The smaller guess wins.

With the scan switched off, the plan says `Index Scan`, and it uses about 49,700 pages. This is the whole index, and the 400 rows.

The number of customers decides. PostgreSQL 18 can go down the index one time for each customer. This is called a skip scan, and the line `Index Searches` counts it:

| Customers | Plan | `Index Searches` | Pages |
|---|---|---|---|
| 1, the test table with 1,000 rows | Index Scan | 2 | 7 |
| 10 | Bitmap Index Scan | 12 | 457 |
| 1,000 | Index Scan | 1,002 | 4,426 |
| 10,000 | Index Scan | 10,002 | 40,422 |
| 20,000 | Index Scan | 20,002 | 80,422 |
| 50,000, 100,000 and 500,000 | Parallel Seq Scan | none | 222,272 |

With 10 customers, this way is short. With 20,000, it uses more pages than the whole index has, because the upper pages are used again for each customer. With more, PostgreSQL leaves this way.

Why 12 searches for 10 customers? The database does not know the customers before it looks. When the question named all ten, it made 10 searches. Without the names, it made two more.

So a test with few customers does not show the fault.

Next action: run the box, multiply the two numbers by the loops, and then compare the pages of the second plan."""

P3 = """Put the columns with `=` first, then the column with the range. Then the rows of the answer are one piece of the index.

The same question with both orders:

| Index | Entries that are read | Pages |
|---|---|---|
| `(paid_at, shop_id)` | All of December: 849,315 | 3,652 |
| `(shop_id, paid_at)` | December of shop 1000: 400 | 5 of the index and 395 of the table |

Both plans name both columns behind `Index Cond`. So this line does not tell you that the order is right. The pages do.

The same order also helps `ORDER BY`. Inside one shop, the entries are sorted by the time. PostgreSQL can read an index from both ends, so `DESC` needs no index of its own.

In the box, the plan with the shop first still has a `Sort`. PostgreSQL reads the addresses first, and then the 395 pages in the order of the table. This is the `Bitmap Heap Scan`. Then it must sort 400 rows, in less than 0.1 ms.

What to do with more columns:

1. All columns with `=` come first. Their order among each other is not important for this question. So choose the order that also helps another question.
2. Then comes one column with a range, or the column of `ORDER BY`.
3. A column behind the range does not make the piece smaller. It is only checked on the way.

Next action: run the box, and compare `Buffers` of the two plans."""

P4 = """Put the values that you only show behind the word `INCLUDE`. Put a condition behind the index if you ask only for a few special rows.

**All columns in the index.** With `INCLUDE (amount)`, each entry carries the amount. The entry is not sorted by it. The plan changes to `Index Only Scan`:

| Index | Pages for the statement | Size |
|---|---|---|
| `(shop_id, paid_at)` | 400 | 301 MB |
| `(shop_id, paid_at) INCLUDE (amount)` | 7 | 387 MB |

The edge is a row that changed. The index does not know if everybody can see a row version. So PostgreSQL has the visibility map, a small list of the pages whose rows everybody can see. For a page that is not in this list, it must go to the table. The plan counts these trips as `Heap Fetches`. After one `UPDATE` in the shop, the statement had `Heap Fetches: 2`.

`VACUUM` cleans up and writes the list again. After it, the number was 0. PostgreSQL does this by itself from time to time (autovacuum).

**An index for some rows.** 100,000 of the ten million payments are open. The list of the support team needs the 20 oldest ones:

| Index | Entries | Size | Pages for the list |
|---|---|---|---|
| none | | | 222,272 |
| `(status, paid_at)` | 10,000,000 | 301 MB | 18 |
| `(paid_at) WHERE status = 'open'` | 100,000 | 2,208 kB | 17 |

A payment that is done never goes into the small index, so its insert does not pay for it. But a question for `status = 'done'` cannot use it. In the test, it was a scan.

Next action: run the box, and compare the sizes of the three indexes."""

P5 = """If a plan shows `Filter` on a column that has an index, compare the two sides of the condition. The index can only search for the value that it is sorted by.

Each line of this table is a real plan:

| Condition | What is wrong | The repair | Pages |
|---|---|---|---|
| `shop_id = 1000` and a month | The index begins with the customer | An index on shop and date | 222,272, then 400 |
| `lower(email) = ...` | The index has the email as it was typed | An index on `lower(email)` | about 5,700, then 4 |
| `phone LIKE '%4242'` | The order begins with the first digit | An index on the number from the end | about 5,700, then 53 |
| `payment_no = 4242424::numeric` | The column is a `bigint` | Send a whole number | 222,272, then 4 |
| `amount >= 5000` | Nothing. It is half of the table | None | 222,272 |

For the end of the phone number, the index is `(reverse(phone) text_pattern_ops)`. `reverse` writes a text from the end to the front. The question must use it too: `reverse(phone) LIKE '2424%'`.

The type hides in the program. In Java, `setBigDecimal` sends a `numeric`, and `setLong` sends a `bigint`. In the plan, you see `((payment_no)::numeric = ...)`. The two colons mean: change the type of this.

`text_pattern_ops` sorts a text by its single letters, and not by the rules of a language. The normal order of this database follows a language. So even `phone LIKE '+155542%'` reads the table with the normal index. With `text_pattern_ops`, it used the index.

A date from a time is a function too. With an index on `(paid_at)`, the condition `paid_at::date = '2026-12-24'` read 27,348 pages. The range `paid_at >= '2026-12-24' AND paid_at < '2026-12-25'` read 79.

An index on `paid_at::date` is not possible here. The day depends on the time zone of the console. But an index needs a function that always gives the same result.

For the last line, PostgreSQL is right. The scan reads each page one time. With the index, the plan counts 5,045,509 looks at pages, because the rows with one amount lie everywhere.

Next action: run the box, and look for `Filter` or `Index Cond` in each plan."""

P6 = """Each index must be written at each insert. So make an index for a question that is asked often, and remove the ones that nobody uses.

One million payments into an empty table:

| Indexes | Time, five runs | Written to the log | Size of the indexes |
|---|---|---|---|
| 1, the primary key | 0.9 to 1.0 s | 262 MB | 21 MB |
| 10 | 17.2 to 23.1 s | 1,227 MB | 317 MB |

The log is the write-ahead log. The database writes each change there first, so that a crash loses nothing. The lesson on this log builds it up.

PostgreSQL counts the uses of each index in the view `pg_stat_user_indexes`, in the column `idx_scan`. Three things to check before you remove one with 0:

- Is it a primary key or `UNIQUE`? Then it guards a rule also when no query uses it.
- How old are the counters? A report can run only one time in a month.
- Is there a second server that answers questions? It has its own counters.

Which indexes do you make first?

1. The primary key has one already.
2. A column that points to another table (a foreign key) has none. PostgreSQL does not make it for you. Without it, to delete a shop means to scan all payments.
3. Add others only after you read a plan.

In a live service, a plain `CREATE INDEX` stops each insert, update and delete on the table until the index is ready. Reading still works. `CREATE INDEX CONCURRENTLY` reads the table two times and takes longer, but new payments come in:

| Two runs each | The index | One new payment meanwhile |
|---|---|---|
| `CREATE INDEX` | 4.8 and 5.9 s | 3.8 and 4.9 s |
| `CREATE INDEX CONCURRENTLY` | 6.5 and 7.0 s | 1 and 3 ms |

It cannot stand between `BEGIN` and `COMMIT`. If it fails, an index with the mark `INVALID` stays, and you remove it with `DROP INDEX`. The boxes of this page use the plain form, because nobody else works there.

Three cases where you need no index: a table with 1,000 rows, a value that nearly all rows have, and a table that nobody searches.

Next action: run the box. Then ask for the plan of your own slowest query."""

ANALOGY = ("A telephone book is sorted by the last name (the first column), and then by the first name (the second column). All people with the name Miller stand in one place. "
           "All people with the name Anna stand everywhere, and you read the full book. For this question, you need a second book that begins with the first name.\n\n"
           "The picture stops here. A book is printed one time. A table gets new rows all day, and each new row must go into each of its indexes.")


def sections(figs, tries, refs):
    return [
        {"h": "The index is there", "q": "Why does an index with the right columns not help?", "next": "What does the database really do?",
         "steps": [1, 6], "body": P0, "figure": figs["places"], "refs": refs["multi"], "try": tries["make"], "box": "analogy"},
        {"h": "Read a plan from the bottom", "q": "What does the database really do?", "next": "Which numbers show the fault?",
         "steps": [7, 9], "still": "9.96", "body": P1, "figure": figs["tree"], "refs": refs["explain"], "try": tries["plan"]},
        {"h": "Four numbers show the fault", "q": "Which numbers show the fault?", "next": "Which column comes first?",
         "steps": [10, 13], "still": "12.96", "body": P2, "no_figure": "Four numbers of two plans are a table, and the customers are a second one.", "refs": refs["skip"], "try": tries["slow"]},
        {"h": "Equal first, then the range", "q": "Which column comes first?", "next": "Can an index save more?",
         "steps": [14, 16], "still": "16.96", "body": P3, "figure": figs["order"], "refs": refs["multi"], "try": tries["order"], "box": "mistake"},
        {"h": "Richer and smaller", "q": "Can an index save more?", "next": "Why is an index ignored?",
         "steps": [17, 18], "still": "17.96", "body": P4, "figure": figs["cover"], "refs": refs["rich"], "try": tries["rich"]},
        {"h": "Why an index is ignored", "q": "Why is an index ignored?", "next": "What does each index cost?",
         "steps": [19, 21], "still": "19.96", "body": P5, "figure": figs["half"], "refs": refs["ignored"], "try": tries["ignored"]},
        {"h": "The price, and the index that nobody uses", "q": "What does each index cost?", "next": "Choose the indexes in the lab",
         "steps": [22, 27], "still": "24.96", "body": P6, "figure": figs["price"], "refs": refs["price"], "try": tries["price"], "box": "world"},
    ]
