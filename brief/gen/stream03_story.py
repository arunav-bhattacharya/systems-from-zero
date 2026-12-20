#!/usr/bin/env python3
"""The story video of stream-03, "Event sourcing and CQRS: the log as the source of truth": writes
content/story/stream-03.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/stream03_stage.py):
the same wallet desk, the same people and the same objects, and it plays alone.

The plan:
- The place: the wallet desk of your coffee shop. The account acct-17 of Mira has a notebook, and a sticky note by the till shows its balance, 20.00.
- The people: Mira, the customer who calls the help line; Anna and Ben, the two cashiers who write in the notebook (the two command handlers).
- The stake: Mira asks why her balance is 20.00, and the note cannot say. Then she taps send two times, and two withdrawals of 80.00 take the account to -60.00.
- Steps 1 to 3 (part 1): the note keeps only the last number; the notebook keeps six lines, and a fold gives 0.00, 100.00, 70.00, 25.00, 70.00 and 20.00 (LedgerDemo); a command can be refused, an event is a fact (Account.evolve has no checks); a mistake gets a correcting line; an event says why, a row change does not.
- Steps 4 to 7 (part 2): two taps, two handlers, -60.00 with no version check; line 3 only if it is still empty: a sequence diagram of the conflict, the retry and insufficient funds; AccountService.execute and EventStore.append; the note is a projection (CQRS), a follower with a bookmark and lag.
- Steps 8 to 10 (part 3): spill the note and rebuild from line 1 (Projector.rebuild), only with the same events giving the same note; 5.3 to 5.9 ms for 200,000 events, 389 to 419 ms for 2,000,000, 0.020 to 0.023 ms from the photo at v199,900; never compact an event topic (balanceRecords).
- Steps 11 to 12 (part 4): last year's line says 80.00 in euros; the strict reader fails, the tolerant reader and the upcaster read 8000 and 1250, the stored line stays at schema 1; three ways and their costs; no new meaning for an old type.
- Steps 13 to 15 (part 5): a unique key on (stream_id, version) in PostgreSQL; a Kafka send has no expected version; a rule across accounts (a saga, or a dynamic consistency boundary); where event sourcing costs more than it gives.
- Step 16: how to do it on your computer (15 tests fail, then pass).
- The first fix that fails: each cashier writes on the next free line. Both decide on one old balance, and the account goes below zero.
- The turn: a cashier writes on line 3 only if line 3 is still empty (the expected version); the loser reads the new line and decides again.
- The real thing: LedgerDemo, ConflictDemo, RebuildDemo and UpcastDemo output, Account.evolve, AccountService.execute, EventStore.append, Projector.rebuild, balanceRecords, Upcaster.upcast and the psql box, in code panels.
- The cost or the limit: replay time grows with the log; projections lag; old events stay forever, so the versioning never ends; a rule across streams has no version to check; personal data needs a design from the first day.
- The return: Mira calls again, and the help line reads her six lines. In your code, look for each append, and check that it passes an expected version.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from stream03_stage import STAGE   # noqa: E402
from flat import seq               # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/stream-03"
LESSON = json.loads((ROOT / "content/lessons/stream-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "acc": (LAB / "solution/kotlin/sfz/stream/l03/Account.kt").read_text(),
    "es": (LAB / "solution/kotlin/sfz/stream/l03/EventStore.kt").read_text(),
    "pr": (LAB / "solution/kotlin/sfz/stream/l03/Projections.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && ./gradlew :kafka:test --tests 'sfz.stream.l03.*'",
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


AN, BN, NB, PB, NM = "an", "bn", "nb", "pb", "nm"
ALL = ["book", "anna", "ben", "note", "photo", "mira"]
SIX = ["open", "+100", "-30", "-45", "+45", "-50"]
BOOK6 = {"lines": SIX, "from": 1}
TWO = {"lines": ["open", "+100"], "from": 1}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_CONFLICT = seq(["Ben", "Notebook", "Anna"], [
    {"from": "Anna", "to": "Notebook", "label": "load: v2, 100.00"},
    {"from": "Ben", "to": "Notebook", "label": "load: v2, 100.00"},
    {"from": "Anna", "to": "Notebook", "label": "append v3 if at v2"},
    {"from": "Notebook", "to": "Anna", "label": "ok, now v3", "kind": "reply"},
    {"from": "Ben", "to": "Notebook", "label": "append v3 if at v2"},
    {"from": "Notebook", "to": "Ben", "label": "conflict: at v3", "kind": "reply"},
    {"from": "Ben", "to": "Notebook", "label": "reload: v3, 20.00"},
    {"from": "Ben", "to": "Ben", "label": "insufficient funds"},
], label="Two handlers with the expected version: the second append gets a conflict, reloads and refuses")

STORY = {
    "slug": "stream-03", "lesson": "stream-03", "section": 0,
    "title": "One notebook for each account: event sourcing and CQRS",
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
        # ================= part 1: a balance cannot say why it is 20.00
        {"part": 0, "title": "The note says 20.00, and not why",
         "chips": ["One row: `balance = 20.00`", "Each UPDATE writes over", "The table cannot say why"],
         "show": ALL, "set": {"book": {"lines": [], "from": 1}, "note": {"total": "20.00"}},
         "beats": [
             {"say": "This is the wallet desk of your coffee shop. Mira keeps money in her account here, `acct-17`.",
              "voice": "This is the wallet desk of your coffee shop. Mira keeps money in her account here, account one seven.",
              "mark": ["mira"]},
             {"say": "A sticky note by the till shows her balance: 20.00. Mira calls the help line and asks why.",
              "voice": "A sticky note by the till shows her balance: twenty euros. Mira calls the help line and asks why.",
              "mark": ["note"], "move": [[NM, "req", 0]], "notes": [["top", "why is it 20.00?", "danger"]]},
             {"say": "The note keeps only the last number. Each change wrote over the number before it.",
              "mark": ["note"]},
             {"say": "In the code, the note is one row of the table `accounts`. Each UPDATE wrote over the value, so the table cannot say why.",
              "voice": "In the code, the note is one row of the table accounts. Each update wrote over the value, so the table cannot say why.",
              "mark": ["note"], "notes": [["top", "one row, no history", "plain"]]},
             {"say": "What does the shop need to keep, so that the help line can answer?",
              "mark": ["book"]},
         ]},
        {"part": 0, "title": "Six lines explain the 20.00",
         "chips": ["A stream of events, with versions", "The balance is a fold", "As of v5: 70.00"],
         "show": ALL, "set": {"book": {"lines": [], "from": 1}, "note": {"total": "20.00"}},
         "code": {"title": "LedgerDemo, test Mac", "lines": cut("box1",
             "v1  AccountOpened   owner=Mira Okafor",
             "v2  MoneyDeposited  +100.00  ref=salary-0301",
             "v3  MoneyWithdrawn  -30.00  ref=card pay-981",
             "v4  MoneyWithdrawn  -45.00  ref=card pay-982",
             "v5  MoneyDeposited  +45.00  ref=refund ...",
             "v6  MoneyWithdrawn  -50.00  ref=transfer ...",
             "balance as of v5 (before tx-77): 70.00",
             "events that mention pay-982:     [v4, v5]")},
         "beats": [
             {"say": "So the shop keeps a notebook for the account. Each change goes on a new line, and nobody rubs a line out.",
              "mark": ["book"], "set": {"book": BOOK6}, "move": [[AN, "write", 0], [BN, "write", 700]],
              "notes": [["top", "one notebook for each account", "sand"]]},
             {"say": "Each line has a number, its version. In the code, each line is an event, and the notebook is the stream of the account.",
              "mark": ["book"], "set": {"book": BOOK6}, "line": [0, 1], "notes": [["top", "a line is an event", "sand"]]},
             {"say": "Start from zero, and add the lines in order. Make a guess: what is the balance after line 4?",
              "voice": "Start from zero, and add the lines in order. Make a guess: what is the balance after line four?",
              "mark": ["book"], "set": {"book": dict(BOOK6, finger=3)}, "line": [2, 3]},
             {"say": "It is 25.00. Then the refund makes 70.00, and a transfer of 50.00 makes 20.00, the answer for Mira.",
              "voice": "It is twenty-five. Then the refund makes seventy, and a transfer of fifty makes twenty, the answer for Mira.",
              "mark": ["note"], "set": {"book": dict(BOOK6, finger=5)}, "line": [4, 5], "move": [[NB, "req", 0]]},
             {"say": "The log also answers old questions. The balance as of version 5 was 70.00, and lines 4 and 5 name `pay-982`.",
              "voice": "The log also answers old questions. The balance as of version five was seventy, and lines four and five name pay nine eight two.",
              "mark": ["book"], "set": {"book": dict(BOOK6, finger=4)}, "line": [6, 7]},
         ]},
        {"part": 0, "title": "A command can fail, an event cannot",
         "chips": ["Command: a request", "Event: a fact in the past", "A fix is a new line"],
         "show": ALL, "set": {"book": BOOK6, "note": {"total": "20.00"}},
         "code": {"title": "Account.kt, evolve", "lines": cut("acc",
             "fun evolve(state: AccountState,",
             "  event: AccountEvent): AccountState {",
             "  is MoneyDeposited -> state.copy(",
             "    balanceMinor = state.balanceMinor",
             "      + event.amountMinor)",
             "  is MoneyWithdrawn -> state.copy(",
             "    ... // no checks: it happened")},
         "beats": [
             {"say": "Keep two words apart. A command is a request, such as withdraw 80.00, and the program can refuse it.",
              "voice": "Keep two words apart. A command is a request, such as withdraw eighty, and the program can refuse it.",
              "mark": ["mira"]},
             {"say": "An event is a fact in the past tense: 80.00 was withdrawn. Nothing can refuse it later.",
              "voice": "An event is a fact in the past tense: eighty was withdrawn. Nothing can refuse it later.",
              "mark": ["book"]},
             {"say": "So the code that applies events never checks them. In the lab, `evolve` adds a deposit and subtracts a withdrawal.",
              "voice": "So the code that applies events never checks them. In the lab, evolve adds a deposit and subtracts a withdrawal.",
              "mark": ["book"], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "A mistake stays in the notebook. You add a new line that corrects it, as a bank books a reversal.",
              "mark": ["book"], "move": [[AN, "write", 0]]},
             {"say": "Change data capture says only that the balance went from 100.00 to 70.00. The event says what happened, and why.",
              "voice": "Change data capture says only that the balance went from one hundred to seventy. The event says what happened, and why.",
              "mark": ["book"], "notes": [["top", "an event says why", "mint"]]},
         ]},
        # ================= part 2: aggregates decide, projections answer
        {"part": 1, "title": "Two taps, two cashiers, and minus 60.00",
         "chips": ["Load, decide, append", "Both saw v2 and 100.00", "The account ends at -60.00"],
         "show": ALL, "set": {"book": TWO, "note": {"total": "100"}},
         "code": {"title": "ConflictDemo, test Mac", "lines": cut("box2",
             "append without a version check:",
             "  handler A: saw v2, balance 100.00:",
             "    ... MoneyWithdrawn -80.00 as event 3",
             "  handler B: saw v2, balance 100.00:",
             "    ... MoneyWithdrawn -80.00 as event 4",
             "  final: 4 events, balance -60.00")},
         "beats": [
             {"say": "Now take a fresh account with 100.00. Mira taps send two times, and each tap asks to withdraw 80.00.",
              "voice": "Now take a fresh account with one hundred. Mira taps send two times, and each tap asks to withdraw eighty.",
              "mark": ["mira"], "move": [[NM, "req", 0, "back"]]},
             {"say": "Anna takes one tap and Ben takes the other. In the code, each cashier is a command handler.",
              "mark": ["anna", "ben"], "notes": [["top", "a cashier: a command handler", "sand"]]},
             {"say": "Each one loads the stream, decides, and appends. Both read two lines and a balance of 100.00.",
              "voice": "Each one loads the stream, decides, and appends. Both read two lines and a balance of one hundred.",
              "mark": ["anna", "ben"], "line": [1, 3]},
             {"say": "As a first fix, each one writes on the next free line. Both withdrawals of 80.00 go in.",
              "voice": "As a first fix, each one writes on the next free line. Both withdrawals of eighty go in.",
              "mark": ["book"], "line": [2, 4],
              "set": {"book": {"lines": ["open", "+100", {"t": "-80", "k": "red"}, {"t": "-80", "k": "red"}], "from": 1}},
              "move": [[AN, "write", 0], [BN, "write", 300]]},
             {"say": "The account ends at -60.00. That is a lost update: both decided on one old balance.",
              "voice": "The account ends at minus sixty. That is a lost update: both decided on one old balance.",
              "mark": ["note"], "line": [5], "set": {"note": {"total": "-60", "bad": True},
                                                    "book": {"lines": ["open", "+100", {"t": "-80", "k": "red"}, {"t": "-80", "k": "red"}], "from": 1}},
              "notes": [["top", "first fix fails: -60.00", "danger"]]},
         ]},
        {"part": 1, "title": "Line 3 only if it is still empty",
         "chips": ["The expected version", "Ben gets a conflict", "No lock while they decide"],
         "flat": {"svg": SEQ_CONFLICT},
         "code": {"title": "ConflictDemo, test Mac", "lines": cut("box2",
             "append with expected version:",
             "  handler A: saw v2, balance 100.00:",
             "    ... MoneyWithdrawn -80.00 as event 3",
             "  handler B: conflict, expected version 2,",
             "    stream is at 3",
             "  handler B: reloads v3, balance 20.00,",
             "    ... rejected: insufficient funds",
             "  final: 3 events, balance 20.00")},
         "beats": [
             {"say": "The turn: a cashier writes on line 3 only if line 3 is still empty. In the code, that is the expected version.",
              "voice": "The turn: a cashier writes on line three only if line three is still empty. In the code, that is the expected version.",
              "n": 2, "hi": ["m0", "m1"], "line": [0]},
             {"say": "Anna appends first, and her line goes in as version 3.",
              "voice": "Anna appends first, and her line goes in as version three.",
              "n": 4, "hi": ["m2", "m3"], "line": [1, 2]},
             {"say": "Ben also expects version 2, but the stream is at 3. He gets a conflict.",
              "voice": "Ben also expects version two, but the stream is at three. He gets a conflict.",
              "n": 6, "hi": ["m4", "m5"], "line": [3, 4]},
             {"say": "Ben reloads line 3, sees 20.00, and decides again. The rule refuses it: insufficient funds.",
              "voice": "Ben reloads line three, sees twenty, and decides again. The rule refuses it: insufficient funds.",
              "n": 8, "hi": ["m6", "m7"], "line": [5, 6]},
             {"say": "The balance ends at 20.00, and nobody held a lock while they decided. That is optimistic concurrency.",
              "voice": "The balance ends at twenty, and nobody held a lock while they decided. That is optimistic concurrency.",
              "n": 8, "line": [7]},
         ]},
        {"part": 1, "title": "The account is one consistency boundary",
         "chips": ["`execute` passes the loaded version", "`append` compares it", "A retry on fresh state"],
         "show": ALL, "set": {"book": {"lines": ["open", "+100", "-80"], "from": 1}, "note": {"total": "20.00"}},
         "code": {"title": "Account.kt and EventStore.kt", "lines": cut("acc es",
             "val events = Account.decide(loaded.state,",
             "store.append(Codec.stream(loaded.accountId),",
             "  loaded.version, events.map(Codec::encode))",
             "} catch (e: WrongExpectedVersion) {",
             "  execute(load(command.accountId), command)",
             "val actual = version(stream)",
             "if (actual != expectedVersion) throw",
             "  WrongExpectedVersion(stream,")},
         "beats": [
             {"say": "In the code, the account is an aggregate: the code that owns one stream and enforces its rules.",
              "mark": ["book"], "notes": [["top", "the account: an aggregate", "sand"]]},
             {"say": "`execute` decides on the loaded state. Then it appends with the version that it loaded.",
              "voice": "Execute decides on the loaded state. Then it appends with the version that it loaded.",
              "mark": ["anna"], "line": [0, 1, 2], "move": [[AN, "write", 0]]},
             {"say": "The store compares that version with the version of the stream. If they differ, it throws, and it appends nothing.",
              "mark": ["book"], "line": [5, 6, 7], "move": [[BN, "kill", 0]]},
             {"say": "On a conflict, the handler loads again and decides on fresh state.",
              "mark": ["ben"], "line": [3, 4]},
             {"say": "So one version check covers each rule inside one stream. A rule across two streams has no such check.",
              "mark": ["book"], "notes": [["top", "one stream, one check", "mint"]]},
         ]},
        {"part": 1, "title": "The note is a projection that follows the notebook",
         "chips": ["CQRS: write side, read side", "Each projection has a bookmark", "Projections lag"],
         "show": ALL, "set": {"book": {"lines": ["open", "+100", "-80"], "from": 1}, "note": {"total": "100"}},
         "code": {"title": "Projections.kt", "lines": cut("pr",
             "override fun apply(position: Long,",
             "  event: AccountEvent) {",
             "  if (event is MoneyWithdrawn &&",
             "    event.amountMinor >= thresholdMinor) {",
             "    rows += Row(position, event.accountId,",
             "      event.amountMinor)")},
         "beats": [
             {"say": "The notebook is a poor place for questions, such as each account below zero. So the shop keeps notes for the questions.",
              "mark": ["note"]},
             {"say": "In the code, each note is a projection, or read model. It reads each event in order and keeps the shape that readers need.",
              "mark": ["note"], "set": {"note": {"total": "20.00", "fresh": True}}, "move": [[NB, "req", 0]],
              "notes": [["right", "the note: a projection", "sand"]]},
             {"say": "The fraud team gets a list of large withdrawals. In the lab, that projection keeps each withdrawal above a limit.",
              "mark": ["note"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "CQRS splits the side that changes data from the side that answers questions.",
              "voice": "C Q R S splits the side that changes data from the side that answers questions.",
              "mark": ["book", "note"]},
             {"say": "A projection is a follower: it keeps a bookmark, it can get an event two times, and it lags. So what if the note is wrong?",
              "mark": ["note"], "notes": [["right", "a follower that lags", "plain"]]},
         ]},
        # ================= part 3: replay rebuilds; snapshots keep it fast
        {"part": 2, "title": "Spill the note, add up the notebook",
         "chips": ["Rebuild from position 0", "The same events, the same note", "Side effects run again"],
         "show": ALL, "set": {"book": BOOK6, "note": {"total": "20.00"}},
         "code": {"title": "Projections.kt", "lines": cut("pr",
             "fun <P : Projection> rebuild(",
             "  store: EventStore, projection: P): P {",
             "  for (stored in store.readAll())",
             "    projection.apply(stored.position,",
             "      Codec.decode(Upcaster.upcast(stored)))")},
         "beats": [
             {"say": "Coffee spills on the note. The owner throws it away and adds up the notebook again from line 1.",
              "voice": "Coffee spills on the note. The owner throws it away and adds up the notebook again from line one.",
              "mark": ["note"], "set": {"note": {"total": "20.00", "fresh": True}}, "move": [[NB, "heavy", 0]]},
             {"say": "In the code, you delete a projection and rebuild it from position 0. Do it, for example, when the statement rounded fees wrong.",
              "voice": "In the code, you delete a projection and rebuild it from position zero. Do it, for example, when the statement rounded fees wrong.",
              "mark": ["note"], "line": [0, 1, 2, 3, 4], "move": [[NB, "heavy", 0]]},
             {"say": "A new question needs no migration. The fraud team writes a projection and runs it over the full history.",
              "mark": ["book"]},
             {"say": "A rebuild is safe only if the same events in the same order give the same note. So put an exchange rate into the event.",
              "mark": ["note"], "notes": [["right", "same events, same note", "mint"]]},
             {"say": "A projection that sends an email sends it again on each replay, so keep side effects out. But how long does a replay take?",
              "mark": ["note"], "notes": [["right", "no emails in a replay", "danger"]]},
         ]},
        {"part": 2, "title": "A photo of the totals keeps loads fast",
         "chips": ["200,000 events: 5.3 to 5.9 ms", "From a snapshot: 0.020 to 0.023 ms", "A snapshot is a cache"],
         "show": ALL, "set": {"book": BOOK6, "note": {"total": "20.00"}},
         "code": {"title": "RebuildDemo, test Mac", "lines": cut("box3 run_r03_rebuild",
             "load acct-merchant-7 (200,000 events)",
             "  ... from scratch:          5.295 ms",
             "load it from a snapshot at v199900",
             "  ... + 100 events:             0.022 ms",
             "rebuild two read models from 2,000,000",
             "  ... events:               389.4 ms",
             "  (222,293 large withdrawals found)")},
         "beats": [
             {"say": "A replay costs time in proportion to the log. One busy account has 200,000 events.",
              "voice": "A replay costs time in proportion to the log. One busy account has two hundred thousand events.",
              "mark": ["book"], "line": [0]},
             {"say": "In three runs, the fold of that account took 5.3 to 5.9 milliseconds.",
              "voice": "In three runs, the fold of that account took five point three to five point nine milliseconds.",
              "mark": ["book"], "line": [1], "move": [[NB, "heavy", 0]]},
             {"say": "A rebuild of two read models from 2,000,000 events took 389 to 419 milliseconds. It found 222,293 large withdrawals.",
              "voice": "A rebuild of two read models from two million events took three hundred eighty-nine to four hundred nineteen milliseconds. It found about two hundred twenty-two thousand large withdrawals.",
              "mark": ["note"], "line": [4, 5, 6]},
             {"say": "Now a photo of the totals at line 199,900. Make a guess: how fast is a load from the photo plus 100 lines?",
              "voice": "Now a photo of the totals at line one hundred ninety-nine thousand nine hundred. Make a guess: how fast is a load from the photo plus one hundred lines?",
              "mark": ["photo"], "move": [[PB, "req", 0]], "notes": [["left", "the photo: a snapshot", "sand"]]},
             {"say": "It took 0.020 to 0.023 milliseconds. In the code, the photo is a snapshot: a cache that you rebuild when the fold changes.",
              "voice": "It took about two hundredths of a millisecond. In the code, the photo is a snapshot: a cache that you rebuild when the fold changes.",
              "mark": ["photo"], "line": [2, 3], "notes": [["left", "0.020 to 0.023 ms", "mint"]]},
         ]},
        {"part": 2, "title": "Never compact a topic of events",
         "chips": ["Compaction keeps the last record", "An event has only the change", "Full balances compact well"],
         "show": ALL, "set": {"book": BOOK6, "note": {"total": "20.00"}},
         "code": {"title": "Projections.kt", "lines": cut("pr",
             "fun balanceRecords(",
             "  val after = Account.evolve(",
             "    state[e.accountId] ?: AccountState(), e)",
             "  e.accountId to after.balanceMinor",
             "  // the full balance, not the change")},
         "beats": [
             {"say": "Kafka can keep events, but do not compact an event topic. Compaction keeps only the last record for each key.",
              "mark": ["book"]},
             {"say": "An event carries only the change. In the lab test, compaction kept `MoneyWithdrawn -50.00` for `acct-17`, and no earlier line.",
              "voice": "An event carries only the change. In the lab test, compaction kept money withdrawn minus fifty for account one seven, and no earlier line.",
              "mark": ["book"], "set": {"book": {"lines": [{"t": "open", "k": "gone"}, {"t": "+100", "k": "gone"}, {"t": "-30", "k": "gone"},
                                                           {"t": "-45", "k": "gone"}, {"t": "+45", "k": "gone"}, "-50"], "from": 1}},
              "notes": [["top", "five lines gone", "danger"]]},
             {"say": "A record with the full balance is different. The last one says it all, so a compacted topic of balances keeps each account whole.",
              "mark": ["note"], "line": [0, 1, 2, 3, 4]},
             {"say": "Events stay forever. So can the code of next year read the lines of last year?",
              "mark": ["book"]},
         ]},
        # ================= part 4: events outlive the code
        {"part": 3, "title": "Last year's line breaks today's strict reader",
         "chips": ["Schema 1: `amount` in euros", "Schema 2: `amountMinor` in cents", "The strict reader fails"],
         "show": ALL, "set": {"book": {"lines": ["80.00", "1250"], "from": 1}, "note": {"total": "20.00"}},
         "code": {"title": "UpcastDemo, test Mac", "lines": cut("box4",
             "position 1, schema 1: strict reader fails:",
             "  position 1: no field amountMinor",
             "position 2, schema 2: strict reader 1250",
             "tolerant reader:        [8000, 1250]",
             "upcast, then strict:    [8000, 1250]",
             "stored event 1 is still Stored(...",
             "  ... schemaVersion=1, ...",
             "  data={accountId=acct-17, amount=80.00})")},
         "beats": [
             {"say": "A table changes in place with an ALTER. An event log cannot, so the code of next year reads the events of last year.",
              "voice": "A table changes in place with an alter. An event log cannot, so the code of next year reads the events of last year.",
              "mark": ["book"]},
             {"say": "Last year, a withdrawal said `amount`, euros as text: 80.00. Now the code wants `amountMinor` in cents, and a currency.",
              "voice": "Last year, a withdrawal said amount, euros as text: eighty. Now the code wants amount minor in cents, and a currency.",
              "mark": ["book"], "set": {"book": {"lines": [{"t": "80.00", "k": "red"}, "1250"], "from": 1}}},
             {"say": "Make a guess: what does the strict reader of the new shape do with the old line?",
              "mark": ["note"]},
             {"say": "It fails: there is no field for the amount in cents. The reader cannot read the old line.",
              "mark": ["note"], "set": {"note": {"total": "?", "bad": True}}, "line": [0, 1, 2], "move": [[NB, "poison", 0]],
              "notes": [["right", "no field amountMinor", "danger"]]},
             {"say": "A tolerant reader, with a fallback for the old field, read 8000 and 1250. An upcaster gave the same, and the stored line stayed at schema 1.",
              "voice": "A tolerant reader, with a fallback for the old field, read eight thousand and one thousand two hundred fifty. An upcaster gave the same, and the stored line stayed at schema one.",
              "mark": ["note"], "set": {"note": {"total": "20.00", "fresh": True}}, "line": [3, 4, 5, 6, 7], "move": [[NB, "req", 0]]},
         ]},
        {"part": 3, "title": "An upcaster reads each old line into today's shape",
         "chips": ["Tolerant reader, upcaster, copy", "The stored event never changes", "Old types keep their sense"],
         "show": ALL, "set": {"book": {"lines": ["80.00", "1250"], "from": 1}, "note": {"total": "20.00"}},
         "code": {"title": "Account.kt, Upcaster", "lines": cut("acc",
             "if (e.type != \"MoneyWithdrawn\" ||",
             "    e.schemaVersion != 1) return e",
             "val cents = java.math.BigDecimal(",
             "  e.data.getValue(\"amount\"))",
             "  .movePointRight(2).longValueExact()",
             "return e.copy(",
             "  schemaVersion = 2,")},
         "beats": [
             {"say": "An upcaster is a function that turns each old event into the current shape when the code reads it.",
              "mark": ["book"], "line": [0, 1], "notes": [["top", "an upcaster: read, then convert", "sand"]]},
             {"say": "Here it turns 80.00 euros into 8000 cents with a big decimal, never a double. Then it sets schema 2.",
              "voice": "Here it turns eighty euros into eight thousand cents with a big decimal, never a double. Then it sets schema two.",
              "mark": ["note"], "line": [2, 3, 4, 5, 6], "move": [[NB, "req", 0]]},
             {"say": "A tolerant reader costs fallback code in each reader. An upcaster costs a chain of functions on each read, forever.",
              "mark": ["book"]},
             {"say": "Copy and replace writes a new stream in the new shape. Use it only when an event was wrong, because it rewrites history.",
              "mark": ["book"]},
             {"say": "Never give an old event type a new sense. A reader then reads the new sense into old facts, and no error shows it.",
              "mark": ["book"], "notes": [["top", "old types keep their sense", "danger"]]},
         ]},
        # ================= part 5: event stores, and where it hurts
        {"part": 4, "title": "A unique key keeps line 3 for one",
         "chips": ["`UNIQUE (stream_id, version)`", "The second INSERT fails", "Ben reloads and decides"],
         "show": ALL, "set": {"book": TWO, "note": {"total": "100"}},
         "code": {"title": "psql, test Mac", "lines": cut("box5",
             "  UNIQUE (stream_id, version)",
             "INSERT 0 1",
             "ERROR:  duplicate key value violates unique",
             "  ... constraint",
             "DETAIL:  Key (stream_id, version)=",
             "  ...(account-acct-17, 3) already exists.",
             "       3 | MoneyWithdrawn | {\"by\": \"A\", ...")},
         "beats": [
             {"say": "Where do you keep the notebook? You need no special software.",
              "mark": ["book"]},
             {"say": "A PostgreSQL table with a unique key on the stream and the version is the rule of line 3.",
              "voice": "A Postgres table with a unique key on the stream and the version is the rule of line three.",
              "mark": ["book"], "line": [0], "notes": [["top", "a unique key: the rule", "mint"]]},
             {"say": "Anna and Ben both insert version 3. The first insert went in.",
              "voice": "Anna and Ben both insert version three. The first insert went in.",
              "mark": ["anna"], "line": [1], "set": {"book": {"lines": ["open", "+100", "-80"], "from": 1}},
              "move": [[AN, "write", 0]]},
             {"say": "The second insert failed with a duplicate key error. Ben reloads version 3 and decides again.",
              "voice": "The second insert failed with a duplicate key error. Ben reloads version three and decides again.",
              "mark": ["ben"], "line": [2, 3, 4, 5], "set": {"book": {"lines": ["open", "+100", "-80"], "from": 1}},
              "move": [[BN, "kill", 0]]},
             {"say": "The stream keeps only the line of Anna. The first two lessons on change capture show how to publish such rows to Kafka.",
              "mark": ["book"], "line": [6], "set": {"book": {"lines": ["open", "+100", "-80"], "from": 1}}},
         ]},
        {"part": 4, "title": "Kafka carries events; a versioned store keeps them",
         "chips": ["`send()` has no expected version", "Rules across streams", "A saga, or a DCB"],
         "show": ALL, "set": {"book": {"lines": ["open", "+100", "-80"], "from": 1}, "note": {"total": "20.00"}},
         "beats": [
             {"say": "Kafka is good at the delivery of events to other programs, and weak as the store of an account.",
              "mark": ["book"]},
             {"say": "Its producer appends with `send()`, which takes no expected version. So two handlers can both append.",
              "voice": "Its producer appends with send, which takes no expected version. So two handlers can both append.",
              "mark": ["anna", "ben"], "move": [[AN, "write", 0], [BN, "write", 200]], "notes": [["top", "send has no version", "danger"]]},
             {"say": "Keep the events in a store with the check, and publish them with the outbox or change data capture.",
              "mark": ["book"], "notes": [["top", "store, then publish", "mint"]]},
             {"say": "A rule across streams has no version to check. A shop that refunds at most 10,000.00 a day spans many accounts.",
              "voice": "A rule across streams has no version to check. A shop that refunds at most ten thousand a day spans many accounts.",
              "mark": ["book"]},
             {"say": "The usual answer is a saga of local steps. A newer answer, which we did not run, is the dynamic consistency boundary: the append checks a query over tags.",
              "mark": ["book"], "notes": [["top", "DCB: not measured", "plain"]]},
         ]},
        {"part": 4, "title": "Most of a shop needs no notebook",
         "chips": ["Ledgers, wallets, bookings", "A projection for each question", "Versioning that never ends"],
         "show": ALL, "set": {"book": BOOK6, "note": {"total": "20.00"}},
         "beats": [
             {"say": "Use event sourcing where the history is the product: a ledger, a wallet, a booking system.",
              "mark": ["book"], "notes": [["top", "where history is the product", "mint"]]},
             {"say": "A shop profile that people fill in and edit gets ceremony that nobody uses.",
              "mark": ["mira"]},
             {"say": "Each new question needs a projection before anyone can query it. And events stay readable forever, so the versioning never ends.",
              "mark": ["note"]},
             {"say": "A notebook cannot forget, so the deletion of personal data needs a design from the first day.",
              "mark": ["book"], "notes": [["top", "personal data: plan it", "danger"]]},
             {"say": "Martin Fowler writes that CQRS belongs only on specific parts of a system.",
              "voice": "Martin Fowler writes that C Q R S belongs only on specific parts of a system.",
              "mark": ["note"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "15 tests fail, then pass", "psql needs Docker"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest box1 box5",
             "cd labs",
             "./gradlew :kafka:test --tests 'sfz.stream.l03.*'",
             "15 tests completed, 15 failed",
             "kafka/src/main/kotlin/sfz/stream/l03/Account.kt",
             "kafka/src/main/kotlin/sfz/stream/l03/Projections.kt",
             "./gradlew :kafka:test --tests 'sfz.stream.l03.*'",
             "... the second handler's append is refused() PASSED",
             "... rebuilding twice gives the same read model() PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :kafka:demo -Pmain=sfz.stream.l03.demo.",
             "  LedgerDemoKt",
             "docker compose -f env/postgres.yml up -d --wait")}},
         "beats": [
             {"say": "Now do it on your own computer: the lab tests need no Docker. From the `labs` folder, run them with Gradle.",
              "voice": "Now do it on your own computer: the lab tests need no Docker. From the labs folder, run them with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 15 tests failed at first.",
              "voice": "On the test Mac, all fifteen tests failed at first.",
              "line": [2]},
             {"say": "Write `evolve`, `decide`, `load`, `execute` and the upcaster in `Account.kt`. Then write the two projections in `Projections.kt`.",
              "voice": "Write evolve, decide, load, execute and the upcaster in account dot K T. Then write the two projections in projections dot K T.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all 15 tests passed in 2 seconds.",
              "voice": "Run the tests again. With the reference answer, all fifteen tests passed in two seconds.",
              "line": [5, 6, 7, 8]},
             {"say": "The four demos run with the demo task of Gradle. The psql box needs PostgreSQL in Docker.",
              "voice": "The four demos run with the demo task of Gradle. The P S Q L box needs Postgres in Docker.",
              "line": [9, 10, 11]},
         ]},
        {"part": 4, "title": "Mira calls again, and the lines answer",
         "chips": ["The log is the truth", "Notes come from the log", "An append with no version"],
         "show": ALL, "set": {"book": BOOK6, "note": {"total": "20.00"}},
         "beats": [
             {"say": "Mira calls the help line again. This time the help line reads her six lines: a transfer of 50.00 after a card payment and its refund.",
              "voice": "Mira calls the help line again. This time the help line reads her six lines: a transfer of fifty after a card payment and its refund.",
              "mark": ["mira"], "set": {"book": dict(BOOK6, finger=5)}, "move": [[NB, "req", 0], [NM, "req", 600]],
              "notes": [["top", "six lines answer why", "mint"]]},
             {"say": "The notebook is the truth. The note, the statement and the fraud list all come from it, and each one can be rebuilt.",
              "mark": ["book"]},
             {"say": "In your code, find the append call of each event store. Check that it passes the version that the handler loaded.",
              "mark": ["anna", "ben"], "notes": [["top", "each append passes a version?", "sand"]]},
             {"say": "Also look for a table with an audit trigger or a history table. That is a notebook made by hand.",
              "mark": ["book"]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "during", "something", "decoding", "rebuilding", "sourcing", "booking", "versioning"}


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
    out = ROOT / "content/story/stream-03.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
