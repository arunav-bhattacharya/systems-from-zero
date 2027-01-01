# Notes: sql-09 "One safe step in the database"

Film: "One coffee, two payments", 21 steps. Page: `brief/gen/sql09.py`, 6 parts. Person: Daniel. Developer: Max.
The words and the pictures are ready (drawn on the Mac, 31 December 2026).

## What changed against the story
- New database `messages` (`labs/env/postgres/messages.sql`): a table with no rule, a table with a primary key, one million documents, and a small table of totals.
- The gap is measured with two real consoles (`film.sh`), and not only told: both look at 0.0 and 0.1 seconds, both write at 0.3 and 0.4.
- `MERGE` comes last, as a tool for one job. The run shows that two workers with `MERGE` can get an error.
- The status is "open, then paid". The lab uses `pending` and `captured`, and its text explains them.

## For the drawer
- Pair: `daniel-phone`. Daniel sits with his phone and his coffee. Max is the developer, with his screen.
- Analogy (steps 3 and 4): two doormen, two doors, one list. Show the list empty at both looks, and then two lines with 77.
- Colours: clay = the second row, and the moment of the wrong writing. Green = the one row that is right, `INSERT 0 1`, and `INSERT 0 0` as a calm "nothing to do". Blue = the row or the word that the voice explains.
- The message 77 is one card with the same look in all steps. The table is one place on the screen in steps 8 to 13, so that the eye sees: two rows, and then one.
- Steps 9 and 12 are time lines with one true scale each (0.0 to 0.5 seconds, and 0 to 1.5 seconds).
- Bars of the index (step 7): 13,794 and 507 blocks, one true scale.
- Typed command: step 11, `INSERT ... ON CONFLICT (uid) DO NOTHING`. All others appear.

## Measured
In the cloud: Linux x86_64, PostgreSQL 18 in Docker, 31 December 2026. Scripts and logs are in `brief/runs/sql-09/`.

| Fact | Log |
|---|---|
| The arrows, text against number, blocks and times with and without GIN, sizes 68 and 108 MB | `film.log` |
| Two workers: two rows, 900 cents. With `ON CONFLICT`: one row, and worker B waited 1 second | `film.log` |
| open, paid, late open: `INSERT 0 1`, `INSERT 0 1`, `INSERT 0 0` | `film.log`, only forward |
| The update with no condition: a late "open" turns "paid" back to "open" | `back.log` (on the Mac, PostgreSQL 18.7) |
| `MERGE 3`: update, delete, insert. Two workers: `MERGE 1`, and then `duplicate key` | `film.log` |
| The psql boxes of the page (box 3 and the end of box 4 need two consoles, see `film.sh`) | `boxes.log` |
| The 8 lab tests with the solution | `tests.log` |

## From documentation, not measured
| Fact | Source |
|---|---|
| After a `ROLLBACK` of the first worker, the second one inserts the row | PostgreSQL 18, INSERT and Read Committed |
| `RETURNING old, new` | PostgreSQL 18, INSERT |
| One statement cannot change a row two times with `DO UPDATE` | PostgreSQL 18, INSERT |
| Stripe can send an event more than one time | Stripe, webhooks |

## To run
Nothing is left.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| document (`jsonb`), arrows | new | 5, 6 | 2 |
| GIN index | new | 7 | 2 |
| gap between look and write (race condition) | new | 8, 9, 10 | 3 |
| unique rule | known from sql-02 | 11 | 4 |
| ON CONFLICT DO NOTHING | new | 11, 12, 13 | 4 |
| DO UPDATE, only forward | new | 14, 15 | 5 |
| MERGE | new | 16 to 18 | 6 |
| primary key | known from sql-02 | 11 | 4 |
| transaction (only one sentence, the lesson txn-01 builds it up) | reminder | 12 | 3, 4 |

A fresh reader found 12 points in the words, and all are repaired.

## Film
- Files: `scenes0.js` (opening: one shelf place for 77, two cups), `scenes1.js` (2 to 7), `scenes2.js` (8 to 15), `scenes3.js` (16 to 21), `parts.js` (terminal, message 77, table, door, line of time), `signs.txt` (48 signs).
- A fresh helper looked at all slides: 15 points, all repaired. The largest: the simple update of step 15 was never run (now `back.sh`), blocks came from memory and not from the disk, and `->` must show its two signs.
- Drawn before the voice, with estimated word times. After `voice time`: `check empty scan`, all slides again, then `record`.

## Check
2026-12-31, on the Mac: all slides again with the real word times. The record is closed.
