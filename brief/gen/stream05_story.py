#!/usr/bin/env python3
"""The story video of stream-05, "Kafka Streams: tables, state and windows": writes content/story/stream-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/stream05_stage.py): the same coffee shop, the
same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop at the rush. The whiteboard by the till holds a tab for each regular, and each tab is money. The notebook by the door holds each new total.
- The people: Anna adds each payment to its tab (a task). Ben keeps a second board (a standby, then a second task).
- The stake: the board is the only copy of each tab. Somebody can wipe it, a restart can count payments twice, and a stolen card needs a fast alarm.
- Steps 1 to 3 (part 1): four payments fold into two tabs; KStream and KTable; groupByKey, aggregate, toStream; the output of BalanceDemo: four updates, two rows.
- Steps 4 to 7 (part 2): the RocksDB store on the local disk and the changelog topic; the disk dies; a sequence diagram of the restore before the payments; run 2 restored 1,000 records for 10 tabs; the active segment; Ben as a standby.
- Steps 8 to 10 (part 3): one task for each input partition; groupBy on a new key sends each payment through a topic; the topology with two sub-topologies and balances-repartition; GlobalKTable.
- Steps 11 to 13 (part 4): more than three debits in one minute; stream time, the largest timestamp of the task; debit 6 counts inside the grace, a debit of another account closes the window, debit 8 goes in the bin; the output of WindowDemo; suppress is too late for an alarm.
- Steps 14 to 16 (part 5): a mark each 30 seconds and a restore with the last seconds count twice (KIP-129); exactly_once_v2 commits the tab, the notebook line and the mark in one transaction (a sequence diagram); offsets 0 to 1001 and the transactional ids; the limits.
- Step 17: how to do it on your computer: the lab tests, the two files, the demos.
- Step 18: the return.
- The first fix that fails: copy a wiped board back from the notebook and read on from the last mark. The copy is slow (1,000 lines for 10 tabs), and with a mark only each 30 seconds the lost seconds count twice.
- The turn: key each payment by the tab that it adds to, close a window by the newest stamp that Anna saw, and commit the tab, the notebook line and the mark together.
- The real thing: BalanceTopology, FraudRule, the output of BalanceDemo, RestoreDemo and WindowDemo, the topology description, in code panels.
- The cost or the limit: a restore reads each line of a young changelog; a new key costs one more write and read; a quiet task never closes its last windows; exactly-once covers only what the program writes to Kafka, so a call to a bank can still run twice.
- The return: the next morning the board is wiped again, and each tab comes back with no double count. In your code, look for a HashMap that a consumer fills from a topic, for the topics that end in -changelog and -repartition, and for exactly_once_v2 with read_committed.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from stream05_stage import STAGE, A_B, A_N, T_A, A_R   # noqa: E402
from flat import seq                                   # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/stream-05"
LESSON = json.loads((ROOT / "content/lessons/stream-05.json").read_text())


def _box(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    a = c.get("alt", {}) or {}
    return "\n".join([c.get("src", ""), c.get("run", ""), a.get("src", ""), a.get("run", ""), t.get("expect", ""),
                      *[x.replace("`", "") for x in t.get("steps", [])]])


SRC = {
    "bal": (LAB / "solution/kotlin/sfz/stream/l05/BalanceTopology.kt").read_text(),
    "fraud": (LAB / "solution/java/sfz/stream/l05/FraudRule.java").read_text(),
    "bdemo": (LAB / "demo/kotlin/sfz/stream/l05/demo/BalanceDemo.kt").read_text(),
    "rdemo": (LAB / "demo/kotlin/sfz/stream/l05/demo/RestoreDemo.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/stream/l05/BalanceTopologyTest.kt").read_text()
            + (LAB / "test/kotlin/sfz/stream/l05/FraudRuleTest.kt").read_text(),
    "box0": _box(0), "box1": _box(1), "box2": _box(2), "box3": _box(3), "box4": _box(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`.
    A "..." in the middle cuts out a piece: the parts are in one line of one source, in order."""
    keys = where.split()

    def found(parts, text):
        for row in text.splitlines():
            at = 0
            for p in parts:
                at = row.find(p, at)
                if at < 0:
                    break
                at += len(p)
            else:
                return True
        return False

    for l in lines:
        parts = [p.strip() for p in l.strip().split("...") if p.strip()]
        if parts and not any(found(parts, SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BASE = ["anna", "board", "book", "till"]
EMPTY = ["", "", "", ""]
TWO = ["1 75.00", "2 50.00", "", ""]
TEN = ["0 -3000", "1 -1000", "", ""]
START = {"board": {"rows": TWO, "torn": False}, "book": {"rows": 5, "fresh": False}}
HIDE_R = {A_R: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the timer of the commit interval, next to the till
things["timer"] = {"kind": "Stopwatch", "at": [-8, -11], "phone": None, "name": "Commit timer", "opts": {"value": 0.5}}

SEQ_RESTORE = seq(["Notebook", "Anna", "Board", "Till"], [
    {"from": "Anna", "to": "Notebook", "label": "read from the start"},
    {"from": "Notebook", "to": "Anna", "label": "each line", "kind": "reply"},
    {"from": "Anna", "to": "Board", "label": "put each total"},
    {"from": "Anna", "to": "Till", "label": "read from the last mark"},
    {"from": "Till", "to": "Anna", "label": "the next payment", "kind": "reply"},
    {"from": "Anna", "to": "Board", "label": "add it to its tab"},
], label="The restore: the task reads the changelog into a new store, then reads payments from its committed offset")

SEQ_EOS = seq(["Till", "Anna", "Board", "Notebook"], [
    {"from": "Till", "to": "Anna", "label": "payment"},
    {"from": "Anna", "to": "Board", "label": "change the tab"},
    {"from": "Anna", "to": "Notebook", "label": "new total (open)"},
    {"from": "Anna", "to": "Till", "label": "the new mark (open)"},
    {"from": "Anna", "to": "Notebook", "label": "COMMIT marker"},
    {"from": "Anna", "to": "Anna", "label": "crash: abort"},
], label="exactly_once_v2: the changelog write, the output and the offsets commit in one transaction")

STORY = {
    "slug": "stream-05", "lesson": "stream-05", "section": 0,
    "title": "One board of tabs, one notebook: tables, state and windows in Kafka Streams",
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
        # ================= part 1: a table is a stream folded by key
        {"part": 0, "title": "Each tab on the whiteboard is money",
         "chips": ["Topic `payments`: key and amount", "`acct-1` with 10000 is 100.00 in", "One board, one copy"],
         "show": BASE, "set": {"board": {"rows": EMPTY}, "book": {"rows": 0, "fresh": False}}, "links": dict(HIDE_R, **{A_N: "hide"}),
         "beats": [
             {"say": "It is the rush at your coffee shop. The whiteboard by the till holds a tab for each regular.",
              "mark": ["board"], "notes": [["top", "the whiteboard: the tabs", "sand"]]},
             {"say": "Each tab is money, so each one must be right. Anna adds each payment to its tab.",
              "mark": ["anna"], "notes": [["top", "Anna: adds each payment", "sand"]]},
             {"say": "In the code, the till is the topic `payments`. The key is the account, and the value is the amount in cents.",
              "voice": "In the code, the till is the topic payments. The key is the account, and the value is the amount in cents.",
              "mark": ["till"], "move": [[T_A, "req", 0]], "notes": [["left", "key: account, value: cents", "plain"]]},
             {"say": "So `acct-1` with 10000 is a payment in of 100.00. `acct-1` with -3000 is a debit of 30.00.",
              "voice": "So account one with ten thousand is a payment in of one hundred. Account one with minus three thousand is a debit of thirty.",
              "mark": ["till"], "notes": [["left", "acct-1, 10000: 100.00 in", "plain"]]},
             {"say": "The board is the only copy of each tab. Make a guess: what can go wrong with one copy of money?",
              "mark": ["board"], "notes": [["top", "one copy of the money", "danger"]]},
         ]},
        {"part": 0, "title": "Four payments fold into two tabs",
         "chips": ["`groupByKey()`, then `aggregate(...)`", "A `KStream` in, a `KTable` out", "A table keeps one value per key"],
         "show": BASE, "set": {"board": {"rows": EMPTY}, "book": {"rows": 0, "fresh": False}}, "links": dict(HIDE_R, **{A_N: "hide"}),
         "code": {"title": "BalanceTopology.kt", "lines": cut("bal",
             "builder.stream(PAYMENTS, ...)",
             "  .groupByKey(...)",
             "  .aggregate(",
             "    { 0L },",
             "    { _, amount, balance ->",
             "      balance + amount },",
             "val updates = balances.toStream()",
             "updates.to(BALANCES, ...)")},
         "beats": [
             {"say": "Four payments come in for two accounts. Anna adds each one to its tab.",
              "mark": ["anna"], "set": {"board": {"rows": TWO}},
              "move": [[T_A, "req", 0], [T_A, "req", 500], [T_A, "req", 1000], [T_A, "req", 1500],
                       [A_B, "write", 400], [A_B, "write", 900], [A_B, "write", 1400], [A_B, "write", 1900]],
              "notes": [["left", "four payments, two accounts", "plain"]]},
             {"say": "Kafka Streams is a library inside your own program. It reads the input topics, runs your steps and writes the output topics.",
              "mark": ["anna"], "line": [0], "notes": [["top", "Kafka Streams: a library", "plain"]]},
             {"say": "A `KStream` is a stream of events: two records of `acct-1` are two payments.",
              "voice": "A K stream is a stream of events: two records of account one are two payments.",
              "mark": ["till"], "line": [0]},
             {"say": "A `KTable` is a table: each record replaces the value before it. In the code, the board is a `KTable`.",
              "voice": "A K table is a table: each record replaces the value before it. In the code, the board is a K table.",
              "mark": ["board"], "notes": [["right", "the board: a KTable", "sand"]]},
             {"say": "`groupByKey` collects the records of each account. `aggregate` starts each tab at zero and adds each payment.",
              "voice": "Group by key collects the records of each account. Aggregate starts each tab at zero and adds each payment.",
              "mark": ["board"], "line": [1, 2, 3, 4, 5]},
             {"say": "Then `toStream` turns each change of the table into a record again, for the topic `balances`.",
              "voice": "Then to stream turns each change of the table into a record again, for the topic balances.",
              "mark": ["board"], "line": [6, 7], "move": [[A_B, "write", 0]]},
         ]},
        {"part": 0, "title": "Four payments give four updates and two rows",
         "chips": ["`TopologyTestDriver`, no broker", "4 updates, 2 rows in the store", "With the cache on, updates can merge"],
         "flat": {"code": {"title": "Output of BalanceDemo", "lines": cut("box0 run_balance_kt",
             "payment acct-1  +100.00  ->  balances: acct-1 = 100.00",
             "payment acct-2   +50.00  ->  balances: acct-2 = 50.00",
             "payment acct-1   -30.00  ->  balances: acct-1 = 70.00",
             "payment acct-1    +5.00  ->  balances: acct-1 = 75.00",
             "changelog topic balance-demo-balances-changelog: ...",
             "store 'balances': acct-1=75.00, acct-2=50.00")}},
         "beats": [
             {"say": "Make a guess. Four payments go in: how many records come out, and how many rows stay in the store?",
              "line": []},
             {"say": "`BalanceDemo` runs in `TopologyTestDriver`, a test tool that runs the steps with no broker.",
              "voice": "Balance demo runs in topology test driver, a test tool that runs the steps with no broker.",
              "line": [0]},
             {"say": "Four payments gave four records on `balances`, one for each change.",
              "voice": "Four payments gave four records on balances, one for each change.",
              "line": [0, 1, 2, 3]},
             {"say": "The store held two rows: `acct-1` at 75.00 and `acct-2` at 50.00.",
              "voice": "The store held two rows: account one at seventy-five and account two at fifty.",
              "line": [5]},
             {"say": "A table is a log folded down to one value per key. The changes of a table are a log again.",
              "line": [3, 5]},
             {"say": "The demo turns the record cache off. With the cache on, Kafka Streams can merge two updates of one key.",
              "line": [4]},
         ]},
        # ================= part 2: the store is local, the changelog is not
        {"part": 1, "title": "Before each change, Anna writes the notebook",
         "chips": ["A RocksDB store under `state.dir`", "`<application.id>-<store>-changelog`", "`cleanup.policy=compact`"],
         "show": BASE, "set": dict(START, book={"rows": 4, "fresh": False}), "links": HIDE_R,
         "code": {"title": "RestoreDemo.kt", "lines": cut("rdemo",
             "StreamsConfig.APPLICATION_ID_CONFIG ...",
             "StreamsConfig.STATE_DIR_CONFIG ...",
             "// where RocksDB keeps the store ...",
             "val changelog =",
             "  \"$appId-balances-changelog\"")},
         "beats": [
             {"say": "So Anna adds a second copy. Before she changes a tab, she writes the new total in the notebook by the door.",
              "mark": ["book"], "set": {"book": {"rows": 5, "fresh": True}},
              "move": [[A_B, "write", 0], [A_N, "write", 300]], "notes": [["top", "the notebook: the changelog", "sand"]]},
             {"say": "In the code, the board is a state store on the local disk of your service. It is RocksDB unless you choose another one.",
              "voice": "In the code, the board is a state store on the local disk of your service. It is Rocks D B unless you choose another one.",
              "mark": ["board"], "line": [1, 2]},
             {"say": "RocksDB is a key-value database that runs as a library inside your process. It keeps its files under the folder of `state.dir`.",
              "voice": "Rocks D B is a key-value database that runs as a library inside your process. It keeps its files under the folder of state dir.",
              "mark": ["board"], "line": [1, 2], "notes": [["right", "RocksDB on local disk", "plain"]]},
             {"say": "The notebook is a changelog topic in Kafka. Its name is the application id, the store name and the word changelog.",
              "voice": "The notebook is a changelog topic in Kafka. Its name is the application I D, the store name and the word changelog.",
              "mark": ["book"], "line": [0, 3, 4]},
             {"say": "Kafka Streams creates the changelog with compaction, and the demo read that setting back from the broker.",
              "mark": ["book"], "notes": [["left", "cleanup.policy=compact", "plain"]]},
         ]},
        {"part": 1, "title": "A wiped board comes back from the notebook",
         "chips": ["Restore first, then read payments", "From the last committed offset", "A lost disk costs time"],
         "flat": {"svg": SEQ_RESTORE},
         "beats": [
             {"say": "Then the disk dies, and the board is wiped. Anna finds no local store.",
              "n": 0, "hi": ["p:Board"]},
             {"say": "So she reads the notebook from the start, and she puts each total on a new board.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "Only then does she read the till again, from her last mark. In the code, the mark is the committed offset.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Then the next payment goes on its tab, as before. The Kafka docs give this order in the page on the Streams architecture.",
              "n": 6, "hi": ["m5"]},
             {"say": "A lost disk costs time, not data. The notebook holds ten tabs, so how many lines does Anna read?",
              "n": 6, "hi": ["p:Notebook"]},
         ]},
        {"part": 1, "title": "What run 2 read from the notebook",
         "chips": ["1,000 payments for 10 accounts", "Run 2 read the full changelog", "The restore grows with the log"],
         "flat": {"code": {"title": "Output of RestoreDemo", "lines": cut("box1 run_restore_kt",
             "run 1: restored 0 records",
             "run 1: 10 accounts in the store, acct-0 = -3000 cents, ...",
             "changelog topic ... has cleanup.policy=compact",
             "local store: .../0_0/rocksdb/balances, 10 files",
             "deleted build/streams-state/balance-87011: ...",
             "run 2: restoring store 'balances' from ...",
             "... offsets 0 to 1000",
             "run 2: restored 1000 records",
             "run 2: 10 accounts in the store, acct-0 = -3000 cents, ...")}},
         "beats": [
             {"say": "The demo `RestoreDemo` runs on a real broker. Run one folds one thousand payments for ten accounts, and stops.",
              "voice": "The demo, restore demo, runs on a real broker. Run one folds one thousand payments for ten accounts, and stops.",
              "line": [0, 1]},
             {"say": "Then the demo deletes the local folder, as a dead disk does.",
              "line": [3, 4]},
             {"say": "Run two restored one thousand records, not ten. The balances came back the same: `acct-0` at minus three thousand cents.",
              "voice": "Run two restored one thousand records, not ten. The balances came back the same: account zero at minus three thousand cents.",
              "line": [6, 7, 8]},
             {"say": "Why one thousand? Compaction keeps the last value of each key, but Kafka never compacts the active segment.",
              "line": [2]},
             {"say": "This changelog is young, so each update is still in its active segment. The restore time grows with the changelog.",
              "line": [5, 6]},
         ]},
        {"part": 1, "title": "Ben keeps a warm copy of the board",
         "chips": ["`num.standby.replicas`", "The default is 0", "n standbys need n + 1 instances"],
         "show": BASE + ["ben"], "set": dict(START, ben={"sign": "standby"}),
         "beats": [
             {"say": "So you give Anna a helper. Ben keeps a second board, and he copies each new line of the notebook all the time.",
              "mark": ["ben"], "move": [[A_R, "write", 0], [A_R, "write", 700]], "notes": [["right", "Ben: a standby", "sand"]]},
             {"say": "If the disk of Anna dies, Ben already has a warm copy. Nobody waits for one thousand lines.",
              "mark": ["ben"]},
             {"say": "In the code, Ben is a standby task on another instance. The setting `num.standby.replicas` asks for it.",
              "voice": "In the code, Ben is a standby task on another instance. The setting num standby replicas asks for it.",
              "mark": ["ben"], "notes": [["top", "num.standby.replicas", "plain"]]},
             {"say": "The default is zero. And each standby needs one more instance of your program.",
              "mark": ["ben"], "notes": [["right", "default: 0", "danger"]]},
             {"say": "Then the rush grows past one board. What if Ben takes half of the tabs?",
              "mark": ["anna", "ben"]},
         ]},
        # ================= part 3: key the input by what you add up
        {"part": 2, "title": "One task for each input partition",
         "chips": ["Tasks from the input partitions", "A task owns its store part", "The folder `0_0`"],
         "show": BASE + ["ben"], "set": dict(START, ben={"sign": "task 2"}),
         "beats": [
             {"say": "Now Ben keeps a second board of his own. Anna and Ben each own the tabs of one partition.",
              "mark": ["anna", "ben"], "move": [[T_A, "req", 0]], "notes": [["right", "Ben: the second task", "sand"]]},
             {"say": "In the code, each clerk is a task. Kafka Streams makes a fixed number of tasks, one for each input partition.",
              "mark": ["ben"], "notes": [["top", "one task per partition", "plain"]]},
             {"say": "A task owns its input partition, its part of each store, and the same partition of each changelog.",
              "mark": ["board"]},
             {"say": "That is the zero underscore zero in the folder of the store: the task of partition zero.",
              "mark": ["book"], "notes": [["left", "0_0: task of partition 0", "plain"]]},
             {"say": "Several instances of your program share the tasks, as a consumer group shares partitions.",
              "mark": ["anna", "ben"]},
         ]},
        {"part": 2, "title": "A new key sends each payment on a trip",
         "chips": ["`groupBy(...)` with a new key", "An internal topic in Kafka", "One more write and read"],
         "show": BASE + ["ben"], "set": dict(START, ben={"sign": "task 2"}),
         "code": {"title": "BalanceDemo.kt, the group line", "lines": cut("box2",
             "// replace .groupByKey() with this line",
             "    .groupBy({ account, _ ->",
             "      account.take(4) },",
             "      Grouped.with(Serdes.String(),",
             "        Serdes.Long()))")},
         "beats": [
             {"say": "Then the owner wants totals by the first four letters of each account. A payment of Anna can now belong to the board of Ben.",
              "mark": ["anna"], "line": [0, 1, 2]},
             {"say": "So each payment takes a trip through a topic in Kafka, to the clerk of its new key.",
              "mark": ["ben"], "line": [1, 2], "move": [[A_R, "msg", 0], [A_R, "msg", 700]],
              "notes": [["right", "a trip through a topic", "danger"]]},
             {"say": "In the code, that is `groupBy`. The docs say that it always repartitions the data.",
              "voice": "In the code, that is group by. The docs say that it always repartitions the data.",
              "mark": ["ben"], "line": [1, 2, 3, 4], "notes": [["top", "groupBy always repartitions", "plain"]]},
             {"say": "`groupByKey` keeps the key that the payments app chose, so nothing moves.",
              "voice": "Group by key keeps the key that the payments app chose, so nothing moves.",
              "mark": ["anna"], "line": [0], "notes": [["top", "groupByKey: nothing moves", "mint"]]},
         ]},
        {"part": 2, "title": "The new key adds a sub-topology and a topic",
         "chips": ["Two sub-topologies", "Topic `balances-repartition`", "One more trip through the broker"],
         "flat": {"code": {"title": "Topology after the groupBy edit", "lines": cut("run_balance_groupby box2",
             "Sub-topology: 0",
             "  Source: KSTREAM-SOURCE-0000000000 (topics: [payments])",
             "  Sink: balances-repartition-sink ...",
             "    (topic: balances-repartition)",
             "Sub-topology: 1",
             "  Source: balances-repartition-source ...",
             "  Processor: KSTREAM-AGGREGATE-0000000002 ...",
             "store 'balances': acct=125.00")}},
         "beats": [
             {"say": "With the new line, `BalanceDemo` prints its topology. Make a guess: how many parts does it have now?",
              "voice": "With the new line, balance demo prints its topology. Make a guess: how many parts does it have now?",
              "line": []},
             {"say": "Two sub-topologies. The first one reads `payments`, and it writes each record to `balances-repartition` under the new key.",
              "voice": "Two sub-topologies. The first one reads payments, and it writes each record to balances repartition under the new key.",
              "line": [0, 1, 2, 3]},
             {"say": "The second one reads that topic back, and it adds up. Each record costs one more write and one more read through the broker.",
              "line": [4, 5, 6]},
             {"say": "Each account now has the key `acct`, so the store holds one row of 125.00.",
              "voice": "Each account now has the key A C C T, so the store holds one row of one hundred twenty-five.",
              "line": [7]},
             {"say": "Key the input by what you add up. For a small table that each payment looks up, a `GlobalKTable` gives each instance all the rows.",
              "voice": "Key the input by what you add up. For a small table that each payment looks up, a global K table gives each instance all the rows.",
              "line": []},
         ]},
        # ================= part 4: stream time closes a window
        {"part": 3, "title": "Four debits in one minute raise the alarm",
         "chips": ["`ofSizeAndGrace`: 1 minute, 30 s", "Count debits per account", "More than 3 is a stolen card"],
         "show": BASE + ["tally"], "set": dict(START, tally={"total": "0", "marks": 0}), "links": HIDE_R,
         "code": {"title": "FraudRule.java", "lines": cut("fraud",
             ".filter((account, amount) -> amount < 0)",
             ".groupByKey(...)",
             ".windowedBy(TimeWindows",
             "  .ofSizeAndGrace(window, grace))",
             ".count(Materialized...as(STORE))",
             ".filter((w, count) ->",
             "  count != null && count > limit)",
             ".to(ALERTS, ...)")},
         "beats": [
             {"say": "Now Anna wants an alarm for a stolen card. A thief often uses a stolen card several times fast.",
              "mark": ["anna"]},
             {"say": "So the rule counts the debits of each account in windows of one minute. More than three debits in one window raise an alarm.",
              "mark": ["tally"], "line": [0, 2, 3, 4], "notes": [["top", "over 3 debits a minute", "plain"]]},
             {"say": "The windows sit next to each other, one for each minute, aligned to the clock. They are tumbling windows.",
              "mark": ["tally"], "line": [2, 3]},
             {"say": "Four debits of `acct-7` arrive before 10:01. Debit 4 gives count 4, and the alarm rings.",
              "voice": "Four debits of account seven arrive before one minute past ten. Debit four gives count four, and the alarm rings.",
              "mark": ["tally"], "set": {"tally": {"total": "4", "marks": 4}}, "line": [5, 6, 7],
              "move": [[T_A, "req", 0], [T_A, "req", 400], [T_A, "req", 800], [T_A, "req", 1200]],
              "notes": [["right", "ALERT 4 debits", "danger"]]},
             {"say": "But debits can arrive late. So each window waits thirty seconds after its end: the grace period.",
              "mark": ["tally"], "line": [3], "notes": [["top", "grace: 30 seconds", "plain"]]},
         ]},
        {"part": 3, "title": "A debit of another account closes the window",
         "chips": ["Stream time: the largest timestamp", "Debit 6 counts, debit 8 goes in the bin", "A quiet task never closes"],
         "show": BASE + ["tally"], "set": dict(START, tally={"total": "4", "marks": 4}), "links": HIDE_R,
         "callout": ["insight", "Rule", "Stream time belongs to the task, not to the key."],
         "beats": [
             {"say": "Anna has no wall clock for this. Her clock is the newest stamp that she saw so far.",
              "mark": ["anna"], "notes": [["top", "her clock: the newest stamp", "sand"]]},
             {"say": "In the code, her clock is stream time: the largest timestamp that the task saw.",
              "mark": ["anna"], "notes": [["top", "stream time", "plain"]]},
             {"say": "Debit 5 of `acct-3` comes at 10:01:10. Then debit 6 of `acct-7` comes late, stamped 10:00:50.",
              "voice": "Debit five of account three comes at ten seconds after one minute past ten. Then debit six of account seven comes late, stamped fifty seconds after ten.",
              "mark": ["till"], "move": [[T_A, "req", 0], [T_A, "req", 900]]},
             {"say": "Her clock is still inside the grace, so debit 6 counts. The count is 5, and a second alarm rings.",
              "voice": "Her clock is still inside the grace, so debit six counts. The count is five, and a second alarm rings.",
              "mark": ["tally"], "set": {"tally": {"total": "5", "marks": 5}}, "notes": [["left", "debit 6: count 5", "plain"]]},
             {"say": "Then debit 7 of `acct-3` moves her clock past the grace. Late debit 8 of `acct-7` goes in the bin.",
              "voice": "Then debit seven of account three moves her clock past the grace. Late debit eight of account seven goes in the bin.",
              "mark": ["bin"], "add": ["bin"], "set": {"bin": {"ticket": "8"}}, "move": [[T_A, "req", 0], [T_A, "req", 800]],
              "notes": [["right", "debit 8: dropped", "danger"]]},
         ]},
        {"part": 3, "title": "Eight debits: two late, one dropped",
         "chips": ["`WindowDemo`: eight debits", "`dropped-records-total = 1.0`", "`suppress` comes too late"],
         "flat": {"code": {"title": "Output of WindowDemo", "lines": cut("box3 run_window_kt",
             "#  account  event time  stream time  window       count",
             "4  acct-7   10:00:55    10:00:55     10:00-10:01  4  ALERT",
             "5  acct-3   10:01:10    10:01:10     10:01-10:02  1",
             "6  acct-7   10:00:50    10:01:10     10:00-10:01  5  ALERT",
             "7  acct-3   10:01:45    10:01:45     10:01-10:02  2",
             "... WARN ... Skipping record for expired window ...",
             "8  acct-7   10:00:58    10:01:45     10:00-10:01  5  dropped",
             "dropped: the window closed at 10:01:30",
             "dropped-records-total = 1.0")}},
         "beats": [
             {"say": "Here is the real run of `WindowDemo`. Debit 4 raised the first alert for the window from ten o'clock.",
              "voice": "Here is the real run of window demo. Debit four raised the first alert for the window from ten o'clock.",
              "line": [0, 1]},
             {"say": "Debit 6 came late, but stream time was only 10:01:10. It counted, with a second alert.",
              "voice": "Debit six came late, but stream time was only ten seconds after one minute past ten. It counted, with a second alert.",
              "line": [2, 3]},
             {"say": "Debit 7 of `acct-3` moved stream time past 10:01:30. So Kafka Streams dropped debit 8, and it logged a warning.",
              "voice": "Debit seven of account three moved stream time past thirty seconds after one minute past ten. So Kafka Streams dropped debit eight, and it logged a warning.",
              "line": [4, 5, 6, 7]},
             {"say": "The metric `dropped-records-total` counts it. A task that gets no records has a clock that stops, so its last windows never close.",
              "voice": "The metric dropped records total counts it. A task that gets no records has a clock that stops, so its last windows never close.",
              "line": [8]},
             {"say": "The count emits an update for each debit. `suppress` with `untilWindowCloses` emits only the final count, after the grace: too late for a stolen card.",
              "voice": "The count emits an update for each debit. Suppress, until window closes, emits only the final count after the grace, too late for a stolen card.",
              "line": [1, 3]},
         ]},
        # ================= part 5: exactly-once for a table of money
        {"part": 4, "title": "A mark each 30 seconds can count twice",
         "chips": ["`at_least_once`: commit each 30 s", "Restore holds the lost seconds", "A double count, from KIP-129"],
         "show": BASE + ["timer"], "set": START, "links": HIDE_R,
         "code": {"title": "RestoreDemo.kt", "lines": cut("rdemo",
             "StreamsConfig.PROCESSING_GUARANTEE_CONFIG to",
             "  if (eos) StreamsConfig.EXACTLY_ONCE_V2",
             "  else StreamsConfig.AT_LEAST_ONCE,")},
         "beats": [
             {"say": "Back to the board of money. By default, Anna marks her place in the till roll each thirty seconds.",
              "mark": ["timer"], "line": [2], "notes": [["left", "at_least_once: mark each 30 s", "plain"]]},
             {"say": "In the code, that is `at_least_once`, and the commit interval is thirty seconds. Each tab change reaches the notebook before the mark.",
              "voice": "In the code, that is at least once, and the commit interval is thirty seconds. Each tab change reaches the notebook before the mark.",
              "mark": ["book"], "line": [2], "move": [[A_B, "write", 0], [A_N, "write", 300]]},
             {"say": "Then Anna faints between two marks. The new board comes back from the notebook, with the tab changes of the lost seconds.",
              "mark": ["book"], "dim": ["anna"], "set": {"board": {"rows": TWO}}, "move": [[A_N, "heavy", 0, "back"]]},
             {"say": "Then she reads the same payments again from her old mark, and she adds them a second time.",
              "mark": ["board"], "set": {"board": {"torn": True}}, "move": [[T_A, "req", 0], [A_B, "write", 500]],
              "notes": [["top", "the lost seconds count twice", "danger"]]},
             {"say": "So the first fix fails: a copy from the notebook alone. The Kafka design note KIP-129 gives this risk.",
              "voice": "So the first fix fails: a copy from the notebook alone. The Kafka design note, K I P one hundred twenty-nine, gives this risk.",
              "mark": ["board"], "notes": [["top", "from the KIP, no run", "danger"]]},
         ]},
        {"part": 4, "title": "Tab, notebook line and mark commit together",
         "chips": ["`exactly_once_v2`", "A transactional producer per thread", "Commit interval: 100 ms"],
         "flat": {"svg": SEQ_EOS},
         "code": {"title": "RestoreDemo.kt", "lines": cut("rdemo",
             "StreamsConfig.PROCESSING_GUARANTEE_CONFIG to",
             "  if (eos) StreamsConfig.EXACTLY_ONCE_V2",
             "  else StreamsConfig.AT_LEAST_ONCE,")},
         "beats": [
             {"say": "So you change one setting: `processing.guarantee` to `exactly_once_v2`.",
              "voice": "So you change one setting: processing guarantee, to exactly once version two.",
              "n": 1, "hi": ["m0"], "line": [0, 1]},
             {"say": "Now each stream thread writes through a transactional producer. A payment changes the tab, and the new total goes to the notebook in an open transaction.",
              "n": 3, "hi": ["m1", "m2"], "line": [1]},
             {"say": "The new mark goes into the same transaction. Then one commit marker makes the three changes count together.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "If Anna faints before the marker, Kafka aborts the open transaction. A restore reads only committed records.",
              "n": 6, "hi": ["m5"]},
             {"say": "The commit interval drops to one hundred milliseconds. A program that reads `balances` needs `isolation.level=read_committed`.",
              "voice": "The commit interval drops to one hundred milliseconds. A program that reads balances needs the isolation level read committed.",
              "n": 6, "hi": ["m4"]},
         ]},
        {"part": 4, "title": "The balance program runs exactly-once",
         "chips": ["`RestoreDemo eos`", "One commit marker at the end", "A bank call can still run twice"],
         "flat": {"code": {"title": "RestoreDemo eos, then kafka-transactions.sh", "lines": cut("box4 run_restore_eos_1 run_txlist",
             "./gradlew :kafka:demo ...RestoreDemo -Pargs=eos",
             "run 2: restoring store 'balances' from ...",
             "... offsets 0 to 1001",
             "run 2: restored 1000 records",
             "TransactionalId ...",
             "balance-22923-805d8940-... Empty",
             "balance-22923-e91c9af4-... CompleteCommit")}},
         "beats": [
             {"say": "Run the demo again with `eos`. Make a guess: does run two read the same offsets as before?",
              "voice": "Run the demo again with E O S. Make a guess: does run two read the same offsets as before?",
              "line": [0]},
             {"say": "Run two restored the same one thousand records, but from offsets zero to one thousand one.",
              "line": [1, 2, 3]},
             {"say": "The extra offset is the commit marker of the transaction. The transactions tool showed one transactional id for each run of the program.",
              "line": [4, 5, 6]},
             {"say": "The guarantee covers what the program writes to Kafka, and nothing else. A call to a bank from inside the topology can still run twice.",
              "line": []},
             {"say": "Exactly-once also needs three brokers by default. The single broker of the lab lowers the settings of the transaction log to one.",
              "line": []},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Kafka for the tests", "13 tests fail, then pass", "Docker for RestoreDemo"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text box0 box1 box3 box4 run_l05_stub",
             "./gradlew :kafka:test --tests 'sfz.stream.l05.*'",
             "13 tests completed, 13 failed",
             "labs/kafka/src/main/kotlin/sfz/stream/l05/BalanceTopology.kt",
             "labs/kafka/src/main/java/sfz/stream/l05/FraudRule.java",
             "./gradlew :kafka:test --tests 'sfz.stream.l05.*'",
             "./gradlew :kafka:demo -Pmain=sfz.stream.l05.demo.BalanceDemo",
             "./gradlew :kafka:demo -Pmain=sfz.stream.l05.demo.WindowDemo",
             "docker compose -f env/kafka.yml up -d --wait",
             "./gradlew :kafka:demo -Pmain=sfz.stream.l05.demo.RestoreDemo",
             "docker compose -f env/kafka.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of the lab with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of the lab with Gradle.",
              "line": [0]},
             {"say": "On the test Mac, all 13 tests failed at first. They need no Kafka: each test drives your topology in the test driver.",
              "voice": "On the test Mac, all thirteen tests failed at first. They need no Kafka: each test drives your topology in the test driver.",
              "line": [1]},
             {"say": "In `BalanceTopology.kt`, build the table of balances. In `FraudRule.java`, count the debits in windows with a grace.",
              "voice": "In balance topology dot K T, build the table of balances. In fraud rule dot java, count the debits in windows with a grace.",
              "line": [2, 3]},
             {"say": "Run the tests again until all 13 pass. Then run `BalanceDemo` and `WindowDemo`.",
              "voice": "Run the tests again until all thirteen pass. Then run balance demo and window demo.",
              "line": [4, 5, 6]},
             {"say": "Last, start Kafka with Docker, run `RestoreDemo`, and stop Kafka again.",
              "voice": "Last, start Kafka with Docker, run restore demo, and stop Kafka again.",
              "line": [7, 8, 9]},
         ]},
        {"part": 4, "title": "The board is wiped, and no tab counts twice",
         "chips": ["`exactly_once_v2` and `read_committed`", "Topics `-changelog`, `-repartition`", "A `HashMap` is empty after a restart"],
         "show": BASE + ["ben"], "set": dict(START, ben={"sign": "task 2"}),
         "callout": ["warn", "Rule", "Set exactly_once_v2 for a table of money."],
         "beats": [
             {"say": "The next morning, the disk of Anna dies again, and the board is wiped.",
              "mark": ["board"], "set": {"board": {"rows": EMPTY}}},
             {"say": "Anna copies each tab back from the notebook. No payment counts twice, and the alarm for a stolen card rings on time.",
              "mark": ["book"], "set": {"board": {"rows": TWO}}, "move": [[A_N, "heavy", 0, "back"]],
              "notes": [["top", "no tab counts twice", "mint"]]},
             {"say": "In your code, look for a `HashMap` that a consumer fills from a topic. It is empty after each restart.",
              "voice": "In your code, look for a hash map that a consumer fills from a topic. It is empty after each restart.",
              "mark": ["board"]},
             {"say": "List the topics that end in `-changelog` and `-repartition`. Each one is a store or a regroup of your topology.",
              "voice": "List the topics that end in changelog and repartition. Each one is a store or a regroup of your topology.",
              "mark": ["book"]},
             {"say": "For money, check for `exactly_once_v2`, and for `read_committed` in each reader of the output.",
              "voice": "For money, check for exactly once version two, and for read committed in each reader of the output.",
              "mark": ["board"], "notes": [["top", "exactly_once_v2 for money", "mint"]]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "tumbling", "warning", "processing"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            if len(re.split(r"(?<=[.!?])\s+", bt["say"].strip())) != len(re.split(r"(?<=[.!?])\s+", t.strip())):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice have a different number of sentences")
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
    out = ROOT / "content/story/stream-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
