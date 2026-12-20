# msg-05 Producers I: keys, partitions and ordering (format 2)

Generator: `brief/gen/msg05.py`. Record: `content/lessons/msg-05.json`. Old record: format 1, 4 sections (2,393 words of
prose), a stepper, an aside, flashcards.

## What changed

- 6 parts, 1,946 words of prose (331, 335, 281, 368, 304, 327). Each starts with the answer and ends with one "Next action:".
- Part 1 (index 0) keeps the subject of the video `keys-partitions`: the key, murmur2, the sign bit, the remainder.
- The old section 1 had two concepts (the hash rule, and Math.abs plus other client libraries): now parts 1 and 3.
  The old section 4 had two (the choice of key, the fixed partition count): now parts 5 and 6.
- New: `format`, `before` (msg-03, msg-04), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: aside, stepper, flashcards, the Java/Kotlin twin code in the body.
- The msg track is `"pairs": true` in `content/course.json`, so the validator asks for Java and Kotlin twins: each try box
  gives the Java demo with its Kotlin twin (`alt`), the worked steps have `alt_code`, and `compare` has the java/kotlin shape.
  (`brief/LESSON2.md` says that no track is pairs today; the validator says msg is.)
- New demo (lab demo folder of this lesson, no test or solution changed): `SkewDemo.kt` and `SkewDemo.java`, which place
  100,000 payments on 12 partitions with the arithmetic of the producer, no broker. Parts 5, the worked example, the recap.
- New fact found in the runs: a demo run before the topic exists makes `accounts` with 1 partition (part 1).
- Minutes: 65, an estimate: 1,946 words (15) + try boxes (21) + lab 5 steps (15) + quiz (5) + drill (4) + video (6).

## Analogy

The coat rail of the lesson on Redis Cluster (a ticket always picks the same hook = hashing a key to a slot), with the café
notebook (= a log) on each hook. Both pictures are reused for the same ideas they have in earlier lessons. The picture breaks
at the change of the count: Redis keeps 16,384 hooks, the producer divides by the partition count. The old post-room
pigeonholes were a new picture for an idea that the course already pictures with the coat rail.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 The key picks the partition | Four steps turn acct-17 into partition 2 | Flow | Q5: one key goes through stages (bytes, hash, sign bit, remainder). Q1 no (no comparison of numbers), Q2 no (not the parts of one piece of data), Q3 no, Q4 no (no parties in turns) |
| 2 Order per key | Each account stays in order, the topic does not | Sequence | Q4: producer, two partitions and a consumer in turns; the order of sends and reads is the point |
| 3 Math.abs and other clients | Math.abs puts acct-17 in partition 0, not 2 | Compare | Q3: the same hash through two versions of step 3; the path ends at another partition |
| 4 Records with no key | With no key, 348 records go to one partition | Chart (bars) | Q1: four run lengths of one measured run to compare |
| 5 Choose the key | A merchant key puts 4 times the average on one partition | Chart (bars) | Q1: busiest and average counts for two keys, from `SkewDemo` |
| 6 Keep the count fixed | After 6 to 8 partitions, acct-1 writes to partition 6 | Compare | Q3: the topic before and after the change; the drawing shows the records split over two partitions |

No isometric scene: Q6 is never the first yes. The table of modes in part 4 is a Markdown table, not a figure.
`figshot.cjs msg-05`: 0 problems (one OFFCENTRE in the first draft of figure 6, fixed). Light and dark looked at, wide and phone.

## Measured facts

Test Mac: Apple M2 Max (`sysctl -n machdep.cpu.brand_string`), Docker Compose v5.1.4, `apache/kafka:4.4.0` of `env/kafka.yml`,
kafka-clients 4.4.0. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-05/run05/`.

How the commands ran: five writers share the computer, so the broker ran as `docker compose -p msg-05 -f env/kafka.yml
-f <scratch>/port.yml` with no host port (`ports: !reset []`). The demos hard-code `localhost:9092`, so each demo ran with the
same compiled classes and the same runtime classpath as `./gradlew :kafka:demo` (printed with an init script), with the `java`
of the broker image, inside the network namespace of the broker (`docker run --network container:msg-05-kafka-1`). The topic
commands ran as the text gives them, with the `-p` and `-f` above. `SkewDemo` needs no broker and ran with `./gradlew :kafka:demo`.

| Fact | Result | Command |
|---|---|---|
| Solution tests | 15 tests, 0 failures (KeyOrderingTest 6, KeyPartitionerTest 5, KeysOnBrokerTest 4), 45 s | `./gradlew -q :kafka:solutionTest --tests 'sfz.msg.l05.*'` |
| Stubs (lab step 1) | 13 of 15 fail; the murmur2 test and the sticky-runs test pass | `./gradlew -q :kafka:test --tests 'sfz.msg.l05.*'` |
| Box 1: hashes and partitions of acct-17, acct-42, acct-99, card-1; acct-18 = 212957696, partition 2 | as in the text; Java and Kotlin print the same | PartitionForDemo |
| Demo before the topic exists: `UNKNOWN_TOPIC_OR_PARTITION`, topic with 1 partition | seen in the first run | PartitionForDemoKt |
| Box 2: one partition per key, each key in order, 900 runs, break at read #100 (seq 5 after 990); partition 4 gets 3 accounts, partition 1 one | as in the text (Java: same partitions) | KeyOrderDemo keys |
| Box 4: no-keys runs: 200/348/348/104; 298/696/6; 317/348/335 (Kotlin, 3 runs); Java: 349/201/348/102 | text gives "3 or 4 runs" | KeyOrderDemo no-keys |
| ignore-keys: each account in partitions [0, 2, 5], no account in order, 4 runs | as in the text (Java run: [0, 1, 2]) | KeyOrderDemo ignore-keys |
| Box 5: merchant key skew 4.26 (busiest 35,460, average 8,333); account key 1.03 (8,550); Java twin 4.23 and 1.03 | two runs each, same numbers (fixed seed) | SkewDemo, SkewDemoKt |
| Box 6: after `--alter --partitions 8`, 5 of 10 accounts moved (acct-1, 2, 3, 6, 9), `acct-1 partitions [6]`; no warning from the command | as in the text | kafka-topics, PartitionForDemoKt, KeyOrderDemoKt |
| Defaults: batch.size 16384, linger.ms 5, adaptive true, availability timeout 0, ignore.keys false, metadata.max.age.ms 300000 | `ProducerConfig.configDef().defaultValues()` of kafka-clients 4.4.0 | `java -cp <jars> Defaults.java` |
| The warning on `auto.offset.reset=latest` and the advice `by_duration` | doc string of the config key in kafka-clients 4.4.0 | `Docs.java` |
| Arithmetic: 1871546916 % 6 = 0, 1294421753 % 6 = 5, 388934206 % 8 = 6, 6 of 24 hash values keep their partition | python3 | |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| librdkafka `partitioner` default `consistent_random` (CRC32); `murmur2_random` matches the Java producer | librdkafka CONFIGURATION.md (master) |
| KIP-794: slow brokers got more data, outgoing bytes 46826262 / 9207276 / 9004193; switch after batch.size bytes; the three configs and their defaults | KIP-794 wiki page |
| KIP-794's JIRA KAFKA-10888 is in the 3.3.0 release notes; KAFKA-8601 "Producer Improvement: Sticky Partitioner" is in 2.4.0 | archive.apache.org release notes 3.3.0 and 2.4.0 |
| KIP-480: stick to one partition until a new batch | KIP-480 wiki page |
| An explicit partition is used; else the key hash; javadoc still says round robin for no key | Kafka 4.4 javadoc of ProducerRecord |

## Lines with a source and no run

- librdkafka hashes with CRC32 by default (part 3, quiz 1): no librdkafka client in the labs.
- The KIP-794 test numbers (46.8 MB against about 9 MB) and the release numbers 2.4 and 3.3 (part 4).
- Kafka Streams needs co-partitioned topics (part 3, Go deeper): not run.

## Removed claims

| Claim | Reason |
|---|---|
| "about 500 payments a second if each takes 2 ms" with one partition | no run in this session |
| `RoundRobinPartitioner` can spread unevenly (KAFKA-9965) | no source read now |
| "With 100,000 accounts, each partition gets close to a sixth" | replaced by the SkewDemo measure (account key, skew 1.03 on 12 partitions) |
| The working out "well under a microsecond" of the old aside | no run |
| "The Try it's runs were about 32 KB, the cap" | the measured runs were 104 to 696 records of about 85 bytes, so not always the cap |

## Lab

No change to tests, solutions or exercise files. Added `SkewDemo.kt` and `SkewDemo.java` in `labs/kafka/src/demo/*/sfz/msg/l05/demo/`.

## Spoken lines of the old video `keys-partitions` (section 0)

No line gives a wrong number: acct-17 to partition 2, acct-42 to 3, acct-18 to 2, Math.abs gives 0, card-1 gives 5,
acct-1 from 2 to 6, about three keys in four, CRC32 in librdkafka all agree with the runs and sources. The video uses another
picture: "A post room solves this exact problem. Picture a wall of pigeonholes" and the clerks and boxes after it. The lesson
now uses the coat rail and the notebook. The owner decides if the video stays.

## Checks

- `python3 site/validate.py content/lessons/msg-05.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs msg-05 <scratch>`: 0 problems.

## Not tested

- The demos through `./gradlew :kafka:demo` against a broker on `localhost:9092` (the same classes ran in the broker's namespace).
- The page in the site build (not run, as the task says).
- A librdkafka client.
