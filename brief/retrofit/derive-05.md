# derive-05 Trust, but verify: audits, checksums and silent corruption (format 2)

Generator: `brief/gen/derive05.py`. Record: `content/lessons/derive-05.json`. No stage.
Old record (format 1): 5 sections, opening, closing, aside, flashcards, about 2,800 words of prose.

## What changed

- 5 parts, 1,899 words of prose (345, 388, 387, 383, 396), the same five subjects in the same order. Part 3 (index 2)
  keeps the subject of the video `merkle-audit`: the Merkle tree walk.
- New: a psql box in part 5 that runs three checks on a small `settlement_lines` table on PostgreSQL 18.7 (old: a paper
  exercise with a dbt YAML answer that never ran).
- Removed: `opening`, `closing`, `aside` (SHA-256 collisions), `flashcards`, the `compare` (SQL and Kotlin samples that
  no lab runs).
- Lab task: same files, 19 tests, 5 steps, 3 hints (old: 4 hints; the `diff` hint is cut). The drill answer is read from
  the reference `Merkle.kt` (`compare`).
- No lab code, test or solution changed.
- Minutes: 60, an estimate: prose 14.6, try boxes 16, lab 15, quiz 5, drill 5, video 4.9. Rounded to 60.

## Analogy

The café notebook (the log) and the whiteboard by the till (a view copied from it), from the lessons on write-ahead
logging and on materialized views. The audit is a second clerk who rebuilds a board from the notebook and compares it
line by line; page totals and totals of totals are the Merkle tree; a stamp on each page made from the page before is
the hash chain, and the stamp phoned to the accountant is the published head. Each item stands for the idea that the
course already gives it (notebook = log, whiteboard = derived view). The old lesson had no analogy field; the video uses
two libraries on the phone.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Wrong answers | The job says success, and only the count sees the gap | Sequence | Q4: job, core 59, output and audit talk in turns; the order (wrong reply, skip, exit 0, count) is the point. Q1 to Q3 no |
| 2 Rebuild and compare | A total misses two errors that cancel | Compare | Q3: the same live view checked two ways (one total, each key); the drawing shows which check raises the alarm. The five bugs are a Markdown table (5 rows with the same 4 properties), not a chart: Q1 would compare unlike columns |
| 3 Merkle tree | Seven comparisons find the one bad range of 8 | Anatomy | Q2: one tree and its nodes, coloured by the walk (differs, same, not compared). The comparison counts are a table in the body |
| 4 Hash chain | Only the published head catches a rewrite | Compare | Q3: the same chain under two attacks; the drawing shows which check catches each |
| 5 Data checks | The last check runs before the bank pays | Flow | Q5: one batch goes through four stages, with a check at each crossing |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs derive-05`: 0 problems. Light and dark, wide
and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

| Fact in the text | Result | Command |
|---|---|---|
| `unpacked 999 files, exit code 0`; audit 1,000 in, 999 out; file 59 on core 59; `pow(1.1, 53)` 156 and 0 | Same output in 3 runs | `./gradlew :sim:demo -Pmain=sfz.derive.l05.demo.MercurialCoreDemoKt --console=plain -q` |
| Audit table: 5/-12056, 3/8420, 1/1048576, 2/0 (totals match), 497/-44780; Merkle 1, 85, 53, 21, 39, 1599 | Same output in 3 runs | `... AuditDemoKt` |
| Merkle table (17, 43, 101, 369 / 21, 53, 147, 717 / 25, 65, 185, 1137; ranges found 80, 93, 97) | Same output in 3 runs | `... MerkleDemoKt` |
| Chain attacks: 412/412, null/1000, null/900; head `f51e37f4efa835a8...` | Same output in 3 runs | `... ChainDemoKt` |
| Worked example hashes `86ec641e662d`, `868b50f834cd`, `1fe40a4c193a`, `e9b57bd3945e`, `37f55def423f` | Computed again with Python `hashlib` (prev + UTF-8 payload, 32 zero bytes at the start, as `HashChain.kt`) | shell |
| Settlement checks: `p-2 | 2`, 0 rows, `228040 | 174040` | As in the text | psql box of part 5 on PostgreSQL 18.7, `docker compose -p derive-05 ... port 56570`, then `down -v` |
| Reference answer: 19 tests pass (AuditTest 8, MerkleTest 6, HashChainTest 5) | 0 failures | `./gradlew -q :sim:solutionTest --tests 'sfz.derive.l05.*'` |
| Stubs: 19 tests, 19 fail | `19 tests completed, 19 failed` | `./gradlew -q :sim:test --tests 'sfz.derive.l05.*'` |

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| Spark decompression job, `Int(1.1^53)` = 0 on core 59, `Int(1.1^52)` right, missing files; tests across hundreds of thousands of machines found hundreds of CPUs | Dixit et al., arXiv 2102.11245 (abstract and section on the case, `pdftotext`) |
| CT logs keep a Merkle tree; monitors watch the logs; consistency proofs; Chrome and Safari require at least 2 SCTs | certificate.transparency.dev/howctworks |
| QLDB support ended 31 July 2025; AWS points users to Aurora PostgreSQL | InfoQ, July 2024 |
| dbt generic data tests `unique`, `not_null`, `accepted_values`, `relationships`; a test returns failing rows; `contract: enforced: true` fails the build on a mismatch | docs.getdbt.com, data tests and model contracts |
| ODCS v3.2.0, Bitol, YAML | the ODCS site |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| "about 1 CPU in 1,000" at Meta, Google and Alibaba | The Dixit abstract gives counts, not this rate; the other sources not read |
| MySQL bug #73170; the PostgreSQL SSI bug found by the Feral authors | Not read in this session |
| HDFS and S3 run background scrubbers | No source read |
| Rekor, `rekor-tiles` v2.4.1, immudb v1.11.2, Google "Cores that don't count" | Not read in this session |
| Transparency inclusion proof of about log2(n) hashes, 20 for a million | Not in the page read; cut |
| Café owner paid 12.40 too little | A made-up story with no run |
| Volume check "within 30%" | A made-up threshold |

## Spoken lines of the old video that the new text does not support

Video `merkle-audit` (`videos/captions/MerkleAudit.vtt`). The numbers it says (21 for 1,024; 17, 101, 369 for 256;
seven comparisons for 8 ranges) agree with the runs and the figure.

1. "Picture a café owner who was paid 12.40 too little, while every program reported success." The story is not in the text.
2. "The live view has 50 million rows" and the rows to compare: a made-up size, not in the new text.
3. The two libraries on the phone (wings, rooms, shelves): the new analogy is page totals in the café notebook.
4. "Git, which keeps a project's code history, uses the same kind of tree." Not in the new text; no source read.
5. "With SHA-256, the odds are far too small to worry about." The aside on collisions is removed.

## Checks

- `python3 site/validate.py content/lessons/derive-05.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs derive-05 <scratch>`: 0 problems.

## Not tested

- The per-step counts of the lab (8, 6, 5 pass) come from the test classes, not from a half-done stub.
- The page in the site build.
