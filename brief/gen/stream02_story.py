#!/usr/bin/env python3
"""The story video of stream-02, "Schemas, Connect and change data capture": writes content/story/stream-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/stream02_stage.py): the same coffee shop, the
same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop, with the notebook of payments (a PostgreSQL table). Nina, the copy clerk with a bookmark, now comes from an agency (Kafka Connect) and puts each line on a catering form with numbered boxes in the topic tray.
- The people: Nina (the Debezium connector), Mia (the payment team, who writes the payments and changes the table) and Leo (the ledger team, one of six teams that read the forms).
- The stake: six teams now read your columns. Mia renames the amount box, and Leo books 0.00 with no error. A rollback does not help: the forms stay in the topic.
- Steps 1 to 4 (part 1): one JSON request hires Nina; the parts of Connect (worker, connector, task, converter); pay-981 gives op c then op u, txId 769 and 770, an empty before box; the three compacted topics of Connect, connect-offsets with 25 partitions, and a bookmark saved each 60 seconds.
- Steps 5 to 7 (part 2): the rename that books 0.00; a schema and a registry; five bytes in front of each form (byte 0 and a 4-byte id); one payment read with three blanks: v1 and v2 read it (currency EUR), v3 fails (AvroTypeException).
- Steps 8 to 11 (part 3): the modes by who upgrades first (CompatibilityChecker.check); a CDC topic needs FORWARD or FULL (drop of note accepted, rename refused); the real registry: BACKWARD, ids 1 and 2, then 409 and 40901 for v3; mode NONE fails; a rename in two steps; auto.register.schemas=false.
- Steps 12 to 17 (part 4): Mia's own event: a send after the insert loses it in a crash; the carbon pad (the outbox) in one transaction; the slot shows transaction 771 with both rows, the rollback leaves nothing; the outbox event router (topic, key acct-17, payload, header id); a poller can skip a row (a sequence diagram); at-least-once, so Leo drops repeat ids (OutboxRelay.relay).
- Step 18: how to do it on your computer (15 tests fail, then pass, no Docker).
- The first fix that fails: switch the check off with mode NONE. The blank goes in, and the failure moves to Leo, later.
- The turn: choose the mode by who upgrades first and make each change compatible; for the events that Mia writes, one transaction writes the payment and its outbox row, and Nina sends only the outbox.
- The real thing: the curl POST and the events of Connect, the output of AvroEvolutionDemo and RegistryDemo, CompatibilityChecker.check, the psql box of the outbox, OutboxDemo and OutboxRelay.relay, in code panels.
- The cost or the limit: the registry checks shapes, not meaning; Connect saves its bookmark each 60 seconds, so events come again after a crash; a CDC topic in BACKWARD is a risk.
- The return: the next week Mia changes the form again, the desk checks it, and Leo books each payment. In your code, look for a send that follows a save, and on your registry for the mode of each CDC subject.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from stream02_stage import STAGE, ALL, BLANK1, BLANK2, MB, NN, ND, DT, TL, MP, PB   # noqa: E402
from flat import seq                                                             # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/stream-02"
LESSON = json.loads((ROOT / "content/lessons/stream-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "cc": (LAB / "solution/kotlin/sfz/stream/l02/CompatibilityChecker.kt").read_text(),
    "or": (LAB / "solution/java/sfz/stream/l02/OutboxRelay.java").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "worked": json.dumps(LESSON["worked"], ensure_ascii=False).replace("\\n", "\n").replace('\\"', '"'),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && ./gradlew :kafka:test --tests 'sfz.stream.l02.*'",
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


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


PAY = "pay nine eight one"
B1 = {"title": "blank v1", "rows": BLANK1, "mark": None}
B2 = {"title": "blank v2", "rows": BLANK2, "mark": None}
B2OK = dict(B2, mark="ok")
B3 = {"title": "blank v3", "rows": ["2 account", "3 amount", "merchantId"], "mark": "bad"}
REN = {"title": "blank v1", "rows": ["1 id", "2 account", "3 amount"], "mark": "bad"}
TWO = {"book": {"lines": ["pay-981", "pay-981"], "mark": 2}, "tray": {"letters": 2}}
OUT = {"book": {"lines": ["pay-981", "pay-981", "pay-1", "outbox"], "mark": 4}}
NOPAD = {MP: "hide", PB: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_POLL = seq(["Tx A", "Tx B", "Outbox", "Poller"], [
    {"from": "Tx A", "to": "Outbox", "label": "insert, id 1st"},
    {"from": "Tx B", "to": "Outbox", "label": "insert, id 2nd"},
    {"from": "Tx B", "to": "Outbox", "label": "COMMIT"},
    {"from": "Poller", "to": "Outbox", "label": "sent = false?"},
    {"from": "Outbox", "to": "Poller", "label": "only B", "kind": "reply"},
    {"from": "Tx A", "to": "Outbox", "label": "COMMIT"},
], label="A poller that reads by id skips the row of a transaction that commits late")

STORY = {
    "slug": "stream-02", "lesson": "stream-02", "section": 0,
    "title": "One clerk, one form, one front desk: Connect, schemas and the outbox",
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
        # ================= part 1: Connect runs the follower for you
        {"part": 0, "title": "Six teams read the forms of your notebook",
         "chips": ["A table, a topic, six readers", "Nina copies each line", "Your columns are now an API"],
         "show": ALL, "set": {"book": {"lines": ["pay-981"], "mark": 1}, "tray": {"letters": 0}, "blank": B1},
         "links": NOPAD,
         "beats": [
             {"say": "Back in your coffee shop, each payment goes on a line of the notebook. In the code, the notebook is a table in PostgreSQL.",
              "voice": "Back in your coffee shop, each payment goes on a line of the notebook. In the code, the notebook is a table in Postgres.",
              "mark": ["book"], "notes": [["top", "the notebook: a table", "sand"]]},
             {"say": "Nina copies each new line, with a bookmark, so that no line is lost and none is written twice.",
              "mark": ["nina"], "move": [[NN, "req", 0]]},
             {"say": "She puts each line on a catering form with numbered boxes, and drops the form in the topic tray.",
              "mark": ["tray"], "set": {"tray": {"letters": 1}}, "move": [[ND, "msg", 0], [DT, "msg", 600]]},
             {"say": "Mia writes the payments, and she owns the table. Leo keeps the ledger, and he reads the forms.",
              "mark": ["mia", "leo"], "set": {"tray": {"letters": 1}}, "move": [[TL, "msg", 0]]},
             {"say": "Leo is one of six teams that read these forms. What happens when Mia changes her table?",
              "mark": ["leo"], "set": {"tray": {"letters": 1}}, "notes": [["top", "six teams read your columns", "danger"]]},
         ]},
        {"part": 0, "title": "One JSON request hires a clerk for a table",
         "chips": ["A POST on port 8083", "`HTTP 201`, no code", "The config names each table"],
         "show": ALL, "set": {"book": {"lines": ["pay-981"], "mark": 1}, "tray": {"letters": 0}, "blank": B1},
         "links": NOPAD,
         "code": {"title": "from the labs folder", "lines": cut("box1",
             "curl -s -X POST -H 'Content-Type: ...",
             "  localhost:8083/connectors -d '{",
             "  \"name\": \"payments-cdc\", ...",
             "  \"plugin.name\": \"pgoutput\",",
             "  \"slot.name\": \"payments_cdc\",",
             "  \"topic.prefix\": \"cdc\",",
             "  \"table.include.list\": \"public.payment\",",
             "HTTP 201")},
         "beats": [
             {"say": "Nina now comes from an agency. In the code, the agency is Kafka Connect, a program that comes with Kafka.",
              "mark": ["nina"], "notes": [["top", "the agency: Kafka Connect", "sand"]]},
             {"say": "Connect moves data between Kafka and other systems. A worker is one Connect process, and the workers share the work.",
              "mark": ["nina"]},
             {"say": "A connector is one configured job. Nina is a source connector: the Debezium connector for PostgreSQL.",
              "voice": "A connector is one configured job. Nina is a source connector: the Debezium connector for Postgres.",
              "mark": ["nina"], "notes": [["top", "Nina: the Debezium connector", "sand"]]},
             {"say": "You hire her with one JSON request on port 8083, and you write no code. On the test Mac, the answer was `HTTP 201`.",
              "voice": "You hire her with one J S O N request on port eighty eighty-three, and you write no code. On the test Mac, the answer was H T T P two oh one.",
              "mark": ["nina"], "line": [0, 1, 2, 7]},
             {"say": "The request names the slot, the topic prefix and the table. A task does the copy, and a converter turns each record into bytes.",
              "mark": ["book"], "line": [3, 4, 5, 6], "move": [[NN, "req", 0]]},
         ]},
        {"part": 0, "title": "One insert and one capture make two forms",
         "chips": ["Topic `cdc.public.payment`", "`op` `c`, then `op` `u`", "The before box is empty"],
         "show": ALL, "set": {"book": {"lines": ["pay-981"], "mark": 0}, "tray": {"letters": 0}, "blank": B1},
         "links": NOPAD,
         "code": {"title": "Output on the test Mac", "lines": cut("box1",
             "{\"before\":null,",
             "  \"after\":{... \"status\":\"AUTHORIZED\" ...},",
             "  ... \"txId\":769 ...",
             "  ...},\"op\":\"c\", ...}",
             "{\"before\":null,",
             "  \"after\":{... \"status\":\"CAPTURED\" ...},",
             "  ... \"txId\":770 ...",
             "  ...},\"op\":\"u\", ...}")},
         "beats": [
             {"say": "Mia inserts `pay-981`, and then she captures it. Nina copies both lines to the topic `cdc.public.payment`.",
              "voice": f"Mia inserts {PAY}, and then she captures it. Nina copies both lines to the topic C D C dot public dot payment.",
              "mark": ["mia"], "set": TWO, "move": [[MB, "write", 0], [NN, "req", 600], [ND, "msg", 1200], [DT, "msg", 1700]]},
             {"say": "Make a guess: what is in the two forms?",
              "mark": ["tray"], "set": TWO},
             {"say": "The first form has `op` `c`, a create, from transaction 769. The second has `op` `u`, an update, from 770.",
              "voice": "The first form has op C, a create, from transaction seven hundred sixty-nine. The second has op U, an update, from seven hundred seventy.",
              "mark": ["tray"], "set": TWO, "line": [2, 3, 6, 7]},
             {"say": "The key of each form is the primary key. One key goes to one partition, so the changes of one row stay in order.",
              "mark": ["tray"], "set": TWO},
             {"say": "The update has an empty before box, because the default replica identity records only the old primary key. `REPLICA IDENTITY FULL` gives the full old row.",
              "voice": "The update has an empty before box, because the default replica identity records only the old primary key. Replica identity full gives the full old row.",
              "mark": ["tray"], "set": TWO, "line": [4]},
         ]},
        {"part": 0, "title": "Connect keeps its bookmark in a compacted topic",
         "chips": ["`connect-offsets`, 25 partitions", "The bookmark is a WAL position", "Saved each 60 seconds"],
         "show": ALL, "set": dict(TWO, blank=B1), "links": NOPAD,
         "code": {"title": "Output on the test Mac", "lines": cut("box1 text",
             "Topic: connect-offsets",
             "PartitionCount: 25",
             "cleanup.policy=compact",
             "offset.flush.interval.ms=60000")},
         "beats": [
             {"say": "Connect keeps its own state in three topics: `connect-configs`, `connect-offsets` and `connect-status`.",
              "voice": "Connect keeps its own state in three topics: connect configs, connect offsets and connect status.",
              "mark": ["nina"], "line": [0]},
             {"say": "On the test Mac, `connect-offsets` had 25 partitions, and each topic was compacted. Compaction keeps the newest record of each key.",
              "voice": "On the test Mac, connect offsets had twenty-five partitions, and each topic was compacted. Compaction keeps the newest record of each key.",
              "mark": ["nina"], "line": [1, 2]},
             {"say": "`connect-offsets` holds the bookmark of each source connector. For Debezium, that bookmark is a position in the write-ahead log.",
              "voice": "Connect offsets holds the bookmark of each source connector. For Debezium, that bookmark is a position in the write-ahead log.",
              "mark": ["book"], "notes": [["top", "the bookmark: a WAL position", "sand"]]},
             {"say": "The image saves the bookmark each 60 seconds. After a crash, the forms since the last save come again.",
              "voice": "The image saves the bookmark each sixty seconds. After a crash, the forms since the last save come again.",
              "mark": ["tray"], "line": [3], "notes": [["right", "repeats after a crash", "danger"]]},
             {"say": "Repeats are a known cost. A silent change of shape is worse, and Mia now has one.",
              "mark": ["mia"]},
         ]},
        # ================= part 2: a schema and a registry guard readers
        {"part": 1, "title": "Mia renames a box, and Leo books 0.00",
         "chips": ["`amount` becomes `amount_minor`", "Leo finds no amount box", "0.00 with no error"],
         "show": ALL, "set": dict(TWO, blank=B1), "links": NOPAD,
         "beats": [
             {"say": "Mia renames the column `amount` to `amount_minor`. Debezium follows, and the next form has a box with the new name.",
              "voice": "Mia renames the column amount to amount minor. Debezium follows, and the next form has a box with the new name.",
              "mark": ["mia"], "move": [[MB, "write", 0], [NN, "req", 700], [ND, "msg", 1300], [DT, "msg", 1800]]},
             {"say": "Leo looks for the amount box, finds nothing, and books 0.00. Nobody sees an error.",
              "voice": "Leo looks for the amount box, finds nothing, and books zero. Nobody sees an error.",
              "mark": ["leo"], "set": {"blank": REN}, "move": [[TL, "msg", 0]],
              "notes": [["right", "Leo books 0.00", "danger"]]},
             {"say": "Mia rolls back the rename. It does not help, because the new forms stay in the topic until retention removes them.",
              "mark": ["tray"], "set": {"blank": REN}, "notes": [["right", "the forms stay", "danger"]]},
             {"say": "A Kafka broker stores bytes and never looks inside. So who checks the shape of a form before Leo reads it?",
              "mark": ["desk"], "set": {"blank": REN}},
         ]},
        {"part": 1, "title": "Five bytes in front name the blank",
         "chips": ["A schema and a registry", "Byte 0, then a 4-byte id", "16 bytes of Avro, 21 framed"],
         "show": ALL, "set": dict(TWO, blank=B1), "links": NOPAD,
         "code": {"title": "AvroEvolutionDemo, test Mac", "lines": cut("box2 run_r02_avro_java",
             "v1 payment as Avro binary, 16 bytes:",
             "  0a 70 61 79 2d 31 0e 61 63 63 74 2d 31 37",
             "  c0 3e",
             "with the 5-byte registry prefix, 21 bytes:",
             "  00 00 00 00 01 | ...")},
         "beats": [
             {"say": "Leo works from a blank: the empty form with a name and a type for each box. In the code, the blank is a schema.",
              "mark": ["blank"], "notes": [["top", "the blank is a schema", "sand"]]},
             {"say": "The front desk keeps each version of each blank and gives it a number. In the code, the desk is the schema registry.",
              "mark": ["desk"], "notes": [["top", "the desk: a schema registry", "sand"]]},
             {"say": "The desk checks a new blank before anybody writes with it. It files the blank under a subject, by default the topic name and value.",
              "mark": ["desk"], "move": [[ND, "msg", 0]]},
             {"say": "One payment is 16 bytes of Avro, with no box names. In front go byte 0 and the blank number in 4 bytes: 21 bytes.",
              "voice": "One payment is sixteen bytes of Avro, with no box names. In front go byte zero and the blank number in four bytes: twenty-one bytes.",
              "mark": ["tray"], "line": [0, 1, 2, 3, 4], "move": [[DT, "msg", 0]]},
             {"say": "Leo reads the number and gets the blank of the writer from the desk. He matches it to his own blank by box name.",
              "mark": ["leo"], "move": [[TL, "msg", 0]]},
         ]},
        {"part": 1, "title": "A default lets old forms pass new blanks",
         "chips": ["Three reader blanks, one payment", "v2 fills `currency` with `EUR`", "v3 fails: no default"],
         "show": ALL, "set": dict(TWO, blank=B1), "links": NOPAD,
         "code": {"title": "AvroEvolutionDemo, test Mac", "lines": cut("box2",
             "reader v1 reads it: {\"id\": \"pay-1\", ...",
             "reader v2 reads it: ...",
             "  ... \"amount\": 4000, \"currency\": \"EUR\"}",
             "reader v3 fails:    AvroTypeException:",
             "  ... missing required field merchantId",
             "can v3 read v1 data? INCOMPATIBLE")},
         "beats": [
             {"say": "One payment from blank v1 goes to three readers, and reader v1 reads it. Make a guess: which other reader fails?",
              "voice": "One payment from blank v one goes to three readers, and reader v one reads it. Make a guess: which other reader fails?",
              "mark": ["blank"], "line": [0]},
             {"say": "Reader v2 adds `currency` with the default `EUR`. It reads `EUR` from the old form.",
              "voice": "Reader v two adds currency with the default E U R. It reads E U R from the old form.",
              "mark": ["blank"], "set": {"blank": B2OK}, "line": [1, 2]},
             {"say": "Reader v3 adds `merchantId` with no default. It fails with an Avro type error: a required field is not there.",
              "voice": "Reader v three adds merchant I D with no default. It fails with an Avro type error: a required field is not there.",
              "mark": ["blank"], "set": {"blank": B3}, "line": [3, 4], "notes": [["left", "no default: it fails", "danger"]]},
             {"say": "So a default lets an old form pass a new reader. A box that the reader does not know, it skips.",
              "mark": ["leo"], "set": {"blank": B2OK}, "line": [5], "notes": [["left", "a default fills the gap", "mint"]]},
             {"say": "The desk runs this same check before it accepts a blank. But in which direction?",
              "mark": ["desk"], "set": {"blank": B2OK}},
         ]},
        # ================= part 3: who upgrades first picks the mode
        {"part": 2, "title": "Who gets the new blank first picks the mode",
         "chips": ["BACKWARD is the default", "FORWARD: producers first", "NONE: nobody is safe"],
         "show": ALL, "set": dict(TWO, blank=B2), "links": NOPAD,
         "code": {"title": "CompatibilityChecker.kt", "lines": cut("cc",
             "fun check(mode: Mode,",
             "  ... mode == Mode.NONE) return emptyList()",
             "for (old in against) {",
             "  if (backward) problems += readProblems(",
             "    reader = candidate, writer = old)",
             "  if (forward) problems += readProblems(",
             "    reader = old, writer = candidate)",
             "}")},
         "beats": [
             {"say": "The desk checks each new blank against the latest one. The mode of the subject says in which direction.",
              "mark": ["desk"]},
             {"say": "BACKWARD is the default: new readers must read the latest data. So the readers get the new blank first.",
              "voice": "Backward is the default: new readers must read the latest data. So the readers get the new blank first.",
              "mark": ["leo"], "line": [3, 4]},
             {"say": "FORWARD is the other way: readers of the latest blank must read new data. So the writers change first.",
              "voice": "Forward is the other way: readers of the latest blank must read new data. So the writers change first.",
              "mark": ["mia"], "line": [5, 6]},
             {"say": "FULL checks both. NONE checks nothing, and then nobody is safe.",
              "voice": "Full checks both. None checks nothing, and then nobody is safe.",
              "mark": ["desk"], "line": [1, 3, 5]},
             {"say": "Each mode except NONE has a transitive twin that checks each old version. A compacted topic needs it, because its first records can stay forever.",
              "voice": "Each mode except none has a transitive twin that checks each old version. A compacted topic needs it, because its first records can stay forever.",
              "mark": ["tray"], "line": [2]},
         ]},
        {"part": 2, "title": "A CDC topic changes first, so use FORWARD",
         "chips": ["The table changes first", "FORWARD or FULL", "Shapes, not meaning"],
         "show": ALL, "set": dict(TWO, blank=B2), "links": NOPAD,
         "code": {"title": "Registry in FORWARD, test Mac", "lines": cut("run_r02_forward",
             "{\"compatibility\":\"FORWARD\"}",
             "drop nullable note:",
             "{\"is_compatible\":true}",
             "rename amount:",
             "{\"is_compatible\":false,...",
             "  ...READER_FIELD_MISSING_DEFAULT_VALUE...",
             "  ...The field 'amount' at path...")},
         "beats": [
             {"say": "For events that your team designs, BACKWARD fits: you update the readers, then the writers.",
              "voice": "For events that your team designs, backward fits: you update the readers, then the writers.",
              "mark": ["leo"]},
             {"say": "A CDC topic is different. Mia changes the table first, so old readers like Leo must read new forms.",
              "voice": "A C D C topic is different. Mia changes the table first, so old readers like Leo must read new forms.",
              "mark": ["mia"], "move": [[MB, "write", 0]]},
             {"say": "That is FORWARD or FULL. On the test Mac, a subject in FORWARD accepted a blank without the nullable box `note`.",
              "voice": "That is forward or full. On the test Mac, a subject in forward accepted a blank without the nullable box note.",
              "mark": ["desk"], "set": {"desk": {"down": True}}, "line": [0, 1, 2]},
             {"say": "Old readers fill `note` with its default, null. The rename of `amount` failed: the old blank has no default for it.",
              "voice": "Old readers fill note with its default, null. The rename of amount failed: the old blank has no default for it.",
              "mark": ["desk"], "line": [3, 4, 5, 6], "notes": [["left", "rename refused", "danger"]]},
             {"say": "The desk checks shapes, not what a box means. A box that keeps its name and changes its unit passes each check.",
              "mark": ["desk"], "notes": [["left", "shapes, not meaning", "plain"]]},
         ]},
        {"part": 2, "title": "The desk refuses blank v3 with 409",
         "chips": ["`RegistryDemo` on a real registry", "v1 id 1, v2 id 2", "v3: `HTTP 409`, error 40901"],
         "show": ALL, "set": dict(TWO, blank=B2), "links": NOPAD,
         "code": {"title": "RegistryDemo, test Mac", "lines": cut("run_r02_registry",
             "  -> 200 {\"compatibilityLevel\":\"BACKWARD\"}",
             "  -> 200 {\"id\":1,\"version\":1,...",
             "  -> 200 {\"id\":2,\"version\":2,...",
             "  -> 200 {\"is_compatible\":false ...",
             "  -> 409 {\"error_code\":40901, ...",
             "GET /subjects/payments-value/versions",
             "  -> 200 [1,2]")},
         "beats": [
             {"say": "Now a real registry. On the test Mac, its global mode was BACKWARD, the default.",
              "voice": "Now a real registry. On the test Mac, its global mode was backward, the default.",
              "mark": ["desk"], "line": [0]},
             {"say": "Blank v1 got id 1. Blank v2, with the default `EUR`, got id 2.",
              "voice": "Blank v one got I D one. Blank v two, with the default E U R, got I D two.",
              "mark": ["desk"], "set": {"desk": {"down": True}}, "line": [1, 2], "move": [[ND, "msg", 0]]},
             {"say": "Then Nina brings blank v3, with no default. Make a guess: what does the desk answer?",
              "voice": "Then Nina brings blank v three, with no default. Make a guess: what does the desk answer?",
              "mark": ["nina"], "set": {"blank": B3}},
             {"say": "The check failed, and the POST got `HTTP 409`, a conflict, with error code 40901.",
              "voice": "The check failed, and the post got a conflict error: the new schema does not fit an earlier one.",
              "mark": ["desk"], "set": {"blank": B3}, "line": [3, 4], "move": [[ND, "kill", 0]],
              "notes": [["right", "409: incompatible", "danger"]]},
             {"say": "The last line lists versions 1 and 2 only. Blank v3 never became a version.",
              "voice": "The last line lists versions one and two only. Blank v three never became a version.",
              "mark": ["desk"], "set": {"blank": B3}, "line": [5, 6]},
         ]},
        {"part": 2, "title": "Mode NONE only moves the failure to Leo",
         "chips": ["First fix: mode NONE", "Add a default, or two steps", "`auto.register.schemas=false`"],
         "show": ALL, "set": dict(TWO, blank=B2), "links": NOPAD,
         "code": {"title": "A rename in two steps, FORWARD", "lines": cut("worked",
             "ALTER TABLE payment",
             "  ADD COLUMN amount_minor bigint;",
             "v2 = v1 + amount_minor: [\"null\", \"long\"],",
             "  default null    -> is_compatible: true",
             "keep:  amount and amount_minor, both written",
             "or:    new topic payments.v2 with its own",
             "  subject")},
         "beats": [
             {"say": "Mia tries a first fix: she sets the mode to NONE. Blank v3 goes in.",
              "voice": "Mia tries a first fix: she sets the mode to none. Blank v three goes in.",
              "mark": ["mia"], "set": {"blank": B3}, "notes": [["top", "first fix fails: mode NONE", "danger"]]},
             {"say": "Now the failure moves to Leo, or to a replay months later. The check is gone, and the risk is not.",
              "mark": ["leo"], "set": {"blank": B3}, "move": [[DT, "msg", 0], [TL, "msg", 600]]},
             {"say": "The turn is to make the change compatible. Add a default, or rename a field in two steps.",
              "mark": ["desk"], "set": {"blank": B2OK}, "notes": [["top", "make the change compatible", "mint"]]},
             {"say": "First add the new column next to the old one, and write both. The desk accepts it, because old readers skip a new box.",
              "mark": ["mia"], "set": {"blank": B2OK}, "line": [0, 1, 2, 3]},
             {"say": "Then keep `amount` filled while the topic lives, or move the readers to a new topic. In production, set `auto.register.schemas=false`, and register from CI.",
              "voice": "Then keep amount filled while the topic lives, or move the readers to a new topic. In production, set auto register schemas to false, and register from C I.",
              "mark": ["desk"], "set": {"blank": B2OK}, "line": [4, 5, 6]},
         ]},
        # ================= part 4: the outbox
        {"part": 3, "title": "A send after the insert loses the event",
         "chips": ["`PaymentAuthorized` for the ledger", "`producer.send` after the insert", "A crash loses the event"],
         "show": ALL + ["pad"], "set": {"book": {"lines": ["pay-981", "pay-981"], "mark": 2}, "tray": {"letters": 2},
                                        "blank": B2, "pad": {"torn": True}},
         "beats": [
             {"say": "Mia also writes events of her own. She authorizes `pay-1`, and the ledger must hear `PaymentAuthorized`.",
              "voice": "Mia also writes events of her own. She authorizes pay one, and the ledger must hear payment authorized.",
              "mark": ["mia"], "set": {"book": {"lines": ["pay-981", "pay-981", "pay-1"], "mark": 2}},
              "move": [[MB, "write", 0]]},
             {"say": "A `producer.send` after the insert is a dual write. A crash between the two lines loses the event.",
              "voice": "A producer send after the insert is a dual write. A crash between the two lines loses the event.",
              "mark": ["pad"], "set": {"book": {"lines": ["pay-981", "pay-981", "pay-1"], "mark": 2}},
              "notes": [["right", "the event is lost", "danger"]]},
             {"say": "Kafka transactions cover Kafka writes only, so they do not help here.",
              "mark": ["tray"], "set": {"book": {"lines": ["pay-981", "pay-981", "pay-1"], "mark": 2}}},
             {"say": "Plain CDC on the payment table sends the shape of the table. And an update does not say why the row changed.",
              "voice": "Plain C D C on the payment table sends the shape of the table. And an update does not say why the row changed.",
              "mark": ["leo"], "set": {"book": {"lines": ["pay-981", "pay-981", "pay-1"], "mark": 2}}},
         ]},
        {"part": 3, "title": "One stroke writes the sale and the note",
         "chips": ["The payment and its outbox row", "One transaction, one commit", "Both rows or none"],
         "show": ALL + ["pad"], "set": {"book": {"lines": ["pay-981", "pay-981"], "mark": 2}, "tray": {"letters": 2},
                                        "blank": B2, "pad": {"blank": True}},
         "code": {"title": "psql", "lines": cut("box4",
             "BEGIN;",
             "INSERT INTO payment (id, account, amount,",
             "  status) VALUES ('pay-1', 'acct-17', 4000,",
             "INSERT INTO outbox (id, aggregatetype,",
             "  aggregateid, type, payload)",
             "  ... 'payment', 'acct-17',",
             "COMMIT;")},
         "beats": [
             {"say": "So Mia writes on a carbon pad. One stroke writes the sale on the white sheet and the note for the ledger on the copy.",
              "mark": ["pad"], "set": {"pad": {"sale": "pay-1", "note": "event"}}},
             {"say": "In the code, the pad is the transactional outbox. One transaction inserts the payment and a row in the table `outbox`.",
              "mark": ["pad"], "set": {"pad": {"sale": "pay-1", "note": "event"}}, "line": [0, 1, 2, 3, 4],
              "notes": [["right", "the pad: the outbox", "sand"]]},
             {"say": "The outbox row has a shape that you design for the readers: the type, the account and a payload.",
              "mark": ["pad"], "set": {"pad": {"sale": "pay-1", "note": "event"}}, "line": [5]},
             {"say": "Both rows commit together, or neither commits. So the event never exists without the payment.",
              "mark": ["book"], "set": {"pad": {"sale": "pay-1", "note": "event"}, **OUT}, "line": [6],
              "move": [[MP, "write", 0], [PB, "write", 900]]},
         ]},
        {"part": 3, "title": "The slot shows both rows in one commit",
         "chips": ["Transaction 771: two rows", "The rollback leaves nothing", "The order is commit order"],
         "show": ALL + ["pad"], "set": dict(OUT, tray={"letters": 2}, blank=B2, pad={"sale": "pay-1", "note": "event"}),
         "code": {"title": "Output on the test Mac", "lines": cut("box4",
             " 0/1C33360 | 771 | BEGIN 771",
             " 0/1C33360 | 771 | table public.payment: ...",
             " 0/1C33408 | 771 | table public.outbox: ...",
             " 0/1C33580 | 771 | COMMIT 771",
             "(4 rows)")},
         "beats": [
             {"say": "The box reads the slot by hand. It commits one payment and rolls back a second one.",
              "mark": ["book"], "move": [[NN, "req", 0]]},
             {"say": "Make a guess: how many transactions come out of the slot?",
              "mark": ["nina"]},
             {"say": "Only one. Transaction 771 came out as a begin, the payment row, the outbox row and a commit.",
              "voice": "Only one. Transaction seven hundred seventy-one came out as a begin, the payment row, the outbox row and a commit.",
              "mark": ["book"], "line": [0, 1, 2, 3]},
             {"say": "The rollback left nothing in the slot. Nina never sees a note without its sale.",
              "mark": ["nina"], "line": [4], "notes": [["right", "a rollback: nothing", "mint"]]},
         ]},
        {"part": 3, "title": "Nina sends only the outbox, keyed by account",
         "chips": ["The outbox event router", "Topic `outbox.event.payment`", "Header `id` for repeats"],
         "show": ALL + ["pad"], "set": dict(OUT, tray={"letters": 2}, blank=B2, pad={"sale": "pay-1", "note": "event"}),
         "code": {"title": "OutboxDemo, test Mac", "lines": cut("box4",
             "created connector payments-outbox: HTTP 201",
             "committed pay-90971-1 and its outbox row",
             "rolled back pay-90971-2 and its outbox row",
             "outbox.event.payment offset 1: key=acct-17",
             "  headers id=9b739c84-a931-4cc9-83a6-...",
             "  ... eventType=PaymentAuthorized",
             "1 event(s) for this run")},
         "beats": [
             {"say": "The Debezium outbox event router turns each outbox insert into one Kafka record. It is a transform inside the connector.",
              "mark": ["nina"], "move": [[NN, "req", 0]]},
             {"say": "The topic is `outbox.event.payment`. The key is the account, `acct-17`, so the events of one account stay in order.",
              "voice": "The topic is outbox dot event dot payment. The key is the account, account one seven, so the events of one account stay in order.",
              "mark": ["tray"], "set": {"tray": {"letters": 3}}, "line": [3], "move": [[ND, "msg", 0], [DT, "msg", 600]]},
             {"say": "The value is the payload, and the event id goes into the header `id`. The router also drops deletes, so Mia can delete old rows.",
              "voice": "The value is the payload, and the event id goes into the header I D. The router also drops deletes, so Mia can delete old rows.",
              "mark": ["tray"], "set": {"tray": {"letters": 3}}, "line": [4, 5]},
             {"say": "On the test Mac, `OutboxDemo` committed one payment and rolled back one. The topic got one record for the run.",
              "voice": "On the test Mac, outbox demo committed one payment and rolled back one. The topic got one record for the run.",
              "mark": ["leo"], "set": {"tray": {"letters": 3}}, "line": [0, 1, 2, 6], "move": [[TL, "msg", 0]]},
         ]},
        {"part": 3, "title": "A poller by id can skip a row",
         "chips": ["`WHERE sent = false` each second", "Ids come at insert", "Rows show at commit"],
         "flat": {"svg": SEQ_POLL},
         "beats": [
             {"say": "Why not a poller that selects the unsent rows each second? It costs one query each second.",
              "n": 0},
             {"say": "It can also skip a row. Transaction A inserts first and gets the first id, and transaction B inserts next.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Transaction B commits first. The poller reads the unsent rows and sees only B.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "Then A commits, with an id lower than the last one that the poller saw. A poller that reads past the last id never sends it.",
              "n": 6, "hi": ["m5"]},
             {"say": "An id comes at insert, but the row becomes visible at commit. The slot gives the transactions in commit order.",
              "n": 6, "hi": ["m2", "m5"]},
         ]},
        {"part": 3, "title": "Repeats come with the same id",
         "chips": ["At-least-once delivery", "Skip each commit at or below", "Leo drops repeat ids"],
         "show": ALL + ["pad"], "set": dict(OUT, tray={"letters": 3}, blank=B2, pad={"sale": "pay-1", "note": "event"}),
         "code": {"title": "OutboxRelay.java", "lines": cut("or",
             "case \"abort\" -> open.remove(e.txId());",
             "case \"commit\" -> {",
             "  List<ChangeEvent> changes =",
             "    open.remove(e.txId());",
             "  if (changes == null || e.lsn() <= fromLsn)",
             "    continue;",
             "record.headers().add(\"id\",",
             "  row.get(\"id\").getBytes(...")},
         "beats": [
             {"say": "Delivery is still at-least-once. Connect saves the position each 60 seconds, so after a crash Nina sends recent events again.",
              "voice": "Delivery is still at least once. Connect saves the position each sixty seconds, so after a crash Nina sends recent events again.",
              "mark": ["nina"], "move": [[DT, "msg", 0], [DT, "msg", 500]], "notes": [["right", "up to 60 s again", "danger"]]},
             {"say": "Each repeat carries the same `id` header. Leo keeps the ids that he applied, and he drops each repeat.",
              "voice": "Each repeat carries the same I D header. Leo keeps the ids that he applied, and he drops each repeat.",
              "mark": ["leo"], "line": [6, 7], "move": [[TL, "msg", 0], [TL, "msg", 600]],
              "notes": [["left", "Leo drops repeat ids", "mint"]]},
             {"say": "In the lab, `relay` does the job of the router. It drops each rolled-back transaction.",
              "voice": "In the lab, relay does the job of the router. It drops each rolled-back transaction.",
              "mark": ["nina"], "line": [0]},
             {"say": "At a commit, it skips each transaction at or below the stored position. Then a restart sends nothing twice.",
              "mark": ["nina"], "line": [1, 2, 3, 4, 5]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "15 tests fail, then pass", "The demos need Docker"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest box2 box3 box1",
             "cd labs",
             "./gradlew :kafka:test --tests 'sfz.stream.l02.*'",
             "15 tests completed, 15 failed",
             "...main/kotlin/sfz/stream/l02/CompatibilityChecker.kt",
             "kafka/src/main/java/sfz/stream/l02/OutboxRelay.java",
             "./gradlew :kafka:test --tests 'sfz.stream.l02.*'",
             "... a restart resumes after the stored offset() PASSED",
             "BUILD SUCCESSFUL in 3s",
             "./gradlew :kafka:demo -Pmain=sfz.stream.l02.demo.",
             "  AvroEvolutionDemo",
             "docker compose -f env/kafka.yml --profile cdc up -d --wait")}},
         "beats": [
             {"say": "Now do it on your own computer: the lab tests need no Docker. From the `labs` folder, run them with Gradle.",
              "voice": "Now do it on your own computer: the lab tests need no Docker. From the labs folder, run them with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 15 tests failed at first.",
              "voice": "On the test Mac, all fifteen tests failed at first.",
              "line": [2]},
             {"say": "Write `readProblems` and `check` in `CompatibilityChecker.kt`. Then write `route` and `relay` in `OutboxRelay.java`.",
              "voice": "Write read problems and check in compatibility checker dot K T. Then write route and relay in outbox relay dot java.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all 15 tests passed in 3 seconds.",
              "voice": "Run the tests again. With the reference answer, all fifteen tests passed in three seconds.",
              "line": [5, 6, 7]},
             {"say": "The Avro demo needs nothing more. For Connect, the registry and the outbox, start the profiles with Docker.",
              "line": [8, 9, 10]},
         ]},
        {"part": 3, "title": "Next week, the desk checks and Leo books",
         "chips": ["FORWARD for a CDC topic", "An outbox for your events", "A send that follows a save"],
         "show": ALL + ["pad"], "set": dict(OUT, tray={"letters": 3}, blank=B2OK, pad={"sale": "pay-1", "note": "event"}),
         "beats": [
             {"say": "The next week, Mia adds a box to her table, with a default. The desk checks the new blank and stamps it.",
              "mark": ["desk"], "set": {"desk": {"down": True}}, "move": [[MB, "write", 0], [NN, "req", 600], [ND, "msg", 1200]]},
             {"say": "Nina copies each line, and Leo books each payment with the correct amount.",
              "mark": ["leo"], "move": [[DT, "msg", 0], [TL, "msg", 600]], "notes": [["left", "Leo books each payment", "mint"]]},
             {"say": "In your code, look for a `producer.send` right after a repository save. Each one is a dual write, and an outbox fixes it.",
              "voice": "In your code, look for a producer send right after a repository save. Each one is a dual write, and an outbox fixes it.",
              "mark": ["pad"], "notes": [["top", "which send follows a save?", "sand"]]},
             {"say": "On your registry, `GET /config` shows the global mode. A CDC subject in BACKWARD is a risk.",
              "voice": "On your registry, get config shows the global mode. A C D C subject in backward is a risk.",
              "mark": ["desk"], "notes": [["right", "which mode guards CDC?", "sand"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "during", "something", "decoding", "catering"}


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
            if len(re.split(r"(?<=[.!?])\s+", bt["say"])) != len(re.split(r"(?<=[.!?])\s+", t)):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice differ in sentences")
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/stream-02.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
