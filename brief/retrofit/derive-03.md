# derive-03 The end-to-end argument: idempotence from client to storage (format 2)

Generator: `brief/gen/derive03.py`. Record: `content/lessons/derive-03.json`. No stage. Old record (format 1): 5
sections of 420 to 650 words, opening, closing, aside, stepper, flashcards.

## What changed

- 5 parts, 1,727 words of prose (325, 328, 355, 366, 353). Same order and subjects as the old sections. Part 3
  (index 2) keeps the subject of the video `end-to-end`: each layer's guard stops at its own edge, 103, 78, 47, 0.
- One running example: 45.00 from `acc-01` to `acc-02`, phone, API server, Kafka, consumer, PostgreSQL ledger.
- New measured facts: the concurrent wait at the unique index (1.09 to 1.12 s, three runs); the check-then-act race
  without a key (2 rows in each of three runs); the size of an id table (76 bytes for each `uuidv7()` id, index 31.6;
  random UUID index 39.3 to 39.9); insert of 1 million ids (1.51 to 1.61 s v7, 2.47 to 2.61 s random).
- New: `before` (dist-01, msg-10, cache-08), `analogy`, `in_your_world`, `mistake`. Removed: opening, closing, aside,
  stepper, flashcards.
- Lab: same files, same 12 tests, 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 60, an estimate: 1,727 words at 130 a minute (13.3), try boxes (18), lab 5 steps (15), quiz 5, drill 4,
  video 4.8. Total 60.1, rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A retry moves money twice | A lost answer turns one tap into two rows | Sequence | Q4: phone, server and ledger in turns; the order (row, lost answer, retry, second row) is the claim |
| 2 End-to-end argument | Only the check at the ends covers each fault | Compare | Q3: the same file transfer in two versions; the drawing shows the range of the check (one place, or all five). Q1, Q2 no |
| 3 Exactly-once stops at each edge (video) | 47 duplicates pass each guard below the ledger | Chart (bars) | Q1: four counts to compare. The accent is on 47, the count that the text explains |
| 4 One id to a unique key | One id rides each hop to the unique key | Sequence | Q4: phone, server, consumer and ledger; the order (insert, crash, redelivery, UPDATE 0) matters |
| 5 What the id costs | A 24-hour memory still lets 9 retries through | Chart (bars) | Q1: four windows and their duplicates. Accent on 24 hours, the window of Stripe |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs derive-03`: 0 problems. Light and dark,
wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-derive-01/` (`d03-*`, `con*`, `chk*`, `ids-out.txt`).

| Fact in the text | Result | Command |
|---|---|---|
| RetryDemo: 2 records, 2 rows, 910.00; then 2 records, 1 row, 955.00 | as in the text | `./gradlew -q :sim:demo -Pmain=sfz.derive.l03.demo.RetryDemoKt` |
| 103 / 78 / 47 / 0 duplicates, 53,025.23 extra; seed 7: 100 / 76 / 52 / 0, 50,480.96 | as in the text | `...DuplicatesDemoKt`, and `-Pargs=7` |
| 2,891 again; windows 292 / 184 / 9 / 0; sizes 6 MB to 60.5 GB at an assumed 100 bytes | as in the text | `...WindowDemoKt` |
| `read committed`; `UPDATE 2`, then `UPDATE 0`; balances 95500 / 4500; 1 ledger row; `uuidv7()` works | as in the text, PostgreSQL 18.7 | the psql box, `docker compose -p derive-03 -f env/postgres.yml -f port.yml` (port 56550) |
| Session B waits 1117, 1087, 1112 ms, then `UPDATE 0` (A holds 1.5 s, B starts 0.4 s later) | as in the text | two psql sessions, three runs |
| `INSERT ... WHERE NOT EXISTS` in two sessions at once, no key: 2 rows | 2 rows in each of three runs | two psql sessions (table `derive_ledger_nokey`) |
| 1 million ids: total 75.9 bytes each (heap 44.3, index 31.6) for v7; index 39.3 to 39.9 for `gen_random_uuid()`; insert 1.51 / 1.61 / 1.53 s (v7), 2.61 / 2.47 / 2.52 s (random) | as in the text | `pg_relation_size`, `pg_total_relation_size`, `\timing`, three runs |
| Lab stubs: 12 of 12 fail; solutions: 12 pass | as in the text | `:sim:test` and `:sim:solutionTest --tests 'sfz.derive.l03.*'` |

The container ran under project `derive-03` and was removed with `down -v`. The box text shows the setup of session A
and B as a comment; the learner types them, as I ran them.

Facts from sources read in this session:

| Fact | Source |
|---|---|
| Saltzer, Reed, Clark, ACM TOCS 2(4), November 1984, pages 277 to 288; the careful file transfer and its threats; the end-to-end checksum; the function "can completely and correctly be implemented only with the knowledge" of the endpoints; a lower-layer version as a performance enhancement; duplicate suppression: application retries look like new messages; the example of a new login | the paper (`pdftotext`) |
| Bailis et al., SIGMOD 2015: Rails uniqueness validations are unsafe under non-serializable isolation and admit duplicates | the paper (`pdftotext`), section "Quantifying Uniqueness Anomalies" |
| Stripe removes keys after at least 24 hours; a reused key after that is a new request; it saves the first status code and body; it errors on different parameters | Stripe API reference, idempotent requests |
| IETF draft revision 09, 21 November 2026, Internet-Draft, not an RFC; 422 for a key reused with a different payload; 409 for a concurrent request | datatracker page |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| The IETF draft "at revision 08 (October 2026)" | Wrong now: revision 09, November 2026 |
| 100 bytes for each id as a fact | Now the demo's assumption, next to the measured 76 bytes |
| TCP 16-bit checksum, TLS tag, load balancers ending TLS (integrity and secrecy paragraph) | No source read now; cut for length |
| Post/Redirect/Get; two-phase commit and the phone | Cut for length |
| Temporal records each step result once and the step can run again | Moved to Go deeper as a pointer to the lesson on durable execution |
| Key the id table by partition per day and `DROP` a partition; UUIDv4 inserts touch random pages | Partly replaced by the measured v4/v7 index size and insert time; the partition advice had no run |
| Card bank also gets an idempotency key | Cut for length |
| DDIA 2nd edition chapter 13 | Book not read in this session |

## Spoken lines of the old video that the new text no longer supports

Video `end-to-end` (`web/video/end-to-end.vtt`):

1. "The server saved the transfer, 80 milliseconds after the tap" No run gives 80 ms; `RetryDemo` has no times.
2. "Ten seconds later, the phone sends again." (two lines) Same: no run gives 10 seconds.
3. "Two: the broker adds the record, but its 'got it' is lost ..." The video numbers the faults differently (it calls the lost broker ack fault two); the text calls the lost answer fault 2. Not wrong, but the numbers do not match.
4. The picture of the video is a present posted two times through depots; the lesson's analogy is now the coffee counter and the slip number, the picture of the course for an idempotency key. Not wrong, but a second picture for the same idea.

The counts 103, 78, 47 and 0 and 53,025.23 match the new run. No line names a key or a date of the course.

## Checks

- `python3 site/validate.py content/lessons/derive-03.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs derive-03 <scratch>`: 0 problems.
- Lab: solution tests 12 of 12 pass.

## Not tested

- The counts after each lab step with a half-done `Hops.kt` (lab step 3 and 4 name no count).
- Kafka itself (the idempotent producer and exactly-once): the lab simulates them; the text points to the lessons that run Kafka.
- The page in the site build (not run, as the task says).
