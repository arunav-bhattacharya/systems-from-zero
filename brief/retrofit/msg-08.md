# msg-08 Consumer groups and rebalancing (format 2)

Generator: `brief/gen/msg08.py`. Record: `content/lessons/msg-08.json`. Old record: format 1, 4 sections, stepper, flashcards.

## What changed

- 5 parts, 1,446 words of prose (302, 290, 283, 289, 282).
- Part 2 (index 1) keeps the subject of the video `kafka-rebalance`: the handover in `onPartitionsRevoked`.
- The old section 4 had two concepts (the two clocks; static members): now parts 4 and 5, each with its own try box.
- New: `format`, `before` (msg-05, msg-07), `analogy`, `in_your_world`, `mistake`, a figure for each part. Removed: stepper,
  flashcards, opening, closing. Pairs track: Java demos with Kotlin `alt`, java/kotlin `compare` (a handover listener).
- Minutes: 60, an estimate: 1,446 words (11) + try boxes (20) + lab (15) + quiz (5) + drill (4) + video (5).

## Analogy

The coat rail of msg-05 with a notebook on each hook (partition), clerks who book the lines (consumers, as in msg-07 and
msg-10), and the bookmark (committed offset). Each hook belongs to one clerk; before a clerk lets go of a hook, she moves the
bookmark: the handover. Chosen because each picture already means the same idea in the track. The old restaurant waiters were
dropped: os-11 uses the restaurant for threads and epoll, and one picture must not carry two ideas. Breaks: Kafka members join
and leave by themselves; the coordinator only answers.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Group | Each join moves a few partitions, never splits one | State grid (timeline of owners) | Q5: the owners change in three steps; a row for each step shows which partitions moved. Q1 to Q4 no |
| 2 Handover | c1 commits before c2 gets the partitions | Sequence | Q4: c1, coordinator, c2 in turns; the order (revoke, commit, assign) is the point. The brief names the rebalance as a sequence |
| 3 Protocols | Eager hands back 12 partitions, the others 5 | Bars | Q1: one count for three modes |
| 4 Two clocks | A stuck loop loses its partition, then its commit fails | Sequence | Q4: the order of stall, leave, assign, failed commit |
| 5 Static members | A restart moves 3 partitions, static members none | Compare | Q3: the same restart in two versions |

No isometric scene: Q6 is never the first yes. `figshot.cjs msg-08`: 0 problems (two OFFCENTRE in the first draft, fixed; the
first draft of figure 1 had five accents, now one). Light and dark looked at, wide and phone.

## Measured facts

Test Mac: Apple M2 Max, Docker engine 29.5.3, `apache/kafka:4.4.0`, kafka-clients 4.4.0. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-05/run08/`. Broker `docker compose -p msg-08` with no host port; demos in
the broker's network namespace (see msg-05.md).

| Fact | Result |
|---|---|
| Solution tests | 16 tests, 0 failures (AssignorsTest 4, HandoverListenerTest 4, RebalanceOnBrokerTest 2 in 11.9 s, StickyAssignorTest 6) |
| Stubs | 16 of 16 fail |
| GroupDemo consumer, 3 runs | same moves each run: c1 all 6; c2 gets 3,4,5; c3 gets 2,5; 5 handed back; processed = topic (60/60, 120/120, 180/180). c2 got its partitions 0.1, 0.2 and 1.1 s after c1 gave them up. Run 1 printed one extra `c2 assigned [1]` at close |
| describe group of run 2 | no active members, CURRENT-OFFSET 20 in each partition, LOG-END 100 (later runs) |
| GroupDemo consumer nohandover | 440 processed, 240 in the topic; ERROR `Reconciliation failed` at close |
| GroupDemo eager, 3 runs | 12 handed back {c1=9, c2=3} each run; rounds at 3.0 to 3.1 s and 6.0 to 6.1 s |
| GroupDemo cooperative, 3 runs | 5 handed back each run; 3, 4, 5 without owner 3.0 s (3.0 to 6.0 s) each run |
| SlowConsumerDemo, 3 runs | stall at 2.3 s; c2 assigned at 7.9, 7.4, 7.4 s; c1 at 10.3 s: CommitFailedException (unknown member ID), LOST |
| RestartDemo dynamic, 3 runs | c2 gets P0 at 4.5/4.6/4.6 s, gives up P1 at 7.6/7.7/7.7, c1 gets P1 at 8.4 |
| RestartDemo static, 3 runs | c1 back with P0 at 7.3 s; c2 prints nothing |
| Client defaults | session.timeout.ms 45000, heartbeat.interval.ms 3000, max.poll.interval.ms 300000, group.protocol classic, partition.assignment.strategy [Range, CooperativeSticky] |
| Broker (kafka-configs --all) | group.consumer.session.timeout.ms 45000 (default); group.consumer.heartbeat.interval.ms 1000 here, default 5000 |

Sources read now: doc strings of kafka-clients 4.4.0 (`group.protocol`, `partition.assignment.strategy` "will use the
RangeAssignor by default", `session.timeout.ms` for the consumer protocol, `group.instance.id`, `max.poll.interval.ms`); Kafka
4.4 page "consumer rebalance protocol" (server computes the assignment, no global synchronization barrier, uniform default,
server side on since 4.0, client must set group.protocol=consumer).

## Lines with a source and no run

- A crashed member leaves its partitions unread up to the session timeout of 45 s (part 4).
- A static member that is away longer than the session timeout loses its partitions (part 5).
- `uniform` and `range` server assignors, `group.remote.assignor`, server side on since Kafka 4.0 (Go deeper).

## Removed claims

| Claim | Reason |
|---|---|
| 8 payments a second, 120 ms, 30 a second, 79,200 behind | invented numbers |
| Cooperative came with Kafka 2.4 as KIP-429 | no source read now |
| "A group of 100 members waits for the slowest" | no run, no source |
| The old outputs (200 of 120, gaps of the old runs) | new runs |

## Lab

No change to tests, solutions, exercises or demos.

## Spoken lines of the old video `kafka-rebalance` (section 1)

1. "It handles 8 payments a second, and 30 arrive. After an hour, it's 79,200 payments behind." Invented numbers, no run.
2. "Three consumers, 120 payments in the topic, and the group processes 200. Eighty of them twice." Not my run: the run on the
   test Mac gave 440 of 240; by the logic of the demo, 120 in the topic gives 220 (c2 rereads 60, c3 rereads 40).
3. The restaurant and waiters: the picture of os-11 for threads; the lesson now uses the coat rail and the bookmark.
4. "The group never gives a partition to its new owner until the old owner has revoked it." Each run showed this order; kept as
   observed, no source read.

## Checks

- `python3 site/validate.py content/lessons/msg-08.json`: 0 errors, 1 warning (info).
- `figshot.cjs msg-08`: 0 problems.

## Not tested

- The 45 s session timeout after a crash, and a static restart longer than 45 s.
- The demos through Gradle on macOS against `localhost:9092`.
- The page in the site build.
