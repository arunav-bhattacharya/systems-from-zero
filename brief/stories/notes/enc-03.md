# Notes: enc-03 "Old and new programs on the same data"

Film: "The telephone number that goes away", 28 steps. Page: `brief/gen/enc03.py`, 7 parts. Person: Edith. Developer: Olivia.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- Edith does not change her language. She makes the letters larger on Tuesday, and normal again on Thursday. This is more natural for her, and it gives two losses in four days. The document has `lang`, `text` and `phone`.
- Why it takes days: the settings page belongs to another team, with its release ten days later. The six copies of one program are the second reason, and they need 18 minutes.
- The count is with three old copies of six, and not five of six: 1/2, 1/4, 1/32 is easy for the head. A careful team stops in the middle for a day, so five changes in this time are possible.
- The harder change is not dollars to cents. The phone gets a column of its own: the same row, the same number, and a real reason (no program that writes the document can hurt it). Dollars to cents stays in the lab (euros), in "worked" and as the trap "another meaning".
- Fernpay has 500,000 customers, as in store-07, and not ten million. So the filling has 100 parts: 10 s of pauses and 2.4 s of work. A table with ten million customers is a test of its own.
- One command for all rows is a small trap with 500,000 customers (a save waits 0.3 to 0.5 s) and a large one with ten million (19 s). The film uses the large one and names it.
- "Count the empty ones" is not enough. Measured: with a filling that came too early, 0 are empty and 1 is different. So the count is for different places.
- ALTER waits for 7 s, and not for 8: it comes one second after the report. It is in step one of the change, where it happens, and not at the end.
- The comparison is the bridge (steps 12 to 14). The typewriters are only the panel of the opening.
- The quick way back ends when the program stops the write into the old place, and not at the delete. Measured with customer 43.
- "Numbered migration" is not in the film. The page explains the word migration in one sentence.
- The interactive box of the story is not made. `CopiesDemo` does the same in the terminal.
- New programs in `labs/flow/src/demo`: `SaveDemo`, `CopiesDemo`, `SwitchDemo` (Java), `SaveDemo` and `CopiesDemo` also in Kotlin. `RolloutDemo` stays, and no page uses it now.

## For the drawer
- Edith is `cu5-window`. The panel: two typewriters, one letter, and the line with the number is missing. In step 28 the same letter, with one changed word.
- One word, one thing: "program" = old or new. "Copy" = one of the six running copies. "Place" = where the phone stands (document or column). "Switch" = the feature flag. "Line" = only the people who wait at the lock. "Part" = 5,000 customers.
- Colours: grey = old copy, blue = new copy, red = a lost or old number, green = the number is there. The document is a card with fields, the column is a cell of the table.
- The row of Edith is the picture of the film: steps 2, 4, 5, 8, 11, 14, 15, 18, 19, 24, 25. Draw it one time as a part.
- Steps 15, 18, 19 and 24 show the same three customers. Copy the values from `film.log`, part 7, 8 and 10: 42 Edith (960142), 43 (none, then 960777, then 960888), 44 (960144). In step 20, customer 44 gets 960666, in a test table.
- Step 3: the four rows are in `film.log`, part 1.
- Step 7: the square has 100 phones: 50, 25 and 3 are left. The dice is a picture for "by chance".
- Step 16: the bars of the seconds are in `film.log`, part 5: the log starts two seconds before the report. On the clock of the picture (0 = start of the report), its seconds 1 to 13 are -2 to 10: 87, 107, 110, then 9 (ALTER comes), 0 from 2 to 7, 829 at 8, because all waiting readers come at once, then 107 and 110.
- Step 17: ALTER asks at 1 and gives up at 3. The measured reader came at 2 and waited for 1.0 s. "Two seconds at most" is calculated for a reader just behind ALTER.
- Step 21: the number without its zero is an invented fault. Mark it as an example.
- Step 22: the first run of SwitchDemo in `demos.log` (on: 0.4 to 4.3 s, off: 0.1 to 4.0 s).
- Step 23: no logo and no faces. Only servers, a switch and a clock. The source stands on the screen.
- Typed commands: step 5 `SaveDemo`, step 8 the UPDATE, step 15 the ALTER, step 17 `SET lock_timeout`. All others appear.
- "ALTER" is spoken as the word "alter". jsonb, lock_timeout and the names of the fields are never spoken.

## Check of the words
Fresh reader: 32 findings, 32 repaired (1 January 2027).

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18.7 in Docker with 1 GB of memory and 4 processors, 1 January 2027. Scripts and logs are in `brief/runs/enc-03/`.

| Fact | Log |
|---|---|
| The document of Edith before and after: old, tree, one field; and two at the same moment | `demos.log`, SaveDemo |
| 3 of 6 old: 50.4%, 74.7%, 96.6% of 10,000 numbers are gone after 1, 2, 5 changes. 5 of 6 new: 17.1%, 59.5% after 1 and 5. Repaired: 0.0% | `demos.log`, CopiesDemo |
| The switch: six copies, a question every 5 s, three runs: all on after 3.6 to 4.6 s, all off after 4.0 to 4.5 s. In the box: 4.4 s and 4.0 s | `demos.log`, `boxes.log` |
| The history of Edith | `film.log`, 1 |
| `jsonb_set` with NULL gives NULL | `film.log`, 2 |
| All in one night: the old copy finds nothing, and the new one does not see 960777. A new name: error 42703 | `film.log`, 3 |
| ALTER with 500,000 rows, 50 MB: empty column, fixed value and drop 0.6 to 1.5 ms, same file. A time for each row 300 to 358 ms, another type 333 to 438 ms, new file | `film.log`, 4 |
| Report of 8 s: ALTER 7.0 s, reader 6.0 s, three runs. 100 readers in a second: 0 for six full seconds | `film.log`, 5 |
| Limit of 2 s: ALTER gives up after 2.0 s, the reader waits 1.0 s. The next try: 3 to 6 ms | `film.log`, 6 |
| The five steps for the customers 42, 43 and 44; the filling that came too early: 0 empty, 1 different | `film.log`, 7 and 10 |
| One command: 0.55 to 0.60 s, slowest save 335 to 499 ms. 100 parts: 12.3 to 12.4 s, slowest save 11 to 33 ms. No filling: 11 ms | `film.log`, 8 |
| Ten million customers, 1,002 MB: 21.0 s, and a save after 2 s waits 19.1 s | `extra.log` |
| ALTER and the filling in one transaction: a reader waits 1.7 to 1.8 s (with one second of sleep in it) | `extra.log` |
| NOT NULL with 5 million rows: SET NOT NULL 182 ms; NOT VALID 0.3 ms, VALIDATE 105 ms | `extra.log` |
| Another meaning in the same column: 40.00 euros becomes 40 cents | `extra.log` |
| The lost numbers come back from the table of changes, and a number that a person took out stays out | `worked.log` |
| The SQL of the worked example runs; `jsonb_set` with NULL is refused by `NOT NULL` | `worked.log` |
| The boxes of the page, in one console | `boxes.log` |
| The lab tests with the solution: 12 of 12. Without it: 12 of 12 fail | `tests.log` |

Calculated: 1/2, 1/4, 1/32; 6 x 3 = 18 minutes; 500,000 / 5,000 = 100 parts; 100 x 0.1 s = 10 s; 8 - 1 = 7 s.

Examples: the names, the phone numbers (01632 960 is a range for films), the days, the 3 minutes for a copy, the 5 seconds for the question.

## From documentation, not measured
| Fact | Source |
|---|---|
| Knight Capital: see the table below | [SEC, release 34-70694](https://www.sec.gov/files/litigation/admin/2013/34-70694.pdf) |
| Which ALTER writes the full table; the locks; NOT VALID and VALIDATE | [PostgreSQL 18, ALTER TABLE](https://www.postgresql.org/docs/18/sql-altertable.html) |
| Four steps of Stripe | [Stripe, online migrations](https://stripe.com/blog/online-migrations) |
| Jackson 3: the check for unknown fields is off from the start | [Jackson, migration to version 3](https://github.com/FasterXML/jackson/blob/main/jackson3/MIGRATING_TO_JACKSON_3.md) |

The order of the SEC, text read: "Order instituting administrative and cease-and-desist proceedings ... In the matter of Knight Capital Americas LLC", Securities Exchange Act of 1934, Release No. 70694 (file 34-70694), 16 October 2013, File No. 3-15570.

| Fact | Paragraph |
|---|---|
| 1 August 2012; 212 orders; millions of orders sent; 4 million trades; 45 minutes; more than 460 million dollars | 1, 17 |
| A flag that was used for Power Peg got a new use; the old code was still there | 13 |
| Power Peg not used since 2003; the counter moved in 2005 with no new test | 14 |
| One of eight servers did not get the new code, and no second person looked | 15 |
| Seven servers worked correctly, and the eighth started the old code | 16 |
| 97 emails before the market opened, and nobody acted on them (only on the page) | 19 |

## To run
- The voice of the film and of the diagram. The page has the sound of the older diagram with 5 steps, and the new one has 7.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| document in a column (jsonb) | known from sql-09 | 2 | 1 |
| old program reads new data, new program reads old data | known from enc-02 | 7 | 2 |
| load balancer | known from net-12 | 6 | 2 |
| lock | known from os-05 | 16 | 5 |
| transaction | known from sql-10 | 16 (only as "keeps its lock to the end") | 5 |
| lost update | only shown, with no name. The page names it, txn-02 builds it up | 9 | 3 |
| full record written back | new | 4, 5 | 1 |
| release; two versions at the same time (rolling update) | new | 6, 7 | 2 |
| change only your field | new | 8 | 3 |
| keep what you do not know (tree) | new | 10 | 3 |
| expand and contract | new | 11 to 14, 25 | 4, 7 |
| entry in the catalog, or the full table again | new | 15 | 4 |
| line behind a waiting ALTER, lock_timeout | new, goes on in txn-05 | 16, 17 | 5 |
| write both places | new | 18 | 6 |
| old rows get the new value (backfill) | new | 19, 20 | 6 |
| feature flag | new | 21, 22 | 7 |
| one meaning for each name | new | 23 | 7 |
