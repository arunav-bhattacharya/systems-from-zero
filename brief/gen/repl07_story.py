#!/usr/bin/env python3
"""The story video of repl-07, "Leaderless replication: quorums, hinted handoff and read repair": writes
content/story/repl-07.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/repl07_stage.py):
the same coffee shop notebook at three branches with no head clerk, the same people and objects, and it plays alone.

The plan:
- The place: your card app keeps the balance of account A-1001 in the coffee shop notebook, copied at three branches, and no branch is the head clerk. You phone each new line through one telephone, the coordinator.
- The people: Anna (cass1), Ben (cass2) and Nina (cass3) keep the three copies. You make the calls.
- The stake: a payment needs the right balance. Wait for all three branches, and one closed branch stops each write. Wait for one, and a read at another branch gets an old balance.
- Steps 1 (part 1): three copies, no leader, N = 3; wait for all or wait for one; Dynamo in 2007 (300 ms for 99.9%); the newest timestamp wins; a real Cassandra 5.0.9 cluster (UN, 100.0%, getendpoints).
- Steps 2 (part 2): wait for two, ask two: R + W > N, one branch is in both groups (staleReadPossible); the table of choices and the levels ONE, QUORUM, ALL (cqlsh starts at ONE); cass3 down: QUORUM finds 7000, ALL is Unavailable (3 required, 2 alive); cass2 down too: QUORUM fails, ONE works, and the 7000 at R = 2 after W = 1 was luck.
- Steps 3 (part 3): a note on the door is a hint (max_hint_window 3h, best effort, the hint files named by host ID, cass3 reads 7000 and 6900); hints off, read repair at QUORUM (digest mismatch, read-repair-mutation, 7000 becomes 4000) with a sequence diagram and QuorumStore.read; anti-entropy with a Merkle tree, nodetool repair, gc_grace_seconds 864000.
- Steps 4 (part 4): cass3 frozen, a write of 3000 at ALL fails with WriteTimeout (2 of 3) and a read at ONE returns 3000; a sequence diagram and QuorumStore.write (TimedOut, no rollback); Unavailable is not tried, a timeout is unknown, the retry keeps its request key; the sloppy quorum, concurrent writes and an old backup; Dynamo saw two versions in 0.00057% of requests; how to do it on your computer; the return.
- The first fix that fails: wait for one and ask one (cqlsh starts at ONE). The write is fast, but a read can be old, and luck hides it.
- The turn: wait for two and ask two, so R + W > N and one branch is in both groups; a hint, read repair and a tree of hashes bring a stale copy back.
- The real thing: nodetool status, the cqlsh errors Unavailable and WriteTimeout, the trace of read repair, the hint files, and QuorumStore.write, read and staleReadPossible of the lab, in code panels.
- The cost or the limit: R + W > N is a rule about overlap. A failed write stays, a stand-in does not count, two concurrent writes lose one, an old backup answers old values, and a missed delete comes back after 10 days.
- The return: the next morning you read and write the balance at QUORUM, with one request key for each payment. In your code, look for the consistency level of each statement and for what your client does after a WriteTimeout.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from repl07_stage import STAGE          # noqa: E402
from flat import seq                    # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = ROOT / "brief/gen/runs/repl-07"
LESSON = json.loads((ROOT / "content/lessons/repl-07.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "store": (LAB / "solution/kotlin/sfz/repl/l07/QuorumStore.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/repl/l07/QuorumStoreTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
}
for f in RUN.glob("*.txt"):   # the measured lab output of this computer (brief/gen/runs/repl-07)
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


Y_T, T_A, T_B, T_N = "yt", "ta", "tb", "tn"
BASE = ["tel", "you", "anna", "ben", "nina"]


def desk(sign, bad=False, sleep=False):
    return {"sign": sign, "bad": bad, "sleep": sleep}


def signs(a, b, n, nbad=False, nsleep=False, bbad=False, bsleep=False):
    return {"anna": desk(a), "ben": desk(b, bbad, bsleep), "nina": desk(n, nbad, nsleep)}


START = signs("A-1001", "A-1001", "A-1001")
S7 = signs("7000", "7000", "7000")

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a stand-in desk for the sloppy quorum (no named person: the story keeps three names)
things["stand"] = {"kind": "ServiceDesk", "at": [7, -7], "phone": None, "name": "Stand-in node",
                   "opts": {"sign": "hint", "clerk": True, "skin": "medium", "hair": "#3b2a20"}}

SEQ_REPAIR = seq(["You", "Nina, cass3", "Anna, cass1"], [
    {"from": "You", "to": "Nina, cass3", "label": "SELECT at QUORUM"},
    {"from": "Nina, cass3", "to": "Nina, cass3", "label": "own copy: 7000"},
    {"from": "Nina, cass3", "to": "Anna, cass1", "label": "digest?"},
    {"from": "Anna, cass1", "to": "Nina, cass3", "label": "digest", "kind": "reply"},
    {"from": "Nina, cass3", "to": "Nina, cass3", "label": "Digest mismatch"},
    {"from": "Anna, cass1", "to": "Nina, cass3", "label": "full row: 4000", "kind": "reply"},
    {"from": "Nina, cass3", "to": "Nina, cass3", "label": "read-repair-mutation"},
    {"from": "Nina, cass3", "to": "You", "label": "4000", "kind": "reply"},
], label="Read repair at QUORUM: a digest that differs, the full row, a repair write, then the answer")

SEQ_TIMEOUT = seq(["You", "Coordinator", "Anna and Ben", "Nina"], [
    {"from": "You", "to": "Coordinator", "label": "3000 at ALL"},
    {"from": "Coordinator", "to": "Anna and Ben", "label": "write 3000"},
    {"from": "Anna and Ben", "to": "Coordinator", "label": "2 acks", "kind": "reply"},
    {"from": "Coordinator", "to": "Nina", "label": "write 3000"},
    {"from": "Coordinator", "to": "Coordinator", "label": "wait 2000 ms"},
    {"from": "Coordinator", "to": "You", "label": "WriteTimeout", "kind": "reply"},
    {"from": "You", "to": "Coordinator", "label": "SELECT at ONE"},
    {"from": "Coordinator", "to": "You", "label": "3000", "kind": "reply"},
], label="A write at ALL times out with two of three answers, and a later read at ONE returns it")

STORY = {
    "slug": "repl-07", "lesson": "repl-07", "section": 0,
    "title": "Three branches, no head clerk: quorums, hints and read repair",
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
        # ================= part 1: three copies and no leader
        {"part": 0, "title": "Three branches keep one balance, with no head clerk",
         "chips": ["Three copies of `A-1001`", "Any node takes a request", "Which copy is correct?"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "Your card app keeps the balance of account A-1001. A payment needs the correct balance.",
              "voice": "Your card app keeps the balance of account A one zero zero one. A payment needs the correct balance.",
              "mark": ["you"], "notes": [["top", "one balance: A-1001", "sand"]]},
             {"say": "The balance is in the coffee shop notebook, with a copy at three branches. Anna, Ben and Nina keep the copies.",
              "mark": ["anna", "nina"]},
             {"say": "No branch is the head clerk. You phone each new line through one telephone, to all three branches.",
              "mark": ["tel"], "move": [[Y_T, "req", 0], [T_A, "msg", 800], [T_B, "msg", 800], [T_N, "msg", 800]]},
             {"say": "In the code, each branch is a node with one copy, a replica. N is the number of replicas, here 3.",
              "voice": "In the code, each branch is a node with one copy, a replica. N is the number of replicas, here three.",
              "mark": ["ben"], "notes": [["top", "branch = replica", "sand"]]},
             {"say": "The telephone is the coordinator: the node that takes your request. Any node can be the coordinator.",
              "mark": ["tel"], "notes": [["top", "telephone = coordinator", "sand"]]},
         ]},
        {"part": 0, "title": "Wait for all three, or wait for one?",
         "chips": ["`W` = branches that confirm", "`W = 3` or `W = 1`", "A stop, or an old read"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "Before you hang up, how many branches must say written? That number is W.",
              "mark": ["you"], "notes": [["top", "W: how many confirm", "plain"]]},
             {"say": "Wait for all three, and each later read is safe. But each write is as slow as the slowest branch.",
              "mark": ["tel"], "move": [[T_A, "back", 0, "back"], [T_B, "back", 300, "back"], [T_N, "back", 1500, "back"]],
              "notes": [["top", "W = 3: safe, slow", "plain"]]},
             {"say": "Then Nina closes for lunch. With W equal to three, nothing can be written.",
              "voice": "Then Nina closes for lunch. With W equal to three, nothing can be written.",
              "mark": ["nina"], "set": signs("A-1001", "A-1001", "A-1001", nsleep=True),
              "notes": [["right", "one closed: no write", "danger"]]},
             {"say": "So you try a first fix: wait for one. The write is fast, and almost always possible.",
              "mark": ["anna"], "set": signs("7000", "A-1001", "A-1001"),
              "move": [[T_A, "msg", 0], [T_A, "back", 800, "back"]], "notes": [["left", "W = 1: fast", "plain"]]},
             {"say": "But a read that asks Ben gets the old line. Make a guess: how do you get both speed and a correct read?",
              "mark": ["ben"], "set": signs("7000", "A-1001", "A-1001", bbad=True),
              "move": [[T_B, "back", 0, "back"]], "notes": [["left", "Ben: the old line", "danger"]]},
         ]},
        {"part": 0, "title": "No leader means no election and no slow leader",
         "chips": ["Dynamo, 2007", "300 ms for 99.9%", "A fast clock decides"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "Amazon built this design in 2007 for its shopping cart, and called it Dynamo.",
              "voice": "Amazon built this design in two thousand seven for its shopping cart, and called it Dynamo.",
              "mark": ["tel"], "notes": [["top", "Dynamo, 2007", "plain"]]},
             {"say": "The target was a response within 300 milliseconds for 99.9% of requests.",
              "voice": "The target was a response within three hundred milliseconds for ninety-nine point nine percent of requests.",
              "mark": ["you"], "notes": [["top", "300 ms for 99.9%", "plain"]]},
             {"say": "With no leader, no election starts when a node dies. One slow node does not slow each write.",
              "mark": ["nina"], "notes": [["right", "no election", "mint"]]},
             {"say": "When two copies differ on a read, each line carries the time of its write, and the newest wins.",
              "mark": ["anna", "ben"], "notes": [["top", "the newest timestamp wins", "plain"]]},
             {"say": "Cassandra calls this rule last write wins. Cassandra, ScyllaDB and Riak follow the same design.",
              "voice": "Cassandra calls this rule last write wins. Cassandra, Scylla D B and Riak follow the same design.",
              "mark": ["tel"], "notes": [["top", "last write wins", "sand"]]},
         ]},
        {"part": 0, "title": "A real cluster: three nodes, three copies",
         "chips": ["Cassandra 5.0.9 in Docker", "`UN`, each owns 100.0%", "Give Docker about 3 GB"],
         "show": BASE, "set": START,
         "code": {"title": "nodetool, on the test Mac", "lines": cut("box1",
             "nodetool status payments",
             "UN  172.22.0.2  95.89 KiB   16      100.0%",
             "UN  172.22.0.3  85.09 KiB   16      100.0%",
             "UN  172.22.0.4  119.67 KiB  16      100.0%",
             "...getendpoints payments balances A-1001")},
         "beats": [
             {"say": "On your computer, the lab starts three real Cassandra 5.0.9 nodes in Docker. Their names are cass1, cass2 and cass3.",
              "voice": "On your computer, the lab starts three real Cassandra five point zero point nine nodes in Docker. Their names are cass one, cass two and cass three.",
              "mark": ["anna", "ben"], "line": [0]},
             {"say": "The tool `nodetool status` shows each node as UN: up and normal.",
              "voice": "The tool node tool status shows each node as U N: up and normal.",
              "mark": ["nina"], "line": [1, 2, 3], "notes": [["top", "UN: up and normal", "plain"]]},
             {"say": "Each node owns 100.0% of the rows. With three copies on three nodes, each node holds one copy.",
              "voice": "Each node owns one hundred percent of the rows. With three copies on three nodes, each node holds one copy.",
              "mark": ["anna", "nina"], "line": [1, 2, 3], "notes": [["top", "each owns 100.0%", "plain"]]},
             {"say": "And `getendpoints` lists the three addresses that hold A-1001. So how many must answer?",
              "voice": "And get endpoints lists the three addresses that hold A one zero zero one. So how many must answer?",
              "mark": ["tel"], "line": [4]},
         ]},
        # ================= part 2: R + W > N
        {"part": 1, "title": "Two plus two does not fit in three",
         "chips": ["`N = 3, W = 2, R = 2`", "One replica is in both groups", "`R + W <= N` can miss"],
         "show": BASE, "set": S7,
         "code": {"title": "QuorumStore.kt", "lines": cut("store",
             "fun staleReadPossible(n: Int, r: Int, ...",
             "  val writeSets = subsets(all, w)",
             "  val readSets = subsets(all, r)",
             "  return writeSets.any { ws ->",
             "    readSets.any { rs ->",
             "      rs.none { it in ws } } }")},
         "beats": [
             {"say": "Now wait for two branches, and ask two branches on each read. R is the number of replicas that a read asks.",
              "mark": ["tel"], "move": [[T_A, "msg", 0], [T_B, "msg", 0], [T_A, "back", 900, "back"], [T_B, "back", 900, "back"]],
              "notes": [["top", "W=2, R=2", "plain"]]},
             {"say": "Two plus two is four, and four different branches do not fit into three.",
              "mark": ["anna", "nina"], "move": [[T_A, "back", 0, "back"], [T_N, "back", 0, "back"]]},
             {"say": "So at least one branch is in both groups, and it has the write. Anna is that branch here.",
              "mark": ["anna"], "notes": [["left", "in both groups", "mint"]]},
             {"say": "A group that overlaps each other such group is a quorum. The rule is R plus W greater than N.",
              "mark": ["tel"], "notes": [["top", "R+W>N: a quorum", "sand"]]},
             {"say": "The lab checks the rule by brute force. It tries each write group and each read group, and looks for a pair with no branch in common.",
              "mark": ["tel"], "line": [0, 1, 2, 3, 4, 5]},
         ]},
        {"part": 1, "title": "Each request chooses ONE, QUORUM or ALL",
         "chips": ["`CONSISTENCY QUORUM`: 2 of 3", "Dynamo services use (3, 2, 2)", "`cqlsh` starts at `ONE`"],
         "show": BASE, "set": S7,
         "code": {"title": "cqlsh, from the labs folder", "lines": cut("box2",
             "CONSISTENCY ONE;",
             "UPDATE payments.balances",
             "  SET balance_minor = 7000",
             "  WHERE account_id = 'A-1001';",
             "CONSISTENCY QUORUM;",
             "SELECT * FROM payments.balances",
             "CONSISTENCY ALL;")},
         "beats": [
             {"say": "Other pairs work too: W of one and R of three gives fast writes. W of three and R of one gives fast reads.",
              "mark": ["anna", "ben"], "notes": [["top", "1+3 or 3+1", "plain"]]},
             {"say": "The Dynamo paper says that its services usually use N of three, R of two and W of two.",
              "mark": ["tel"], "notes": [["top", "usual: (3, 2, 2)", "mint"]]},
             {"say": "In Cassandra, each request chooses a consistency level: `ONE`, `QUORUM` for two of three, or `ALL`.",
              "voice": "In Cassandra, each request chooses a consistency level: one, quorum for two of three, or all.",
              "mark": ["you"], "line": [0, 4, 6]},
             {"say": "Here the write goes at `ONE`, and the read at `QUORUM`.",
              "voice": "Here the write goes at level one, and the read at quorum.",
              "mark": ["you"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "On the test Mac, the shell `cqlsh` started at `ONE`. Until you choose, R and W are both one.",
              "voice": "On the test Mac, the C Q L shell started at level one. Until you choose, R and W are both one.",
              "mark": ["tel"], "line": [0], "notes": [["top", "cqlsh starts at ONE", "danger"]]},
         ]},
        {"part": 1, "title": "With Nina closed, QUORUM works and ALL refuses",
         "chips": ["`cass3` stopped", "`QUORUM` reads 7000", "`ALL`: `Unavailable`, 2 alive"],
         "show": BASE, "set": signs("7000", "7000", "A-1001", nsleep=True),
         "code": {"title": "Output, cass3 stopped", "lines": cut("box2",
             "DN  172.22.0.4  119.67 KiB  16      100.0%",
             "Consistency level set to QUORUM.",
             "     A-1001 |          7000",
             "Consistency level set to ALL.",
             "... Unavailable ...",
             "'required_replicas': 3,",
             "'alive_replicas': 2}")},
         "beats": [
             {"say": "Now stop cass3: Nina closes. The status shows her node as DN, down.",
              "voice": "Now stop cass three: Nina closes. The status shows her node as D N, down.",
              "mark": ["nina"], "line": [0], "notes": [["right", "cass3: down", "danger"]]},
             {"say": "You write 7000 at `ONE`, and read at `QUORUM`. Make a guess first: the read finds 7000.",
              "voice": "You write seven thousand at level one, and read at quorum. Make a guess first: the read finds seven thousand.",
              "mark": ["anna", "ben"], "line": [1, 2],
              "move": [[T_A, "back", 0, "back"], [T_B, "back", 0, "back"]], "notes": [["top", "QUORUM: 7000", "mint"]]},
             {"say": "Then you read at `ALL`. It fails at once with an unavailable error: 3 replicas required, 2 alive.",
              "voice": "Then you read at level all. It fails at once with an unavailable error: three replicas required, two alive.",
              "mark": ["tel"], "line": [3, 4, 5, 6], "notes": [["top", "ALL: Unavailable", "danger"]]},
             {"say": "Unavailable means that the coordinator did not try. It knew that too few replicas were up.",
              "mark": ["tel"], "line": [4], "notes": [["top", "Unavailable: not tried", "plain"]]},
         ]},
        {"part": 1, "title": "With two branches closed, only ONE still works",
         "chips": ["`cass2` stopped too", "`QUORUM`: 2 required, 1 alive", "The 7000 was luck"],
         "show": BASE, "set": signs("7000", "7000", "A-1001", nsleep=True, bsleep=True),
         "code": {"title": "Output, cass2 stopped too", "lines": cut("box2",
             "Cannot achieve consistency level QUORUM",
             "'required_replicas': 2, 'alive_replicas': 1}",
             "Consistency level set to ONE.",
             "     A-1001 |          7000",
             "Cannot achieve consistency level QUORUM",
             "Consistency level set to ONE.")},
         "beats": [
             {"say": "Then Ben closes too. A read at `QUORUM` fails: 2 replicas required, 1 alive.",
              "voice": "Then Ben closes too. A read at quorum fails: two replicas required, one alive.",
              "mark": ["ben"], "line": [0, 1], "notes": [["left", "Ben: down", "danger"]]},
             {"say": "A read at `ONE` still works, and Anna answers 7000. A write at `QUORUM` fails.",
              "voice": "A read at level one still works, and Anna answers seven thousand. A write at quorum fails.",
              "mark": ["anna"], "line": [2, 3, 4], "move": [[T_A, "back", 0, "back"]]},
             {"say": "Last, you write account A-2002 at `ONE`. Only Anna takes that line.",
              "voice": "Last, you write account A two zero zero two at level one. Only Anna takes that line.",
              "mark": ["anna"], "line": [5], "move": [[T_A, "msg", 0]], "notes": [["left", "A-2002: only Anna", "plain"]]},
             {"say": "Look again at the read of 7000 before. The write at `ONE` reached both open branches, but `ONE` promised only one.",
              "voice": "Look again at the read of seven thousand before. The write at level one reached both open branches, but level one promised only one.",
              "mark": ["ben"], "notes": [["top", "the 7000 was luck", "danger"]]},
             {"say": "So R plus W greater than N is the rule, not luck. And what does Nina miss while she is closed?",
              "mark": ["nina"]},
         ]},
        # ================= part 3: hints, read repair, anti-entropy
        {"part": 2, "title": "A note on the door carries the missed lines",
         "chips": ["Hinted handoff", "`max_hint_window: 3h`", "Hints are best effort"],
         "show": BASE + ["door"], "set": signs("7000", "7000", "A-1001", nsleep=True, bsleep=True),
         "code": {"title": "The hints folder on cass1", "lines": cut("box3 text",
             "max_hint_window: 3h",
             "ls /var/lib/cassandra/hints",
             "3df06ac7-b24b-42a9-9669-e1494e077ff4...",
             "631c784f-2c45-468b-b90c-d83745ad2ff6...",
             "cass3 read A-1001 7000 and A-2002 6900")},
         "beats": [
             {"say": "While Nina is closed, the coordinator keeps her missed lines as a note on her door.",
              "mark": ["door"], "notes": [["right", "a note for Nina", "sand"]]},
             {"say": "In the code, the note is a hint. This way to catch up is hinted handoff.",
              "mark": ["door"], "line": [0], "notes": [["top", "note = hint", "sand"]]},
             {"say": "On the test Mac, cass1 kept one hints file for each closed node. Each file name starts with the host id of that node.",
              "voice": "On the test Mac, cass one kept one hints file for each closed node. Each file name starts with the host id of that node.",
              "mark": ["anna"], "line": [1, 2, 3]},
             {"say": "Ben and Nina open again. The files go, and Nina reads 7000 and 6900.",
              "voice": "Ben and Nina open again. The files go, and Nina reads seven thousand and six thousand nine hundred.",
              "mark": ["nina"], "line": [4], "remove": ["door"], "set": S7, "move": [[T_N, "msg", 0]],
              "notes": [["right", "Nina caught up", "mint"]]},
             {"say": "A hint is best effort. The lab keeps hints for 3 hours at most, so a longer closure gets no notes.",
              "voice": "A hint is best effort. The lab keeps hints for three hours at most, so a longer closure gets no notes.",
              "mark": ["tel"], "line": [0], "notes": [["top", "3 hours at most", "danger"]]},
         ]},
        {"part": 2, "title": "A quorum read repairs the old copy",
         "chips": ["Hints off, `cass3` stale", "`ONE` reads 7000, `QUORUM` 4000", "Only the asked replicas"],
         "show": BASE, "set": signs("4000", "4000", "7000", nbad=True),
         "code": {"title": "Traces on cass3, trimmed", "lines": cut("box3",
             "ONE on cass3:     A-1001 | 7000",
             " Read 1 live rows and 0 tombstone cells",
             "QUORUM on cass3:  A-1001 | 4000",
             " reading digest from /172.22.0.2:7000",
             " Digest mismatch: Mismatch for key...",
             " Sending read-repair-mutation to...",
             "ONE on cass3:     A-1001 | 4000")},
         "beats": [
             {"say": "Now switch hints off, and close Nina again. You write 4000 at `ONE`, and Nina misses it.",
              "voice": "Now switch hints off, and close Nina again. You write four thousand at level one, and Nina misses it.",
              "mark": ["nina"], "notes": [["right", "Nina: old 7000", "danger"]]},
             {"say": "Nina opens. A read at `ONE` on her node returns 7000, and each trace line comes from her node.",
              "voice": "Nina opens. A read at level one on her node returns seven thousand, and each trace line comes from her node.",
              "mark": ["nina"], "line": [0, 1]},
             {"say": "Then a read at `QUORUM` on her node. Anna sends a digest, a short hash of her answer.",
              "voice": "Then a read at quorum on her node. Anna sends a digest, a short hash of her answer.",
              "mark": ["anna"], "line": [2, 3], "move": [[T_A, "back", 0, "back"]]},
             {"say": "The digests differ. The coordinator takes the newest row, writes it back to Nina, and answers 4000.",
              "voice": "The digests differ. The coordinator takes the newest row, writes it back to Nina, and answers four thousand.",
              "mark": ["nina"], "line": [4, 5], "set": signs("4000", "4000", "4000"), "move": [[T_N, "write", 0]],
              "notes": [["right", "repaired: 4000", "mint"]]},
             {"say": "This is read repair. The next read at `ONE` on her node returns 4000 too.",
              "voice": "This is read repair. The next read at level one on her node returns four thousand too.",
              "mark": ["nina"], "line": [6], "set": signs("4000", "4000", "4000"), "notes": [["top", "read repair", "sand"]]},
         ]},
        {"part": 2, "title": "The repair happens before the answer",
         "chips": ["`QuorumStore.read`", "Newest of the R answers", "Stale askers get the newest"],
         "flat": {"svg": SEQ_REPAIR},
         "code": {"title": "QuorumStore.kt", "lines": cut("store",
             "val asked = order.map(::replica)",
             "  .filter { it.up }.take(r)",
             "val newest = asked.mapNotNull {...",
             "  .maxByOrNull { it.timestamp }",
             "val stale = asked.filter {...",
             "stale.forEach { storeIfNewer(it, key,...")},
         "beats": [
             {"say": "Here is the order. You ask Nina at `QUORUM`, and she reads her own copy: 7000.",
              "voice": "Here is the order. You ask Nina at quorum, and she reads her own copy: seven thousand.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Anna sends only a digest. Nina compares it, and the two digests do not match.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "Nina gets the full row, 4000, and writes it to her copy. Then she answers you.",
              "voice": "Nina gets the full row, four thousand, and writes it to her copy. Then she answers you.",
              "n": 8, "hi": ["m5", "m6", "m7"]},
             {"say": "At `QUORUM`, the docs say that the answer waits until the repair is done.",
              "voice": "At quorum, the docs say that the answer waits until the repair is done.",
              "n": 8, "hi": ["m6"]},
             {"say": "In the lab, `read` asks the first R replicas that are up, and keeps the newest timestamp.",
              "voice": "In the lab, the read function asks the first R replicas that are up, and keeps the newest timestamp.",
              "n": 8, "line": [0, 1, 2, 3]},
             {"say": "Then it repairs each stale replica that it asked. A replica that it did not ask stays stale.",
              "n": 8, "line": [4, 5]},
         ]},
        {"part": 2, "title": "A tree of hashes finds rows that nobody reads",
         "chips": ["Anti-entropy: `nodetool repair`", "A Merkle tree of hashes", "`gc_grace_seconds`: 10 days"],
         "show": BASE, "set": signs("4000", "4000", "4000"),
         "code": {"title": "Repair and its deadline", "lines": cut("text",
             "nodetool repair",
             "gc_grace_seconds = 864000")},
         "beats": [
             {"say": "Read repair fixes only a row that somebody reads. For the other rows, the branches compare their whole copies.",
              "mark": ["anna", "nina"], "move": [[T_A, "back", 0, "back"], [T_N, "back", 0, "back"]]},
             {"say": "They use a Merkle tree, a tree of hashes. Each leaf is the hash of some keys, and each parent is the hash of its children.",
              "mark": ["anna", "nina"], "notes": [["top", "a tree of hashes", "plain"]]},
             {"say": "When two roots differ, the branches walk down only the parts that differ. This is anti-entropy.",
              "mark": ["nina"], "notes": [["top", "anti-entropy", "sand"]]},
             {"say": "In Cassandra, it is `nodetool repair`, and operators run it on a schedule.",
              "voice": "In Cassandra, it is node tool repair, and operators run it on a schedule.",
              "mark": ["ben"], "line": [0]},
             {"say": "The schedule has a deadline. The table showed `gc_grace_seconds` of 864000, which is 10 days.",
              "voice": "The schedule has a deadline. The table showed a grace period of eight hundred sixty-four thousand seconds, which is ten days.",
              "mark": ["ben"], "line": [1], "notes": [["top", "deadline: 10 days", "danger"]]},
             {"say": "A node that misses a delete for longer can bring the deleted row back. And what about a write that half works?",
              "mark": ["nina"], "notes": [["right", "a deleted row returns", "danger"]]},
         ]},
        # ================= part 4: where R + W > N does not protect you
        {"part": 3, "title": "A write at ALL fails, and still stays",
         "chips": ["`cass3` paused", "`WriteTimeout`: 2 of 3", "`ONE` reads 3000"],
         "show": BASE, "set": signs("M 0", "M 0", "M 0", nsleep=True),
         "code": {"title": "Output, cass3 paused", "lines": cut("box4 text",
             "...pause cass3",
             "CONSISTENCY ALL;",
             "  SET balance_minor = 3000",
             "write_request_timeout: 2000ms",
             "WriteTimeout: Error from server: code=1100",
             "'required_responses': 3,",
             "'received_responses': 2,",
             "     M-0042 |          3000")},
         "beats": [
             {"say": "Now the signs show the shop account M-0042. Docker freezes Nina's node, but the other branches still think that it is open.",
              "voice": "Now the signs show the shop account M zero zero four two. Docker freezes the node of Nina, but the other branches still think that it is open.",
              "mark": ["nina"], "line": [0], "notes": [["right", "frozen, not closed", "danger"]]},
             {"say": "You write 3000 at `ALL`. Anna and Ben store it, and Nina never answers.",
              "voice": "You write three thousand at level all. Anna and Ben store it, and Nina never answers.",
              "mark": ["you"], "line": [1, 2], "set": signs("M 3000", "M 3000", "M 0", nsleep=True),
              "move": [[Y_T, "req", 0], [T_A, "msg", 700], [T_B, "msg", 700], [T_N, "msg", 700],
                       [T_A, "back", 1600, "back"], [T_B, "back", 1600, "back"]]},
             {"say": "After 2000 milliseconds, the write fails with a write timeout: 3 responses required, 2 received.",
              "voice": "After two thousand milliseconds, the write fails with a write timeout: three responses required, two received.",
              "mark": ["tel"], "line": [3, 4, 5, 6], "set": signs("M 3000", "M 3000", "M 0", nsleep=True),
              "move": [[Y_T, "back", 0, "back"]], "notes": [["top", "WriteTimeout: 2 of 3", "danger"]]},
             {"say": "Make a guess: what does a read at `ONE` return now? It returns 3000, because nothing undid the two copies.",
              "voice": "Make a guess: what does a read at level one return now? It returns three thousand, because nothing undid the two copies.",
              "mark": ["anna", "ben"], "line": [7], "set": signs("M 3000", "M 3000", "M 0", nsleep=True),
              "move": [[T_A, "back", 0, "back"]], "notes": [["left", "failed, and kept", "danger"]]},
         ]},
        {"part": 3, "title": "A timeout means tried, with an unknown result",
         "chips": ["`WriteResult.TimedOut`", "No rollback", "A retry with a new id writes twice"],
         "flat": {"svg": SEQ_TIMEOUT},
         "code": {"title": "QuorumStore.kt", "lines": cut("store",
             "if (replicas.count { it.up } < w)",
             "  return WriteResult.Unavailable",
             "val version = Versioned(value, ++clock)",
             "  if (!rep.up || rep.name !in reaches)...",
             "  storeIfNewer(rep, key, version)",
             "  acks++",
             "return if (acks >= w) WriteResult.Ok(acks)",
             "  else WriteResult.TimedOut(acks)")},
         "beats": [
             {"say": "Here is the order. The coordinator sends the write, and two branches confirm.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "Nina never answers. After the timeout, you get the error, but the two copies stay.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "In the lab, `write` refuses with `Unavailable` before it stores anything. That error means not tried.",
              "voice": "In the lab, the write function refuses as unavailable before it stores anything. That error means not tried.",
              "n": 6, "line": [0, 1]},
             {"say": "Else it stores on each replica that it reaches. With too few acks, it returns `TimedOut`, and it undoes nothing.",
              "voice": "Else it stores on each replica that it reaches. With too few acks, it returns timed out, and it undoes nothing.",
              "n": 6, "line": [2, 3, 4, 5, 6, 7]},
             {"say": "The usual mistake is to retry with a new id. The first write can already be on two branches, so the payment goes in two times.",
                            "n": 8, "hi": ["m6", "m7"]},
             {"say": "So give each write a request key, and make the retry repeat the same key. Then a second run does no harm.",
              "n": 8, "hi": ["m5"]},
         ]},
        {"part": 3, "title": "Three more cases break the promise",
         "chips": ["A stand-in, a race, a backup", "Two versions: 0.00057%", "Last write wins drops one"],
         "show": BASE + ["stand"], "set": signs("4000", "4000", "4000", nsleep=True),
         "code": {"title": "QuorumStore.kt", "lines": cut("store",
             "val old = rep.data[key]",
             "if (old == null ||...",
             "...old.timestamp < version.timestamp)...",
             "...rep.data[key] = version")},
         "beats": [
             {"say": "First, a sloppy quorum. When Nina is closed, Dynamo writes to a stand-in node, and the stand-in counts toward W.",
              "mark": ["stand"], "notes": [["top", "a sloppy quorum", "sand"]]},
             {"say": "A later read of the home branches can miss that write. Cassandra refused `QUORUM` with one node alive, so its hints did not count.",
              "voice": "A later read of the home branches can miss that write. Cassandra refused quorum with one node alive, so its hints did not count.",
              "mark": ["stand"], "notes": [["top", "hints do not count", "plain"]]},
             {"say": "Second, two concurrent writes. Both succeed, and each replica keeps the higher timestamp.",
              "mark": ["anna", "ben"], "remove": ["stand"], "line": [0, 1, 2, 3]},
             {"say": "The other write is gone with no error, and a fast clock decides which one.",
              "mark": ["anna", "ben"], "line": [2], "notes": [["top", "one write lost", "danger"]]},
             {"say": "Third, a replica restored from an old backup answers old values with valid timestamps, until repair runs.",
              "mark": ["nina"], "notes": [["right", "an old backup", "danger"]]},
             {"say": "How often do versions clash? Over one day, two versions of a cart came in 0.00057% of requests.",
              "voice": "How often do versions clash? Over one day, two versions of a cart came in zero point zero zero zero five seven percent of requests.",
              "mark": ["tel"], "notes": [["top", "two versions: 0.00057%", "plain"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "9 tests fail, then pass", "About 3 GB for Docker"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("box1 box4 text run_stubTest run_solutionTest",
             "docker compose -f env/cassandra-cluster.yml up -d --wait",
             "...exec cass1 cqlsh -f /sfz/nosql-06-balances.cql",
             "...exec cass1 nodetool status payments",
             "./gradlew :nosql:test --tests 'sfz.repl.l07.*'",
             "9 tests completed, 9 failed",
             "labs/nosql/src/main/kotlin/sfz/repl/l07/QuorumStore.kt",
             "W=1 then R=1 can return a stale value()",
             "with R + W greater than N every read sees...",
             "tests=\"9\" skipped=\"0\" failures=\"0\" errors=\"0\"",
             "docker compose -f env/cassandra-cluster.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the three nodes, and load the balances with `cqlsh`.",
              "voice": "Now do it on your own computer. From the labs folder, start the three nodes, and load the balances with the C Q L shell.",
              "line": [0, 1, 2]},
             {"say": "Each node has a limit of 1 GB of memory, so give Docker about 3 GB.",
              "voice": "Each node has a limit of one gigabyte of memory, so give Docker about three gigabytes.",
              "line": [0]},
             {"say": "The lab is a model in memory, and it needs no Docker. Run its tests: all 9 failed at first.",
              "voice": "The lab is a model in memory, and it needs no Docker. Run its tests: all nine failed at first.",
              "line": [3, 4]},
             {"say": "Write `write`, `read` and `staleReadPossible` in `QuorumStore.kt`.",
              "voice": "Write the functions write, read, and stale read possible, in quorum store dot K T.",
              "line": [5]},
             {"say": "With the reference answer, all 9 tests passed, also the test that every read sees the last confirmed write.",
              "voice": "With the reference answer, all nine tests passed, also the test that every read sees the last confirmed write.",
              "line": [6, 7, 8]},
             {"say": "Last, stop the cluster and delete its data with `down -v`.",
              "voice": "Last, stop the cluster and delete its data with down, dash V.",
              "line": [9]},
         ]},
        {"part": 3, "title": "Back at the branches, the balance is safe",
         "chips": ["`QUORUM` on both sides", "One request key for each payment", "`ONE` only where old is fine"],
         "show": BASE, "set": signs("4000", "4000", "4000"),
         "code": {"title": "In your service", "lines": cut("box2 text",
             "CONSISTENCY QUORUM;",
             "SELECT * FROM payments.balances",
             "nodetool repair",
             "gc_grace_seconds = 864000")},
         "beats": [
             {"say": "The next morning, you read and write the balance at `QUORUM`. Two branches answer each call.",
              "voice": "The next morning, you read and write the balance at quorum. Two branches answer each call.",
              "mark": ["you"], "line": [0, 1],
              "move": [[Y_T, "req", 0], [T_A, "msg", 700], [T_B, "msg", 700], [T_A, "back", 1500, "back"], [T_B, "back", 1500, "back"]],
              "notes": [["top", "QUORUM on both sides", "mint"]]},
             {"say": "Each payment carries one request key. After a timeout, the retry sends the same key.",
              "mark": ["tel"], "notes": [["top", "same key on a retry", "mint"]]},
             {"say": "Daily totals that a job rebuilds can stay at `ONE`. An old read there costs nothing.",
              "voice": "Daily totals that a job rebuilds can stay at level one. An old read there costs nothing.",
              "mark": ["ben"], "notes": [["left", "ONE: daily totals", "plain"]]},
             {"say": "In your code, look for the consistency level of each statement. A driver has its own default.",
              "mark": ["you"], "line": [0], "notes": [["top", "which level, each statement?", "sand"]]},
             {"say": "Then look for what your client does after a write timeout. And check that repair runs on each node within the grace period.",
              "mark": ["tel"], "line": [2, 3], "notes": [["top", "a timeout: maybe done", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "setting", "something", "anything", "bring", "shopping"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        code = (st.get("code") or {}).get("lines", [])
        if len(code) > 8:
            bad.append(f"step {s + 1}: {len(code)} lines in the code panel")
        for l in code:
            if len(l) > 44:
                bad.append(f"step {s + 1}: a code line of {len(l)} characters: {l}")
        fl = (st.get("flat") or {}).get("code", {}).get("lines", [])
        for l in fl:
            if len(l) > 60:
                bad.append(f"step {s + 1}: a flat code line of {len(l)} characters: {l}")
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
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
            for i in bt.get("line", []):
                lines = code or fl
                if i >= len(lines):
                    bad.append(f"step {s + 1} beat {b + 1}: no code line {i}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/repl-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
