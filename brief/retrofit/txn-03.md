# txn-03 Write skew and phantoms: when there is no row to lock (format 2)

Generator: `brief/gen/txn03.py`. Record: `content/lessons/txn-03.json`. Old record (format 1): book voice, an opening
and a closing, 5 sections, a 7-frame stepper, one aside, flashcards.

## What changed

- 5 parts, 1,705 words of prose (294, 312, 330, 366, 403). Each part starts with the action or the answer and ends
  with one "Next action:" line. Same five subjects in the same order; the part of the video `phantoms` stays at index 1.
- Section titles kept, with the contraction out ("does not exist yet"). Part 4 now starts "Lock the search itself".
- New keys: `format`, `before` (txn-01, txn-02), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the aside ("Why not lock the whole table?"), `compare`
  (PostgreSQL and MySQL FOR UPDATE: part 4 and its figure carry it).
- Try box 3 is new in its first half: the race with a lock on the row of room 4 (materializing the conflict). The old
  box had only the constraint. The optional MySQL step of box 5 is out; its result is in the text, from my own run.
- Worked example: the refund race on payment 5, SQL only (the old Kotlin service method was never run; out).
- Minutes: 65, an estimate: 1,705 words at 130 a minute (13), try boxes (25), lab 5 steps (15), quiz 5, drill 5,
  video `phantoms` 4. Total 67, rounded to 65.
- No lab code, test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Write skew | Each doctor counts 2 and writes a different row, so both leave | Sequence | Q4: two transactions and the table talk in turns; the order (both count, then both write) is the bug. Q1-Q3 no: one number, no anatomy, one version |
| 2 Phantoms | FOR UPDATE locks what the check finds, and a free slot finds nothing | Compare | Q3: the same check with FOR UPDATE in two versions (rows found, no row found); the drawing shows two locks and a wait, or nothing to lock |
| 3 Parent row or constraint | The second insert waits for the open booking, then fails with 23P01 | Sequence | Q4: booker A, the table and booker B in turns; the order (insert, wait, commit, error) matters |
| 4 Predicate and next-key locks | The empty check locks the 14:00 entry and the gap before it, where 13:30 lands | Anatomy | Q2: one piece of data (the index `room_time`) and its parts (entries and gaps), with what A holds. Q6 not reached |
| 5 Serializable | At Serializable, PostgreSQL lets both run and aborts one at commit, and MySQL makes them wait | Compare | Q3: the same race in two databases; the drawing shows where the wait arrows are and which step fails. The ladder of fixes is a table in the text, not a figure |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs txn-03`: 0 problems after two fixes
(OFFCENTRE on figure 2 wide and figure 4 phone). Light and dark pictures looked at, wide and phone.

## Measured facts

All runs on the test Mac: Apple M2 Max (`sysctl -n machdep.cpu.brand_string`), Docker 29.5.3, PostgreSQL 18.6 (image
`postgres:18`), MySQL 8.4.13 (image `mysql:8.4`). PostgreSQL ran as compose project `txn-03` on port 55403, MySQL as
`txn-03m` on port 55413 (override files in the scratch folder), both removed with `down -v`. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-03/run/`. Each try box was run one time as the text gives it,
two or three sessions driven by `sess.py` with about 1.2 s between statements.

| Fact in the text | Result | Run |
|---|---|---|
| Box 1 block 1: both counts 2, `UPDATE 1` at once, both commit, Lind f and Okafor f | as in the text | b0.out |
| Box 1 block 2: B waits, returns Lind alone; last SELECT Lind t, Okafor f | as in the text; `Time: 3207.837 ms` (the wait of the harness, not a claim) | b0.out |
| The same write skew at Read Committed; the doctors at Serializable get 40001 | both, as in the text | bx.out |
| Box 2: both checks `(0 rows)`, no wait, both commit, bookings 1-3 | as in the text | b1.out |
| Box 3 block 1: B waits at the row of room 4, then counts 1 | as in the text | b2.out |
| Box 3 block 2: B waits, then 23P01 with the DETAIL line; 16:00 and room 7 insert | as in the text | b2.out |
| `UNIQUE (room_id, during WITHOUT OVERLAPS)` refuses the overlap with 23P01, allows back to back | as in the text | wo.out |
| `btree_gist` is installed in database `course` | version 1.8 | wo.out |
| Box 4 (MySQL): `Empty set`, the 4 rows of `data_locks`, error 1205 after 5 s, 15:30 and room 7 insert at once | identical to the old output | b3.out |
| MySQL Read Committed: the 13:30 insert goes in at once | as in the text | b3b.out |
| MySQL Serializable race: B error 1213 (40001), A's insert after 2.20 s | as in the text | b3b.out |
| Box 5: B's COMMIT 40001 with DETAIL and HINT; retry counts 1 | as in the text | b4.out |
| False alarm: room 4 and room 7 at Serializable, B gets 40001 | as in the text | b4.out |
| Worked: refundable 30000 in both, 68000 after both commit; with the lock 18000, then 43000 | as in the text (rows deleted after) | bw.out |
| Payment 5 is 48000 with refunds 12000 and 6000 | course database | psql |
| Lab: solution 12 of 12 pass; stubs 4 of 12 fail | `./gradlew :sql:solutionTest --tests 'sfz.txn.l03.*'`: BUILD SUCCESSFUL, 12 PASSED; `:sql:test`: 12 completed, 4 failed | sol03.out, stub03.out |
| Hint 2: `SERIALIZABLE` as the only change in `off_call.sql` and `book_room.sql`: their tests pass | 12 completed, 2 failed (the two `no_overlap` tests); files restored after | ser03.out |

Facts from sources read in this session (no run):

| Fact in the text | Source |
|---|---|
| Next-key lock is a record lock plus a gap lock on the gap before; a gap lock only stops inserts; insert intention lock; RR uses next-key locks; RC disables gap locks for searches and index scans | MySQL 8.4 docs, innodb-locking |
| InnoDB Serializable turns plain SELECT into SELECT ... FOR SHARE when autocommit is off; a unique search on a unique index locks only the entry (Go deeper) | MySQL 8.4 docs, innodb-transaction-isolation-levels |
| SIREAD locks never block; a sequential scan takes a relation-level predicate lock; advice: READ ONLY and index scans; fine locks become coarser to save memory, more failures; `max_pred_locks_*` (Go deeper) | PostgreSQL 18 docs, transaction-iso |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| Oracle SERIALIZABLE is snapshot isolation, so write skew and phantoms get through; Oracle has no exclusion constraint | No run and no source read in this session |
| Two-phase locking with predicate locks is serializable | Textbook fact, no source read; the definition of a predicate lock stays |
| A slot table "for the next six months" | Detail with no source; slot tables stay as advice in Go deeper |
| The course `payment_uid` has a UNIQUE, `merchant_fee_schedules` uses `WITHOUT OVERLAPS` | Not checked; `WITHOUT OVERLAPS` itself was run |
| Old Go deeper: Berenson 1995 (A5B), Adya G2 and G2-item, Hermitage, Ports and Grittner, Fekete read-only anomaly, DDIA chapter 8 | No source read in this session |
| The Kotlin `refund` method and the `serializable` retry call of the worked example | Not run |
| One gift card spent twice (list of phantom shapes) | Cut to 3 items |
| Basics: what a database, a transaction, an index, a SQLSTATE are | The reader is an experienced backend engineer |

## Analogy

The paper booking sheet of a meeting room at the front desk: a hand on each line in the way is a row lock, an empty
line has nothing to hold, and the one pen of the sheet is the lock on the parent row. It reuses two pictures of rule
7: "a lock is a hold on one row" and "one pen as a lock" (two cashiers, one paper tally). It is the daily scene
nearest to the topic: the lesson itself books a meeting room.

## Spoken lines of the old video

Video `phantoms` (`web/video/phantoms.vtt`, part 1). No spoken line is wrong against the new text, and no line names a
key or a date. One difference: the video uses "a very literal guard" (lines 31-41) as its picture, and the lesson now
uses the pen of the booking sheet. The owner decides if the picture must match.

## Checks

- `python3 site/validate.py content/lessons/txn-03.json`: 0 errors, 1 warning (the info line of lessoncheck).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs txn-03 <scratch>`: 0 problems.
- Lab solution tests: 12 of 12 pass.

## Not tested

- The try boxes in interactive terminals: the runs fed psql and mysql by pipes. The mysql client then prints
  `ERROR 1205 (HY000) at line 3:`; the text gives the error number and the message only.
- The page in the site build (not run, as the task says).
