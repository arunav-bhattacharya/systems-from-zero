# model-02 Model the access patterns first (format 2)

Generator: `brief/gen/model02.py`. Record: `content/lessons/model-02.json`. Old record (format 1): 4 sections, an
opening, a closing, an aside (40 machines in parallel), a stepper (AP1 to AP3), flashcards.

## What changed

- 4 parts, same headings and order; 1,460 words of prose (369, 408 with the AP table, 325, 359). Part 2 (index 1)
  keeps the subject of the video `access-patterns`: the list of access patterns and the copies.
- The stepper of part 2 is now a compare figure (table only vs table and two copies).
- The worked example (refunds) now applies the rules of `classify` by hand; the old one showed `Verdict(...)`
  lines as program output that no run of this lab prints (the demo source set cannot see the solutions).
- Quiz: "The last choice" wording removed (choices can move). New keys: `format`, `before` (model-01, found-02),
  `analogy`, `in_your_world`, `mistake`. Removed: opening, closing, aside, flashcards, stepper.
- No lab code, test, demo or solution changed.
- Minutes: 55, an estimate: 1,460 words at 130 a minute (11), try boxes (17), lab 4 steps (12), quiz 5, drill 5,
  guess 1, video 5.1.

## Analogy

The supermarket of the video `access-patterns`: aisle = partition key, place on the shelf = sort key, a stand by the
door = a global secondary index, each delivery fills two places = one more write per copy. Why: it keeps the video
valid, it is a daily scene whose things do what the system does, and model-01 uses the same picture for the same
idea. It breaks at copies.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Key only | A range read touches 20 entries, and a question about the shop touches all 200,000 | Chart (bars) | Q1: three measured counts |
| 2 Access patterns | Each pattern that the key cannot answer gets its own copy of the data | Compare | Q3: one design in two versions; the arrows of AP2 and AP3 go to the table or to their own copy. The AP list itself is a table in the text |
| 3 Cassandra | Skip status, and CQL refuses a range on created_at | Anatomy | Q2: one piece of text (the PRIMARY KEY) and its parts in order |
| 4 MongoDB | The ESR index returns 5 payments from 5 keys, and no index reads 1,000 documents | Chart (bars) | Q1: three measured numbers from `explain` |

No isometric scene: Q6 is not the first "yes" for any part. `figshot.cjs model-02`: 0 problems after one fix (the
phone anatomy was 19 units off centre). Light and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-model-01/m02/`.

| Fact | Result | Command |
|---|---|---|
| Stubs | 9 tests, 9 failed | `./gradlew :nosql:test --tests 'sfz.model.l02.*'` |
| Solutions | 9 tests, 0 failures | `./gradlew -q :nosql:solutionTest --tests 'sfz.model.l02.*'` |
| `AccessPathDemo`, 3 runs: lookup 667/791/625 ns, range 14,250/14,458/13,667 ns, scan 4,410,541/3,854,791/4,280,416 ns; counts 1, 20, 200,000 (201 found) | as in the text | `./gradlew :nosql:demo -Pmain=sfz.model.l02.demo.AccessPathDemoKt` |
| Cassandra 5.0.9: queries 1 and 3 return 3 and 2 rows; 2 fails with the ALLOW FILTERING message; 4 fails with "cannot be restricted as preceding column" | as in the text | try box 3, compose project `model-02`, port 55713 |
| MongoDB 9.0.9: recentPayments keeps pay-81100, 81150, 81200; plans `SORT > COLLSCAN` 1,000 docs; `LIMIT > FETCH > IXSCAN` 5/5; `FETCH > SORT > IXSCAN` 200 keys | as in the text | try box 4, compose project `model-02`, port 55713 |

## Facts with a source and no run

- "Data modeling is query-driven", denormalization, partition guideline 100,000 values and 100 MB: Cassandra data
  modeling docs, read now.
- A filter runs after the Query and costs the same read capacity: DynamoDB filter expression docs, read now.
- GSI updated asynchronously, results can be stale: DynamoDB GSI docs, read now.
- Embed and reference rules: MongoDB docs page, read now. 16 MiB BSON limit: MongoDB limits page, read now.
- ESR order: MongoDB ESR guideline, read now.

## Dropped claims

"A busy shop taking 40,000 payments a day"; "200 questions a second become 8,000 partition reads" (old aside);
Alex DeBrie's list of costs (not read now); "Cassandra SAI is local" and "materialized views are experimental"
(old deeper); DDIA chapter 7 pointer; "an append to a log plus an insert into a sorted table in memory" for the cost
of a Cassandra write (left to model-05).

## Video `access-patterns` (part 2): spoken lines that are now wrong

None gives a number or a fact that the lesson now contradicts. Lines that a format 2 page avoids, for the owner to
judge: "Last week, on a database on one machine..." and "This week the data lives in a new store" (calendar words in
the story), "a new question next quarter" (calendar word), "the same question came back in a few milliseconds"
(no measured number behind it).

## Not tested

The learner commands use the default compose project and port; I ran them with `-p model-02` and port 55713. The
box of part 2 and the worked example are on paper. No stage.
