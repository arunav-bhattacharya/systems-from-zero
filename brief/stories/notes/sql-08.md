# Notes: sql-08 "Pages of a long list"

Film: "The payment that is on no page", 22 steps. Page: `brief/gen/sql08.py`, 7 parts. Person: Miriam. Developer: Emma.

## What changed against the story
- New database `lists` (`labs/env/postgres/lists.sql`): 60 payments of one person, and 1,000,000 payments of 2,500 shops.
- The analogy is a line at a bakery, and not a printed list: a person who goes home is exactly the row that leaves. The green hat is the cursor.
- The fault (a lost row) comes before the cost. The opening does not say that the pages are slow, because 60 payments are never slow.
- The pharmacy (41) and the doctor (40) have the same second. So the same two rows show why the time alone is not enough.
- "Each page is as quick as page 1" is measured: 0.04 and 0.08 ms. Page 5,000 with OFFSET: 11 ms.

## For the drawer
- Colours: clay = a lost row, rows that are read and thrown away. Green = the doctor is there, the cursor. Blue = a row that the voice explains.
- The doctor is one card with the same look in steps 2, 6, 7, 8, 9, 10 and 22. The cut between two pages is one dashed line.
- Times of steps 12, 15 and 18 each have one scale of their own.
- Typed commands: 9.3 (the query with the cursor). All others appear.
- Miriam is `cu18`. The helper of the bakery is `cu9`, the person who goes home `cu12`, the jumped person `cu7`, the green hat `cu16`.

## Measured
In the cloud: Linux x86_64, PostgreSQL 18 in Docker, 31 December 2026. Scripts and logs are in `brief/runs/sql-08/`.

| Fact | Log |
|---|---|
| Rows 19 to 21: 42, 41, 40. Page 1 is 60 to 41 | `film.log`, small list |
| Without 55, page 2 starts at 39, and 40 is row 20 | `film.log`, small list |
| With 61, page 2 starts at 41 | `film.log`, small list |
| Cursor (time, 41): 40, 39, 38. Time alone: 39, 38, 37 | `film.log`, small list |
| OFFSET 0, 980, 99980: 20, 1,000, 100,000 rows; 0.039, 0.209, 11.033 ms (third runs) | `film.log`, large list |
| Cursor for page 5,000: 20 rows, 4 blocks, 0.076 to 0.107 ms. OFFSET: 387 blocks | `film.log`, cursor |
| Three largest: window 610 to 646 ms (first run 3.6 s), with index 133 to 152 ms; LATERAL with index 15 to 27 ms; with no index 590 ms for 20 shops | `film.log`, shops |
| The psql boxes of the page, in one console | `boxes.log` |
| The 6 lab tests with the solution | `tests.log` |

## From documentation, not measured
| Fact | Source |
|---|---|
| Skipped rows are computed in the server | PostgreSQL 18, LIMIT and OFFSET |
| Row comparison from left to right | PostgreSQL 18, row constructor comparison |
| The OR form was only a filter | Measured earlier on a Mac (`brief/retrofit/sql-08.md`) |
| 70 seconds for 2,500 shops with no index | Calculated: 2,500 x 28 ms |

## To run
Nothing is left.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| ORDER BY | known from sql-01 | 5 | 2 |
| LIMIT and OFFSET | new | 5 | 2 |
| a list that moves | new | 6, 7 | 2 |
| cursor (keyset) | new | 8, 9 | 3 |
| unique order | known from sql-07 | 10 | 3 |
| rows that are read and thrown away | new | 11, 12, 13 | 4 |
| index as a sorted list | new | 14, 15 | 5 |
| top rows for each shop (LATERAL) | new | 17, 18 | 6 |
| EXPLAIN | known from sql-05 | 12 | 4 |

## Film
- Files: `scenes0.js` (opening: a list with fixed places, one row leaves), `scenes1.js` (2 to 10), `scenes2.js` (11 to 16), `scenes3.js` (17 to 22), `parts.js` (helpers `KIT.tl`; `t.row` is a row, `t.pl` its place, `t.hat` the green hat), `signs.txt` (49 signs).
- A fresh helper looked at all slides: 12 points, all repaired but one (step 19 begins with two empty cards). The phone shows only complete pages, the cure is drawn in step 4, and the bars have one true scale.
- Miriam is `cu18` (`cu5-waiting`), the helper of the bakery `cu9`, the person with the green hat `cu16`.

## Check
2026-12-31, on the Mac: all slides again with the real word times. The record is closed.
