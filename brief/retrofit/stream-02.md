# stream-02 Schemas, Connect and change data capture (format 2)

Generator: `brief/gen/stream02.py`. Record: `content/lessons/stream-02.json`. Old record (format 1): 4 sections with an
opening, a closing, two steppers, flashcards. The lesson is marked `pairs` in `content/course.json`, so each Java demo
keeps its Kotlin twin as `alt`, and the compare has the java/kotlin shape.

## What changed

- 4 parts, 1,332 words of prose (343, 320, 308, 361). Part 4 (index 3) keeps the subject of the video `cdc-outbox`.
- Part 1 has a new try box: a plain Debezium connector on `payment` (`topic.prefix` `cdc`), an INSERT and an UPDATE, and
  the two change events read with the console consumer. The old box only listed plug-ins and topics.
- New fact from that run: the update event has `"before":null`, because `payment` has the default replica identity.
- The old part 3 claim "renaming a nullable column passes FORWARD" was not run; the text now gives the runs: FORWARD
  accepts a schema without a nullable field, refuses a rename of `amount`, refuses a drop of `amount` and refuses a change
  of `amount` to a nullable type (TYPE_MISMATCH). The worked example is new ("Rename a column under FORWARD") and uses
  these runs: under FORWARD a required field cannot leave the topic.
- Removed (no run, no source read now): KIP-939 "still hasn't shipped" (its page says Accepted, with no release named),
  KIP-1209 and `connect-internal-topics.sh` as a 4.4 addition (the script exists in the 4.4.0 image, but the KIP was not
  read), the S3 data lake framing, "forty tables times six readers".
- The drill answer is `readProblems` read from the solution file (Kotlin only, `solo`: the lab has no Java twin of it).
  The compare reads `authorize` from `OutboxDemo.java` and `OutboxDemo.kt`.
- Lab: same files, same 15 tests, 4 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,332 words (10.2), try boxes (19), lab 4 steps (12), quiz 5, drill 5, video 4.6. Total 56.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Connect runs the follower | The update event carries no old row by default | Anatomy | Q2: one piece of data (the change event of the box) and its parts. Q1 no |
| 2 Schema and registry | Five bytes in front of the data name its schema | Anatomy | Q2: one record value and its three parts |
| 3 Who upgrades first | The registry refuses v3 with HTTP 409 | Sequence | Q4: the demo and the registry in turns; the order (v1, v2, check v3, 409) matters. The mode list is a Markdown table in the text, not a figure |
| 4 Outbox | The event leaves only after its payment commits | Sequence | Q4: payment code, PostgreSQL, Debezium and Kafka; an outbox write and relay, as the brief asks |

No isometric scene: question 6 is not the first "yes" for any part. figshot: 0 problems; wide, phone, light and dark
looked at.

## Analogy

The clerk of stream-01 who copies the café notebook with a bookmark (CDC); Connect as an agency of such clerks; the
catering form with numbered boxes of enc-02 for the schema, with a front desk that keeps each version of the blank form
(the registry); a carbon-copy sheet for the outbox (the picture of the video `cdc-outbox`, not used elsewhere in the
course). Each picture keeps its idea from earlier lessons.

## Measured facts

Test Mac: Apple M2 Max. `env/kafka.yml` with profiles `schemas` and `cdc` (Kafka 4.4.0, Schema Registry 8.4.0,
PostgreSQL 18.7, `quay.io/debezium/connect:3.7.1.Final`), run as `docker compose -p stream-02 -f env/kafka.yml -f
<scratch>/port02.yml` with ports 56310 to 56313 and the advertised listener on 56311, removed with `down -v`. The Java
demos `RegistryDemo` and `OutboxDemo` ran as copies in the scratch folder with the ports changed (javac against the
demo classpath of `:kafka`), from `labs/kafka`. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-stream-01/r02_*.txt`.

| Fact | Result | Command |
|---|---|---|
| 15 solution tests pass; 15 stubs fail | 8 + 7 pass; 15 completed, 15 failed | `:kafka:solutionTest`, `:kafka:test` with `--tests 'sfz.stream.l02.*'` |
| Connect 4.3.1 in the image; POST 201; events `op` c and u, `txId` 769 and 770, `before` null; `connect-offsets` 25 partitions, compact; configs and status compact | as in the text | try of part 1 (with my ports) |
| `offset.flush.interval.ms=60000` in the worker config of the image | `/kafka/config/connect-distributed.properties` line 67 | `docker compose exec connect` |
| AvroEvolutionDemo: 16 bytes, 21 with prefix, v1 and v2 read, v3 fails, COMPATIBLE and INCOMPATIBLE | same output from the Java and the Kotlin demo | `./gradlew :kafka:demo -Pmain=...AvroEvolutionDemo` and `...Kt` |
| RegistryDemo: BACKWARD, id 1, true, id 2, false with READER_FIELD_MISSING_DEFAULT_VALUE, 409 with 40901, versions [1,2] | as in the text (two runs) | Java copy |
| FORWARD: drop nullable `note` true; rename `amount` false; add nullable `amount_minor` true; `amount` to nullable false (TYPE_MISMATCH); drop `amount` false | as in the text | curl to the registry, `r02_forward.txt`, `r02_worked.txt` |
| Slot by hand: transaction 771 with two inserts; the rollback absent | as in the text | try of part 4 |
| OutboxDemo: HTTP 201, one event for the run, key `acct-17`, headers `id` and `eventType`; offset 0 is the psql outbox row | as in the text | Java copy, console consumer with headers |

A first run of part 1 used `topic.prefix` `pg`, the prefix of `outbox-connector.json`. The two connectors then fought over
one JMX name, and `OutboxDemo` saw 0 events. The box now uses `cdc`, and the full sequence ran again on a fresh stack.

Sources read in this session:

| Fact | Source |
|---|---|
| REPLICA IDENTITY DEFAULT records the old primary key, FULL all columns; a column is logged only if it changed or is stored out of line | PostgreSQL 18, ALTER TABLE |
| Wire format byte 0, 4-byte schema id; subject `<topic>-value` by default; serializers and Connect converters register schemas by default | Confluent, formats, serializers and deserializers |
| The modes, their checks and the upgrade order; Kafka Streams supports only BACKWARD and FULL families | Confluent, schema evolution and compatibility |
| Outbox router: topic `outbox.event.<aggregatetype>`, key `aggregateid`, value `payload`, header `id`, DELETE filtered out | Debezium, outbox event router |
| Initial snapshot and `op` r (Go deeper no longer, but part 1) | Debezium, PostgreSQL connector |

## Not tested

- The Kotlin twins `RegistryDemoKt` and `OutboxDemoKt` against live services (the ports are constants in the source; only
  the Java copies ran). `AvroEvolutionDemoKt` ran.
- The learner commands with the default project and ports 9092, 8081, 8083, 5433.
- The Avro converter in a connector (Go deeper says what the docs say).

## Video `cdc-outbox` (section 3): spoken lines that are now wrong or not in the lesson

- "Insert the outbox row, event e-66 for account acct-17", "e-77", "e-88": ids of the video; the lesson uses `pay-1` and
  random UUIDs. Not wrong, but not in the lesson.
- "In Java and Kotlin, it's one transaction with two inserts, and one commit." Correct for this pairs lesson.
- No line gives a number that the runs contradict: "once a minute" matches `offset.flush.interval.ms=60000`, and the
  transaction id 771 of the video matched the run.
