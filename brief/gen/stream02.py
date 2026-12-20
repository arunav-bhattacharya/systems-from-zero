"""Lesson stream-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/stream02.py

This lesson is marked "pairs" in content/course.json: each Java demo has its Kotlin twin as `alt`.
The running example: payment `pay-981` (acct-17, 4000 cents) in the table `payment` of `env/kafka.yml` (profile `cdc`),
then the event PaymentAuthorized through the outbox. Each number and each output comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/stream-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, figure

lab = "labs/kafka/src"
read = lambda p: (ROOT / p).read_text()
gradle = lambda main: f"./gradlew :kafka:demo -Pmain={main}"


def pair(name):
    """A Java demo of the lab with its Kotlin twin as alt, both read from disk."""
    j = f"{lab}/demo/java/sfz/stream/l02/demo/{name}.java"
    k = f"{lab}/demo/kotlin/sfz/stream/l02/demo/{name}.kt"
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j, "run": gradle(f"sfz.stream.l02.demo.{name}"),
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k, "run": gradle(f"sfz.stream.l02.demo.{name}Kt")}}


def kt_part(path, start, end):
    lines = read(path).splitlines()
    i = next(n for n, l in enumerate(lines) if l.strip().startswith(start))
    j = next(n for n, l in enumerate(lines) if n > i and l.startswith("    }"))
    body = "\n".join(l[4:] if l.startswith("    ") else l for l in lines[i:j + 1])
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": body + "\n", "file": path, "solo": True}


def fn(path, start, end):
    """One function of a demo file, read from disk: from the line with `start` to the first line equal to `end`."""
    lines = read(path).splitlines()
    i = next(n for n, l in enumerate(lines) if start in l)
    j = next(n for n, l in enumerate(lines) if n > i and l == end)
    ind = len(lines[i]) - len(lines[i].lstrip())
    return "\n".join(l[ind:] for l in lines[i:j + 1]) + "\n"


UP = "docker compose -f env/kafka.yml"
DBZ = "https://debezium.io/documentation/reference/stable/"
CF = "https://docs.confluent.io/platform/current/schema-registry/fundamentals/"

# ------------------------------------------------------------------ part 1
S0 = """Run Kafka Connect with the Debezium connector, and it is the follower of the lesson on dual writes for each table that you name. You configure it with one JSON request, and you write no code.

Kafka Connect is a program that comes with Kafka. It moves data between Kafka and other systems. Its parts:

- A worker is one running Connect process. Workers with the same `group.id` form one Connect cluster and share the work.
- A connector is one configured job. A source connector reads a system and writes to Kafka; a sink connector does the opposite. You create one with a POST to the REST API on port 8083.
- A task does the copy. A connector splits its job into up to `tasks.max` tasks.
- A converter turns each record into bytes. The box uses `JsonConverter`.

Connect keeps its own state in three topics. On the test Mac, the worker made `connect-configs`, `connect-offsets` (25 partitions) and `connect-status`, each with `cleanup.policy=compact`. `connect-offsets` holds the bookmark of each source connector. For Debezium, that bookmark is a WAL position.

The Debezium PostgreSQL connector creates a slot, copies the tables, and then reads the slot in `pgoutput`. It sends each row change to a topic of its own table, `cdc.public.payment` in the box, with the primary key as the record key. One key always goes to one partition, so the changes of one row stay in order.

The box inserts `pay-981` and then captures it. On the test Mac, the topic got two events: `op` `c` and then `op` `u`, with `txId` 769 and 770 in `source`. The second event had `"before":null`. The table has the default replica identity, which, as the PostgreSQL docs say, records only the old primary key. Run `ALTER TABLE payment REPLICA IDENTITY FULL` to get the full old row.

The worker config in the image sets `offset.flush.interval.ms=60000`: Connect saves the bookmark each 60 seconds. After a crash, the events since the last save come again.

Next action: start the `cdc` profile, and create the connector of the box."""

def event_card(phone):
    W = 340 if phone else 700
    rows = [("key", '{"id": "pay-981"}', "stone"), ("before", "null", "acc"),
            ("after", ("status CAPTURED, 4000" if phone else '{..., "status": "CAPTURED"}'), "lilac"),
            ("op", '"u"', "lilac"), ("source", ("txId 770, lsn 29569608" if phone else '{"txId": 770, "lsn": 29569608}'), "lilac")]
    notes = ["the record key", "no old row by default", "the row now", "u is an update", "the place in the WAL"]
    s = Svg(W, 28 + len(rows) * 50 + (len(rows) * 22 if phone else 0),
            "One Debezium change event of the box, in five parts: the key id pay-981; before is null, because the table has "
            "the default replica identity; after is the row with status CAPTURED; op is u; source has txId 770 and lsn 29569608.")
    s.text(W / 2, 18, "one event in cdc.public.payment", "cap mute")
    y = 30
    for (name, val, hue), note in zip(rows, notes):
        if phone:
            s.text(10, y + 15, name, "lbl", "start")
            s.card(80, y, 250, 38, val, hue, "code")
            s.text(80, y + 56, note, "cap sm mute", "start")
            y += 72
        else:
            s.text(107, y + 24, name, "lbl", "end")
            s.card(119, y, 380, 38, val, hue, "code")
            s.text(513, y + 24, note, "cap sm mute", "start")
            y += 50
    return s.svg()

FIG0 = figure(
    "The update event carries no old row by default",
    "The second event that the box read from `cdc.public.payment`, in its parts. The `ts` fields are left out.",
    event_card(False), event_card(True),
    "Debezium 3.7.1.Final with `JsonConverter`, on the test Mac. With `REPLICA IDENTITY FULL`, `before` holds the old row.")

TRY0 = {"lang": "bash", "title": "from the labs folder", "src": f"""{UP} --profile cdc up -d --wait
curl -s localhost:8083/
curl -s -X POST -H 'Content-Type: application/json' localhost:8083/connectors -d '{{"name": "payments-cdc", "config": {{"connector.class": "io.debezium.connector.postgresql.PostgresConnector", "database.hostname": "postgres", "database.port": "5432", "database.user": "sfz", "database.password": "sfz", "database.dbname": "payments", "plugin.name": "pgoutput", "slot.name": "payments_cdc", "topic.prefix": "cdc", "table.include.list": "public.payment", "key.converter": "org.apache.kafka.connect.json.JsonConverter", "key.converter.schemas.enable": "false", "value.converter": "org.apache.kafka.connect.json.JsonConverter", "value.converter.schemas.enable": "false"}}}}' -o /dev/null -w 'HTTP %{{http_code}}\\n'
{UP} exec -T postgres psql -U sfz -d payments -c "INSERT INTO payment (id, account, amount, status) VALUES ('pay-981', 'acct-17', 4000, 'AUTHORIZED')" -c "UPDATE payment SET status = 'CAPTURED' WHERE id = 'pay-981'"
{UP} exec -T kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic cdc.public.payment --from-beginning --property print.key=true --max-messages 2 --timeout-ms 30000
{UP} exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic connect-offsets | head -1
"""}

# ------------------------------------------------------------------ part 2
S1 = """Give each event a schema, and put a schema registry in front of the topic. Then a change that breaks old readers fails at the registry, and not in a reader that you never met.

Why? Debezium events carry the columns of the table, so six teams now read your columns. The payment team renames `amount` to `amount_minor`. Debezium follows, and the ledger looks for `amount`, finds nothing, and books 0.00 with no error. A rollback of the rename does not help: the new events stay in the topic until retention removes them.

A Kafka broker stores bytes and never looks inside. The lesson "Schemas that evolve: Protobuf, Avro and compatibility" built the two pieces that can:

1. A schema: the written shape of a record, with field names, types and a default for each field that can be missing.
2. A schema registry: a service that stores each version of a schema under a subject and gives each one an id. It checks a new version before anyone writes with it.

The Confluent docs give the wire format. A registry-aware serializer registers the schema under the subject `<topic>-value` by default. Then it writes byte 0, the schema id in 4 bytes, and the Avro bytes. The reader fetches the writer schema by id and matches it to its own reader schema by field name.

`AvroEvolutionDemo` shows the match with no broker. On the test Mac, the v1 payment was 16 bytes of Avro, 21 bytes with the prefix. Reader v1 read it. Reader v2, which adds `currency` with the default `EUR`, read `"currency": "EUR"`. Reader v3, which adds `merchantId` with no default, failed with `AvroTypeException`: `missing required field merchantId`.

So a default is what lets an old record pass a new reader. A field that the writer has and the reader does not know is skipped.

Next action: run the demo, and say which reader fails before it prints."""

def frame(phone):
    W = 340 if phone else 700
    s = Svg(W, 190 if phone else 128,
            "The 21 bytes of one framed payment: byte 0 is the magic byte 00; bytes 1 to 4 are the schema id 00 00 00 01; "
            "the last 16 bytes are the Avro data of the payment, with no field names.")
    s.text(W / 2, 18, "one record value: 21 bytes", "cap mute")
    parts = [("00", "magic byte", "stone", 70), ("00 00 00 01", "schema id 1", "acc", 140), (("0a 70 ... c0 3e" if phone else "0a 70 61 79 ... c0 3e"), "Avro, 16 bytes", "lilac", 230)]
    if phone:
        for i, (t, n, hue, w) in enumerate(parts):
            y = 30 + i * 54
            s.card(40, y, 160, 38, t, hue, "code")
            s.text(212, y + 24, n, "cap sm mute", "start")
    else:
        x = (700 - sum(p[3] for p in parts) - 24) / 2
        for t, n, hue, w in parts:
            s.card(x, 34, w, 40, t, hue, "code")
            s.text(x + w / 2, 98, n, "lbl")
            x += w + 12
    return s.svg()

FIG1 = figure(
    "Five bytes in front of the data name its schema",
    "The value that a registry-aware serializer writes for the v1 payment, as `AvroEvolutionDemo` printed it.",
    frame(False), frame(True),
    "The layout is from the Confluent docs on the wire format. The demo builds the prefix itself, with schema id 1.")

# ------------------------------------------------------------------ part 3
S2 = """Choose the compatibility mode by who upgrades first. The registry runs the reader rule of the part above in the direction that the mode of the subject names.

The Confluent docs give the modes:

| Mode | The check | Who upgrades first |
|---|---|---|
| BACKWARD (the default) | new readers read the latest data | consumers |
| FORWARD | readers of the latest version read new data | producers |
| FULL | both | either |
| NONE | no check | nobody is safe |

Each mode except NONE has a `_TRANSITIVE` twin that checks each registered version, not only the latest. A compacted topic needs it, because its first records can stay forever.

Events that your team designs fit BACKWARD: you update the readers, then the writers. A CDC topic is different. The table changes first, so old consumers must read new records, and that is FORWARD or FULL.

On the test Mac, a subject in FORWARD accepted a schema without the nullable field `note`. Old readers fill it with its default null. It refused a schema that renames `amount` to `amount_minor`: `READER_FIELD_MISSING_DEFAULT_VALUE` for `amount`. The registry checks shapes, not meaning.

`RegistryDemo` runs the default mode against a real registry. The global mode was `BACKWARD`. v1 got id 1, and v2 (with a default) got id 2. v3 (no default) failed the check, and its POST got HTTP 409 with error code 40901.

When the registry refuses a version, do not set the mode to NONE. Then the failure only moves to a consumer, later. Make the change compatible: add a default, or rename in two steps. The Confluent docs say that serializers register schemas by default, so set `auto.register.schemas=false` in production, and register from CI.

Next action: start the registry, run the demo, and predict the status of the last POST."""

def fig2(wide):
    return sequence(
        "Sequence with two parties, under the default mode BACKWARD: the demo registers v1 and gets id 1. "
        "It registers v2 and gets id 2. It checks v3 and gets false. It registers v3 and gets "
        "HTTP 409 with error 40901.",
        [(("RegistryDemo", "Demo"), "sky"), (("Schema Registry", "Registry"), "lilac")],
        [("call", 0, 1, "register v1"), ("reply", 1, 0, "id 1"),
         ("call", 0, 1, ("register v2: adds currency, default", "register v2")), ("reply", 1, 0, "id 2"),
         ("call", 0, 1, ("check v3: adds merchantId", "check v3")), ("reply", 1, 0, "is_compatible: false"),
         ("call", 0, 1, "register v3"), ("reply*", 1, 0, "409, error 40901")], wide=wide)

FIG2 = figure(
    "The registry refuses v3 with HTTP 409",
    "The calls of `RegistryDemo` to Schema Registry 8.4.0 in the default mode BACKWARD. The check of v2 is left out.",
    fig2(True), fig2(False),
    "Run on the test Mac. The reason in the 409 reply: READER_FIELD_MISSING_DEFAULT_VALUE for `merchantId`.")

# ------------------------------------------------------------------ part 4 (the video "cdc-outbox" sits here)
S3 = """Insert the payment and its event row into the table `outbox` in one database transaction, and let Debezium publish only the outbox. That is the transactional outbox.

The payment program authorizes `pay-1`, and the ledger must hear `PaymentAuthorized`. A `producer.send` after the insert is a dual write: a crash between the two loses the event. Kafka transactions cover Kafka writes only, as the lesson "Transactions and exactly-once" showed. Plain CDC on `payment` publishes the shape of the table, and an UPDATE does not say why the row changed.

The outbox fixes both. The two rows commit together or not at all, and the outbox row has a shape that you design for its readers. The box reads the slot by hand. On the test Mac, transaction 771 came out as BEGIN, the payment row, the outbox row and COMMIT. The second transaction rolled back, and it left nothing in the slot.

The Debezium outbox event router, a transform, turns each outbox insert into a Kafka record. The Debezium docs give the defaults:

- the topic is `outbox.event.<aggregatetype>`, here `outbox.event.payment`;
- the key is `aggregateid`, here the account `acct-17`, so the events of one account stay in order;
- the value is `payload`, and the event id goes to the header `id`;
- the router filters out DELETE operations, so the program can delete the row in the same transaction.

On the test Mac, `OutboxDemo` committed one payment and rolled back a second. The topic got one record for the run, with the key `acct-17`. Offset 0 was the outbox row of the psql block, from the first copy of the connector.

Why not a poller that runs `SELECT ... WHERE sent = false` each second? It costs a query each second. It can also skip a row: an id comes at insert, but the row becomes visible at commit. The slot gives transactions in commit order.

Delivery is still at-least-once. Connect saves the LSN each 60 seconds, so after a crash Debezium sends recent events again, with the same `id`. Consumers keep the ids that they applied, and drop repeats.

Next action: read the slot with the box, then run `OutboxDemo`."""

def fig3(wide):
    return sequence(
        "Sequence with four parties: the payment code inserts the payment and the outbox row into PostgreSQL and commits "
        "transaction 771. Debezium reads the committed transaction from the slot. The outbox router sends one record with "
        "key acct-17 to the topic outbox.event.payment. A second transaction rolls back and gives nothing.",
        [(("Payment code", "Payment"), "sky"), (("PostgreSQL", "Postgres"), "lilac"), ("Debezium", "mint"), ("Kafka", "lilac")],
        [("call", 0, 1, ("INSERT payment, outbox", "2 INSERTs")), ("call", 0, 1, ("COMMIT 771", "COMMIT")),
         ("call", 2, 1, ("read the slot", "read")), ("reply", 1, 2, ("BEGIN, 2 rows, COMMIT", "771")),
         ("call*", 2, 3, ("key acct-17", "acct-17")),
         ("call", 0, 1, ("INSERT, ROLLBACK", "ROLLBACK")), ("note", 3, ("no record", "none"), "stone")], wide=wide)

FIG3 = figure(
    "The event leaves only after its payment commits",
    "One payment through the outbox, then one that rolls back, from the top to the bottom.",
    fig3(True), fig3(False),
    "The runs of the box on the test Mac: transaction 771 in the slot, one record in `outbox.event.payment`.")

TRY3 = {"lang": "bash", "title": "from the labs folder", "src": f"""{UP} exec -T postgres psql -U sfz -d payments <<'SQL'
SELECT slot_name FROM pg_create_logical_replication_slot('peek', 'test_decoding');
BEGIN;
INSERT INTO payment (id, account, amount, status) VALUES ('pay-1', 'acct-17', 4000, 'AUTHORIZED');
INSERT INTO outbox (id, aggregatetype, aggregateid, type, payload)
  VALUES ('5f0c6a1e-2b7d-4c1a-9a4e-0d1f2a3b4c5d', 'payment', 'acct-17', 'PaymentAuthorized', '{{"paymentId": "pay-1", "amount": 4000}}');
COMMIT;
BEGIN;
INSERT INTO payment (id, account, amount, status) VALUES ('pay-2', 'acct-42', 1250, 'AUTHORIZED');
ROLLBACK;
SELECT lsn, xid, data FROM pg_logical_slot_get_changes('peek', NULL, NULL);
SELECT pg_drop_replication_slot('peek');
SQL

{gradle("sfz.stream.l02.demo.OutboxDemo")}
"""}

# ------------------------------------------------------------------ the record
SOLUTION = f"{lab}/solution/kotlin/sfz/stream/l02/CompatibilityChecker.kt"
L = {
 "id": "stream-02",
 "format": 2,
 "title": "Schemas, Connect and change data capture",
 "minutes": 55,
 "goal": "By the end, you can run Debezium in Kafka Connect and choose the compatibility mode of a subject. You can also publish an event exactly when its row commits, with an outbox.",
 "before": [
  {"id": "stream-01", "idea": "A follower reads committed changes from a logical slot in commit order, and keeps a bookmark, because changes can come twice."},
  {"id": "enc-02", "idea": "A reader schema reads data of a writer schema by field name, and a missing field needs a default."}
 ],
 "warmup": {
  "q": "Debezium captures `payment`, which has the default replica identity. You update the status of `pay-981`. What is in the field `before` of the update event?",
  "options": ["The full old row, with the old status", "Only the old status",
              "null", "The same row as `after`"],
  "answer": 2,
  "why": "On the test Mac, the update event had `\"before\":null`. The default replica identity records only the old primary key, as the PostgreSQL docs say. `REPLICA IDENTITY FULL` makes PostgreSQL record the full old row."
 },
 "sections": [
  {"h": "Connect runs the follower for you", "body": S0, "figure": FIG0,
   "refs": [{"title": "Debezium: PostgreSQL connector", "url": DBZ + "connectors/postgresql.html", "kind": "docs"},
            {"title": "PostgreSQL 18: ALTER TABLE, REPLICA IDENTITY", "url": "https://www.postgresql.org/docs/18/sql-altertable.html", "kind": "docs"}],
   "try": {"title": "Capture one table with Debezium", "minutes": 5,
    "steps": ["From the `labs` folder, start the `cdc` profile with the first line. It starts Kafka, PostgreSQL and Connect.",
              "Ask the worker its version, and create the connector `payments-cdc` with the POST.",
              "Insert and capture `pay-981` with psql, then read two events from `cdc.public.payment`.",
              "Read the description of `connect-offsets`."],
    "code": TRY0,
    "expect": "The worker answers with its Connect version, and the POST gets `HTTP 201`:\n\n```text\n{\"version\":\"4.3.1\",\"commit\":\"26b251a451ce941d\",\"kafka_cluster_id\":\"94a6CAJkQ-uAyBTD2cxL5A\"}\nHTTP 201\nINSERT 0 1\nUPDATE 1\n{\"id\":\"pay-981\"}\t{\"before\":null,\"after\":{... \"status\":\"AUTHORIZED\" ...},\"source\":{... \"txId\":769,\"lsn\":29569296 ...},\"op\":\"c\", ...}\n{\"id\":\"pay-981\"}\t{\"before\":null,\"after\":{... \"status\":\"CAPTURED\" ...},\"source\":{... \"txId\":770,\"lsn\":29569608 ...},\"op\":\"u\", ...}\nProcessed a total of 2 messages\nTopic: connect-offsets\tTopicId: JDYXOtqwShC6FSHSfikwDw\tPartitionCount: 25\tReplicationFactor: 1\tConfigs: min.insync.replicas=1,cleanup.policy=compact\n```\n\nThe events are trimmed here. The Debezium 3.7.1.Final image runs Kafka Connect 4.3.1 next to the 4.4.0 broker. The consumer also prints two notices about deprecated options. Your ids and LSNs can be different."}},
  {"h": "A schema and a registry guard readers", "body": S1, "figure": FIG1,
   "refs": [{"title": "Confluent: formats, serializers and deserializers (wire format)", "url": CF + "serdes-develop/index.html", "kind": "docs"}],
   "try": {"title": "Read one payment with three schemas", "minutes": 3,
    "steps": ["Read the three schemas at the top of `AvroEvolutionDemo`. The demo needs no broker and no registry.",
              "Write which reader you expect to fail.",
              "Run the demo from the `labs` folder with the command of the box, or the Kotlin twin."],
    "code": pair("AvroEvolutionDemo"),
    "expect": "```text\nv1 payment as Avro binary, 16 bytes: 0a 70 61 79 2d 31 0e 61 63 63 74 2d 31 37 c0 3e\nwith the 5-byte registry prefix, 21 bytes: 00 00 00 00 01 | ...\nreader v1 reads it: {\"id\": \"pay-1\", \"account\": \"acct-17\", \"amount\": 4000}\nreader v2 reads it: {\"id\": \"pay-1\", \"account\": \"acct-17\", \"amount\": 4000, \"currency\": \"EUR\"}\nreader v3 fails:    AvroTypeException: Found Payment, expecting Payment, missing required field merchantId\ncan v2 read v1 data? COMPATIBLE\ncan v3 read v1 data? INCOMPATIBLE\n```\n\nThe Java and the Kotlin demo printed the same lines. The Avro bytes have no field names: `0a` is the length of `pay-1`, and `c0 3e` is 4000."}},
  {"h": "Who upgrades first picks the mode", "body": S2, "figure": FIG2,
   "refs": [{"title": "Confluent: schema evolution and compatibility", "url": CF + "schema-evolution.html", "kind": "docs"}],
   "try": {"title": "Ask a real registry", "minutes": 5,
    "steps": [f"From the `labs` folder, add the registry: `{UP} --profile schemas up -d --wait`.",
              "Read `RegistryDemo`. It registers v1 and v2, then checks and registers v3.",
              "Write the HTTP status that you expect for the last POST. Then run the demo."],
    "code": pair("RegistryDemo"),
    "expect": "```text\nGET /config\n  -> 200 {\"compatibilityLevel\":\"BACKWARD\"}\nPOST /subjects/payments-value/versions\n  -> 200 {\"id\":1,\"version\":1,\"schemaType\":\"AVRO\",\"schema\":...}\nPOST /compatibility/subjects/payments-value/versions/latest\n  -> 200 {\"is_compatible\":true}\nPOST /subjects/payments-value/versions\n  -> 200 {\"id\":2,\"version\":2,\"schemaType\":\"AVRO\",\"schema\":...}\nPOST /compatibility/subjects/payments-value/versions/latest?verbose=true\n  -> 200 {\"is_compatible\":false  [READER_FIELD_MISSING_DEFAULT_VALUE: The field 'merchantId' at path '/fields/4' in the new schema has no default value and is missing in the old schema]\nPOST /subjects/payments-value/versions\n  -> 409 {\"error_code\":40901,\"message\":\"Schema being registered is incompatible with an earlier schema for subject \\\"payments-value\\\" ...\nGET /subjects/payments-value/versions\n  -> 200 [1,2]\n```\n\nThe last line shows that v3 never became a version."}},
  {"h": "The outbox: row and event commit as one", "body": S3, "figure": FIG3,
   "refs": [{"title": "Debezium: outbox event router", "url": DBZ + "transformations/outbox-event-router.html", "kind": "docs"}],
   "try": {"title": "Read the WAL, then run the outbox", "minutes": 6,
    "steps": ["With the `cdc` profile up, run the psql block of the box. It reads one commit and one rollback from a new slot.",
              "Run `OutboxDemo` (or `OutboxDemoKt`). It creates the connector of `env/kafka/outbox-connector.json`, then commits one payment and rolls back one.",
              "Write how many events of the run you expect in `outbox.event.payment`, and their key.",
              f"Stop all: `{UP} --profile schemas --profile cdc down -v`."],
    "code": TRY3,
    "expect": "```text\n    lsn    | xid |  data\n-----------+-----+------------------------------------------------\n 0/1C33360 | 771 | BEGIN 771\n 0/1C33360 | 771 | table public.payment: INSERT: id[text]:'pay-1' account[text]:'acct-17' amount[bigint]:4000 status[text]:'AUTHORIZED' ...\n 0/1C33408 | 771 | table public.outbox: INSERT: id[uuid]:'5f0c6a1e-2b7d-4c1a-9a4e-0d1f2a3b4c5d' aggregatetype[text]:'payment' aggregateid[text]:'acct-17' type[text]:'PaymentAuthorized' payload[jsonb]:'{\"amount\": 4000, \"paymentId\": \"pay-1\"}'\n 0/1C33580 | 771 | COMMIT 771\n(4 rows)\n\ncreated connector payments-outbox: HTTP 201\ncommitted pay-90971-1 and its outbox row in one transaction\nrolled back pay-90971-2 and its outbox row\noutbox.event.payment offset 1: key=acct-17 value={\"amount\": 4000, \"paymentId\": \"pay-90971-1\"}\n  headers id=9b739c84-a931-4cc9-83a6-b4434ecea441 eventType=PaymentAuthorized\n1 event(s) for this run\n```\n\nThe psql output is trimmed. The demo also prints the log lines of the Kafka client. Your LSNs, ids and run number can be different."}}
 ],
 "analogy": "Picture the clerk of the lesson on dual writes, who copies each line of the café notebook with a bookmark. Kafka Connect is an agency that hires such clerks, one for each notebook that you name. Each line now goes on the catering form with numbered boxes of the lesson on schemas. A front desk keeps each version of the blank form, and refuses a new version that the old cooks cannot read. The outbox is a carbon-copy sheet: one stroke writes the sale and the note for the courier, so one never exists without the other. The picture breaks at a crash: a real clerk knows which lines she copied, and Debezium can send the last minute of lines again.",
 "in_your_world": "You meet this in each service that saves a row and then publishes an event. Search for a `producer.send` or a message publish right after a repository save: each one is a dual write, and an outbox fixes it. On a Connect cluster, `curl localhost:8083/connectors?expand=status` shows each connector and task state. On the registry, `GET /config` shows the global mode, and a CDC subject in BACKWARD is a risk.",
 "mistake": "The usual mistake is to set the mode of a subject to NONE when the registry refuses a new schema. The version goes in, and the failure moves to a consumer, or to a replay months later. Make the change compatible in its place: add a default, or rename a field in two steps.",
 "compare": {
  "title": "The outbox write in Java and Kotlin",
  "java": {"title": "Java", "src": fn(f"{lab}/demo/java/sfz/stream/l02/demo/OutboxDemo.java", "static void authorize(", "    }")},
  "kotlin": {"title": "Kotlin", "src": fn(f"{lab}/demo/kotlin/sfz/stream/l02/demo/OutboxDemo.kt", "private fun authorize(", "}")},
  "note": "The two inserts share one connection with autocommit off, so one commit saves both. The caller calls commit or rollback."
 },
 "worked": {
  "title": "Rename a column under FORWARD",
  "steps": [
   {"say": "Add the new column next to the old one, and write both. Old readers still find `amount`.", "lang": "sql",
    "code": "ALTER TABLE payment ADD COLUMN amount_minor bigint;\nUPDATE payment SET amount_minor = amount * 10;"},
   {"say": "The CDC subject is in FORWARD. On the test Mac, the registry accepted a new nullable field: old readers skip a field that they do not know.", "lang": "text",
    "code": "v2 = v1 + amount_minor: [\"null\", \"long\"], default null    -> is_compatible: true"},
   {"say": "Move each consumer to `amount_minor`. The old field cannot leave: on the test Mac, FORWARD refused a drop of `amount` and also a change of `amount` to a nullable type.", "lang": "text",
    "code": "v3 = v2 without amount                    -> is_compatible: false\nv3 = amount: [\"null\", \"long\"], default null  -> TYPE_MISMATCH: reader type LONG, writer type NULL"},
   {"say": "So keep `amount` filled while the topic lives. Or publish the new shape to a new topic, such as `payments.v2`, and move the consumers there.", "lang": "text",
    "code": "keep:  amount and amount_minor, both written\nor:    new topic payments.v2 with its own subject"}
  ]
 },
 "lab": {
  "title": "Build the registry check and the outbox relay",
  "minutes": 12,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/stream/l02/CompatibilityChecker.kt", f"{lab}/main/java/sfz/stream/l02/OutboxRelay.java"],
  "run": "./gradlew :kafka:test --tests 'sfz.stream.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 15 tests failed.",
   "In `CompatibilityChecker.kt`, write `readProblems(reader, writer)`: a type that cannot be promoted, or a missing field with no default, is a problem.",
   "Write `check(mode, candidate, registered)`: the latest version or all of them, in the direction of the mode. The 8 tests of `CompatibilityCheckerTest` pass.",
   "In `OutboxRelay.java`, write `route` and `relay`: route outbox inserts at commit, drop rollbacks, skip each commit at or below the stored LSN. The 7 tests of `OutboxRelayTest` pass."
  ],
  "hints": [
   "BACKWARD is `readProblems(reader = candidate, writer = latest)`. FORWARD swaps the two. FULL does both, BACKWARD first.",
   "In `relay`, a `LinkedHashMap<Long, List<ChangeEvent>>` from transaction id to its changes is enough. The commit entry says when to send them.",
   "`record.headers().add(\"id\", bytes)` adds a header. Add `id` before `eventType`."
  ],
  "done_when": "All 15 tests in `CompatibilityCheckerTest` and `OutboxRelayTest` pass."
 },
 "drill": {
  "title": "The reader rule from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the rule that decides if a reader schema can read data of a writer schema. Each field has a name, a type and a default. Then compare it with the answer of the lab.",
  "answer": kt_part(SOLUTION, "fun readProblems(", "")
 },
 "recap": [
  "Kafka Connect with Debezium follows each table that you name, writes its changes to a topic of its own, and keeps its bookmark in `connect-offsets`.",
  "A schema registry stores each version of a schema, and a change that old readers cannot read fails at the registry.",
  "The mode of a subject follows who upgrades first: BACKWARD for events that you design, FORWARD or FULL for CDC topics.",
  "A transactional outbox commits the event row with the payment row, and Debezium publishes it at least once, in commit order."
 ],
 "quiz": [
  {"q": "A Debezium connector starts for the first time. Why does it create its slot before it copies the tables?",
   "options": ["PostgreSQL refuses a table read while no slot exists", "So that the copy can skip rows that the slot holds",
               "So that each change during the copy stays in the slot", "The order makes no difference with full rows"],
   "answer": 2,
   "why": "A slot keeps only the changes after its creation. With the slot first, a write during the copy is in the slot for sure. With the copy first, a write between the two steps is in neither.",
   "from": "stream-01"},
  {"q": "A CDC subject of `payment` is in FORWARD. The team drops the nullable column `note`, then the NOT NULL column `channel`. What does the registry do?",
   "options": ["It accepts `note` and refuses `channel`", "It accepts both, because FORWARD allows drops",
               "It refuses both drops", "It accepts both, and the consumers fail later"],
   "answer": 0,
   "why": "FORWARD asks if old readers can read new records. Old readers have `note` with the default null, so they read null. They have `channel` with no default, so the registry refuses the version. On the test Mac, the same check refused a rename of the NOT NULL field `amount`."},
  {"q": "A team moves a subject to FORWARD. Which side upgrades to the next version first?",
   "options": ["The consumers", "The producers", "Both, in one deploy", "Either, in any order"],
   "answer": 1,
   "why": "FORWARD promises that readers of the latest version can read data of the new one. So producers write the new version first, while consumers still run the old one. The Confluent docs give the same order. BACKWARD is the opposite, and only FULL makes the order free."},
  {"q": "Transaction A inserts an outbox row, then transaction B inserts one. B commits, then A commits. In which order does Debezium publish the events?",
   "options": ["A, then B, in insert order", "In the order of the outbox ids", "In any order", "B, then A, in commit order"],
   "answer": 3,
   "why": "Logical decoding gives a transaction when it commits, so transactions come out in commit order. A poller that reads by id can skip A for the same reason: the higher id of B became visible first."},
  {"q": "A Connect worker crashes 40 seconds after its last offset save. What do the readers of `outbox.event.payment` see after the restart?",
   "options": ["Nothing new, because Debezium confirms each event first", "Some events again, with the same ids",
               "A gap of 40 seconds of events", "The same events with new ids"],
   "answer": 1,
   "why": "The worker in the image saves offsets each 60 seconds. The restarted task reads the WAL from the last saved LSN, so recent events come again. The slot kept that WAL, so nothing is lost. The ids come from the outbox rows, so they repeat, and readers drop repeats by the header `id`."}
 ],
 "terms": [
  {"term": "Kafka Connect", "plain": "A program that comes with Kafka and moves data in and out of Kafka with configured connectors."},
  {"term": "Connector and task", "plain": "A connector is one configured job; its tasks do the copy, spread over the workers."},
  {"term": "Change event", "plain": "A Debezium record of one row change: `before`, `after`, `op` and `source`."},
  {"term": "Replica identity", "plain": "What PostgreSQL records of the old row for logical decoding: by default the primary key, with FULL the full row."},
  {"term": "Schema registry", "plain": "A service that stores each version of a schema under a subject, gives it an id and checks a new version."},
  {"term": "Compatibility mode", "plain": "The direction of the check of a subject: BACKWARD, FORWARD, FULL, their transitive twins, or NONE."},
  {"term": "Transactional outbox", "plain": "An event row written in the same transaction as the data, and published from the log."}
 ],
 "explain_back": {
  "prompt": "A teammate saves a payment and then calls `producer.send` for PaymentAuthorized. Explain what can go wrong, what the outbox changes, and what the ledger must still do.",
  "answer": "The save and the send are two writes to two systems. A crash between them loses the event, and a send first can announce a payment that never commits. With an outbox, the payment row and the event row commit in one transaction, so both exist or neither does. Debezium reads the outbox from the WAL in commit order and publishes each insert to `outbox.event.payment`, keyed by the account. Delivery is at least once, so the ledger keeps the event ids that it applied and drops repeats."
 },
 "deeper": {
  "minutes": 10,
  "body": "Avro in the connector: The box uses `JsonConverter`, and each event repeats its field names. With the Avro converter of Confluent, the connector registers a schema for each topic, and each record carries only the 5-byte prefix and the data. A change of the table then becomes a new schema version, and the registry checks it.\n\nOld rows with FULL: `ALTER TABLE payment REPLICA IDENTITY FULL` makes PostgreSQL record each column of the old row in the WAL. The PostgreSQL docs say that PostgreSQL logs the old value of a column only if it changed, or if it is stored out of line. The WAL grows with each update.\n\nKafka Streams and the registry: the Confluent docs say that Kafka Streams supports only the BACKWARD and FULL families. Upgrade the Streams applications first."
 },
 "sources": [
  {"title": "Debezium: PostgreSQL connector", "url": DBZ + "connectors/postgresql.html"},
  {"title": "Debezium: outbox event router", "url": DBZ + "transformations/outbox-event-router.html"},
  {"title": "Confluent: schema evolution and compatibility", "url": CF + "schema-evolution.html"},
  {"title": "Confluent: formats, serializers and deserializers", "url": CF + "serdes-develop/index.html"},
  {"title": "PostgreSQL 18: ALTER TABLE", "url": "https://www.postgresql.org/docs/18/sql-altertable.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/stream02_stage.py), added by another agent
from stream02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/stream-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
