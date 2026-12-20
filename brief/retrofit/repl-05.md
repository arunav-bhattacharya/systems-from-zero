# repl-05 Many leaders: geo-distribution and write conflicts (format 2)

Generator: `brief/gen/repl05.py`. Record: `content/lessons/repl-05.json`. No stage (not asked).

## What changed

- 5 parts (old: 4), 350, 392, 327, 379, 388 words of prose. The old part 3 (handle a conflict) is two parts now: a home
  region (with unique keys and balance rules), and last write wins against kept siblings.
- Part index 1 keeps the subject of the video `multi-leader`: topologies, the origin tag and the update that overtakes
  its insert.
- New: three try boxes with real PostgreSQL 18.7 servers joined by logical replication (`origin = none`): a two-leader
  update conflict, a three-leader overtake, and a unique-key conflict that stops replication. Two sim demo boxes.
- Removed: opening, closing, flashcards, the stepper, pgactive, the 70 ms transatlantic round trip as a fact (it is
  now the 35 ms one-way delay of the demo model, named as a model).
- No lab code, test or solution changed. `needs` is empty (the lab is plain Kotlin, no Docker).
- Minutes: 70, an estimate: 1,836 words at 130 a minute (14), try boxes (21), lab 5 steps (15), quiz 5, drill 5,
  video about 5. Rounded to 70 (65 to 70).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A leader in each region | Two leaders confirm two holds, and one is lost | Sequence | Q4: two leaders send in turns; the order (both commit, then both receive) makes the conflict. Q1 to Q3 no |
| 2 How logs travel | The capture overtakes the insert; ap skips it | Sequence | Q4: three leaders, and the order of arrival at `ap` is the point |
| 3 Home region | A home region gives each row one writer | Compare | Q3: the same two writes in two versions; the drawing shows the arrow that goes to the other leader |
| 4 Last write wins or keep both | Last write wins loses more as writes come closer | Chart (bars) | Q1: six measured shares to compare |
| 5 Multi-region products | none | Table | Five products with the same two properties are a table (Q7, "a table is often better") |

No isometric scene: Q6 is never the first yes (the regions have a place, but the claim of each part is an order, a
version pair, numbers or a table). `figshot.cjs repl-05`: 0 problems; wide and phone, light and dark looked at.

## Measured on the test Mac (Apple M2 Max, Docker, postgres:18 = PostgreSQL 18.7)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-repl-05/run/`.

| Fact in the text | Result | Command |
|---|---|---|
| 70 ms OK and 280 ms for 4 statements with one leader; 1 ms local OK; h-eu lost under last write wins | as in the text | `./gradlew :sim:demo -Pmain=sfz.repl.l05.demo.FirstConflictDemoKt` |
| Overtake: discard gives ap AUTHORIZED; timestamps with us -60 ms give all AUTHORIZED (stamp -15); causal gives all CAPTURED | as in the text | `OvertakeDemoKt` |
| LWW loss by gap, seed 42: 1.0, 3.8, 12.5, 26.3, 38.5, 55.0 %; detector 0 | as in the text | `ContentionDemoKt` |
| Seeds 7 and 1: 0.7 % / 0.8 % at 5,000 ms, 51.0 % / 46.7 % at 10 ms; seed 7 at 300 ms: 73 (12.2 %) | three runs (42, 7, 1); deterministic per seed | `ContentionDemoKt -Pargs='7'`, `'1'` |
| Toy DynamoDB model: MREC 2 charges, MRSC 1 | as in the text | `IdempotencyDemoKt` |
| Box 1: `eu|{h-us}`, `us|{h-eu}`, `conflict=update_origin_differs` | three runs, same result | box code, run verbatim |
| Box 2: eu, us CAPTURED, ap AUTHORIZED, `conflict=update_missing` | two runs (first had a name clash in the box; fixed, run again verbatim) | box code |
| Box 3: `insert_exists`, apply_error_count 2 after 8 s, worker restarts every 5 s with the same error | two runs; restarts at 14:43:32.85 and 37.85 | box code, `docker logs` |
| Lab: stubs fail 11 of 11; solutions pass 11 of 11 | as in the text | `:sim:test`, `:sim:solutionTest --tests 'sfz.repl.l05.*'` |

The servers use `docker run` names `sfz-eu`, `sfz-us`, `sfz-ap` and network `sfz-mm`, no published ports; box 3 removes
them. No compose project was used.

## Facts from sources read in this session

| Fact | Source |
|---|---|
| `update_origin_differs` applies the remote change, needs `track_commit_timestamp`; `update_missing` is skipped; `insert_exists` raises an error until fixed by hand | PostgreSQL 18 docs, logical-replication-conflicts |
| `origin = none` asks only for changes with no origin; default `any` | PostgreSQL 18 docs, CREATE SUBSCRIPTION |
| Aurora: one primary region, up to 10 read-only secondaries, "latency typically under a second", switchover with no data loss | AWS Aurora user guide, aurora-global-database |
| CockroachDB: Raft per range; leaseholder "the only node that can serve reads or propose writes"; hidden `crdb_region` | CockroachDB docs, replication-layer and table-localities |
| DynamoDB: MREC default, mode cannot change in place, "typically within a second or less", LWW per whole item, local conditional checks, transactions atomic in one Region; MRSC: copy to one other Region before return, exactly three Regions, no TTL, LSI, transactions, `ReplicatedWriteConflictException` | DynamoDB developer guide: V2globaltables_HowItWorks, global-tables-mrec, global-tables-mrsc |
| MySQL Group Replication: 9 members at most; "a distributed first commit wins rule" | MySQL 8.4 manual: group-replication-limitations, group-replication-summary |

## Removed claims

| Claim | Reason |
|---|---|
| One transatlantic round trip is about 70 ms; inside one data centre about 0.5 ms | No run, no source read; the text uses the demo model and says so |
| pgactive: discards an UPDATE for a missing row; "data inconsistencies"; no integer sequences; custom handler planned | Source not re-read (the docs URL gave 404); PostgreSQL 18 core shows the same skip, measured |
| CockroachDB region survival needs 3 regions and 5 copies | Not read now |
| MRSC: the table must start empty | The current docs allow a table with data; claim was wrong |
| Aurora RPO "typically measured in seconds"; write forwarding | Not read now (write forwarding exists in the guide; cut for length) |
| Three kinds of systems (regions, offline devices, shared editing) | Cut; the next lesson covers offline devices |

## Spoken lines of the old video `multi-leader` that the new text no longer supports

1. "pgactive, a free add-on from Amazon that lets several PostgreSQL servers all take writes, documents its default for this case: throw the update away." The text now names PostgreSQL 18 (`update_missing`, skip, measured); pgactive is not sourced.
2. "It's a call saying change that order to blue, about an order nobody has heard of yet." Not wrong; an aside.

The other lines (delays 40, 45, 30, 150 ms, the 60 ms skew, the stamp -15, the hold until change 1) agree with
`OvertakeDemo` and the text. No line names a key or a date.

## Checks

- `python3 site/validate.py content/lessons/repl-05.json`: 0 errors, 1 warning (the info line).
- `figshot.cjs repl-05`: 0 problems.

## Not tested

- The page in the site build. The demo try boxes as a learner runs them on another OS (Linux or zsh differences).
