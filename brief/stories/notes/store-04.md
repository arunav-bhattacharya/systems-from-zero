# Notes: store-04 "The tree inside an index"

Film: "One payment in ten million rows", 26 steps. Page: `brief/gen/store04.py`, 7 parts. Person: Henry. Developer: Emma.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- The title says "ten million rows" and not "three looks", because the search reads four pages: three of the index and one of the table.
- Three seconds are true only with a disk of 500 MB in a second. The container is held at this speed (`up.sh`). With the disk of the Mac, the same scan took 0.6 to 1.5 seconds. The story list said that this is a risk.
- The payment numbers come mixed (each shop gets blocks of 100 in advance). Without this, the table is sorted by chance, and a viewer asks why the database does not use it.
- The search by halves has an honest count: 24 looks, but only about 15 different pages, because the last looks stay in one page.
- PostgreSQL 18 uses the index also when a question names only the second column (skip scan). So step 20 shows 2,501 ways down the tree, and not "the index does not help".
- New: step 21 with the other order of the columns, and step 22 with the measured price of an index.
- The link between leaves, the range and the two columns are on one real table. The split is on a small tree with four places, made with the finished lab code (`tree.sh`).
- The part about LMDB (copy-on-write) of the old page is now one paragraph in "deeper". Its figure is out. The quiz and the lab stay.
- The interactive box of the story (put keys into a tree with four places) is not made. It needs a new kind of figure.

## For the drawer
- Henry is `cu12-books` (the place fits as it is). Emma is the developer, with her screen.
- Analogy, steps 4 and 5: one hotel, the same picture with no signs and with signs. Step 11 says "like the sign in the entrance hall" and "like the corridors with the doors": show the two small pictures again there.
- Colours: clay = pages that are read and thrown away, the scan. Green = the way to the row, and the row. Blue = the page or the sign that the voice explains.
- A page is one card with the same look in all steps: 8 KB, with a page number at the top. A sign is one line in it: "from 4157761: page 11405". A leaf has a number and an address.
- The tree is the same drawing in steps 11, 12, 13, 15 and 24: root at the top, leaves at the bottom. Only the numbers change.
- Step 9: page 43 begins with 4,201 and page 44 with 4,301 (100 numbers in a page).
- Step 13: the exact numbers are on the screen, and the voice says only "a page and a slot". All are in `film.log`, "the way of the number".
- Step 14: the plan has more lines. Leave out the lines after `Planning:` with "...", because the first plan after a restart has 7.9 ms of planning.
- Steps 16 to 18: four places in a page. The exact states are in `tree.log`. In step 18 the sign 60 goes up, and it is in neither half.
- Steps 20 and 21: a number is a count of looks at pages (`Buffers`), also when the same page is used again. Show the comb of step 20 as many ways from one root. To count, the table is not read: 4 looks are 3 pages of the index and 1 look at the visibility map.
- Step 22: bars 1.0, 4.9 and 8.2 seconds, one true scale.
- Typed commands: step 12, `CREATE INDEX payments_no_idx ON payments (payment_no);` and step 14, the `EXPLAIN` line. All others appear.

## Check of the words
Fresh reader: 25 findings, 25 repaired (31 December 2026). The small table uses its index, the count reads only the index, and the time of four pages depends on the disk.

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18.7 in Docker with 1 GB of memory, 31 December 2026. Scripts and logs are in `brief/runs/store-04/`.

| Fact | Log |
|---|---|
| 181,824 pages, 1,421 MB, 55 rows in a page; first numbers 6180340, 2360679, 8541018 | `film.log`, the table |
| Scan with 500 MB in a second: 3.29, 2.91, 3.41 s. Test table with 1,000 rows, 19 pages: 0.2 ms | `film.log`, no index |
| Scan with no limit of the disk: 1.45, 0.64, 0.79, 0.71, 0.68 s, and 0.68 s in the boxes | `extra.log`, `boxes.log` |
| 42 in 1 to 100: seven looks. 4,242,424 in ten million: 22 looks, 24 at most. 27,323 pages: 15 at most | `film.log`, halves |
| Index: 12.2 s to make, 214 MB, 27,422 pages; 1 root with 97 signs, 97 inner pages with 283 entries on average (one is the limit, so 282 signs), 27,323 leaves with 367 (366 numbers) | `film.log`, the index |
| Root 290, 4157761 to page 11405, 4242307 to page 11634, row (178599,12) | `film.log`, the way |
| The search: 4 pages, 0.270 ms after a restart (the four reads 0.123 ms together), then 0.156 and 0.051 ms | `film.log` |
| Range of 1,000 numbers: 5 pages of the index, 1,000 pages of the table, leaves 11633 to 11635 | `film.log`, a range |
| (shop, day): 4, 13, 7,537 looks, 2,501 searches. (day, shop): 4, 1,113, 35 looks, 366 searches | `film.log`, two columns |
| Test table with an index: Index Scan, 0.075, 0.043, 0.045 ms | `film.log`, a small table |
| Sum over 6,000,000 rows: Seq Scan, 3.1 s, with the index there | `film.log`, most of the rows |
| The small tree: 25 makes two pages and a root, 120 makes a third level, 60 goes up | `tree.log` |
| One million inserts, five runs: 1.0 to 1.6 s, 3.9 to 5.8 s, 6.0 to 10.3 s | `price.log` |
| First split with key 408: 367 and 42 entries; `uuidv7()` 767 leaves, random keys 1,029 to 1,067 | `boxes.log`, `extra.log` |
| One leaf: head to byte 24, end at byte 8,176, entry 16 bytes | `boxes.log` |
| The boxes of the page, in one console | `boxes.log` |
| The 10 lab tests with the solution | `tests.log` |

## From documentation, not measured
| Fact | Source |
|---|---|
| A gp3 disk gives 125 MiB in a second with no extra price | [Amazon EBS, General Purpose SSD](https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html) |
| Leaf pages, internal pages, page split, split of the root, deduplication | [PostgreSQL 18, B-Tree indexes](https://www.postgresql.org/docs/18/btree.html) |
| When a skip scan helps; conditions on the first columns | [PostgreSQL 18, Multicolumn indexes](https://www.postgresql.org/docs/18/indexes-multicolumn.html) |
| Leaves are filled to 90% | [PostgreSQL 18, CREATE INDEX](https://www.postgresql.org/docs/18/sql-createindex.html) |
| Inner pages are filled to 70% | [nbtree.h](https://github.com/postgres/postgres/blob/REL_18_STABLE/src/include/access/nbtree.h) |
| The last page on the right leaves 90% in the old page | [nbtsplitloc.c](https://github.com/postgres/postgres/blob/REL_18_STABLE/src/backend/access/nbtree/nbtsplitloc.c) |
| High key, right link, only empty pages are removed | [README of nbtree](https://github.com/postgres/postgres/blob/REL_18_STABLE/src/backend/access/nbtree/README) |
| InnoDB: the rows are in the clustered index | [MySQL 8.4](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html) |
| LMDB: no page is written over, one writer | [lmdb.h](https://github.com/LMDB/lmdb/blob/mdb.master/libraries/liblmdb/lmdb.h) |
| 100 million rows: 4 levels, 5 pages | Calculated: 273,225 leaves, 969, 4, 1 |
| One read from a gp3 disk takes less than 10 ms ("single-digit millisecond latency"), so four take up to 40 ms | The same page of Amazon EBS, and calculated |
| The skip scan is new in version 18 | [PostgreSQL 18, release notes](https://www.postgresql.org/docs/release/18.0/) |

## To run
- The voice of the film and of the diagram. The page has the sound of the older diagram with 5 steps, and the new one has 7.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| scan | known from found-01 | 2 | 1 |
| plan of a query (EXPLAIN) | known from sql-05 | 2, 14 | 1, 4 |
| page of a database | known from store-02 | 3 | 1 |
| address of a row (page, slot) | known from store-02 | 11, 13 | 3, 4 |
| index as a sorted list | known from sql-08 | 6 | 2 |
| search by halves | new | 6, 7, 8 | 2 |
| page of signs (inner node) | new | 9, 10 | 3 |
| B+tree, root, leaf | new | 11, 12 | 3 |
| leaf pages in a chain | new | 15 | 4 |
| page split | new | 16, 17, 18 | 5 |
| order of two columns in an index | new | 19, 20, 21 | 6 |
| skip scan | new, the name only on the page | 20 | 6 |
| visibility map | reminder in one sentence | none | 6 |
| price of an index | preview in one step, store-07 builds it up | 22 | 7 |
| when a scan is right | preview in one step, store-07 builds it up | 23 | 7 |
