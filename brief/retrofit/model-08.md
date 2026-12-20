# model-08 Graph databases with Neo4j and Cypher (format 2)

Generator: `brief/gen/model08.py`. Record: `content/lessons/model-08.json`. Old record: format 1, 4 sections, opening,
closing, flashcards, one stepper (the ring walk).

## What changed

- 4 parts, 1,372 words of prose (364, 297, 342, 369). Same four subjects and order as the old sections.
- Part index 0 keeps the subject of the video `graph-hops` (two joins per step in a table, the pinboard, the walk
  2, 2, 14).
- The count of paths for each step moved from the first box to the box of part 3 (the quantified path pattern),
  next to the ring and the cycles.
- New keys: `format`, `before` (model-07, model-02), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the bold rules.
- Analogy: the pinboard of a fraud investigator (photos and strings), kept from the old lesson and the video. Why: the
  topic is a fraud ring, the reader knows the scene, and no earlier course picture stands for a graph. The index is the
  list by the door; the picture breaks on the supernode.
- New measured facts: the recursive CTE of the compare returns the same 8 accounts on PostgreSQL 18.7 (the old lesson
  said "checked" with no run in this redo); total database hits 44 without the constraint and 19 with it;
  `dbms.components()` lists Cypher 5 and 25 on 2026.10.1 Community; a second `CREATE` of A-3101 fails with 22N79
  once the constraint exists; two `MERGE`s of one login give 1 link.
- The worked example is 4 steps (the Kafka reader with the Java driver 6.3 and `executableQuery` is out: not run).
- Lab: no code, test or solution change.
- Minutes: 55, an estimate: 1,372 words (10.6), try boxes (16), lab 5 steps (15), quiz 5, drill 4, video 4.8.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Two joins per step | A table finds each neighbour through two index lookups; a graph follows the links | Compare | Q3: the same step in two designs; the drawing shows two lookups through one table, or arrows along links |
| 2 Nodes and Cypher | A Cypher pattern draws the nodes and the relationship that it looks for | Anatomy | Q2: one piece of text (the pattern) and its parts |
| 3 Repeating a step | The walk from A-3101 jumps from 2 paths to 14 at step 3 | Chart | Q1: three numbers to compare (2, 2, 14) |
| 4 Start and supernode | The store kiosk links more accounts than any other identifier | Chart | Q1: three numbers to compare (5, 3, 2). The PROFILE plans are code, in the box |

No isometric scene: Q6 is not the first yes for any part (the pinboard is an analogy, not a reason). `figshot.cjs
model-08`: 0 problems; light and dark looked at.

## Measured on the test Mac (Apple M2 Max)

Neo4j 2026.10.1 Community (`dbms.components()`), env/neo4j.yml as `-p model-08`, Bolt on 55718 and HTTP on 55728,
fresh volume, boxes run in order one time each, then `down -v`. PostgreSQL 18.7 (`-p model-06pg`, port 55727) for the
CTE, with the 26 USES links exported from Neo4j. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-model-05/m08/`.

| Fact | Result |
|---|---|
| `up -d --wait` | 21 s |
| load: 13 Account, 9 Device, 6 Phone | as in the text |
| one step: A-3102 via P-0177 and D-77 | as in the text |
| box 2 rows (D-11, D-KIOSK, P-0111; three transfers of 950, 940, 930; senders A-2002, A-4001; Created 1 relationship) | as in the text |
| paths per step 2, 2, 14; accounts 1, 1, 6; 8 accounts with fewest steps; 7 cycle rows | as in the text |
| identifiers: D-KIOSK 5, D-81 3, D-43 2 | as in the text |
| PROFILE without constraint: NodeByLabelScan 14 hits, Filter 13, Expand 5 and 6, total 44; with constraint: NodeUniqueIndexSeek 2, total 19, Indexes Used `account_id: 1`; Cypher 25 | as in the text |
| CTE on PostgreSQL 18.7: same 8 accounts and steps | as in the text |
| second CREATE of A-3101: 22N79 property uniqueness constraint violated; MERGE two times: links 1 | as in the worked example |
| Lab: solutionTest 9 tests, 0 failures (31 s); test (stubs) 9 completed, 8 failed, the seed test passed | as in the text |

## Facts with a source and no run (read in this session)

| Fact | Source |
|---|---|
| GQL is ISO/IEC 39075:2024, published 12 April 2024; Cypher among its influences | Wikipedia, Graph Query Language |
| Cypher "supports the majority of mandatory GQL features"; gaps listed | Neo4j Cypher Manual, GQL conformance |
| One relationship is never followed two times in one match, in either direction; DIFFERENT RELATIONSHIPS, REPEATABLE ELEMENTS, ACYCLIC | Neo4j Cypher Manual, unique-relationship-paths |
| The `*` syntax is still available and does not conform to GQL; no WHERE inside it | Neo4j Cypher Manual, variable-length-patterns |
| MERGE alone guarantees existence, not uniqueness, under concurrent loads | Neo4j Cypher Manual, MERGE |

Dropped (no run, no source read now): the made-up fan-out numbers (6, 216, 47,000), "a lookup reads 3 or 4 pages in a
few microseconds", Neo4j date versions and their release dates, 5.26 LTS, "Cypher 5 frozen since 2025.06, Cypher 25
default since 2026.02", the list of other graph products (Memgraph, Neptune, AGE, Spanner, Fabric), the Kafka reader
with the Java driver 6.3, SQL/PGQ.

## Video `graph-hops` (part 0): spoken lines that the new lesson no longer gives

- "Say each account has 3 identifiers ... One step touches 6 rows. Three steps, 216. Six steps, about 47,000": made-up
  numbers, said as such, no longer in the lesson.
- "each lookup takes microseconds": not measured.
- "put 13 million accounts on the board instead of 13 ... Still two": not measured.
Each other line (D-77 and P-0177, A-3102 twice, 2, 2, 14 paths, 6 accounts, the kiosk) agrees with the runs.

## Not tested

A supernode with thousands of links, the degree cap with `COUNT {}`, concurrent MERGE without a constraint, Neo4j
Enterprise, the time of a walk on a large graph.
