# Notes: shard-01 "Split data by the question"

Film: "One server has all the work", 28 steps. Page: `brief/gen/shard01.py`, 8 parts. Person and developer: Alice.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- Why a clever team splits by date: each month had a table of its own already, and the documentation of PostgreSQL shows this for large tables. Alice only moves the tables. The split went live on 1 October, so the fault is there from the first day.
- The opening speaks of the share of the new payments (0, 0, 0, 100), and not of "100 percent busy". The cure of the picture, 25 each, is the same value.
- The limits have a reason now: 20 TB for a year, and a disk of 20 TB that is full. 20,000 payments come in, and 8,000 go through, because each payment changes ten rows. Measured: one server with four processors saves 27,000 simple payments in a second, so a smaller reason is not honest.
- Twelve cards of today and four of 3 March, and not twenty. Their hash numbers are real. By hash: 4, 2, 3, 3 (the story had 5, 6, 4, 5).
- The story had `hash(pay-20000) = 4,711`, an invented number. Now: the first two bytes of MD5, 6001 gives 59,928.
- The servers have the numbers 1 to 4, so the program adds one to what is left after the division.
- New: step 8, who knows the server (the function of the program). New: step 14, why not the payment number alone.
- New: step 16, one invoice is paid two times with a split by payment number. Measured: both servers say saved. By shop, the later one is refused.
- The large shop: with four servers, the real hash gives 30.5 and 19.8 of 100. The 24 percent of the story are for eight servers. The cure has two steps: a list by size (25 each), and a server of its own before a sale.
- New: step 23, how the old payments come to their new places.
- By date, 4 of 10 questions need one server, by hash 3, by shop 9.
- On one Mac, four servers are as quick as one for a short question. So "asks four servers" is a price only through the work and through the slowest one. The film says it with a server that waits 200 ms on purpose.
- The interactive box of the story is not made. The old figures and the analogy with the supermarket are gone from the page.

## For the drawer
- Alice is `alice-office`: worried (2) in step 1, calm (1) in step 28. White paper and a calculator lie on her desk: the cards of step 10 come from there.
- One word, one thing: "server" (a database server), "shard" (the rows of one server), "shard key", "payment number", "hash" (the number that comes out), "left" (after the division), "way" (one of the three ways), "list" (shop to server), "entry" (of the list), "line" (of the program), "queue" (of people or payments), "invoice". "Desk" only in steps 6 and 7.
- Colours: red = too much work or a wrong answer, green = equal or right, blue = the explained thing, grey = old payments.
- The picture of the film is the four servers with numbers 1 to 4, always in the same order from left to right, and the twelve cards. Draw both one time as a part. The four boxes of paper on the desk have the same numbers.
- Cards today (payment, shop): 6001 12, 6002 42, 6003 42, 6004 55, 6005 300, 6006 42, 6007 23, 6008 90, 6009 61, 6010 15, 6011 12, 6012 15. Of 3 March: 2001 42, 2002 23, 2003 55, 2004 12.
- By date: all twelve on 4, the four old ones on 1. By hash: 1: 6001, 6010, 6011, 6012. 2: 6002, 6005. 3: 6004, 6006, 6007. 4: 6003, 6008, 6009. Old: 2004 on 1, 2003 on 2, 2002 on 3, 2001 on 4. By shop: 1: 6002, 6003, 6006. 2: 6007, 6009. 3: 6001, 6005, 6011. 4: 6004, 6008, 6010, 6012. (`cards.log`, 1)
- Each console has its name in the head: "test on a laptop", "server 1, a test", "server 4, a test". The graphs of steps 2 and 28 are the real servers.
- Step 2: the disks are the story. Step 4: `one.log`, 1. Step 9: `one.log`, 3. Step 11: `load.log`, 2. Step 14: `cards.log`, 2 and 3, and `load.log`, 3. Step 15: `ask.log`, 2. Step 16 and 18: `cards.log`, 5. Step 20: `load.log`, 3. Step 21: `move.log`, 1. Step 22: `load.log`, 4. Step 23: `move.log`, 3. Step 26: `one.log`, 2 and 4.
- Step 20: the numbers of the shops on each server, 239, 255, 254, 252, are counted from the hash.
- Step 22: the old payments of shop 42 go to server 5 before its entry changes. Step 23: the look at the old place comes before the saving at the new one.
- Steps 21 and 22: the list exists only from step 21 on. Server 5 exists only from step 22 on. In step 25, its line is dashed.
- Step 23: the real servers are still by date until here. Before it, the ways by hash and by shop are only tests and cards.
- Typed commands: the two `INSERT` of step 16, and `DROP TABLE` of step 9. All others appear.
- MD5, mod, UUID and names with an underscore are never spoken.

## Check of the words
The writer read the script as a beginner and as an engineer. Then a fresh reader: 23 findings, all repaired (1 January 2027).

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18.7 in Docker, 0.7 of a processor and 700 MB for each server, 1,000 shops, 2,000,000 payments, 1 January 2027. Scripts and logs are in `brief/runs/shard-01/`: `up.sh` starts and fills the servers, `down.sh` takes all away. `Load.java` and `Ask.java` are the program.

| Fact | Log |
|---|---|
| The cards, their hash, and their servers | `cards.log`, 1 |
| 10,000 payments: by hash 2,532, 2,452, 2,479, 2,537; number alone 2,500 each; in steps of four all on server 1 | `cards.log`, 2, 3 |
| A server with number five and a division by five: 7,947 of 10,000 get another server | `cards.log`, 4 |
| One invoice, two payments: saved two times by hash, refused by shop | `cards.log`, 5; `boxes.log`, 4, 5 |
| Rows, size, 175 to 185 bytes for each payment with its indexes | `cards.log`, 7 |
| By date, 15,000 come in: days of a year, 14,998 saved, 17 wait; only today, 6,465 saved, 85,343 wait | `load.log`, 2 |
| Three ways and the list: 0, 0, 0, 100; 24.9 to 25.2; 19.8 to 30.5; 24.8 to 25.2 of 100 | `load.log`, 3 |
| A sale: small shops wait 662, 650 and 583 ms beside shop 42, and 2.1 ms when it is alone on server 5 (82 to 83 percent busy) | `load.log`, 4 |
| The ten questions: servers and the same answers in each way | `ask.log`, 1 |
| Server 3 waits 200 ms: 3 March needs 0.7 ms by date, 211 ms by hash | `ask.log`, 2 |
| Time zone: 404 payments in March, and not 407 | `ask.log`, 3 |
| The list: 243, 252, 253, 252 shops, 25.0 each | `move.log`, 1 |
| The move of 2,000,000 payments: 4 s, and equal sums for 1,000 shops | `move.log`, 2, 3 |
| A copy has the same 45,368 new payments and the same size | `one.log`, 1 |
| One server with 1, 2 and 4 processors: about 7,000, 17,000 and 27,000 payments in a second | `one.log`, 2 |
| A month of 169,864 payments: DROP TABLE 1.8 ms, DELETE 54.8 ms. In the table 29 MB, as a packed file 2.2 MB | `one.log`, 3, 4 |
| The boxes of the page, in one console | `boxes.log` |
| The lab tests with the solution: 16 of 16. Without it: 16 of 16 fail | `tests.log` |

Calculated: 20 TB : 4 = 5 TB; 20,000 : 4 = 5,000; the divisions of the hash; 4 x 20 = 80 payments; 20 TB : 200 bytes = 100 billion payments; 12.5, 1.56 and 12.8 in the quiz.

Examples: Fernpay, 20 TB, 20,000 and 8,000 payments, ten rows for each payment, all shops, amounts and dates.

## From documentation, not measured
| Fact | Source |
|---|---|
| A table for each month, its use, and the limit for UNIQUE | [PostgreSQL 18, partitioning](https://www.postgresql.org/docs/18/ddl-partitioning.html) |
| A shard key that always increases sends all new rows to the range with MaxKey | [MongoDB](https://www.mongodb.com/docs/manual/core/sharding-choose-a-shard-key/) |
| The program chooses the server; 480 shards on 32 databases; the list of changes; three days for the copy | [Notion](https://www.notion.com/blog/sharding-postgres-at-notion) |
| Shops are moved between databases, and their number alone is not a good measure. A shop is copied first, stops for a short time, and then its entry changes; the table of the places is in a database of its own | [Shopify](https://shopify.engineering/mysql-database-shard-balancing-terabyte-scale) |
| Cells: 10 cells, 90 percent of the requests feel nothing | [AWS](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_use_bulkhead.html) |

## To run
- The move of shop 42 to server 5, and payments that change during a move, and a change of the list while programs run.
- Servers on real computers with a network between them, a proxy, Citus and MongoDB.
- The voice of the film and of the diagram. The page has the sound of the older diagram with 4 steps, and the new one has 8.

## Added to the lab
`labs/env/postgres-shards.yml` and `labs/env/postgres-shards/setup.sql`: four servers that do not know each other, for the boxes of the page.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| database server, table, row | known from found-01 and sql-01, one sentence | 2 | 1 |
| copy of a server | known from repl-01 | 4, 25 | 1 |
| scale up and scale out | known from found-05 | 3, 26 | 8 |
| partition key, here "shard key" | known from model-02 | 5 | 2 |
| range question | known from model-01 | 9 | 3 |
| access pattern, here "the questions of the app" | known from model-02 | 17 | 5 |
| UNIQUE, here "the rule for the invoice" | known from sql-02 | 16, 18 | 4, 5 |
| shard | new | 5 | 2 |
| the program chooses the server | new | 8 | 2 |
| split by range | new | 9, 10 | 3 |
| hash function | new here, one step | 12 | 4 |
| what is left after a division (mod) | new here, one step | 13 | 4 |
| split by hash | new | 13, 14, 15 | 4 |
| split by customer | new | 18 | 5 |
| hard after each split | new, named for txn-07 and shard-04 | 19 | 5 |
| equal number is not equal work (skew) | new | 20 | 6 |
| list: shop to server | new | 21 | 6 |
| large customer alone (cell) | new; the word "cell" is only on the page | 22 | 6 |
| move of the old rows | new, the full topic is in shard-03 | 23 | 7 |
| a table for each month (partitioning) | new here in short | 9, 26 | 8 |
