# shard-02 Consistent hashing and virtual nodes (format 2)

Generator: `brief/gen/shard02.py` (with `brief/gen/shard02_ring.py`, the measured Cassandra output).
Record: `content/lessons/shard-02.json`. Test Mac: Apple M2 Max.

## What changed

- 4 parts, 1,445 words of prose (350, 367, 362, 366). Same subjects and order as the old lesson. Part 1 (index 0)
  keeps the subject of the video `consistent-hashing` (the ring, one token, virtual nodes).
- Removed: `opening`, `closing`, the aside, the stepper, `flashcards`. New: `format`, `before` (shard-01, repl-07,
  model-04), a figure per part, a try box per part (part 3 on a real three-node Cassandra 5.0.9 cluster),
  `analogy`, `in_your_world`, `mistake`, `compare`, a drill (write `ownerOf` and `preferenceList`).
- No lab code, test or solution changed. Lab: 4 steps, 3 hints.
- Minutes: 55, an estimate: prose 11, try boxes 17, lab 12, quiz 5, drill 4, video 4.7.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Ring | One token per node gives one node 44% of the ring | Chart (bars) | Q1: five measured shares, with the fair 16.7% as a reference |
| 2 Join | hash mod S moves 80,221 keys; 16 tokens move 17,842 | Chart (bars) | Q1: measured moved keys of five schemes, fair 20,000 as a reference |
| 3 Cassandra | The walk keeps the next three different nodes | Flow | Q3: one key goes through stages (token, then three nodes, a skip); no back-and-forth between parties, so not a sequence. The ring has no physical place, so no isometric scene |
| 4 Hot key | Ten suffixes cut the busiest key from 4,000 to 454 | Chart (bars) | Q1: two measured counts against the 1,000 a second limit of a partition |

The phone bars leave out the dashed reference (it crossed the labels). `figshot.cjs shard-02`: 0 problems; light and dark looked at.

## Measured facts (test Mac)

| Fact | Result | Command |
|---|---|---|
| Largest share, 1/4/16/64/256 tokens | 44.0 / 23.4 / 24.3 / 18.6 / 17.4%; node-C 1.6% with 1 token | `./gradlew -q :nosql:demo -Pmain=sfz.shard.l02.demo.RingBalanceDemoKt` |
| Keys moved when node-E joins 4 nodes | mod 80,221; ring 1 token 43,894 (all from node-D); rendezvous 19,897; jump 19,792; ring 16 tokens 17,842 (A 6,997, B 5,576, D 5,269) | `... RingJoinDemoKt` |
| Hot key, 6 nodes x 256 tokens, 20,000 writes | MERCH#M-0042 4,000; its node 6,777, others 2,489 to 2,906; 10 suffixes: busiest 454 | `... HotKeyDemoKt` |
| `cassandra.yaml` in `cassandra:5.0.9` | `num_tokens: 16`, `allocate_tokens_for_local_replication_factor: 3`, Murmur3Partitioner | `docker run --rm --entrypoint bash cassandra:5.0.9 -c "grep ..."` |
| Lab cluster ring (`-p shard-02`, `env/cassandra-cluster.yml`) | 3 nodes x 16 = 48 tokens, ReleaseVersion 5.0.9; token(A-1001) = -4994511478997274402; next tokens .4, .3, .3, .4, .2; getendpoints .4, .3, .2 | `nodetool status/ring/version`, `cqlsh token()`, `nodetool getendpoints` |
| Solution tests | 13 tests, 0 failures | `./gradlew -q :nosql:solutionTest --tests 'sfz.shard.l02.*'` |
| Stubs | 12 of 13 fail (`hash mod S` passes: `modOwner` is given) | `./gradlew -q :nosql:test --tests 'sfz.shard.l02.*'` |

Each run once; the demos have fixed seeds and MD5 positions. Cluster: `down -v` after the runs.

From sources read in this session (no run):

| Fact | Source |
|---|---|
| 256 tokens before 3.x; deterministic allocator; `2 * (RF - 1)` neighbours a token; repair grows with tokens; walk to distinct nodes; NetworkTopologyStrategy racks | Apache Cassandra docs, Dynamo architecture |
| 6 nodes, RF 3, LOCAL_QUORUM, 2 nodes down: 1 token 0% unreadable, 3 tokens 33.3% | The Last Pickle, vnodes article |
| Virtual nodes; preference list of distinct physical nodes; section 6.2 strategy 3 best balance | Dynamo paper (SOSP 2007) |
| 1,000 WCU / 3,000 RCU per partition; write unit 1 KB; random and calculated suffixes | DynamoDB developer guide: partition keys, write sharding |

## Removed claims

| Claim | Reason |
|---|---|
| TLP: migrate a cluster to fewer tokens with a new datacenter | Not needed; dropped from deeper |
| Jump hash paper reference (Lamping and Veach) | Not read in this session; sources capped at 5. The demo shows jump hash |
| Old scenario numbers of the Black Friday story beyond the demo | No run |

## Spoken lines of the old video now not supported

Video `consistent-hashing` (`videos/captions/ConsistentHashing.vtt`). The measured numbers match: 80%, 44%, 1.6%,
16.7%, 24.3%, 23.4%, 18.6%, 17.4%, 16 tokens.

1. "For six machines, the biggest gap averages about 41%." No run and no source read; not in the new text.
2. "Take key A-1001. Walk clockwise, and the first token is D's." and "A-1001 is one of them, so it moves to E." The
   new text uses A-1001 for the Cassandra ring (first token is node .4); the join demo counts keys, not A-1001.
3. The pizza with six friends is the video's picture; the text uses a clock face (the picture of the ring in
   shard-05). Same idea, two pictures: re-voice the analogy lines when the video is redone.

## Analogy

A clock face with marks on the rim (shard-05 uses the clock face for the ring, so one picture for one idea). It
breaks at a busy key: a gap counts places, not visits.

## Checks

- `python3 site/validate.py content/lessons/shard-02.json`: 0 errors, 1 warning (info line).
- `figshot.cjs shard-02`: 0 problems.

## Not tested

- The page in the site build. The tests after each lab step. The Cassandra box on another machine (tokens and
  addresses differ; the text says so). A node join or failure on the real cluster.
