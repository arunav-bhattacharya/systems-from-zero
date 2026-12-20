# msg-04 The cluster: KRaft, replicas and the ISR (format 2)

Generator: `brief/gen/msg04.py`. Record: `content/lessons/msg-04.json`. Old record: format 1, 3 long sections, a stepper.

## What changed

- 5 parts, where the old record had 3. Part 1 (index 0) keeps the subject of the video `kafka-isr`: leader, followers, ISR, HW.
  - 1 Three copies, one leader
  - 2 The high watermark marks committed (new part: the paper trace of the video)
  - 3 Controllers pick the leader: KRaft (also covers unclean election)
  - 4 acks=all needs a floor
  - 5 A dead follower holds the HW (new: a measured HW freeze)
- Pairs track: NewTopic in Java and Kotlin; AcksDemo in Java with its Kotlin twin.
- Box of part 4: a new step 5 sets the floor back to 2. With the floor at 3, KIP-966 stops the HW, so part 5 cannot show its jump.
- Analogy: the café notebook copied at branches, from repl-01. The managers agree by majority, the picture of cons-04. The ISR is the set of branches that keep up.
- No lab code, test or solution changed.
- Minutes 60, an estimate: about 1,700 words of prose (13 min), boxes 19, lab 15, quiz 5, drill 4, video 4.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 | Each broker leads one partition and follows two | Anatomy | Q2: the parts of one topic on three brokers |
| 2 | The producer waits until the HW passes its records | Sequence | Q1: the order of the messages is the idea |
| 3 | A voter takes over the metadata log in seconds | Sequence | Q1: kill, timeout, vote, new leader, in order |
| 4 | Below the floor, acks=all fails and acks=1 writes | Sequence | Q1: two sends and their answers, in order |
| 5 | The HW waits about 9 s for a dead follower | Flow | Q5: one partition goes through states over time |

No isometric scene: Q6 is never the first yes. figshot: 5 figures, 0 problems. I looked at the light and dark sheets, wide and phone.

## Measured facts (test Mac: Apple M2 Max)

- Cluster: Kafka 4.4.0, `labs/env/kafka-cluster.yml`, run with `-p msg-04` and ports 56190–56192.
- Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-01/m4-*.txt`.
- The override `port-c4.yml` also changes the PLAINTEXT_HOST listener of each node to 29092, 39092 and 49092 inside the container, advertised as kafka-N.
  - `AcksDemo` hardcodes `localhost:29092,...`, so it ran inside kafka-1 with the compiled demo classes on `/opt/kafka/libs/*`. It did not run through `./gradlew :kafka:demo`.
  - The WARN lines came from a run with `tools-log4j2.yaml`.
- The box commands ran through the same `docker compose -p msg-04 -f ... -f port-c4.yml` wrapper. For part 5, the script was copied in with `docker cp` and the kill was `docker kill`.

| Fact | Result |
|---|---|
| Layout: P0 leader 2, P1 leader 3, P2 leader 1, ISR full | box 1 |
| Broker defaults | heartbeat 2000, session 9000, default.replication.factor 1, min.insync.replicas 1, replica.lag.time.max.ms 30000, unclean false, imbalance check 300 s; ELR feature level 1 |
| Quorum | LeaderId 2, epoch 1, HW 66 → after the stop LeaderId 3, epoch 3, HW 94 → all LEO 120, lag 0 |
| Controller failover after a kill, 3 runs | 1.4–1.6, 2.6–2.9, 1.8–2.0 s (broker logs; fetchTimeoutMs=2000) |
| AcksDemo | offset 0; node 3 stopped → ISR 1,2, P1 leader 3→1, offset 1; floor 3 → 13 NOT_ENOUGH_REPLICAS in 10 s, then TimeoutException; acks=1 → offset 2; node 3 back → ISR full, offset 3; Kotlin offset 4 |
| HW after a kill of a follower, 3 runs | HW stays at the old value, ISR 1,2,3, then jumps by 3 with ISR 1,2, at 9–12 s |
| Lab | stubs: 12 of 13 fail; reference answer: 13 of 13 pass |

Sources read in this session:

| Fact | Source |
|---|---|
| "Only committed messages are ever given out", acks=all = current ISR, the floor applies only to acks=all, ISR removal by session timeout or replica.lag.time.max.ms, unclean default since 0.11.0.0 | Kafka 4.4 design docs |
| acks default all, delivery.timeout.ms 120000 | Kafka 4.4 producer configs |
| ELR definition, HW stops below the floor, KIP accepted, no release named | KIP-966 |

## Removed claims

- "acks=all is the default since Kafka 3.0": the 4.4 docs do not say it (video line, see below).
- "ELR on by default since 4.1", "4.0 shipped part of KIP-966", the TLA+ check by Jack Vanlightly: no source read. The text keeps only the measured feature level.
- The pause demo that gave `Elr: 2`: not run.
- "The controller moves a partition back to its preferred leader at the next balance check": only the 300 s setting was measured, so the claim is not in the text.

## Spoken lines of the old video `kafka-isr`

1. "acks=all has been the default since Kafka 3.0." No source read; the 4.4 docs give the default `all` with no version.

The other lines (HW = smallest LEO in the ISR, the 5→8 trace, unclean election off, the 9/7/9 check) match the text and the docs.

## Checks

- validate: 0 errors.
- figshot: 0 problems.
- Lab solution tests: 13 of 13 pass.
- Cluster: `down -v` done.

## Not tested

- The lag path (`replica.lag.time.max.ms`).
- Unclean election and an empty ISR.
- ELR.
- `./gradlew :kafka:demo` against the default ports.
- The NewTopic snippets (not compiled).
- The site build.
