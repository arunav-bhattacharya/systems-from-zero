# stream-03 Event sourcing and CQRS (format 2)

Generator: `brief/gen/stream03.py`. Record: `content/lessons/stream-03.json`. Old record (format 1): 5 sections, a
stepper, flashcards, an opening and a closing. Ids, title and the order of the parts are kept; part 1 (index 0) keeps the
subject of the video `event-sourcing`.

## What changed

- 5 parts, 1,687 words of prose (292, 355, 376, 313, 351). Each part starts with the answer and ends with "Next action:".
- New figures in each part (the old lesson had one figure and a stepper).
- Part 3: the old times (11.471 ms, 0.023 ms, 859.2 ms) were replaced with three new runs on the test Mac.
- Part 5: new try box, an `events` table in PostgreSQL 18.7 with a unique constraint on `(stream_id, version)`, run
  in the lab container. The second INSERT of version 3 fails with the error in the text.
- Part 5: the DCB text is now sourced from dcb.events (read now) and marked "not run here".
- Dropped claims (no source read now, no run): KurrentDB details (expected stream states, WrongExpectedVersion, version
  26.0 LTS, 26.1 multi-stream append, scavenge), Axon Framework 5 release dates and versions, Axon Server 2025.1,
  Marten, Greg Young's preference, Arkency, Axon 4 upcaster API, Knight Capital (only the rule "no new meaning" stays),
  crypto-shredding, Kafka's 7-day default retention. Fowler's warning stays, quoted from his CQRS page (read now).
  Personal data (GDPR) moved to Go deeper as two designs, marked as not run. The subjects of the title (event sourcing,
  CQRS, the log as source of truth) all stay.
- Lab: same files, same 15 tests, 4 steps, 3 hints; no lab code, test or solution changed.
- Minutes: 55, an estimate: 1,687 words (13.0), try boxes (16), lab 4 steps (12), quiz 5, drill 5, video about 5.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Balance | Six events explain the balance of 20.00 | Bars | Q3: one number per event, compared; the accent is the last bar, the only number the table keeps |
| 2 Aggregate | The second append fails, and B decides again | Sequence | Q4: two handlers and the store in turns; the order of load, append and conflict is the point |
| 3 Replay | Compaction keeps one event, not the account | Compare | Q5: the same compaction on two kinds of topic, side by side |
| 4 Versions | Upcast on read; the stored event stays | Flow | Q4 no (no turns between parties); a path of one event through stages |
| 5 Stores | A rule across accounts needs one query to check | Compare | Q5: one stream per account against DCB, for the same rule |

No isometric scene: no part is first "yes" at question 6; the streams and the store have no place that the text uses.
figshot: 0 problems; wide and phone looked at, light and dark.

## Analogy

The café notebook of stream-01 (same idea: an append-only log of sales), with the sticky note of the balance as the
projection, a cashier who writes on a line only if it is still empty (expected version) and a photo of totals as the
snapshot. `analogies.py` showed the notebook in stream-01 for the log; it is reused for the same idea only. The analogy
says where it breaks (deletion).

## Measured facts

Test Mac: Apple M2 Max. Demos from `labs` with `./gradlew -q :kafka:demo -Pmain=sfz.stream.l03.demo.<Name>Kt`.
Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-stream-01/r03_*.txt`.

| Fact | Result |
|---|---|
| LedgerDemo | balance 0.00, 100.00, 70.00, 25.00, 70.00, 20.00; as of v5 70.00; pay-982 in [v4, v5] |
| ConflictDemo | no check: -60.00, 4 events; expected version: conflict "expected version 2, stream is at 3", rejected, 20.00 |
| RebuildDemo, three runs (each the best of five inside the demo) | fold 5.943 / 5.295 / 5.792 ms; snapshot 0.023 / 0.022 / 0.020 ms; rebuild 403.8 / 389.4 / 419.4 ms; 222,293 found |
| UpcastDemo | output as in the try box |
| PostgreSQL 18.7 (`env/postgres.yml`, project stream-03, port 56320, `down -v` done) | second INSERT: `duplicate key value violates unique constraint "events_stream_id_version_key"` |
| Lab | solutionTest 15 pass (AccountTest 8, ReadModelTest 7); stubs 15 completed, 15 failed |

Sources read now: Fowler, CQRS (bliki); dcb.events (DCB, Sara Pellegrini); Kafka documentation, log compaction (linked).

## Not tested

- The learner's PostgreSQL commands on the default project and port 5432 (run with my project and port).
- DCB and any event store product (KurrentDB, Axon Server).
- Crypto-shredding and stream deletion.

## Video `event-sourcing` (section 0): spoken lines that are now wrong

- "In Java and Kotlin the fold is a few lines." stream-03 is not a pairs lesson, and the lab and demos are Kotlin only.
- All numbers of the video (20.00, 25.00 after v4, 70.00 at v5 and v3, pay-982 in v4 and v5) match `LedgerDemo`.
