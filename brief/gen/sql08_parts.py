"""The seven parts of lesson sql-08: one part for each chapter of the film (videos/films/sql-08), with Emma, the payments of Miriam and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """A page of a list can look complete when a row is missing. So test your pages with a list that changes between two pages.

The list of this lesson is the table `payments` with 60 rows. The newest row has the number 60, and the oldest one has the number 1. So on the screen, row 1 is payment 60.

| Row on the screen | Payment | Text | Time |
|---|---|---|---|
| 6 | 55 | Hotel, 90 euros | |
| 20 | 41 | Pharmacy, 12 euros | 13 March, 8:00 |
| 21 | 40 | Doctor, 40 euros | 13 March, 8:00 |
| 22 | 39 | Shop 4 | 12 March, 18:00 |

With 20 rows for each page, the pharmacy is the last row of page 1, and the doctor is the first row of page 2. When the hotel payment leaves the list between the two pages, the doctor is on no page.

Next action: make the database, and find rows 19 to 21."""

P1 = """`LIMIT` says how many rows you want, and `OFFSET` says how many rows the database skips first. Both count rows from the top, in the order of `ORDER BY`.

For page p with 20 rows, the query is:

```sql
SELECT id, text, paid_at
FROM payments
ORDER BY paid_at DESC, id DESC
LIMIT 20 OFFSET 20 * (p - 1);
```

The database keeps nothing between two pages. Each page is a new query on the list as it is now. So two things can go wrong:

| What happens between page 1 and page 2 | Page 2 starts with | The fault |
|---|---|---|
| Nothing | 40, the doctor | None |
| Payment 55 leaves the list | 39 | The doctor is on no page |
| Payment 61 comes | 41 | The pharmacy is there two times |

Without `ORDER BY`, it is worse. The database can give the rows in any order, and the order can change from page to page.

Next action: run the box. `BEGIN` and `ROLLBACK` put the list back after each try."""

P2 = """Keep the last row of the page, and ask for the rows after it. This is called keyset pagination, and the remembered row is the cursor.

```sql
SELECT id, text, paid_at
FROM payments
WHERE (paid_at, id) < ('2026-03-13 08:00+00', 41)
ORDER BY paid_at DESC, id DESC
LIMIT 20;
```

`(a, b) < (x, y)` is a row comparison. PostgreSQL compares the first values. Only when they are equal, it compares the second ones. The list goes from new to old, so "after" on the screen means "smaller" in value.

Three rules make it right:

1. The order must be unique. So it ends with `id`.
2. The comparison has all columns of the order. With `paid_at` alone, the doctor is lost, because the pharmacy has the same second.
3. The order, the comparison and the index have the same columns. All columns of the order go in one direction. PostgreSQL can read the index from both ends.

The cursor is only a pair of values. So it works also when the remembered row itself was deleted.

Next action: run the box, and compare the first row of both answers."""

P3 = """To skip a row, the database must read it. So the cost of a page grows with its number.

The table `all_payments` has 1,000,000 rows, and an index on `(paid_at, id)`. Each page has 20 rows:

| Page | `OFFSET` | Rows read | Time |
|---|---|---|---|
| 1 | 0 | 20 | 0.04 ms |
| 50 | 980 | 1,000 | 0.2 ms |
| 5,000 | 99,980 | 100,000 | 11 ms |

The documents of PostgreSQL say that the skipped rows still have to be computed inside the server.

One high page is rare. But a program that reads all pages pays for each of them. For page p, the database reads 20 times p rows. So for 500 pages, it reads 20 x (1 + 2 + ... + 500) = 2,505,000 rows, and it gives you 10,000.

Our table is completely in memory. When the rows must come from a disk, a high page takes much longer.

`EXPLAIN ANALYZE` runs a query and shows the work. In the line of the scan, `rows=` is the number of rows that the scan gives on. Here it has no `Filter`, so this is also the number that it read.

Next action: run the box, and find 100000 in the plan."""

P4 = """An index finds a value in a few steps, but it cannot find "row number 100,001". Both queries read the index. Only the cursor goes straight down to its place. `OFFSET` starts at the end of the index and counts.

An index is a sorted tree. From the top, each step goes to a smaller part, down to the place of a value. From there, the next values stand side by side. No entry holds its own position, because then each new row changes all positions after it.

| Page 5,000 | Rows read | Blocks of 8 KB | Time |
|---|---|---|---|
| `OFFSET 99980` | 100,000 | 387 | 11 ms |
| Cursor | 20 | 4 | 0.08 ms |

In the plan, look for `Index Cond`. It means that the condition was used for the way down. If the condition stands in a line `Filter`, the database reads rows and throws them away.

Write the row comparison, and not `paid_at < x OR (paid_at = x AND id < y)`. Both give the same rows, but in an older test, PostgreSQL used the long form only as a filter.

The price: you cannot jump to page 312. Give the user a search field or a choice of months.

Next action: run the box, and find the line `Index Cond`."""

P5 = """`LATERAL` runs a small query one time for each row on its left. With the right index, this is a quick way to the first rows of each group.

```sql
SELECT s.shop_id, t.id, t.amount
FROM generate_series(1, 2500) AS s(shop_id)
CROSS JOIN LATERAL (
  SELECT id, amount FROM all_payments p
  WHERE p.shop_id = s.shop_id
  ORDER BY amount DESC, id
  LIMIT 3) t;
```

Without the word `LATERAL`, the small query cannot see `s`. `generate_series` stands here for a table of shops. `CROSS JOIN` drops a shop with no payment. `LEFT JOIN LATERAL ... ON true` keeps it, with empty places.

The other way is a window: `row_number()` for each shop, and then keep the places 1 to 3 of each shop. It reads and sorts all rows.

| Way | With no index | With an index on `(shop_id, amount DESC, id)` |
|---|---|---|
| Window | about 610 to 650 ms | about 130 to 150 ms |
| `LATERAL` | about 28 ms for each shop, 70 s for all (calculated) | 15 to 27 ms |

The first run of the window took 3,586 ms, and it is not in the table. So the index decides. Without it, each small query reads the whole table.

Next action: run the box with and without the index."""

P6 = """Choose by two questions: can the list change while somebody reads it, and how high can the page number be?

| | `OFFSET` | Cursor |
|---|---|---|
| The list changes | Rows are lost or come two times | Each row that stays comes one time |
| A high page | Slower with each page | The same time |
| Jump to page 312 | Possible | Not possible |
| What the app sends | A number | The values of the last row |

An API often sends the cursor as one text, such as `next=eyJ0Ijoi...`. The app gives it back and does not look into it. So you can change the columns later.

Use `OFFSET` for a short list that stands still, and for first pages where a lost row does no harm. Use a cursor for an export, for a list that grows all day, and for each list with money.

A count such as "page 3 of 51,231" has its own cost, because the database must count all rows. Many apps show only the word "more".

Next action: copy a list in parts of 20 with the loop of the box, then search for `OFFSET` in a program of your own."""

ANALOGY = ("A helper at a bakery asks the first 20 people of a line for their order. The helper comes back, counts 20 heads from the front, and asks number 21 (`OFFSET 20`). "
           "But one person went home, and all others moved up. So nobody asks the old number 21. The cure is to remember the last person, the one with the green hat (the cursor).\n\n"
           "The picture stops here. A person in a line calls out when nobody asks them. A row that is on no page says nothing.")


def sections(figs, tries, refs):
    return [
        {"h": "A payment on no page", "q": "How can a row be in the table, and on no page?", "next": "What do LIMIT and OFFSET do?",
         "steps": [1, 4], "body": P0, "no_figure": "The film shows the line at the bakery. The rows with their numbers are a table.", "try": tries["make"], "box": "analogy"},
        {"h": "A list that moves", "q": "What do LIMIT and OFFSET do?", "next": "What is a better place than a number?",
         "steps": [5, 7], "still": "6.96", "body": P1, "figure": figs["moves"], "refs": refs["limit"], "try": tries["moves"]},
        {"h": "Remember the last row", "q": "What is a better place than a number?", "next": "What does it cost to skip rows?",
         "steps": [8, 10], "still": "9.96", "body": P2, "figure": figs["cursor"], "refs": refs["row"], "try": tries["cursor"]},
        {"h": "What it costs to skip", "q": "What does it cost to skip rows?", "next": "Why does an index not help?",
         "steps": [11, 13], "still": "12.96", "body": P3, "figure": figs["skip"], "refs": refs["limit"], "try": tries["skip"], "box": "mistake"},
        {"h": "One way down", "q": "Why does an index not help?", "next": "How do you get the first rows of each group?",
         "steps": [14, 16], "still": "14.96", "body": P4, "no_figure": "Two plans with their numbers are a table. The film shows the way down in the index.", "refs": refs["luke"], "try": tries["index"]},
        {"h": "Three rows for each shop", "q": "How do you get the first rows of each group?", "next": "When is counting right?",
         "steps": [17, 18], "still": "18.96", "body": P5, "figure": figs["top"], "refs": refs["lateral"], "try": tries["top"]},
        {"h": "Count, or remember", "q": "When is counting right?", "next": "Write a cursor in the lab",
         "steps": [19, 22], "still": "19.96", "body": P6, "no_figure": "Two ways with their properties are a table.", "refs": refs["luke"], "try": tries["copy"], "box": "world"},
    ]
