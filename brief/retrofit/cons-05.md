# cons-05 Coordination services: ZooKeeper, etcd and KRaft (format 2)

Generator: `brief/gen/cons05.py`. Record: `content/lessons/cons-05.json`. Old record: format 1, 5 sections, an opening,
a stepper, flashcards. No stage (another agent adds it).

## What changed

- 6 parts, 2,084 words of prose (347, 349, 345, 386, 318, 339). Running example: the nightly job `settlement` on
  `pod-a`, `pod-b`, `pod-c` (the names of dist-05).
- Part 4 (index 3) keeps the subject of the video `leader-election`: fencing a leader that froze.
- Old section 1 (why borrow agreement) is part 1 with a table of the four tools (no figure). Old section 5 (Kafka and
  failures) is two parts: KRaft (index 4, now with the Raft words that moved from cons-04) and failures (index 5).
- Removed: `opening`, `stepper`, `flashcards`, the `compare` (ZooKeeper next to etcd: now the table of part 1).
- Lab: same files, same 12 tests, 5 steps, 3 hints; `needs` is `JDK 21`. Drill answer read from the reference
  `Election.kt` (`kfun`). No lab code, test or solution changed.
- Container names in the boxes are `cons05-*` (old: `sfz-*`), so a second writer or a learner's other lab does not clash.
- Minutes: 70, an estimate: prose 16, try boxes 22, lab 15, quiz 5, drill 5, video 4.7.

## Analogy

Anna and Ben and the office that lends the one pen for 10 minutes, with a number on each loan (dist-05: a lease and a
fencing token). The office also keeps the staff list (sessions) and calls the next cashier (watch). Same ideas as
dist-05, so the same picture. The old post-office ticket machine is dropped: the post office clerk means one thread
in this course.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Four tools | (no figure) | Table | Four tools with the same properties in two products: a table (question 1 of the method: no relation a drawing adds) |
| 2 ZooKeeper | An ephemeral znode lives until its session expires | Flow | Q5: one znode changes state (created, orphaned, expired, next name). Q4 no: one thing, not parties in turns |
| 3 etcd | CreateRevision 2 is the order of the first put | Anatomy | Q2: one piece of output (`get -w fields`) and its parts |
| 4 Election and fencing | The ledger refuses token 1 after it saw token 2 | Sequence | Q4: pod-a, coordinator, pod-b, ledger in turns; order (freeze, lease end, new leader, late write) is the point |
| 5 KRaft | LeaderEpoch is the term of the Raft group | Anatomy | Q2: one piece of output (`describe --status`) and its parts mapped to Raft words |
| 6 Failures | One cut link left etcd with no writes for six minutes | Sequence | Q4: three etcd nodes vote in turns; the tie is an order of votes |

No isometric scene: Q6 is never the first yes. `figshot.cjs cons-05`: 0 problems (after two OFFCENTRE fixes);
light and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max, Docker)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-cons-04/` (`zk-*.txt`, `etcd2-run.txt`,
`etcd-takeover.txt`, `kraft*.txt`, `c5-*.txt`).

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes all 12 tests | Coordinator 5, Election 5, FencingProperty 2 (200 tries): 0 failures | `./gradlew -q :sim:solutionTest --tests 'sfz.cons.l05.*'` |
| Stubs fail all 12 | 12 tests completed, 12 failed | `./gradlew -q :sim:test --tests 'sfz.cons.l05.*'` |
| ZooKeeper 3.9.6 box: names, cZxid 0x4, cversion 4, next name n-0000000002, `[]` after 40 s | as in the box | box, container `cons05-zk` |
| Negotiated session timeout 30,000 ms; znode gone after 32, 32, 30 s | three runs, poll each second | `zkCli.sh` log, loop of `ls` |
| tickTime 2000 in the image | `/conf/zoo.cfg` | `docker exec cat` |
| One watch event (NodeChildrenChanged) for two creates | 1 event | `ls -w` in an interactive zkCli |
| etcd 3.7.3 box: Revision 3, CreateRevision 2, ModRevision 3, Version 2, rev 2 value 1.09, SUCCESS/FAILURE, PUT then DELETE after the 10 s lease | as in the box | box, fresh container `cons05-etcd` |
| Election: revisions 7 and 8; clean stop takeover within 1 s; crash takeover 55, 58, 58 s; pod-c revision 10 | three runs | box, `cons05-pod-*` |
| Fencing sequence times (1,200, 4,000, 4,002, 4,010, 7,200 ms; tokens 1, 2) | the test asserts them and passed | `ElectionTest` |
| Worked example: `UPDATE ... token <= 8` gives `UPDATE 1`, then `token <= 7` gives `UPDATE 0` | as in the text | psql in a throwaway `postgres:18` container |
| KRaft (Kafka 4.4.0, `docker compose -p cons-05 ... -f port.yml`, ports 56140-56142): leader 2, epoch 1, HW 78, LEO 80; after stop of the leader: leader 1, epoch 2, HW 96, node 2 LEO -1 lag 99; create with one node left: TimeoutException after 60 s | as in the text | box; `down -v` after |

Images `zookeeper:3.9.6` and `gcr.io/etcd-development/etcd:v3.7.3` were not on the Mac and were pulled (the versions of
the old lesson; they are not in `labs/env`). All `cons05-*` containers and the `cons-05` compose project were removed.

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| Ephemeral znodes, 10-digit sequence, one-time watches, timeout 2 to 20 times tickTime, persistent recursive watches since 3.6, stale reads and `sync` | ZooKeeper 3.9 Programmer's Guide |
| Revision per change or transaction; watch ordered, unique, reliable, not linearizable, about 10 ms; linearizable reads by default, serializable optional | etcd v3.6 API guarantees |
| Go client Session default TTL 60 s; `Election.Rev` is the create revision | pkg.go.dev concurrency |
| etcd 3.4.3: KV linearizable; locks with 1 to 3 s TTL fail after some minutes; about 18% of acknowledged updates lost with 2 s TTL; fencing with the revision | Jepsen etcd 3.4.3 |
| jetcd 0.6.0 to 0.8.2 retries non-idempotent requests; double execution, lost updates, failed-but-committed; workaround `retryMaxAttempts(0)`; no patch named | Jepsen jetcd 0.8.2 |
| Cloudflare 2 November 2020: switch partial for 6 minutes, node 1/node 3 cut, ties, read-only, replica promotion, rebuild bug, 6 h 33 min, 75%, omission fault | Cloudflare blog, 27 November 2020 |
| Kafka 4.0 (18 March 2025) runs without ZooKeeper | Kafka 4.0.0 announcement |
| Epoch = term, high watermark, observers, pull-based fetch, DivergingEpoch | KIP-595 |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| Chubby (2006): lock service over a Paxos library, five servers, locks held for hours | No source read |
| ZooKeeper write rate 21,000/s on 3 servers to 8,000 on 13; etcd 1.6 ms write, 0.7 ms read, 0.3 ms serializable | Not measured, no source read |
| ZooKeeper from Yahoo, etcd from CoreOS, Consul from HashiCorp; Consul read modes; HBase and Flink use ZooKeeper | No source read, or a tangent |
| jetcd 0.8.5 retries only safe operations | The Jepsen report names no fixed version |
| Dashboard 80 times slower (Cloudflare) | In the source; cut for length |
| `__cluster_metadata` as the name of the log | KIP-595 says the name is not part of the proposal; not checked in the run |
| etcd 3.7 removed the v2 API; 3.7 puts lease revocation first | No source read |
| "Kafka used ZooKeeper until 3.9" and the `/controller` znode | No source read |

## Spoken lines of the old video that the new text no longer supports

Video `leader-election` (`web/video/leader-election.vtt`):

1. "Picture the ticket machine at a busy post office." The post office clerk is one thread in this course; the lesson now uses the office that lends the pen (dist-05).
2. "Job A got 7, job B 9, job C 11." The box gives 7 and 8, then 10 for pod-c.
3. "After a crash in the lesson's run, the next job waited 56 seconds, the rest of a 60-second lease." Now 55, 58 and 58 seconds.
4. "Each key is tied to a lease, ten seconds here." The `etcdctl elect` lease is 60 s and the lab lease is 3 s.
5. "etcd deletes job A's key, as change number 12" and "a new key at revision 13". Not in any run.

## Checks

- `python3 site/validate.py content/lessons/cons-05.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cons-05`: 0 problems.

## Not tested

- The interactive watch of part 2 as two terminals: I fed `ls -w` to zkCli through stdin; one event came.
- Lab step counts with a half-done stub. The quiz "jetcd" try box is a paper exercise.
- `docker compose ... up` with the default project of the box, and a crash (`kill`) of a KRaft leader: only `stop`.
