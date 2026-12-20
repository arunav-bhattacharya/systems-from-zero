# cons-01 Consistency models: what a read may return (format 2)

Generator: `brief/gen/cons01.py`. Record: `content/lessons/cons-01.json`. Old record (format 1): 5 sections of 500 to
590 words, an opening and a closing, a stepper, an aside, flashcards.

## What changed

- 5 parts, 1,941 words of prose (344, 414 with the table, 359, 384, 440 with the table). Each part starts with the
  answer and ends with one "Next action:" line. No stage (the task said to leave it out).
- One running example: the balance `acct-1001`, 100 then 70, the data of `ModelsDemo`, `SnapshotDemo` and `CapDemo`.
- Part index 1 keeps the subject of the video `consistency-models`: the ladder of models.
- New keys: `format`, `before` (repl-03, dist-01, txn-01), `analogy`, `in_your_world`, `mistake`, a figure or
  `no_figure` for each part. Removed: `opening`, `closing`, `flashcards`, the stepper, the aside (majority overlap:
  it is the subject of cons-02 and cons-03).
- The worked example is now the classification of the history `answer before question` (the old one was a Cassandra LWT
  refund with code that was not run). The compare uses the two mongosh reads of the PACELC box.
- The drill answer is read from the solution file (`fun(MODELS_SOLUTION, "satisfies")`).
- No lab code, test or solution changed. `ModelsDemo.kt` was edited for one run of `mine()` and restored (cmp: same).
- Minutes: 65, an estimate: 1,941 words at 130 a minute (15), try boxes (21), lab 5 steps (15), quiz 5, drill 4,
  video 4.9. Rounded to 65.
- Analogy: the café notebook copied at branches (repl-01, repl-03): the same picture for the same idea (copies of one
  log that lag). The bookmark is reused for read your writes, its idea in repl-03. The video uses three noticeboards;
  the lesson does not.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A stale read | The read starts after the write ends, and gets 100 | Sequence | Q4: checkout, leader, f2 and ledger talk in turns, and the order (ok before the read, change after it) is the point. Q1 to Q3 no |
| 2 The ladder | none (`no_figure`) | Table | Six models with the same three properties: a table (choose-a-figure, four or more items). Q7 (map) says a table is often better |
| 3 Serializable is not linearizable | T3 starts after T2 ends, and on the follower misses it | Compare | Q3: the same four transactions in two versions (follower, leader); the drawing shows the bars on one time axis and the read that differs |
| 4 CAP | During the cut, eu answers and loses 40, or refuses | Compare | Q3: the same requests in two modes. Q4 later in order. The copies have a place, but Q3 comes first |
| 5 PACELC | With both secondaries stopped, strict calls wait 2 s | Chart | Q1: five measured times to compare |

No isometric scene: Q6 is not the first "yes" for any part. `figshot.cjs cons-01`: 0 problems. Light and dark looked at.

## Measured facts (test Mac: Apple M2 Max; raw output in the scratch folder w-cons-01/run1)

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes 15 tests | 15 tests, 0 failures (13 + 2) | `./gradlew -q :sim:solutionTest --tests 'sfz.cons.l01.*'` |
| Stubs fail 15 tests (lab step 1) | 15 tests completed, 15 failed | `./gradlew -q :sim:test --tests 'sfz.cons.l01.*'` |
| `ModelsDemo` output of the five histories (part 1, part 2 table, quiz 1, 2, worked example) | As in the text; same in each run | `./gradlew :sim:demo -Pmain=sfz.cons.l01.demo.ModelsDemoKt -q` |
| `mine()` answer: `causal yes`, `sequential no` | As in the text | demo with `-Pargs=mine`, with the answer pasted in, then restored |
| `SnapshotDemo` 50 ms and 5 ms | As in the text | the two commands of box 3 |
| `CapDemo`: 40 lost, 55 kept, refused after 500 ms, 81 ms against 1 ms | As in the text (simulated times) | box 4 |
| MongoDB 9.0.9: `up --wait` 27 s; healthy `w:1` 1 to 6 ms, `w:majority` 1 to 7 ms; locked: `w:1` ok 9 to 12 ms, `WriteConcernTimeout` 2,015 to 2,024 ms, `local` 4400 in 3 to 6 ms, `majority` 9400 in 1 ms, `MaxTimeMSExpired` 2,006 to 2,011 ms | Three runs, each on a new set | box 5, run as `docker compose -p cons-01 -f env/mongo-rs.yml`, then `down -v` |

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| Sequential: Lamport 1979, not totally or sticky available, no real time | jepsen.io/consistency/models/sequential |
| Causal and read your writes sticky available; monotonic reads totally available; no model at or above sequential totally available | Jepsen pages causal, read-your-writes, monotonic-reads, models |
| Four session guarantees, Terry et al. 1994 | the paper at cs.cornell.edu (cs734 cache) |
| CAP statement, Brewer 2000, Gilbert and Lynch 2002 | Gilbert and Lynch, Perspectives on the CAP Theorem (2012), `pdftotext` |
| Single leader is neither CP nor AP | Kleppmann, "Please stop calling databases CP or AP" |
| Partition mode, ATM limit "k might be $200" | Brewer, CAP twelve years later (InfoQ) |
| PACELC, 2012, PA/EL and PC/EC labels, R + W > N not enough | Abadi, IEEE Computer, Feb 2012, `pdftotext` |
| Cassandra ONE, QUORUM, W + R > RF, last write wins | Cassandra 5.0 docs, architecture/dynamo |
| DynamoDB default eventual, `ConsistentRead`, GSI no, half the cost | AWS docs, HowItWorks.ReadConsistency |
| MongoDB local can be rolled back, majority durable, linearizable on primary for one document, use maxTimeMS | MongoDB 9.0 manual, read concern |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| Leader applies at 10 ms, f1 at 15 ms, f2 at 90 ms | Made-up numbers; the text uses the bars of the demo |
| About 70 ms between the US east coast and Europe | No source, no run |
| Spanner external consistency, FoundationDB strict serializable, CockroachDB short of strict, Oracle SERIALIZABLE is SI | No source read |
| MongoDB `w: majority` is the default since 5.0 | Not confirmed in the docs page read; the box sets `w` explicitly |
| Deeper: Cassandra LWT runs Paxos, MongoDB causal sessions, PostgreSQL `remote_apply`, Kafka `acks=all`, Bailis HAT, Elle | No source read in this session |
| Old worked example (Cassandra QUORUM refund race, LWT code) | Not run |
| Monotonic writes and writes follow reads checked by the lab | The lab checks two; the text names the four from the paper |

## Spoken lines of the old video (`consistency-models`, section 1)

No line is wrong against the new text. Notes for the owner:

1. "Picture three noticeboards in three rooms of a house." A different picture from the lesson (the café notebook at
   branches); not wrong.
2. "When the network splits the copies, no model at sequential or above lets every copy keep answering." Supported by
   the Jepsen map.
3. "Causal and the session promises can keep working, if a client keeps talking to the same copy." Supported (monotonic
   reads is even totally available).

## Checks

- `python3 site/validate.py content/lessons/cons-01.json`: 0 errors, 1 warning (the info line).
- `figshot.cjs cons-01`: 0 problems.

## Not tested

- The page in the site build (not run, as the task says).
- The Cassandra and DynamoDB rows of the table (docs only).
- The lab steps 3 to 5 with a half-done stub (which tests pass after each step).
