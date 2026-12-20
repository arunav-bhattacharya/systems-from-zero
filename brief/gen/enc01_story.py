#!/usr/bin/env python3
"""The story video of enc-01, "From objects to bytes: JSON, binary formats and serializers": writes
content/story/enc-01.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/enc01_stage.py):
the same move from the old house to the new house, the same people and the same objects, and it plays alone.

The plan:
- The place: you move house. Anna packs at the old house, and Ben unpacks at the new house. In the code, the move is one card payment of 40.00 EUR at Fern Bakery, with the id 1849204436731904017, that leaves its process.
- The people: Anna packs the boxes (the payment program, the writer). Ben unpacks them (a dashboard in a browser, a reader). Nina unpacks a second copy (a Kotlin service with Jackson, a second reader).
- The stake: the note on the fridge says "pans: left cupboard", and the left cupboard of the new kitchen is empty. Later, a stranger's box runs its own helper, and Ben's screen shows two payments with one id. Nobody gets an error.
- Steps 1 to 3 (part 1): the fridge note is a reference; three fields of the payment hold addresses; an encoder writes each value into one row of bytes, and each format answers four questions.
- Steps 4 to 9 (part 2): Java serialization (309 bytes, ac ed 00 05); a stranger's box names AuditHook; a sequence diagram: readObject runs before the cast; the gadget chain and CVE-2015-4852; the guard with an allow list (the JEP 290 filter, REJECTED); the edges of the list (java.lang.Object, maxdepth, the whole package) and the usual mistake.
- Steps 10 to 13 (part 3): JSON, 116 bytes of text that builds only plain values; JSON.parse makes a double with 53 bits of digits; the output of BigIdDemo (only 2^53 + 1 changes, the id ends in 4000); 4100 shows 4000 too, RFC 8259, and the fix: the id as a string.
- Steps 14 and 15 (part 4): tipMinor gives Node 6 keys and stops Jackson; a missing tags stops Jackson too; a schema is the packing list, JSON carries none, Base64 (3,000 bytes to 4,000 characters), one number type, JSON Schema and additionalProperties.
- Steps 16 to 18 (part 5): MessagePack, CBOR and BSON pack the id as a number (9 bytes); the sizes (309, 123, 116, 85, 84) and the names (45 of 84 bytes); the five values with no names (39 bytes) need an agreement on the order: a schema.
- Step 19 (all parts): how to do it on your computer: the 16 tests of the lab, the three files, SizesDemo.
- The first fix that fails: a box that names its own helper (Java serialization). The helper of a stranger's box runs before Ben looks. The second fix, a plain list in JSON, runs no helper, but a long id rounds and a new item splits the readers.
- The turn: pack the values themselves, each with its label, in a plain form that runs no code; send each 64-bit id as a string; put an allow list on each Java stream from outside.
- The cost or the limit: the labels are 45 of 84 bytes, and only an order that Anna and Ben agree on first (a schema) drops them; JSON has no schema, no type for bytes and one number type.
- The return (step 20): the next evening the pans are in the new kitchen, and each id has its 19 digits. In your code, look for ObjectInputStream and readObject, for each id that a browser reads as a JSON number, and for FAIL_ON_UNKNOWN_PROPERTIES in each consumer.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from enc01_stage import STAGE, A_X, X_B, X_N, P_B   # noqa: E402
from flat import seq                               # noqa: E402

LAB = ROOT / "labs/flow/src"
LESSON = json.loads((ROOT / "content/lessons/enc-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
LABJ = LESSON["lab"]
SRC = {
    "ser": (LAB / "demo/kotlin/sfz/enc/l01/demo/SerializationDemo.kt").read_text(),
    "formats": (LAB / "solution/kotlin/sfz/enc/l01/Formats.kt").read_text(),
    "ids": (LAB / "solution/kotlin/sfz/enc/l01/JsonIds.kt").read_text(),
    "safe": (LAB / "solution/kotlin/sfz/enc/l01/SafeDeserializer.kt").read_text(),
    "safetest": (LAB / "test/kotlin/sfz/enc/l01/SafeDeserializerTest.kt").read_text(),
    "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", ""),
    "lab": "\n".join([LABJ["run"], LABJ["done_when"]] + LABJ["files"] + LABJ["steps"]).replace("`", ""),
    # the measured output of the lab (16 of 16 fail before the work) is in the note of the lesson
    "note": (ROOT / "brief/retrofit/enc-01.md").read_text(),
    # the command of the lab: the lesson says "Run the tests from the labs folder"
    "task": "cd labs && " + LABJ["run"],
    "run": "\n".join(s.get("try", {}).get("code", {}).get("run", "") for s in LESSON["sections"]),
}


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BASE = ["oldh", "newh", "anna", "ben", "box", "fridge"]
HIDE = {X_N: "hide", P_B: "hide"}
ALL = BASE + ["nina", "list"]

things = json.loads(json.dumps(STAGE["things"]))

SEQ_READ = seq(["Ben's code", "ObjectInputStream", "AuditHook"], [
    {"from": "Ben's code", "to": "ObjectInputStream", "label": "readObject()"},
    {"from": "ObjectInputStream", "to": "ObjectInputStream", "label": "read a class name"},
    {"from": "ObjectInputStream", "to": "AuditHook", "label": "create, no constructor"},
    {"from": "ObjectInputStream", "to": "AuditHook", "label": "readObject(input)"},
    {"from": "AuditHook", "to": "AuditHook", "label": "println"},
    {"from": "ObjectInputStream", "to": "Ben's code", "label": "an AuditHook", "kind": "reply"},
    {"from": "Ben's code", "to": "Ben's code", "label": "as Authorization: fails"},
], label="Java deserialization: the stream creates the class that the bytes name and runs its readObject, and the cast fails only after that")

STORY = {
    "slug": "enc-01", "lesson": "enc-01", "section": 0,
    "title": "Pack the values, not the addresses: JSON, binary formats and serializers",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a payment in memory is a web of addresses
        {"part": 0, "title": "You move house, and a note cannot travel",
         "chips": ["One payment leaves its process", "40.00 EUR at Fern Bakery", "A copied address points nowhere"],
         "show": BASE, "links": HIDE, "set": {"box": {"goods": False}},
         "beats": [
             {"say": "You move house. Anna packs at the old house, and Ben unpacks at the new house.",
              "mark": ["anna", "ben"], "notes": [["top", "old house to new house", "sand"]]},
             {"say": "On the fridge, a note says \"pans: left cupboard\". Anna packs the note, and not the pans.",
              "voice": "On the fridge, a note says: pans, left cupboard. Anna packs the note, and not the pans.",
              "mark": ["fridge"], "move": [[A_X, "write", 0]], "notes": [["bottom", "pans: left cupboard", "sand"]]},
             {"say": "That evening, Ben opens the left cupboard of the new kitchen. It is empty.",
              "mark": ["ben"], "move": [[X_B, "msg", 0]], "notes": [["bottom", "this left cupboard: empty", "danger"]]},
             {"say": "The note was an address. It was correct only in the old kitchen.",
              "mark": ["fridge"], "notes": [["bottom", "only the old kitchen", "danger"]]},
             {"say": "Your payment program has the same problem. It sends one card payment of 40.00 euros at Fern Bakery to other programs.",
              "voice": "Your payment program has the same problem. It sends one card payment of forty euros at Fern Bakery to other programs.",
              "mark": ["anna"], "notes": [["top", "one payment: 40.00 EUR", "sand"]]},
         ]},
        {"part": 0, "title": "Three fields of the payment hold addresses",
         "chips": ["`data class Authorization`", "Two `Long` values, three references", "An address works in one process"],
         "show": BASE, "links": HIDE, "set": {"box": {"goods": False}},
         "code": {"title": "The payment in Kotlin", "lines": cut("text",
             "data class Authorization(",
             "  val paymentId: Long,",
             "  val merchant: String,",
             "  val amountMinor: Long,",
             "  val currency: String,",
             "  val tags: List<String>,",
             ")")},
         "beats": [
             {"say": "In the code, Anna is the payment program, and the payment is a Kotlin object. Ben is a program that reads it.",
              "mark": ["anna"], "line": [0], "notes": [["top", "Anna: the payment program", "sand"]]},
             {"say": "The two `Long` fields hold their values in the object itself.",
              "voice": "The two long fields hold their values in the object itself.",
              "mark": ["anna"], "line": [1, 3]},
             {"say": "The fields `merchant`, `currency` and `tags` hold references, the addresses of other objects. The list points to an array of two strings.",
              "voice": "The fields merchant, currency and tags hold references, the addresses of other objects. The list points to an array of two strings.",
              "mark": ["fridge"], "line": [2, 4, 5], "notes": [["top", "three fields hold addresses", "plain"]]},
             {"say": "An address is valid only inside one process. Each process has its own virtual addresses.",
              "mark": ["fridge"], "notes": [["top", "an address: one process only", "plain"]]},
             {"say": "The garbage collector also moves objects. So a raw copy of memory points to whatever is at that address on the other machine.",
              "mark": ["ben"], "notes": [["bottom", "a raw copy points elsewhere", "danger"]]},
         ]},
        {"part": 0, "title": "An encoder writes each value into bytes",
         "chips": ["Encoding and decoding", "Values, lengths, types, names", "Each format answers four questions"],
         "show": BASE, "links": HIDE, "set": {"box": {"goods": False}},
         "code": {"title": "Four questions for each format", "lines": cut("text",
             "1. Can a program in another language read",
             "   the bytes?",
             "2. How many bytes does one record take?",
             "3. Is decoding safe when a stranger wrote",
             "   the bytes?",
             "4. What occurs when the shape of the record",
             "   changes?")},
         "beats": [
             {"say": "So Anna packs the pans themselves into the box. She writes a label on each item.",
              "mark": ["box"], "set": {"box": {"goods": True}}, "move": [[A_X, "write", 0]]},
             {"say": "In the code, the box is one row of bytes, and each label is a field name.",
              "mark": ["box"], "set": {"box": {"goods": True}}, "notes": [["top", "box: bytes, label: field name", "sand"]]},
             {"say": "An encoder walks the objects and writes each value out. It adds lengths, types and often the field names.",
              "mark": ["box"], "set": {"box": {"goods": True}}, "notes": [["top", "values, lengths, types, names", "plain"]]},
             {"say": "The name of that step is encoding. Decoding turns the bytes back into objects.",
              "mark": ["ben"], "set": {"box": {"goods": True}}, "move": [[X_B, "msg", 0]],
              "notes": [["top", "encoding, then decoding", "sand"]]},
             {"say": "Files, network messages, Redis values, Kafka records and PostgreSQL rows are all bytes. Each format answers four questions.",
              "voice": "Files, network messages, Redis values, Kafka records and Postgres rows are all bytes. Each format answers four questions.",
              "mark": ["box"], "set": {"box": {"goods": True}}, "line": [0, 1, 2, 3, 4, 5, 6]},
         ]},
        # ================= part 2: Java serialization lets the bytes choose the code that runs
        {"part": 1, "title": "Anna's first box names its own helper",
         "chips": ["`Serializable` and `readObject()`", "309 bytes, starting `ac ed 00 05`", "Only the JVM reads it"],
         "show": BASE, "links": HIDE,
         "code": {"title": "SerializationDemo.kt", "lines": cut("ser box2",
             "fun serialize(o: Any): ByteArray =",
             "  ...ObjectOutputStream(out).use {",
             "    it.writeObject(o) }...",
             "",
             "An Authorization takes 309 bytes.",
             "The first four: ac ed 00 05",
             "The bytes name the class: true")},
         "beats": [
             {"say": "Anna tries the easy way first. Her box names the helper who unpacks it at the new house.",
              "mark": ["box"], "move": [[X_B, "msg", 0]], "notes": [["top", "the box names its helper", "sand"]]},
             {"say": "In the code, this is Java serialization. Mark the class `Serializable`, and write it with an `ObjectOutputStream`.",
              "voice": "In the code, this is Java serialization. Mark the class serializable, and write it with an object output stream.",
              "mark": ["anna"], "line": [0, 1, 2]},
             {"say": "On the test Mac, the payment took 309 bytes. The first four bytes were `ac ed 00 05`.",
              "voice": "On the test Mac, the payment took three hundred nine bytes. The first four bytes were A C, E D, zero zero, zero five.",
              "mark": ["box"], "line": [4, 5], "notes": [["top", "309 bytes, class name inside", "plain"]]},
             {"say": "The bytes hold the full class name, and the name and type of each field. Only the JVM reads this format.",
              "voice": "The bytes hold the full class name, and the name and type of each field. Only the J V M reads this format.",
              "mark": ["box"], "line": [6]},
             {"say": "Ben reads the box with `readObject()`. What does that call do first?",
              "voice": "Ben reads the box with read object. What does that call do first?",
              "mark": ["ben"]},
         ]},
        {"part": 1, "title": "A stranger's box names a different helper",
         "chips": ["Bytes from outside the process", "They name `AuditHook`", "Its code runs in your decoder"],
         "show": ["oldh", "newh", "anna", "ben", "fridge", "parcel"],
         "links": {X_N: "hide", A_X: "hide", X_B: "hide", P_B: "solid"},
         "code": {"title": "SerializationDemo.kt", "lines": cut("ser",
             "class AuditHook(val note: String)...",
             "  private fun readObject(",
             "      input: ObjectInputStream) {",
             "    input.defaultReadObject()",
             "    println(\"  AuditHook.readObject ran,",
             "  }",
             "}",
             "val hostile = serialize(AuditHook(")},
         "beats": [
             {"say": "Then a box from a stranger comes to the door. It looks like a box from Anna.",
              "mark": ["parcel"], "move": [[P_B, "poison", 0]]},
             {"say": "But its label names a different helper. In the demo, the bytes name a class called `AuditHook`.",
              "voice": "But its label names a different helper. In the demo, the bytes name a class called audit hook.",
              "mark": ["parcel"], "line": [0, 7], "notes": [["bottom", "the bytes name AuditHook", "danger"]]},
             {"say": "`AuditHook` is harmless here. It has a private `readObject` method, and that method prints one line.",
              "voice": "Audit hook is harmless here. It has a private read object method, and that method prints one line.",
              "mark": ["parcel"], "line": [1, 2, 3, 4]},
             {"say": "Ben expects a payment. Make a guess: does the line print before Ben checks the type, or after?",
              "mark": ["ben"], "notes": [["bottom", "before the check, or after?", "plain"]]},
         ]},
        {"part": 1, "title": "The helper runs before the cast checks the type",
         "chips": ["`readObject()`, then the cast", "No constructor runs", "`ClassCastException` comes too late"],
         "flat": {"svg": SEQ_READ},
         "code": {"title": "Output of SerializationDemo", "lines": cut("box2",
             "Decode them expecting an Authorization,",
             "  with no filter:",
             "  AuditHook.readObject ran, note =",
             "  'chosen by whoever wrote the bytes'",
             "  ClassCastException, but only after",
             "  readObject had run")},
         "beats": [
             {"say": "Here is the order of the read. Ben's code calls `readObject()`, and the stream reads a class name from the bytes.",
              "voice": "Here is the order of the read. Ben's code calls read object, and the stream reads a class name from the bytes.",
              "n": 2, "hi": ["m0", "m1"], "line": [0, 1]},
             {"say": "The stream loads that class and creates the object. No constructor runs.",
              "n": 3, "hi": ["m2"]},
             {"say": "The stream fills the fields. Then it calls the private `readObject` method of the class.",
              "voice": "The stream fills the fields. Then it calls the private read object method of the class.",
              "n": 4, "hi": ["m3"]},
             {"say": "So the line of `AuditHook` prints first, inside the decoder.",
              "voice": "So the line of audit hook prints first, inside the decoder.",
              "n": 5, "hi": ["m4"], "line": [2, 3]},
             {"say": "Only then does the cast run, and the `ClassCastException` comes. It comes too late.",
              "voice": "Only then does the cast run, and the class cast error comes. It comes too late.",
              "n": 7, "hi": ["m5", "m6"], "line": [4, 5]},
         ]},
        {"part": 1, "title": "A chain of helpers can run any command",
         "chips": ["Each serializable class can run", "A gadget chain", "CVE-2015-4852 in WebLogic"],
         "show": ["oldh", "newh", "anna", "ben", "fridge", "parcel"],
         "links": {X_N: "hide", A_X: "hide", X_B: "hide", P_B: "solid"},
         "beats": [
             {"say": "The classpath holds the JDK and each library of the program. Each serializable class there can run in the decoder.",
              "voice": "The classpath holds the J D K and each library of the program. Each serializable class there can run in the decoder.",
              "mark": ["ben"], "notes": [["bottom", "each class on the classpath", "plain"]]},
             {"say": "An attacker picks classes whose `readObject` calls methods on their fields. The attacker links them until the last call starts a command.",
              "voice": "An attacker picks classes whose read object method calls methods on their fields. The attacker links them until the last call starts a command.",
              "mark": ["parcel"], "move": [[P_B, "poison", 0]]},
             {"say": "Such a chain is a gadget chain.",
              "mark": ["parcel"], "notes": [["bottom", "a gadget chain", "danger"]]},
             {"say": "This occurred in production. CVE-2015-4852 says that remote attackers can run any command on Oracle WebLogic Server.",
              "voice": "This occurred in production. A security record of twenty fifteen says that remote attackers can run any command on Oracle WebLogic Server.",
              "mark": ["parcel"], "notes": [["bottom", "CVE-2015-4852: any command", "danger"]]},
             {"say": "The chain went through the library Apache Commons Collections. So how does Ben stop a helper that he never met?",
              "mark": ["ben"]},
         ]},
        {"part": 1, "title": "A guard checks each helper against an allow list",
         "chips": ["`ObjectInputFilter`, from JDK 9", "`!*` rejects each other class", "A list of bad classes misses one"],
         "callout": ["warn", "Rule", "Never decode Java serialization from a stranger. Allow only the classes that you name."],
         "show": ["anna", "ben", "fridge", "parcel", "bar"],
         "links": {X_N: "hide", A_X: "hide", X_B: "hide", P_B: "solid"},
         "code": {"title": "SafeDeserializer.kt", "lines": cut("safe",
             "ObjectInputFilter.Config.createFilter(",
             "  \"maxdepth=5;sfz.enc.l01.Authorization;",
             "  java.util.ArrayList;",
             "  java.util.Arrays\\$ArrayList;",
             "  java.lang.String;java.lang.Object;!*\"",
             "input.setObjectInputFilter(filter)",
             "input.readObject() as Authorization")},
         "beats": [
             {"say": "So Ben puts a guard at the door. The guard holds a list of the helpers that Ben allows.",
              "mark": ["bar"], "notes": [["bottom", "a guard: an allow list", "mint"]]},
             {"say": "In the code, the guard is a filter, from JDK 9. The stream asks the filter about each class before it creates an object.",
              "voice": "In the code, the guard is a filter, from J D K nine. The stream asks the filter about each class before it creates an object.",
              "mark": ["bar"], "line": [0]},
             {"say": "Each exact name allows one class. The end of the list, `!*`, rejects each other class.",
              "voice": "Each exact name allows one class. The end of the list, an exclamation mark and a star, rejects each other class.",
              "mark": ["bar"], "line": [1, 2, 3, 4]},
             {"say": "Set the filter before the first `readObject`. With it, the demo printed `filter status: REJECTED`, and `AuditHook` never ran.",
              "voice": "Set the filter before the first read object. With it, the demo printed filter status rejected, and audit hook never ran.",
              "mark": ["bar"], "line": [5, 6], "move": [[P_B, "poison", 0]], "notes": [["bottom", "filter status: REJECTED", "mint"]]},
             {"say": "A list of bad classes always misses the next gadget. So list the good ones.",
              "mark": ["bar"], "notes": [["bottom", "list the good classes", "mint"]]},
         ]},
        {"part": 1, "title": "The guard names classes, not whole packages",
         "chips": ["Name each class exactly", "Jackson's list asks about `Object[]`", "`readObject() as` checks too late"],
         "show": ["anna", "ben", "fridge", "parcel", "bar"],
         "links": {X_N: "hide", A_X: "hide", X_B: "hide", P_B: "solid"},
         "code": {"title": "Lab and test Mac", "lines": cut("worked safetest text",
             "asked: class java.util.ArrayList depth=2",
             "asked: class [Ljava.lang.Object; depth=2",
             "maxdepth=2;...;java.lang.String;!*",
             "  filter status: REJECTED",
             "// Tripwire lives in sfz.enc.l01 too:",
             "a pattern like sfz.enc.l01.* would accept it",
             "readObject() as PaymentCommand")},
         "beats": [
             {"say": "To write the list, Ben watches the questions that the filter gets for a real payment.",
              "mark": ["bar"]},
             {"say": "A payment that came through Jackson holds an `ArrayList`. That list asks about an `Object[]`, so the allow list needs `java.lang.Object`.",
              "voice": "A payment that came through Jackson holds an array list. That list asks about an object array, so the allow list needs java dot lang dot object.",
              "mark": ["bar"], "line": [0, 1]},
             {"say": "A depth limit of 2 rejected the payment, because its array is at depth 3. The lab uses a limit of 5.",
              "voice": "A depth limit of two rejected the payment, because its array is at depth three. The lab uses a limit of five.",
              "mark": ["bar"], "line": [2, 3]},
             {"say": "Do not allow a whole package. The lab test hides a tripwire class in the package of the payment.",
              "mark": ["parcel"], "line": [4, 5], "notes": [["bottom", "name each class exactly", "mint"]]},
             {"say": "The usual mistake is to trust the cast after `readObject()`. The helper runs before the cast, so the cast checks too late.",
              "voice": "The usual mistake is to trust the cast after read object. The helper runs before the cast, so the cast checks too late.",
              "mark": ["ben"], "line": [6], "notes": [["bottom", "the cast checks too late", "danger"]]},
         ]},
        # ================= part 3: JSON goes everywhere, and it rounds big numbers
        {"part": 2, "title": "A plain list in JSON runs no helper",
         "chips": ["JSON: text that each language reads", "116 bytes", "Only plain values come out"],
         "show": BASE, "links": HIDE, "set": {"box": {"tag": "JSON"}},
         "code": {"title": "The payment in JSON: 116 bytes", "lines": cut("text",
             "{\"paymentId\":1849204436731904017,",
             "\"merchant\":\"Fern Bakery\",",
             "\"amountMinor\":4000,",
             "\"currency\":\"EUR\",",
             "\"tags\":[\"card\",\"3ds\"]}")},
         "beats": [
             {"say": "So Anna tries a second way. She writes a plain list of the items, in JSON.",
              "voice": "So Anna tries a second way. She writes a plain list of the items, in Jason.",
              "mark": ["box"], "move": [[A_X, "write", 0]]},
             {"say": "JSON is text, so a program in each language reads it. The payment is 116 bytes of JSON.",
              "voice": "Jason is text, so a program in each language reads it. The payment is one hundred sixteen bytes of Jason.",
              "mark": ["box"], "line": [0, 1, 2, 3, 4], "notes": [["top", "JSON: 116 bytes of text", "plain"]]},
             {"say": "A JSON reader builds only maps, lists, strings and numbers. It never builds a class that the sender chose.",
              "voice": "A Jason reader builds only maps, lists, strings and numbers. It never builds a class that the sender chose.",
              "mark": ["ben"], "move": [[X_B, "msg", 0]], "notes": [["top", "no class, no helper", "mint"]]},
             {"say": "So the trick of the stranger has no place here. But look at the first value, the payment id.",
              "mark": ["box"], "line": [0], "notes": [["top", "paymentId: 19 digits", "sand"]]},
         ]},
        {"part": 2, "title": "Ben's browser keeps each number as a double",
         "chips": ["`JSON.parse` makes a double", "53 bits for the digits", "Near the id, doubles are 256 apart"],
         "show": BASE, "links": HIDE, "set": {"box": {"tag": "JSON"}},
         "beats": [
             {"say": "Ben's dashboard runs in a browser, and it reads the box. The browser function `JSON.parse` turns each number into a double.",
              "voice": "Ben's dashboard runs in a browser, and it reads the box. The browser function Jason dot parse turns each number into a double.",
              "mark": ["ben"], "move": [[X_B, "msg", 0]], "notes": [["top", "JSON.parse: each number a double", "plain"]]},
             {"say": "A double keeps 53 bits for its digits.",
              "voice": "A double keeps fifty-three bits for its digits.",
              "mark": ["ben"], "notes": [["top", "53 bits for the digits", "plain"]]},
             {"say": "Each whole number up to 2^53 has an exact double. Above it, the doubles are 2 apart, then 4 apart.",
              "voice": "Each whole number up to two to the power fifty-three has an exact double. Above it, the doubles are two apart, then four apart.",
              "mark": ["ben"], "notes": [["top", "2^53 = 9,007,199,254,740,992", "plain"]]},
             {"say": "The payment id is about 205 times 2^53. Near it, the doubles are 256 apart.",
              "voice": "The payment id is about two hundred five times two to the power fifty-three. Near it, the doubles are two hundred fifty-six apart.",
              "mark": ["box"], "notes": [["top", "near the id: 256 apart", "danger"]]},
             {"say": "Make a guess: which of the four numbers around 2^53 changes in a double?",
              "voice": "Make a guess: which of the four numbers around two to the power fifty-three changes in a double?",
              "mark": ["ben"]},
         ]},
        {"part": 2, "title": "The id comes back as a different payment",
         "chips": ["`BigIdDemo` on the test Mac", "Only 2^53 + 1 changes", "The id loses 17, with no error"],
         "flat": {"code": {"title": "Output of BigIdDemo", "lines": cut("box3",
             "read as a Long:    1849204436731904017",
             "read as a double:  1849204436731904000",
             "9007199254740991 -> as a double -> 9007199254740991",
             "9007199254740992 -> as a double -> 9007199254740992",
             "9007199254740993 -> as a double -> 9007199254740992",
             "9007199254740994 -> as a double -> 9007199254740994",
             "as a string:       1849204436731904017")}},
         "beats": [
             {"say": "Here is the output of `BigIdDemo` on the test Mac. 2^53 minus 1 and 2^53 come back exact.",
              "voice": "Here is the output of the big id demo on the test Mac. Two to the power fifty-three minus one, and two to the power fifty-three, come back exact.",
              "line": [2, 3]},
             {"say": "2^53 plus 1 comes back 1 less. Above 2^53, a double holds only even numbers.",
              "voice": "Two to the power fifty-three plus one comes back one less. Above two to the power fifty-three, a double holds only even numbers.",
              "line": [4, 5]},
             {"say": "Now the payment id. Read as a `Long`, it keeps its 19 digits.",
              "voice": "Now the payment id. Read as a long, it keeps its nineteen digits.",
              "line": [0]},
             {"say": "Read as a double, it ends in 4000. Node 24 printed the same number.",
              "voice": "Read as a double, it ends in four thousand. Node twenty-four printed the same number.",
              "line": [1]},
             {"say": "That is 17 less: a different payment. No error comes.",
              "voice": "That is seventeen less: a different payment. No error comes.",
              "line": [0, 1]},
         ]},
        {"part": 2, "title": "Two payments show one id, and quotes fix it",
         "chips": ["RFC 8259: exact up to 2^53 - 1", "4017, 4100: both 4000", "Old writers still send numbers"],
         "show": BASE, "links": HIDE, "set": {"box": {"tag": "JSON"}},
         "code": {"title": "JsonIds.kt", "lines": cut("ids",
             "const val MAX_SAFE: Long = (1L shl 53) - 1",
             "fun toJson(a: Authorization): String {",
             "  val node = Formats.json...",
             "    .valueToTree<ObjectNode>(a)",
             "  node.put(\"paymentId\",",
             "    a.paymentId.toString())",
             "  ...writeValueAsString(node)",
             "}")},
         "beats": [
             {"say": "The next payment of the bakery ends in 4100. It also shows 4000, so Ben sees two payments with one id.",
              "voice": "The next payment of the bakery ends in four thousand one hundred. It also shows four thousand, so Ben sees two payments with one id.",
              "mark": ["ben"], "move": [[X_B, "msg", 0]], "notes": [["top", "4017, 4100: both 4000", "danger"]]},
             {"say": "Why does JSON not stop this? Its standard, RFC 8259, lets each reader set its own limits for numbers.",
              "voice": "Why does Jason not stop this? Its standard, R F C eight thousand two hundred fifty-nine, lets each reader set its own limits for numbers.",
              "mark": ["box"], "notes": [["top", "RFC 8259: reader sets limits", "plain"]]},
             {"say": "Whole numbers up to 2^53 minus 1 are exact in each reader. Ids from a 64-bit generator are far above that.",
              "voice": "Whole numbers up to two to the power fifty-three minus one are exact in each reader. Ids from a sixty-four bit generator are far above that.",
              "mark": ["box"], "line": [0]},
             {"say": "The fix is quotes. As a string, the id keeps its 19 digits in each reader.",
              "voice": "The fix is quotes. As a string, the id keeps its nineteen digits in each reader.",
              "mark": ["box"], "line": [1, 2, 3, 4, 5, 6, 7], "notes": [["top", "a string: all 19 digits", "mint"]]},
             {"say": "Jackson reads the string into a `Long` with no extra setting. Accept the old number form too, because old writers still send it for a time.",
              "voice": "Jackson reads the string into a long with no extra setting. Accept the old number form too, because old writers still send it for a time.",
              "mark": ["ben"], "move": [[X_B, "msg", 0]]},
         ]},
        # ================= part 4: JSON carries no schema, so each reader guesses
        {"part": 3, "title": "One new item passes Ben and stops Nina",
         "chips": ["Node and Jackson read one record", "`tipMinor` gives Node 6 keys", "Jackson fails, with no warning first"],
         "show": BASE + ["nina"], "links": {P_B: "hide"}, "set": {"box": {"tag": "JSON"}},
         "code": {"title": "Output of UnknownFieldDemo", "lines": cut("box4",
             "== a field the class does not know",
             "   UnrecognizedPropertyException:",
             "   Unrecognized field \"tipMinor\"",
             "== a field that is missing",
             "   KotlinInvalidNullException:",
             "   no value for tags")},
         "beats": [
             {"say": "Nina unpacks a second copy of each box. In the code, she is a Kotlin service that reads the payment with Jackson.",
              "mark": ["nina"], "move": [[X_N, "msg", 0]], "notes": [["top", "Nina: Kotlin and Jackson", "sand"]]},
             {"say": "Anna adds a new item: a tip of 200, in a field called `tipMinor`.",
              "voice": "Anna adds a new item: a tip of two hundred, in a field called tip minor.",
              "mark": ["box"], "move": [[A_X, "write", 0]], "notes": [["top", "new field: tipMinor = 200", "plain"]]},
             {"say": "Ben reads it in Node, and his record has 6 keys. He keeps the tip.",
              "voice": "Ben reads it in Node, and his record has six keys. He keeps the tip.",
              "mark": ["ben"], "move": [[X_B, "msg", 0]], "notes": [["top", "Node: 6 keys", "mint"]]},
             {"say": "Nina reads the same box and stops with an `UnrecognizedPropertyException`. Her Kotlin class has no field for the tip.",
              "voice": "Nina reads the same box and stops with an unrecognized property error. Her Kotlin class has no field for the tip.",
              "mark": ["nina"], "move": [[X_N, "msg", 0]], "line": [0, 1, 2],
              "notes": [["top", "Jackson: unrecognized field", "danger"]]},
             {"say": "A box with no `tags` stops Nina too, because her `tags` field cannot be null. Nothing in the bytes warned either team.",
              "voice": "A box with no tags stops Nina too, because her tags field cannot be null. Nothing in the bytes warned either team.",
              "mark": ["nina"], "line": [3, 4, 5], "notes": [["top", "no tags: Nina stops too", "danger"]]},
         ]},
        {"part": 3, "title": "No packing list travels in a JSON box",
         "chips": ["A schema: fields and types", "Base64: 3 bytes become 4 characters", "One number type for all numbers"],
         "show": ALL, "links": {P_B: "hide"}, "set": {"box": {"tag": "JSON"}},
         "code": {"title": "From the lesson", "lines": cut("text box4",
             "head -c 3000 /dev/urandom | base64 ...",
             "  ... tr -d '\\n' | wc -c",
             "4000",
             "",
             "\"additionalProperties\": false")},
         "beats": [
             {"say": "A packing list says which items a box holds, and the kind of each item. In the code, that list is a schema.",
              "mark": ["list"], "notes": [["top", "a schema: fields and types", "sand"]]},
             {"say": "JSON carries no schema. So each reader carries its own guess in its code.",
              "voice": "Jason carries no schema. So each reader carries its own guess in its code.",
              "mark": ["list"]},
             {"say": "JSON also has no type for raw bytes. A signature travels as Base64, with 4 characters for each 3 bytes.",
              "voice": "Jason also has no type for raw bytes. A signature travels as base sixty-four, with four characters for each three bytes.",
              "mark": ["box"], "line": [0, 1]},
             {"say": "On the test Mac, 3,000 random bytes became 4,000 characters. And JSON has one number type, so `40.0` does not say if it is exact.",
              "voice": "On the test Mac, three thousand random bytes became four thousand characters. And Jason has one number type, so forty point zero does not say if it is exact.",
              "mark": ["box"], "line": [2], "notes": [["top", "3,000 bytes: 4,000 characters", "danger"]]},
             {"say": "JSON Schema writes the list down. By default it allows each field that it does not name, so set `additionalProperties` to false.",
              "voice": "Jason Schema writes the list down. By default it allows each field that it does not name, so set additional properties to false.",
              "mark": ["list"], "line": [4], "notes": [["top", "JSON Schema: the written list", "mint"]]},
             {"say": "But a JSON Schema is a check that the reader runs. It is not a part of the bytes.",
              "voice": "But a Jason Schema is a check that the reader runs. It is not a part of the bytes.",
              "mark": ["nina"]},
         ]},
        # ================= part 5: binary JSON packs the values and still spells out each name
        {"part": 4, "title": "A tighter box packs the id as a number",
         "chips": ["MessagePack, CBOR, BSON", "The id: 9 bytes, not 19 digits", "Each name is still in each record"],
         "show": ALL, "links": {P_B: "hide"}, "set": {"box": {"tag": "84 B"}},
         "code": {"title": "MessagePack bytes of the payment", "lines": cut("text",
             "85",
             "  a map with 5 entries",
             "a9 70 61 79 6d 65 6e 74 49 64",
             "  a string of 9 bytes: \"paymentId\"",
             "cf 19 a9 b1 a3 40 7b 40 11",
             "  an unsigned 64-bit integer: the id")},
         "beats": [
             {"say": "So Anna packs tighter, in a binary form of JSON. MessagePack, CBOR and BSON work this way.",
              "voice": "So Anna packs tighter, in a binary form of Jason. MessagePack, C B O R and B S O N work this way.",
              "mark": ["box"], "move": [[A_X, "write", 0]], "notes": [["top", "MessagePack, CBOR, BSON", "plain"]]},
             {"say": "They keep maps, lists, strings and numbers. But a number goes in as a number, and raw bytes have a type of their own.",
              "mark": ["box"]},
             {"say": "Each value starts with a type byte. `0x85` is a map with 5 entries.",
              "voice": "Each value starts with a type byte. Hex eight five is a map with five entries.",
              "mark": ["box"], "line": [0, 1]},
             {"say": "`0xa9` is a string of 9 bytes: the name `paymentId`.",
              "voice": "Hex A nine is a string of nine bytes: the name payment id.",
              "mark": ["box"], "line": [2, 3]},
             {"say": "The id takes 9 bytes in place of 19 digits. No reader turns it into a double.",
              "voice": "The id takes nine bytes in place of nineteen digits. No reader turns it into a double.",
              "mark": ["ben"], "line": [4, 5], "move": [[X_B, "msg", 0]], "notes": [["top", "the id: 9 bytes, exact", "mint"]]},
         ]},
        {"part": 4, "title": "The labels still fill more than half the box",
         "chips": ["MessagePack: 84 bytes", "The names take 45 of them", "BSON is larger than JSON"],
         "show": ALL, "links": {P_B: "hide"}, "set": {"box": {"tag": "84 B"}},
         "code": {"title": "Bytes on the test Mac", "lines": cut("text",
             "Java serialization | 309",
             "BSON (MongoDB 9.0, no _id) | 123",
             "JSON | 116",
             "CBOR (Jackson) | 85",
             "MessagePack | 84",
             "The five values as a MessagePack array | 39")},
         "beats": [
             {"say": "Now make a guess. How small does the box get, and how much of it is labels?",
              "mark": ["box"]},
             {"say": "On the test Mac, JSON took 116 bytes, CBOR took 85, and MessagePack took 84.",
              "voice": "On the test Mac, Jason took one hundred sixteen bytes, C B O R took eighty-five, and MessagePack took eighty-four.",
              "mark": ["box"], "line": [2, 3, 4], "notes": [["top", "116, 85, 84 bytes", "plain"]]},
             {"say": "BSON, the format of MongoDB, took 123 bytes, more than JSON. It puts a length before each string and ends each name with a zero byte.",
              "voice": "B S O N, the format of Mongo D B, took one hundred twenty-three bytes, more than Jason. It puts a length before each string and ends each name with a zero byte.",
              "mark": ["box"], "line": [1]},
             {"say": "But in each of them, the names are still there: `paymentId`, `merchant`, `amountMinor`, `currency` and `tags`.",
              "voice": "But in each of them, the names are still there: payment id, merchant, amount minor, currency and tags.",
              "mark": ["list"]},
             {"say": "Java serialization took 309. The same five values with no names took 39.",
              "voice": "Java serialization took three hundred nine. The same five values with no names took thirty-nine.",
              "mark": ["box"], "line": [0, 5], "notes": [["bottom", "no names: 39 bytes", "mint"]]},
             {"say": "So the names cost 45 of the 84 bytes, more than half of the record.",
              "voice": "So the names cost forty-five of the eighty-four bytes, more than half of the record.",
              "mark": ["box"], "line": [4, 5], "notes": [["top", "names: 45 of 84 bytes", "danger"]]},
         ]},
        {"part": 4, "title": "With no labels, Anna and Ben must agree first",
         "chips": ["`Formats.positional`", "39 bytes", "It works only with a shared order"],
         "callout": ["insight", "Rule", "Each name in each record costs bytes. To drop the names, agree on a schema first."],
         "show": ALL, "links": {P_B: "hide"}, "set": {"box": {"tag": "39 B"}},
         "code": {"title": "Formats.kt and SizesDemo", "lines": cut("formats box5",
             "fun positional(a: Authorization)...",
             "  listOf(a.paymentId, a.merchant,",
             "    a.amountMinor, a.currency, a.tags)",
             "",
             "MessagePack, no names    39 bytes")},
         "beats": [
             {"say": "Values with no labels work only if Anna and Ben agree first on the order and the type.",
              "mark": ["anna", "ben"], "notes": [["top", "agree on the order first", "plain"]]},
             {"say": "In the lab, `positional` writes the five values in a fixed order. MessagePack makes 39 bytes of them.",
              "voice": "In the lab, the positional function writes the five values in a fixed order. MessagePack makes thirty-nine bytes of them.",
              "mark": ["box"], "line": [0, 1, 2, 4], "move": [[A_X, "write", 0]]},
             {"say": "That agreement is the packing list, written down before the move. It is a schema.",
              "mark": ["list"], "notes": [["top", "the agreement: a schema", "sand"]]},
             {"say": "But what occurs when Anna adds an item, and Ben still has the old list? That is the fourth question, and the next problem.",
              "mark": ["ben"], "notes": [["top", "and when the list changes?", "plain"]]},
         ]},
        # ================= all parts: on your computer, then the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["The JDK and Gradle, no Docker", "16 tests fail, then pass", "All 16 fail before your code"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task lab note run box5",
             "cd labs",
             "./gradlew :flow:test --tests 'sfz.enc.l01.*'",
             "16 completed, 16 failed",
             "flow/src/main/kotlin/sfz/enc/l01/Formats.kt",
             "flow/src/main/kotlin/sfz/enc/l01/JsonIds.kt",
             "flow/src/main/kotlin/sfz/enc/l01/SafeDeserializer.kt",
             "./gradlew :flow:test --tests 'sfz.enc.l01.*'",
             "All 16 tests in FormatsTest, JsonIdsTest and",
             "SafeDeserializerTest pass.",
             "./gradlew -q :flow:demo -Pmain=sfz.enc.l01.demo.SizesDemoKt",
             "MessagePack              84 bytes",
             "MessagePack, no names    39 bytes")}},
         "beats": [
             {"say": "Now do it on your own computer. The lab needs no Docker, so go to the `labs` folder.",
              "voice": "Now do it on your own computer. The lab needs no Docker, so go to the labs folder.",
              "line": [0]},
             {"say": "Run the tests of the lab with Gradle. On the test Mac, all 16 tests failed at first.",
              "voice": "Run the tests of the lab with Gradle. On the test Mac, all sixteen tests failed at first.",
              "line": [1, 2]},
             {"say": "Write the three files: the formats, the safe ids for JSON, and the safe decoder with its allow list.",
              "voice": "Write the three files: the formats, the safe ids for Jason, and the safe decoder with its allow list.",
              "line": [3, 4, 5]},
             {"say": "Run the tests again, until all 16 pass.",
              "voice": "Run the tests again, until all sixteen pass.",
              "line": [6, 7, 8]},
             {"say": "Then run `SizesDemo`. Find the 84 bytes and the 39 bytes in its output.",
              "voice": "Then run the sizes demo. Find the eighty-four bytes and the thirty-nine bytes in its output.",
              "line": [9, 10, 11]},
         ]},
        {"part": 4, "title": "Back at the new house, every item arrives",
         "chips": ["Values, not addresses", "Ids as strings, filters on streams", "A JSON number above 2^53"],
         "show": ALL, "links": {P_B: "hide"}, "set": {"box": {"tag": "pans"}},
         "code": {"title": "In your code", "lines": cut("text",
             "Search your code for ObjectInputStream",
             "and for readObject",
             "an id above 2^53 - 1 must travel",
             "as a string",
             "FAIL_ON_UNKNOWN_PROPERTIES")},
         "beats": [
             {"say": "The next evening, the pans are in the new kitchen. Ben's screen shows each id with its 19 digits.",
              "voice": "The next evening, the pans are in the new kitchen. Ben's screen shows each id with its nineteen digits.",
              "mark": ["ben"], "move": [[X_B, "msg", 0], [X_N, "msg", 300]], "notes": [["top", "each id: all 19 digits", "mint"]]},
             {"say": "Anna packed values, not addresses. Her boxes name no helper, and her ids travel as strings.",
              "mark": ["anna"], "move": [[A_X, "write", 0]]},
             {"say": "In your code, look for `ObjectInputStream` and `readObject`. Put an allow list on each stream that reads from outside the process.",
              "voice": "In your code, look for object input stream and read object. Put an allow list on each stream that reads from outside the process.",
              "mark": ["ben"], "line": [0, 1], "notes": [["bottom", "allow list on each stream", "mint"]]},
             {"say": "Look for each id that a browser reads. An id above 2^53 minus 1 must travel as a string.",
              "voice": "Look for each id that a browser reads. An id above two to the power fifty-three minus one must travel as a string.",
              "mark": ["ben"], "line": [2, 3]},
             {"say": "Before a writer adds a field, read the Jackson setting `FAIL_ON_UNKNOWN_PROPERTIES` of each reader.",
              "voice": "Before a writer adds a field, read the Jackson setting fail on unknown properties of each reader.",
              "mark": ["nina"], "line": [4], "notes": [["top", "new field: which reader fails?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if len(re.split(r"(?<=[.!?])\s+", t)) != len(re.split(r"(?<=[.!?])\s+", bt["say"])):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice have a different number of sentences")
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"evening", "nothing", "encoding", "decoding", "thing", "string", "setting", "packing"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
                if len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1])} characters")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
                elif "show" in st and k not in st["show"] and k not in bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: marks {k}, which the step does not show")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/enc-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
