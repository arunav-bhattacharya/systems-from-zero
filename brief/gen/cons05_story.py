#!/usr/bin/env python3
"""The story video of cons-05, "Coordination services: ZooKeeper, etcd and KRaft": writes content/story/cons-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cons05_stage.py): the same shop at night, the
same cashiers Anna, Ben and Nina, the same office that lends the one pen, the same payout ledger and hourglass, and the
two office clerks inside the office. It plays alone.

The plan:
- The place: your shop at night. The payout job settlement can run on three copies, and only one may pay the shops tonight. A small office lends the one pen, the right to pay.
- The people: Anna, Ben and Nina, three cashiers (the copies pod-a, pod-b and pod-c). The office is the coordination service; inside it, three clerks keep its book (the servers).
- The stake: two copies pay on one night, so the shops get paid twice, and the office cannot tell a cashier who froze from a dead one.
- Steps 1 to 3 (part 1): three copies, one pen; inside the office, three or five servers and consensus (ZooKeeper, etcd, KRaft; Jepsen found etcd 3.4.3 linearizable); the four tools (compare-and-set, a counter, sessions, watches) and the limit: only heartbeats.
- Steps 4 to 5 (part 2): ZooKeeper: an ephemeral sequential znode n-0000000000, cZxid 0x4; a session of 30,000 ms, the names gone after 32, 32 and 30 s, cversion 4, the next name n-0000000002; one watch event for two creates; sync before a read.
- Steps 6 to 8 (part 3): etcd: Revision 3, CreateRevision 2, ModRevision 3, --rev=2 gives 1.09; a transaction gives SUCCESS to pod-a and FAILURE to pod-b; a lease of 10 s and a watch that prints PUT, then DELETE; the watch rules; linearizable reads by default.
- Steps 9 to 13 (part 4): the lowest create revision leads (7 and 8); a clean stop hands over within 1 s, a crash after 55, 58 and 58 s (a TTL of 60 s); a frozen leader writes late without a fence (Jepsen lost about 18%); a sequence diagram: pod-a froze from 1,200 to 7,200 ms, pod-b leads with token 2 from 4,002 ms, token 1 refused (Ledger.append); the check at the resource in one statement (the worked example: token 8 and 7).
- Steps 14 to 15 (part 5): KRaft in Kafka 4.0 (18 March 2025): epoch = term, high watermark = commit point; node 2 leads in epoch 1 with high watermark 78; a stop: node 1 in epoch 2 with 96; one node of three: a TimeoutException after 60 s; the four tools inside Kafka.
- Steps 16 to 17 (part 6): Cloudflare, 2 November 2020: one cut link, tied votes, six minutes read-only, a promoted replica, 6 h 33 min with as few as 75% of API requests served (a sequence diagram); jetcd 0.6.0 to 0.8.2 resends a committed transaction; retryMaxAttempts(0) and an idempotency key.
- Step 18: how to do it on your computer: the 12 tests fail, Coordinator.kt and Election.kt, the 12 tests pass.
- The first fix that fails: trust the pen. Anna freezes past her lease, wakes, and still writes; without a fence, her late write lands after the write of the new leader.
- The turn: the loan number (the create revision) is a fencing token, and the ledger refuses a lower number in the same step as the write.
- The real thing: the zkCli and etcdctl boxes, the election box, Coordinator.kt, Election.kt and ElectionTest.kt of the lab, the worked SQL fence, kafka-metadata-quorum.sh, in code panels and two sequence diagrams.
- The cost or the limit: a crash costs a full lease (55 to 58 s); the office sees only heartbeats; the office itself runs consensus, so it stops writes without a majority or with tied votes; a client library can retry a committed write.
- The return: the next night, one copy pays and the ledger checks each token. In your code, look for the lease or session timeout, the token check at the resource, and what your client retries.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cons05_stage import STAGE, office, node, SHOP, INSIDE, AM, BM, NM, AT, BT, O1, O3   # noqa: E402
from flat import seq                                                                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/cons-05"
LESSON = json.loads((ROOT / "content/lessons/cons-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    s = c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))
    return s + "\n" + s.replace("`", "")


SRC = {
    "coord": (LAB / "solution/kotlin/sfz/cons/l05/Coordinator.kt").read_text(),
    "elect": (LAB / "solution/kotlin/sfz/cons/l05/Election.kt").read_text(),
    "etest": (LAB / "test/kotlin/sfz/cons/l05/ElectionTest.kt").read_text(),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    "worked": "\n".join(s["say"] + "\n" + s["code"] for s in LESSON["worked"]["steps"]),
    "note": (ROOT / "brief/retrofit/cons-05.md").read_text(),
    # the command of the lab, as the lesson gives it ("Run the tests from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for i in range(6):
    SRC[f"box{i + 1}"] = _try_text(i)
for f in RUN.glob("*.txt"):   # the measured output of this lesson (the lab tests)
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


ALL = SHOP + ["glass"]
NIGHT = {"office": office("office"), "pen": {"state": "in"}, "ledger": {"total": "0"}}
OPEN = {"office": office("leader"), "node1": node("node1", "copy"), "node3": node("node3", "copy"), "ledger": {"total": "0"}}

SEQ_FENCE = seq(["Anna", "Office", "Ben", "Ledger"], [
    {"from": "Anna", "to": "Ledger", "label": "write, token 1"},
    {"from": "Anna", "to": "Anna", "label": "frozen at 1,200 ms"},
    {"from": "Office", "to": "Office", "label": "lease ends"},
    {"from": "Office", "to": "Ben", "label": "you lead: 4,002 ms"},
    {"from": "Ben", "to": "Ledger", "label": "write, token 2"},
    {"from": "Anna", "to": "Ledger", "label": "token 1, at 7,200 ms"},
    {"from": "Ledger", "to": "Anna", "label": "refused", "kind": "reply"},
], label="A frozen leader: pod-a freezes past its lease, pod-b leads with token 2, and the ledger refuses token 1")

SEQ_CF = seq(["node 1", "node 2", "node 3"], [
    {"from": "node 3", "to": "node 1", "label": "heartbeat: lost", "kind": "async"},
    {"from": "node 1", "to": "node 1", "label": "votes for itself"},
    {"from": "node 1", "to": "node 2", "label": "vote for node 1?"},
    {"from": "node 2", "to": "node 3", "label": "my vote: node 3"},
    {"from": "node 1", "to": "node 1", "label": "a tie: again"},
    {"from": "node 3", "to": "node 3", "label": "no writes"},
], label="Cloudflare, November 2020: node 1 lost node 3, the votes tied, and etcd took no writes")

STORY = {
    "slug": "cons-05", "lesson": "cons-05", "section": 0,
    "title": "One office lends the pen: coordination services",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": json.loads(json.dumps(STAGE["things"])),
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: one small service, four tools
        {"part": 0, "title": "Three cashiers, one pen, one payout tonight",
         "chips": ["`settlement` on three copies", "Only one copy may pay", "Two payers pay the shops twice"],
         "show": SHOP, "set": NIGHT,
         "beats": [
             {"say": "It is night at your shop. The payout job `settlement` pays each shop, and three copies can run it.",
              "voice": "It is night at your shop. The payout job, settlement, pays each shop, and three copies can run it.",
              "mark": ["ledger"], "notes": [["top", "one payout job tonight", "sand"]]},
             {"say": "The copies are Anna, Ben and Nina. One dead machine must not stop the payouts.",
              "mark": ["anna"]},
             {"say": "But only one copy may pay tonight. If two pay, each shop gets its money two times.",
              "mark": ["ledger"], "notes": [["top", "two payers: paid twice", "danger"]]},
             {"say": "So the cashiers do not vote among themselves. They ask one small office, which lends the one pen.",
              "mark": ["office"], "move": [[AM, "req", 0], [BM, "req", 150], [NM, "req", 300]]},
             {"say": "In the code, each cashier is one copy, `pod-a`, `pod-b` or `pod-c`. The office is a coordination service.",
              "voice": "In the code, each cashier is one copy: pod A, pod B or pod C. The office is a coordination service.",
              "mark": ["office"], "notes": [["top", "office: coordination service", "sand"]]},
         ]},
        {"part": 0, "title": "Inside the office, three clerks agree on each change",
         "chips": ["ZooKeeper, etcd, KRaft", "Each write goes through consensus", "Jepsen: etcd 3.4.3 linearizable"],
         "show": INSIDE, "set": OPEN,
         "beats": [
             {"say": "Why not let the cashiers agree alone? Consensus needs a vote rule, a commit rule and a membership rule.",
              "mark": ["office"]},
             {"say": "And a bug once hid in one of those rules. The payout job needs to agree on one fact only: who leads tonight.",
              "mark": ["ledger"], "notes": [["top", "one fact: who leads?", "plain"]]},
             {"say": "Open the office. Three or five servers keep a small amount of data in memory, and each write goes through consensus.",
              "mark": ["node1"], "move": [[O1, "msg", 0], [O3, "msg", 150], [O1, "back", 1100, "back"], [O3, "back", 1250, "back"]]},
             {"say": "So each change has one place in one order. The common offices are ZooKeeper and etcd, and Kafka 4 has one inside, KRaft.",
              "voice": "So each change has one place in one order. The common offices are Zookeeper and E T C D, and Kafka four has one inside, K Raft.",
              "mark": ["office"], "notes": [["top", "ZooKeeper, etcd, KRaft", "plain"]]},
             {"say": "Jepsen tested etcd 3.4.3 and found its reads and writes linearizable by default, also with pauses, crashes and cut networks.",
              "voice": "Jepsen tested E T C D three point four point three. Its reads and writes were linearizable by default, also with pauses, crashes and cut networks.",
              "mark": ["node3"]},
         ]},
        {"part": 0, "title": "Four tools, and one limit: only heartbeats",
         "chips": ["Compare-and-set, a counter", "Sessions and watches", "A frozen holder looks dead"],
         "show": ALL, "set": NIGHT,
         "code": {"title": "The four tools, in the lesson", "lines": cut("text",
             "| Compare-and-set | One caller wins |",
             "| A counter on each change |",
             "  An order, and a fencing token |",
             "| Sessions |",
             "  Keys that die with their client |",
             "| Watches | A call when a key changes |")},
         "beats": [
             {"say": "Anna asks first and gets the pen, and Ben gets a no. In the code, that is compare-and-set: one caller wins.",
              "mark": ["anna"], "line": [0], "set": {"pen": {"state": "out"}}, "move": [[AM, "mine", 0, "back"], [BM, "back", 300, "back"]]},
             {"say": "The office book gives each loan the next number. In the code, a counter on each change gives an order.",
              "mark": ["office"], "line": [1, 2], "set": {"pen": {"state": "out"}}},
             {"say": "A cashier who stops calls is struck off the staff list. In the code, that is a session.",
              "mark": ["glass"], "line": [3, 4], "set": {"pen": {"state": "out"}}},
             {"say": "Then the office calls the next cashier in line. In the code, that call is a watch.",
              "mark": ["nina"], "line": [5], "set": {"pen": {"state": "out"}}, "move": [[NM, "back", 0, "back"]]},
             {"say": "Here is the limit. The office hears only calls, and a frozen cashier makes none, as a dead one does.",
              "mark": ["anna"], "dim": ["anna"], "set": {"pen": {"state": "out"}},
              "notes": [["top", "frozen looks like dead", "danger"]]},
         ]},
        # ================= part 2: ZooKeeper
        {"part": 1, "title": "Each cashier adds a numbered name to the list",
         "chips": ["`create -e -s /election/n-`", "Names `n-0000000000`, `n-0000000001`", "The name dies with its session"],
         "show": ALL, "set": dict(NIGHT, office=office("ZK")),
         "code": {"title": "zkCli.sh, in the box", "lines": cut("box2",
             "zk create /election \"\"",
             "zk create -e -s /election/n- pod-a",
             "zk create -e -s /election/n- pod-b",
             "Created /election/n-0000000000",
             "Created /election/n-0000000001",
             "zk stat /election/n-0000000000",
             "cZxid = 0x4",
             "ephemeralOwner = 0x1000008fa0f0001")},
         "beats": [
             {"say": "First, the office runs ZooKeeper. It keeps a tree of small nodes, called znodes, with paths such as `/election`.",
              "voice": "First, the office runs Zookeeper. It keeps a tree of small nodes, called Z nodes, with paths such as slash election.",
              "mark": ["office"], "line": [0]},
             {"say": "Anna and Ben each add a name under `/election`. Each name gets a counter of the parent: ten digits.",
              "voice": "Anna and Ben each add a name under slash election. Each name gets a counter of the parent: ten digits.",
              "mark": ["anna"], "line": [1, 2, 3, 4], "move": [[AM, "req", 0], [BM, "req", 200]],
              "notes": [["top", "a sequential znode", "plain"]]},
             {"say": "The minus e makes each name ephemeral: it lives only while the session of its client lives.",
              "mark": ["glass"], "line": [1, 2, 7], "notes": [["top", "an ephemeral znode", "plain"]]},
             {"say": "Each change gets a zxid, a number that grows with each write. Anna's znode was made at zxid four.",
              "voice": "Each change gets a Z X I D, a number that grows with each write. Anna's Z node was made at Z X I D four.",
              "mark": ["office"], "line": [5, 6]},
             {"say": "Three or five servers copy each write with Zab, the protocol of ZooKeeper. But how does the office see that a client died?",
              "voice": "Three or five servers copy each write with Zab, the protocol of Zookeeper. But how does the office see that a client died?",
              "mark": ["office"]},
         ]},
        {"part": 1, "title": "A silent cashier is struck off after 30 seconds",
         "chips": ["A session timeout of 30,000 ms", "Gone after 32, 32 and 30 s", "One watch event for two changes"],
         "show": ALL, "set": dict(NIGHT, office=office("ZK")),
         "code": {"title": "zkCli.sh, in the box", "lines": cut("box2",
             "sleep 40",
             "zk ls /election",
             "[]",
             "zk stat /election",
             "cversion = 4",
             "zk create -e -s /election/n- pod-c",
             "Created /election/n-0000000002")},
         "beats": [
             {"say": "Each client sends heartbeats. The timeout is 2 to 20 times the `tickTime`, so 4 to 40 seconds by default.",
              "voice": "Each client sends heartbeats. The timeout is two to twenty times the tick time, so four to forty seconds by default.",
              "mark": ["glass"], "move": [[AM, "req", 0], [BM, "req", 200], [NM, "req", 400]]},
             {"say": "In the box, each client exits with no goodbye, as a crashed program does. The office gave a timeout of 30,000 milliseconds.",
              "voice": "In the box, each client exits with no goodbye, as a crashed program does. The office gave a timeout of thirty thousand milliseconds.",
              "mark": ["anna"], "dim": ["anna", "ben"], "notes": [["top", "timeout: 30,000 ms", "plain"]]},
             {"say": "Make a guess: what does the list show after 40 seconds? It is empty: the names went after 32, 32 and 30 seconds.",
              "voice": "Make a guess: what does the list show after forty seconds? It is empty: the names went after thirty-two, thirty-two and thirty seconds.",
              "mark": ["glass"], "dim": ["anna", "ben"], "line": [0, 1, 2], "notes": [["top", "struck off after 30 s", "danger"]]},
             {"say": "The parent counted four changes. Nina's new name ends in two, because the counter never uses a number again.",
              "voice": "The parent counted four changes. Nina's new name ends in two, because the counter never uses a number again.",
              "mark": ["nina"], "line": [3, 4, 5, 6], "move": [[NM, "req", 0]]},
             {"say": "A watch is a one-shot call: Ben set one, two names came, and he got one call. So he reads the list again after each call.",
              "mark": ["ben"], "move": [[BM, "back", 0, "back"]], "notes": [["top", "one call, two changes", "plain"]]},
         ]},
        # ================= part 3: etcd
        {"part": 2, "title": "Each change in etcd gets the next revision",
         "chips": ["`get -w fields` and `--rev=2`", "`CreateRevision` 2, `ModRevision` 3", "Old values go at a compaction"],
         "show": ALL, "set": dict(NIGHT, office=office("rev 1")),
         "code": {"title": "etcdctl, in the box", "lines": cut("box3",
             "ectl put /config/fx-rate 1.09",
             "ectl put /config/fx-rate 1.10",
             "\"Revision\" : 3",
             "\"CreateRevision\" : 2",
             "\"ModRevision\" : 3",
             "\"Version\" : 2",
             "ectl get /config/fx-rate --rev=2",
             "1.09")},
         "beats": [
             {"say": "Now the office runs etcd. It keeps flat keys, and its members copy each write with Raft.",
              "voice": "Now the office runs E T C D. It keeps flat keys, and its members copy each write with Raft.",
              "mark": ["office"]},
             {"say": "Its book has one counter for the full cluster, the revision. A new cluster starts at revision 1.",
              "voice": "Its book has one counter for the full cluster, the revision. A new cluster starts at revision one.",
              "mark": ["office"], "notes": [["top", "one counter: the revision", "plain"]]},
             {"say": "Two puts make the key at revision 2 and change it at revision 3. The key keeps both numbers, and a version of 2.",
              "voice": "Two puts make the key at revision two and change it at revision three. The key keeps both numbers, and a version of two.",
              "mark": ["office"], "line": [0, 1, 2, 3, 4, 5], "set": {"office": office("rev 3")}},
             {"say": "A read at revision 2 still gives the old value, 1.09. etcd keeps old versions until a compaction.",
              "voice": "A read at revision two still gives the old value, one point zero nine. E T C D keeps old versions until a compaction.",
              "mark": ["office"], "line": [6, 7], "set": {"office": office("rev 3")}},
             {"say": "So a client that lost its line can watch from a past revision, and it misses no change.",
              "mark": ["ben"], "set": {"office": office("rev 3")}, "move": [[BM, "back", 0, "back"]]},
         ]},
        {"part": 2, "title": "One transaction gives the pen to one cashier",
         "chips": ["A compare, then one of two branches", "`SUCCESS` for pod-a, `FAILURE` for pod-b", "The loser reads the winner"],
         "show": ALL, "set": dict(NIGHT, office=office("rev 3")),
         "code": {"title": "etcdctl txn, in the box", "lines": cut("box3",
             "create(\"/leader\") = \"0\"",
             "put /leader pod-a",
             "SUCCESS",
             "create(\"/leader\") = \"0\"",
             "put /leader pod-b",
             "FAILURE",
             "/leader",
             "pod-a")},
         "beats": [
             {"say": "In etcd, compare-and-set is a transaction. It has a compare, a branch if it holds, and a branch if not.",
              "voice": "In E T C D, compare-and-set is a transaction. It has a compare, a branch if it holds, and a branch if not.",
              "mark": ["office"]},
             {"say": "The compare asks for a create revision of 0. That means: the key `/leader` does not exist yet.",
              "voice": "The compare asks for a create revision of zero. That means: the key slash leader does not exist yet.",
              "mark": ["office"], "line": [0, 3]},
             {"say": "Anna sends her transaction first and gets `SUCCESS`. Her name is now in the key.",
              "voice": "Anna sends her transaction first and gets success. Her name is now in the key.",
              "mark": ["anna"], "line": [1, 2], "set": {"pen": {"state": "out"}, "office": office("rev 4")},
              "move": [[AM, "req", 0], [AM, "mine", 1100, "back"]]},
             {"say": "Ben gets `FAILURE`, and his other branch reads the key: `pod-a`. Exactly one caller wins.",
              "voice": "Ben gets failure, and his other branch reads the key: pod A. Exactly one caller wins.",
              "mark": ["ben"], "line": [4, 5, 6, 7], "set": {"pen": {"state": "out"}, "office": office("rev 4")},
              "move": [[BM, "req", 0], [BM, "back", 1100, "back"]], "notes": [["top", "one caller wins", "mint"]]},
         ]},
        {"part": 2, "title": "A loan with no renewal ends in DELETE",
         "chips": ["`lease grant 10`, then a put", "A watch prints PUT, then DELETE", "A watch is not linearizable"],
         "show": ALL, "set": dict(NIGHT, office=office("rev 4")),
         "code": {"title": "etcdctl lease and watch", "lines": cut("box3",
             "ectl lease grant 10",
             "lease 694da2947adf2609 granted with TTL(10s)",
             "ectl put --lease=...",
             "PUT",
             "/svc/payments/pod-a",
             "DELETE",
             "/svc/payments/pod-a")},
         "beats": [
             {"say": "In etcd, a session is a lease: a grant with a time to live. The client renews it with keep-alives.",
              "voice": "In E T C D, a session is a lease: a grant with a time to live. The client renews it with keep-alives.",
              "mark": ["glass"], "notes": [["top", "a lease: time to live", "plain"]]},
             {"say": "The box grants a lease of 10 seconds, puts Anna's address on it, and never renews it.",
              "voice": "The box grants a lease of ten seconds, puts Anna's address on it, and never renews it.",
              "mark": ["anna"], "line": [0, 1, 2], "move": [[AM, "req", 0]]},
             {"say": "Ben watches the keys of the payment copies. He sees the put, and when the lease ends, the delete.",
              "mark": ["ben"], "line": [3, 4, 5, 6], "move": [[BM, "back", 0, "back"], [BM, "back", 1400, "back"]],
              "notes": [["top", "PUT, then DELETE", "plain"]]},
             {"say": "Watch events come in revision order, never two times, and none is lost. In a healthy cluster, they come about 10 milliseconds after the change.",
              "voice": "Watch events come in revision order, never two times, and none is lost. In a healthy cluster, they come about ten milliseconds after the change.",
              "mark": ["ben"]},
             {"say": "A watch is not linearizable, but a read is, by default. A serializable read is faster, and it can be stale.",
              "mark": ["office"], "notes": [["top", "reads: linearizable", "mint"]]},
         ]},
        # ================= part 4: elect, then fence
        {"part": 3, "title": "The lowest create revision leads tonight",
         "chips": ["`etcdctl elect settlement`", "Revision 7 leads, 8 waits", "Each copy watches one key"],
         "show": ALL, "set": dict(NIGHT, office=office("rev 8")),
         "code": {"title": "The election box", "lines": cut("box4",
             "cand pod-a; sleep 1; cand pod-b; sleep 2",
             "\"Key\" : \"settlement/694da2947adf260d\"",
             "\"CreateRevision\" : 7",
             "\"Value\" : \"pod-a\"",
             "\"Key\" : \"settlement/694da2947adf2612\"",
             "\"CreateRevision\" : 8",
             "\"Value\" : \"pod-b\"")},
         "beats": [
             {"say": "Now the election itself. Each copy creates a key under one name, `settlement`, on its own lease.",
              "voice": "Now the election itself. Each copy creates a key under one name, settlement, on its own lease.",
              "mark": ["office"], "line": [0], "move": [[AM, "req", 0], [BM, "req", 300]]},
             {"say": "Anna's key got revision 7, and Ben's key got revision 8. The lowest create revision leads, so Anna gets the pen.",
              "voice": "Anna's key got revision seven, and Ben's key got revision eight. The lowest create revision leads, so Anna gets the pen.",
              "mark": ["anna"], "line": [1, 2, 3, 4, 5, 6], "set": {"pen": {"state": "out"}}, "move": [[AM, "mine", 0, "back"]],
              "notes": [["top", "revision 7 leads", "mint"]]},
             {"say": "Ben waits. Each other copy watches only the key just before its own.",
              "mark": ["ben"], "set": {"pen": {"state": "out"}}},
             {"say": "If each copy watches the leader, all copies wake up and ask at the same moment. One watch each wakes one copy.",
              "mark": ["nina"], "set": {"pen": {"state": "out"}}, "notes": [["top", "no herd of calls", "plain"]]},
         ]},
        {"part": 3, "title": "A crash costs a full lease: 55 seconds",
         "chips": ["`docker stop`, then `docker kill`", "Clean: 1 s. Crash: 55, 58, 58 s", "A short TTL: more false alarms"],
         "show": ALL, "set": dict(NIGHT, office=office("rev 8"), pen={"state": "out"}),
         "code": {"title": "The election box", "lines": cut("box4",
             "docker stop cons05-pod-a; sleep 1;",
             "settlement/694da2947adf2612",
             "pod-b",
             "cand pod-c; sleep 2",
             "date +%T; docker kill cons05-pod-b",
             "10:23:53",
             "10:24:48")},
         "beats": [
             {"say": "Anna stops cleanly. Her goodbye ends her lease, and Ben gets the pen within 1 second.",
              "voice": "Anna stops cleanly. Her goodbye ends her lease, and Ben gets the pen within one second.",
              "mark": ["ben"], "dim": ["anna"], "line": [0, 1, 2], "move": [[BM, "mine", 0, "back"]]},
             {"say": "Nina joins the line, and then Ben crashes with no goodbye. Make a guess: how long does Nina wait?",
              "mark": ["nina"], "dim": ["anna", "ben"], "line": [3, 4], "move": [[NM, "req", 0]]},
             {"say": "Nina got the pen after 55 seconds. Two more runs waited 58 seconds each.",
              "voice": "Nina got the pen after fifty-five seconds. Two more runs waited fifty-eight seconds each.",
              "mark": ["nina"], "dim": ["anna", "ben"], "line": [5, 6], "move": [[NM, "mine", 0, "back"]],
              "notes": [["top", "a crash: 55 s", "danger"]]},
             {"say": "The Go client gives each session a time to live of 60 seconds. A crash costs the rest of that lease.",
              "voice": "The Go client gives each session a time to live of sixty seconds. A crash costs the rest of that lease.",
              "mark": ["glass"]},
             {"say": "A shorter lease takes over faster, and it raises more false alarms. And what if the holder only froze?",
              "mark": ["glass"]},
         ]},
        {"part": 3, "title": "Trust in the pen lets a frozen leader write",
         "chips": ["A lease of 3,000 ms", "Frozen from 1,200 to 7,200 ms", "Jepsen: about 18% lost"],
         "show": ALL, "set": dict(NIGHT, office=office("lease")),
         "code": {"title": "ElectionTest.kt, with no fence", "lines": cut("etest",
             "w.sim.at(1_200) { a.pause(6_000) }",
             "val late = w.ledger.entries",
             "  .single { it.at == 7_200L }",
             "assertThat(late.writer).isEqualTo(\"pod-a\")",
             "assertThat(late.token).isEqualTo(1)",
             "assertThat(before.last().token)",
             "  ...isEqualTo(2)")},
         "beats": [
             {"say": "The first fix is to trust the pen: we hold the lock, so only we write.",
              "mark": ["pen"], "set": {"pen": {"state": "out"}}, "notes": [["top", "first fix: trust the pen", "danger"]]},
             {"say": "In the lab, Anna leads with a lease of 3,000 milliseconds. At 1,200 milliseconds, she freezes for six seconds.",
              "voice": "In the lab, Anna leads with a lease of three thousand milliseconds. At one thousand two hundred milliseconds, she freezes for six seconds.",
              "mark": ["anna"], "dim": ["anna"], "line": [0], "set": {"pen": {"state": "out"}}},
             {"say": "Her lease ends, and Ben leads and writes with token 2.",
              "voice": "Her lease ends, and Ben leads and writes with token two.",
              "mark": ["ben"], "dim": ["anna"], "set": {"pen": {"state": "out"}, "ledger": {"total": "2"}},
              "move": [[BM, "mine", 0, "back"], [BT, "write", 1000]]},
             {"say": "At 7,200 milliseconds, Anna wakes. She does not know that her lease ended, and she writes with token 1.",
              "voice": "At seven thousand two hundred milliseconds, Anna wakes. She does not know that her lease ended, and she writes with token one.",
              "mark": ["anna"], "line": [1, 2, 3, 4, 5, 6], "set": {"pen": {"state": "out"}, "ledger": {"total": "1"}},
              "move": [[AT, "write", 0]], "notes": [["top", "token 1 after token 2", "danger"]]},
             {"say": "With no check, the ledger takes it. Jepsen saw this in etcd locks and lost about 18% of the confirmed updates.",
              "voice": "With no check, the ledger takes it. Jepsen saw this in E T C D locks and lost about eighteen percent of the confirmed updates.",
              "mark": ["ledger"], "set": {"pen": {"state": "out"}, "ledger": {"total": "1"}}},
         ]},
        {"part": 3, "title": "The ledger refuses token 1 after token 2",
         "chips": ["`Ledger.append`", "Token 2 from 4,002 ms", "Token 1 at 7,200 ms: refused"],
         "callout": ["insight", "Rule", "The resource checks the token in the same atomic step as the write."],
         "flat": {"svg": SEQ_FENCE},
         "code": {"title": "Election.kt", "lines": cut("elect",
             "fun append(token: Long, writer: String)",
             "  if (token < highestToken) {",
             "    rejected++",
             "    return false",
             "  }",
             "  highestToken = token",
             "  entries += LedgerEntry(token, ...",
             "  return true")},
         "beats": [
             {"say": "The fix of Jepsen is a fencing token. The election gives it free: the create revision of the leader key.",
              "n": 1, "hi": ["m0"]},
             {"say": "Anna writes with token 1. Then she freezes at 1,200 milliseconds.",
              "voice": "Anna writes with token one. Then she freezes at one thousand two hundred milliseconds.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Her lease ends, and from 4,002 milliseconds Ben leads and writes with token 2. The ledger keeps 2 as the highest token.",
              "voice": "Her lease ends, and from four thousand two milliseconds Ben leads and writes with token two. The ledger keeps two as the highest token.",
              "n": 5, "hi": ["m2", "m3", "m4"], "line": [5, 6, 7]},
             {"say": "At 7,200 milliseconds, Anna's late write comes with token 1. The ledger refuses it, because 1 is lower than 2.",
              "voice": "At seven thousand two hundred milliseconds, Anna's late write comes with token one. The ledger refuses it, because one is lower than two.",
              "n": 7, "hi": ["m5", "m6"], "line": [1, 2, 3]},
             {"say": "Consensus gives out the revisions, so each new leader has a higher one. In the code, `Ledger.append` checks it.",
              "voice": "Consensus gives out the revisions, so each new leader has a higher one. In the code, ledger append checks it.",
              "n": 7, "line": [0, 1]},
         ]},
        {"part": 3, "title": "The check and the write are one statement",
         "chips": ["`UPDATE ... WHERE token <= :token`", "Token 8: 1 row. Token 7: 0 rows", "A separate check opens the gap"],
         "show": ALL, "set": dict(NIGHT, office=office("rev 8"), pen={"state": "out"}, ledger={"total": "8"}),
         "code": {"title": "The payout database", "lines": cut("worked",
             "UPDATE payout_fence SET token = :token",
             "  WHERE id = 1 AND token <= :token;",
             "fence = 8",
             "pod-a:  UPDATE ... WHERE token <= 7",
             "  -> 0 rows -> ROLLBACK, step down",
             "pod-b:  UPDATE ... WHERE token <= 8",
             "  -> 1 row  -> payouts written, COMMIT")},
         "beats": [
             {"say": "In a real payout database, one row keeps the highest token that it accepted. The check lives at the resource.",
              "mark": ["ledger"], "line": [0, 1]},
             {"say": "Each payout transaction moves that row first, in one conditional statement. Ben won with revision 8.",
              "voice": "Each payout transaction moves that row first, in one conditional statement. Ben won with revision eight.",
              "mark": ["ben"], "line": [2, 5, 6], "move": [[BT, "write", 0]]},
             {"say": "Ben's update changes one row, so his payouts commit. Anna's old token 7 changes no row, so she rolls back and steps down.",
              "voice": "Ben's update changes one row, so his payouts commit. Anna's old token, seven, changes no row, so she rolls back and steps down.",
              "mark": ["anna"], "line": [3, 4], "move": [[AT, "write", 0]], "notes": [["top", "0 rows: step down", "mint"]]},
             {"say": "A check in one statement and a write in the next opens the gap again. Does Kafka need such an office too?",
              "mark": ["ledger"], "notes": [["top", "check and write: one step", "mint"]]},
         ]},
        # ================= part 5: KRaft
        {"part": 4, "title": "Kafka keeps its office inside: KRaft",
         "chips": ["`kafka-metadata-quorum.sh`", "Epoch 1, high watermark 78", "Kafka 4.0: no ZooKeeper"],
         "show": INSIDE, "set": {"office": dict(office("leader"), name="node 2"), "node1": node("node1", "voter"),
                                 "node3": node("node3", "voter"), "ledger": {"total": "8"}},
         "code": {"title": "describe --status and --replication", "lines": cut("box5",
             "LeaderId:               2",
             "LeaderEpoch:            1",
             "HighWatermark:          78",
             "NodeId  ...  LogEndOffset  Lag  ...  Status",
             "2       ...  80            0    ...  Leader",
             "1       ...  80            0    ...",
             "3       ...  80            0    ...")},
         "beats": [
             {"say": "Kafka 4.0, from 18 March 2025, is the first major release with no ZooKeeper. Its controllers keep one log, and copy it with KRaft.",
              "voice": "Kafka four point oh, from the eighteenth of March twenty twenty-five, is the first major release with no Zookeeper. Its controllers keep one log, and copy it with K Raft.",
              "mark": ["office"], "notes": [["top", "KRaft: Raft inside Kafka", "sand"]]},
             {"say": "The design is KIP-595, and its words map to Raft: an epoch is a term. The high watermark is the commit point.",
              "voice": "The design is K I P five hundred ninety-five, and its words map to Raft: an epoch is a term. The high watermark is the commit point.",
              "mark": ["office"], "line": [1, 2]},
             {"say": "A voter can lead, and an observer only copies the log. Followers fetch from the leader, and each fetch also shows that they are alive.",
              "mark": ["node1"], "move": [[O1, "msg", 0, "back"], [O3, "msg", 150, "back"]]},
             {"say": "In the lab cluster of three nodes, node 2 led in epoch 1, with a high watermark of 78. Each log ended at offset 80.",
              "voice": "In the lab cluster of three nodes, node two led in epoch one, with a high watermark of seventy-eight. Each log ended at offset eighty.",
              "mark": ["office"], "line": [0, 1, 2, 3, 4, 5, 6], "notes": [["top", "epoch 1, watermark 78", "plain"]]},
         ]},
        {"part": 4, "title": "Stop the leader, and epoch 2 begins",
         "chips": ["`docker compose stop`", "Node 1 leads in epoch 2", "One node of three: no writes"],
         "show": INSIDE, "set": {"office": dict(office("leader"), name="node 2"), "node1": node("node1", "voter"),
                                 "node3": node("node3", "voter"), "ledger": {"total": "8"}},
         "code": {"title": "describe --status, and a create", "lines": cut("box5",
             "... stop kafka-2",
             "LeaderId:               1",
             "LeaderEpoch:            2",
             "HighWatermark:          96",
             "... stop kafka-3",
             "... --create --topic payments-test ...",
             "Error while executing topic command : ...",
             "  ... timed out at ...")},
         "beats": [
             {"say": "The box stops node 2, the leader. One second later, node 1 leads in epoch 2, and the high watermark is 96.",
              "voice": "The box stops node two, the leader. One second later, node one leads in epoch two, and the high watermark is ninety-six.",
              "mark": ["node1"], "line": [0, 1, 2, 3],
              "set": {"office": dict(office("stopped", clerk=False, bad=True), name="node 2"), "node1": node("node1", "leader")},
              "move": [[O1, "msg", 0]], "notes": [["top", "epoch 2, watermark 96", "mint"]]},
             {"say": "Then the box stops a second node. Make a guess: can the last node create a topic?",
              "mark": ["node3"], "line": [4],
              "set": {"office": dict(office("stopped", clerk=False, bad=True), name="node 2"),
                      "node1": node("node1", "stopped", clerk=False, bad=True)}},
             {"say": "No: the create failed after 60 seconds with a timeout. One node of three has no majority, so Raft takes no writes.",
              "voice": "No: the create failed after sixty seconds with a timeout. One node of three has no majority, so Raft takes no writes.",
              "mark": ["node3"], "line": [5, 6, 7],
              "set": {"office": dict(office("stopped", clerk=False, bad=True), name="node 2"),
                      "node1": node("node1", "stopped", clerk=False, bad=True), "node3": node("node3", "no write", bad=True)},
              "notes": [["top", "no majority: no writes", "danger"]]},
             {"say": "The four tools are inside Kafka too. Broker heartbeats are a session, each offset is a revision, and an older epoch is refused, like a lower token.",
              "mark": ["office"],
              "set": {"office": dict(office("stopped", clerk=False, bad=True), name="node 2"),
                      "node1": node("node1", "stopped", clerk=False, bad=True), "node3": node("node3", "no write", bad=True)}},
         ]},
        # ================= part 6: how coordination fails
        {"part": 5, "title": "One bad switch left etcd with no writes",
         "chips": ["etcd with three nodes", "Tied votes: read-only 6 minutes", "API at 75% for 6 h 33 min"],
         "flat": {"svg": SEQ_CF},
         "code": {"title": "Cloudflare, 2 November 2020", "lines": cut("text",
             "Node 1 heard no heartbeat,",
             "and it started elections",
             "Node 2 voted for node 3 each time,",
             "because it still heard node 3.",
             "The votes tied,",
             "Raft took no writes during the elections,",
             "so etcd was read-only.")},
         "beats": [
             {"say": "The office itself can stop. In November 2020, a switch at Cloudflare failed partly for six minutes.",
              "voice": "The office itself can stop. In November twenty twenty, a switch at Cloudflare failed partly for six minutes.",
              "n": 0},
             {"say": "In an etcd cluster of three nodes, node 1 lost node 3, the leader. It heard no heartbeat, and it voted for itself.",
              "voice": "In an E T C D cluster of three nodes, node one lost node three, the leader. It heard no heartbeat, and it voted for itself.",
              "n": 2, "hi": ["m0", "m1"], "line": [0, 1]},
             {"say": "Node 2 still heard node 3, so it voted for node 3 each time. The votes tied, again and again.",
              "voice": "Node two still heard node three, so it voted for node three each time. The votes tied, again and again.",
              "n": 5, "hi": ["m2", "m3", "m4"], "line": [2, 3, 4]},
             {"say": "Raft took no writes during the elections, so etcd was read-only.",
              "voice": "Raft took no writes in the elections, so E T C D was read only.",
              "n": 6, "hi": ["m5"], "line": [5, 6]},
             {"say": "A database tool got no health check through etcd and promoted a replica. A bug followed, and for 6 h 33 min, as few as 75% of API requests worked.",
              "voice": "A database tool got no health check through E T C D, and promoted a replica. After a bug, for six hours and thirty-three minutes, as few as seventy-five percent of A P I requests worked.",
              "n": 6},
         ]},
        {"part": 5, "title": "A client retry pays one batch two times",
         "chips": ["jetcd 0.6.0 to 0.8.2", "A committed write runs again", "Fix: `retryMaxAttempts(0)` and a key"],
         "callout": ["warn", "Rule", "Give each program a plan for no writes, and retry only with an idempotency key."],
         "show": ALL, "set": dict(NIGHT, office=office("etcd"), pen={"state": "out"}, ledger={"total": "8"}),
         "code": {"title": "Find the double payout", "lines": cut("box6",
             "payout batch-118 = sent",
             "jetcd 0.8.2 and default retries",
             "The first send committed.",
             "The second send runs the transaction again.",
             "Then jetcd reports a failure",
             "for a payout that went through.",
             "Set retryMaxAttempts(0), and retry",
             "with an idempotency key,")},
         "beats": [
             {"say": "The client library is part of the system too. Ben writes `payout batch-118 = sent` in one etcd transaction.",
              "voice": "The client library is part of the system too. Ben writes payout batch one one eight, sent, in one E T C D transaction.",
              "mark": ["ben"], "line": [0, 1], "move": [[BM, "req", 0]]},
             {"say": "The transaction commits, but the answer is lost. His client, jetcd, sends the transaction again.",
              "voice": "The transaction commits, but the answer is lost. His client, jet C D, sends the transaction again.",
              "mark": ["ben"], "line": [2, 3], "move": [[BM, "req", 0], [BM, "req", 1100]]},
             {"say": "In 2024, Jepsen found this in jetcd 0.6.0 to 0.8.2. A committed transaction ran two times, and some were reported as failed.",
              "voice": "In twenty twenty-four, Jepsen found this in jet C D, versions zero point six to zero point eight point two. A committed transaction ran two times, and some were reported as failed.",
              "mark": ["office"], "line": [4, 5], "notes": [["top", "a payout twice", "danger"]]},
             {"say": "The workaround: set `retryMaxAttempts(0)`. Then retry in your own code with an idempotency key, such as the batch id.",
              "voice": "The workaround: set retry max attempts to zero. Then retry in your own code with an idempotency key, such as the batch id.",
              "mark": ["ben"], "line": [6, 7], "notes": [["top", "your retry, with a key", "mint"]]},
             {"say": "Both failures teach one thing. Give each program a plan for six minutes with no writes, and test it.",
              "mark": ["office"]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["JDK 21 and Gradle", "12 tests fail, then pass", "No Docker for the lab"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note run_stubTest run_solutionTest",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.cons.l05.*'",
             "12 tests completed, 12 failed",
             "sim/src/main/kotlin/sfz/cons/l05/Coordinator.kt",
             "  Coordinator.create and Coordinator.expire",
             "sim/src/main/kotlin/sfz/cons/l05/Election.kt",
             "  Ledger.append in Election.kt",
             "  Candidate.campaign and Candidate.check",
             "./gradlew -q :sim:solutionTest --tests 'sfz.cons.l05.*'",
             "...its late write is refused() PASSED",
             "...tokens never go down and each token has one writer PASSED",
             "FencingPropertyTest runs 200 random minutes")}},
         "beats": [
             {"say": "Now do it on your own computer. The lab runs on a simulated clock, so it needs only JDK 21.",
              "voice": "Now do it on your own computer. The lab runs on a simulated clock, so it needs only J D K twenty-one.",
              "line": [0]},
             {"say": "From the `labs` folder, run the tests with Gradle. On the test Mac, all 12 tests failed at first.",
              "voice": "From the labs folder, run the tests with Gradle. On the test Mac, all twelve tests failed at first.",
              "line": [1, 2]},
             {"say": "Write `create` and `expire` in the coordinator. Then write the fenced ledger, and the campaign and check of a candidate.",
              "voice": "Write create and expire in the coordinator. Then write the fenced ledger, and the campaign and check of a candidate.",
              "line": [3, 4, 5, 6, 7]},
             {"say": "With the reference answer, all 12 tests passed. One test runs 200 random minutes of pauses and crashes against the fence.",
              "voice": "With the reference answer, all twelve tests passed. One test runs two hundred random minutes of pauses and crashes against the fence.",
              "line": [8, 9, 10, 11]},
         ]},
        {"part": 5, "title": "The next night, one copy pays once",
         "chips": ["Kubernetes, Kafka 4, Curator, jetcd", "The token is checked at the ledger", "Your client retries a payout"],
         "show": SHOP, "set": dict(NIGHT, office=office("office"), pen={"state": "out"}, ledger={"total": "9"}),
         "beats": [
             {"say": "The next night, Anna, Ben and Nina ask the office again. One copy gets the pen, and the ledger checks each token.",
              "mark": ["ledger"], "move": [[AM, "req", 0], [BM, "req", 150], [NM, "req", 300], [BT, "write", 1400]],
              "notes": [["top", "one payer, one token", "mint"]]},
             {"say": "You meet such an office in Kubernetes, which keeps its state in etcd. Kafka 4 has one inside, KRaft.",
              "voice": "You meet such an office in Kubernetes, which keeps its state in E T C D. Kafka four has one inside, K Raft.",
              "mark": ["office"]},
             {"say": "In a Java service, Apache Curator or jetcd gives you a leader election or a lock.",
              "voice": "In a Java service, Apache Curator or jet C D gives you a leader election or a lock.",
              "mark": ["ben"]},
             {"say": "In your code, look for the lease or session timeout: it is the time of a takeover after a crash.",
              "mark": ["glass"], "add": ["glass"], "notes": [["top", "your lease timeout?", "sand"]]},
             {"say": "Then check that the resource behind the lock checks a fencing token. And what does your client retry?",
              "mark": ["ledger"], "notes": [["top", "does the ledger check?", "sand"]]},
         ]},
    ],
}


ING_OK = {"fencing", "morning", "nothing", "thing", "string", "pending", "setting", "blocking"}


def checks(story=STORY):
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad, words = [], 0
    for s, st in enumerate(story["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        code = st.get("code") or (st.get("flat") or {}).get("code")
        if code:
            big = "code" in (st.get("flat") or {})
            w, n = (60, 14) if big else (44, 8)
            if len(code["lines"]) > n:
                bad.append(f"step {s + 1}: {len(code['lines'])} code lines")
            for l in code["lines"]:
                if len(l) > w:
                    bad.append(f"step {s + 1}: code line of {len(l)} characters: {l}")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\d", t):
                bad.append(f"step {s + 1} beat {b + 1}: a digit in the voice")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w_ in re.findall(r"\b\w+ing\b", t):
                if w_.lower() not in ING_OK:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w_!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words: {sent[:40]}")
            for n_ in bt.get("notes", []):
                if len(n_[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n_[1].split())} words: {n_[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in story["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cons-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
