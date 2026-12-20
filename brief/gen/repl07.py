"""Lesson repl-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/repl07.py

The running example: the balance of the café account A-1001 (in cents, 10000 = 100.00) on a three-node Cassandra 5.0.9
cluster (labs/env/cassandra-cluster.yml, keyspace `payments`, three copies of each row), and the in-memory quorum model of
the lab (labs/nosql/src/main/kotlin/sfz/repl/l07/QuorumStore.kt). Each number and each output in the text comes from a run
on the test Mac or from a source that the text names. The runs are listed in brief/retrofit/repl-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import sequence, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
CC = "docker compose -f env/cassandra-cluster.yml"
DYNAMO = "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"
CASS = "https://cassandra.apache.org/doc/5.0/cassandra/managing/operating/"


def sh(title, lines):
    """The shell commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "bash", "title": title, "src": "\n".join(lines).strip() + "\n"}


def kt_fun(path, name):
    """One member function of a Kotlin file, with its KDoc, read from disk."""
    lines = read(path).splitlines()
    start = next(i for i, l in enumerate(lines) if l.lstrip().startswith(f"fun {name}("))
    while start > 0 and lines[start - 1].strip().startswith(("/**", "*", "*/")):
        start -= 1
    ind = len(lines[start]) - len(lines[start].lstrip())
    end = next(i for i in range(start + 1, len(lines)) if lines[i].rstrip() == " " * ind + "}")
    body = "\n".join(l[ind:] for l in lines[start:end + 1])
    return {"lang": "kotlin", "title": f"{name} (the answer)", "src": body + "\n"}


def cq(node, stmt):
    return f'{CC} exec {node} cqlsh -e "{stmt}"'


SEL = "SELECT * FROM payments.balances WHERE account_id = 'A-1001';"

# ------------------------------------------------------------------ part 1
S0 = """Let any node take any request, send each write to all copies, and answer after W of them confirm. That is leaderless replication, and W decides how long a write waits.

Each machine is a node, and each copy of a value is a replica. N is the number of replicas, here 3. The node that gets a request is its coordinator. It sends the write to all N replicas at once. The Cassandra docs on hints show the coordinator that sends a write to each replica, and keeps a hint for one that is down.

Amazon built this design in 2007 for its shopping cart, and called it Dynamo. The paper names the target: "a response within 300ms for 99.9% of its requests". With no leader, there is no election when a node dies, and one slow node does not slow each write. Cassandra, ScyllaDB and Riak follow the same design.

Picture the café notebook of the lesson on one leader, now at three branches and with no head clerk. You phone each new line to all three branches. How many must say "written" before you hang up?

1. Wait for all three, W = 3. Each later read is safe, but each write is as slow as the slowest branch. With one branch closed, nothing can be written.
2. Wait for one, W = 1. Writes are fast and almost always possible. A read that asks another branch can miss the write.
3. Wait for some, and ask some on the read side. R is the number of replicas that a read asks.

When the answers of a read differ, the coordinator needs a rule. Each value carries the timestamp of its write, and the newest wins. Cassandra calls this last write wins.

The box starts a real cluster of three Cassandra 5.0.9 nodes. On the test Mac, `nodetool status` showed three nodes with `UN`, up and normal. Each node owns 100.0% of the rows: with three copies on three nodes, each node holds one. `getendpoints` lists the three addresses that hold `A-1001`.

Next action: start the cluster with the box; it runs while you read the next part."""

def fig0(wide):
    return sequence(
        "Sequence with four parties. The client sends an UPDATE at consistency ONE to cass1, the coordinator. cass1 stores "
        "it and sends the write to cass2 and to cass3. It answers OK to the client after one replica confirms.",
        [("Client", "sky"), (("cass1 (coord.)", "cass1"), "lilac"), ("cass2", "lilac"), ("cass3", "lilac")],
        [("call", 0, 1, ("UPDATE at ONE", "UPDATE, ONE")),
         ("call", 1, 2, "write"), ("call", 1, 3, "write"),
         ("note", 1, ("1 of 3 confirmed: W = 1", "W = 1 met"), "acc"),
         ("reply", 1, 0, "OK"),
         ("reply", 2, 1, ("confirmed, later", "later"))], wide=wide)

FIG0 = figure(
    "The coordinator sends each write to all three",
    "The messages of one write at consistency `ONE`, from the top to the bottom.",
    fig0(True), fig0(False),
    "The Cassandra 5.0 docs on hints show the write to each replica. W sets only how many confirmations the coordinator waits for.")

TRY0 = sh("from the labs folder", [
    f"{CC} up -d --wait",
    f"{CC} exec cass1 cqlsh -f /sfz/nosql-06-balances.cql",
    f"{CC} exec cass1 nodetool status payments",
    f"{CC} exec cass1 nodetool getendpoints payments balances A-1001"])

# ------------------------------------------------------------------ part 2 (the video "quorums" sits here)
S1 = """Choose R and W so that R + W > N. Then each read asks at least one replica that has each confirmed write, and the newest timestamp wins.

Take N = 3, W = 2 and R = 2. The write is on at least two replicas, and the read asks two. Two plus two is four, and four different replicas do not fit into three. So at least one replica is in both groups, and it has the write. A group that overlaps each other such group is a quorum.

| W | R | R + W > 3? | Good for |
|---|---|---|---|
| 1 | 1 | no | speed; a read can be old |
| 2 | 2 | yes | the usual choice; one replica can be down |
| 1 | 3 | yes | fast writes, reads that need each replica |
| 3 | 1 | yes | fast reads; one dead replica stops each write |

The Dynamo paper says that "the common (N,R,W) configuration" of its services is (3,2,2).

R and W also decide what works while nodes are down. A write needs W replicas up, and a read needs R. In Cassandra, each request chooses a consistency level: `ONE`, `QUORUM` (2 of 3), or `ALL`. On the test Mac, `cqlsh` started at `ONE`: until you choose, R = 1 and W = 1.

The box stops nodes. With cass3 down, a write at `ONE` and a read at `QUORUM` found 7000. A read at `ALL` failed at once with `Unavailable`: 3 replicas required, 2 alive. With cass2 down too, `QUORUM` failed for a read and for a write, and `ONE` still worked. `Unavailable` means that the coordinator did not try.

A read at R = 2 after a write at W = 1 found the value here only by luck. The write reached both live replicas, and W = 1 promised one.

Next action: guess the three results of the box with one node down, and then run it."""

def quorum_panel(w, r, overlap):
    def draw(s, x, y):
        names = ["r1", "r2", "r3"]
        for i, n in enumerate(names):
            hue = "acc" if overlap and i == 1 else ("lilac" if i < w else "stone")
            s.card(x + 8 + i * 104, y + 40, 96, 44, n, hue, sub="new value" if i < w else "old value")
        s.text(x + 10, y + 20, f"write group, W = {w}", "cap", "start")
        s.line(x + 10, y + 28, x + 2 + w * 104, y + 28, "ln-b")
        s.line(x + 320 - r * 104 + 6, y + 98, x + 312, y + 98, "ln-b")
        s.text(x + 312, y + 116, f"read group, R = {r}", "cap", "end")
        s.text(x + 160, y + 140, "overlap: r2 has the write" if overlap else "no overlap: an old value", "cap mute")
    return draw

L1 = ("Two versions of one read on three replicas. With W = 1 and R = 1, the write is on r1 and the read asks r3, so the "
      "groups do not meet and the read returns an old value. With W = 2 and R = 2, the write is on r1 and r2 and the read "
      "asks r2 and r3, so r2 is in both groups.")
FIG1 = figure(
    "With R + W > N, the read group meets the write",
    "Three replicas of `A-1001`. The dotted line above marks the write group, the dotted line below the read group.",
    compare(L1, 150, ("W = 1, R = 1", quorum_panel(1, 1, False)), ("W = 2, R = 2", quorum_panel(2, 2, True))),
    compare(L1, 150, ("W = 1, R = 1", quorum_panel(1, 1, False)), ("W = 2, R = 2", quorum_panel(2, 2, True)), wide=False),
    "The lab test checks each pair of groups for each N up to 5. A miss occurs exactly when R + W is at most N.")

TRY1 = sh("from the labs folder", [
    f"{CC} stop cass3",
    f"{CC} exec cass1 nodetool status payments",
    cq("cass1", "CONSISTENCY ONE; UPDATE payments.balances SET balance_minor = 7000 WHERE account_id = 'A-1001';"),
    cq("cass1", "CONSISTENCY QUORUM; " + SEL),
    cq("cass1", "CONSISTENCY ALL; " + SEL),
    "",
    f"{CC} stop cass2",
    cq("cass1", "CONSISTENCY QUORUM; " + SEL),
    cq("cass1", "CONSISTENCY ONE; " + SEL),
    cq("cass1", "CONSISTENCY QUORUM; UPDATE payments.balances SET balance_minor = 6500 WHERE account_id = 'A-1001';"),
    cq("cass1", "CONSISTENCY ONE; UPDATE payments.balances SET balance_minor = 6900 WHERE account_id = 'A-2002';")])

# ------------------------------------------------------------------ part 3
S2 = """A copy that missed writes catches up in three ways. A hint covers a short outage, read repair a key that somebody reads, and anti-entropy the rest.

Hinted handoff covers a replica that is down for minutes or hours. The coordinator keeps the write for it as a hint, and sends the hint when the replica comes back. The Cassandra docs say that hints are "best effort" and do not promise that the copies end up equal. In the lab cluster, `cassandra.yaml` has `max_hint_window: 3h` and `hinted_handoff_throttle: 1024KiB`. A node that stays down longer than 3 hours gets no more hints.

On the test Mac, cass1 kept one hints file for each down node, named after its host ID. After the restart, the files were gone, and cass3 read `A-1001` 7000 and `A-2002` 6900: the two writes that it missed.

Read repair happens during a read. One replica sends the data, and the others send a digest, a hash of their answer. If the digests differ, the coordinator fetches the full rows, picks the newest, and writes it back to the stale replicas that it asked. At `QUORUM`, the docs say that the answer waits until the repair is done.

The box switches hints off, so cass3 stays stale. On the test Mac, a read at `ONE` on cass3 returned 7000, and each trace line came from cass3 itself. A read at `QUORUM` on cass3 logged `Digest mismatch`, then `Sending read-repair-mutation`, and returned 4000. The next read at `ONE` returned 4000 too.

Anti-entropy covers rows that nobody reads. Two replicas compare all the rows of a key range with a Merkle tree, a tree of hashes. The leaves are hashes of keys, and each parent is the hash of its children. When two roots differ, the replicas walk down only the branches that differ. The Dynamo paper adds a cost: when a node joins or leaves, the trees of the moved ranges must be built again. In Cassandra this is `nodetool repair`, which operators run on a schedule.

The schedule has a deadline. A node that misses a tombstone for longer than `gc_grace_seconds` can bring the deleted row back. On the test Mac, the table showed `gc_grace_seconds = 864000`, which is 10 days.

Next action: list the hint files with the first line of the box, and compare them with the host IDs."""

def fig2(wide):
    return sequence(
        "Sequence with three parties. The client reads A-1001 at QUORUM through cass3. cass3 reads its own copy and asks "
        "cass1 for a digest. The digests do not match, so cass3 fetches the full row from cass1, finds 4000 is newer, writes "
        "it to its own copy as a read repair, and then answers 4000.",
        [("Client", "sky"), (("cass3 (coordinator)", "cass3"), "lilac"), ("cass1", "lilac")],
        [("call", 0, 1, ("SELECT at QUORUM", "SELECT, QUORUM")),
         ("call", 1, 2, ("digest request", "digest")),
         ("reply", 2, 1, "digest"),
         ("note", 1, ("Digest mismatch", "mismatch"), "stone", ("own copy: 7000", "own: 7000")),
         ("call", 1, 2, ("full data read", "full read")),
         ("reply", 2, 1, ("4000, newer", "4000")),
         ("note", 1, ("read repair: 4000", "repair: 4000"), "acc"),
         ("reply", 1, 0, "4000")], wide=wide)

FIG2 = figure(
    "The quorum read repairs cass3 before it answers",
    "The messages of the read at `QUORUM` on cass3, from the top to the bottom, as the trace showed them.",
    fig2(True), fig2(False),
    "Trace of the box on the test Mac. The trace also showed a speculative read to cass2; it is left out here.")

TRY2 = sh("from the labs folder", [
    f"{CC} exec cass1 ls /var/lib/cassandra/hints",
    f"{CC} up -d --wait",
    "sleep 20",
    f"{CC} exec cass1 ls /var/lib/cassandra/hints",
    cq("cass3", "CONSISTENCY ONE; SELECT * FROM payments.balances;"),
    "",
    f"{CC} exec cass1 nodetool disablehandoff",
    f"{CC} stop cass3",
    cq("cass1", "CONSISTENCY ONE; UPDATE payments.balances SET balance_minor = 4000 WHERE account_id = 'A-1001';"),
    f"{CC} up -d --wait",
    cq("cass3", "CONSISTENCY ONE; TRACING ON; " + SEL),
    cq("cass3", "CONSISTENCY QUORUM; TRACING ON; " + SEL),
    cq("cass3", "CONSISTENCY ONE; " + SEL),
    f"{CC} exec cass1 nodetool enablehandoff"])

# ------------------------------------------------------------------ part 4
S3 = """Treat R + W > N as a rule about overlap, not as one copy. Four cases break the promise that a read sees the last write.

1. A sloppy quorum. When a home replica is down, Dynamo writes to "the first N healthy nodes", and a stand-in node counts toward W. A later read of the home replicas can miss it. In the box of the second part, Cassandra refused `QUORUM` with one node alive, although cass1 kept hints. Hints did not count.
2. A failed write that stays. If fewer than W replicas confirm in time, the client gets an error, but the replicas that stored the write keep it.
3. Two concurrent writes. Both succeed, and the replicas keep the higher timestamp. The other write is gone with no error, and a fast clock decides which one. The lesson on concurrent writes takes this case.
4. A copy that goes back in time. A replica restored from an old backup answers with old values that carry valid timestamps, until repair runs.

The box makes case 2. It pauses cass3, so the other nodes still think that it is up. On the test Mac, a write of 3000 at `ALL` failed with `WriteTimeout`: 3 required, 2 received. The next read at `ONE` returned 3000. The `cassandra.yaml` of the cluster has `write_request_timeout: 2000ms`.

So read the two errors in two ways. `Unavailable` means "not tried". `WriteTimeout` means "tried, result unknown". Treat a timeout as possibly done, and make the retry idempotent: the same request key, safe to repeat.

How often do versions clash in real traffic? Over 24 hours, the Dynamo paper counted 99.94% of requests that saw exactly one version of a cart, and 0.00057% that saw two. Dynamo kept each version for the program to merge.

For a balance that decides a payment, read and write at `QUORUM`, and make each write idempotent. Where two writers race on one row, last write wins drops one of them, so the lesson on transactions in NoSQL gives the conditional write. For data where an old read costs nothing, such as daily totals that a job rebuilds, `ONE` is fine.

Next action: guess the result of the write at `ALL` with cass3 paused, and then run the box."""

def fig3(wide):
    return sequence(
        "Sequence with four parties. The client writes 3000 at ALL through cass1. cass1 and cass2 store it; cass3 is paused "
        "and does not answer. After 2 seconds cass1 answers WriteTimeout with 2 of 3 responses. The next read at ONE "
        "returns 3000.",
        [("Client", "sky"), ("cass1", "lilac"), ("cass2", "lilac"), (("cass3 (paused)", "cass3"), "stone")],
        [("call", 0, 1, ("UPDATE 3000 at ALL", "3000, ALL")),
         ("call", 1, 2, "write"), ("reply", 2, 1, "stored"),
         ("call", 1, 3, ("write, no answer", "no answer")),
         ("reply", 1, 0, ("WriteTimeout, 2 of 3", "WriteTimeout")),
         ("call", 0, 1, ("SELECT at ONE", "SELECT, ONE")),
         ("reply*", 1, 0, ("3000: the write stayed", "3000"))], wide=wide)

FIG3 = figure(
    "The write at ALL fails, and 3000 stays anyway",
    "The messages of the box with cass3 paused, from the top to the bottom.",
    fig3(True), fig3(False),
    "Run of the box on the test Mac, with `write_request_timeout` 2000 ms. Nothing undid the two stored copies.")

TRY3 = sh("from the labs folder", [
    f"{CC} pause cass3",
    cq("cass1", "CONSISTENCY ALL; UPDATE payments.balances SET balance_minor = 3000 WHERE account_id = 'M-0042';"),
    cq("cass1", "CONSISTENCY ONE; SELECT * FROM payments.balances WHERE account_id = 'M-0042';"),
    f"{CC} unpause cass3",
    f"{CC} down -v"])

SOL = f"{lab}/solution/kotlin/sfz/repl/l07/QuorumStore.kt"

# ------------------------------------------------------------------ the record
L = {
 "id": "repl-07",
 "format": 2,
 "title": "Leaderless replication: quorums, hinted handoff and read repair",
 "minutes": 70,
 "goal": "By the end, you can use R + W > N to say whether a read must see the last write. You can run that test on three Cassandra nodes. You can also say how a stale copy catches up, and name the cases where counting copies does not protect you.",
 "before": [
  {"id": "repl-01", "idea": "With one leader, each write goes through one machine, and a follower can lag behind it."},
  {"id": "repl-05", "idea": "Last write wins keeps the higher timestamp and drops the other write with no error."}
 ],
 "warmup": {
  "q": "On three Cassandra nodes, one node is paused, so the others still think that it is up. A client writes a balance of 3000 at `ALL`. What occurs?",
  "options": ["Cassandra refuses the write at once with `Unavailable`", "The write fails with `WriteTimeout`, and a read at `ONE` then returns 3000",
              "The write fails, and Cassandra rolls it back on the two nodes", "The write succeeds, because two of three nodes confirm"],
  "answer": 1,
  "why": "On the test Mac, the write failed with `WriteTimeout`: 3 responses required, 2 received. The two nodes that stored 3000 kept it, so the next read at `ONE` returned 3000."
 },
 "sections": [
  {"h": "Three copies and no leader", "body": S0, "figure": FIG0,
   "refs": [{"title": "DeCandia et al.: Dynamo: Amazon's Highly Available Key-value Store (SOSP 2007)", "url": DYNAMO, "kind": "read"},
            {"title": "Cassandra 5.0: Hints", "url": CASS + "hints.html", "kind": "docs"}],
   "try": {"title": "Start three nodes, find three copies", "minutes": 6,
    "steps": ["From the `labs` folder, start the cluster. Each node has a limit of 1 GB of memory, so give Docker about 3 GB.",
              "Load the table with `cqlsh -f`. The file makes the keyspace `payments` with three copies, and writes three balances at `ALL`.",
              "Read `nodetool status`, then the three nodes that hold `A-1001`. Leave the cluster on for the next boxes."],
    "code": TRY0,
    "expect": "```text\n--  Address     Load        Tokens  Owns (effective)  Host ID                               Rack\nUN  172.22.0.2  95.89 KiB   16      100.0%            49c0e181-c1cd-47f4-b1dd-6a1bf7181589  rack1\nUN  172.22.0.3  85.09 KiB   16      100.0%            3df06ac7-b24b-42a9-9669-e1494e077ff4  rack1\nUN  172.22.0.4  119.67 KiB  16      100.0%            631c784f-2c45-468b-b90c-d83745ad2ff6  rack1\n```\n\n`getendpoints` printed `172.22.0.2`, `172.22.0.4` and `172.22.0.3`: all three nodes. On this run cass1 was .2, cass2 .3 and cass3 .4. Your addresses and host IDs are different."}},
  {"h": "R + W > N: the read meets the write", "body": S1, "figure": FIG1,
   "refs": [{"title": "DeCandia et al.: Dynamo (SOSP 2007), section 6", "url": DYNAMO, "kind": "read"}],
   "try": {"title": "Read at ONE, QUORUM and ALL", "minutes": 5,
    "steps": ["Stop cass3, write `A-1001` at `ONE`, then read it at `QUORUM` and at `ALL`. Guess each result first.",
              "Stop cass2. Read at `QUORUM` and at `ONE`, then write at `QUORUM`. Guess again.",
              "Write `A-2002` at `ONE` with two nodes down, for the next box. Leave both nodes stopped."],
    "code": TRY1,
    "expect": "Output trimmed, in order:\n\n```text\nDN  172.22.0.4  119.67 KiB  16      100.0%            631c784f-2c45-468b-b90c-d83745ad2ff6  rack1\n\nConsistency level set to QUORUM.\n     A-1001 |          7000\n\nConsistency level set to ALL.\n... Unavailable ... message=\"Cannot achieve consistency level ALL\" info={'consistency': 'ALL', 'required_replicas': 3, 'alive_replicas': 2}\n\n(cass2 stopped)\n... message=\"Cannot achieve consistency level QUORUM\" info={'consistency': 'QUORUM', 'required_replicas': 2, 'alive_replicas': 1}\nConsistency level set to ONE.\n     A-1001 |          7000\n... message=\"Cannot achieve consistency level QUORUM\" ... 'alive_replicas': 1\nConsistency level set to ONE.\n```\n\n`cqlsh` reports the error as `NoHostAvailable` with the `Unavailable` inside it."}},
  {"h": "Hints, read repair and anti-entropy", "body": S2, "figure": FIG2,
   "refs": [{"title": "Cassandra 5.0: Read repair", "url": CASS + "read_repair.html", "kind": "docs"},
            {"title": "Cassandra 5.0: Hints", "url": CASS + "hints.html", "kind": "docs"}],
   "try": {"title": "Watch hints and read repair", "minutes": 6,
    "steps": ["List the hint files on cass1 while two nodes are down. Compare the names with the host IDs of `nodetool status`.",
              "Start both nodes again, wait 20 seconds, list the hints, and read all balances on cass3 at `ONE`.",
              "Switch hints off on cass1, stop cass3, write `A-1001` = 4000 at `ONE`, and start cass3.",
              "On cass3, read at `ONE`, at `QUORUM` with tracing, and at `ONE`. Guess the three balances first."],
    "code": TRY2,
    "expect": "```text\n3df06ac7-b24b-42a9-9669-e1494e077ff4-1797778782732-2.hints\n631c784f-2c45-468b-b90c-d83745ad2ff6-1797778782779-2.hints\n```\n\nAfter the restart, the folder was empty, and cass3 read `A-1001` 7000, `A-2002` 6900, `M-0042` 0. Then, with the traces trimmed to activity and source:\n\n```text\nONE on cass3:     A-1001 | 7000\n Read 1 live rows and 0 tombstone cells                    | 172.22.0.4\nQUORUM on cass3:  A-1001 | 4000\n reading digest from /172.22.0.2:7000                      | 172.22.0.4\n Digest mismatch: Mismatch for key DecoratedKey(-4994511478997274402, 412d31303031) | 172.22.0.4\n Sending read-repair-mutation to Full(/172.22.0.4:7000,...) | 172.22.0.4\n Appending to commitlog                                    | 172.22.0.4\n Request complete                                          | 172.22.0.4\nONE on cass3:     A-1001 | 4000\n```\n\nThe lab cluster turns off the dynamic snitch, so a node that holds a row answers a read at `ONE` from its own copy. Your host IDs and tokens are different."}},
  {"h": "Where R + W > N does not protect you", "body": S3, "figure": FIG3,
   "refs": [{"title": "DeCandia et al.: Dynamo (SOSP 2007), sections 4.6 and 6.3", "url": DYNAMO, "kind": "read"}],
   "try": {"title": "Make a failed write stay", "minutes": 3,
    "steps": ["Pause cass3. Docker freezes it, so the other nodes still think that it is up.",
              "At once, write `M-0042` at `ALL`, then read it at `ONE`. Guess both results.",
              "Unpause cass3, then stop the cluster and delete its data with `down -v`."],
    "code": TRY3,
    "expect": "```text\n<stdin>:1:WriteTimeout: Error from server: code=1100 [Coordinator node timed out waiting for replica nodes' responses] message=\"Operation timed out - received only 2 responses.\" info={'consistency': 'ALL', 'required_responses': 3, 'received_responses': 2, 'write_type': 'SIMPLE'}\n\n account_id | balance_minor\n------------+---------------\n     M-0042 |          3000\n```\n\nNothing undid the two stored copies."}}
 ],
 "analogy": "Picture the café notebook of the lesson on one leader, copied at three branches, but now with no head clerk. You phone each new line to all three branches, and each one writes the amount and the time of your call. You hang up after W branches say \"written\". Later you ask R branches for the balance and keep the newest line. A branch that was closed for lunch finds a note on the door: a hint. The picture breaks for two calls at the same moment: the store keeps the later clock reading and asks nobody.",
 "in_your_world": "You meet quorums in Cassandra, ScyllaDB and DynamoDB-style stores. Check the consistency level of each statement in your service: `cqlsh` starts at `ONE`, and a driver has its own default. Alert on `WriteTimeout` as an unknown result, not as a failure. Check that `nodetool repair` runs on each node within `gc_grace_seconds`.",
 "mistake": "The usual mistake is to read a `WriteTimeout` as \"nothing happened\" and to retry with a new id. The write can be on some replicas already, and a later read returns it. The retry then writes a second time. Give each write a request key, and make the retry repeat the same key.",
 "worked": {
  "title": "Check four settings with R + W > N",
  "steps": [
   {"say": "Write N, W and R of each setting, and add R and W.", "lang": "text",
    "code": "N=3 W=1 R=1   R+W=2\nN=3 W=2 R=2   R+W=4\nN=3 W=1 R=3   R+W=4\nN=5 W=2 R=3   R+W=5"},
   {"say": "Compare each sum with N. More than N means that each read group meets each write group.", "lang": "text",
    "code": "N=3 W=1 R=1   2 > 3? no    a read can miss the write\nN=3 W=2 R=2   4 > 3? yes\nN=3 W=1 R=3   4 > 3? yes   each read asks all three\nN=5 W=2 R=3   5 > 5? no    write on r1,r2; read r3,r4,r5"},
   {"say": "Count what still works with nodes down: a write needs W live replicas and a read needs R.", "lang": "text",
    "code": "N=3 W=2 R=2, one node down:   writes yes, reads yes\nN=3 W=2 R=2, two nodes down:  writes no,  reads no   (Unavailable)\nN=3 W=1 R=3, one node down:   writes yes, reads no"}
  ]
 },
 "lab": {
  "title": "Build a quorum simulator with failures and read repair",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/repl/l07/QuorumStore.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.repl.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. The lab is a model in memory and needs no Docker. On the test Mac, all 9 tests failed.",
   "Read `QuorumStore.kt`. The replicas, `fail`, `recover`, `valueAt`, `subsets` and `storeIfNewer` are given.",
   "Write `write`: refuse with `Unavailable` when fewer than `w` replicas are up, else store on each up replica in `reaches`.",
   "Write `read`: ask the first `r` up replicas in `order`, keep the newest, and repair the stale ones.",
   "Write `staleReadPossible` by brute force over the groups that `subsets` gives. Run the tests: all 9 pass."
  ],
  "hints": [
   "Check `replicas.count { it.up }` before you touch `clock`, so a refused write stores nothing.",
   "`order.map(::replica).filter { it.up }.take(r)` is the group of replicas that a read asks.",
   "In `staleReadPossible`, two groups miss each other when `readSet.none { it in writeSet }`."
  ],
  "done_when": "All 9 tests in `QuorumStoreTest` pass."
 },
 "drill": {
  "title": "Write the quorum read with repair",
  "minutes": 5,
  "prompt": "Close the lab. Write `read(key, r, order)` from memory: refuse when fewer than `r` replicas are up, keep the newest version, and repair the stale replicas that the read asked. Then compare it with the answer.",
  "answer": kt_fun(SOL, "read")
 },
 "recap": [
  "With no leader, the coordinator sends each write to all N replicas and answers after W of them confirm.",
  "When R + W > N, each read group meets each write group, so the read sees the newest confirmed write.",
  "Hints, read repair and anti-entropy each bring a stale copy back, for a short outage, a read key, and the rest.",
  "Sloppy quorums, failed writes that stay, concurrent writes and restored copies break the promise of R + W > N."
 ],
 "quiz": [
  {"q": "A service writes at `ONE` and reads at `QUORUM` on three replicas. A user changes a balance and reads it at once. Can the user see the old balance?",
   "options": ["No, because `QUORUM` reads always see the newest value", "Yes, because 1 + 2 is not more than 3",
               "No, because Cassandra sends each write to all three replicas", "Yes, but only when a node is down"],
   "answer": 1,
   "why": "W = 1 and R = 2 give R + W = 3, not more than N = 3. The write can be on one replica and the read can ask the other two. Cassandra does send the write to all three, but it confirms after one, and the others can be late."},
  {"q": "Two of three nodes are down. A client writes at `QUORUM`. What does Cassandra 5.0 answer?",
   "options": ["`Unavailable`, before it tries, with 2 required and 1 alive", "OK, because the coordinator keeps hints for the two nodes",
               "`WriteTimeout`, after it waits 2 seconds", "OK at once, with the write on one node"],
   "answer": 0,
   "why": "On the test Mac, the write failed at once with `Cannot achieve consistency level QUORUM`, 2 required and 1 alive. Hints do not count toward `QUORUM`."},
  {"q": "A node was down for 5 hours with the default `max_hint_window`. Which way brings all of its rows back?",
   "options": ["The hints of the coordinators", "Read repair at the next read of each row",
               "`nodetool repair`, which compares Merkle trees", "Nothing; the node must be built again"],
   "answer": 2,
   "why": "Hints stop after 3 hours. Read repair fixes only the rows that somebody reads, on the replicas that the read asked. Anti-entropy compares all rows of a range, so it covers the rest."},
  {"q": "A payment write at `QUORUM` returns `WriteTimeout`. What must the service do?",
   "options": ["Treat the payment as failed and tell the user", "Retry with a new payment id",
               "Treat the result as unknown and retry with the same request key", "Write again at `ALL`, so all copies agree"],
   "answer": 2,
   "why": "`WriteTimeout` means that the coordinator tried and did not get W answers in time. Some replicas can have the write, as the box showed with 3000. A retry with the same key is safe to repeat."},
  {"q": "Two clients write the same balance at almost the same time at `QUORUM`. Both get OK. What is the result?",
   "options": ["Cassandra keeps both versions as siblings", "The second write fails with a conflict error",
               "The write with the higher timestamp stays, and the other is gone", "The two amounts are added"],
   "answer": 2,
   "why": "Cassandra resolves two versions by last write wins. The lesson on many leaders showed the same rule losing confirmed writes.",
   "from": "repl-05"}
 ],
 "terms": [
  {"term": "Leaderless replication", "plain": "Any node takes any request and sends each write to all replicas; no node orders the writes."},
  {"term": "Coordinator", "plain": "The node that gets a request and sends it to the replicas."},
  {"term": "N, W, R", "plain": "The number of replicas, the confirmations a write waits for, and the replicas a read asks."},
  {"term": "Quorum", "plain": "A group of replicas big enough to overlap each other such group; 2 of 3."},
  {"term": "Hinted handoff", "plain": "The coordinator keeps a write for a down replica and sends it when the replica comes back."},
  {"term": "Read repair", "plain": "During a read, the coordinator writes the newest version back to the stale replicas that it asked."},
  {"term": "Anti-entropy", "plain": "Replicas compare all rows of a range with Merkle trees and fix each difference."}
 ],
 "explain_back": {
  "prompt": "A teammate sets each statement of the payments service to `ONE`, \"because it is fastest\". Explain what a user can see, what to change, and what a `WriteTimeout` means.",
  "answer": "With W = 1 and R = 1 on three replicas, a read can ask a replica that does not have the last write, so a user can see an old balance right after a change. Read and write at `QUORUM`, so 2 + 2 > 3 and each read meets each confirmed write; one node can still be down. A `WriteTimeout` means that the write was tried and its result is unknown, so the retry must carry the same request key."
 },
 "deeper": {
  "minutes": 15,
  "body": "Read sections 4.6 to 4.8 of the Dynamo paper: the sloppy quorum, hinted handoff with a stand-in node, and anti-entropy with Merkle trees. Section 6 gives the (3,2,2) setting and the count of versions that clients saw.\n\nThe lesson on concurrent writes takes case 3 of the last part. It shows two writes that did not see each other, and the version vectors that notice them."
 },
 "sources": [
  {"title": "DeCandia et al.: Dynamo: Amazon's Highly Available Key-value Store (SOSP 2007)", "url": DYNAMO},
  {"title": "Cassandra 5.0: Hints", "url": CASS + "hints.html"},
  {"title": "Cassandra 5.0: Read repair", "url": CASS + "read_repair.html"}
 ]
}
# the stage: the lesson in four steps, at the top of the page (brief/gen/repl07_stage.py)
from repl07_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/repl-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
