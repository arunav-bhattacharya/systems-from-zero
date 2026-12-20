# model-01 Why other data models exist: Bigtable, Dynamo and the families (format 2)

Generator: `brief/gen/model01.py`. Record: `content/lessons/model-01.json`. Old record (format 1): 5 sections, an
opening, a closing, an aside (the name NoSQL), a stepper (the Dynamo ring), flashcards. No video.

## What changed

- 5 parts, 1,780 words of prose (355, 344, 335, ~395, 352). Same 5 headings and order. Each part starts with the
  answer and ends with one "Next action:" line.
- New facts from runs: PostgreSQL 18.7 times of ADD COLUMN, UPDATE and ALTER TYPE on 1,000,000 rows (part 1);
  MongoDB 9.0.9 validator levels `strict`, `moderate`, `constraint`, with the real errors (part 2, the warm-up,
  quiz 5); the uneven ring of one token per node (part 4: node-E owns 50.3% to 94.9%).
- Part 2 try box is now a real MongoDB session in place of a Kotlin-only demo. `SchemaOnReadDemo` is in the text and
  in `compare` (reader rule vs store rule).
- The old stepper of part 4 is now a compare figure (all nodes up vs node-E down).
- New keys: `format`, `before` (found-05, sql-02, sql-09), `analogy`, `in_your_world`, `mistake`, a figure or
  `no_figure` per part. Removed: opening, closing, aside, flashcards, stepper.
- No lab code, test, demo or solution changed.
- Minutes: 60, an estimate: 1,780 words at 130 a minute (14), try boxes (20), lab (15), quiz 5, drill 4, guess 1.

## Analogy

The supermarket of the model-02 video (`access-patterns`): products of one kind in one aisle, in order along the
shelf = a sorted key cut into ranges; "everything on offer" = a scan. Why: the same idea (the place of the data
decides the cheap question) keeps the same picture across model-01 and model-02, and it is a daily scene whose
things do what the system does. The filing cabinet of the old lesson is out: a filing cabinet drawer is the undo
log in this course. It breaks at copies: a tin is in one place, Dynamo keeps three.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Three hard things | A new column costs under a millisecond, and a changed column rewrites 1,000,000 rows | Chart (bars) | Q1: three measured times to compare |
| 2 Schema-on-read | A store that checks nothing moves the schema into each reader | Compare | Q3: one write path in two versions; the check sits in the store or in the reader. Q1, Q2 no |
| 3 Bigtable | The row key puts one shop's day in one run, so a range read touches 3 rows of 6 | Anatomy | Q2: one piece of data (the sorted map) and its parts (the run of the prefix) |
| 4 Dynamo | When node-E is down, node-D takes the write of pay-81723 and keeps a hint | Compare | Q3: one write in two versions; the copies land on other nodes. The ring has a place (Q6), but Q3 comes first |
| 5 Families | none | Table | Four families with the same four properties: a Markdown table, `no_figure` |

No isometric scene: Q6 is not the first "yes" for any part. The ring is drawn with an `<ellipse class="axis">`
appended to `Svg.out` by a helper in the generator (the kit has no circle). `figshot.cjs model-01`: 0 problems;
light and dark, wide and phone looked at. Fixed: the phone row keys were too wide (now `#...` for the payment id);
the phone arrow crossed a row (moved right).

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-model-01/`.

| Fact | Result | Command |
|---|---|---|
| Lab stubs | 7 tests, 7 failed (`NotImplementedError`) | `./gradlew :nosql:test --tests 'sfz.model.l01.*'` (earlier writer, `m01-stub.txt`) |
| Lab solutions | 7 tests, 0 failures | `./gradlew -q :nosql:solutionTest --tests 'sfz.model.l01.*'` |
| Demos `SortedRowsDemo`, `PreferenceListDemo`, `SchemaOnReadDemo` | output as in the text, identical in two runs | `./gradlew :nosql:demo -Pmain=...` |
| PostgreSQL 18.7, 1,000,000 rows: ADD COLUMN vat_id 0.451/0.440/0.470 ms (the second ADD COLUMN 0.415/0.353/0.329), UPDATE 2,086/2,469/2,016 ms, ALTER TYPE 809/854/601 ms; filenode same after ADD, new after TYPE | 3 runs | try box 1 via `psql -f -`, compose project `model-01`, port 55712 |
| MongoDB 9.0.9: insert with `Name` refused at `strict`; update of the old document refused at `strict`, accepted at `moderate`; `constraint` refused with `First offending document _id: "M-0077"`; needs `prepareConstraintValidationLevel` first; works after `$rename`; `bypassDocumentValidation` refused at `constraint` | as in the text | try box 2 via mongosh, compose project `model-01`, port 55712 |
| Reversed keys of the worked example | 9223370242815472807, ...810348807, ...807363807 | Python arithmetic on the test Mac |

## Facts with a source and no run

- Bigtable: tablets of 100 to 200 MB, the data model line, single-row atomicity, sparse; GFS and Chubby (deeper).
  Source: the Bigtable paper, read now (`pdf/b.txt`).
- Dynamo: 99.9th percentile, MD5, N, preference list, R + W > N, sloppy quorum and hinted handoff, vector clocks,
  "deleted items can resurface", virtual nodes, the table of section 4. Source: the Dynamo paper, read now.
- DynamoDB: key-range partitions, Multi-Paxos leader, only the leader takes writes, launched 2012, Dynamo plus
  SimpleDB. Source: the DynamoDB paper (USENIX ATC 2022), read now.
- MongoDB validation levels and the steps to `constraint`: the MongoDB docs page, read now (and run).
- ALTER TYPE holds ACCESS EXCLUSIVE (quiz 4): PostgreSQL 18 ALTER TABLE docs.

## Dropped claims (no run and no source read now)

Codd 1970; "8,000 payments a second at 70% busy"; 0.5 ms in a data centre and 70 ms between cities; the 2009
hashtag story of NoSQL; the Stonebraker and Pavlo survey claims; "DynamoDB transactions cover up to 100 items" and
the Cassandra LWT claim (now "each has a form of them", and model-04 measures DynamoDB); "80% of keys move from 4
to 5 nodes" (now "most data moves"); PACELC labels; the DDIA chapter pointer.

## Video

No video for this lesson. Nothing to list.

## Not tested

The learner commands use the default compose project and port; I ran them with `-p model-01` and port 55712. The
try box 4 (families) is on paper. No stage.
