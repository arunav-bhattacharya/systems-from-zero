# model-06 Document stores with MongoDB (format 2)

Generator: `brief/gen/model06.py`. Record: `content/lessons/model-06.json`. Old record: format 1, 5 sections, opening,
closing, flashcards, one stepper (the failover).

## What changed

- 6 parts, 1,921 words of prose (339, 291, 302, 328, 346, 315). The old section 1 is two parts: the embedded
  document with the guarded refund, and the BSON types with the validator.
- Part index 0 keeps the subject of the video `embed-vs-reference` (two tills, one payment, embed or reference).
- New keys: `format`, `before` (model-02, model-05), `analogy`, `in_your_world`, `mistake`, a figure or `no_figure`
  for each part. Removed: `opening`, `closing`, `flashcards`, the failover stepper (the sequence figure of part 6
  replaces it).
- Analogy: Anna and Ben at two tills with one paper receipt and one pen (the course picture for a shared value and its
  lock). The refunds are written on the receipt; loose slips in a box are the referenced shape. Why: the video of the
  part already uses two tills and a receipt, and the course keeps Anna and Ben for a shared value. The oplog reuses the
  notebook. The old head teller and day book picture is out.
- New measured facts: the guarded `$sum` of a text amount gives 0; the same query without the index is
  `PROJECTION_SIMPLE > SORT > COLLSCAN` with 1,001 documents; the plain unique index fails on null; a racing
  `UPDATE` in PostgreSQL waited 2.0 s and gave `UPDATE 0`; `electionTimeoutMillis` 10000, default write concern
  `majority` (implicit), `maxBsonObjectSize` 16777216.
- Changed fact: in the failover run, mongo3 won the election (old lesson: mongo2). The text says "mongo2 or mongo3".
- Changed fact: lab step 1. The old text said "All nine tests fail". On the test Mac, the stub run reports one
  `initializationError`: the setup of `PaymentDocsTest` calls `toDocument`, which throws `NotImplementedError`. The
  text now says so.
- Lab: no code, test or solution change.
- Minutes: 70, an estimate: 1,921 words (15), try boxes (25), lab 5 steps (15), quiz 5, drill 5, video 4.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Embed or reference | Embedded, the refund and the total are in one document, so one write covers the rule | Compare | Q3: the same payment in two shapes; the drawing shows one box or two boxes with a reference |
| 2 Types, validator | The stored type decides if a sum counts the amount | Anatomy | Q2: one document and its fields with their BSON types. Q1 no |
| 3 Index, explain | With the index, 5 results cost 5 keys and no document | Chart | Q1: three numbers to compare (1,001 documents, 5 keys, 0 documents) |
| 4 Pipeline | The $match at the front keeps 200 of 1,001 payments, through the index | Flow | Q5: the documents go through stages. Q1 no: the counts are labels of the stages |
| 5 jsonb | none | no_figure | A list of properties of two products (a table); the code is in the box and in the page compare |
| 6 Failover | The primary that was cut off said OK, and then it rolled the write back | Sequence | Q4: client, mongo1 and the other two in turns; the order of OK, election and rollback is the point |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs model-06`: 0 problems; light and dark looked at.

## Measured on the test Mac (Apple M2 Max)

MongoDB 9.0.9 (`db.version()`), env/mongo.yml as `-p model-06` on port 55717; boxes 1 to 4 in one mongosh session
on a fresh volume. PostgreSQL 18.7, env/postgres.yml as `-p model-06pg`, port 55727. Replica set env/mongo-rs.yml as
`-p model-06rs` (no host ports; the network and container names of the commands changed to the project names for the
run). Each project `down -v` after. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-model-05/m06/`.

| Fact | Result |
|---|---|
| `up -d --wait` (mongo.yml) | 6 s |
| refunds: modifiedCount 1, then 0; findOne | as in the text |
| types: 1,000 int; text amount inserted; `$sum` 0 | as in the text |
| validator: PENDING refused (enum); constraint switch refused naming pay-79999; after fix 1, 1 | as in the text |
| covered query 5 keys 0 docs; no index COLLSCAN 1,001 docs; multikey 1 key 1 doc; unique null E11000; partial unique then E11000 | as in the text |
| pipeline: FAILED 29 / 155317 / 9913, SETTLED 171 / 892617 / 9868; GROUP > FETCH > IXSCAN, 202 keys, 200 docs | as in the text (same as the old lesson) |
| jsonb box output | as in the text |
| race of two guarded UPDATEs: second waited 2.0 s (session 1 committed after 3 s, session 2 started at 1 s), then UPDATE 0 | as in the text |
| failover box: outputs as in the text; mongo3 PRIMARY; rollback file with pay-81723 and pay-81724; 83 s in all | as in the text |
| electionTimeoutMillis 10000; default write concern majority, source implicit; maxBsonObjectSize 16777216 | as in the text |
| Lab: solutionTest 9 tests, 0 failures (7 s); test (stubs): 1 initializationError (NotImplementedError in toDocument) | as in the text |

## Facts with a source and no run (read in this session)

| Fact | Source |
|---|---|
| A stage over 100 MB writes temporary files to disk | MongoDB 9.0 manual, aggregation-pipeline-limits |
| `constraint` (new in 9.0) guarantees each document satisfies the rules | MongoDB 9.0 manual, specify-validation-level |
| Rollback files in `<dbpath>/rollback/<collectionUUID>`; `w: majority` prevents rollback of acknowledged writes | MongoDB 9.0 manual, replica-set-rollbacks |
| wtimeout does not undo a write | MongoDB 9.0 manual, write-concern |
| GIN answers containment, not ranges | PostgreSQL 18 docs, datatype-json (link in the part) |

Dropped (no run, no source read now): the voting rule (a member votes only for a candidate with an oplog as new as its own), the 9.0 per-operation memory limit of 1 GB or 20% (in the docs, but not needed),
"MongoDB 9.0 checks each incoming BSON document by default", the newer query engine running `$group` inside the plan,
"a few milliseconds" gain of `w: 1`, "multi-document transactions since 4.0".

## Video `embed-vs-reference` (part 0): spoken lines that the new lesson no longer gives

- "MongoDB has multi-document transactions, since version 4.0. Its own docs say they usually cost more than a
  one-document write": not in the new lesson, not checked.
Each other line (68.37, two refunds of 60.00, one then zero, 16 megabytes, embed what is read together) agrees.

## Not tested

The race of twenty refunds outside the lab test, sharding, change streams, a `$lookup`, the 100 MB stage limit.
