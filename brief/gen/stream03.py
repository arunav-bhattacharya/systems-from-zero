"""Lesson stream-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/stream03.py

The running example: account acct-17 and its stream `account-acct-17` (six events, balance 20.00), the data of the
demos in labs/kafka/src/demo/kotlin/sfz/stream/l03. Each number and each output comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/stream-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/kafka/src"
read = lambda p: (ROOT / p).read_text()


def kt(name):
    path = f"{lab}/demo/kotlin/sfz/stream/l03/demo/{name}.kt"
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(path), "file": path,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.stream.l03.demo.{name}Kt"}


def kt_part(path, start):
    lines = read(path).splitlines()
    i = next(n for n, l in enumerate(lines) if l.strip().startswith(start))
    ind = len(lines[i]) - len(lines[i].lstrip())
    j = next(n for n, l in enumerate(lines) if n > i and l == " " * ind + "}")
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": "\n".join(l[ind:] for l in lines[i:j + 1]) + "\n", "file": path}


FOWLER = "https://martinfowler.com/bliki/CQRS.html"
DCB = "https://dcb.events/"

# ------------------------------------------------------------------ part 1 (the video "event-sourcing" sits here)
S0 = """Store each change as an event in an append-only log, and compute the balance from the events. That is event sourcing, and it answers the question "why is my balance 20.00?".

A customer calls the help line. The table `accounts` holds one row for her account, `balance = 20.00`, and nothing else. Each UPDATE wrote over the value before it, so the table cannot say why.

With event sourcing, the program appends each change to the stream of the account, its own list of events, each with a version:

```text
v1  AccountOpened   owner=Mira Okafor
v2  MoneyDeposited  +100.00  ref=salary-0301
v3  MoneyWithdrawn  -30.00   ref=card pay-981
v4  MoneyWithdrawn  -45.00   ref=card pay-982
v5  MoneyDeposited  +45.00   ref=refund of pay-982
v6  MoneyWithdrawn  -50.00   ref=transfer tx-77
```

The balance is a fold: start from an empty account, and apply each event in order. `LedgerDemo` prints it. On the test Mac, the balance went 0.00, 100.00, 70.00, 25.00, 70.00 and 20.00. The help line now has its answer: a transfer of 50.00, after a card payment and its refund. The demo also gave the balance as of v5, 70.00, and the events that name `pay-982`: v4 and v5.

Keep two words apart:

- A command is a request: "withdraw 80.00". The program can refuse it.
- An event is a fact in the past tense: "80.00 was withdrawn". Nothing can refuse it later, so the code that applies events never checks them.

A mistake stays in the log. You append a correcting event, as a bank books a reversal.

How is this different from change data capture? CDC reads the row changes of a program that updates its tables freely. An event says what happened and why: `MoneyWithdrawn, ref card pay-981`. A row change says only that `balance` went from 100.00 to 70.00. Event sourcing is a design of the program, not a setting that you switch on.

Next action: run `LedgerDemo`, and predict the balance after v4 before it prints."""

ROWS0 = [("v1 opened", 0.0, "0.00", "lilac"), ("v2 +100.00", 100, "100.00", "lilac"), ("v3 -30.00", 70, "70.00", "lilac"),
         ("v4 -45.00", 25, "25.00", "lilac"), ("v5 +45.00", 70, "70.00", "lilac"), ("v6 -50.00", 20, "20.00", "lilac")]
L0 = ("Bar chart of the balance of acct-17 after each event: 0.00 after v1, 100.00 after v2, 70.00 after v3, 25.00 "
      "after v4, 70.00 after v5 and 20.00 after v6, the transfer tx-77.")
FIG0 = figure(
    "Six events explain the balance of 20.00",
    "The balance of `acct-17` after each event of its stream, in euros.",
    bars(ROWS0, 100, L0, 5), bars(ROWS0, 100, L0, 5, wide=False),
    "Printed by `LedgerDemo` on the test Mac. The table `accounts` keeps only the last bar.")

# ------------------------------------------------------------------ part 2
S1 = """Let one aggregate decide each command, and let it append only if its stream did not change since it loaded. Then build projections for the questions.

The aggregate is the code that owns one stream and enforces its rules, here the account `acct-17`. A command handler does three steps:

1. Load the stream, and fold it into the current state.
2. Decide: check the rules, and produce new events or refuse.
3. Append the new events to the stream.

Two handlers can do these steps at the same time, when a customer taps "send" two times. `ConflictDemo` runs it. On the test Mac, with no version check, both handlers saw v2 and 100.00. Each appended a withdrawal of 80.00, and the balance ended at -60.00. That is the lost update of the lesson "Lost updates: row locks, SKIP LOCKED and job queues".

With the expected version, each handler appends "only if the stream is still at version 2". Handler B got a conflict: `expected version 2, stream is at 3`. It reloaded v3 with 20.00, decided again, and the rule refused it: `insufficient funds`. The balance ended at 20.00, and no lock was held while the handlers decided. This is optimistic concurrency.

So the aggregate is a consistency boundary: one version check covers each rule inside one stream. A rule across streams has no such check. The last part comes back to it.

The log is a poor place for questions such as "each account below zero". So the program builds projections, also called read models. Each one reads each event in log order and keeps the shape that its readers need. Examples: a balance table, a statement, a list for the fraud team. CQRS splits the side that changes data from the side that answers questions.

A projection is the follower of the lesson on dual writes. It keeps a bookmark, it can get an event two times after a crash, and it lags. To show a customer their own withdrawal, the page waits until the projection passes the position that the append returned.

Next action: run `ConflictDemo`, and predict the two final balances."""

def fig1(wide):
    return sequence(
        "Sequence with three parties: handler A and handler B each load acct-17 at version 2 with 100.00. A appends a "
        "withdrawal of 80.00 with expected version 2, and the store accepts it as event 3. B appends with expected version 2, "
        "and the store refuses it: the stream is at 3. B reloads version 3 with 20.00 and rejects the command.",
        [(("Handler A", "A"), "sky"), (("Event store", "Store"), "lilac"), (("Handler B", "B"), "sky")],
        [("reply", 1, 0, ("v2, 100.00", "v2")), ("reply", 1, 2, ("v2, 100.00", "v2")),
         ("call", 0, 1, ("append, expect v2", "expect v2")), ("reply", 1, 0, ("ok: event 3", "event 3")),
         ("call", 2, 1, ("append, expect v2", "expect v2")), ("reply*", 1, 2, ("conflict: stream at 3", "conflict")),
         ("reply", 1, 2, ("reload: v3, 20.00", "v3")), ("note", 2, ("insufficient funds", "rejected"), "stone")], wide=wide)

FIG1 = figure(
    "The second append fails, and B decides again",
    "Two handlers and one withdrawal of 80.00 each, from the top to the bottom.",
    fig1(True), fig1(False),
    "The run of `ConflictDemo` with the expected version, on the test Mac. With no check, both appends pass, and the balance is -60.00.")

# ------------------------------------------------------------------ part 3
S2 = """Delete a projection and rebuild it from position 0 when its code changes. Keep a snapshot for each long stream, so that a load reads only the events after it.

The log is the truth, and each read model comes from it. Say the statement projection rounded fees wrong. Fix the code, rebuild from the start, and compare. Say the fraud team wants a new view of each large withdrawal since each account opened. Write the projection, and run it over the full history.

A rebuild is safe only if the same events in the same order give the same read model. Two things break that:

- A projection that uses the exchange rate of today gives another answer on the next replay. Put the rate into the event.
- A projection that sends an email sends it again on each replay. Keep side effects out of projections, or behind a switch that is off during a replay.

A replay costs time in proportion to the log. `RebuildDemo` ran three times on the test Mac. A fold of one account with 200,000 events took 5.3 to 5.9 ms. The rebuild of two read models from 2,000,000 events took 389 to 419 ms and found 222,293 large withdrawals. The times change with the load of the computer, and a real store also reads from disk and the network.

A snapshot is the folded state of a stream at one version. To load the account, read the latest snapshot and fold only the events after it. On the test Mac, the snapshot at v199,900 plus 100 events took 0.020 to 0.023 ms. A snapshot is a cache: change the fold, and rebuild the snapshots from the events.

Kafka can keep events, but do not compact an event topic. Compaction keeps only the last record for each key, as the lesson on partitions and segments showed. A change event of the lesson on dual writes carries the full row, so the last one is enough. An event carries only the change. The lab test of compaction keeps `MoneyWithdrawn -50.00` for `acct-17`, and nothing of the five events before it. A compacted topic of full balances keeps each account whole.

Next action: run `RebuildDemo`, and compare the two load times."""

def topic(events):
    def draw(s, x, y):
        recs = ([("v5  +45.00", "stone"), ("v6  -50.00", "acc")] if events
                else [("70.00 at v5", "stone"), ("20.00 at v6", "mint")])
        s.text(x + 160, y + 12, "acct-17, after compaction" , "cap sm mute")
        s.card(x + 60, y + 26, 200, 38, recs[1][0], recs[1][1])
        s.text(x + 160, y + 92, "the last record of the key", "cap sm mute")
        s.text(x + 160, y + 120, ("no open, no other moves" if events else "the full state: enough"), "cap sm mute")
    return draw

L2 = ("Two Kafka topics of one account after compaction. In a topic of events, only MoneyWithdrawn -50.00 is left, with "
      "no opening and no other movements. In a topic of full balances, the last record holds 20.00 at v6, the full state.")
FIG2 = figure(
    "Compaction keeps one event, not the account",
    "What log compaction leaves for the key `acct-17` in two kinds of topic.",
    compare(L2, 130, ("Topic of events", topic(True)), ("Topic of balances", topic(False))),
    compare(L2, 130, ("Topic of events", topic(True)), ("Topic of balances", topic(False)), wide=False),
    "The two compaction tests of `ReadModelTest`; `EventStore.compactByKey` does what Kafka compaction does.")

# ------------------------------------------------------------------ part 4
S3 = """Read old events through an upcaster: a function that turns each old event into the current shape when the code reads it. The stored event never changes.

A table changes in place with `ALTER TABLE`. An event log cannot: events never change, and they stay forever. So the code of next year reads the events of last year. The lesson "Data outlives code: rolling upgrades and migrations" gave the rule: new code must read old data.

The example is `MoneyWithdrawn`. Schema 1 has `amount` as euros in text, `"80.00"`. Schema 2 has `amountMinor` in cents and `currency`. `UpcastDemo` reads a log with one event of each schema. On the test Mac:

- The strict reader of schema 2 failed on the old event: `no field amountMinor`.
- The tolerant reader, with a fallback for the old field, read `[8000, 1250]`.
- The upcaster turned event 1 into schema 2, and then the strict reader also read `[8000, 1250]`.
- The stored event 1 was still schema 1, with `amount=80.00`.

There are three ways to live with old events:

- A tolerant reader: add only optional fields, and give each reader a fallback. The cost is the fallback code in each reader.
- An upcaster: one function converts on the way in, and the rest of the code sees one shape. The cost is a chain of upcasters on each read, forever.
- Copy and replace: a new stream holds each event in the new shape, and the readers move to it. The demo made a new stream of 2 events, all schema 2. Use it only when an event was wrong, because it rewrites history.

Never give an old event type a new meaning. A reader of old events then reads the new meaning into old facts, and no error shows it.

Next action: run `UpcastDemo`, and say which readers read both events."""

def fig3(wide):
    return flow("Flow in four stages: the stored event at position 1, schema 1, with amount 80.00; the upcaster; the event in "
                "memory, schema 2, with amountMinor 8000 and currency EUR; the strict reader, which reads 8000.",
                [(("stored", "stored event"), ("schema 1, 80.00", 'schema 1, amount "80.00"'), "lilac"),
                 ("upcaster", "on each read", "acc"),
                 (("in memory", "event in memory"), ("schema 2, 8000", "schema 2, amountMinor 8000"), "butter"),
                 (("reader", "strict reader"), ("reads 8000", "reads 8000"), "mint")], wide=wide)

FIG3 = figure(
    "Upcast on read; the stored event stays",
    "The path of event 1 of `UpcastDemo` from the log to the reader.",
    fig3(True), fig3(False),
    "Run of `UpcastDemo` on the test Mac. After the read, the stored event 1 is still schema 1.")

# ------------------------------------------------------------------ part 5
S4 = """Keep events in a store with an expected-version append. Use event sourcing only where the history is the product: a ledger, a wallet, a booking system.

You need no special software. A PostgreSQL table with a unique constraint on `(stream_id, version)` gives the check. The box runs it: two handlers append version 3, and on the test Mac the second INSERT failed with `duplicate key value violates unique constraint "events_stream_id_version_key"`. The first two lessons of this track showed how to publish such rows to Kafka.

Kafka is good at carrying events to other programs, and weak as the store of an aggregate. The producer of the lesson on producers appends with `send()`, which takes no expected version, so two handlers can both append. Keep the events in a store with the check, and publish them with the outbox or CDC.

A rule across streams has no version to check. "A shop refunds at most 10,000.00 a day across its customers" spans many account streams. The usual answer is a saga, the chain of local steps of the lesson on atomic commit. A newer answer is the dynamic consistency boundary (DCB), introduced by Sara Pellegrini.

DCB was not run here; the source is dcb.events. Each event carries tags, such as `merchant:m-7`. A decision reads the events that match a query over tags and types. Its append sends the same query and the last position that it saw. The store refuses the append if a matching event came after that position.

Event sourcing costs more than it gives in most of a system:

- Data that people fill in and edit, such as a shop profile, gets ceremony that nobody uses.
- Each new question needs a projection before anyone can query it.
- Events stay readable forever, so the versioning never ends.
- Deletion of personal data needs a design from the first day.

Martin Fowler writes that most CQRS systems that he met were "not so good", and that CQRS belongs only on specific portions of a system.

Next action: run the box, and read the error of the second INSERT."""

def boundary(dcb):
    def draw(s, x, y):
        for k, name in enumerate(["acct-17", "acct-42", "acct-88"]):
            s.card(x + 4 + k * 108, y + 8, 96, 46, name, "lilac", sub="version" if not dcb else "tag m-7")
        if dcb:
            s.card(x + 40, y + 108, 240, 40, "query: refunds of m-7", "acc")
            for k in range(3):
                s.line(x + 52 + k * 108, y + 58, x + 120 + k * 40, y + 104, "ln-b")
            s.text(x + 160, y + 172, "one append check for the rule", "cap sm mute")
        else:
            s.card(x + 40, y + 108, 240, 40, "rule: 10,000.00 a day", "stone")
            s.text(x + 160, y + 172, "no version covers all three", "cap sm mute")
    return draw

L4 = ("Two versions of the refund rule of one shop. With one stream for each account, each stream has its own version "
      "check, and no check covers the rule across the three streams. With a dynamic consistency boundary, the events carry "
      "the tag of the shop, and one query over that tag is the check of the append.")
FIG4 = figure(
    "A rule across accounts needs one query to check",
    "Three account streams and the daily refund rule of the shop `m-7`.",
    compare(L4, 180, ("One stream for each account", boundary(False)), ("Dynamic consistency boundary", boundary(True))),
    compare(L4, 180, ("One stream for each account", boundary(False)), ("Dynamic consistency boundary", boundary(True)), wide=False),
    "DCB is from dcb.events, not run here. The version check of one stream is the PostgreSQL box of this part.")

TRY4 = {"lang": "postgresql", "title": "psql", "src": """CREATE TABLE events (
  position  bigserial PRIMARY KEY,
  stream_id text   NOT NULL,
  version   int    NOT NULL,
  type      text   NOT NULL,
  payload   jsonb  NOT NULL,
  UNIQUE (stream_id, version)
);
INSERT INTO events (stream_id, version, type, payload) VALUES
  ('account-acct-17', 1, 'AccountOpened',  '{"owner": "Mira Okafor"}'),
  ('account-acct-17', 2, 'MoneyDeposited', '{"amountMinor": 10000}');

-- handler A and handler B both loaded version 2; each appends version 3
INSERT INTO events (stream_id, version, type, payload)
  VALUES ('account-acct-17', 3, 'MoneyWithdrawn', '{"amountMinor": 8000, "by": "A"}');
INSERT INTO events (stream_id, version, type, payload)
  VALUES ('account-acct-17', 3, 'MoneyWithdrawn', '{"amountMinor": 8000, "by": "B"}');

SELECT version, type, payload FROM events WHERE stream_id = 'account-acct-17' ORDER BY version;
"""}

ACCOUNT = f"{lab}/solution/kotlin/sfz/stream/l03/Account.kt"
L = {
 "id": "stream-03",
 "format": 2,
 "title": "Event sourcing and CQRS: the log as the source of truth",
 "minutes": 55,
 "goal": "By the end, you can keep an account as a log of events and stop two withdrawals with an expected version. You can rebuild read models, and say where event sourcing fits.",
 "before": [
  {"id": "stream-01", "idea": "A follower reads a log in order, keeps a bookmark, can get an entry two times after a crash, and lags."},
  {"id": "txn-02", "idea": "Two writers that read one value and each write a new value lose an update, unless something orders them."}
 ],
 "warmup": {
  "q": "A topic keeps the events of `acct-17`: opened, +100.00, -30.00, -45.00, +45.00, -50.00, keyed by account. Somebody turns on log compaction. A new program then reads the topic from the start. What does it get for `acct-17`?",
  "options": ["The full history, because compaction keeps each event", "One event, -50.00, of an account that never opened",
              "The balance 20.00, because the last record is the balance", "Nothing, because compaction refuses event topics"],
  "answer": 1,
  "why": "Compaction keeps the last record for each key. The lab test `compacting a topic of events by account keeps only each account's last event` passed on the test Mac: only `MoneyWithdrawn -50.00` is left. An event carries only the change, so one event cannot stand for the account."
 },
 "sections": [
  {"h": "A balance cannot say why it is 20.00", "body": S0, "figure": FIG0,
   "try": {"title": "The table, and the log behind it", "minutes": 3,
    "steps": ["Read `LedgerDemo.kt`. It needs no Docker.",
              "Write the balance that you expect after v4, and the versions that name `pay-982`.",
              "Run it from the `labs` folder with the command of the box."],
    "code": kt("LedgerDemo"),
    "expect": "```text\nthe table:  accounts(id = 'acct-17', balance = 20.00)\n\nthe log:    stream account-acct-17\n  v1  AccountOpened   owner=Mira Okafor              balance    0.00\n  v2  MoneyDeposited  +100.00  ref=salary-0301       balance  100.00\n  v3  MoneyWithdrawn  -30.00  ref=card pay-981       balance   70.00\n  v4  MoneyWithdrawn  -45.00  ref=card pay-982       balance   25.00\n  v5  MoneyDeposited  +45.00  ref=refund of pay-982  balance   70.00\n  v6  MoneyWithdrawn  -50.00  ref=transfer tx-77     balance   20.00\n\nbalance as of v5 (before tx-77): 70.00\nevents that mention pay-982:     [v4, v5]\n```"}},
  {"h": "Aggregates decide, projections answer", "body": S1, "figure": FIG1,
   "try": {"title": "Two withdrawals, two stores", "minutes": 3,
    "steps": ["Read `ConflictDemo.kt`. Two handlers load `acct-17` at the same moment and each withdraws 80.00 from 100.00.",
              "Write the final balance that you expect with no version check, and with the expected version.",
              "Run it with the command of the box."],
    "code": kt("ConflictDemo"),
    "expect": "```text\nappend without a version check:\n  handler A: saw v2, balance 100.00: appended MoneyWithdrawn -80.00 as event 3\n  handler B: saw v2, balance 100.00: appended MoneyWithdrawn -80.00 as event 4\n  final: 4 events, balance -60.00\n\nappend with expected version:\n  handler A: saw v2, balance 100.00: appended MoneyWithdrawn -80.00 as event 3\n  handler B: conflict, expected version 2, stream is at 3\n  handler B: reloads v3, balance 20.00, and decides again -> rejected: insufficient funds\n  final: 3 events, balance 20.00\n```"}},
  {"h": "Replay rebuilds; snapshots keep it fast", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Kafka: log compaction", "url": "https://kafka.apache.org/documentation/#compaction", "kind": "docs"}],
   "try": {"title": "What replay costs", "minutes": 3,
    "steps": ["Read `RebuildDemo.kt`. It stores events as text and parses each one when it reads it.",
              "Write how much faster you expect the snapshot load than the fold of 200,000 events.",
              "Run it with the command of the box."],
    "code": kt("RebuildDemo"),
    "expect": "One of three runs on the test Mac:\n\n```text\nload acct-merchant-7 (200,000 events) from scratch:          5.295 ms\nload it from a snapshot at v199900 + 100 events:             0.022 ms\nrebuild two read models from 2,000,000 events:               389.4 ms  (222,293 large withdrawals found)\n```\n\nEach time is the best of five runs inside the demo. Your times can be different."}},
  {"h": "Events outlive the code", "body": S3, "figure": FIG3,
   "try": {"title": "Read last year's event three ways", "minutes": 3,
    "steps": ["Read `UpcastDemo.kt`. The log holds one schema 1 withdrawal and one schema 2 withdrawal.",
              "Write which readers you expect to read both events.",
              "Run it with the command of the box."],
    "code": kt("UpcastDemo"),
    "expect": "```text\nposition 1, schema 1: strict reader fails: position 1: no field amountMinor\nposition 2, schema 2: strict reader 1250\ntolerant reader:        [8000, 1250]\nupcast, then strict:    [8000, 1250]\nupcast event 1:         Stored(position=1, type=MoneyWithdrawn, schemaVersion=2, data={accountId=acct-17, amountMinor=8000, currency=EUR})\nstored event 1 is still Stored(position=1, type=MoneyWithdrawn, schemaVersion=1, data={accountId=acct-17, amount=80.00})\ncopy and replace:       new stream of 2 events, all schema [2]\n```"}},
  {"h": "Event stores, and where it hurts", "body": S4, "figure": FIG4,
   "refs": [{"title": "Dynamic Consistency Boundary", "url": DCB, "kind": "read"},
            {"title": "Fowler: CQRS", "url": FOWLER, "kind": "read"}],
   "try": {"title": "An expected version in PostgreSQL", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`. Run the box.",
              "Read the error of the second INSERT, and the three rows of the stream.",
              "Stop it: `docker compose -f env/postgres.yml down -v`."],
    "code": TRY4,
    "expect": "```text\nCREATE TABLE\nINSERT 0 2\nINSERT 0 1\nERROR:  duplicate key value violates unique constraint \"events_stream_id_version_key\"\nDETAIL:  Key (stream_id, version)=(account-acct-17, 3) already exists.\n version |      type      |             payload\n---------+----------------+----------------------------------\n       1 | AccountOpened  | {\"owner\": \"Mira Okafor\"}\n       2 | MoneyDeposited | {\"amountMinor\": 10000}\n       3 | MoneyWithdrawn | {\"by\": \"A\", \"amountMinor\": 8000}\n(3 rows)\n```\n\nHandler B now reloads version 3 and decides again, as in `ConflictDemo`. PostgreSQL 18.7 on the test Mac."}}
 ],
 "analogy": "Picture the café notebook again: each sale goes on the next line, and nobody rubs a line out. The sticky note with the balance by the till is a projection. When coffee spills on it, the owner adds up the notebook and writes a new note.\n\nA cashier writes on line 3 only if line 3 is still empty. If a colleague wrote it first, the cashier reads the new line and decides again. A photo of the totals at line 199,900 is a snapshot, so the owner adds up only the lines after it. The picture breaks at deletion. You can cut a page out of a notebook, but an event log keeps each event, also the ones with a name in them.",
 "in_your_world": "You meet event sourcing in ledgers, wallets and booking systems. You meet CQRS in each service with a separate read store, such as a search index fed from a log. Look for a table that a team audits with triggers or a history table: that is a hand-made log. In an event store, find the append call and check that it passes an expected version.",
 "mistake": "The usual mistake is to append events with no expected version. Two handlers then decide on the same old state, and both appends pass, so the account goes below zero. A projection cannot fix it later: it must apply each event in the log. Pass the version that the handler loaded, and retry on a conflict with fresh state.",
 "compare": {
  "title": "One withdrawal: a table and an event stream",
  "a": {"label": "State in a table", "lang": "sql", "title": "the row is the truth",
        "src": "UPDATE accounts SET balance = balance - 80.00\nWHERE id = 'acct-17' AND balance >= 80.00;\n-- the old balance is gone; the reason is not stored\n"},
  "b": {"label": "Event sourcing", "lang": "sql", "title": "the stream is the truth",
        "src": "INSERT INTO events (stream_id, version, type, payload)\nVALUES ('account-acct-17', 3, 'MoneyWithdrawn',\n        '{\"amountMinor\": 8000, \"ref\": \"card pay-983\"}');\n-- fails if another handler appended version 3 first\n"},
  "note": "The table keeps one number, and the WHERE clause guards the rule. The stream keeps each fact with its reason. The aggregate checks the rule before the append, and the unique constraint stops a second decision on old state."
 },
 "worked": {
  "title": "Answer the help line from the stream",
  "steps": [
   {"say": "Load the stream of `acct-17` in version order.", "lang": "text",
    "code": "v1 opened, v2 +100.00, v3 -30.00, v4 -45.00, v5 +45.00, v6 -50.00"},
   {"say": "Fold it: start at 0.00 and apply each amount.", "lang": "text",
    "code": "0.00 -> 100.00 -> 70.00 -> 25.00 -> 70.00 -> 20.00"},
   {"say": "Read the reasons of the last moves: the refund of `pay-982` and the transfer `tx-77`.", "lang": "text",
    "code": "v5 +45.00 ref=refund of pay-982\nv6 -50.00 ref=transfer tx-77"},
   {"say": "Answer: the balance is 20.00 because of a transfer of 50.00, after a card payment of 45.00 and its refund.", "lang": "text",
    "code": "balance as of v5: 70.00\nbalance now:      20.00"}
  ]
 },
 "lab": {
  "title": "Build an event-sourced account and its read models",
  "minutes": 12,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/stream/l03/Account.kt", f"{lab}/main/kotlin/sfz/stream/l03/Projections.kt"],
  "run": "./gradlew :kafka:test --tests 'sfz.stream.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 15 tests failed.",
   "In `Account.kt`, write `evolve` and `decide`. Then write `load` and `execute`, with `expectedVersion = loaded.version`.",
   "Write `Upcaster.upcast`: schema 1 `{amount: \"800.00\"}` becomes schema 2 `{amountMinor: \"80000\", currency: \"EUR\"}`.",
   "In `Projections.kt`, write `LargeWithdrawals.apply` and `balanceRecords`. Run until all 15 tests pass."
  ],
  "hints": [
   "`evolve` is a `when (event)` with three branches that each `copy` the state. `decide` throws `Rejected` or returns a list of one event.",
   "Turn euros into cents with `BigDecimal(amount).movePointRight(2).longValueExact()`, never with a `Double`.",
   "`balanceRecords` keeps a `HashMap<String, AccountState>` and uses `Account.evolve` for each event."
  ],
  "done_when": "All 15 tests in `AccountTest` and `ReadModelTest` pass."
 },
 "drill": {
  "title": "Fold and decide from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `decide` for an account: open, deposit and withdraw, with the rules for a closed or missing account, a non-positive amount and insufficient funds. Then compare it with the answer of the lab.",
  "answer": kt_part(ACCOUNT, "fun decide(")
 },
 "recap": [
  "Event sourcing stores each change as an event in an append-only stream, and the balance is the fold of the events.",
  "The aggregate decides each command on the state that it loaded, and the expected version stops a second decision on old state.",
  "A projection is rebuilt from the log when its code changes, and a snapshot cuts the fold of a long stream. Never compact an event topic.",
  "An upcaster turns old events into the current shape on read, and the stored events never change.",
  "Keep events in a store with an expected-version append, and use event sourcing only where the history is the product."
 ],
 "quiz": [
  {"q": "A projection gets `MoneyWithdrawn 80.00`, which takes an account to -60.00. What does the projection do?",
   "options": ["It refuses the event", "It skips the event and raises an alert",
               "It applies the event, and the bug is on the write side", "It asks the aggregate to check it again"],
   "answer": 2,
   "why": "An event is a fact in the log. A projection that refuses it disagrees with each other read model, and a rebuild gives another answer. The rule belongs in `decide`, and the hole is most likely a missing expected-version check."},
  {"q": "What does a projection have in common with the CDC follower that kept the search index in step with PostgreSQL?",
   "options": ["It reads a log in order with a bookmark, and lags", "It updates inside the transaction of the command",
               "It needs a replication slot", "It checks each event before it applies it"],
   "answer": 0,
   "why": "Both follow one ordered log, keep their position, skip what they already applied, and trail the writer. So read-your-writes needs a position to wait for. A slot belongs to PostgreSQL CDC, and neither follower checks the entries.",
   "from": "stream-01"},
  {"q": "You change how the account fold treats fee events. What happens to the snapshots saved each 1,000 events?",
   "options": ["Nothing, because snapshots are part of the log", "You upcast them as old events",
               "You delete the events that they cover", "You throw them away and rebuild them from the events"],
   "answer": 3,
   "why": "A snapshot is a cache of the fold of its time. With a new fold, the cached state can be wrong, so you fold again from the events, which are the truth. Without the events behind a snapshot, that is not possible."},
  {"q": "`MoneyWithdrawn` needs `currency`, and three years of schema 1 events lack it. Which way leaves each stored event unchanged and gives the code one shape?",
   "options": ["An UPDATE on the events table", "Copy and replace the stream",
               "An upcaster on each read", "The same event type with a new meaning"],
   "answer": 2,
   "why": "The upcaster converts old events on the way in, so the code after it sees schema 2, and the stored events stay. Copy and replace gives one shape too, but it writes a new stream. An UPDATE breaks the promise that events never change."},
  {"q": "A shop refunds at most 10,000.00 a day across its customers, and each account is an aggregate. Why can the account aggregates not enforce the rule?",
   "options": ["Each version check covers one stream only", "Aggregates cannot read amounts",
               "Event stores refuse refunds", "The rule needs a lock on each account"],
   "answer": 0,
   "why": "The expected version of one account stream guards the rules inside that stream. Two refunds to two customers append to two streams, and no check sees both. A saga or a dynamic consistency boundary, with one query over the tag of the shop, covers it."}
 ],
 "terms": [
  {"term": "Event sourcing", "plain": "Store each change as an event in an append-only log, and compute the state from the events."},
  {"term": "Command and event", "plain": "A command is a request that can be refused; an event is a fact in the past tense."},
  {"term": "Fold", "plain": "Apply each event of a stream in order, from an empty state, to get the current state."},
  {"term": "Aggregate", "plain": "The code that owns one stream, decides each command and enforces its rules."},
  {"term": "Expected version", "plain": "The version that a handler loaded; the append fails if the stream moved past it."},
  {"term": "Projection (read model)", "plain": "A view built from the log for one kind of question. CQRS splits it from the write side."},
  {"term": "Snapshot", "plain": "The folded state of a stream at one version, kept as a cache to shorten a load."},
  {"term": "Upcaster", "plain": "A function that turns an old event into the current shape when the code reads it."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the wallet service keeps events and not a balance column, and what stops a double withdrawal. Explain it.",
  "answer": "The wallet keeps each change as an event in the stream of the account, so the balance is the fold of the events, and the stream says why it is what it is. A handler loads the stream, decides on that state, and appends with the version that it loaded. If a second handler appended first, the append fails, and the handler reloads and decides again, so the rule sees fresh state. Read models such as the balance page are projections that follow the log and can lag."
 },
 "deeper": {
  "minutes": 10,
  "body": "Personal data in events: an event log keeps each event, so a name in `AccountOpened` stays in the log and in each projection. One design keeps personal data in a normal table and only an id in the events. Another gives each customer a stream that the store can delete whole. This lesson did not run either one.\n\nRead your own write: the append returns a position. The page with the new balance waits until the balance projection passed that position. The lesson \"When followers lag: read-your-writes, monotonic reads and consistent prefix\" does the same with a replica."
 },
 "sources": [
  {"title": "Fowler: CQRS", "url": FOWLER},
  {"title": "Dynamic Consistency Boundary", "url": DCB},
  {"title": "Apache Kafka documentation: log compaction", "url": "https://kafka.apache.org/documentation/#compaction"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/stream03_stage.py), added by another agent
from stream03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/stream-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
