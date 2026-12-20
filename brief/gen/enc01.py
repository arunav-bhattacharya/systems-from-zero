"""Lesson enc-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/enc01.py

The running example: one card authorization of 40.00 EUR at Fern Bakery, with the 64-bit id 1849204436731904017
(`Authorization.SAMPLE` in labs/flow/src/main/kotlin/sfz/enc/l01/Authorization.kt). Each number and each output in
the text comes from a run on the test Mac (Apple M2 Max, JDK 25.0.5, Node 24.18.0, MongoDB 9.0.9) or from a source
that the text names. The runs and the sources are listed in brief/retrofit/enc-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/flow/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew -q :flow:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/enc/l01/demo"
SER_DEMO, BIGID_DEMO, UNKNOWN_DEMO, SIZES_DEMO = (f"{D}/{n}.kt" for n in
                                                   ("SerializationDemo", "BigIdDemo", "UnknownFieldDemo", "SizesDemo"))
SAFE_SOLUTION = f"{lab}/solution/kotlin/sfz/enc/l01/SafeDeserializer.kt"
RFC8259 = "https://www.rfc-editor.org/rfc/rfc8259#section-6"
FILTER_DOC = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/io/ObjectInputFilter.Config.html#createFilter(java.lang.String)"

# ------------------------------------------------------------------ part 1
S0 = """Before data leaves a process, turn its objects into one row of bytes that carries the values themselves. The name of that step: encoding. Decoding turns the bytes back into objects.

The example of this lesson is one card payment. The payment program keeps it as a Kotlin object:

```kotlin
data class Authorization(
    val paymentId: Long,     // 1849204436731904017
    val merchant: String,    // "Fern Bakery"
    val amountMinor: Long,   // 4000 is 40.00
    val currency: String,    // "EUR"
    val tags: List<String>,  // ["card", "3ds"]
)
```

Why not send the object as it is in memory? In the heap, the object holds its two `Long` values itself. The fields `merchant`, `currency` and `tags` hold references: the addresses of other objects. The list points to an array, and the array points to two more strings.

An address means something only inside one process, and only for now. Each process has its own virtual addresses, as the lesson on virtual memory showed. The garbage collector also moves objects and fixes each reference as it goes. Copy the raw memory to another machine, and `merchant` points to whatever is at that address there.

So an encoder walks the graph and writes each value out. It adds the structure that a reader needs to build it again: lengths, types, and frequently the field names. Files, network messages, Redis values, Kafka records and PostgreSQL rows are all bytes. Each one needs an encoding.

Each format in this lesson answers four questions:

1. Can a program in another language read the bytes?
2. How many bytes does one record take?
3. Is decoding safe when a stranger wrote the bytes?
4. What occurs when the shape of the record changes? The lesson on schema evolution answers this one.

This track says "encoding" and not "serialization", because "serializable" is an isolation level in the Transactions track.

Next action: count the references in the class above, and write which objects each one points to."""


def graph(wide):
    W = 700 if wide else 340
    s = Svg(W, 238 if wide else 250, "Anatomy of the payment in memory: the Authorization object holds paymentId and amountMinor "
                                     "as values. Its fields merchant, currency and tags hold addresses of other objects: the "
                                     "string Fern Bakery, the string EUR and a list with two more strings.")
    bx, bw = (30, 250) if wide else (8, 176)
    s.rect(bx, 10, bw, 176, "card sky")
    s.text(bx + bw / 2, 32, "Authorization", "lbl")
    rows = [("paymentId: a Long", None), ("merchant: an address", 0), ("amountMinor: a Long", None),
            ("currency: an address", 1), ("tags: an address", 2)]
    tx, tw_ = (440, 220) if wide else (204, 128)
    targets = [("Fern Bakery", "a String"), ("EUR", "a String"), ("[card, 3ds]", "a List of 2")]
    for i, (t, ref) in enumerate(rows):
        y = 48 + i * 26
        if ref == 0:
            s.rect(bx + 8, y, bw - 16, 22, "card acc", rx=4)
            s.text(bx + 16, y + 15, t, "cap on-acc", "start")
        else:
            s.text(bx + 16, y + 15, t, "cap", "start")
    for k, (t, sub) in enumerate(targets):
        ty = 18 + k * 58
        s.card(tx, ty, tw_, 46, t, "lilac", "lbl" if wide else "lbl sm", sub=sub)
    for i, (t, ref) in enumerate(rows):
        if ref is None:
            continue
        y = 48 + i * 26 + 11
        s.line(bx + bw + 4, y, tx - 6, 18 + ref * 58 + 23, "ln", True)
    if wide:
        s.card(30, 198, 640, 34, "Encoded: one row of 116 bytes, each value written out", "peach")
    else:
        s.card(8, 198, 324, 46, "Encoded: 116 bytes", "peach", sub="each value written out")
    return s.svg()


FIG0 = figure(
    "Three fields of the payment hold addresses, and an address means nothing in another process",
    "The payment object in the heap, and what an encoder writes for it.",
    graph(True), graph(False),
    "The fields of `Authorization` in the lab. The list from `listOf` holds an array, which holds the two strings. "
    "The 116 bytes are the JSON of the payment, measured by `SizesDemo` on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """Never decode Java serialization from a stranger. The bytes name the class to create, and that class runs its own code before your cast checks the type.

Java serialization needs one line on each side. Mark the class `Serializable`, write it with an `ObjectOutputStream`, and read it with `ObjectInputStream.readObject()`. On the test Mac, the payment took 309 bytes, and the bytes started with `ac ed 00 05`: the magic number and the version of the format. The full class name `sfz.enc.l01.demo.Authorization` is in the bytes, with the name and type of each field. Only the JVM reads this format.

What does `readObject()` do? It reads a class name from the bytes and loads that class. It creates the object with no call to its constructor. It fills the fields from the bytes. If the class has a private `readObject` method, the stream calls it. Your `as Authorization` runs only after all of this.

So any serializable class on the classpath can run, and the classpath holds the JDK and each library of the program. An attacker picks classes whose `readObject` calls methods on their fields, and links them until the last call starts a command. Such a chain is a gadget chain.

This occurred in production. CVE-2015-4852 says that remote attackers can run any command on Oracle WebLogic Server with a crafted serialized object. The chain went through Apache Commons Collections.

`SerializationDemo` shows the order. The bytes name `AuditHook`, a harmless class that prints a line in its `readObject`. On the test Mac, the line printed first, and the `ClassCastException` came after it.

The fix is a filter, from JDK 9. The stream asks the filter about each class before it creates an object. Write the filter as an allow list:

```text
maxdepth=5;sfz.enc.l01.demo.Authorization;java.util.Arrays$ArrayList;java.lang.String;!*
```

Each exact name allows one class, and `!*` rejects all other classes. With this filter, the demo printed `InvalidClassException: filter status: REJECTED`, and `AuditHook` never ran. A list of bad classes always misses the next gadget, so list the good ones.

Next action: run the box, and find the line that printed before the exception."""


def ser(wide):
    return sequence(
        "Sequence: your code calls readObject on ObjectInputStream. The stream reads the class name AuditHook from the bytes, "
        "loads the class and creates the object, and the readObject method of AuditHook runs. Then the object comes back, "
        "and only then does the cast to Authorization fail.",
        [(("Your code", "Your code"), "sky"), (("ObjectInputStream", "Stream"), "stone"), (("AuditHook", "AuditHook"), "peach")],
        [("call", 0, 1, "readObject()"),
         ("note", 1, ("reads the class name", "reads class name"), "stone", ("AuditHook, from the bytes", "from the bytes")),
         ("call", 1, 2, ("load, create, fill", "create")),
         ("note", 2, ("its readObject runs", "readObject runs"), "acc"),
         ("reply", 1, 0, ("an AuditHook", "AuditHook")),
         ("note", 0, ("as Authorization fails", "cast fails"), "stone")], wide=wide)


FIG1 = figure(
    "The class that the bytes name runs its readObject before your cast fails",
    "The calls of one `readObject()` with no filter, from the top to the bottom.",
    ser(True), ser(False),
    "The order that `SerializationDemo` printed on the test Mac. A filter answers before the create step, so with an "
    "allow list nothing below the first note occurs.")

# ------------------------------------------------------------------ part 3 (the video "encodings" sits here)
S2 = """Send each 64-bit id in JSON as a string. A JSON reader that keeps numbers as doubles changes a large id, and it reports no error.

JSON is text, so each language reads it. The payment is 116 bytes of JSON:

```json
{"paymentId":1849204436731904017,"merchant":"Fern Bakery","amountMinor":4000,"currency":"EUR","tags":["card","3ds"]}
```

A JSON reader builds only plain values: maps, lists, strings, numbers. It never builds a class that the sender chose, so the attack of the part above has no place here.

Now a dashboard in a browser reads the text. JavaScript's `JSON.parse` turns each number into a double, an IEEE 754 binary64 value. A double has 53 bits for its digits. Each whole number up to 2^53, which is 9,007,199,254,740,992, has an exact double. Above it, the doubles are 2 apart, then 4 apart. Near our id, which is about 205 times 2^53, they are 256 apart.

So the reader rounds to the nearest double. On the test Mac, Node 24 printed `1849204436731904000` for our id. That is 17 less, a different payment, and no error came.

Why does JSON not stop this? RFC 8259 lets each implementation set limits on the range and precision of numbers. It says that whole numbers from -(2^53 - 1) to 2^53 - 1 are interoperable: each reader agrees on them. Ids from a 64-bit generator are far above that range.

The fix is quotes. As a string, the id keeps its 19 digits in each reader. Jackson reads `"1849204436731904017"` into a `Long` with no extra setting, and the lab test checks it. Make the reader accept the old number form too, because old producers still send it for a time.

The next id of the bakery ends in 4100. It rounds to the same double as 4017, so the dashboard shows two payments with one id.

Next action: run the box, and guess which of the four ids around 2^53 changes before you read the output."""


def numline(wide):
    W = 700 if wide else 340
    s = Svg(W, 156 if wide else 170, "Number line near the payment id: the doubles here are 256 apart, at 1849204436731903744, "
                                      "1849204436731904000 and 1849204436731904256. The id 1849204436731904017 is not a double, "
                                      "so a reader moves it to the nearest one, which ends in 4000.")
    if wide:
        xs, y0 = [120, 350, 580], 92
        s.line(40, y0, 660, y0, "axis")
        for x, t in zip(xs, ["…903744", "…904000", "…904256"]):
            s.line(x, y0 - 8, x, y0 + 8, "ln")
            s.text(x, y0 + 30, t, "code")
        s.card(316, 14, 190, 30, "sent: …904017", "acc", "code")
        s.line(400, 48, 356, y0 - 12, "ln", True)
        s.text(350, 146, "each tick is a double; the ticks are 256 apart here", "cap sm mute")
    else:
        xs, y0 = [44, 170, 296], 96
        s.line(14, y0, 326, y0, "axis")
        for x, t in zip(xs, ["…3744", "…4000", "…4256"]):
            s.line(x, y0 - 8, x, y0 + 8, "ln")
            s.text(x, y0 + 28, t, "code")
        s.card(150, 14, 150, 30, "sent: …4017", "acc", "code")
        s.line(214, 48, 176, y0 - 12, "ln", True)
        s.text(170, 156, "each tick is a double, 256 apart", "cap sm mute")
    return s.svg()


FIG2 = figure(
    "Near the payment id the doubles are 256 apart, so 4017 becomes 4000",
    "The three doubles nearest to the id, and where the reader puts the id.",
    numline(True), numline(False),
    "`math.ulp` gave 256.0 for this id on the test Mac, and Node 24 printed `1849204436731904000`. "
    "The digits before the last six are 1849204436731.")

TRY2 = kt(BIGID_DEMO, "sfz.enc.l01.demo.BigIdDemoKt")

# ------------------------------------------------------------------ part 4
S3 = """Write down the shape of each JSON record, because the JSON text holds none of it. Each reader decides alone what an unknown field or a missing field means.

A schema is a written description of a record: its fields, the type of each field, and which fields must be there. JSON has types for strings, numbers, booleans, lists and maps. It has no schema, so each program that reads it carries its own guess in its code.

Two readers of one payment show the gap. The producer adds a field `tipMinor` with the value 200:

- Node 24 reads it, and the object has 6 keys.
- Jackson, with a Kotlin data class and default settings, fails with `UnrecognizedPropertyException: Unrecognized field "tipMinor"`.

A record with no `tags` field also fails in Jackson, with `KotlinInvalidNullException`, because `tags` is not nullable. So one change of the producer breaks one consumer and passes through another. Nothing in the bytes warns either team.

Two smaller gaps come with text formats:

1. JSON has no type for raw bytes. A signature or a PDF travels as Base64, which writes each 3 bytes as 4 characters. On the test Mac, 3,000 random bytes became 4,000 characters.
2. JSON has one number type. The text `40.0` does not say if it is an exact amount or a double.

JSON Schema writes the guess down as a JSON document: the types, the required fields, limits such as a minimum. Its guide warns of one trap. By default, a schema allows each field that it does not name. Set `"additionalProperties": false` to refuse them.

A JSON Schema is a check that the reader runs, not a part of the bytes. The formats of the lesson on schema evolution put the schema under the bytes, and they define rules for an unknown field.

Next action: run the box, and write which reader you trust for a field that you did not expect."""


def readers(fail):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 46, "payment JSON", "peach", sub="with tipMinor: 200")
        s.line(x + 160, y + 54, x + 160, y + 78, "ln", True)
        if fail:
            s.card(x + 40, y + 84, 240, 46, "Jackson, Kotlin class", "sky", sub="default settings")
            s.line(x + 160, y + 134, x + 160, y + 158, "ln", True)
            s.card(x + 20, y + 164, 280, 46, "fails", "acc", sub="Unrecognized field \"tipMinor\"")
        else:
            s.card(x + 40, y + 84, 240, 46, "JSON.parse, Node 24", "sky", sub="plain object")
            s.line(x + 160, y + 134, x + 160, y + 158, "ln", True)
            s.card(x + 20, y + 164, 280, 46, "keeps the field", "mint", sub="6 keys, tipMinor = 200")
    return draw


L3 = ("Two versions of one read. The same payment JSON with a new field tipMinor goes to two readers. JSON.parse in Node "
      "keeps the field. Jackson with a Kotlin class and default settings fails with Unrecognized field tipMinor.")
V3 = [("Reader 1: JavaScript", readers(False)), ("Reader 2: Jackson", readers(True))]
FIG3 = figure(
    "One new field passes one reader and breaks the other",
    "The same JSON document, read by two programs. A card is a document, a reader or a result.",
    compare(L3, 214, *V3), compare(L3, 214, *V3, wide=False),
    "Runs of `UnknownFieldDemo` and of `node -e` on the test Mac. Jackson can ignore unknown fields, but only when the "
    "code asks for it.")

TRY3 = kt(UNKNOWN_DEMO, "sfz.enc.l01.demo.UnknownFieldDemoKt")

# ------------------------------------------------------------------ part 5
S4 = """Use a binary JSON format when you want real types and fewer bytes, and accept that each record still carries each field name. MessagePack, CBOR and BSON work this way.

The three keep the data model of JSON: maps, lists, strings and numbers. A number goes in as a number, not as digits, and raw bytes have a type of their own. CBOR is RFC 8949. BSON is the format that MongoDB stores.

The MessagePack bytes of the payment start like this:

```text
85                              a map with 5 entries
a9 70 61 79 6d 65 6e 74 49 64   a string of 9 bytes: "paymentId"
cf 19 a9 b1 a3 40 7b 40 11      an unsigned 64-bit integer: the id
```

Each value starts with a type byte, and a small value puts its length in that byte. `0x85` is a map (`0x80`) with 5 entries. `0xa9` is a string (`0xa0`) of 9 bytes. The id takes 9 bytes in place of 19 digits, and no reader turns it into a double.

But the names are still there: `paymentId`, `merchant`, `amountMinor`, `currency`, `tags`. On the test Mac, the sizes were:

| Encoding | Bytes |
|---|---|
| Java serialization | 309 |
| BSON (MongoDB 9.0, no `_id`) | 123 |
| JSON | 116 |
| CBOR (Jackson) | 85 |
| MessagePack | 84 |
| The five values as a MessagePack array | 39 |

BSON is larger than JSON. It puts a 4-byte length before each document and each string, and ends each name with a zero byte. It stores a list as a map with the keys "0" and "1". Jackson writes CBOR maps with an open length: `bf` at the start and the stop byte `ff` at the end. That costs one byte more than MessagePack.

The last row is the point. The same five values with no names take 39 bytes, so the names were more than half of the record. A list of values works only if the writer and the reader agree before on the order and the type of each value. That agreement is a schema, and the lesson on schema evolution starts from it.

Next action: run the box, and find the 9 bytes of `paymentId` in the MessagePack line."""

SIZES = [("Java serialization", 309, "309", "stone"), ("BSON", 123, "123", "lilac"), ("JSON", 116, "116", "lilac"),
         ("CBOR", 85, "85", "lilac"), ("MessagePack", 84, "84", "lilac"), ("Values only", 39, "39", "mint")]
L4 = ("Bar chart of the size of one payment in bytes: Java serialization 309, BSON 123, JSON 116, CBOR 85, MessagePack 84, "
      "and the five values with no names as a MessagePack array 39.")
FIG4 = figure(
    "The field names are more than half of the payment in each format that keeps them",
    "The size of one payment in each encoding, in bytes.",
    bars(SIZES, 320, L4, 5), bars(SIZES, 320, L4, 5, wide=False),
    "`SizesDemo` on the test Mac (three runs, the same sizes), and `$bsonSize` in MongoDB 9.0.9 for BSON. "
    "\"Values only\" is the MessagePack array of the five values.")

# ------------------------------------------------------------------ the record
L = {
 "id": "enc-01",
 "format": 2,
 "title": "From objects to bytes: JSON, binary formats and serializers",
 "minutes": 60,
 "goal": "Send a payment as bytes safely: block a stranger's code in Java serialization, keep 64-bit ids exact in JSON, and compare five encodings.",
 "before": [
  {"id": "os-06", "idea": "Each process has its own virtual addresses, so an address in one process means nothing in another."},
  {"id": "model-06", "idea": "MongoDB stores each document as BSON, a binary form of JSON."}
 ],
 "warmup": {
  "q": "The payment program sends `{\"paymentId\": 1849204436731904017}` to a dashboard in a browser, which reads it with `JSON.parse`. What id does the dashboard get?",
  "options": ["1849204436731904017, the same number",
              "An error, because the number is too large",
              "1849204436731904000, with no error",
              "The text \"1849204436731904017\""],
  "answer": 2,
  "why": "On the test Mac, Node 24 printed 1849204436731904000. `JSON.parse` keeps each number as a double, and near this id the doubles are 256 apart. The reader picks the nearest one and reports nothing."
 },
 "sections": [
  {"h": "A payment in memory is a web of addresses", "body": S0, "figure": FIG0,
   "refs": [{"title": "Designing Data-Intensive Applications, 2nd edition, chapter 5", "url": "https://dataintensive.net/", "kind": "read"}]},
  {"h": "Java serialization lets the bytes choose the code that runs", "body": S1, "figure": FIG1,
   "refs": [{"title": "CVE-2015-4852 (Oracle WebLogic Server)", "url": "https://www.cve.org/CVERecord?id=CVE-2015-4852", "kind": "read"},
            {"title": "JDK 25 API: ObjectInputFilter.Config.createFilter", "url": FILTER_DOC, "kind": "docs"}],
   "try": {"title": "Watch the bytes run code before the cast", "minutes": 4,
    "steps": ["Read `SerializationDemo.kt`. `AuditHook` stands for a gadget on the classpath.",
              "Write where you expect the line `AuditHook.readObject ran`: before or after the exception.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(SER_DEMO, "sfz.enc.l01.demo.SerializationDemoKt"),
    "expect": "```text\n1. An Authorization takes 309 bytes. The first four: ac ed 00 05\n   The bytes name the class: true\n2. Decode them expecting an Authorization, with no filter:\n  AuditHook.readObject ran, note = 'chosen by whoever wrote the bytes'\n  ClassCastException, but only after readObject had run\n3. The same bytes with a JEP 290 allow-list filter:\n  InvalidClassException: filter status: REJECTED\n   A real Authorization still passes: true\n```\n\nThe `readObject` of `AuditHook` printed before the cast failed. With the filter, nothing of `AuditHook` ran."}},
  {"h": "JSON goes everywhere, and it rounds big numbers with no warning", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 8259, section 6: Numbers", "url": RFC8259, "kind": "docs"}],
   "try": {"title": "Round a 64-bit id through a double", "minutes": 4,
    "steps": ["Guess which of 2^53 - 1, 2^53, 2^53 + 1 and 2^53 + 2 comes back changed from a double.",
              "Run `BigIdDemo` from the `labs` folder with the command of the box.",
              "If you have Node, run `node -e 'console.log(JSON.parse(\"{\\\"id\\\": 1849204436731904017}\").id)'`."],
    "code": TRY2,
    "expect": "```text\nsent:              {\"paymentId\":1849204436731904017,\"amountMinor\":4000}\nread as a Long:    1849204436731904017\nread as a double:  1849204436731904000\n9007199254740991 -> as a double -> 9007199254740991\n9007199254740992 -> as a double -> 9007199254740992\n9007199254740993 -> as a double -> 9007199254740992\n9007199254740994 -> as a double -> 9007199254740994\nas a string:       1849204436731904017\n```\n\nOnly 2^53 + 1 changes: above 2^53, a double holds only even numbers. Node 24 printed `1849204436731904000`."}},
  {"h": "JSON carries no schema, so each reader guesses", "body": S3, "figure": FIG3,
   "refs": [{"title": "JSON Schema: object, additionalProperties", "url": "https://json-schema.org/understanding-json-schema/reference/object", "kind": "docs"}],
   "try": {"title": "Send one new field to two readers", "minutes": 4,
    "steps": ["Run `UnknownFieldDemo` from the `labs` folder with the command of the box.",
              "Run `node -e 'const p = JSON.parse(`{\"amountMinor\":4000,\"tipMinor\":200}`); console.log(p.tipMinor)'`.",
              "Run `head -c 3000 /dev/urandom | base64 | tr -d '\\n' | wc -c`, and compare the count with 3,000."],
    "code": TRY3,
    "expect": "```text\n== a field the class does not know\n   UnrecognizedPropertyException: Unrecognized field \"tipMinor\"\n== a field that is missing\n   KotlinInvalidNullException: no value for tags\n```\n\nNode prints `200`. The Base64 count is `4000`: 4 characters for each 3 bytes."}},
  {"h": "Binary JSON packs the values and still spells out each name", "body": S4, "figure": FIG4,
   "refs": [{"title": "MessagePack specification", "url": "https://github.com/msgpack/msgpack/blob/master/spec.md", "kind": "docs"},
            {"title": "RFC 8949: CBOR, section 3.2", "url": "https://www.rfc-editor.org/rfc/rfc8949#section-3.2", "kind": "docs"}],
   "try": {"title": "Measure one record in five ways", "minutes": 4,
    "steps": ["Run `SizesDemo` from the `labs` folder with the command of the box.",
              "In the MessagePack line, find `70 61 79 6d 65 6e 74 49 64`: one byte for each letter of `paymentId`.",
              "Compare `MessagePack` with `MessagePack, no names`, and write what the names cost."],
    "code": kt(SIZES_DEMO, "sfz.enc.l01.demo.SizesDemoKt"),
    "expect": "```text\nJSON                    116 bytes   7b 22 70 61 79 6d 65 6e 74 49 64 22 3a 31 38 34 ...\nCBOR                     85 bytes   bf 69 70 61 79 6d 65 6e 74 49 64 1b 19 a9 b1 a3 ...\nMessagePack              84 bytes   85 a9 70 61 79 6d 65 6e 74 49 64 cf 19 a9 b1 a3 ...\nJava serialization      309 bytes   ac ed 00 05 73 72 00 1e 73 66 7a 2e 65 6e 63 2e ...\n\nJSON, no names           61 bytes   5b 31 38 34 39 32 30 34 34 33 36 37 33 31 39 30 ...\nMessagePack, no names    39 bytes   95 cf 19 a9 b1 a3 40 7b 40 11 ab 46 65 72 6e 20 ...\n```\n\nThe first line of the output, the JSON text, is not shown. The names cost 45 of the 84 MessagePack bytes."}}
 ],
 "analogy": "You move to a new house. A note on your fridge says \"pans: left cupboard\". That note is a reference: in the new kitchen, the left cupboard is empty. So you pack the pans themselves into a box, and you write \"pans\" on each item in the box. The box is the row of bytes, and each label is a field name. The picture breaks on the labels: on a real box they cost nothing, but in bytes they were 45 of 84.",
 "in_your_world": "You meet encoding at each boundary of a service: a REST body, a Redis value, a Kafka record, a JSONB column. Search your code for `ObjectInputStream` and for `readObject`, and put an allow-list filter on each stream that reads from outside the process. Check each id field that a browser or a JavaScript service reads: an id above 2^53 - 1 must travel as a string. Read the Jackson setting `FAIL_ON_UNKNOWN_PROPERTIES` of each consumer before a producer adds a field.",
 "mistake": "The usual mistake is to trust the cast after `readObject()`, as in `readObject() as PaymentCommand`. The cast runs after the stream created the class that the bytes named and ran its `readObject`. A `ClassCastException` then comes too late. Set a JEP 290 filter with an allow list on the stream before the first `readObject`, or accept no Java serialization from outside the process.",
 "compare": {
  "title": "One 64-bit id in JSON: a number or a string",
  "a": {"label": "As a number", "lang": "text", "title": "what Node 24 printed",
        "src": "sent:   {\"paymentId\":1849204436731904017}\nread:   1849204436731904000\n\nsent:   {\"paymentId\":1849204436731904100}\nread:   1849204436731904000\n\ntwo payments, one id on the screen"},
  "b": {"label": "As a string", "lang": "text", "title": "what Node 24 printed",
        "src": "sent:   {\"paymentId\":\"1849204436731904017\"}\nread:   1849204436731904017\n\nsent:   {\"paymentId\":\"1849204436731904100\"}\nread:   1849204436731904100\n\nJackson reads the string into a Long"},
  "note": "Both forms are valid JSON. The reader decides how to keep a number, and a reader that uses doubles keeps only 53 bits of digits. A string keeps each digit in each reader."
 },
 "worked": {
  "title": "Write an allow list from a real message",
  "steps": [
   {"say": "Find the classes that a real message holds. Set a filter that prints each question and answers UNDECIDED, so the read does not change. On the test Mac, the lab sample gave these lines.", "lang": "text",
    "code": "asked: null depth=1 array=-1                       (no class: only the limits)\nasked: class sfz.enc.l01.Authorization depth=1 array=-1\nasked: class java.util.Arrays$ArrayList depth=2 array=-1\nasked: class [Ljava.lang.String; depth=3 array=-1\nasked: class [Ljava.lang.String; depth=3 array=2"},
   {"say": "Read the same payment after a trip through Jackson, and ask again. The list is now a `java.util.ArrayList`, and it asks about an `Object[]` before it fills itself.", "lang": "text",
    "code": "asked: class sfz.enc.l01.Authorization depth=1 array=-1\nasked: class java.util.ArrayList depth=2 array=-1\nasked: class [Ljava.lang.Object; depth=2 array=2"},
   {"say": "Write the pattern. Put the limit first, name each class exactly, and end with `!*`. The filter checks an array by its element type, so `String[]` needs `java.lang.String` and `Object[]` needs `java.lang.Object`.", "lang": "text",
    "code": "maxdepth=5;sfz.enc.l01.Authorization;java.util.ArrayList;java.util.Arrays$ArrayList;java.lang.String;java.lang.Object;!*"},
   {"say": "Test the edges. On the test Mac, a pattern with no `java.lang.String` rejected the sample, and `maxdepth=2` rejected it too, because the array is at depth 3.", "lang": "text",
    "code": "...;java.util.Arrays$ArrayList;!*            -> InvalidClassException: filter status: REJECTED\nmaxdepth=2;...;java.lang.String;!*          -> InvalidClassException: filter status: REJECTED\nmaxdepth=5;...;java.lang.String;!*          -> Authorization(paymentId=1849204436731904017, ...)"}
  ]
 },
 "lab": {
  "title": "Measure one payment in four encodings, catch the 2^53 bug, and filter a decoder",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/enc/l01/Formats.kt", f"{lab}/main/kotlin/sfz/enc/l01/JsonIds.kt",
            f"{lab}/main/kotlin/sfz/enc/l01/SafeDeserializer.kt"],
  "run": "./gradlew :flow:test --tests 'sfz.enc.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 16 failed. The lab needs no Docker.",
   "In `Formats.kt`, write `encode`, one branch for each format, and `positional`. The 5 tests of `FormatsTest` check 116, 85, 84, 61 and 39 bytes.",
   "In `JsonIds.kt`, write `isSafe`, `changedByDouble` and `countChanged`. Then write `toJson` and `fromJson`.",
   "In `SafeDeserializer.kt`, write `readAuthorization` with an allow-list filter. The tests send a `Tripwire` and a graph 10 levels deep.",
   "Run the tests until all 16 pass."
  ],
  "hints": [
   "Close the `ObjectOutputStream` before you take the bytes, so that it writes its buffer: `ObjectOutputStream(out).use { it.writeObject(value) }`.",
   "Compare with no rounding: `BigDecimal(id.toDouble()).compareTo(BigDecimal(id)) != 0`. The test `id.toDouble().toLong() != id` fails near `Long.MAX_VALUE`.",
   "If the Jackson test fails with `REJECTED`, the filter needs `java.lang.Object`: an `ArrayList` asks about an `Object[]`."
  ],
  "done_when": "All 16 tests in `FormatsTest`, `JsonIdsTest` and `SafeDeserializerTest` pass."
 },
 "drill": {
  "title": "Write the safe decoder from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `readAuthorization(bytes: ByteArray): Authorization`. It decodes Java serialization, allows only the classes of a real payment, and rejects a graph deeper than 5. Then check: did you set the filter before `readObject`, and does the pattern end with `!*`?",
  "answer": kt(SAFE_SOLUTION)
 },
 "recap": [
  "An address in a reference means nothing outside its process, so data that leaves must be encoded into bytes that carry the values.",
  "Java serialization runs the `readObject` of the class that the bytes name before your cast, so use a JEP 290 allow list.",
  "A JSON reader that keeps numbers as doubles changes ids above 2^53 with no error, so send 64-bit ids as strings.",
  "JSON has no schema: each reader decides about unknown and missing fields, and a JSON Schema allows unknown fields unless it says no.",
  "MessagePack, CBOR and BSON pack the values in binary, but each record still carries each field name, more than half of the payment."
 ],
 "quiz": [
  {"q": "A service reads requests with `ObjectInputStream(socket.getInputStream()).readObject() as PaymentCommand`. A reviewer says that the cast makes it safe. What is wrong?",
   "options": ["Nothing: the cast rejects each other class before it is used",
               "The cast runs after the stream created the named class and ran its readObject",
               "A cast is not checked in production builds",
               "A ClassCastException occurs only for classes of other packages"],
   "answer": 1,
   "why": "`readObject()` loads the class that the bytes name, creates it and calls its `readObject` method. The cast checks the result after that. In `SerializationDemo`, `AuditHook` printed its line before the `ClassCastException`. A filter answers before the create step."},
  {"q": "A JavaScript dashboard shows order ids that end in 000 or 256 or 512 more often than other endings. The ids come from a 64-bit generator as JSON numbers. What is the fix?",
   "options": ["Store the ids as 32-bit numbers",
               "Parse the JSON twice and compare",
               "Send the ids as JSON strings",
               "Round the ids on the server first"],
   "answer": 2,
   "why": "`JSON.parse` keeps numbers as doubles. Above 2^53 the doubles have gaps, and near 1.8e18 they are 256 apart, so ids land on multiples of 256. A string keeps each digit, and Jackson reads it back into a `Long`."},
  {"q": "A producer adds the field `tipMinor` to its JSON events. A Kotlin consumer with Jackson defaults starts to fail. Which statement is true?",
   "options": ["Jackson fails on an unknown field by default, and JavaScript keeps it",
               "JSON forbids a field that the schema does not name",
               "Each JSON reader drops unknown fields with no error",
               "The producer sent invalid JSON"],
   "answer": 0,
   "why": "JSON has no schema, so each reader decides. On the test Mac, Jackson with a Kotlin class failed with `UnrecognizedPropertyException`, and Node kept the field. A JSON Schema also allows unknown fields by default, unless `additionalProperties` is false."},
  {"q": "A team moves its events from JSON to MessagePack to save space. Each event has 12 short values and 12 field names. What saving can they expect?",
   "options": ["Most of the bytes, because MessagePack drops the names",
               "None, because MessagePack is JSON with a new name",
               "Only the names, because the values stay text",
               "Some bytes on numbers and quotes, but each name stays in each event"],
   "answer": 3,
   "why": "MessagePack writes numbers in binary and replaces quotes with lengths, but it has no schema, so each record carries each name. On the test Mac, the payment went from 116 bytes of JSON to 84 of MessagePack, and the names were 45 of the 84."},
  {"q": "In the lesson on virtual memory, each process has its own page table. What does that mean for a reference field that a program writes to a file as raw memory?",
   "options": ["Another process reads the same object, because the address is in the file",
               "The address points to the place in the memory of the writer only, and only at that time",
               "The kernel changes the address when another process reads the file",
               "The address works on the same machine but not on another one"],
   "answer": 1,
   "why": "A virtual address goes through the page table of its own process. In another process, or after the garbage collector moves the object, the same number points to something else. So an encoder writes the values, not the addresses.",
   "from": "os-06"}
 ],
 "terms": [
  {"term": "Encoding", "plain": "Turning objects in memory into a row of bytes that carries the values, to store or to send. Decoding is the reverse."},
  {"term": "Reference", "plain": "A field that holds the address of another object. The address means nothing outside its process."},
  {"term": "Gadget chain", "plain": "Classes on the classpath whose `readObject` methods call each other, so decoding bytes runs a command that an attacker chose."},
  {"term": "Serialization filter (JEP 290)", "plain": "A check that `ObjectInputStream` asks about each class before it creates an object. It answers ALLOWED, REJECTED or UNDECIDED."},
  {"term": "Double (IEEE 754 binary64)", "plain": "The number type that many JSON readers use. It has 53 bits of digits, so whole numbers above 2^53 can change."},
  {"term": "Schema", "plain": "A written description of a record: its fields, their types and which ones must be there."},
  {"term": "Base64", "plain": "A way to write any bytes as letters and digits. Each 3 bytes become 4 characters."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our service reads Java objects from the network, but none of our classes has a readObject method, so nothing can attack it.\" Explain why that is wrong, and what you do.",
  "answer": "The bytes choose the class, not our code. `readObject()` creates any serializable class on the classpath that the bytes name, and that includes the JDK and each library that we ship. Some of those classes call methods on their fields in `readObject`, and an attacker links them into a gadget chain, as in CVE-2015-4852. Our cast runs after all of that. I put a JEP 290 filter on the stream that names the classes of a real message and ends with `!*`, and then I plan the move to JSON or Protobuf."
 },
 "deeper": {
  "minutes": 10,
  "body": "The filter pattern has more limits than `maxdepth`: `maxbytes`, `maxrefs` and `maxarray`. The JDK 25 API page of `ObjectInputFilter.Config.createFilter` lists each one. A JVM-wide filter comes from the system property `jdk.serialFilter`, and JDK 17 added filter factories, which choose a filter for each stream.\n\nRFC 8259 allows numbers of any length in the text, and each reader chooses how to keep them. JavaScript has `BigInt` for whole numbers of any size, but `JSON.parse` does not use it. On the test Mac, `BigInt(\"1849204436731904017\")` kept each digit, so a JavaScript client can read a string id into a `BigInt`.\n\nThe lesson \"Schemas that evolve: Protobuf, Avro and compatibility\" replaces each field name with a number, and then drops the number too."
 },
 "sources": [
  {"title": "RFC 8259: The JavaScript Object Notation (JSON) Data Interchange Format, section 6", "url": RFC8259},
  {"title": "JDK 25 API: ObjectInputFilter.Config.createFilter", "url": FILTER_DOC},
  {"title": "CVE-2015-4852 (Oracle WebLogic Server, Commons Collections)", "url": "https://www.cve.org/CVERecord?id=CVE-2015-4852"},
  {"title": "MessagePack specification", "url": "https://github.com/msgpack/msgpack/blob/master/spec.md"},
  {"title": "RFC 8949: Concise Binary Object Representation (CBOR)", "url": "https://www.rfc-editor.org/rfc/rfc8949"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/enc01_stage.py)
from enc01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/enc-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
