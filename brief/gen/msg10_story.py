#!/usr/bin/env python3
"""The story video of msg-10, "Transactions and exactly-once": writes content/story/msg-10.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/msg10_stage.py): the same back office, the same people and the same
objects, and it plays alone.

The plan:
- The place: the back office of your coffee shop. Mia copies each payment from the cafe notebook (the topic payments) into the ledger notebook (the topic ledger-entries), and moves a bookmark (the committed offset) after each batch.
- The people: Mia (copy 1 of the ledger program), Ben (copy 2), and Nina, who reads the ledger notebook and trusts only ink (a read_committed reader).
- The stake: the doorbell stops Mia after four lines, before the bookmark moves. Ben goes on from the bookmark at 0, and the ledger notebook holds 10 entries for 6 payments, so four balances are wrong.
- Steps 1 to 3 (part 1): two writes and nothing ties them (LedgerDemo: 10 entries for 6 payments); why the idempotent producer drops nothing (a new producer id); a key at each reader is a long way; one write, all or nothing, is a Kafka transaction.
- Steps 4 to 6 (part 2): the transactional.id as a desk name, the five calls in order (LedgerTransformer), the records go to the log at once and an abort only adds a mark (LedgerDemo txn: 6 for Nina, 10 for the default reader), and the seek back after an abort.
- Steps 7 to 9 (part 3): the office diary is two-phase commit inside Kafka: PREPARE_COMMIT, the markers, COMPLETE_COMMIT, no vote (a sequence diagram); __transaction_state with 50 partitions, compaction and 3 copies by default; the cost on the test Mac and the 3% of Confluent.
- Steps 10 to 12 (part 4): the page from near (TxnDemo): a marker takes an offset, the open transaction holds back f, the last stable offset of 6, and the model in TxnPartition; an open transaction holds back each careful reader until transaction.timeout.ms (60000 ms).
- Steps 13 to 15 (part 5): Mia freezes for 40 seconds and comes back as a zombie; the epoch is a fencing token (1, then 4); a sequence diagram of the fence; send, commit and abort fail; the group generation guards the offsets.
- Step 16 (part 6): the call to the bank is not pencil: an abort and a retry call the bank two times; an idempotency key, a unique row, the outbox; KIP-939 is not in kafka-clients 4.4.0; Kafka Streams exactly_once_v2 has the same edge.
- The first fix that fails: let the notebook drop a repeat. The broker drops repeats of one producer only, and Ben is a new producer, so it drops nothing. A key at each reader works, but each reader then needs its own table of keys.
- The turn: the entries and the bookmark move in pencil, and one line in the office diary turns them into ink together; Nina stops at the first pencil line; a newer badge (epoch) stops a frozen copy.
- The real thing: the output of LedgerDemo, TxnDemo and ZombieDemo, processOnce of LedgerTransformer, lastStableOffset of TxnPartition, the describe and topic output and the perf runs, in code panels.
- The cost or the limit: extra round trips for each transaction; one open transaction holds back each read_committed reader; one reader without read_committed gets the repeats back; the diary decides only what is in Kafka.
- The return: the next morning, the balances are right. In your code, look for each write that leaves Kafka (a row, a bank call, an email), for read_committed on each reader, and run kafka-transactions.sh list.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from msg10_stage import STAGE, P, lines, MIA4, TWICE, VOID4, SIX, TXN, TXN5   # noqa: E402
from flat import seq                                                       # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/msg-10"     # the measured output of the lesson run (brief/retrofit/msg-10.md)
LESSON = json.loads((ROOT / "content/lessons/msg-10.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    a = c.get("alt", {}) or {}
    return "\n".join([c.get("src", ""), c.get("run", ""), a.get("src", ""), a.get("run", ""),
                      t.get("expect", ""), t.get("expect", "").replace("`", "")])


SRC = {
    "ledger": (LAB / "demo/kotlin/sfz/msg/l10/demo/LedgerDemo.kt").read_text(),
    "lt": (LAB / "solution/java/sfz/msg/l10/LedgerTransformer.java").read_text(),
    "tp": (LAB / "solution/kotlin/sfz/msg/l10/TxnPartition.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the command of the lab, as the lesson gives it ("Run the tests from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines_):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines_:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines_)


CM, CB, MP, BP, BD, BT, PN, PR = "cm", "cb", "mp", "bp", "bd", "bt", "pn", "pr"
ALL = ["cafe", "bm", "diary", "mia", "ben", "bell", "phone", "page", "nina", "dflt"]
PENCIL4 = [P(x["t"], "pencil") for x in MIA4]
PENCIL6 = [P(x["t"], "pencil") for x in SIX]
L0 = {"ledger-0": None}
SIGN = {"mia": {"sign": "ledger-0"}, "ben": {"sign": "ledger-0"}}
OFF = {BD: "hide", BT: "hide", PN: "hide", PR: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_2PC = seq(["Ben (producer)", "Coordinator", "ledger-entries", "offsets topic"], [
    {"from": "Ben (producer)", "to": "ledger-entries", "label": "send entries (pencil)"},
    {"from": "Ben (producer)", "to": "Coordinator", "label": "sendOffsetsToTransaction"},
    {"from": "Ben (producer)", "to": "Coordinator", "label": "commitTransaction()"},
    {"from": "Coordinator", "to": "Coordinator", "label": "PREPARE_COMMIT"},
    {"from": "Coordinator", "to": "ledger-entries", "label": "COMMIT marker"},
    {"from": "Coordinator", "to": "offsets topic", "label": "COMMIT marker"},
    {"from": "Coordinator", "to": "Coordinator", "label": "COMPLETE_COMMIT"},
], label="A Kafka transaction: the records first, then one decision line in the coordinator log, then the markers")

SEQ_FENCE = seq(["Mia (copy A)", "Partition 0", "Coordinator", "Ben (copy B)"], [
    {"from": "Mia (copy A)", "to": "Partition 0", "label": "pay-1, commit: epoch 1"},
    {"from": "Mia (copy A)", "to": "Partition 0", "label": "pay-2, open; freeze"},
    {"from": "Ben (copy B)", "to": "Coordinator", "label": "initTransactions()"},
    {"from": "Ben (copy B)", "to": "Partition 0", "label": "pay-2, commit: epoch 4"},
    {"from": "Mia (copy A)", "to": "Partition 0", "label": "send"},
    {"from": "Partition 0", "to": "Mia (copy A)", "label": "old epoch: refused", "kind": "reply"},
    {"from": "Mia (copy A)", "to": "Coordinator", "label": "commit, then abort"},
    {"from": "Coordinator", "to": "Mia (copy A)", "label": "refused: fenced", "kind": "reply"},
], label="Fencing: the newer copy raises the epoch, and each write of the older copy is refused")

STORY = {
    "slug": "msg-10", "lesson": "msg-10", "section": 0,
    "title": "Pencil, ink and one diary line: Kafka transactions",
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
        # ================= part 1: two writes, one crash, four repeats
        {"part": 0, "title": "Mia copies payments, then moves the bookmark",
         "chips": ["Read, compute, write", "Entries, then the offset", "Two writes, nothing ties them"],
         "show": ALL, "set": {"bm": {"text": "0"}, "page": lines()}, "links": OFF,
         "beats": [
             {"say": "It is the end of the day in the back office of your coffee shop. Mia copies each payment from the cafe notebook into the ledger notebook.",
              "mark": ["mia"], "set": {"page": lines(*MIA4[:2])}, "move": [[CM, "req", 0], [MP, "write", 800]]},
             {"say": "In the code, Mia is the ledger program. It reads the topic `payments` and writes one entry for each payment to the topic `ledger-entries`.",
              "voice": "In the code, Mia is the ledger program. It reads the topic payments and writes one entry for each payment to the topic ledger entries.",
              "mark": ["page"], "set": {"page": lines(*MIA4[:2])},
              "notes": [["top", "cafe notebook: payments", "sand"]]},
             {"say": "This shape, read a record, compute, write a record, is called consume-transform-produce.",
              "mark": ["mia"]},
             {"say": "After each batch, Mia moves the bookmark in the cafe notebook. In the code, the bookmark is the committed offset of her group.",
              "mark": ["bm"], "notes": [["left", "bookmark: the committed offset", "sand"]]},
             {"say": "Nina reads the ledger notebook and adds up the balances. Each entry must be there one time.",
              "mark": ["nina"], "links": {PN: "solid"}, "move": [[PN, "back", 0]]},
         ]},
        {"part": 0, "title": "A doorbell between two writes gives 4 repeats",
         "chips": ["`LedgerDemo` plays a crash", "10 entries for 6 payments", "pay-0 to pay-3 two times"],
         "show": ALL, "set": {"bm": {"text": "0"}, "page": lines(*MIA4)}, "links": OFF,
         "code": {"title": "Output of LedgerDemo", "lines": cut("run_ledger_plain box1",
             "...pay-0 .. pay-3, then crashed before...",
             "instance 2: starts at offset 0",
             "instance 2: wrote entries for pay-0...",
             "...pay-5, committed offset 6",
             "read_uncommitted reader sees 10 entries...",
             "read_committed   reader sees 10 entries...",
             "...{pay-0=2, pay-1=2, pay-2=2, pay-3=2,")},
         "beats": [
             {"say": "Mia copies `pay-0` to `pay-3`. Then the doorbell rings, before the bookmark moves, and Mia leaves.",
              "voice": "Mia copies payments zero to three. Then the doorbell rings, before the bookmark moves, and Mia leaves.",
              "mark": ["bell"], "line": [0], "set": {"bell": {"ringing": True}}},
             {"say": "Ben takes over. He starts at the bookmark, which still says 0, and copies all six payments.",
              "voice": "Ben takes over. He starts at the bookmark, which still says zero, and copies all six payments.",
              "mark": ["ben"], "line": [1, 2, 3], "dim": ["mia"], "set": {"page": lines(*TWICE), "bm": {"text": "6"}},
              "links": {CM: "hide"}, "move": [[CB, "req", 0], [BP, "write", 700], [BP, "write", 1200]]},
             {"say": "Make a guess: how many entries are in the ledger notebook now?",
              "mark": ["page"], "dim": ["mia"]},
             {"say": "The demo `LedgerDemo` plays this crash. On the test Mac, the notebook held 10 entries for 6 payments.",
              "voice": "The demo ledger demo plays this crash. On the test Mac, the notebook held ten entries for six payments.",
              "mark": ["page"], "line": [4, 5, 6], "dim": ["mia"],
              "notes": [["left", "10 entries for 6 payments", "danger"]]},
             {"say": "Payments `pay-0` to `pay-3` each had two entries. So Nina adds four payments two times.",
              "voice": "Payments zero to three each had two entries. So Nina adds four payments two times.",
              "mark": ["nina"], "line": [6], "dim": ["mia"]},
         ]},
        {"part": 0, "title": "The broker drops repeats of one producer only",
         "chips": ["Producer id and sequence", "Ben is a new producer id", "A key table at each reader"],
         "show": ALL, "set": {"bm": {"text": "6"}, "page": lines(*TWICE)}, "links": OFF,
         "beats": [
             {"say": "Mia tries a first fix: let the notebook drop a repeat. The idempotent producer already does that.",
              "mark": ["page"], "dim": ["mia"]},
             {"say": "But it drops only a batch that the same producer sends again. The broker knows the producer id and the sequence number.",
              "mark": ["page"], "dim": ["mia"]},
             {"say": "Ben is a new producer, with a new producer id. For the broker, his four entries are new records.",
              "mark": ["ben"], "dim": ["mia"], "notes": [["right", "a new producer id", "danger"]]},
             {"say": "An idempotency key at each reader also works. But each reader then needs its own table of keys: the balances, the statements and the nightly check.",
              "mark": ["nina"], "dim": ["mia"]},
             {"say": "Both ends of this program are Kafka, so there is a shorter way. Make the entries and the offset one write, all or nothing: a Kafka transaction.",
              "mark": ["bm"], "dim": ["mia"], "notes": [["top", "one write: a transaction", "mint"]]},
         ]},
        # ================= part 2: one transaction for the entries and the offset
        {"part": 1, "title": "A stable desk name and five calls",
         "chips": ["`transactional.id` = `ledger-0`", "init, begin, send, offsets, commit", "Auto commit must be off"],
         "show": ALL, "set": dict(SIGN, bm={"text": "0"}, page=lines()), "links": {BT: "hide", PN: "hide", PR: "hide"},
         "code": {"title": "LedgerTransformer.java", "lines": cut("lt",
             "producer.initTransactions();",
             "producer.beginTransaction();",
             "  producer.send(new ProducerRecord<>(...",
             "producer.sendOffsetsToTransaction(next,",
             "  consumer.groupMetadata());",
             "producer.commitTransaction();")},
         "beats": [
             {"say": "Each desk gets a name that stays after a restart, such as `ledger-0`. In the code, it is the `transactional.id` of the producer.",
              "voice": "Each desk gets a name that stays after a restart, such as ledger zero. In the code, it is the transactional I D of the producer.",
              "mark": ["mia"], "notes": [["left", "desk name: transactional.id", "sand"]]},
             {"say": "With the name, the producer finds its transaction coordinator, the broker that tracks its transactions. The office diary is its log.",
              "mark": ["diary"], "move": [[BD, "msg", 0]]},
             {"say": "First, `initTransactions` registers the name, one time at start. Then `beginTransaction` opens a batch.",
              "voice": "First, init transactions registers the name, one time at start. Then begin transaction opens a batch.",
              "mark": ["mia"], "line": [0, 1]},
             {"say": "Each `send` writes an entry. Then `sendOffsetsToTransaction` puts the bookmark in the same batch.",
              "voice": "Each send writes an entry. Then send offsets to transaction puts the bookmark in the same batch.",
              "mark": ["bm"], "line": [2, 3, 4], "set": {"page": lines(*PENCIL4)}, "move": [[MP, "write", 0]]},
             {"say": "Last, `commitTransaction`, or `abortTransaction` to cancel. The consumer sets auto commit to false, because the default commits on its own.",
              "voice": "Last, commit transaction, or abort transaction to cancel. The consumer sets auto commit to false, because the default commits on its own.",
              "mark": ["diary"], "line": [5]},
         ]},
        {"part": 1, "title": "Pencil lines stay; an abort only marks them",
         "chips": ["`LedgerDemo txn`", "Nina 6 entries, default 10", "The log keeps all 10"],
         "show": ALL, "set": dict(SIGN, bm={"text": "0"}, page=lines(*PENCIL4)), "links": {BT: "hide"},
         "code": {"title": "Output of LedgerDemo txn", "lines": cut("run_ledger_txn box2",
             "...inside a transaction, then crashed...",
             "instance 2: initTransactions() aborted ...",
             "...committed offset 6",
             "read_uncommitted reader sees 10 entries...",
             "read_committed   reader sees  6 entries...",
             "...{pay-0=1, pay-1=1, pay-2=1, pay-3=1,")},
         "beats": [
             {"say": "Here is the surprise. Each `send` puts the entry in the notebook at once, in pencil, before anything is decided.",
              "voice": "Here is the surprise. Each send puts the entry in the notebook at once, in pencil, before anything is decided.",
              "mark": ["page"], "links": {BD: "hide", PN: "hide", PR: "hide"},
              "notes": [["top", "pencil: an open transaction", "sand"]]},
             {"say": "The doorbell rings again. Ben starts under the same name, `ledger-0`, and his `initTransactions` aborts the open batch of Mia.",
              "voice": "The doorbell rings again. Ben starts under the same name, ledger zero, and his init transactions aborts the open batch of Mia.",
              "mark": ["ben"], "line": [0, 1], "dim": ["mia"], "set": {"page": lines(*VOID4), "bell": {"ringing": True}},
              "links": {PN: "hide", PR: "hide"}, "move": [[BD, "msg", 0]]},
             {"say": "Nothing is rubbed out. The aborted lines only get a mark, and Ben writes all six again.",
              "mark": ["page"], "line": [2], "dim": ["mia"], "set": {"page": lines(*(VOID4 + SIX)), "bm": {"text": "6"}},
              "links": {PN: "hide", PR: "hide"}, "move": [[CB, "req", 0], [BP, "write", 700]]},
             {"say": "On the test Mac, the log still held 10 entries. Nina reads with `read_committed` and saw 6, each payment one time.",
              "voice": "On the test Mac, the log still held ten entries. Nina reads with read committed and saw six, each payment one time.",
              "mark": ["nina"], "line": [4, 5], "dim": ["mia"], "set": {"page": lines(*(VOID4 + SIX)), "bm": {"text": "6"}},
              "links": {PR: "hide"}, "move": [[PN, "back", 0]], "notes": [["left", "read_committed: 6 entries", "mint"]]},
             {"say": "A reader on the default setting, `read_uncommitted`, saw all 10.",
              "voice": "A reader on the default setting, read uncommitted, saw all ten.",
              "mark": ["dflt"], "line": [3], "dim": ["mia"], "set": {"page": lines(*(VOID4 + SIX)), "bm": {"text": "6"}},
              "move": [[PR, "back", 0]], "notes": [["right", "read_uncommitted: 10", "danger"]]},
         ]},
        {"part": 1, "title": "After an abort, go back to the batch",
         "chips": ["`abortTransaction`, then `seek`", "A fenced copy must not abort", "One batch, one transaction"],
         "show": ALL, "set": dict(SIGN, bm={"text": "0"}, page=lines(*VOID4)), "links": {BT: "hide", PN: "hide", PR: "hide"},
         "code": {"title": "LedgerTransformer.java", "lines": cut("lt",
             "} catch (ProducerFencedException fenced) {",
             "  throw fenced;",
             "} catch (RuntimeException e) {",
             "  producer.abortTransaction();",
             "  consumer.seek(tp, records.records(tp)",
             "    .get(0).offset());",
             "  throw e;")},
         "beats": [
             {"say": "One more rule after an abort. The read already moved Ben's place past the batch.",
              "mark": ["ben"], "line": [2, 3]},
             {"say": "Without a seek, the next poll skips the batch, and its entries are never written. So Ben calls `seek` to the first record of the batch.",
              "voice": "Without a seek, the next poll skips the batch, and its entries are never written. So Ben calls seek to the first record of the batch.",
              "mark": ["cafe"], "line": [4, 5], "move": [[CB, "req", 0]], "notes": [["right", "abort, then seek back", "mint"]]},
             {"say": "A fenced copy is different: it must not abort. It lets the error out and closes.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "Keep each transaction to one batch. Each transaction costs extra round trips to the coordinator.",
              "mark": ["diary"], "move": [[BD, "msg", 0]]},
             {"say": "So who turns the pencil into ink? One line in the office diary.",
              "mark": ["diary"]},
         ]},
        # ================= part 3: two-phase commit inside Kafka
        {"part": 2, "title": "One diary line decides, as in two-phase commit",
         "chips": ["`PREPARE_COMMIT` decides", "Markers, then `COMPLETE_COMMIT`", "No vote"],
         "show": ALL, "set": dict(SIGN, bm={"text": "6"}, page=lines(*PENCIL6)), "links": {BT: "hide", PN: "hide", PR: "hide"},
         "beats": [
             {"say": "The office diary works as in two-phase commit: a coordinator, the participants, and one durable line that decides.",
              "mark": ["diary"], "dim": ["mia"], "notes": [["right", "the diary: the coordinator log", "sand"]]},
             {"say": "On commit, the coordinator first writes `PREPARE_COMMIT` in its diary. From that line on, the batch is committed.",
              "voice": "On commit, the coordinator first writes prepare commit in its diary. From that line on, the batch is committed.",
              "mark": ["diary"], "dim": ["mia"], "set": {"diary": {"rows": 4, "fresh": True}}, "move": [[BD, "msg", 0]]},
             {"say": "Then each partition that the batch wrote gets a commit mark, also the partition of the bookmark. The pencil turns to ink.",
              "mark": ["page"], "dim": ["mia"], "set": {"diary": {"rows": 4}, "page": lines(*SIX)}, "move": [[BP, "msg", 0]]},
             {"say": "Last, the diary gets `COMPLETE_COMMIT`. KIP-98, the proposal that added transactions, gives this order.",
              "voice": "Last, the diary gets complete commit. K I P ninety-eight, the proposal that added transactions, gives this order.",
              "mark": ["diary"], "dim": ["mia"], "set": {"diary": {"rows": 5, "fresh": True}, "page": lines(*SIX)}},
             {"say": "There is no vote. Each partition already has the records, and if a send failed, the producer knows it and aborts.",
              "mark": ["ben"], "dim": ["mia"], "set": {"diary": {"rows": 5}, "page": lines(*SIX)},
              "notes": [["top", "no vote: records are there", "plain"]]},
         ]},
        {"part": 2, "title": "The order: records, decision line, then markers",
         "chips": ["Records first, decided later", "`PREPARE_COMMIT` is the commit point", "Markers in each partition"],
         "flat": {"svg": SEQ_2PC},
         "beats": [
             {"say": "Here is the order, from top to bottom. Ben sends the entries, and they land in the partition in pencil.",
              "n": 1, "hi": ["m0"]},
             {"say": "Ben adds the offsets to the transaction, and asks the coordinator to commit.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "The coordinator writes prepare commit in its own log. That line is the commit point.",
              "n": 4, "hi": ["m3"]},
             {"say": "Then a commit marker goes into the entries partition and into the offsets partition.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Last, the coordinator writes complete commit, and the transaction is over.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 2, "title": "The diary is a replicated topic with 50 partitions",
         "chips": ["`__transaction_state`, compacted", "1 copy in the lab, 3 by default", "About 3% in Confluent's test"],
         "show": ALL, "set": dict(SIGN, bm={"text": "6"}, page=lines(*SIX), diary={"rows": 5}), "links": {BT: "hide", PN: "hide", PR: "hide"},
         "code": {"title": "Test broker and perf tool", "lines": cut("box3 run_perf",
             "PartitionCount: 50",
             "ReplicationFactor: 1",
             "cleanup.policy=compact",
             "== plain 1",
             "200000 records sent, 49652.432969 ...",
             "== txn 1",
             "200000 records sent, 69180.214459 ...")},
         "beats": [
             {"say": "In the code, the diary is the internal topic `__transaction_state`. On the test broker, it had 50 partitions and compaction.",
              "voice": "In the code, the diary is the internal topic of the transaction state. On the test broker, it had fifty partitions and compaction.",
              "mark": ["diary"], "line": [0, 2], "dim": ["mia"]},
             {"say": "The lab keeps 1 copy, because it has one broker. The broker default is 3 copies.",
              "voice": "The lab keeps one copy, because it has one broker. The broker default is three copies.",
              "mark": ["diary"], "line": [1], "dim": ["mia"]},
             {"say": "When a coordinator broker fails, another broker leads that partition of the diary, and it finishes the commit. The log of XA lived on one disk.",
              "voice": "When a coordinator broker fails, another broker leads that partition of the diary, and it finishes the commit. The log of X A lived on one disk.",
              "mark": ["diary"], "dim": ["mia"], "notes": [["right", "the diary survives a broker", "mint"]]},
             {"say": "On the test Mac, the perf tool sent 200,000 records. Without a transaction, it sent 47,000 to 169,000 a second.",
              "voice": "On the test Mac, the perf tool sent two hundred thousand records. Without a transaction, it sent forty-seven thousand to one hundred sixty-nine thousand a second.",
              "mark": ["ben"], "line": [3, 4], "dim": ["mia"]},
             {"say": "With a transaction every 100 milliseconds, they went at 69,000 to 163,000. The other writers on the computer changed the result more.",
              "voice": "With a transaction every one hundred milliseconds, they went at sixty-nine thousand to one hundred sixty-three thousand. The other writers on the computer changed the result more.",
              "mark": ["ben"], "line": [5, 6], "dim": ["mia"]},
             {"say": "Confluent measured a cost of about 3%, in a blog post from 2017. The lesson did not measure that.",
              "voice": "Confluent measured a cost of about three percent, in a blog post from twenty seventeen. The lesson did not measure that.",
              "mark": ["diary"], "dim": ["mia"], "notes": [["top", "about 3%: Confluent, 2017", "plain"]]},
         ]},
        # ================= part 4: markers, gaps and the last stable offset
        {"part": 3, "title": "A marker takes a line, and nobody reads it",
         "chips": ["`TxnDemo`: one partition", "COMMIT at 2, ABORT at 4", "A reader sees gaps"],
         "show": ALL, "set": dict(SIGN, bm={"text": "6"}, diary={"rows": 5}, page=lines(*TXN[:6])),
         "links": {BT: "hide", BD: "hide", PN: "hide", PR: "hide"},
         "code": {"title": "Output of TxnDemo", "lines": cut("run_txndemo box4",
             "2. transaction writes c, then aborts",
             "read_uncommitted stops at  5, sees ...",
             "  ...[0=a, 1=b, 3=c]",
             "read_committed   stops at  5, sees ...",
             "  ...[0=a, 1=b]",
             "3. plain producer writes d",
             "read_committed   stops at  6, sees ...",
             "  ...[0=a, 1=b, 5=d]")},
         "beats": [
             {"say": "Now look at one page from near. The demo `TxnDemo` writes one partition with a transactional producer and a plain one.",
              "voice": "Now look at one page from near. The demo T X N demo writes one partition with a transactional producer and a plain one.",
              "mark": ["page"], "dim": ["mia"]},
             {"say": "Lines 0 and 1 are `a` and `b` of a committed batch. Line 2 is its commit mark.",
              "voice": "Lines zero and one are A and B of a committed batch. Line two is its commit mark.",
              "mark": ["page"], "dim": ["mia"], "notes": [["top", "a marker takes an offset", "sand"]]},
             {"say": "Line 3 is `c` of an aborted batch, and line 4 is its abort mark. Line 5 is `d`, from the plain producer.",
              "voice": "Line three is C of an aborted batch, and line four is its abort mark. Line five is D, from the plain producer.",
              "mark": ["page"], "line": [0, 5], "dim": ["mia"]},
             {"say": "The default reader got `c`. Nina got `a`, `b` and `d`, with gaps at 2 and 4, because no reader ever gets a mark.",
              "voice": "The default reader got C. Nina got A, B and D, with gaps at two and four, because no reader ever gets a mark.",
              "mark": ["nina"], "line": [1, 2, 6, 7], "dim": ["mia"], "links": {PN: "solid", PR: "solid"},
              "move": [[PN, "back", 0], [PR, "back", 300]]},
             {"say": "The dump tool of Kafka showed the two marks as control records, one for COMMIT and one for ABORT.",
              "voice": "The dump tool of Kafka showed the two marks as control records, one for commit and one for abort.",
              "mark": ["page"], "dim": ["mia"]},
         ]},
        {"part": 3, "title": "Nina stops at the first pencil line",
         "chips": ["`isolation.level=read_committed`", "Stops at 6, not 8", "f waits behind e"],
         "show": ALL, "set": dict(SIGN, bm={"text": "6"}, diary={"rows": 5}, page=dict(lines(*TXN), stop=6)),
         "links": {BT: "hide", BD: "hide"},
         "code": {"title": "Output of TxnDemo", "lines": cut("run_txndemo box4",
             "4. transaction writes e and stays open; ...",
             "...plain producer writes f",
             "read_uncommitted stops at  8, sees ...",
             "  ...3=c, 5=d, 6=e, 7=f]",
             "read_committed   stops at  6, sees ...",
             "  ...[0=a, 1=b, 5=d]",
             "5. transaction commits e",
             "read_committed   stops at  9, sees ...")},
         "beats": [
             {"say": "Step 4: a batch writes `e` at line 6 and stays open. Then the plain producer writes `f` at line 7, in ink.",
              "voice": "Step four: a batch writes E at line six and stays open. Then the plain producer writes F at line seven, in ink.",
              "mark": ["page"], "line": [0, 1], "dim": ["mia"]},
             {"say": "Make a guess: does Nina read `f`?",
              "voice": "Make a guess: does Nina read F?",
              "mark": ["nina"], "dim": ["mia"]},
             {"say": "No. The default reader stopped at 8 and got `e` and `f`, but Nina stopped at 6.",
              "voice": "No. The default reader stopped at eight and got E and F, but Nina stopped at six.",
              "mark": ["nina"], "line": [2, 3, 4, 5], "dim": ["mia"], "move": [[PN, "back", 0], [PR, "back", 300]],
              "notes": [["left", "Nina stops at line 6", "mint"], ["right", "default: c, e, f too", "danger"]]},
             {"say": "A partition gives its records in offset order. So it cannot give `f` before `e` is decided.",
              "voice": "A partition gives its records in offset order. So it cannot give F before E is decided.",
              "mark": ["page"], "dim": ["mia"]},
             {"say": "That stop is the last stable offset, the first offset of the oldest open batch. After step 5 committed `e`, Nina got `e` and `f`.",
              "voice": "That stop is the last stable offset, the first offset of the oldest open batch. After step five committed E, Nina got E and F.",
              "mark": ["nina"], "line": [6, 7], "dim": ["mia"], "set": {"page": lines(*TXN5)}, "move": [[PN, "back", 0]],
              "notes": [["left", "last stable offset: 6", "sand"]]},
         ]},
        {"part": 3, "title": "One open batch holds back each careful reader",
         "chips": ["`lastStableOffset()` in the lab", "`transaction.timeout.ms` 60000", "One reader without read_committed"],
         "show": ALL, "set": dict(SIGN, bm={"text": "6"}, diary={"rows": 5}, page=dict(lines(*TXN), stop=6)),
         "links": {BT: "hide", BD: "hide", PR: "hide"},
         "code": {"title": "TxnPartition.kt", "lines": cut("tp",
             "val open = mutableMapOf<Long, Long>()",
             "fun lastStableOffset(): Long =",
             "  open.values.minOrNull() ?: logEndOffset()",
             "fun read(from: Long, isolation: ...",
             "  val upTo = if (isolation ==",
             "    Isolation.READ_COMMITTED)",
             "    lastStableOffset() else logEndOffset()")},
         "beats": [
             {"say": "In the lab, the model keeps the first offset of each open transaction. The last stable offset is the smallest one, or the end of the log.",
              "mark": ["page"], "line": [0, 1, 2], "dim": ["mia"]},
             {"say": "A careful read stops there. The default read goes to the end of the log.",
              "mark": ["nina"], "line": [4, 5, 6], "dim": ["mia"], "move": [[PN, "back", 0]]},
             {"say": "So an open transaction holds back each careful reader of each partition that it wrote to. Their lag counts to the last stable offset.",
              "mark": ["nina"], "dim": ["mia"], "notes": [["left", "one open batch holds Nina", "danger"]]},
             {"say": "A producer that dies inside a batch holds them until the coordinator aborts it. The default timeout is sixty thousand milliseconds.",
              "mark": ["diary"], "dim": ["mia"], "notes": [["right", "transaction.timeout.ms: 60000", "plain"]]},
             {"say": "A new copy with the same name ends it sooner, with init transactions. And one reader that forgets read committed gets the repeats back.",
              "mark": ["dflt"], "dim": ["mia"]},
             {"say": "Now, what if a copy freezes with its pencil open, and then wakes up?",
              "mark": ["mia"]},
         ]},
        # ================= part 5: fencing a zombie copy
        {"part": 4, "title": "Mia freezes, and Ben takes her desk name",
         "chips": ["A pause of 40 seconds", "Epoch 1, then epoch 4", "A zombie with old entries"],
         "show": ALL, "set": dict(SIGN, bm={"text": "6"}, diary={"rows": 5}, page=dict(lines(P("pay-1", i="A")), nonum=True)),
         "links": {BT: "hide", PR: "hide", PN: "hide"},
         "code": {"title": "Output of ZombieDemo", "lines": cut("run_zombie box5",
             "A committed pay-1 ...",
             "...producer id 13 epoch 1)",
             "A wrote pay-2 in a new transaction, ...",
             "B started with the same id, redid pay-2,...",
             "...producer id 13 epoch 4)")},
         "beats": [
             {"say": "Mia commits `pay-1`, opens a batch for `pay-2`, and freezes for 40 seconds, in a garbage collection pause.",
              "voice": "Mia commits payment one, opens a batch for payment two, and freezes for forty seconds, in a garbage collection pause.",
              "mark": ["mia"], "line": [0, 2], "set": {"mia": {"sleep": True}}, "move": [[MP, "write", 0]]},
             {"say": "The group decides that Mia is gone. Ben starts with the same desk name, `ledger-0`, and redoes `pay-2`.",
              "voice": "The group decides that Mia is gone. Ben starts with the same desk name, ledger zero, and redoes payment two.",
              "mark": ["ben"], "line": [3], "set": {"mia": {"sleep": True}, "page": dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True)},
              "move": [[BD, "msg", 0], [BP, "write", 700]]},
             {"say": "Then Mia wakes up, with an open batch full of entries that Ben already wrote. A copy like that is a zombie.",
              "mark": ["mia"], "set": {"page": dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True)},
              "notes": [["left", "Mia: a zombie copy", "danger"]]},
             {"say": "But each `initTransactions` gives a newer badge. In the code, the badge is the epoch, a number that only grows.",
              "voice": "But each init transactions gives a newer badge. In the code, the badge is the epoch, a number that only grows.",
              "mark": ["ben"], "set": {"page": dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True)},
              "notes": [["right", "badge: the epoch", "sand"]]},
             {"say": "On the test Mac, the partition showed epoch 1 for Mia, and then epoch 4 after Ben committed.",
              "voice": "On the test Mac, the partition showed epoch one for Mia, and then epoch four after Ben committed.",
              "mark": ["page"], "line": [1, 4], "set": {"page": dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True)}},
         ]},
        {"part": 4, "title": "Each write with an old badge is refused",
         "chips": ["The epoch is a fencing token", "send, commit, abort fail", "The zombie can only close"],
         "flat": {"svg": SEQ_FENCE},
         "beats": [
             {"say": "Here is the order. Mia commits `pay-1` with epoch 1, opens `pay-2`, and freezes.",
              "voice": "Here is the order. Mia commits payment one with epoch one, opens payment two, and freezes.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben calls init transactions, and commits `pay-2` with epoch 4.",
              "voice": "Ben calls init transactions, and commits payment two with epoch four.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Mia wakes up and sends. The partition remembers the newest epoch, so it refuses the old one.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Her commit and her abort are refused too. This check is fencing, and the epoch is a fencing token.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 4, "title": "Nina sees nothing that Mia tried after the fence",
         "chips": ["An old-epoch error, then fenced", "Epoch raised after each batch", "Group generation guards offsets"],
         "show": ALL, "set": dict(SIGN, bm={"text": "6"}, diary={"rows": 5}, page=dict(lines(P("pay-1", i="A"), P("pay-2", i="B")), nonum=True)),
         "links": {BT: "hide", PR: "hide"},
         "code": {"title": "Output of ZombieDemo", "lines": cut("run_zombie box5",
             "A wakes up:",
             "  send:   InvalidProducerEpochException...",
             "  commit: InvalidProducerEpochException...",
             "  ...(producerId=13, epoch=1)...",
             "  abort:  ProducerFencedException...",
             "a read_committed reader sees: ...",
             "  [A: entry pay-1, B: entry pay-2]")},
         "beats": [
             {"say": "The send and the commit of Mia failed with an old epoch error. The abort failed because a newer producer has her name.",
              "mark": ["mia"], "line": [0, 1, 2, 3, 4], "set": {"mia": {"bad": True}}, "move": [[MP, "kill", 0], [MP, "kill", 700]],
              "notes": [["left", "old epoch: refused", "danger"]]},
             {"say": "Nina saw `pay-1` of Mia and `pay-2` of Ben, and nothing that Mia tried after the fence. Mia can only close.",
              "voice": "Nina saw payment one of Mia and payment two of Ben, and nothing that Mia tried after the fence. Mia can only close.",
              "mark": ["nina"], "line": [5, 6], "set": {"mia": {"bad": True}}, "move": [[PN, "back", 0]]},
             {"say": "Why 1 and then 4, and not 2? In this version of transactions, the producer raises its epoch at the end of each batch.",
              "voice": "Why one and then four, and not two? In this version of transactions, the producer raises its epoch at the end of each batch.",
              "mark": ["diary"], "set": {"mia": {"bad": True}}},
             {"say": "The bookmark has a guard too. The offsets carry the group generation, so the coordinator refuses offsets from a member that the group threw out.",
              "mark": ["bm"], "set": {"mia": {"bad": True}}, "notes": [["left", "groupMetadata(): the generation", "plain"]]},
             {"say": "So the writes in Kafka are safe. What about a write outside Kafka?",
              "mark": ["phone"], "dim": ["mia"]},
         ]},
        # ================= part 6: where exactly-once ends
        {"part": 5, "title": "The call to the bank is not pencil",
         "chips": ["An abort hides only Kafka records", "Idempotency key or outbox", "KIP-939 is not in 4.4.0"],
         "show": ALL, "set": dict(SIGN, bm={"text": "0"}, diary={"rows": 5}, page=lines(*PENCIL4)),
         "links": {PN: "hide", PR: "hide"},
         "beats": [
             {"say": "Ben also phones the card bank for each payment. A batch fails, so Ben aborts it and tries again.",
              "mark": ["phone"], "dim": ["mia"], "set": {"phone": {"state": "up"}, "page": lines(*VOID4)},
              "move": [[BT, "req", 0], [BT, "back", 900, "back"]]},
             {"say": "The entries of the first try vanish for Nina. But the bank hears the call two times, and a database row is also written two times.",
              "mark": ["phone"], "dim": ["mia"], "set": {"phone": {"state": "up"}, "page": lines(*(VOID4 + MIA4))},
              "move": [[BT, "req", 0], [BT, "back", 900, "back"]], "notes": [["right", "an abort undoes no call", "danger"]]},
             {"say": "A Kafka transaction covers records in Kafka and offsets in Kafka, and nothing else.",
              "mark": ["diary"], "dim": ["mia"]},
             {"say": "So send an idempotency key with the bank call. Insert the row with a unique key in the same database transaction.",
              "mark": ["phone"], "dim": ["mia"], "notes": [["right", "a key for each call", "mint"]]},
             {"say": "Or use an outbox. Write the row and an outbox row in one database transaction, and a second program sends it to Kafka.",
              "mark": ["ben"], "dim": ["mia"]},
             {"say": "The proposal KIP-939 can join a database transaction. But `javap` showed that kafka-clients 4.4.0 does not have it, so design without it.",
              "voice": "The proposal K I P nine hundred thirty-nine can join a database transaction. But java P showed that kafka clients four point four point zero does not have it, so design without it.",
              "mark": ["ben"], "dim": ["mia"], "notes": [["top", "design without KIP-939", "plain"]]},
             {"say": "Kafka Streams runs this loop with `exactly_once_v2`. A call from it to an outside service still gets no exactly-once.",
              "voice": "Kafka Streams runs this loop with exactly once V two. A call from it to an outside service still gets no exactly-once.",
              "mark": ["phone"], "dim": ["mia"]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, Kafka 4.4 and Gradle", "16 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box4 box5",
             "cd labs",
             "docker compose -f env/kafka.yml up -d --wait",
             "./gradlew :kafka:demo -Pmain=sfz.msg.l10.demo.LedgerDemo",
             "    -Pargs=txn",
             "./gradlew :kafka:demo -Pmain=sfz.msg.l10.demo.TxnDemo",
             "./gradlew :kafka:demo -Pmain=sfz.msg.l10.demo.ZombieDemo",
             "./gradlew :kafka:test --tests 'sfz.msg.l10.*'",
             "kafka/src/main/kotlin/sfz/msg/l10/TxnPartition.kt",
             "kafka/src/main/java/sfz/msg/l10/LedgerTransformer.java",
             "./gradlew :kafka:test --tests 'sfz.msg.l10.*'",
             "docker compose -f env/kafka.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Kafka with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start Kafka with Docker.",
              "line": [0, 1]},
             {"say": "Run the ledger demo two times, plain and with a transaction. Then run the demos of the open batch and of the zombie.",
              "line": [2, 3, 4, 5]},
             {"say": "Then run the lab tests. On the test Mac, all 16 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all sixteen tests failed at first.",
              "line": [6]},
             {"say": "In the Kotlin model, write the append, the end, the last stable offset and the read. In the Java loop, write init and one batch.",
              "line": [7, 8]},
             {"say": "Run the tests until all 16 pass. The broker tests check the abort, the retry and the fence on a real broker.",
              "voice": "Run the tests until all sixteen pass. The broker tests check the abort, the retry and the fence on a real broker.",
              "line": [9]},
             {"say": "Last, stop Kafka and delete its data.",
              "line": [10]},
         ]},
        {"part": 5, "title": "Back in the office, the balances are right",
         "chips": ["Which writes leave Kafka?", "`read_committed` on each reader", "One reader on the default"],
         "show": ALL, "set": dict(SIGN, bm={"text": "6"}, diary={"rows": 5}, page=lines(*SIX)), "links": {PR: "hide"},
         "code": {"title": "Check your services", "lines": cut("text",
             "kafka-transactions.sh list",
             "isolation.level=read_committed",
             "enable.auto.commit=false",
             "processing.guarantee=exactly_once_v2")},
         "beats": [
             {"say": "The next morning, the doorbell rings again. The pencil of Mia is marked, Ben writes the batch, and one diary line turns it into ink.",
              "mark": ["diary"], "set": {"bell": {"ringing": True}}, "move": [[BP, "write", 0], [BD, "msg", 700]]},
             {"say": "Nina reads each payment one time, and the balances are right.",
              "mark": ["nina"], "move": [[PN, "back", 0]], "notes": [["top", "the balances are right", "mint"]]},
             {"say": "In your code, look for each write that leaves Kafka: a row, a bank call, an email. Give each one an idempotency key, or an outbox row.",
              "mark": ["phone"], "notes": [["top", "which writes leave Kafka?", "sand"]]},
             {"say": "Run `kafka-transactions.sh list` on your cluster to see which programs use transactions.",
              "voice": "Run kafka transactions dot S H list on your cluster to see which programs use transactions.",
              "mark": ["diary"], "line": [0]},
             {"say": "Then check each program that reads their topics. A reader without `read_committed` lets each aborted record through.",
              "voice": "Then check each program that reads their topics. A reader without read committed lets each aborted record through.",
              "mark": ["dflt"], "line": [1], "links": {PR: "solid"}, "move": [[PR, "back", 0]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "anything", "fencing"}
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
                if w.lower() not in ok_ing:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/msg-10.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    flat = sum(1 for st in STORY["steps"] if (st.get("flat") or {}).get("svg"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min, "
          f"{code} with code, {flat} flat pictures")
