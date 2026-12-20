"""Lesson enc-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/enc02.py

The running example: the card authorization of enc-01 (40.00 EUR at Fern Bakery, id 1849204436731904017), now
with a schema. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, JDK 25.0.5,
protobuf-java 4.36.2, Avro 1.12.2) or from a source that the text names. See brief/retrofit/enc-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, flow, compare, figure

lab = "labs/flow/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew -q :flow:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/enc/l02/demo"
PROTO_DEMO, UNKNOWN_DEMO, AVRO_DEMO, COMPAT_DEMO = (f"{D}/{n}.kt" for n in
                                                    ("ProtoBytesDemo", "UnknownFieldsDemo", "AvroDemo", "CompatibilityDemo"))
GATE_SOLUTION = f"{lab}/solution/kotlin/sfz/enc/l02/RegistryGate.kt"
PB_ENC = "https://protobuf.dev/programming-guides/encoding/"
PB_PROTO3 = "https://protobuf.dev/programming-guides/proto3/"
AVRO_SPEC = "https://avro.apache.org/docs/1.12.0/specification/"
CONFLUENT = "https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html"


# The outputs of the demos on the test Mac, copied from the runs.
OUT = {
 'ProtoBytesDemoKt.txt': 'Protobuf: 42 bytes\n08 91 80 ed 83 b4 b4 ec d4 19 12 0b 46 65 72 6e 20 42 61 6b 65 72 79 18 a0 1f 22 03 45 55 52 2a 04 63 61 72 64 2a 03 33 64 73\n\nkey 08 = field 1, wire type 0  1849204436731904017      08 91 80 ed 83 b4 b4 ec d4 19\nkey 12 = field 2, wire type 2  "Fern Bakery"            12 0b 46 65 72 6e 20 42 61 6b 65 72 79\nkey 18 = field 3, wire type 0  4000                     18 a0 1f\nkey 22 = field 4, wire type 2  "EUR"                    22 03 45 55 52\nkey 2a = field 5, wire type 2  "card"                   2a 04 63 61 72 64\nkey 2a = field 5, wire type 2  "3ds"                    2a 03 33 64 73\n\npayment id as int64:   10 bytes with its key\npayment id as fixed64: 9 bytes with its key\n-1 as int64:           11 bytes with its key\n-1 as sint64:          2 bytes with its key',
 'UnknownFieldsDemoKt.txt': "v2 wrote 44 bytes, ending in 30 57\nv1 sees unknown fields: [6]\nafter v1's update, v2 reads risk_score = 87\nwith DiscardUnknownFieldsParser, v2 reads risk_score = 0\nv3 wrote amount 4000 and fee 150; v1 reads amount_minor = 150",
 'AvroDemoKt.txt': 'Avro: 38 bytes\na2 80 da 87 e8 e8 d8 a9 33 16 46 65 72 6e 20 42 61 6b 65 72 79 c0 3e 06 45 55 52 04 08 63 61 72 64 06 33 64 73 00\nreader with channel (default card): {"paymentId": 1849204436731904017, "merchant": "Fern Bakery", "amountMinor": 4000, "currency": "EUR", "tags": ["card", "3ds"], "channel": "card"}\nreader with channel, no default: Found sfz.payments.Authorization, expecting sfz.payments.Authorization, missing required field channel\nread with the wrong writer schema: {"paymentId": 1849204436731904017, "amountMinor": 11}\ncontainer file with 1000 records: 38336 bytes, starts 4f 62 6a 01 ("Obj" 1), schema in header: true',
 'CompatibilityDemoKt.txt': 'change                               BACKWARD  FORWARD   FULL\nadd a field with a default           yes       yes       yes\nadd a field without a default        no        yes       no\nremove a field that had a default    yes       yes       yes\nremove a field without a default     yes       no        no\nwiden amount from int to long        yes       no        no\nrename amount, no alias              no        no        no\nrename amount, with an alias         yes       no        no\n\nv2 reads v1: yes   v3 reads v2: yes   v3 reads v1: no\nreader type: STRING not compatible with writer type: INT',
}
out = OUT.__getitem__


# ------------------------------------------------------------------ part 1 (the video "protobuf-wire" sits here)
S0 = """Give each field a number, write the number in the bytes in place of the name, and keep the names in a shared file. That is Protobuf, and the payment takes 42 bytes.

The lesson on encodings ended with the five values of the payment in a list: 39 bytes, with no names. A list works only when the writer and the reader agree on the order and the type of each value. Write that agreement in a file that both sides keep, and you have a schema. Protobuf keeps it in a `.proto` file:

```text
syntax = "proto3";

message Authorization {
  int64  payment_id    = 1;
  string merchant      = 2;
  int64  amount_minor  = 3;   // 4000 is 40.00
  string currency      = 4;
  repeated string tags = 5;
}
```

The `= 1` is not a default value. It is the field number, and only the number goes into the bytes.

Each field in the bytes is a key and then a value. The key is the field number times 8, plus a wire type from 0 to 7. The wire type tells a reader how to find the end of the value:

1. Type 0 is a varint, for whole numbers.
2. Type 2 is a length, then that many bytes, for text and lists.

A varint keeps 7 bits of the number in each byte, the lowest bits first. The top bit of a byte says that one more byte follows. So 4000 is `a0 1f`: the lowest 7 bits are 32, with the top bit set, and the rest is 31. Each number below 128 takes one byte.

On the test Mac, protobuf-java 4.36.2 wrote the payment in 42 bytes. Field 2 has the key `12`: 2 times 8, plus 2, is 18, which is `12` in hex. The list repeats the key `2a` for each tag.

The type that you declare decides the size. The id took 10 bytes with its key as `int64`, and 9 as `fixed64`. The number -1 took 11 bytes as `int64`, and 2 as `sint64`, which first maps -1 to 1 with ZigZag.

Next action: run the box, and find the key `18` and the bytes `a0 1f` of the amount."""


def anatomy(wide):
    W = 700 if wide else 340
    sizes = [10, 13, 3, 5, 6, 5]
    names = (["1: id", "2: merchant", "3", "4", "5", "5"] if wide else ["1", "2", "3", "4", "5", "5"])
    s = Svg(W, 214 if wide else 290,
            "Anatomy of the 42 Protobuf bytes of the payment: six fields in a row, of 10, 13, 3, 5, 6 and 5 bytes. "
            "Field 2 opens into three parts: the key 12, which is field 2 times 8 plus wire type 2, the length 0b, "
            "which says that 11 bytes follow, and the 11 bytes of Fern Bakery. No byte holds a field name.")
    x0, span = (40, 620) if wide else (10, 320)
    per = span / 42
    s.text(W / 2, 16, "the 42 bytes of the payment, field by field" if wide else "the 42 bytes, field by field", "cap mute")
    x = x0
    seg2 = None
    for i, (n, t) in enumerate(zip(sizes, names)):
        w = n * per
        s.rect(x, 26, w - 2, 30, "card lilac" if i == 1 else "card stone", rx=3)
        s.text(x + (w - 2) / 2, 46, t, "cap")
        if i == 1:
            seg2 = (x, x + w - 2)
        x += w
    if wide:
        cards = [(30, 200, "12", "acc", "field 2 × 8 + type 2"), (250, 160, "0b", "peach", "11 bytes follow"),
                 (430, 240, "46 65 72 6e …", "lilac", "Fern Bakery")]
        for cx, cw, t, hue, sub in cards:
            s.card(cx, 104, cw, 50, t, hue, "code", sub=sub)
        s.line(seg2[0], 60, 130, 98, "ln-b")
        s.line(seg2[1], 60, 550, 98, "ln-b")
        s.text(350, 190, "no byte holds the name merchant: the reader finds it in the .proto file", "cap sm mute")
    else:
        for k, (t, hue, sub) in enumerate([("12", "acc", "field 2 × 8 + type 2"), ("0b", "peach", "11 bytes follow"),
                                           ("46 65 72 6e …", "lilac", "Fern Bakery")]):
            s.card(10, 92 + k * 58, 320, 48, t, hue, "code", sub=sub)
        s.line(seg2[0], 60, 10, 88, "ln-b")
        s.line(seg2[1], 60, 330, 88, "ln-b")
        s.text(170, 276, "no byte holds a field name", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "Each field is a key and a value, and the key holds the number of the field, not its name",
    "The 42 bytes of the payment in fields, and field 2 in its parts.",
    anatomy(True), anatomy(False),
    "The bytes that `ProtoBytesDemo` printed on the test Mac (protobuf-java 4.36.2). The width of each field is its "
    "number of bytes.")

# ------------------------------------------------------------------ part 2
S1 = """Old code reads new data, because each key says how to skip its value. It keeps a field that it does not know, and it writes the field back. Reuse a field number, and old code reads the wrong value with no error.

The fraud team adds a risk score to the payment, as field 6:

```text
  int64 risk_score = 6;
```

Services change one at a time. The payment service writes version 2 first. The payout service still reads with version 1, which has no field 6. Its reader meets the key `30`: 6 times 8, plus 0. So it reads one varint, and it has no field for the value.

It keeps the bytes as an unknown field. On the test Mac, the v1 reader of `UnknownFieldsDemo` reported unknown field `[6]`. It changed the amount to 4500 and wrote the record again. A v2 reader then read `risk_score = 87`, the value of the writer. The proto3 guide says that proto3 messages keep unknown fields when they parse and when they write.

The same update through `DiscardUnknownFieldsParser` read the record with no unknown fields. Then the v2 reader got `risk_score = 0`. The score of the fraud team was gone, and nothing failed.

Two names for the two directions:

1. Forward compatible: old code reads data that new code wrote, as the payout service did.
2. Backward compatible: new code reads old data. A v1 record has no field 6, so a v2 reader gets the default, 0.

The rules for a change follow from the bytes. The proto3 guide gives each one:

1. Never change the number of a field. In the bytes, the number is the field.
2. Never reuse the number of a deleted field. Write `reserved 3;`, and `protoc` stops the next person.
3. Change a type only inside one group. `int32`, `uint32`, `int64`, `uint64` and `bool` read the same bytes.

The demo also breaks rule 2. Version 3 deletes `amount_minor = 3` and gives the number 3 to a new field, `fee_minor`. It writes a fee of 150. The v1 reader read `amount_minor = 150`. The bits are the same, and the meaning is new.

Next action: run the box, and write the three numbers before you read them."""


def keep(drop):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 46, "v2 writes risk_score 87", "peach", sub="44 bytes, ends in 30 57")
        s.line(x + 160, y + 54, x + 160, y + 78, "ln", True)
        s.card(x + 40, y + 84, 240, 46, "v1 sets amount 4500", "sky",
               sub="DiscardUnknownFieldsParser" if drop else "the normal parser")
        s.line(x + 160, y + 134, x + 160, y + 158, "ln", True)
        if drop:
            s.card(x + 20, y + 164, 280, 46, "v2 reads risk_score 0", "acc", sub="the field is gone, no error")
        else:
            s.card(x + 20, y + 164, 280, 46, "v2 reads risk_score 87", "mint", sub="v1 wrote field 6 back")
    return draw


L1 = ("Two versions of one update. A v2 writer sends risk_score 87. A v1 service sets the amount to 4500 and writes the "
      "record again. With the normal parser, a v2 reader then reads risk_score 87. With DiscardUnknownFieldsParser, it "
      "reads 0, and no error comes.")
V1 = [("The normal parser", keep(False)), ("A parser that drops them", keep(True))]
FIG1 = figure(
    "Old code that keeps the unknown field passes it on, and a parser that drops it erases the score",
    "The same update by a v1 service, with two parsers. A card is a record, a service or a result.",
    compare(L1, 214, *V1), compare(L1, 214, *V1, wide=False),
    "`UnknownFieldsDemo` on the test Mac, protobuf-java 4.36.2.")

# ------------------------------------------------------------------ part 3
S2 = """Avro writes no names and no numbers, so the payment takes 38 bytes. The reader must have the exact schema that the writer used, and it matches the fields of the two schemas by name.

An Avro schema is a JSON document with a list of fields:

```json
{"type": "record", "name": "Authorization", "fields": [
  {"name": "paymentId",   "type": "long"},
  {"name": "merchant",    "type": "string"},
  {"name": "amountMinor", "type": "long"},
  {"name": "currency",    "type": "string"},
  {"name": "tags", "type": {"type": "array", "items": "string"}}
]}
```

The bytes are the values in the order of the schema. Each whole number and each length is a varint after ZigZag. So "Fern Bakery" starts with `16`: the length 11, which ZigZag makes 22. Nothing in the bytes says where a field starts, or what type it has.

So a wrong schema gives wrong data. `AvroDemo` read the 38 bytes with a writer schema of two `long` fields. It printed `amountMinor: 11`, and no error came. The 11 is the length of "Fern Bakery".

A change is handled at the read. The reader gives two schemas: the writer's schema, to decode the bytes, and its own reader's schema. The Avro specification gives the rules:

1. A field in the two schemas is decoded. A type can only widen, for example `int` to `long`.
2. A field only in the writer's schema is decoded and dropped.
3. A field only in the reader's schema gets its default. With no default, the read fails.

On the test Mac, a reader with a new field `channel` and the default "card" read the record and filled in "card". The same reader with no default failed with `missing required field channel`.

So where does the writer's schema come from? A container file holds it one time, in its header. On the test Mac, 1,000 payments took 38,336 bytes, and the file started with `Obj` and the byte 1. A record sent alone carries a short schema id, and a schema registry turns the id into the schema.

Next action: run the box, and find the length byte `16` in the hex line."""


def resolve(wrong):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 46, "the same 38 Avro bytes", "peach", sub="no names, no numbers")
        s.line(x + 160, y + 54, x + 160, y + 78, "ln", True)
        s.card(x + 40, y + 84, 240, 46, "a reader", "sky",
               sub="a schema of 2 long fields" if wrong else "the writer's schema, 5 fields")
        s.line(x + 160, y + 134, x + 160, y + 158, "ln", True)
        if wrong:
            s.card(x + 20, y + 164, 280, 46, "amountMinor: 11", "acc", sub="the length of Fern Bakery, no error")
        else:
            s.card(x + 20, y + 164, 280, 46, "amountMinor: 4000", "mint", sub="each value in its place")
    return draw


L2 = ("Two versions of one read. The same 38 Avro bytes go to a reader with the writer's schema of 5 fields, which "
      "reads amountMinor 4000, and to a reader with a schema of 2 long fields, which reads amountMinor 11 with no error.")
V2 = [("The writer's schema", resolve(False)), ("A wrong schema", resolve(True))]
FIG2 = figure(
    "Avro bytes read with the wrong schema give a wrong value and no error",
    "The same bytes, read with two schemas.",
    compare(L2, 214, *V2), compare(L2, 214, *V2, wide=False),
    "`AvroDemo` on the test Mac, Avro 1.12.2. The 11 is the varint of the length of \"Fern Bakery\".")

# ------------------------------------------------------------------ part 4
S3 = """Let a schema registry check each new version before it ships, and use a transitive mode when old data stays. The default mode checks only the version before, and that misses a chain of changes.

On the day of a change, three things exist together. The producer writes version 2. Some consumers still read with version 1. A year of version 1 records sits in a topic or a table. So each reader must cope with each writer.

A registry stores each version of a schema under a subject, for example one Kafka topic. It checks a new version against the old ones with the rules of the format, and it refuses a version that fails. The mode of the subject gives the direction. The Confluent Schema Registry documentation gives these modes:

| Mode | The new schema must | Update first |
|---|---|---|
| BACKWARD (the default) | read data of the latest version | consumers |
| FORWARD | be readable by the latest version | producers |
| FULL | do both | either side |
| NONE | nothing | no promise |

Each of the first three has a `_TRANSITIVE` form, which checks all versions, not only the latest one. So a mode is also a deploy order.

`CompatibilityDemo` shows the trap of the default. Version 1 has `amount` as an `int`. Version 2 removes it, and a v2 reader reads v1 data. Version 3 adds `amount` again as a `string` with a default, and a v3 reader reads v2 data. On the test Mac, Avro said yes to each step. Then it said no to v3 on v1 data: `reader type: STRING not compatible with writer type: INT`.

BACKWARD accepts v3, because it compares v3 only with v2. BACKWARD_TRANSITIVE compares v3 with v1 too, and refuses it. The Confluent documentation recommends BACKWARD_TRANSITIVE for Protobuf.

A registry checks shapes, not meaning. Change `amount` from euros to cents, keep the type `long`, and each check passes. Each old reader is then wrong by a factor of 100. A change of meaning needs a new field.

Next action: fill in yes or no for the seven changes of the box before you run it."""

L3 = ("Flow of three versions of one schema: v1 has amount as an int; v2 has no amount and passes against v1; v3 has "
      "amount as a string and passes against v2. Then a v3 reader meets a v1 record and fails.")
STEPS3 = [("v1", "amount: int", "lilac"), ("v2", ("no amount, ok", "no amount, passes"), "lilac"),
          ("v3", ("string, ok", "amount: string, passes"), "lilac"), ("v3 reads v1", ("fails", "fails: int is not string"), "acc")]
FIG3 = figure(
    "Each step passes BACKWARD, and v3 still cannot read v1",
    "Three versions of the payment schema, each checked only against the one before it.",
    flow(L3, STEPS3), flow(L3, STEPS3, wide=False),
    "`CompatibilityDemo` on the test Mac, with Avro `SchemaCompatibility` (Avro 1.12.2).")

# ------------------------------------------------------------------ the record
L = {
 "id": "enc-02",
 "format": 2,
 "title": "Schemas that evolve: Protobuf, Avro and compatibility",
 "minutes": 55,
 "goal": "Read the Protobuf and Avro bytes of a payment, change a schema with no broken reader, and choose the registry mode that protects old data.",
 "before": [
  {"id": "enc-01", "idea": "The five values of the payment with no names took 39 bytes, against 84 with the names in MessagePack."},
 ],
 "warmup": {
  "q": "Version 3 of a Protobuf schema deletes `amount_minor = 3` and gives the number 3 to a new field `fee_minor`. It writes an amount of 4000 and a fee of 150. What does a version 1 reader get for `amount_minor`?",
  "options": ["4000, because the reader matches the name", "An error about an unknown field", "150, with no error", "0, the default"],
  "answer": 2,
  "why": "On the test Mac, the v1 reader of `UnknownFieldsDemo` read `amount_minor = 150`. The bytes hold only the number 3, so the old reader takes the fee as the amount."
 },
 "sections": [
  {"h": "Put a number on each field: how Protobuf writes a record", "body": S0, "figure": FIG0,
   "refs": [{"title": "Protocol Buffers: Encoding", "url": PB_ENC, "kind": "docs"}],
   "try": {"title": "Walk the bytes with protobuf-java", "minutes": 4,
    "steps": ["Read `ProtoBytesDemo.kt`. It builds the schema in code, as `protoc` does from a `.proto` file.",
              "Guess the bytes of the id as `int64` and as `fixed64`, and of -1 as `int64` and `sint64`.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(PROTO_DEMO, "sfz.enc.l02.demo.ProtoBytesDemoKt"),
    "expect": "```text\n" + out("ProtoBytesDemoKt.txt") + "\n```\n\nThe sizes include the key byte. A varint of a negative `int64` takes 10 bytes, and ZigZag makes -1 a 1."}},
  {"h": "Old code skips what it does not know, and a reused number lies", "body": S1, "figure": FIG1,
   "refs": [{"title": "Protocol Buffers: Language guide (proto3)", "url": PB_PROTO3, "kind": "docs"}],
   "try": {"title": "Keep, drop and misread a field", "minutes": 4,
    "steps": ["Read `UnknownFieldsDemo.kt`: a v2 writer, a v1 service that updates the amount, and a v3 writer.",
              "Write the score after each of the two updates, and the amount that v1 reads from v3.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(UNKNOWN_DEMO, "sfz.enc.l02.demo.UnknownFieldsDemoKt"),
    "expect": "```text\n" + out("UnknownFieldsDemoKt.txt") + "\n```\n\nThe normal parser kept field 6. The parser that drops unknown fields lost it, and the reused number 3 gave 150 as the amount."}},
  {"h": "Avro drops the numbers too: the writer's schema meets the reader's", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Avro 1.12 specification: schema resolution", "url": AVRO_SPEC, "kind": "docs"}],
   "try": {"title": "Read Avro with the right, a newer and a wrong schema", "minutes": 4,
    "steps": ["Read `AvroDemo.kt`. It writes the payment, then reads it three times and writes a container file.",
              "Write which read fails with an error, and which read gives wrong data with no error.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(AVRO_DEMO, "sfz.enc.l02.demo.AvroDemoKt"),
    "expect": "```text\n" + out("AvroDemoKt.txt") + "\n```\n\nThe reader with no default failed. The wrong writer schema gave `amountMinor: 11` with no error."}},
  {"h": "Compatibility has two directions, and a registry checks them before you deploy", "body": S3, "figure": FIG3,
   "refs": [{"title": "Confluent: Schema evolution and compatibility", "url": CONFLUENT, "kind": "docs"}],
   "try": {"title": "Predict the compatibility table", "minutes": 4,
    "steps": ["Write yes or no under BACKWARD and FORWARD for each of the seven changes in `CompatibilityDemo.kt`.",
              "Run the demo from the `labs` folder with the command of the box.",
              "For each wrong guess, write which reader fails: the new reader or the old reader."],
    "code": kt(COMPAT_DEMO, "sfz.enc.l02.demo.CompatibilityDemoKt"),
    "expect": "```text\n" + out("CompatibilityDemoKt.txt") + "\n```\n\nA rename with no alias fails both ways: Avro matches fields by name. The chain passes each step and fails v3 on v1."}}
 ],
 "analogy": "A cafe takes catering orders on a paper form with numbered boxes. The cooks read each order by box number against a blank copy on the wall. The blank form is the schema, and its box numbers are the field numbers. An old cook skips a new box 6 but staples it to the order, as old code keeps an unknown field. A box 3 with a new question, while old blanks still hang on the wall, is the reused number. The picture breaks with Avro: an Avro order has only answers in order, so the cook needs the exact blank of the writer.",
 "in_your_world": "You meet schemas in each gRPC service, in each Kafka topic with Avro or Protobuf records, and in each file of a data lake. Before you delete a field, add `reserved` with its number and its name. Before you deploy a producer, read the compatibility mode of its subject: under BACKWARD, the consumers go first. If a topic is compacted or a table keeps old rows, set a `_TRANSITIVE` mode.",
 "mistake": "The usual mistake is to delete a Protobuf field and later give its number to a new field. Old readers and old stored records still use the number, so they read the new value as the old field, with no error. In `UnknownFieldsDemo` the fee of 150 became the amount. Write `reserved 3;` and `reserved \"amount_minor\";` when you delete the field, and give the new field a new number.",
 "compare": {
  "title": "The payment in Protobuf and in Avro",
  "head": ["", "Protobuf", "Avro"],
  "rows": [["Size of the payment (test Mac)", "42 bytes", "38 bytes"],
           ["In the bytes for each field", "a key: number and wire type", "nothing, only the value"],
           ["A reader needs", "any version of the schema", "the writer's exact schema"],
           ["A field that the reader does not know", "skipped by its wire type and kept", "dropped at the read"],
           ["The usual home", "gRPC and hand-written messages", "data pipelines and files"]],
  "note": "The sizes are from `ProtoBytesDemo` and `AvroDemo`. The last row is the usual use, not a rule of the formats."
 },
 "worked": {
  "title": "Replace a Protobuf field with no broken reader",
  "steps": [
   {"say": "The fraud team wants `string channel = 6` as an enum. A string and an enum use different wire types, so do not change field 6. Add a new field with a new number, and give the enum a zero value for \"not set\".", "lang": "text",
    "code": "enum Channel {\n  CHANNEL_UNSPECIFIED = 0;\n  CHANNEL_CARD_PRESENT = 1;\n  CHANNEL_ECOMMERCE = 2;\n}\n\nmessage Authorization {\n  // fields 1 to 5 as before\n  string channel = 6;        // still written for old readers\n  Channel channel_type = 7;  // new\n}"},
   {"say": "Writers fill in the two fields while any reader uses field 6. New readers use field 7, and use field 6 when field 7 is `CHANNEL_UNSPECIFIED`, as in each old record.", "lang": "kotlin",
    "code": "fun channelOf(a: Authorization): Channel =\n    if (a.channelType != Channel.CHANNEL_UNSPECIFIED) a.channelType\n    else when (a.channel.lowercase()) {\n        \"card\", \"card-present\" -> Channel.CHANNEL_CARD_PRESENT\n        \"web\", \"ecommerce\" -> Channel.CHANNEL_ECOMMERCE\n        else -> Channel.CHANNEL_UNSPECIFIED\n    }"},
   {"say": "When no reader and no stored record needs field 6, delete it. Reserve its number and its name, so that nobody gives field 6 a new meaning.", "lang": "text",
    "code": "message Authorization {\n  reserved 6;\n  reserved \"channel\";\n  Channel channel_type = 7;\n}"}
  ]
 },
 "lab": {
  "title": "Varints by hand, a Protobuf codec that skips unknown fields, and a registry gate",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/enc/l02/Varint.kt", f"{lab}/main/kotlin/sfz/enc/l02/ProtoCodec.kt",
            f"{lab}/main/kotlin/sfz/enc/l02/RegistryGate.kt"],
  "run": "./gradlew :flow:test --tests 'sfz.enc.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 21 failed. The lab needs no Docker.",
   "In `Varint.kt`, write `encode`, `decode` and `zigzag`. `VarintTest` compares your bytes with protobuf-java for 206 values.",
   "In `ProtoCodec.kt`, write `key`, `encode` and `decode`. `ProtoCodecTest` checks the 42 bytes and the skip of fields 6 and 7.",
   "In `RegistryGate.kt`, write `canRead` with Avro `SchemaCompatibility`, then `isCompatible` for each mode.",
   "Run the tests until all 21 pass."
  ],
  "hints": [
   "In `encode`, loop while `v ushr 7 != 0L`, and write `(v and 0x7f) or 0x80`. Use `ushr`, or a negative number never reaches zero.",
   "Skip by wire type, not by field number: `key ushr 3` is the field number, and `key and 7` is the wire type.",
   "BACKWARD is `canRead(candidate, old)`, and FORWARD is `canRead(old, candidate)`. A `_TRANSITIVE` mode checks each registered version."
  ],
  "done_when": "All 21 tests in `VarintTest`, `ProtoCodecTest` and `RegistryGateTest` pass."
 },
 "drill": {
  "title": "Write the registry gate from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `isCompatible(candidate, registered, mode)` with `canRead(reader, writer)`. Then check: which versions does a `_TRANSITIVE` mode use, and which schema is the reader for FORWARD?",
  "answer": kt(GATE_SOLUTION)
 },
 "recap": [
  "Protobuf writes a key with the field number and a wire type before each value, so the payment takes 42 bytes and no name.",
  "Old code skips and keeps an unknown field, and a reused field number gives old code a wrong value with no error.",
  "Avro writes only the values, so the reader needs the writer's schema, and it matches the fields of the two schemas by name.",
  "A registry checks each new version, and only a transitive mode protects readers of data older than the last version."
 ],
 "quiz": [
  {"q": "A Protobuf field has the number 2 and the wire type 2. What is its key byte, in hex?",
   "options": ["`22`", "`12`", "`10`", "`02`"],
   "answer": 1,
   "why": "The key is the field number times 8, plus the wire type: 2 × 8 + 2 = 18, which is `12` in hex. `ProtoBytesDemo` printed `key 12 = field 2, wire type 2`."},
  {"q": "A v1 service reads a v2 Protobuf record with the new field `risk_score = 6`, changes the amount and writes the record again. What does a v2 reader then find in field 6?",
   "options": ["Nothing, because v1 has no field 6", "The value of the v2 writer, 87", "An error about an unknown field", "The default value, 0"],
   "answer": 1,
   "why": "protobuf-java keeps unknown fields and writes them back. On the test Mac the v2 reader read 87. Only `DiscardUnknownFieldsParser` lost it and gave 0."},
  {"q": "An Avro consumer reads records with a schema of two `long` fields, but the producer wrote five fields. What occurs?",
   "options": ["Avro reads the two fields by name and drops the rest", "Avro fails because the field count is wrong", "The reader gets wrong values, and frequently no error", "Avro finds the writer's schema in the record"],
   "answer": 2,
   "why": "Avro bytes hold no names, numbers or types. In `AvroDemo`, the wrong writer schema read `amountMinor: 11`, the length of \"Fern Bakery\", and no error came."},
  {"q": "A subject uses BACKWARD. v2 removes a field, and v3 adds it again with a new type. The topic is compacted, so v1 records stay. What is the risk?",
   "options": ["The registry refuses v2", "v3 passes, and a v3 consumer fails on the old v1 records", "The producer cannot write v3", "No risk, because BACKWARD checks each version"],
   "answer": 1,
   "why": "BACKWARD compares a new version only with the latest one. In `CompatibilityDemo`, each step passed, and v3 failed on v1. BACKWARD_TRANSITIVE checks v1 too."},
  {"q": "The lesson on encodings measured the payment in MessagePack and as a list of its five values. Why is the Protobuf payment closer to the list size?",
   "options": ["Protobuf compresses the field names", "Protobuf writes a one-byte key with a number in place of each name", "Protobuf drops the field names and the values", "Protobuf writes numbers as text"],
   "answer": 1,
   "why": "MessagePack took 84 bytes with each name, and the list took 39. Protobuf took 42: the list size and about one key byte for each field. The names stay in the `.proto` file.",
   "from": "enc-01"}
 ],
 "terms": [
  {"term": "Schema", "plain": "A written description of a record that the writer and the reader share: its fields and their types."},
  {"term": "Field number", "plain": "The number that Protobuf writes in the bytes in place of the name of a field."},
  {"term": "Wire type", "plain": "The low 3 bits of a Protobuf key. They tell a reader how to find the end of a value."},
  {"term": "Varint", "plain": "A whole number in as few bytes as it needs: 7 bits in each byte, and a top bit that says one more byte follows."},
  {"term": "ZigZag", "plain": "A map from signed to unsigned numbers that keeps small negatives small: -1 becomes 1, 1 becomes 2."},
  {"term": "Forward and backward compatible", "plain": "Forward: old code reads new data. Backward: new code reads old data."},
  {"term": "Schema registry", "plain": "A service that stores each version of a schema under a subject, and refuses a version that breaks the mode of the subject."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to delete the Protobuf field `amount_minor = 3` and add `fee_minor = 3`, because \"the number is free now\". Explain why that is wrong, and what you do.",
  "answer": "The number is the field in the bytes. Old services and old stored records still have field 3 as the amount, so an old reader takes the fee as the amount, with no error. In `UnknownFieldsDemo` a fee of 150 became the amount. I delete the field with `reserved 3;` and `reserved \"amount_minor\";`, and I give `fee_minor` a new number."
 },
 "deeper": {
  "minutes": 10,
  "body": "The Protobuf encoding guide gives each wire type, also the fixed types 1 and 5, and the packed form of a repeated number. The proto3 guide lists the actions that lose unknown fields, for example a trip through the JSON form.\n\nThe Avro specification also describes single-object encoding. It puts the marker `C3 01` and an 8-byte fingerprint of the schema in front of each record.\n\nThe Confluent page on schema evolution gives each mode with the deploy order, and the rules for Protobuf and JSON Schema subjects. The lesson \"Data outlives code: rolling upgrades and migrations\" uses these rules while two versions of a service run together."
 },
 "sources": [
  {"title": "Protocol Buffers: Encoding", "url": PB_ENC},
  {"title": "Protocol Buffers: Language guide (proto3)", "url": PB_PROTO3},
  {"title": "Apache Avro 1.12 specification", "url": AVRO_SPEC},
  {"title": "Confluent: Schema evolution and compatibility", "url": CONFLUENT}
 ]
}
# the stage: the lesson in four steps, at the top of the page (brief/gen/enc02_stage.py)
from enc02_stage import STAGE
L["stage"] = STAGE
dest = ROOT / "content/lessons/enc-02.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
