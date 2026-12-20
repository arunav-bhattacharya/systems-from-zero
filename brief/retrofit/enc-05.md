# enc-05 Durable execution: workflows that survive crashes (format 2)

Generator: `brief/gen/enc05.py`. Record: `content/lessons/enc-05.json`. No stage.

## What changed

- 5 parts (the old 5 sections, same order), 1,853 words of prose (352, 377, 385, 366, 373). Each starts with the
  answer and ends with one "Next action:" line. Removed: `opening`, `closing`, `flashcards`, the stepper, the aside.
- Part 3 (index 2) keeps the subject of the video `durable-replay`.
- Analogy: the notebook (the course picture for the write-ahead log and a decision log), at a shop with shifts and an
  instruction sheet. Same picture as the video `durable-replay`; the event history is a decision log, so it is the
  same idea. It breaks between the work and the note, and part 4 says so.
- Part 2 (sagas) has no try box (one part may skip). The lab step "break it on purpose" of the old lab is gone (the
  lab has 5 steps; its numbers were not run).
- No lab code, test, solution or demo changed. Minutes: 60, an estimate: prose 14.3, boxes 14, lab 15, quiz 6, drill 4,
  video 5.2 = 58.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Crash between calls | A status column still charges 50 cards two times, and a key on the charge makes it 0 | Chart (bars) | Q1: four measured counts |
| 2 Sagas | A failed reserve does not undo the charge: a refund cancels its effect | Flow | Q5: one order through stages, with the failure. Q4 no: the text follows the order, not parties in turns |
| 3 Replay | Worker-2 replays the finished steps from the history and does real work only at ship | Sequence | Q4: worker-1, the server and worker-2 in turns; the order (record, crash, timer, replay, schedule) matters |
| 4 At least once | The charge activity runs two times either way, and only the key keeps it to one charge | Compare | Q3: the same retry with two banks; the path ends at 2 or 1 charges |
| 5 Versioning | An old history replays on new code only when the new code takes the old path for it | Compare | Q3: the same history against two versions of the code |

`node site/figshot.cjs enc-05`: 0 problems. Light and dark pictures looked at.

## Measured facts (test Mac: Apple M2 Max, JDK 25.0.5, Temporal Java SDK 1.40.0 in-JVM test server, Kotlin 2.4.21)

| Fact | Result | Command |
|---|---|---|
| Solution: 10 tests pass | CrashAndUpgrade 4, OrderWorkflow 6, 0 failures | `./gradlew -q :flow:solutionTest --tests 'sfz.enc.l05.*'` |
| Stubs: 10 of 10 fail | 10 completed, 10 failed | `./gradlew -q :flow:test --tests 'sfz.enc.l05.*'` |
| 9959/247/0; 10255/0/247; 10051/0/50; 10000/0/0 | seeded | `CrashBetweenStepsDemoKt` |
| worker-1 charge=1 reserve=1; worker-2 charge=0 reserve=0 ship=1; 1 card; 28 events; worker-2 from event 20 | as in the text | `KillWorkerDemoKt` |
| activity ran 2x both; card 2x and 1x | as in the text | `AtLeastOnceDemoKt` |
| 28-event history; OrderV2Naive NonDeterministicException at event 5 (CheckFraud vs Charge); OrderV2 clean | as in the text | `ReplayDemoKt` |
| true, false, false, 1 card | as in the text | `StartOnceDemoKt` (worked example) |
| Sticky execution off in the demo workers | `setStickyQueueScheduleToStartTimeout(Duration.ZERO)` in `DemoOrders.kt` | code read |

Facts from sources read in this session, no run: Garcia-Molina and Salem 1987 (saga as a sequence of transactions;
compensating transactions undo in meaning, not to the old state; all complete or compensations amend; `pdftotext` of the
paper); Temporal retry policies (1 s, 2.0, 100 s, unlimited; workflows do not retry by default; activities re-execute);
Temporal Java versioning (getVersion marker; Worker Versioning pins workflows to revisions); temporal-kotlin README
(Kotlin 2.4 method references with `Async.function`/`Async.procedure`, SDK through 1.40, the system property).

Dropped (no run, no source read now): the engine table (Restate 1.8, DBOS 1.2, Step Functions, Lambda durable functions
and their claims); Temporal server 1.32; history limits 51,200 events / 50 MB and continue-as-new; sticky timeout of 5 s
in a real server; Worker Versioning "released for everyone in 2026"; `DEFAULT_VERSION` = -1; Brandur Leach's article;
the claim "with the default policy, the third line prints true" (not run); the old lab step 6 counts.

## Video `durable-replay` (section 2)

No spoken line is wrong: worker-2 ran charge zero, reserve zero, ship one, one card. The other lines give no number.

## Not tested

Only the in-JVM test server ran; no real Temporal server or CLI. The `.setWorkflowIdReusePolicy` default policy case was
not run.
