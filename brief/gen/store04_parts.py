"""The seven parts of lesson store-04: one part for each chapter of the film (videos/films/store-04), with Henry, Emma, the table of ten million payments and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """Without an index, PostgreSQL has one way to find a row: read each page of the table and compare each row. This is a scan, and the plan calls it `Seq Scan`.

The table of this lesson is `payments`, with 10,000,000 rows. It has the same size and the same numbers in the film, on this page and in the boxes:

| The table | |
|---|---|
| Pages of 8 KB | 181,824 |
| Rows in one page | 55 |
| Size | 1,421 MB |
| `payment_no` of the first three rows | 6180340, 2360679, 8541018 |

Our number is 4242424. Nothing in the table says on which page it is. So the cost of one search is the size of the table:

| The disk | Time of one scan |
|---|---|
| Held at 500 MB in a second (the film) | 2.9 to 3.4 s |
| Of the test Mac, no limit | 0.6 to 1.5 s |
| The test table with 1,000 rows | 0.2 ms |

Amazon rents out disks, and a normal one is called gp3. Its documents say: 125 MB in a second, if you do not pay for more. There, this scan takes more than 11 seconds (calculated).

`EXPLAIN ANALYZE` runs the query and counts the looks at pages in the line `Buffers`. `hit` means that the page was in the memory of the database. `read` means that it was not. A page that is used two times counts two times.

Next action: make the table, and find the line `Rows Removed by Filter`."""

P1 = """In a sorted list, a search by halves needs few looks: one more each time that the list gets twice as long.

| Numbers in the list | Looks at most |
|---|---|
| 100 | 7 |
| 200 | 8 |
| 1,000 | 10 |
| 1,000,000 | 20 |
| 10,000,000 | 24 |

For a list in memory, this is a very good way, and many programs use it. Two things make it bad for a list on a disk:

1. The looks are far apart. With 366 numbers in a page, ten million numbers need 27,323 pages. To find the right page by halves takes up to 15 looks, and each one is on another page. The looks after that stay inside one page.
2. A new number has no room. A file has no gaps. A number that belongs in the middle pushes each number after it one place on. This is half of the file, on average.

The rest of the lesson repairs both. Signs in front of the list repair the first one. Pages with free places repair the second one.

Next action: run the box. It shows each look for 42. Then change the last line for our number, and count the looks."""

P2 = """Write many signs into one page, and one read throws away nearly all other pages. This is the idea of a B+tree.

The tree has two kinds of pages:

| Page | What one entry holds | In the index `payments_no_idx` |
|---|---|---|
| Inner page: root and the level below it | A first number, and a page of the next level | 1 root with 97 signs, 97 pages with about 282 signs |
| Leaf | A number, and the address of its row | 27,323 leaves with 366 numbers |

The address of a row is its `ctid`: the page and the slot, such as `(178599,12)`. The lesson on pages, tuples and heap files shows it.

Why 366 numbers? Count the bytes of one page:

```text
8,192 bytes - 24 for the head - 16 for the links = 8,152
one entry: 16 bytes + 4 for its slot             =    20
8,152 / 20                                       =   407 entries at most
```

`CREATE INDEX` fills a leaf only to 90%. So 367 entries are in it. One of them is the limit at the right end, the "high key", and 366 are numbers of rows.

An inner page is filled to 70%. So it has about 285 entries, and not 407. One of them is the limit here too.

The number of pages that one inner page leads to is called the fanout. A large fanout makes a short tree.

Next action: make the index, and count its pages."""

P3 = """A search reads one page of each level, and then the page of the table. For our number, these are four pages, and you can follow each step:

| Page that is read | Its entry for 4242424 | Leads to |
|---|---|---|
| Root, page 290 | from 4157761 | page 11405 |
| Inner page 11405 | from 4242307 | page 11634 |
| Leaf 11634 | 4242424 | row `(178599,12)` |
| Table, page 178599 | slot 12 | shop 7, 24 November 2026, 53.24 euros |

The safe comparison is the number of pages: 181,824 before, and 4 now. It is the same on each computer.

The time depends on the disk. In the film it fell from about 3 seconds to 0.27 ms. The memory of the database was empty, but the operating system can still have pages in its own memory. So these four reads took only 0.12 ms together. Amazon says that one read from a gp3 disk takes less than 10 ms. So there, four reads can take up to 40 ms (calculated), and a scan takes more than 11 seconds.

Now a range. The leaves are linked. For `BETWEEN 4242000 AND 4242999`, PostgreSQL goes down one time and then follows the links:

| Work | Pages |
|---|---|
| The index: two inner pages and three leaves | 5 |
| The table: each row lies on another page | 1,000 |

So the index part of a range is cheap. The table part depends on where the rows lie. The plan shows this as two steps: a `Bitmap Index Scan` collects the addresses, and a `Bitmap Heap Scan` reads the pages of the table in order.

Next action: run the box, and find both numbers of pages in the second plan."""

P4 = """When a leaf is full, PostgreSQL cuts it in two and writes one more sign into the page above. When the root is full, a new root comes on top.

An insert goes down like a search, and then there are three cases:

1. The leaf has room. The entry goes to its place. One page of the index changes.
2. The leaf is full. A new leaf takes the right part of the entries. The old leaf gets a link to it, and the page above gets a sign. So three pages change or more.
3. The page above is full too. It is cut in the same way, up to the root if needed.

One detail is different in the two kinds of pages. When a leaf is cut, the first number of the new leaf is copied into the sign. It stays in the leaf too, because the leaf has the address of its row. When an inner page is cut, its middle sign moves up, and it is in neither half.

Where is the cut? In the small tree, it is in the middle. In PostgreSQL, it is also near the middle, with one exception. When the last leaf on the right is full, 90% stay in the old one. Numbers that only grow always go to this last leaf, so a half-empty old leaf is never filled again.

| 200,000 keys | Leaves | How full |
|---|---|---|
| `uuidv7()`, begins with the time, so it grows | 767 | 90% |
| `gen_random_uuid()`, random | 1,029 to 1,067 in five runs | 65% to 67% |

Random keys go to leaves everywhere, and each cut leaves two pages that are half full.

Next action: run the box. 407 keys fit in one leaf. Look what key 408 does."""

P5 = """An index on two columns is sorted by the first column, and inside each value by the second one. So the first column decides which rows stand side by side.

Looks at pages for `count(*)`, with the same table and both orders:

| Question | Index `(shop, day)` | Index `(day, shop)` |
|---|---|---|
| `shop = 7 AND day = '2026-11-24'`, 11 rows | 4 | 4 |
| `shop = 7`, 4,000 rows | 13 | 1,113 |
| `day = '2026-11-24'`, 27,400 rows | 7,537 | 35 |

`Index Only Scan` in the plan means that the index has all columns of the answer. So PostgreSQL does not read the rows. In the first question, three looks go to the index. The fourth one goes to the visibility map, a small list of the pages whose rows everybody can see.

In the two expensive cases, the plan has `Index Searches: 2501` and `Index Searches: 366`. PostgreSQL takes one value of the first column after the other, and goes down the tree for each. This way is called a skip scan, and it is new in PostgreSQL 18. For the day, 2,501 times three looks are 7,503. The rest is the visibility map and some more leaves.

The documents say that this helps mostly when the first column has few different values. With many values, PostgreSQL mostly reads the whole table.

The rule of the documents has two parts. Conditions with `=` on the first columns limit the part of the index that is read. A range on the next column limits it too. The lesson on indexes and `EXPLAIN` uses this rule for real questions.

Next action: run the box, and compare `Buffers` and `Index Searches` of the three plans."""

P6 = """An index makes some searches quick, and each insert slow. Make one only for a question that somebody asks often.

One million rows into an empty table, five runs each:

| Indexes on the table | Time |
|---|---|
| None | 1.0 to 1.6 s |
| `(payment_no)` | 3.9 to 5.8 s |
| `(payment_no)` and `(shop, day)` | 6.0 to 10.3 s |

The numbers come mixed, so nearly each new entry goes to another leaf than the one before.

An index also needs room: 214 MB for `payment_no` beside a table of 1,421 MB. And it stays large. PostgreSQL gives a page of the index back only when it is completely empty. `REINDEX` builds it again.

Three cases where you do not need an index:

| Case | Why |
|---|---|
| A small table | 1,000 rows are 19 pages. The scan took 0.2 ms. With an index, PostgreSQL used it and took 0.04 to 0.08 ms, but nobody sees the difference |
| A question for most of the rows | `payment_no > 4000000` gives 6,000,000 rows on nearly all pages. PostgreSQL does not use the index, although it is there |
| A table that is mostly written, such as a log of events | Each insert pays, and nobody searches |

One index can also answer for another one. With `(shop, day)`, an index on `shop` alone is not needed for the search.

Next action: run the box, compare the two times, and remove the tables. Then look for a scan in your own slowest search."""

ANALOGY = ("In a very large hotel, you look for room 4242. A sign in the entrance hall says: 4000 to 4999, floor 4 (the root). A sign on the floor says: 4200 to 4299, to the left (a page of signs below the root). "
           "In the corridor, the doors stand in order (a leaf). You needed three looks. Without signs, you walk past each door, and this is a scan.\n\n"
           "The picture stops here. A hotel never gets a new room between 4242 and 4243. A tree gets new numbers all day, and it must split its pages.")


def sections(figs, tries, refs):
    return [
        {"h": "Ten million rows for one", "q": "Why does one search need three seconds?", "next": "How do you search in a sorted list?",
         "steps": [1, 5], "body": P0, "no_figure": "The size of the table and the times are two small tables. The film shows the hotel.", "refs": refs["disk"], "try": tries["make"], "box": "analogy"},
        {"h": "Cut in half", "q": "How do you search in a sorted list?", "next": "How can one page throw away more than one half?",
         "steps": [6, 8], "still": "6.96", "body": P1, "figure": figs["looks"], "try": tries["halves"]},
        {"h": "A page full of signs", "q": "How can one page throw away more than one half?", "next": "Which pages does one search read?",
         "steps": [9, 12], "still": "11.96", "body": P2, "figure": figs["levels"], "refs": refs["btree"], "try": tries["index"]},
        {"h": "Four pages to one row", "q": "Which pages does one search read?", "next": "What happens when a page is full?",
         "steps": [13, 15], "still": "13.96", "body": P3, "figure": figs["way"], "refs": refs["inspect"], "try": tries["way"]},
        {"h": "A full page splits", "q": "What happens when a page is full?", "next": "Which column comes first?",
         "steps": [16, 18], "still": "18.96", "body": P4, "figure": figs["split"], "refs": refs["split"], "try": tries["split"]},
        {"h": "Two columns, one order", "q": "Which column comes first?", "next": "When is an index wrong?",
         "steps": [19, 21], "still": "19.96", "body": P5, "no_figure": "Three questions and two orders are a table with six numbers.", "refs": refs["multi"], "try": tries["two"], "box": "mistake"},
        {"h": "The price, and when a scan is right", "q": "When is an index wrong?", "next": "Build the tree in the lab",
         "steps": [22, 26], "still": "24.96", "body": P6, "figure": figs["price"], "refs": refs["readme"], "try": tries["price"], "box": "world"},
    ]
