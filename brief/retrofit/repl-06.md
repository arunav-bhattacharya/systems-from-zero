# repl-06 Local-first software and sync engines (format 2)

Generator: `brief/gen/repl06.py`. Record: `content/lessons/repl-06.json`. No stage (not asked).

## What changed

- 4 parts, as before, same order and subjects: 377, 390, 367, 385 words of prose. Part index 3 keeps the subject of
  the video `crdt-text` (a text CRDT names each character).
- Each try box now shows the demo file (read from disk by `kt()`) with its run command, and the measured output.
- New keys: `format`, `before` (repl-05, repl-01), `analogy` (a waiter's order pad and the kitchen; a serial number under
  each letter for text), `in_your_world`, `mistake`, one figure for each part. Removed: opening, closing, flashcards, the
  stepper, the aside.
- Cut for lack of a source read now: Linear's sync engine study, ElectricSQL, Replicache, Riak, Redis Enterprise, Cosmos DB.
- No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,519 words at 130 a minute (12), try boxes (13), lab 5 steps (15), quiz 5, drill 5,
  video about 4. Rounded to 55 (old: 40).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A copy on the device | The click shows in 16 ms; the server hears later | Sequence | Q4: app, local copy and server in turns; the order (show, queue, upload, confirm) is the point. Q1 no: two numbers only |
| 2 Server reconciliation | The server rejects the note, and agent A rebases | Sequence | Q4: two agents and the server; the order of close and addNote at the server decides |
| 3 OT | Moved by one, the late insert lands after the 0 | Compare | Q3: one late edit in two versions (as sent, transformed); the drawing shows the index and the result that differ |
| 4 Text CRDT | Each character keeps its id; $ hangs on 4a | Anatomy | Q2: one piece of data (the merged note) and its parts (characters with ids) |

No isometric scene: Q6 is never the first yes. `figshot.cjs repl-06`: 0 problems; wide and phone, light and dark looked at.

## Measured on the test Mac (Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-repl-05/r06/`. The demos are models with fixed times
or a fixed seed; each run prints the same lines. Each demo ran once.

| Fact in the text | Result | Command |
|---|---|---|
| 150 ms per click, three clicks fail after 5 s; 16 ms with a local copy; queue of 3, upload at 12,000, confirmed 12,150 | as in the text | `./gradlew :sim:demo -Pmain=sfz.repl.l06.demo.OfflineDemoKt` |
| close as sync id 42, addNote rejected (CLOSED), setReason 43, rollback and rebase at 110 ms | as in the text | `RebaseDemoKt` |
| `pay $4!0` as sent, `pay $40!` transformed, tie gives `pay xy40` | as in the text | `OtDemoKt` |
| ids after merge; 6,068 inserts, 3,932 deletes, 2,136 visible, 36,408 bytes, 17.0 bytes per visible character | as in the text | `RgaDemoKt` |
| Lab: stubs fail 10 of 10; solutions pass 10 of 10 | as in the text | `:sim:test`, `:sim:solutionTest --tests 'sfz.repl.l06.*'` |

## Facts from sources read in this session

| Fact | Source |
|---|---|
| Authors, 2019, seven ideals; users "surprisingly rarely" met conflicts; "CRDTs store all history" | Ink & Switch, Local-first software |
| Zero: mutator runs on the client, then the server runs its own version in a transaction against Postgres; "have their local effects rolled back" | Zero docs, Mutators |
| PowerSync: local SQLite write plus upload queue; the SDK calls your `uploadData` | PowerSync docs, Writing client changes |
| Eg-walker (Gentle, Kleppmann, EuroSys 2025): an OT merge of 1 hour takes 24 ms; 1 to 2 orders of magnitude less memory than the best CRDTs most of the time | arXiv 2409.14252, `pdftotext` of the PDF, lines 114 to 156 |
| Moby Dick paste: 700 MB in Automerge 2, 1.3 MB in Automerge 3 (2025) | Automerge blog, Automerge 3.0 |

## Removed claims

| Claim | Reason |
|---|---|
| A study of Linear's web app endorsed by its CTO: sync ids, WebSocket, IndexedDB queue | Not read now |
| Zero 1.0 in 2026 from Rocicorp; changes reach zero-cache through logical replication | Release date not read; the mutator page was read |
| ElectricSQL 1.0 in March 2025, shapes | Not read now |
| Riak, Redis Enterprise, Azure Cosmos DB use CRDTs | Not read now |
| 60 Hz frame of 16 ms "nine frames of spinner" | The demo gives 16 ms and 150 ms; "nine frames" cut |
| The OT server needs extra transform properties without a server (TP2) | Not read now; the text says most OT systems get the order from a server |
| Google Docs is built on OT | Not read now |

## Spoken lines of the old video `crdt-text` that the new text no longer supports

1. "In the lesson's test, 10,000 random edits leave 2,136 letters you can see" The numbers are right, but they come from `RgaDemo`, not from a test.
2. "Both sites end with pay $45!" (the delete of 0 with a 5 typed after it). Not in the new text; not measured in this session.

The other lines agree with `RgaDemo`, the Automerge numbers and the text. No line names a key or a date.

## Checks

- `python3 site/validate.py content/lessons/repl-06.json`: 0 errors, 1 warning (the info line).
- `figshot.cjs repl-06`: 0 problems.

## Not tested

- The page in the site build. Zero and PowerSync themselves (only their docs).
