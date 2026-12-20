# cons-04 Consensus with Raft (format 2)

Generator: `brief/gen/cons04.py`. Record: `content/lessons/cons-04.json`. Old record: format 1, 5 sections with an
opening, an aside, a 10-frame stepper, flashcards. No stage (another agent adds it).

## What changed

- 6 parts, 1,936 words of prose (291, 345, 336, 334, 302, 328). Each starts with the answer and ends with "Next action:".
- One running example: the café payment log `pay-1` to `pay-5` on n1 to n5 of the lab simulator. Each number of the
  parts comes from the four `RaftDemo` runs and the `MembershipDemo` runs.
- Part 2 (index 1) keeps the subject of the video `raft`: the election, terms, votes and random timers.
- The old section 5 (reads, membership, Kafka) is now two parts: safe reads (index 4) and membership (index 5).
  KRaft moved to cons-05, whose title names it; Go deeper points there.
- The stepper (a hand-made 10-frame story with made-up timer values 162 ms, 231 ms) is gone: each figure is now a
  sequence drawn from a measured run.
- New keys: `format`, `before` (cons-03, repl-01, dist-02), `analogy`, `in_your_world`, `mistake`, one figure per part.
  Removed: `opening`, `aside`, `stepper`, `flashcards`, `compare` (PostgreSQL next to Raft: no run and no source read).
- Lab: same files, same 14 tests, 5 steps, 3 hints. `needs` is `JDK 21` (no Docker: a plain simulator).
  The drill answer is read from the reference `RaftNode.kt` (`kfun`). No lab code, test or solution changed.
- Minutes: 65, an estimate: prose 15, try boxes 21, lab 15, quiz 5, drill 6, video 5 (4 min 54 s).

## Analogy

The café notebook copied at branches (repl-01: replication with one head clerk), now at five branches, with a shift
number for the term. The heartbeat is the hiker who texts "all good" (dist-02: failure detection). Both are the same
ideas in this lesson: a replicated log and a timeout on heartbeats. The old club-with-a-chair picture is dropped: the
club ballot already means Byzantine faults (dist-07), and one picture must not carry two ideas.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A log on five servers | Index 6 is on 3 of 5 logs, so it is committed | Anatomy | Q2: one piece of data (the replicated log) and its parts: index, term, entry, commit point. Q1 no: no numbers to compare |
| 2 Terms, votes, timers | n5 asks first, so n5 wins term 1 with 3 votes | Sequence | Q4: candidates and voters in turns; the order (who asks first) decides the winner. Shows a near split vote |
| 3 AppendEntries | pay-4 commits when 3 of 5 servers hold it | Sequence | Q4: reader, leader, two followers; the order append, replicate, ack, commit, reply is the protocol |
| 4 New leader has each commit | The cut-off leader drops pay-2 when it sees term 2 | Sequence | Q4: old leader, new leader, followers, reader; the order cut off, elect, commit, heal, drop matters |
| 5 Safe reads | A ReadIndex read waits for 3 of 5 to answer | Sequence | Q4: client, leader, two followers; the answer must come after the heartbeat round |
| 6 Membership | Two changes from one list let S1 overwrite a commit | Sequence | Q4: three leaders in three terms in turns; order is the bug |

No isometric scene: Q6 is never the first yes. `figshot.cjs cons-04`: 0 problems; light and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-cons-04/c4-*.txt`. The simulator has its own clock
and a seed, so each run printed the same timeline as the old lesson; no timing of the computer is in the text.

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes all 14 tests | 14 tests, 0 failures, 0 errors | `./gradlew -q :internals:solutionTest --tests 'sfz.cons.l04.*'` |
| The stubs fail all 14 (lab step 1) | 14 tests completed, 14 failed | `./gradlew -q :internals:test --tests 'sfz.cons.l04.*'` |
| election: n4 at 186 ms, wins at 192 ms; seed 7: n5 wins | as in the box | `RaftDemo election`, `election 7` |
| split: 330 elections in 10,000 ms, term 66, no leader | as in the box | `RaftDemo split` |
| replicate: n5/n3 at 191/192 ms, n5 wins at 204 ms; pay-1 12 ms, pay-3 32 ms, pay-4 18 ms, pay-5 326 ms; 152 messages, 16 lost; final logs | as in the text | `RaftDemo replicate` |
| partition: cut off 292 ms, n1 wins term 2 at 453 ms, pay-3 at 488 ms, heal 573 ms, drop at 608 ms; n2 prints leader term 1 commit 2 | as in the text | `RaftDemo partition` |
| 256 pairs of majorities of 5 share a server | all 256 | `MembershipDemo 'S1,..,S5 S1,..,S5'` |
| one change safe (80, 20 pairs); D and E: 3 of 64 disjoint; 3 to 5: 3 of 64 | as in the box | `MembershipDemo`, `'S1,S2,S3 S1,S2,S3,S4,S5'` |

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| Timeout 150 to 300 ms; no randomness more than 10 s; 5 ms randomness median 287 ms; Figure 8; no-op; serial numbers; ReadIndex and lease (section 8); joint consensus; snapshots (section 7); broadcastTime << electionTimeout << MTBF | Raft paper (extended), text read from `w-dist-05/raft.txt` |
| etcd: heartbeat 100 ms, election timeout 1,000 ms by default; election timeout at least 10 times the RTT | etcd v3.6 tuning docs (WebFetch) |
| 2015 bug: post by Ongaro, 9 July 2015, the scenario and the fix | raft-dev thread (WebFetch) |
| etcd-io/raft: leader and follower linearizable reads, lease reads depend on clocks, step down on lost quorum, leadership transfer, users | etcd-io/raft README (WebFetch) |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| 50 ms randomness: worst of 1,000 trials 513 ms; 12 to 24 ms gives 35 ms; broadcast 0.5 to 20 ms; timeout 10 to 500 ms | In the paper, but cut for length; the rule broadcastTime << electionTimeout << MTBF stays in Go deeper |
| etcd serves its default reads with ReadIndex | No source read |
| Kafka 4.0 (March 2025), `__cluster_metadata`, pull-based KRaft, DivergingEpoch | Moved to cons-05 (its title names KRaft) |
| Jepsen NATS JetStream lost 131,418 of 930,005 messages | No source read |
| 33 of 43 students; the CMU students found the 2015 bug; Paxos Made Live; Consul; DynamoDB uses Multi-Paxos; etcd 3.7 hardened ReadIndex | No source read, or a tangent |
| Multi-Paxos description and the PostgreSQL compare | Tangent / no source read |
| Stepper values (S3 timeout 162 ms and the others) | Made up, not a run |

## Spoken lines of the old video that the new text no longer supports

Video `raft` (`web/video/raft.vtt`):

1. "Think of a club with a minutes book. Each period of office has one chair, chosen by vote." The lesson now uses the café notebook; the club ballot means Byzantine faults in this course.
2. "Say n2's runs out first. It moves to term 2, and n1, n3 and n5 vote for it." Made up; the measured `partition` run elects n1 with n3 and n4.
3. "With 50, the worst of 1,000 trials took 513." True in the paper, not in the new text.
4. "One round of messages, disk writes included, takes 0.5 to 20 milliseconds." and "So it sits between 10 and 500 milliseconds." From the paper, not in the new text.

No spoken line is wrong about a run: the election (186, 187, 190, 192, 194 ms) and the split (330 elections, term 66) match.

## Checks

- `python3 site/validate.py content/lessons/cons-04.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cons-04`: 0 problems.

## Not tested

- The counts of lab steps 3 and 4 (2 pass, then 4 more) with a half-done stub: they follow from the test code.
- The page in the site build. Reads in the simulator (it has none): part 5 is from the paper and the README.
