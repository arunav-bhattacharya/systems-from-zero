# store-13 Inside Neo4j: native graph storage, memory and clustering (format 2)

Generator: `brief/gen/store13.py`. Record: `content/lessons/store-13.json`. Old record: format 1, 5 sections, an opening and
a closing, a stepper, an aside, flashcards.

## What changed

- 5 parts, 1,884 words of prose (385, 382, 377, 347, 393). Each part starts with the answer and ends with one "Next action:".
  Short headings (40 characters at most) and figure titles (48 at most).
- Part 1 (index 0) keeps the subject of the video `graph-records`: fixed-size records and the chain walk of A-3101.
- One running example: the fraud graph of `labs/env/neo4j/nosql-11-fraud.cypher` and A-3101 (node 2).
- New keys: `format`, `before` (model-08, store-03, store-06), `analogy`, `in_your_world`, `mistake`, figures.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the aside (its content is in part 1 and the store-02 quiz question).
- Try boxes: `ls -l` became `wc -c` (no dates in the output); the dump and load lines send their progress output to
  `/dev/null`. 4 steps or fewer each.
- The worked example sizes only the node and relationship files (measured record sizes); the property record size (41 bytes)
  and the "about 80 GiB" total are gone (not measured).
- Lab: same file, same 8 tests, now 5 steps and 3 hints. No lab code, test or solution changed. The lab is in module
  `nosql` (as `lab.files` says), not `internals`.
- Minutes: 65, an estimate: prose 14.5, try boxes 22, lab 15, quiz 5, drill 5, video 5.3.

## Analogy

The wall of lockers with a note that names the next locker (the picture of the video `graph-records`). It starts from the
pinboard of model-08, which stays the picture of the graph itself; the lockers are the new idea, the fixed-size record
file with pointers. Nearest to the topic: a numbered slot of one width is a record, the number is the id, the note is a
pointer. No other lesson uses lockers.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Fixed-size records | Relationship 28 holds a link into two chains | Anatomy | Q2: one piece of data (the 34 bytes of relationship 28, as `od` printed them) and its parts. Q1 no: no numbers to compare |
| 2 Page cache and heap | neo4j-admin splits 64 GB almost evenly | Chart (bars) | Q1: three numbers of one whole (28, 24, 12 GB) |
| 3 Log and checkpoint | A commit waits only for the log on disk | Sequence | Q4: client, log, page cache, store files in turns; the order (append and fsync, apply, reply; kill; replay) is the point |
| 4 One server | none | no figure | The file, the folder and the tool are lists and a table, the commands are code. No relation that a drawing shows better |
| 5 Cluster | A write commits on 2 of 3 primaries | Sequence | Q4: driver, writer, primary, secondary in turns; the commit comes after the confirmation. Q6 (servers have a place) comes later in the order |

No part has an isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs store-13`: 0 problems;
light and dark, wide and phone looked at.

## Measured facts

Test Mac: Apple M2 Max, Docker engine 29.5.3, Neo4j 2026.10.1 Community from `env/neo4j.yml` (Java 25.0.5 in the image),
run as `docker compose -p store-13 -f env/neo4j.yml -f <scratch>/port.yml` (Bolt on 55732), `down -v` after. Each box was
run as the text gives it (`runall.sh` in the scratch folder), three times in all for the boxes of part 3 and 4.

| Fact in the text | Result |
|---|---|
| Graph: 13 accounts, 9 devices, 6 phones, 37 relationships | `MATCH` counts |
| Right after the load: node and relationship files 0 bytes, log 15,715 bytes (warmup, part 3) | `ls -l` |
| After a clean stop: both files 8,192 bytes | `wc -c` |
| A-3101 is node 2; relationships 28, 26, 5, 4 newest first; bytes of node 2, relationships 28, 26, 5, 4 | query and `od`, three runs, same bytes |
| Lab memory 384 MiB heap, 128 MiB page cache; recommendation 409m/283m (1.5 GiB), 24g/28g (64g), 31g/81g (128g), 31g/143g (192g); data and native indexes 2m | `SHOW SETTINGS`, `neo4j-admin server memory-recommendation` |
| Java turns off compressed oops at 32 GB (true at -Xmx31g, false at -Xmx32g) | `java -XX:+PrintFlagsFinal` in the Neo4j image |
| 8 KB page from memory about 0.56 µs; 8 KB read from the SSD with F_NOCACHE about 91 µs | C program `lat.c` in the scratch folder, three runs: 552 to 563 ns; 91.0 to 91.3 µs |
| Defaults: checkpoint 15m and 100000 tx, rotation 256 MiB, retention "2 days 2G", routing TTL 5m, `db.format` aligned, grouping threshold 50 | `SHOW SETTINGS` |
| 2,000 transfers: log 15,715 to 270,910 bytes, relationship file stays 8,192; after kill: last tx 18, needs recovery true; recovery 1 transaction in 161, 138, 130 ms; 2,001 transfers | box of part 3, three runs |
| After the next clean stop: relationship file 73,728 bytes | `ls -l` |
| Indexes: two LOOKUP and one RANGE; plan `NodeUniqueIndexSeek` then `Expand(All)` | `SHOW INDEXES`, `EXPLAIN` |
| `CREATE DATABASE` and `SHOW SERVERS` fail with 51N27; conf lines; dump 71,016, 70,893, 70,948 bytes; count 2,001 after the load | box of part 4, three runs |
| Routing table TTL 300, one address in three roles; 2026.10.1 community | box of part 5 |
| Lab: stubs 8 tests, 7 failed; solution 8 of 8 pass | `./gradlew -q :nosql:test` and `:nosql:solutionTest --tests 'sfz.store.l13.*'` |
| Worked example: 1,800,445,952 and 34,133,336,064 bytes | `alignedStoreBytes` arithmetic in Python |

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| Page cache = data and indexes times 1.2 (35 GB to 42 GB); same initial and max heap; 1 GB for the OS as a start | Operations Manual, memory configuration |
| Writer commits after enough primaries confirm; M = 2F + 1; at most 11 primaries and 20 secondaries; read-only when too many fail; secondaries pull the log; bookmarks | Operations Manual, clustering introduction (2026.11) |
| `bolt://` targets one machine with no routing; `neo4j://` gets a routing table | Java Driver Manual, advanced connection information |
| `block` default in Enterprise since 5.22 and in Community since 2026.11; 128-byte small block, blocks up to 8,192 bytes; `standard` and `high_limit` deprecated | Operations Manual, store formats |
| `dbms.cluster.endpoints`, `initial.dbms.default_primaries_count` in the compare | Operations Manual clustering pages (not run: no cluster in Community) |

## Removed claims

| Claim | Reason |
|---|---|
| 100 ns for RAM, 100 µs for an SSD, a 2,000-record walk 0.2 ms against 200 ms | Replaced by the measured 0.56 µs and 91 µs |
| 41-byte property record, 199 per page, the worked total of 76.4 GiB and 137 GiB | Not measured |
| B+tree 3 levels at 100,000 rows and 4 at 10 million | Only from the model of the lab (fanout 200); the text keeps the lab test result (three levels in place of one) |
| Ids are reused after a delete; `elementId()` | Not measured in this session |
| Dense node relationship groups per type and direction | Only the setting (50) was measured; the text keeps the setting |
| PROFILE page cache hits 0/0 on Community; Enterprise metrics names | Not measured |
| `system` database Raft group, `server.cluster.system_database_mode`, TOPOLOGY | No source read; deeper keeps one sentence with the manual |
| 31 GB claim from the old lesson | Kept, now measured |
| Online backup "full or of the changes only" | Kept with the backup planning page named, not run |

## Spoken lines of the old video `graph-records` that are wrong or have no run

1. "It finds the close links of a suspicious account in a millisecond." No run.
2. "At 100,000 rows the tree is 3 levels deep. At 10 million, 4." From the model of the lab, not a real index; the new text gives no level counts.
3. "Relationship 5 also carries on along P-0177's chain, to relationship 7." The bytes show 7 as the previous (newer) relationship of P-0177's chain (`secondPrev = 7`, `secondNext = -1`), not the next one.

The other spoken facts (13, 9, 6; 15 and 34 bytes; bytes 30, 952, 884, 170, 136, 360, 238; the chain 28, 26, 5, 4; minus one at the end) match the runs. No line names a key or a date.

## Checks

- `python3 site/validate.py content/lessons/store-13.json`: 0 errors, 1 warning (info line).
- `figshot.cjs store-13`: 0 problems.
- Lab solution tests: 8 of 8 pass.

## Not tested

- The cluster (Enterprise only): part 5 and the compare are from the manual.
- Enterprise online backup and `database import full`, `check`, `migrate`.
- The site build and the page (not run, as the task says).
