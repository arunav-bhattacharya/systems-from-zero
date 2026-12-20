# enc-03 Data outlives code: rolling upgrades and migrations (format 2)

Generator: `brief/gen/enc03.py`. Record: `content/lessons/enc-03.json`. No stage.

## What changed

- 5 parts (old 4 sections; the lock queue of the old section 4 is now its own part 5), 1,754 words of prose
  (367, 310, 346, 405, 326). Each starts with the answer and ends with one "Next action:" line.
- Part 4 (index 3) keeps the subject of the video `expand-contract`.
- Removed: `opening`, `closing`, `flashcards`, the stepper, the old "deeper" (pgroll, gh-ost, Cambria, DDIA quote).
- Try boxes: part 1 (million-row ALTER), part 2 (`RolloutDemo`), part 3 (refunds in place), part 5 (lock queue,
  now with `pg_sleep(8)` in session A so the output repeats). Part 4 has no box; its work is the lab.
- Analogy: the bridge beside the old bridge, the picture of the video `expand-contract` (known picture, same idea).
- No lab code, test, solution or demo changed. Minutes: 55, an estimate: prose 13.5, boxes 15, lab 15, quiz 6, drill 3,
  video 4.6 = 57.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Two versions at once | During a rolling upgrade, v1 reads a row that v2 wrote one second before | Sequence | Q4: balancer, v2, v1 and the table in turns; the order (v2 writes, v1 reads) is the point. Q1 to Q3 no |
| 2 Field loss | At 90% of the fleet on v2, the old code still erases 41% of the new settings | Chart (bars) | Q1: five measured shares to compare |
| 3 Knight Capital | One reused flag meant RLP to seven servers and Power Peg to the eighth | Compare | Q3: the same order on two versions of the code; the path ends in a different place |
| 4 Expand and contract | The backfill waits for the last v1 instance, because v1 still changes the old column | Flow | Q5: one column through stages. Q4 no: the text follows the column, not turns of parties |
| 5 Lock queue | A read that needs no strong lock still waits behind an ALTER that waits | Sequence | Q4: three sessions and the table in turns; the order of the lock requests is the point |

`node site/figshot.cjs enc-03`: 0 problems. Light and dark pictures looked at.

## Measured facts (test Mac: Apple M2 Max, JDK 25.0.5, PostgreSQL 18.7 from labs/env/postgres.yml)

Database runs: `docker compose -p enc-03 -f env/postgres.yml -f <scratch>/port-pg.yml` on port 55722, `down -v` after.

| Fact | Result | Command |
|---|---|---|
| Solution: 12 tests pass | ExpandContract 6, FieldLoss 6, 0 failures | `./gradlew -q :flow:solutionTest --tests 'sfz.enc.l03.*'` |
| Stubs: 12 of 12 fail | 12 completed, 12 failed | `./gradlew -q :flow:test --tests 'sfz.enc.l03.*'` |
| 1,000,000 rows, 56 MB; constant default 0.446 to 0.642 ms, same file; `clock_timestamp()` 525 to 534 ms, new file, 65 MB | three runs | box of part 1 |
| Loss 100.0, 96.5, 41.2, 4.9, 0.0%; tree 0.0%; formula 96.9, 41.0 | two runs, same output | `RolloutDemoKt` |
| refunds 4000 and 40, no error | as in the text | box of part 3 |
| v1 insert after rename: `column "amount" of relation ... does not exist`; SQLSTATE 42703 | psql, and the lab test asserts 42703 | psql |
| Lock queue: B and C wait type `Lock`; ALTER 7.00 to 7.02 s, SELECT 6.01 to 6.06 s; `lock_timeout = '2s'` fails after 2.00 s | three runs | scratch script with the commands of box 5 |
| Worked example: ADD COLUMN, batch UPDATE, DROP NOT NULL, ADD CONSTRAINT ... NOT NULL ... NOT VALID, VALIDATE, DROP COLUMN | each ran with no error | psql (the expand ran in the lock run) |

Facts from sources read in this session, no run: non-volatile default stored in metadata, volatile default rewrites
table and indexes, ACCESS EXCLUSIVE by default, VALIDATE takes SHARE UPDATE EXCLUSIVE, NOT VALID for not-null in
PG 18 (PostgreSQL 18 ALTER TABLE page); Knight Capital facts (SEC Release 34-70694, `pdftotext` of the PDF:
paragraphs 1, 12 to 16, 19, 20 and the $12 million penalty); Stripe: four steps, 100 million objects at one per second
take over three years, Scientist, February 2017, Subscriptions (stripe.com/blog/online-migrations).

Dropped (no run, no source read now): "since PostgreSQL 11" for metadata-only defaults; ORM and v1 INSERT notes; the
Knight $3.5 billion and $3.15 billion positions (in the source, left out for length); pgroll, gh-ost,
pt-online-schema-change, Project Cambria, the DDIA quotes.

## Video `expand-contract` (section 3)

No spoken line is wrong. The video gives the error as "column amount does not exist"; PostgreSQL 18.7 prints
`column "amount" of relation "payouts" does not exist` (same meaning). All other facts agree with the runs or the
Stripe post.

## Not tested

The four-terminal box was run by a script (background sessions with the same SQL), not by hand in four terminals.
The pids in the expected output are from that run.
