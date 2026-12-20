# enc-02 Schemas that evolve: Protobuf, Avro and compatibility (format 2)

Generator: `brief/gen/enc02.py`. Record: `content/lessons/enc-02.json`. No stage.

## What changed

- 4 parts (the old 4 sections, same order), 1,387 words of prose (335, 370, 315, 367). Each starts with the answer and
  ends with one "Next action:" line. Removed: `opening`, `closing`, `flashcards`, the stepper of part 1, the aside.
- Part 1 (index 0) keeps the subject of the video `protobuf-wire`: field numbers, keys, varints, 42 bytes.
- Running example: the payment of enc-01 (id 1849204436731904017, Fern Bakery, 4000, EUR, card/3ds).
- Analogy: the cafe catering form with numbered boxes, the picture of the video `protobuf-wire` (blank form = schema,
  box number = field number). It is the picture that the reader already knows for this idea, and it does what the
  system does (skip a new box, misread a reused box). It breaks for Avro, and the text says so.
- No lab code, test, solution or demo changed. Minutes: 55, an estimate: prose 10.7, try boxes 16, lab 15, quiz and
  guess 6, drill 4, video 4.5 = 56.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Protobuf bytes | Each field is a key and a value, and the key holds the number of the field, not its name | Anatomy | Q2: one piece of data (42 bytes) and its parts. Q1 no: no sizes to compare in this part |
| 2 Unknown fields | Old code that keeps the unknown field passes it on, and a parser that drops it erases the score | Compare | Q3: the same update in two versions (normal parser, discarding parser); the path ends at 87 or 0 |
| 3 Avro | Avro bytes read with the wrong schema give a wrong value and no error | Compare | Q3: the same bytes, right and wrong schema. Q2 no: the claim is about the read, not the parts of the bytes |
| 4 Registry | Each step passes BACKWARD, and v3 still cannot read v1 | Flow | Q5: one schema through versions v1, v2, v3. Q4 no: no parties in turns |

`node site/figshot.cjs enc-02`: 0 problems. Light and dark pictures looked at.

## Measured facts (test Mac: Apple M2 Max, JDK 25.0.5, protobuf-java 4.36.2, Avro 1.12.2)

| Fact | Result | Command |
|---|---|---|
| Solution: 21 tests pass | Varint 6, ProtoCodec 8, RegistryGate 7, 0 failures | `./gradlew -q :flow:solutionTest --tests 'sfz.enc.l02.*'` |
| Stubs: 21 of 21 fail | 21 completed, 21 failed | `./gradlew -q :flow:test --tests 'sfz.enc.l02.*'` |
| 42 bytes, keys 08 12 18 22 2a 2a, 4000 = a0 1f; id 10 B (int64) / 9 B (fixed64), -1 11 B / 2 B, with key | as in the text | `ProtoBytesDemoKt` |
| v2 44 bytes ending 30 57; unknown [6]; 87 kept; 0 with DiscardUnknownFieldsParser; reused 3 -> 150 | as in the text | `UnknownFieldsDemoKt` |
| Avro 38 bytes; default "card" filled; `missing required field channel`; wrong schema `amountMinor: 11`; 1,000 records 38,336 bytes, `Obj` 1 | as in the text | `AvroDemoKt` |
| Compatibility table of 7 changes; chain yes, yes, no; STRING vs INT | as in the text | `CompatibilityDemoKt` |
| 206 values in VarintTest | 6 fixed + 200 random, read in `VarintTest.kt` | code read |

Facts from sources read in this session, no run: key = (field_number << 3) | wire_type, wire types, 10 bytes for a
negative intN (protobuf.dev Encoding); proto3 keeps unknown fields, never reuse numbers, `reserved`, the compatible
type group (protobuf.dev proto3 guide); Avro resolution rules, promotions, ZigZag varints, container header, single-object
encoding `C3 01` + 8-byte fingerprint (Avro 1.12 spec); modes, default BACKWARD, deploy order, BACKWARD_TRANSITIVE for
Protobuf (Confluent docs).

Dropped (no run and no source read now): the proto3 3.0 to 3.4 history of dropping unknown fields and the 3.5.0 fix;
`optional` and `hasAmountMinor()`; the rename rule for the JSON form; Confluent's 5-byte prefix; the Knight Capital
story; `buf breaking` with WIRE_JSON (the old worked step 4); Editions, Thrift, ASN.1, zero-copy formats and schema ids
in headers (old "deeper"). None is a subject of the title.

## Video `protobuf-wire` (section 0)

No spoken line is wrong: 116, 84, 39, 42 bytes, keys 08 and 12, `a0 1f`, 9 bytes for the id as a varint (10 with the
key), 8 as fixed64, 10 bytes for -1, ZigZag. All agree with the runs.

## Not tested

The `.proto` and the worked example (enum `Channel`) were not compiled with `protoc`; they are text.
