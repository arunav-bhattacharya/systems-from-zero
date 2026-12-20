#!/usr/bin/env python3
"""The story video of enc-02, "Schemas that evolve: Protobuf, Avro and compatibility": writes content/story/enc-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/enc02_stage.py): the same cafe kitchen, the
same people and the same objects, and it plays alone.

The plan:
- The place: the kitchen of your cafe, which takes catering orders on a paper form with numbered boxes. A blank copy of the form hangs on the wall.
- The people: Mia writes the orders (the producer). Leo is a cook with the old blank (an old reader), and Ivy is a cook with the new blank (a new reader). A clerk at a registry desk checks each new blank.
- The stake: the menu changes while some cooks still have old blanks. One wrong box, and an order goes out wrong with no error.
- Steps 1 to 4 (part 1): the blank is the .proto file and a box number is a field number; each box is a key (number times 8, plus a wire type) and a value; the payment takes 42 bytes; a varint (4000 is a0 1f, Varint.encode); the declared type sets the size (10 or 9 bytes for the id, 11 or 2 bytes for -1, ZigZag).
- Steps 5 to 8 (part 2): a new box 6 (risk score 87, 44 bytes, key 30); Leo staples the unknown box and passes it on, so Ivy reads 87, and a parser that drops it gives 0; forward and backward compatible, the three rules; a reused box 3 gives a fee of 150 as the amount, and reserved stops it.
- Steps 9 to 12 (part 3): Avro drops the numbers too (38 bytes, the length byte 16); the wrong blank reads 11 as the amount with no error; the writer's schema and the reader's schema, matched by name (the default "card", the failed read with no default); where the writer's schema comes from (a container file of 1,000 records in 38,336 bytes, a short schema id and a registry).
- Steps 13 to 15 (part 4): three versions live on one day and a registry checks each new blank in a mode; the default mode checks only the last blank, so v3 passes and still cannot read v1 (a sequence diagram of the clerk); a transitive mode refuses v3; a registry checks shapes, not meaning (euros to cents).
- Steps 16 and 17: how to do it on your computer (the lab: 21 tests fail, then pass); the return.
- The first fix that fails: drop the box numbers too, and write only the answers in order (Avro). The order gets smaller, and a cook with the wrong blank reads 11 as the amount, with no error.
- The turn: the reader gets the exact blank of the writer from a registry, and the clerk checks each new blank against each old blank (a transitive mode), because the default check looks only at the last blank.
- The real thing: the .proto file, the output of ProtoBytesDemo, UnknownFieldsDemo and AvroDemo, Varint.encode and RegistryGate.isCompatible of the lab, in code panels.
- The cost or the limit: Avro needs the writer's schema at each read; the default mode misses a chain of changes; a registry checks shapes and not meaning, so a new meaning needs a new field.
- The return: the menu changes again, and each cook reads each order. In your code, look for the mode that guards your topic, a reserved line for each deleted number, and a new field for each new meaning.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from enc02_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/flow/src"
LESSON = json.loads((ROOT / "content/lessons/enc-02.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "varint": (LAB / "solution/kotlin/sfz/enc/l02/Varint.kt").read_text(),
    "codec": (LAB / "solution/kotlin/sfz/enc/l02/ProtoCodec.kt").read_text(),
    "gate": (LAB / "solution/kotlin/sfz/enc/l02/RegistryGate.kt").read_text(),
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "note": (ROOT / "brief/retrofit/enc-02.md").read_text(),
    # the lesson says "from the labs folder"
    "task": "cd labs",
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


M_O, O_L, O_I = "mo", "ol", "oi"
BASE = ["blank", "order", "mia", "leo", "ivy", "desk"]
V1 = {"title": "blank v1", "rows": ["1 id", "2 shop", "3 amount"]}
V2 = {"title": "blank v2", "rows": ["3 amount", "5 tags", "6 risk"]}
V3 = {"title": "blank v3", "rows": ["3 fee", "8 amount", "6 risk"]}
START = {"blank": V1, "order": {"ticks": [1, 1, 1, 1, 1], "note": "42 B"}, "desk": {"down": False}}
SIX = {"ticks": [1, 1, 1, 1, 1, 1], "note": "44 B"}
AVRO = {"ticks": [1, 1, 1, 1, 1], "note": "38 B"}

things = json.loads(json.dumps(STAGE["things"]))
# the tray of old orders stands further to the front, with its name under it, so that its name and the name of the
# order do not touch (the tray shows in more steps of the video than of the stage)
things["tray"]["at"] = [11, -11]
things["tray"].pop("tag", None)
slots = dict(STAGE["slots"])

SEQ_GATE = seq(["Mia", "Clerk", "Blank v2", "Blank v1"], [
    {"from": "Mia", "to": "Clerk", "label": "register v3"},
    {"from": "Clerk", "to": "Blank v2", "label": "v3 reads v2?"},
    {"from": "Blank v2", "to": "Clerk", "label": "yes", "kind": "reply"},
    {"from": "Clerk", "to": "Mia", "label": "BACKWARD: accepted", "kind": "reply"},
    {"from": "Mia", "to": "Clerk", "label": "register v3 (TRANSITIVE)"},
    {"from": "Clerk", "to": "Blank v1", "label": "v3 reads v1?"},
    {"from": "Blank v1", "to": "Clerk", "label": "no: STRING vs INT", "kind": "reply"},
    {"from": "Clerk", "to": "Mia", "label": "refused", "kind": "reply"},
], label="The registry checks v3: the default mode asks only v2, a transitive mode also asks v1 and refuses")

STORY = {
    "slug": "enc-02", "lesson": "enc-02", "section": 0,
    "title": "One blank form, many cooks: schemas that evolve",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": slots,
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: numbers in place of names
        {"part": 0, "title": "The cooks read each order against one blank",
         "chips": ["A `.proto` file", "`= 1` is the field number", "Old blanks stay on the wall"],
         "show": BASE, "set": START, "links": {O_I: "hide"},
         "code": {"title": "authorization.proto", "lines": cut("text",
             "message Authorization {",
             "  int64  payment_id    = 1;",
             "  string merchant      = 2;",
             "  int64  amount_minor  = 3;",
             "  string currency      = 4;",
             "  repeated string tags = 5;",
             "}")},
         "beats": [
             {"say": "Your cafe takes catering orders on a paper form with numbered boxes. A blank copy of the form hangs on the kitchen wall.",
              "mark": ["blank"], "notes": [["top", "the blank on the wall", "sand"]]},
             {"say": "Mia writes the orders. Leo and Ivy cook, and they read each order box by box against the blank.",
              "mark": ["mia"], "move": [[M_O, "write", 0], [O_L, "msg", 1400]]},
             {"say": "The menu changes often, and some cooks keep an old blank. One wrong box, and an order goes out wrong, with no error.",
              "mark": ["leo"], "notes": [["top", "a wrong box, no error", "danger"]]},
             {"say": "In the code, the blank is a schema: a file that the writer and each reader keep. Protobuf keeps it in a `.proto` file.",
              "voice": "In the code, the blank is a schema: a file that the writer and each reader keep. Protobuf keeps it in a proto file.",
              "mark": ["blank"], "line": [0], "notes": [["top", "the blank is the schema", "sand"]]},
             {"say": "Each box number is a field number. The `= 1` is not a default value, and only the number goes into the bytes.",
              "voice": "Each box number is a field number. The equals one is not a default value, and only the number goes into the bytes.",
              "mark": ["order"], "line": [1, 2, 3, 4, 5]},
         ]},
        {"part": 0, "title": "Each box is a key, then a value",
         "chips": ["Key = number × 8 + wire type", "The payment: 42 bytes", "No names in the bytes"],
         "show": BASE, "set": START, "links": {O_I: "hide"},
         "code": {"title": "Output of ProtoBytesDemo", "lines": cut("box0",
             "Protobuf: 42 bytes",
             "key 08 = field 1, wire type 0",
             "key 12 = field 2, wire type 2",
             "key 18 = field 3, wire type 0  4000",
             "key 22 = field 4, wire type 2  \"EUR\"",
             "key 2a = field 5, wire type 2  \"card\"",
             "key 2a = field 5, wire type 2  \"3ds\"")},
         "beats": [
             {"say": "Mia writes the payment for Fern Bakery: an id, the shop, 4000 cents, the currency, and two tags.",
              "voice": "Mia writes the payment for Fern Bakery: an id, the shop, four thousand cents, the currency, and two tags.",
              "mark": ["order"], "move": [[M_O, "write", 0]]},
             {"say": "Each box starts with a key: the field number times 8, plus a wire type from 0 to 7.",
              "voice": "Each box starts with a key: the field number times eight, plus a wire type from zero to seven.",
              "mark": ["order"], "line": [1, 2], "notes": [["top", "key: field×8 + type", "plain"]]},
             {"say": "The wire type tells the cook where the answer ends. Type 0 is a whole number, and type 2 is a length, then that many bytes.",
              "voice": "The wire type tells the cook where the answer ends. Type zero is a whole number, and type two is a length, then that many bytes.",
              "mark": ["leo"], "line": [2, 3], "move": [[O_L, "msg", 0]]},
             {"say": "Make a guess: how many bytes does the full payment take, with no names?",
              "mark": ["order"]},
             {"say": "On the test Mac, protobuf-java wrote it in 42 bytes. The list repeats the key `2a` for each tag.",
              "voice": "On the test Mac, protobuf java wrote it in forty-two bytes. The list repeats the key two A for each tag.",
              "mark": ["order"], "line": [0, 5, 6], "notes": [["top", "Protobuf: 42 bytes", "mint"]]},
         ]},
        {"part": 0, "title": "A varint keeps seven bits in each byte",
         "chips": ["`Varint.encode`", "4000 is `a0 1f`", "Below 128: one byte"],
         "show": BASE, "set": START, "links": {O_I: "hide"},
         "code": {"title": "Varint.kt", "lines": cut("varint",
             "fun encode(value: Long): ByteArray {",
             "  var v = value",
             "  while (v ushr 7 != 0L) {",
             "    out.write(((v and 0x7f) or 0x80)...",
             "    v = v ushr 7",
             "  }",
             "  out.write(v.toInt())",
             "}")},
         "beats": [
             {"say": "A whole number goes in as a varint. Each byte keeps seven bits of the number, the lowest bits first.",
              "mark": ["order"], "line": [2, 3, 4]},
             {"say": "The top bit of a byte says that one more byte follows. The last byte has its top bit clear.",
              "mark": ["order"], "line": [3, 6]},
             {"say": "So the amount 4000 is two bytes, `a0 1f`. The lowest seven bits are 32, with the top bit set, and the rest is 31.",
              "voice": "So the amount four thousand is two bytes: A zero, one F. The lowest seven bits are thirty-two, with the top bit set, and the rest is thirty-one.",
              "mark": ["order"], "notes": [["top", "4000 = a0 1f", "plain"]]},
             {"say": "Each number below 128 takes one byte. Each key of this blank is below 128 too.",
              "voice": "Each number below one hundred twenty-eight takes one byte. Each key of this blank is below one hundred twenty-eight too.",
              "mark": ["blank"]},
         ]},
        {"part": 0, "title": "The declared type decides the size",
         "chips": ["`int64`, `fixed64`, `sint64`", "-1: 11 bytes or 2 bytes", "A wrong type costs bytes"],
         "show": BASE, "set": START, "links": {O_I: "hide"},
         "code": {"title": "Output of ProtoBytesDemo", "lines": cut("box0",
             "payment id as int64:   10 bytes",
             "payment id as fixed64: 9 bytes",
             "-1 as int64:           11 bytes",
             "-1 as sint64:          2 bytes")},
         "beats": [
             {"say": "The type on the blank decides the size. The long payment id took 10 bytes with its key as `int64`, and 9 as `fixed64`.",
              "voice": "The type on the blank decides the size. The long payment id took ten bytes with its key as int sixty-four, and nine as fixed sixty-four.",
              "mark": ["blank"], "line": [0, 1]},
             {"say": "The number -1 took 11 bytes as `int64`. A negative varint always fills ten bytes.",
              "voice": "The number minus one took eleven bytes as int sixty-four. A negative varint always fills ten bytes.",
              "mark": ["order"], "line": [2], "notes": [["top", "-1 as int64: 11 bytes", "danger"]]},
             {"say": "As `sint64`, it took 2 bytes. ZigZag first maps -1 to 1, so small negative numbers stay small.",
              "voice": "As S int sixty-four, it took two bytes. Zig zag first maps minus one to one, so small negative numbers stay small.",
              "mark": ["order"], "line": [3], "notes": [["top", "-1 as sint64: 2 bytes", "mint"]]},
             {"say": "Then the fraud team wants a new box 6 on the form. What does Leo do with a box that his blank does not have?",
              "voice": "Then the fraud team wants a new box six on the form. What does Leo do with a box that his blank does not have?",
              "mark": ["leo"]},
         ]},
        # ================= part 2: unknown fields, and a reused number
        {"part": 1, "title": "Leo meets box 6 and staples it on",
         "chips": ["A v2 writer, a v1 reader", "Key `30`: field 6, type 0", "Leo has no box 6"],
         "show": BASE, "set": dict(START, blank=V2, order=SIX), "links": {O_I: "hide"},
         "code": {"title": "UnknownFieldsDemo.kt", "lines": cut("box1",
             "val fromV2 = DemoSchemas.build(v2,",
             "  ...(\"risk_score\" to 87L))",
             "val read = DynamicMessage.parseFrom(...",
             "read.unknownFields.asMap().keys",
             "v2 wrote 44 bytes, ending in 30 57",
             "v1 sees unknown fields: [6]")},
         "beats": [
             {"say": "The new blank has box 6, a risk score. Mia writes 87 in it, and the order grows to 44 bytes.",
              "voice": "The new blank has box six, a risk score. Mia writes eighty-seven in it, and the order grows to forty-four bytes.",
              "mark": ["order"], "move": [[M_O, "write", 0]], "line": [0, 1, 4], "notes": [["top", "box 6: risk score 87", "plain"]]},
             {"say": "Services change one at a time. Leo still reads with the old blank, and it ends at box 5.",
              "voice": "Services change one at a time. Leo still reads with the old blank, and it ends at box five.",
              "mark": ["leo"], "notes": [["top", "Leo: the old blank", "sand"]]},
             {"say": "Leo meets the key `30`: 6 times 8, plus 0. So he reads one whole number, and he has no box for it.",
              "voice": "Leo meets the key three zero: six times eight, plus zero. So he reads one whole number, and he has no box for it.",
              "mark": ["leo"], "move": [[O_L, "msg", 0]], "line": [2]},
             {"say": "He does not throw box 6 away, and staples it to the order. In the code, box 6 is an unknown field.",
              "voice": "He does not throw box six away, and staples it to the order. In the code, box six is an unknown field.",
              "mark": ["order"], "line": [3, 5], "notes": [["top", "unknown fields: [6]", "sand"]]},
         ]},
        {"part": 1, "title": "The stapled box keeps the score of 87",
         "chips": ["Leo changes the amount to 4500", "The normal parser: 87", "A parser that drops it: 0"],
         "show": BASE, "set": dict(START, blank=V2, order=SIX),
         "code": {"title": "Output of UnknownFieldsDemo", "lines": cut("box1",
             "v1 sees unknown fields: [6]",
             "after v1's update, v2 reads",
             "  risk_score = 87",
             "with DiscardUnknownFieldsParser,",
             "  v2 reads risk_score = 0")},
         "beats": [
             {"say": "Leo changes the amount to 4500. He passes the order on, with box 6 still stapled to it.",
              "voice": "Leo changes the amount to four thousand five hundred. He passes the order on, with box six still stapled to it.",
              "mark": ["leo"], "line": [0]},
             {"say": "Ivy has the new blank. She reads the risk score, and it is still 87, the value of the writer.",
              "voice": "Ivy has the new blank. She reads the risk score, and it is still eighty-seven, the value of the writer.",
              "mark": ["ivy"], "move": [[O_I, "msg", 0]], "line": [1, 2], "notes": [["top", "Ivy reads 87", "mint"]]},
             {"say": "The proto3 guide says that a message keeps its unknown fields when it parses and when it writes.",
              "voice": "The proto three guide says that a message keeps its unknown fields when it parses and when it writes.",
              "mark": ["order"]},
             {"say": "Now a cook who throws the stapled box away. The lab does this with `DiscardUnknownFieldsParser`.",
              "voice": "Now a cook who throws the stapled box away. The lab does this with the discard unknown fields parser.",
              "mark": ["leo"], "line": [3], "set": {"order": {"ticks": [1, 1, 1, 1, 1], "note": "44 B"}}},
             {"say": "Ivy then reads a risk score of 0. The score of the fraud team is gone, and nothing fails.",
              "voice": "Ivy then reads a risk score of zero. The score of the fraud team is gone, and nothing fails.",
              "mark": ["ivy"], "move": [[O_I, "msg", 0]], "line": [4], "set": {"order": {"ticks": [1, 1, 1, 1, 1], "note": "44 B"}},
              "notes": [["top", "dropped box: score 0", "danger"]]},
         ]},
        {"part": 1, "title": "Compatibility has two directions and three rules",
         "chips": ["Forward: old reads new", "Backward: new reads old", "Rules from the proto3 guide"],
         "show": BASE, "set": dict(START, blank=V2, order=SIX),
         "beats": [
             {"say": "Leo read an order from the new blank. Old code that reads new data is forward compatible.",
              "mark": ["leo"], "move": [[O_L, "msg", 0]], "notes": [["top", "forward: old reads new", "plain"]]},
             {"say": "Ivy reads an old order with no box 6, and she gets the default, 0. New code that reads old data is backward compatible.",
              "voice": "Ivy reads an old order with no box six, and she gets the default, zero. New code that reads old data is backward compatible.",
              "mark": ["ivy"], "move": [[O_I, "msg", 0]], "notes": [["top", "backward: new reads old", "plain"]]},
             {"say": "The rules for a change follow from the bytes. First, never change the number of a field, because the number is the field.",
              "mark": ["blank"]},
             {"say": "Second, never reuse the number of a deleted field. Third, change a type only inside one group, such as `int32` and `int64`.",
              "voice": "Second, never reuse the number of a deleted field. Third, change a type only inside one group, such as int thirty-two and int sixty-four.",
              "mark": ["blank"]},
             {"say": "Now make a guess: what goes wrong when someone breaks the second rule?",
              "mark": ["leo"]},
         ]},
        {"part": 1, "title": "A reused box 3 makes the fee the amount",
         "chips": ["v3 gives number 3 to `fee_minor`", "Leo reads 150 as the amount", "Fix: `reserved 3;`"],
         "show": BASE, "set": dict(START, blank=V3, order={"ticks": [1, 1, 1, 1, 1], "note": "fee"}),
         "links": {O_I: "hide"},
         "code": {"title": "UnknownFieldsDemo, and the fix", "lines": cut("box1 text",
             "v3 wrote amount 4000 and fee 150;",
             "  v1 reads amount_minor = 150",
             "reserved 3;",
             "reserved \"amount_minor\";")},
         "beats": [
             {"say": "Blank 3 deletes the amount from box 3. It gives box 3 to a new question: a fee.",
              "voice": "Blank three deletes the amount from box three. It gives box three to a new question: a fee.",
              "mark": ["blank"], "notes": [["top", "box 3: now the fee", "danger"]]},
             {"say": "Mia writes an amount of 4000 and a fee of 150. Leo still has the old blank.",
              "voice": "Mia writes an amount of four thousand and a fee of one hundred fifty. Leo still has the old blank.",
              "mark": ["mia"], "move": [[M_O, "write", 0]], "line": [0]},
             {"say": "Leo reads box 3 as the amount, so the amount is 150. The bits are the same, and the meaning is new.",
              "voice": "Leo reads box three as the amount, so the amount is one hundred fifty. The bits are the same, and the meaning is new.",
              "mark": ["leo"], "move": [[O_L, "msg", 0]], "line": [1], "set": {"order": {"ticks": [1, 1, 1, 1, 1], "note": "fee", "bad": True}},
              "notes": [["top", "Leo reads amount 150", "danger"]]},
             {"say": "No error comes. The fix: when you delete a field, write `reserved 3;` and its name, and give the fee a new number.",
              "voice": "No error comes. The fix: when you delete a field, write reserved three, and its name, and give the fee a new number.",
              "mark": ["blank"], "line": [2, 3], "set": {"order": {"ticks": [1, 1, 1, 1, 1], "note": "fee", "bad": True}},
              "notes": [["top", "reserved 3: protoc stops it", "mint"]]},
             {"say": "Then Mia has an idea to save more bytes: drop the box numbers too.",
              "mark": ["mia"]},
         ]},
        # ================= part 3: Avro, no numbers at all
        {"part": 2, "title": "Avro writes only the answers, in order",
         "chips": ["An Avro schema is JSON", "38 bytes: values only", "Nothing says where a field starts"],
         "show": BASE, "set": dict(START, order=AVRO, blank={"title": "avro v1", "rows": ["id", "merchant", "amount"]}),
         "links": {O_I: "hide"},
         "code": {"title": "The Avro schema", "lines": cut("text",
             "{\"type\": \"record\", \"name\": \"Authorization\",",
             "  {\"name\": \"paymentId\",   \"type\": \"long\"},",
             "  {\"name\": \"merchant\",    \"type\": \"string\"},",
             "  {\"name\": \"amountMinor\", \"type\": \"long\"},",
             "  {\"name\": \"currency\",    \"type\": \"string\"},",
             "  {\"name\": \"tags\", ...")},
         "beats": [
             {"say": "Mia writes no names and no numbers, only the answers in the order of the blank. That is Avro.",
              "mark": ["mia"], "move": [[M_O, "write", 0]], "notes": [["top", "Avro: answers in order", "sand"]]},
             {"say": "An Avro schema is a JSON document with a list of fields. Each field has a name and a type.",
              "voice": "An Avro schema is a Jason document with a list of fields. Each field has a name and a type.",
              "mark": ["blank"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "The payment now takes 38 bytes, not 42.",
              "voice": "The payment now takes thirty-eight bytes, not forty-two.",
              "mark": ["order"], "notes": [["top", "Avro: 38 bytes", "mint"]]},
             {"say": "Each length is a varint after ZigZag. So \"Fern Bakery\" starts with its length 11, which ZigZag makes 22.",
              "voice": "Each length is a varint after zig zag. So the name Fern Bakery starts with its length eleven, which zig zag makes twenty-two.",
              "mark": ["order"], "line": [2]},
             {"say": "Nothing in the bytes says where a field starts, or what type it has. So what happens with the wrong blank?",
              "mark": ["ivy"]},
         ]},
        {"part": 2, "title": "With the wrong blank, Ivy reads amount 11",
         "chips": ["A wrong writer schema", "`amountMinor: 11`", "No error at all"],
         "show": BASE, "set": dict(START, order=AVRO, blank={"title": "wrong", "rows": ["id", "amount"]}),
         "links": {O_L: "hide"},
         "code": {"title": "AvroDemo.kt and its output", "lines": cut("box2",
             "val wrongWriter = avro(\"\"\"{\"name\":",
             "  \"paymentId\", \"type\": \"long\"},",
             "  {\"name\": \"amountMinor\", \"type\": \"long\"}",
             "read with the wrong writer schema:",
             "{\"paymentId\": 1849204436731904017,",
             "\"amountMinor\": 11}")},
         "beats": [
             {"say": "Ivy takes a blank with only two boxes, an id and an amount. She reads the 38 bytes with it.",
              "voice": "Ivy takes a blank with only two boxes, an id and an amount. She reads the thirty-eight bytes with it.",
              "mark": ["ivy"], "move": [[O_I, "msg", 0]], "line": [0, 1, 2]},
             {"say": "Make a guess: does the read fail?",
              "mark": ["ivy"]},
             {"say": "It does not fail. Ivy reads an amount of 11, and no error comes.",
              "voice": "It does not fail. Ivy reads an amount of eleven, and no error comes.",
              "mark": ["order"], "line": [3, 4, 5], "set": {"order": dict(AVRO, bad=True)},
              "notes": [["top", "amount 11, and no error", "danger"]]},
             {"say": "The 11 is the length of the name \"Fern Bakery\". The bytes say nothing about their own layout.",
              "voice": "The eleven is the length of the name Fern Bakery. The bytes say nothing about their own layout.",
              "mark": ["order"], "line": [5], "set": {"order": dict(AVRO, bad=True)}},
             {"say": "So the first fix fails. A smaller order needs the exact blank of the writer at each read.",
              "mark": ["blank"], "set": {"order": dict(AVRO, bad=True)}, "notes": [["top", "needs the writer's blank", "danger"]]},
         ]},
        {"part": 2, "title": "Ivy holds two blanks and matches boxes by name",
         "chips": ["The writer's and the reader's schema", "A new field gets its default", "No default: the read fails"],
         "show": BASE, "set": dict(START, order=AVRO, blank={"title": "writer", "rows": ["id", "merchant", "amount"]}),
         "links": {O_L: "hide"},
         "code": {"title": "Output of AvroDemo", "lines": cut("box2",
             "reader with channel (default card):",
             "... \"amountMinor\": 4000, ...",
             "... \"channel\": \"card\"}",
             "reader with channel, no default:",
             "... missing required field channel")},
         "beats": [
             {"say": "So Ivy reads with two blanks. The writer's schema decodes the bytes, and her own reader's schema says what she wants.",
              "mark": ["ivy"], "move": [[O_I, "msg", 0]], "notes": [["top", "two schemas at each read", "sand"]]},
             {"say": "Avro matches the fields of the two schemas by name. A type can only widen, for example `int` to `long`.",
              "voice": "Avro matches the fields of the two schemas by name. A type can only widen, for example int to long.",
              "mark": ["blank"], "line": [1]},
             {"say": "A field only in the writer's schema is decoded and dropped. A field only in the reader's schema gets its default.",
              "mark": ["blank"]},
             {"say": "Ivy's blank has a new field, `channel`, with the default \"card\". The read fills in \"card\".",
              "voice": "Ivy's blank has a new field, channel, with the default card. The read fills in card.",
              "mark": ["ivy"], "line": [0, 2], "notes": [["top", "channel: card", "mint"]]},
             {"say": "The same field with no default fails the read. Avro reports that the field `channel` is required.",
              "voice": "The same field with no default fails the read. Avro reports that the field channel is required.",
              "mark": ["ivy"], "line": [3, 4], "notes": [["top", "no default: an error", "danger"]]},
         ]},
        {"part": 2, "title": "The writer's blank travels in a header or registry",
         "chips": ["A container file holds the schema", "1,000 records: 38,336 bytes", "A short schema id"],
         "show": BASE, "set": dict(START, order=AVRO),
         "code": {"title": "Output of AvroDemo", "lines": cut("box2",
             "container file with 1000 records:",
             "38336 bytes, starts 4f 62 6a 01",
             "(\"Obj\" 1), schema in header: true")},
         "beats": [
             {"say": "So where does the writer's blank come from? A container file holds it one time, in its header.",
              "mark": ["blank"], "line": [2]},
             {"say": "On the test Mac, 1000 payments took 38336 bytes. The file started with the letters O b j and the byte 1.",
              "voice": "On the test Mac, one thousand payments took thirty-eight thousand three hundred thirty-six bytes. The file started with the letters O B J and the byte one.",
              "mark": ["order"], "line": [0, 1, 2]},
             {"say": "An order that travels alone carries a short schema id. A schema registry turns the id into the schema.",
              "mark": ["desk"], "notes": [["top", "short id: the schema", "sand"]]},
             {"say": "In the story, the registry is the desk of a clerk. The clerk keeps each blank and checks each new one.",
              "mark": ["desk"], "set": {"desk": {"down": True}}},
         ]},
        # ================= part 4: the registry and its mode
        {"part": 3, "title": "On the day of a change, three versions meet",
         "chips": ["A subject for each topic", "A mode gives the direction", "A mode is a deploy order"],
         "show": BASE + ["tray"], "set": dict(START, blank=V2),
         "code": {"title": "RegistryGate.kt", "lines": cut("gate",
             "enum class Mode { NONE, BACKWARD, ...",
             "... BACKWARD_TRANSITIVE, FORWARD, ...",
             "FORWARD_TRANSITIVE, FULL, FULL_TRANSITIVE }",
             "Mode.BACKWARD, Mode.BACKWARD_TRANSITIVE ->",
             "  canRead(candidate, old)",
             "Mode.FORWARD, Mode.FORWARD_TRANSITIVE ->",
             "  canRead(old, candidate)")},
         "beats": [
             {"say": "On the day of a change, Mia writes with blank 2, and Leo still reads with blank 1.",
              "voice": "On the day of a change, Mia writes with blank two, and Leo still reads with blank one.",
              "mark": ["mia", "leo"], "move": [[M_O, "write", 0], [O_L, "msg", 1400]]},
             {"say": "And a year of old orders waits in the tray. So each reader must cope with each writer.",
              "mark": ["tray"], "notes": [["top", "a year of old orders", "plain"]]},
             {"say": "The registry keeps each version of a blank under a subject, for example one Kafka topic. The mode of the subject gives the direction.",
              "mark": ["desk"], "line": [0, 1, 2]},
             {"say": "Backward mode, the default, asks: can the new blank read the old data? Then the cooks update first.",
              "mark": ["desk"], "line": [3, 4], "notes": [["top", "backward: cooks first", "plain"]]},
             {"say": "Forward mode asks: can the old blank read new data? Then Mia updates first, and full mode asks both questions.",
              "mark": ["desk"], "line": [5, 6], "notes": [["top", "forward: Mia first", "plain"]]},
         ]},
        {"part": 3, "title": "The default checks only the last blank",
         "chips": ["v2 reads v1, v3 reads v2", "v3 reads v1: no", "A transitive mode refuses v3"],
         "flat": {"svg": SEQ_GATE},
         "code": {"title": "RegistryGate.kt", "lines": cut("gate",
             "fun isCompatible(candidate: Schema,",
             "  registered: List<Schema>, mode: Mode)",
             "val against = if (mode.name",
             "  .endsWith(\"_TRANSITIVE\")) registered",
             "  else listOf(registered.last())",
             "return against.all { old ->")},
         "beats": [
             {"say": "Now a chain of changes. Blank 2 removes the amount, and blank 3 adds it back, as text with a default.",
              "voice": "Now a chain of changes. Blank two removes the amount, and blank three adds it back, as text with a default.",
              "n": 1, "hi": ["m0"]},
             {"say": "In the default mode, the clerk asks only blank 2. Blank 3 reads blank 2 orders, so the answer is yes.",
              "voice": "In the default mode, the clerk asks only blank two. Blank three reads blank two orders, so the answer is yes.",
              "n": 4, "hi": ["m1", "m2", "m3"], "line": [2, 4]},
             {"say": "But the tray still holds blank 1 orders, with the amount as a whole number. Can blank 3 read them?",
              "voice": "But the tray still holds blank one orders, with the amount as a whole number. Can blank three read them?",
              "n": 4, "hi": ["p:Blank v1"]},
             {"say": "In a transitive mode, the clerk asks each old blank. Blank 1 says no: text is not compatible with a whole number.",
              "voice": "In a transitive mode, the clerk asks each old blank. Blank one says no: text is not compatible with a whole number.",
              "n": 7, "hi": ["m4", "m5", "m6"], "line": [2, 3]},
             {"say": "So the clerk refuses blank 3. The docs of the Confluent registry recommend backward transitive for Protobuf.",
              "voice": "So the clerk refuses blank three. The docs of the Confluent registry recommend backward transitive for Protobuf.",
              "n": 8, "hi": ["m7"], "line": [5]},
         ]},
        {"part": 3, "title": "The clerk checks shapes, not meaning",
         "chips": ["Euros to cents, still a `long`", "Each check passes", "Old readers off by 100 times"],
         "show": BASE + ["tray"], "set": dict(START, blank=V2, desk={"down": True}),
         "code": {"title": "Output of CompatibilityDemo", "lines": cut("box3",
             "v2 reads v1: yes",
             "v3 reads v2: yes",
             "v3 reads v1: no",
             "reader type: STRING not compatible",
             "  with writer type: INT")},
         "beats": [
             {"say": "On the test Mac, Avro said yes to each step, and no to blank 3 on blank 1 data.",
              "voice": "On the test Mac, Avro said yes to each step, and no to blank three on blank one data.",
              "mark": ["tray"], "line": [0, 1, 2, 3, 4], "notes": [["top", "v3 on v1: no", "danger"]]},
             {"say": "But the clerk checks only shapes. Mia changes the amount from euros to cents, and keeps the type `long`.",
              "voice": "But the clerk checks only shapes. Mia changes the amount from euros to cents, and keeps the type long.",
              "mark": ["desk"]},
             {"say": "Each check passes. Each old reader is then wrong by a factor of 100.",
              "voice": "Each check passes. Each old reader is then wrong by a factor of one hundred.",
              "mark": ["leo"], "move": [[O_L, "msg", 0]], "notes": [["top", "wrong by 100 times", "danger"]]},
             {"say": "So a change of meaning needs a new field, with a new name and a new number.",
              "mark": ["blank"], "notes": [["top", "new meaning: new field", "mint"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "21 tests fail, then pass", "Write the three files"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note box0 box2",
             "cd labs",
             "./gradlew -q :flow:demo ...",
             "  ... -Pmain=sfz.enc.l02.demo.ProtoBytesDemoKt",
             "Protobuf: 42 bytes",
             "./gradlew :flow:test --tests 'sfz.enc.l02.*'",
             "21 completed, 21 failed",
             "labs/flow/src/main/kotlin/sfz/enc/l02/Varint.kt",
             "labs/flow/src/main/kotlin/sfz/enc/l02/ProtoCodec.kt",
             "labs/flow/src/main/kotlin/sfz/enc/l02/RegistryGate.kt",
             "Varint 6, ProtoCodec 8, RegistryGate 7, 0 failures")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the demo of the bytes, and find the 42 bytes.",
              "voice": "Now do it on your own computer. From the labs folder, run the demo of the bytes, and find the forty-two bytes.",
              "line": [0, 1, 2, 3]},
             {"say": "Then run the lab tests with Gradle, with no Docker. On the test Mac, all 21 tests failed at first.",
              "voice": "Then run the lab tests with Gradle, with no Docker. On the test Mac, all twenty-one tests failed at first.",
              "line": [4, 5]},
             {"say": "Write the varint by hand. Then write a Protobuf codec that skips unknown fields by their wire type.",
              "line": [6, 7]},
             {"say": "Last, write the registry gate with the compatibility check of Avro, for each mode.",
              "line": [8]},
             {"say": "With the reference answer, all 21 tests passed: 6 for the varint, 8 for the codec, 7 for the gate.",
              "voice": "With the reference answer, all twenty-one tests passed: six for the varint, eight for the codec, seven for the gate.",
              "line": [9]},
         ]},
        {"part": 3, "title": "Back in the kitchen, each cook reads each order",
         "chips": ["`reserved` for a deleted number", "A transitive mode for old data", "A new meaning: a new field"],
         "show": BASE + ["tray"], "set": dict(START, blank=V2, order=SIX, desk={"down": True}),
         "code": {"title": "Before you change a blank", "lines": cut("text",
             "reserved 3;",
             "reserved \"amount_minor\";",
             "set a _TRANSITIVE mode",
             "under BACKWARD, the consumers go first")},
         "beats": [
             {"say": "The menu changes again next week. The clerk checks the new blank against each old blank, and Mia writes the orders.",
              "mark": ["desk"], "move": [[M_O, "write", 0]]},
             {"say": "Leo and Ivy each read each order, and the old orders in the tray still read correctly.",
              "mark": ["order"], "move": [[O_L, "msg", 0], [O_I, "msg", 300]], "notes": [["top", "each cook reads each order", "mint"]]},
             {"say": "In your code, look for the mode that guards each topic. If a topic keeps old records, set a transitive mode.",
              "mark": ["desk"], "line": [2], "notes": [["top", "which mode guards it?", "sand"]]},
             {"say": "Before you delete a field, add a `reserved` line with its number and its name.",
              "voice": "Before you delete a field, add a reserved line with its number and its name.",
              "mark": ["blank"], "line": [0, 1]},
             {"say": "Before you deploy a producer, read the mode: in backward mode, the consumers go first. And a new meaning gets a new field.",
              "mark": ["mia"], "line": [3]},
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
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"nothing", "thing", "string", "catering", "meaning"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/enc-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
