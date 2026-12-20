# derive-04 Constraints without coordination: timeliness and integrity (format 2)

Generator: `brief/gen/derive04.py`. Record: `content/lessons/derive-04.json`. No stage (the task said to leave it out).
Old record (format 1): 4 sections, opening, closing, aside, stepper, flashcards, about 2,750 words of prose.

## What changed

- 5 parts, 1,862 words of prose (346, 351, 383, 389, about 393). Each part starts with the action or the answer and
  ends with one "Next action:" line.
- The old section 1 had two concepts (one decider; partition by the handle). It is now parts 1 and 2. Part 1 (index 0)
  keeps the subject of the video `unique-log`: one decider per handle.
- New: a psql box (part 1) that shows the check-then-insert race and the unique index on PostgreSQL 18.7. The warmup now
  asks about that measured result.
- Removed: `opening`, `closing`, `aside`, `flashcards`, the stepper, the code `compare` (Kafka producer code that no lab
  compiles).
- The incident box has 5 incidents (old: 6) and the rules box 5 rules (old: 7): lists of five at most.
- Lab task: same files and 19 tests, 5 steps, 3 hints. The drill answer is read from the reference `Claims.kt`.
- No lab code, test or solution changed.
- Minutes: 65, an estimate: prose 14.3, try boxes 18, lab 15, quiz 5, drill 5, video 5.8. Rounded to 65.

## Analogy

The coat rail of the lesson on keys and partitions (msg-05, msg-08), with a notebook on each hook and one clerk for each
hook: that picture already means "the key picks the partition, one clerk reads it in order", which is the idea of this
lesson. It names the booking sheet of the lesson on phantoms (txn-03) for the race on an empty line, the same idea as
there. The old theatre box office was a new picture for an idea that the course already has a picture for.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 One decider | Two servers each find no @ana row and insert | Sequence | Q4: two servers and the table talk in turns, and the order (two SELECTs before two INSERTs) is the bug. Q1 to Q3 no |
| 2 Split the log | More partitions cut the p99 wait of a claim | Chart (bars) | Q1: five p99 waits to compare (1 to 16 partitions) |
| 3 Logged request | Processor 3 drops the replayed credit by its ID | Sequence | Q4: client, processor 1 and processor 3 in turns; the order request, debit, credit, crash, second credit matters. The money totals went to part 4 so that Q1 does not come first here |
| 4 Timeliness and integrity | Only the logged request with IDs keeps 4,000.00 | Chart (bars) | Q1: four money totals of four designs against the start total (dashed mark in the wide drawing; the phone drawing leaves the mark out because the kit draws it through the row labels) |
| 5 Check late | A merge keeps the shop rule and breaks the balance | Compare | Q3: the same merge of two regions in two versions; the drawing shows the merged state that stays valid and the one that goes below zero. The table of rules is a Markdown table in the body |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs derive-04`: 0 problems. Light and dark, wide
and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

| Fact in the text | Result | Command |
|---|---|---|
| Check-then-insert race: 0 rows for each SELECT, 2 rows for `ana`, no error | As in the text | psql box of part 1, PostgreSQL 18.7 (`postgres:18`), `docker compose -p derive-04 -f env/postgres.yml -f port.yml` on port 56560, two sessions fed in the order of the box |
| With the unique index, the second INSERT waits, then `duplicate key value violates unique constraint "handles_name"`, `DETAIL:  Key (name)=(ana) already exists.` | As in the text; it waited until session 1 committed | same |
| Claims demo table (231/31, 200/0, 1137/937, p99 5,785 / 4,417 / 3,475 / 2,274 / 1,955) | Same output in 3 runs (fixed seed) | `./gradlew :sim:demo -Pmain=sfz.derive.l04.demo.ClaimsDemoKt --console=plain -q` |
| Transfers demo (1,045,600; 29, 183, 279; 905,600 and 122; 847,400 with 25 crashes and 985 credits for 787; 400,000 with 22 crashes and 854 credits for 764) | As in the text | `./gradlew :sim:demo -Pmain=sfz.derive.l04.demo.TransfersDemoKt --console=plain -q` |
| `ana` hash 96,724, partition 0 of 4; `w-03` partition 1, `w-12` partition 3 | Java `String.hashCode` and `floorMod`, computed in Python | shell |
| Reference answer: 19 tests pass | ClaimsTest 10, TransfersTest 9, 0 failures | `./gradlew -q :sim:solutionTest --tests 'sfz.derive.l04.*'` |
| Stubs: 19 tests, 18 fail | `19 tests completed, 18 failed` | `./gradlew -q :sim:test --tests 'sfz.derive.l04.*'` |

The `derive-04` compose project was removed with `down -v`.

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| Invariant confluence; Table 2 rows (check on one row, foreign key insert yes and delete no, user-chosen uniqueness no, counter decrement under a floor no) | Bailis et al., VLDB 2014, arXiv 1402.2237, section 5 and Table 2 (`pdftotext`) |
| Over 12.7 million TPC-C New-Order transactions a second on 200 servers, 25-fold over prior results | same paper, abstract and section 6 |
| Feral: 64 concurrent requests, 100 rounds; 6,300 duplicates with no validation; 70 with validation and two processes; none with a unique index | Bailis et al., SIGMOD 2015, section 4.1 and appendix C.2 (`pdftotext`) |
| "memories, guesses and apologies"; "Don't overbook the airplane by more than 15%" | Helland and Campbell, CIDR 2009 (`pdftotext`) |
| Online Event Processing, CACM vol. 62 no. 5, May 2019 | the PDF from the author's site |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| Unbundling lab: stale reads fell from 331 in 1,000 to none | A number of another lesson, not run in this session |
| Feral: 67 apps, 1.80 validations, 0.13 transactions, 0.01 locks per model; "up to a little under 700" | True in the paper (read), cut for length |
| A bank lets an account go below zero and charges a fee; a shop sells its last kettle two times | Cut for length; no source needed for the airline line, which Helland gives |
| The payout file of 1,208.40 against 1,200.40 | Made-up numbers with no run |
| DDIA 2nd edition chapter 13 discusses these designs | Not read in this session |

## Spoken lines of the old video that the new text does not support

Video `unique-log` (`videos/captions/UniqueLog.vtt`). No line is wrong about a fact; each number (5,785; 2,274; 937; 31;
the hash 96,724; the partitions of `u-17`, `u-43`, `leo` with 4 partitions) agrees with the runs.

1. The theatre box office lines ("A theatre box office has this problem every night", the clerk, seat F12, "two clerks,
   each with a copy of Friday's chart"): the new analogy is the coat rail with a notebook on each hook.
2. "On Saturday a friend sends 20.00 to @ana for concert tickets": the story is not in the new text.
3. "Handles live in a database, a program that keeps records as rows in a table": not wrong; the text no longer explains basics.

## Checks

- `python3 site/validate.py content/lessons/derive-04.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs derive-04 <scratch>`: 0 problems.

## Not tested

- Lab step 5 (delete the credit check and see which tests fail): not run, because it needs an edit of the solution.
- The counts "10 pass" and "9 pass" after steps 2 and 4 come from the test classes (10 and 9 tests), not from a half-done stub.
- The page in the site build.
