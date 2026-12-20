# shard-05 Inside a Cassandra cluster: the token ring, gossip and failure detection (format 2)

Generator: `brief/gen/shard05.py`. Record: `content/lessons/shard-05.json`. No stage (not asked in this batch).

## What changed

- 6 parts (was 5), 1,956 words of prose (320, 334, 349, 305, 334, 314). The old gossip section is split: gossip
  (part 3, index 2, keeps the video `cassandra-gossip`) and the restart with generation and seeds (part 4).
- One running example: `payments.balances` on the lab cluster, account `A-2002`.
- New keys: `format`, `before` (shard-02, repl-07), `analogy`, `in_your_world`, `mistake`; `compare` is now a table.
  Removed: `opening`, `closing`, `flashcards`, the steppers, the aside (SWIM moved to Go deeper, in two sentences).
- Lab: same files and 22 tests; no lab code, test or solution changed. `needs` is now `JDK 21` (the tests need no Docker).
- Minutes: 75, an estimate: prose 15, try boxes 28, lab 15, quiz 5, drill 5, video 4.5, worked example 3.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 The full map | Each node holds the full map, so none asks a leader | Compare | Q3: the same cluster in two versions; the drawing shows the arrows to one leader against no arrows. Q1, Q2 no |
| 2 Key to nodes | A-2002 hashes to one token, and the walk gives 3 nodes | Flow | Q5: one key goes through stages (key, token, next token, walk). Q4 no: no parties talk |
| 3 Gossip | Two nodes swap digests, and only the new states travel | Sequence | Q4: two nodes, three messages, the order Syn, Ack, Ack2 is the protocol |
| 4 Restart | The generation comes first, then each version | Anatomy | Q2: one piece of data (the gossipinfo block of cass3) and its parts |
| 5 Phi | Phi grows with the silence and passes 8 near 20 s | Chart (bars) | Q1: six measured phi values against a threshold |
| 6 Write and read | Two confirmations of three answer a QUORUM write | Sequence | Q4: client, coordinator and two replicas in turns; the order (ack 2 before cass3) is the point |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs shard-05`: 0 problems; wide and phone,
light and dark looked at.

## Measured on the test Mac (Apple M2 Max), Cassandra 5.0.9 (`cassandra:5.0.9`, labs/env/cassandra-cluster.yml)

Project `docker compose -p shard-05` (no host ports in this file, so no port file was needed); `down -v` at the end.
Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-shard-05/s05/`.

| Fact | Result | Command |
|---|---|---|
| Start time of the cluster | 3 min 24 s | `up -d --wait` (one run) |
| Same host IDs, 16 tokens, Owns 100% on cass1 and cass2 | yes; addresses 172.22.0.2/3/4 | `nodetool status` |
| `system.local`: release 5.0.9, generation 1797777571 | yes | cqlsh |
| `generatetokens -n 6 -t 16 --rf 3`: max 1.02 min 0.98 | same in two runs | box 2 |
| 48 ranges; tokens of A-1001, A-2002, M-0042; replicas of A-2002 cass2, cass1, cass3 | yes, two runs | box 2, `nodetool ring` |
| gossipinfo block of cass3 (versions 2, 88, 89, 95, 134; heartbeat 157) | yes | box 3 |
| Heartbeat 158, 165, 171 over two 5 s waits (second run 324, 330, 335) | about 1 a second | box 3 |
| Spread demo medians 2, 4, 6, 8; messages 18 to 18,000 | two runs, same | `GossipSpreadDemoKt` |
| After stop: heartbeat 2147483647, STATUS shutdown; cass1 and cass2 DOWN within 1 ms | yes, two runs | box 4 |
| After start: generation 1797777847, heartbeat 25 (second run 1797778385, 24); `has restarted, now UP` | yes | box 4 |
| DOWN after a freeze | 20.3, 19.5, 19.8, 19.7 s (four runs) | box 5 |
| Phi of cass3 rises about 0.42/s; phi of cass2 under 0.05 | yes | box 5 |
| cass2 convicts 1.1 s before cass1 (run 1); runs 2 and 3: 0.04 s and 0.1 s apart | yes | grep `is now DOWN` on both nodes |
| Local pause line 22.9 s (others 22.2, 22.7, 22.2) | yes | box 5 |
| `phi_convict_threshold` commented at 8, `max_hint_window: 3h`, `write_request_timeout: 2000ms`, `allocate_tokens_for_local_replication_factor: 3` | read in the image's cassandra.yaml | grep |
| QUORUM write: cass1 ack, Request complete at 28 ms, cass3 receives after | yes (second run 15.6 ms total) | box 6 |
| QUORUM read: digest from cass1, no cass3 line, 7.4 ms | yes (second run 6.2 ms) | box 6 |
| ALL with cass3 stopped: `Cannot achieve consistency level ALL`, required 3, alive 2; QUORUM succeeds | yes | cqlsh |
| Lab: solution 22/22 pass; stubs 21 of 22 fail | yes | `solutionTest`, `test` |

From sources read now: window 1,000, PHI_FACTOR 1/ln 10, initial and max interval 2 × gossip interval
(FailureDetector.java, cassandra-5.0 branch); a seed does not bootstrap (StorageService.shouldBootstrap); KRaft has
one active controller with hot standbys (Kafka 4.1 docs).

## Removed claims

| Claim | Reason |
|---|---|
| A 1,000-node map is a few hundred KB | no run |
| HBase uses a master | no source read |
| 6 nodes with random tokens: 24.3% of the ring, 1.46 times the average | old number, not run again |
| Akka uses 8 and suggests 12 on AWS | no source read |
| The Java driver 4.x routes prepared statements by token, judges liveness from connections | no source read, no run |
| A new self-seeded node answers reads with empty rows | not run; text says it joins with none of the data of its ranges |
| SWIM numbers (2 messages per member, 1.6 rounds), Lifeguard 50 times | no source read; Go deeper names the paper only |
| Cassandra 6.0 "in alpha" with CMS | dated status; Go deeper says only that cassandra6.yml exists and was not run |

## Spoken lines of the video `cassandra-gossip` that the new text no longer supports

1. "In the lab, cass3 came back with a bigger generation and heartbeat 32" — the runs now give heartbeat 25 and 24.
2. "or it skips copying its data and answers reads with empty rows" — the text keeps "joins with none of the data of its ranges"; empty reads were not run.
No line names a key or a date; the protocol lines agree with the text.

## Checks

- `python3 site/validate.py content/lessons/shard-05.json`: 0 errors, 1 warning (info line).
- `figshot.cjs shard-05`: 0 problems.

## Not tested

- The lab stubs filled in step by step (the counts 6, 7 come from the test classes).
- `nodetool listpendinghints` printed no hints on cass2 right after a QUORUM write with cass3 down; the hint claim
  stays as the `max_hint_window` setting only.
- The page in the site build.
