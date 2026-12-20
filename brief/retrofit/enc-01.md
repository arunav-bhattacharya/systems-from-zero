# enc-01 From objects to bytes: JSON, binary formats and serializers (format 2)

Generator: `brief/gen/enc01.py`. Record: `content/lessons/enc-01.json`. No stage.

## What changed

- 5 parts, 1,614 words of prose (289, 346, 314, 323, 342). Each part starts with the answer and ends with one "Next action:" line.
- One running example: the authorization of 40.00 EUR at Fern Bakery, id 1849204436731904017 (`Authorization.SAMPLE`).
- Part 3 (index 2) keeps the subject of the video `encodings`: a 64-bit id that JSON rounds.
- New demo `labs/flow/src/demo/kotlin/sfz/enc/l01/demo/UnknownFieldDemo.kt` (Jackson on an unknown and a missing field).
  No lab code, test or solution changed.
- Minutes: 60, an estimate: 1,614 words (12.4), try boxes 16, lab 5 steps 15, quiz and guess 6, drill 4, video 4.3 = 58, rounded to 60.
- Analogy: packing for a move (a fridge note "pans: left cupboard" is a reference; you pack the pans and label each one).
  A daily scene nearest to the topic: an address that means nothing in a new place, values that travel, labels that
  cost room. No earlier picture of the course covers references or encoding.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Web of addresses | Three fields of the payment hold addresses, and an address means nothing in another process | Anatomy | Q2: one object and its parts (values and references). Q1 no: no numbers to compare |
| 2 Java serialization | The class that the bytes name runs its readObject before your cast fails | Sequence | Q4: your code, the stream and the class in turns; the order (readObject before the cast) is the point |
| 3 JSON rounds | Near the payment id the doubles are 256 apart, so 4017 becomes 4000 | Anatomy (number line) | Q2: one value and where it sits among its neighbours. Q1 no: the reader does not compare sizes |
| 4 No schema | One new field passes one reader and breaks the other | Compare | Q3: the same document read in two versions; the path ends in a different place |
| 5 Binary JSON | The field names are more than half of the payment in each format that keeps them | Chart (bars) | Q1: six sizes to compare |

`node site/figshot.cjs enc-01`: 0 problems. Light picture looked at; dark from the same run.

## Measured facts (test Mac: Apple M2 Max, JDK 25.0.5, Node 24.18.0, Jackson 2.23.0, MongoDB 9.0.9)

| Fact | Result | Command |
|---|---|---|
| 16 solution tests pass | 5 + 6 + 5, 0 failures | `./gradlew -q :flow:solutionTest --tests 'sfz.enc.l01.*'` |
| Stubs: 16 of 16 fail (lab step 1) | 16 completed, 16 failed | `./gradlew -q :flow:test --tests 'sfz.enc.l01.*'` |
| 309 bytes, `ac ed 00 05`, AuditHook runs before ClassCastException, filter REJECTED | as in the text | `SerializationDemoKt` |
| 1849204436731904017 read as a double = ...904000; only 2^53+1 changes | as in the text | `BigIdDemoKt`, and `node -e` (also ...904100 -> ...904000) |
| `math.ulp` 256.0; id / 2^53 = 205.3 | as in the text | python3 |
| UnrecognizedPropertyException; KotlinInvalidNullException | as in the text | `UnknownFieldDemoKt` |
| Node keeps tipMinor (200, 6 keys); 3,000 random bytes -> 4000 Base64 characters; BigInt keeps the digits | as in the text | node, shell |
| JSON 116, CBOR 85, MessagePack 84, Java 309, JSON array 61, MessagePack array 39 (three runs, same) | as in the text | `SizesDemoKt` |
| BSON 123 bytes with no `_id` (140 with it) | `$bsonSize` | `docker compose -p enc-01 -f env/mongo.yml` on port 55720, `down -v` after |
| Filter questions (worked example), REJECTED with no `java.lang.String` and with `maxdepth=2` | as in the text | scratch Java programs `AskFilter`, `AskFilter2`, `Rej` against the solution classes |

Facts from sources read in this session, no run: CVE-2015-4852 (cve.org record), RFC 8259 section 6 (interoperable
range), JSON Schema `additionalProperties` default, CBOR is RFC 8949, the filter pattern syntax (JDK 25 API page).

Dropped: nothing of the title.

## Video `encodings` (section 2): spoken lines that the lesson no longer gives

- "Twitter hit this with the numbers of its posts, and added a second field holding the same number as text." No source read; not in the lesson.
- The other lines agree with the runs (116 bytes, 4017 -> 4000, steps 256 apart, 2^53+1, 4100 -> 4000, Base64 3 KB -> 4 KB).

## Not tested

The Node commands of the try boxes need Node on the learner's machine.
