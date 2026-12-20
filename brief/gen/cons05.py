"""Lesson cons-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cons05.py

The running example: the nightly payout job `settlement`, which three copies (`pod-a`, `pod-b`, `pod-c`) can run, and
only one may run each night. They elect a leader through a coordination service, and the payout ledger refuses an old
leader by its fencing token. ZooKeeper 3.9.6 and etcd 3.7.3 ran in Docker (the images that the old lesson pinned), and
Kafka 4.4.0 ran from labs/env/kafka-cluster.yml. The lab is labs/sim/src/*/sfz/cons/l05/. Each number and each output in
the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names; see
brief/retrofit/cons-05.md. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
ELECTION_SOL = f"{lab}/solution/kotlin/sfz/cons/l05/Election.kt"
ZK_GUIDE = "https://zookeeper.apache.org/doc/r3.9.3/zookeeperProgrammers.html"
ETCD_API = "https://etcd.io/docs/v3.6/learning/api_guarantees/"
ETCD_CONC = "https://pkg.go.dev/go.etcd.io/etcd/client/v3/concurrency"
JEPSEN_ETCD = "https://jepsen.io/analyses/etcd-3.4.3"
JEPSEN_JETCD = "https://jepsen.io/analyses/jetcd-0.8.2"
CLOUDFLARE = "https://blog.cloudflare.com/a-byzantine-failure-in-the-real-world/"
KIP595 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-595%3A+A+Raft+Protocol+for+the+Metadata+Quorum"
KAFKA4 = "https://kafka.apache.org/blog/2025/03/18/apache-kafka-4.0.0-release-announcement/"


def kfun(path, name):
    """One Kotlin function of a lab file, read from disk (from `fun name(` to its closing brace)."""
    src = read(path)
    start = src.rfind("\n", 0, src.index(f"fun {name}(")) + 1
    depth, i = 0, src.index("{", start)
    while True:
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        if depth == 0:
            break
        i += 1
    lines = src[start:i + 1].splitlines()
    pad = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
    return "\n".join(l[pad:] for l in lines) + "\n"


def sh(title, src):
    """The shell lines of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Do not build consensus into each program. Run one small coordination service, and use its four tools to elect a leader, find live copies and take locks.

The example of this lesson is the nightly payout job `settlement`. Three copies, `pod-a`, `pod-b` and `pod-c`, can run it, so one dead machine does not stop the payouts. Only one copy may pay the shops each night.

The lesson "Consensus with Raft" needed a vote rule, a commit rule and a membership rule, with a bug that hid in one of them. The payout job needs agreement on one fact: who leads tonight. So it asks a coordination service. ZooKeeper and etcd are the common ones. Kafka 4 has one inside, called KRaft.

They share a shape. Three or five servers keep a small amount of data in memory, and each write goes through consensus. So each change has one place in one order. Jepsen tested etcd 3.4.3 and found its reads and writes linearizable by default, also with pauses, crashes and network partitions.

The four tools:

| Tool | What it gives | ZooKeeper | etcd |
|---|---|---|---|
| Compare-and-set | One caller wins | `create` fails if the node exists | a transaction on `create_revision` |
| A counter on each change | An order, and a fencing token | zxid, `cZxid` | revision, `create_revision` |
| Sessions | Keys that die with their client | ephemeral znodes | keys on a lease |
| Watches | A call when a key changes | one-shot watch | a watch from any kept revision |

Each recipe of this lesson uses these four tools: a leader election, a list of live copies and a lock.

The limit comes first, because it is the point of the lesson. The service sees only heartbeats. A frozen program sends none, as a dead program does. So a lock tells who has the right to act, and only the resource can refuse a holder who acts too late.

Next action: read the table, and mark the tool that gives a fencing token."""

NF0 = ("The four tools have the same properties in two products, so the part gives them as a table. A drawing of the same "
       "cards in rows adds no relation that the table does not show.")

# ------------------------------------------------------------------ part 2
S1 = """Create an ephemeral sequential znode, and ZooKeeper deletes it when the session of its client ends, about 30 seconds after the client stops sending heartbeats.

ZooKeeper stores a tree of small nodes, called znodes, with paths like `/election/n-0000000003`. Three or five servers, an ensemble, copy each write with Zab, the protocol of ZooKeeper. Each change gets a zxid, a 64-bit number that grows with each write. Each znode keeps the zxid that created it, `cZxid`, and a version of its list of children, `cversion`.

Two options of `create` make the tree a coordination tool:

1. An ephemeral znode lives only while the session that created it is active.
2. A sequential znode gets a counter of its parent in its name, 10 digits with zeros in front.

A session is how ZooKeeper sees that a client died. The client sends heartbeats. The timeout is 2 to 20 times the `tickTime` of the server. With the default `tickTime` of 2,000 ms, that is 4 to 40 seconds.

In the box, each `zk` call is a client that exits without closing its session, as a crashed program does. On the test Mac, `zkCli.sh` got a negotiated timeout of 30,000 ms. Three ephemeral znodes were gone after 32, 32 and 30 seconds, measured with a poll each second. The parent counted the changes: `cversion = 4` after two creates and two deletes. The next sequential name was `n-0000000002`, so the counter never used a number again.

A watch is a one-shot alert. You set it on a read, and the server sends one event at the next change. On the test Mac, a client ran `ls -w /election`, and two creates followed. The client got one `NodeChildrenChanged` event, not two. So a recipe reads the state again after each event. ZooKeeper 3.6 added persistent and recursive watches, which stay.

Reads come from the copy of the server that the client is connected to, so they can be stale. Call `sync` before a read that must see the latest write.

Next action: start ZooKeeper, and predict what `ls /election` prints after 40 seconds."""


def fig1(wide):
    return flow("Flow in four stages: create -e -s gives n-0000000000, owned by a session. The client stops and sends no "
                "heartbeat, and the node stays. The session expires after about 30 s, and ZooKeeper deletes the node. The "
                "next create gets n-0000000002: the counter never goes back.",
                [("create -e -s", "n-0000000000", "lilac"),
                 (("client stops", "the client stops"), ("node stays", "the node stays, no heartbeat"), "stone"),
                 (("session expires", "the session expires"), ("after 30 to 32 s", "after 30 to 32 s: node deleted"), "acc"),
                 (("next create", "the next create"), "n-0000000002", "lilac")], wide=wide)


FIG1 = figure(
    "An ephemeral znode lives until its session ends",
    "The states of one ephemeral sequential znode, from left to right.",
    fig1(True), fig1(False),
    "Runs on the test Mac with ZooKeeper 3.9.6 in Docker. The negotiated session timeout was 30,000 ms.")

TRY1 = sh("in any terminal", r"""
docker run -d --name cons05-zk -m 512m zookeeper:3.9.6
zk() { docker exec cons05-zk zkCli.sh -server localhost:2181 "$@" 2>&1 | grep -E '^(Created|\[|cZxid|ephemeralOwner|cversion)'; }
zk create /election ""
zk create -e -s /election/n- pod-a
zk create -e -s /election/n- pod-b
zk ls /election
zk stat /election/n-0000000000
sleep 40
zk ls /election
zk stat /election
zk create -e -s /election/n- pod-c
""")

# ------------------------------------------------------------------ part 3
S2 = """Read the revision of a key in etcd to get the order of each change. One counter counts for the full cluster, and you can read and watch the history again.

etcd keeps flat keys, such as `/config/fx-rate`. Three or five members copy each write with Raft, through the library etcd-io/raft of the lesson on Raft.

The counter is the revision. It goes up by one for each change, or for each transaction, which is a group of changes in one step. Each key keeps three numbers:

1. `create_revision`: the revision that created the key.
2. `mod_revision`: the revision of its last change.
3. `version`: the number of changes since it was created.

In the box on the test Mac, a new cluster started at revision 1. Two puts made the key at revision 2 and changed it at revision 3. `--rev=2` still gave the old value, `1.09`, because etcd keeps old versions until a compaction. So a client that lost its connection can watch from a past revision and miss nothing.

Compare-and-set is a transaction: compare, then one branch if the compare holds, and one if it does not. `create("/leader") = "0"` means that the key does not exist. pod-a got `SUCCESS`. pod-b got `FAILURE`, and its other branch read the winner: `pod-a`.

A session is a lease: a grant with a time to live (TTL) that the client renews with keep-alives. The box gives a lease of 10 seconds to the key `/svc/payments/pod-a` and never renews it. A second terminal watched the prefix. It printed the PUT and then the DELETE, when the lease ended.

The etcd docs give the watch rules. Events arrive in revision order, never two times, and none is lost inside the kept history. A watch is not linearizable, and in a healthy cluster an event comes about 10 ms after the change.

Reads are linearizable by default. A serializable read is optional: any member answers from its own copy, and the data can be stale.

Next action: run the box, and read `CreateRevision` and `ModRevision` of the key."""


def fig2(wide):
    rows = [("Revision", "3", "the cluster now", ""), ("CreateRevision", "2", "the first put", "acc"),
            ("ModRevision", "3", "the last put", "lilac"), ("Version", "2", "two puts", "lilac"),
            ("Lease", "0", "no lease", "stone")]
    label = ("The fields of the key /config/fx-rate after two puts: Revision 3 for the cluster, CreateRevision 2 from the "
             "first put, ModRevision 3 from the last put, Version 2, and Lease 0, no lease.")
    if wide:
        s = Svg(700, 236, label)
        s.text(350, 18, "etcdctl get /config/fx-rate -w fields", "cap mute")
        for i, (k, v, what, hue) in enumerate(rows):
            y = 30 + i * 41
            s.card(160, y, 190, 34, k, hue, "code")
            s.card(360, y, 60, 34, v, "lilac" if hue == "acc" else hue, "code")
            s.text(440, y + 22, what, "lbl", "start")
        return s.svg()
    s = Svg(340, 236, label)
    s.text(170, 18, "get -w fields", "cap mute")
    for i, (k, v, what, hue) in enumerate(rows):
        y = 30 + i * 41
        s.card(42, y, 150, 34, k, hue, "code")
        s.card(198, y, 40, 34, v, "lilac" if hue == "acc" else hue, "code")
        s.text(246, y + 22, what.replace("the cluster now", "cluster").replace("the ", ""), "lbl sm", "start")
    return s.svg()


FIG2 = figure(
    "CreateRevision 2 is the order of the first put",
    "Five fields of `etcdctl get -w fields` for the key `/config/fx-rate`, after two puts on a new cluster.",
    fig2(True), fig2(False),
    "Run on the test Mac with etcd 3.7.3 in Docker. The first CreateRevision of a key is the fencing token of part 4.")

TRY2 = sh("in any terminal", r"""
docker run -d --name cons05-etcd -m 512m gcr.io/etcd-development/etcd:v3.7.3 etcd --listen-client-urls http://0.0.0.0:2379 --advertise-client-urls http://localhost:2379
ectl() { docker exec -i cons05-etcd etcdctl "$@"; }
ectl put /config/fx-rate 1.09
ectl put /config/fx-rate 1.10
ectl get /config/fx-rate -w fields
ectl get /config/fx-rate --rev=2
printf 'create("/leader") = "0"\n\nput /leader pod-a\n\n\n' | ectl txn
printf 'create("/leader") = "0"\n\nput /leader pod-b\n\nget /leader\n\n' | ectl txn
# second terminal: docker exec cons05-etcd etcdctl watch --prefix /svc/payments
ectl lease grant 10
ectl put --lease=<the lease id above> /svc/payments/pod-a 10.0.0.5:8080
""")

# ------------------------------------------------------------------ part 4 (the video "leader-election" sits here)
S3 = """Elect the leader with the lowest number, and give each write of the leader that number as a fencing token. The resource refuses a token lower than one it accepted.

The election recipe: each copy creates a key under one name, on its own lease. The key with the lowest `create_revision` leads. In ZooKeeper, the lowest sequence number leads. Each other copy watches only the key just before its own. When the leader dies, one copy wakes up. If each copy watches the leader, all copies wake up and ask at the same moment.

In the box, three containers run `etcdctl elect settlement`. On the test Mac, the key of pod-a got revision 7 and the key of pod-b revision 8. pod-a led, and pod-b waited. A clean stop of pod-a ended its lease, and pod-b led within 1 second.

Then pod-c joined and pod-b crashed with `docker kill`. A crash ends no lease. pod-c led after 55 seconds, and two more runs gave 58 and 58 seconds. `etcdctl elect` uses the session of the Go client, and its default TTL is 60 seconds. That wait is the price of a lease: a shorter TTL takes over faster, and raises more false alarms.

A lease tells who has the right to act. It cannot stop a holder that froze past its lease, as in the lesson "Leases, locks and fencing tokens". Jepsen found that etcd 3.4.3 locks with leases of 1 to 3 seconds failed after some minutes of testing, also in healthy clusters. With 2-second leases, it lost about 18% of the confirmed updates to a set that a lock guarded.

The fix of Jepsen is a fencing token, and the election gives it free. Consensus gave out the `create_revision` of the leader key, so each new leader has a higher one. The lab test of the figure froze pod-a from 1,200 ms to 7,200 ms. Its lease was 3,000 ms. pod-b led with token 2 from 4,002 ms. The late write of pod-a, with token 1, was refused.

The check is at the resource, in the same atomic step as the write. A check in one statement and a write in the next opens the gap again.

Next action: start the three candidates of the box, and read the create revision of each key."""


def fig3(wide):
    return sequence(
        "Sequence: pod-a leads with token 1 and writes to the ledger. It freezes at 1,200 ms. Its lease of 3 s ends at "
        "4,000 ms, and the coordinator deletes its node. pod-b leads with token 2 at 4,002 ms and writes. pod-a wakes at "
        "7,200 ms and writes with token 1, and the ledger refuses it.",
        [(("pod-a", "pod-a"), "sky"), (("Coordinator", "Coord."), "lilac"), (("pod-b", "pod-b"), "sky"), (("Payout ledger", "Ledger"), "lilac")],
        [("call", 0, 3, ("write, token 1", "token 1")),
         ("note", 0, ("frozen at 1,200 ms", "frozen"), "stone"),
         ("note", 1, ("lease ends, 4,000 ms", "lease ends"), "stone", ("node of pod-a deleted", "node deleted")),
         ("call", 1, 2, ("watch event", "event")),
         ("note", 2, ("leads, token 2", "token 2"), "mint"),
         ("call", 2, 3, ("write, token 2", "token 2")),
         ("note", 0, ("wakes at 7,200 ms", "wakes"), "stone"),
         ("call", 0, 3, ("late write, token 1", "token 1")),
         ("note", 3, ("refused: 1 < 2", "refused"), "acc")], wide=wide)


FIG3 = figure(
    "The ledger refuses token 1 after it saw token 2",
    "The messages of the lab test with a frozen leader, from the top to the bottom. The lease is 3,000 ms.",
    fig3(True), fig3(False),
    "Times from the test `a leader paused past its lease is replaced`, which passed on the test Mac with the reference answer.")

TRY3 = sh("in any terminal, with cons05-etcd running", r"""
cand() { docker run -d --name cons05-$1 --network container:cons05-etcd --entrypoint etcdctl gcr.io/etcd-development/etcd:v3.7.3 elect settlement $1; }
cand pod-a; sleep 1; cand pod-b; sleep 2
docker logs cons05-pod-a; docker logs cons05-pod-b
ectl get --prefix settlement -w fields | grep -E '"Key"|"CreateRevision"|"Value"'
docker stop cons05-pod-a; sleep 1; docker logs cons05-pod-b
cand pod-c; sleep 2
date +%T; docker kill cons05-pod-b
until docker logs cons05-pod-c | grep -q pod-c; do sleep 1; done; date +%T
""")

# ------------------------------------------------------------------ part 5
S4 = """Kafka 4 needs no ZooKeeper: its controllers run their own Raft group, KRaft, and `kafka-metadata-quorum.sh` shows its term and commit index.

Kafka 4.0, released on 18 March 2025, is the first major release that runs with no ZooKeeper. The controllers keep the records of the cluster in one log, and they copy it with KRaft. KIP-595 is the design. Its words map to the words of the lesson on Raft:

1. An epoch is a term. It grows with each election.
2. The high watermark is the commit point: the largest offset on a majority of the voters.
3. A voter can lead. An observer only copies the log.
4. The protocol is pull-based. Followers fetch from the leader, and the fetches also show that they are alive.

The box starts the three-node cluster of the labs, where each node is a broker and a voter. On the test Mac, node 2 led in epoch 1, with a high watermark of 78. Each log ended at offset 80, with a lag of 0.

Then the box stops the leader with `docker compose stop`. One second later, node 1 led in epoch 2, and the high watermark was 96. Node 2 showed `LogEndOffset -1` and a lag of 99: it was down.

With two nodes of three stopped, the last node cannot make a majority. On the test Mac, `kafka-topics.sh --create` failed after 60 seconds with a `TimeoutException`. Raft gives no writes without a majority, also for a small change like a new topic.

So the four tools are inside Kafka. Brokers register and send heartbeats to the active controller: a session. Each change is the next offset of the log: a revision. Brokers read the log from an offset: a watch that can resume. A message with an older epoch is refused: a fencing token.

Next action: start the cluster, and find LeaderEpoch and HighWatermark in the status."""


def fig4(wide):
    rows = [("LeaderId", "2", "the leader of the voters", "lilac"), ("LeaderEpoch", "1", "the term", "acc"),
            ("HighWatermark", "78", "the commit point", "lilac"), ("CurrentVoters", "1, 2, 3", "the Raft group", "lilac"),
            ("CurrentObservers", "none", "copies that do not vote", "stone")]
    label = ("The status of the KRaft controllers: LeaderId 2, LeaderEpoch 1, which is the Raft term, HighWatermark 78, "
             "which is the commit point, CurrentVoters 1, 2 and 3, the Raft group, and no CurrentObservers.")
    if wide:
        s = Svg(700, 236, label)
        s.text(350, 18, "kafka-metadata-quorum.sh describe --status", "cap mute")
        for i, (k, v, what, hue) in enumerate(rows):
            y = 30 + i * 41
            s.card(119, y, 190, 34, k, hue, "code")
            s.card(319, y, 90, 34, v, "lilac" if hue == "acc" else hue, "code")
            s.text(429, y + 22, what, "lbl", "start")
        return s.svg()
    s = Svg(340, 236, label)
    s.text(170, 18, "describe --status", "cap mute")
    short = {"the leader of the voters": "leader", "the term": "term", "the commit point": "commit",
             "the Raft group": "Raft group", "copies that do not vote": "no vote"}
    for i, (k, v, what, hue) in enumerate(rows):
        y = 30 + i * 41
        s.card(23, y, 158, 34, k, hue, "code sm")
        s.card(185, y, 62, 34, v.replace(", ", ","), "lilac" if hue == "acc" else hue, "code sm")
        s.text(253, y + 22, short[what], "lbl sm", "start")
    return s.svg()


FIG4 = figure(
    "LeaderEpoch is the term of the Raft group",
    "Five fields of the controller status of the three-node cluster, before a node stopped.",
    fig4(True), fig4(False),
    "Run on the test Mac with Kafka 4.4.0 (labs/env/kafka-cluster.yml). The names of the fields are from KIP-595.")

TRY4 = sh("in labs/", r"""
docker compose -f env/kafka-cluster.yml up -d --wait
docker compose -f env/kafka-cluster.yml exec kafka-1 /opt/kafka/bin/kafka-metadata-quorum.sh --bootstrap-server kafka-1:19092 describe --status
docker compose -f env/kafka-cluster.yml exec kafka-1 /opt/kafka/bin/kafka-metadata-quorum.sh --bootstrap-server kafka-1:19092 describe --replication
docker compose -f env/kafka-cluster.yml stop kafka-2
docker compose -f env/kafka-cluster.yml exec kafka-1 /opt/kafka/bin/kafka-metadata-quorum.sh --bootstrap-server kafka-1:19092 describe --status
docker compose -f env/kafka-cluster.yml stop kafka-3
docker compose -f env/kafka-cluster.yml exec kafka-1 /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka-1:19092 --create --topic payments-test --partitions 1 --replication-factor 1
docker compose -f env/kafka-cluster.yml down -v
""")

# ------------------------------------------------------------------ part 6
S5 = """Plan for the coordination service to stop writes, and for your client to retry a write that already committed. Both occurred in production.

On 2 November 2020, a network switch at Cloudflare failed partly for six minutes. Its links stayed up, and it did not forward all packets. In one etcd cluster of three nodes, node 1 did not reach node 3, the leader. Node 2 reached both:

1. Node 1 heard no heartbeat, and it started elections and voted for itself again and again.
2. Node 2 voted for node 3 each time, because it still heard node 3.
3. The votes tied, so no leader that node 1 reached was elected.
4. Raft took no writes during the elections, so etcd was read-only.

A database tool of Cloudflare checked its primary database through etcd. It did not get a confirmation that the primary was healthy, so it promoted a synchronous replica, with no data lost.

A bug then made each other replica rebuild itself. The database of the logins lost the replica that took its reads and was overloaded. For six hours and 33 minutes, as few as 75% of the requests to the API of Cloudflare succeeded. The post first called it a Byzantine failure. Its postscript corrects that: it was an omission fault, a part that drops messages.

The client library is part of the system too. Jepsen found in 2024 that jetcd, the Java client of etcd, sent a transaction again when an answer was lost, from version 0.6.0 to 0.8.2. A committed transaction ran two times, updates were lost, and a transaction that committed was reported as failed. The report names no fixed version. Its workaround is `retryMaxAttempts(0)`, and your own retry with an idempotency key.

The two failures have one lesson. The service is a dependency of each program that uses it. Give each program a plan for "no writes for six minutes", and test it.

Next action: find the retry setting of the etcd or ZooKeeper client in your own service."""


def fig5(wide):
    return sequence(
        "Sequence with three etcd nodes: node 1 cannot reach node 3, the leader, through the bad switch. Node 1 asks node 2 "
        "for votes, and votes for itself. Node 2 votes for node 3, which it still hears. The votes tie, no leader that "
        "node 1 can reach is elected, and etcd takes no writes for six minutes.",
        [(("Node 1", "Node 1"), "lilac"), (("Node 2", "Node 2"), "lilac"), (("Node 3 leader", "Node 3"), "lilac")],
        [("note", 0, ("no path to node 3", "no path to 3"), "stone", ("the bad switch", "bad switch")),
         ("call", 0, 1, ("RequestVote, new term", "RequestVote")),
         ("reply", 1, 0, ("no: votes for node 3", "no")),
         ("call", 2, 1, ("RequestVote", "RequestVote")),
         ("reply", 1, 2, "vote"),
         ("note", 0, ("starts again", "again"), "stone", ("votes for itself", "own vote")),
         ("note", 1, ("votes tie: no writes", "no writes"), "acc", ("for six minutes", "six minutes"))], wide=wide)


FIG5 = figure(
    "One cut link: etcd took no writes for 6 minutes",
    "The elections in the etcd cluster of Cloudflare during the switch fault, from the top to the bottom.",
    fig5(True), fig5(False),
    "From the Cloudflare post of 27 November 2020. Not measured: the post gives the order of events, not each message.")

# ------------------------------------------------------------------ the record
L = {
 "id": "cons-05",
 "format": 2,
 "title": "Coordination services: ZooKeeper, etcd and KRaft",
 "minutes": 70,
 "goal": "By the end, you can elect a leader with ZooKeeper or etcd, and fence a leader that froze past its lease. You can also read the Raft state of Kafka's controllers.",
 "before": [
  {"id": "cons-04", "idea": "A Raft group takes a write only when a majority holds it, and it takes no writes during an election."},
  {"id": "dist-05", "idea": "A lease ends at a time, and a holder that froze still acts when it wakes, so the resource checks a fencing token."}
 ],
 "warmup": {
  "q": "Three copies of a job elect a leader with `etcdctl elect`. The leader's container gets `docker kill`. How long does the next copy wait before it leads?",
  "options": ["Under 1 second, because etcd sees the closed connection",
              "About 55 to 60 seconds, the rest of the lease",
              "About 10 ms, the delay of a watch event",
              "Forever, until a person deletes the key"],
  "answer": 1,
  "why": "On the test Mac, the next copy led after 55, 58 and 58 seconds in three runs. A crash ends no lease. `etcdctl elect` uses the session of the Go client, with a default TTL of 60 seconds. A clean `docker stop` ends the lease, and then the takeover took 1 second."
 },
 "sections": [
  {"h": "Four tools, one small service", "body": S0, "no_figure": NF0,
   "refs": [{"title": "Jepsen: etcd 3.4.3", "url": JEPSEN_ETCD, "kind": "read"}]},
  {"h": "ZooKeeper: znodes, sessions, watches", "body": S1, "figure": FIG1,
   "refs": [{"title": "ZooKeeper 3.9 Programmer's Guide", "url": ZK_GUIDE, "kind": "docs"}],
   "try": {"title": "Watch znodes outlive their client", "minutes": 4,
    "steps": ["Start ZooKeeper and define `zk` with the first two lines of the box. Wait 5 seconds.",
              "Create the parent and two ephemeral sequential znodes, and read one with `stat`.",
              "Predict what `ls /election` prints after 40 seconds. Then run the rest of the box, and `docker rm -f cons05-zk`."],
    "code": TRY1,
    "expect": "```text\nCreated /election\nCreated /election/n-0000000000\nCreated /election/n-0000000001\n[n-0000000000, n-0000000001]\ncZxid = 0x4\ncversion = 0\nephemeralOwner = 0x1000008fa0f0001\n[]\ncZxid = 0x2\ncversion = 4\nephemeralOwner = 0x0\nCreated /election/n-0000000002\n```\n\nThe two znodes outlived the clients that made them, until their sessions expired. `ephemeralOwner` names the session, and its value is different on your computer."}},
  {"h": "etcd: revisions, leases, watches", "body": S2, "figure": FIG2,
   "refs": [{"title": "etcd v3.6: API guarantees", "url": ETCD_API, "kind": "docs"}],
   "try": {"title": "Revisions, a transaction and a lease", "minutes": 5,
    "steps": ["Start etcd 3.7.3 and define `ectl` with the first two lines of the box.",
              "Write the key two times, read its fields, then read it at revision 2.",
              "Predict which of the two transactions wins, then run them.",
              "Start the watch in a second terminal. Grant the lease, put the key, and wait 12 seconds."],
    "code": TRY2,
    "expect": "```text\n\"Revision\" : 3\n\"RaftTerm\" : 2\n\"Key\" : \"/config/fx-rate\"\n\"CreateRevision\" : 2\n\"ModRevision\" : 3\n\"Version\" : 2\n\"Value\" : \"1.10\"\n\"Lease\" : 0\n/config/fx-rate\n1.09\nSUCCESS\n\nOK\nFAILURE\n\n/leader\npod-a\nlease 694da2947adf2609 granted with TTL(10s)\nOK\n```\n\nThe watching terminal prints the DELETE when the lease ends:\n\n```text\nPUT\n/svc/payments/pod-a\n10.0.0.5:8080\nDELETE\n/svc/payments/pod-a\n```\n\nThe box shows some lines of the fields. The lease id is different on your computer. Keep `cons05-etcd` for the next box."}},
  {"h": "Elect a leader, fence the old one", "body": S3, "figure": FIG3,
   "refs": [{"title": "etcd Go client: package concurrency (Session TTL, Election)", "url": ETCD_CONC, "kind": "docs"},
            {"title": "Jepsen: etcd 3.4.3 (locks and fencing)", "url": JEPSEN_ETCD, "kind": "read"}],
   "try": {"title": "Elect with etcdctl, then crash it", "minutes": 5,
    "steps": ["Define `cand`, then start pod-a and pod-b. Read their logs and the create revisions.",
              "Stop pod-a cleanly, and read the log of pod-b.",
              "Start pod-c. Predict its wait after you kill pod-b, then run the last two lines.",
              "Clean up: `docker rm -f cons05-pod-a cons05-pod-b cons05-pod-c cons05-etcd`."],
    "code": TRY3,
    "expect": "```text\nsettlement/694da2947adf260d\npod-a\n\"Key\" : \"settlement/694da2947adf260d\"\n\"CreateRevision\" : 7\n\"Value\" : \"pod-a\"\n\"Key\" : \"settlement/694da2947adf2612\"\n\"CreateRevision\" : 8\n\"Value\" : \"pod-b\"\nsettlement/694da2947adf2612\npod-b\n10:23:53\n10:24:48\n```\n\nThe log of pod-b is empty while pod-a leads. After the clean stop, pod-b leads with token 8. After the kill, pod-c waits 55 seconds. Two more runs waited 58 seconds each. The revisions follow from the six changes of the box above; the lease names and the times are different on your computer."}},
  {"h": "KRaft: Raft inside Kafka", "body": S4, "figure": FIG4,
   "refs": [{"title": "KIP-595: A Raft protocol for the metadata quorum", "url": KIP595, "kind": "docs"},
            {"title": "Apache Kafka 4.0.0 release announcement", "url": KAFKA4, "kind": "read"}],
   "try": {"title": "Read Raft words off Kafka", "minutes": 5,
    "steps": ["From the `labs` folder, start the three-node Kafka 4.4.0 cluster. It needs about 2.3 GB.",
              "Describe the status and the replication. Match each field to a Raft word.",
              "Stop the node that leads. Your leader can be another node: change the name. Describe again.",
              "Stop a second node, and try to create a topic. Then run `down -v`."],
    "code": TRY4,
    "expect": "```text\nLeaderId:               2\nLeaderEpoch:            1\nHighWatermark:          78\nCurrentObservers:       []\nNodeId  ...  LogEndOffset  Lag  ...  Status\n2       ...  80            0    ...  Leader\n1       ...  80            0    ...  Follower\n3       ...  80            0    ...  Follower\n```\n\nAfter the stop of kafka-2:\n\n```text\nLeaderId:               1\nLeaderEpoch:            2\nHighWatermark:          96\n```\n\nWith one node left, the create fails after 60 seconds:\n\n```text\nError while executing topic command : Call(callName=createTopics, ...) timed out at ... after 1 attempt(s)\n```\n\nThe box shows some lines and columns. The offsets are different on your computer."}},
  {"h": "How coordination fails", "body": S5, "figure": FIG5,
   "refs": [{"title": "Cloudflare: A Byzantine failure in the real world (27 November 2020)", "url": CLOUDFLARE, "kind": "read"},
            {"title": "Jepsen: jetcd 0.8.2", "url": JEPSEN_JETCD, "kind": "read"}],
   "try": {"title": "Find the double payout", "minutes": 3,
    "steps": ["A service writes `payout batch-118 = sent` in one etcd transaction, with jetcd 0.8.2 and default retries.",
              "The answer of the first send is lost, and jetcd sends the transaction again.",
              "Write what the service sees, and one change that makes the retry safe."],
    "expect": "The first send committed. The second send runs the transaction again. If it compares on `version`, its compare now fails. Then jetcd reports a failure for a payout that went through. Set `retryMaxAttempts(0)`, and retry in your own code with an idempotency key, such as the batch id, that the transaction checks."}}
 ],
 "analogy": "Picture Anna and Ben, the two cashiers of the lesson on leases, and the office that lends the one pen. The office keeps a book where each loan gets the next number, and it lends the pen for 10 minutes. The office also keeps the staff list. A cashier who stops calling in is struck off when the time runs out. Then the office calls the next cashier in line. The number of the loan is the fencing token, and the tally refuses a lower number.\n\nThe picture breaks at the office. A real office sees a cashier who froze. A coordination service sees only heartbeats, and a frozen program sends none, as a dead one does.",
 "in_your_world": "You meet a coordination service when you run Kubernetes (its state is in etcd) or Kafka 4 (KRaft). Old Kafka clusters use ZooKeeper. In a JVM service you use it through Apache Curator or jetcd for a leader election or a lock. Check the lease or session timeout, because it is the time of a takeover after a crash. Check that the resource behind the lock checks a fencing token.",
 "mistake": "The usual mistake is to trust the lock: \"we hold the etcd lock, so only we write\". A holder that freezes past its lease writes when it wakes, and Jepsen lost about 18% of confirmed updates that way. Pass the create revision of the lock key as a token to the resource. The resource refuses a lower token in the same statement as the write.",
 "worked": {
  "title": "Fence the payout table with the election revision",
  "steps": [
   {"say": "The leader learns its token when it wins: the create revision of its election key. In the box, pod-b got 8.", "lang": "bash",
    "code": "$ ectl get --prefix settlement -w fields | grep -E '\"Key\"|\"CreateRevision\"'\n\"Key\" : \"settlement/694da2947adf2612\"\n\"CreateRevision\" : 8"},
   {"say": "Give the payout database one row that keeps the highest token it accepted. The check lives at the resource.", "lang": "sql",
    "code": "CREATE TABLE payout_fence (id int PRIMARY KEY, token bigint NOT NULL);\nINSERT INTO payout_fence VALUES (1, 0);"},
   {"say": "Each payout transaction moves the fence first, in one conditional statement. A lower token changes no row.", "lang": "sql",
    "code": "BEGIN;\nUPDATE payout_fence SET token = :token WHERE id = 1 AND token <= :token;   -- 1 row: go on; 0 rows: stop"},
   {"say": "The leader reads the count of changed rows. Zero rows means that a newer leader wrote: roll back, and stop acting as leader.", "lang": "text",
    "code": "fence = 8\npod-a:  UPDATE ... WHERE token <= 7   -> 0 rows -> ROLLBACK, step down\npod-b:  UPDATE ... WHERE token <= 8   -> 1 row  -> payouts written, COMMIT"}
  ]
 },
 "lab": {
  "title": "Build a coordination service and a fenced election",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/cons/l05/Coordinator.kt", f"{lab}/main/kotlin/sfz/cons/l05/Election.kt", f"{lab}/main/kotlin/sfz/cons/l05/Sim.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.cons.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. Each test runs on the simulated clock of `Sim`. On the test Mac, all 12 failed.",
   "Write `Coordinator.create` and `Coordinator.expire`. The 5 tests of `CoordinatorTest` pass.",
   "Write `Ledger.append` in `Election.kt`: refuse a token lower than the highest accepted. The first `ElectionTest` passes.",
   "Write `Candidate.campaign` and `Candidate.check`: lead if your node is first, else watch the node before yours.",
   "Run all 12. `FencingPropertyTest` runs 200 random minutes of pauses and crashes against the fenced ledger."
  ],
  "hints": [
   "The parent of `/election/n-` is `/election`: use `parentOf(path)`, and call `nextSequence` only for a sequential create.",
   "In `expire`, collect the paths first and delete them after the loop: `delete` changes the map.",
   "In `check`, read your own node again with `coord.get`. After a long pause it can be gone, and then you do not lead."
  ],
  "done_when": "All 12 tests in `sfz.cons.l05` pass."
 },
 "drill": {
  "title": "Write the election check from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `check()` for a candidate that holds `node`, an ephemeral sequential node under `electionPath`. If the node is gone, step out. If it is first, lead with its `createRevision` as the token. If not, watch only the node before it.\n\nThen compare with the answer.",
  "answer": {"lang": "kotlin", "title": "Election.kt (reference answer)", "src": kfun(ELECTION_SOL, "check"), "file": ELECTION_SOL}
 },
 "recap": [
  "A coordination service is a small consensus group, and programs use its four tools: compare-and-set, a counter, sessions and watches.",
  "ZooKeeper deletes an ephemeral znode when its session expires, about 30 seconds after the client stopped, and a watch fires one time.",
  "etcd gives one revision to each change, keeps old versions until a compaction, and deletes the keys of a lease when its TTL ends.",
  "The lowest create revision leads, and that revision is the fencing token that the resource checks in the same step as the write.",
  "Kafka 4 runs the same tools in KRaft: the epoch is the term, and the high watermark is the commit point.",
  "A partial network cut stopped the writes of etcd at Cloudflare, and jetcd retries ran committed transactions again."
 ],
 "quiz": [
  {"q": "A ZooKeeper lock has 200 waiting clients, and each watches the znode of the holder. The holder crashes. What occurs?",
   "options": ["One waiter wakes, chosen at random", "No waiter wakes, because watches do not fire for ephemeral znodes",
               "All 200 wake and ask the ensemble, and 199 lose", "ZooKeeper gives the lock to the next waiter itself"],
   "answer": 2,
   "why": "A watch fires for each client that set it, so 200 clients ask at the same moment. Watch only the znode just before your own, and a crash wakes one client. ZooKeeper gives out no locks: the recipe is in the client."},
  {"q": "A copy of a service registers under `/svc/fraud/` on a 10-second etcd lease. Its machine loses power. When do the other programs stop seeing it?",
   "options": ["At once, because etcd sees the closed connection", "About 10 seconds after its last keep-alive, plus the watch delay",
               "When its shutdown code runs", "Never, until a person deletes the key"],
   "answer": 1,
   "why": "A lease is a timer that the client resets. In the box, etcd deleted the key of a 10-second lease when the lease ended. The watch printed the DELETE. etcd goes by the lease, not by the connection. A watch event comes about 10 ms later in a healthy cluster."},
  {"q": "Two copies of the payout job both believe they lead. The key of A has create revision 120, and the key of B has 133. What must the payout table do?",
   "options": ["Accept both, because both have a valid lease", "Refuse 133, because 120 came first",
               "Refuse both until etcd confirms the leader", "After it accepted 133, refuse 120"],
   "answer": 3,
   "why": "The fence row keeps the highest token and refuses a lower one. The writes of A are good until the newer leader wrote. A check with etcd before each write does not close the gap, because a freeze can come between the answer and the write."},
  {"q": "A program keeps the list of live copies of a service with an etcd watch on a prefix. Does each read of that list need a linearizable read?",
   "options": ["Yes, a stale list breaks the service", "No: a list that is a little old is good, because a copy can die after any read",
               "Yes, because a watch skips events", "No, because etcd reads are always stale"],
   "answer": 1,
   "why": "A caller must handle a copy that died 1 second ago in any case, so a list some ms old is no new risk. A linearizable read goes through the leader with ReadIndex, as in the lesson on Raft, and it costs a round trip to a majority. Watches arrive in order and are not lost inside the kept history.",
   "from": "cons-04"},
  {"q": "In the Kafka box, two of three nodes are stopped. Why does `kafka-topics.sh --create` fail?",
   "options": ["The last node cannot make a majority of the voters, so KRaft commits no change", "A topic needs a replica on three brokers",
               "The tool connects to the wrong node", "The controller log is full"],
   "answer": 0,
   "why": "A new topic is a change to the controller log, and a change commits only on a majority of the voters: 2 of 3. On the test Mac, the create timed out after 60 seconds. The topic of the box had one partition with one replica, so the brokers were not the problem."}
 ],
 "terms": [
  {"term": "Coordination service", "plain": "A small consensus group (ZooKeeper, etcd, KRaft) that programs use to elect a leader, find live copies and take locks."},
  {"term": "Znode", "plain": "A small node in the tree of ZooKeeper, with a path, a few bytes of data and version numbers."},
  {"term": "Ephemeral node", "plain": "A znode, or an etcd key on a lease, that the service deletes when the session of its client ends."},
  {"term": "Session (lease)", "plain": "A grant with a timeout that the client renews with heartbeats. The keys of a session die with it."},
  {"term": "Watch", "plain": "A request to hear about the next change of a key. In ZooKeeper it fires one time; in etcd it can start from a past revision."},
  {"term": "Revision (zxid)", "plain": "The counter that grows with each change of the service. It gives an order to the changes."},
  {"term": "Fencing token", "plain": "A number that grows with each new leader. The resource refuses a write with a lower number than one it accepted."},
  {"term": "Epoch", "plain": "The Kafka word for a Raft term."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"We take an etcd lock before each payout run, so two runs cannot overlap.\" Explain when two runs can overlap, and what you add.",
  "answer": "The lock is a key on a lease. If the holder freezes past its lease, for example in a long GC pause, etcd deletes the key and the next copy takes the lock. The first copy does not know: when it wakes, it still writes payouts. Jepsen lost about 18% of confirmed updates with locks like this. I add a fencing token: the create revision of the lock key goes with each write, and the payout table refuses a token lower than the highest that it accepted, in the same statement as the write."
 },
 "deeper": {
  "minutes": 10,
  "body": "The KRaft details. In KIP-595, a follower whose log differs from the log of the leader gets a `DivergingEpoch` in the fetch answer. It says where to cut the log. An observer copies the metadata log and never votes, so each broker can follow the log.\n\nZooKeeper watches. Since ZooKeeper 3.6, a client can set a persistent, recursive watch. It stays in place after it fires, and it covers the children of the znode too.\n\nWatches are not a log. A ZooKeeper watch fires one time and says only that something changed. An etcd watch is ordered and can resume, but a compaction limits how far back. For a full stream of changes, use a log such as Kafka, and keep the coordination service for coordination.\n\nThe lease length. The lease is a trade: a short TTL takes over fast after a crash, and gives more false takeovers when a program only pauses. A fencing token makes a false takeover safe."
 },
 "sources": [
  {"title": "ZooKeeper 3.9 Programmer's Guide", "url": ZK_GUIDE},
  {"title": "etcd v3.6: API guarantees", "url": ETCD_API},
  {"title": "Jepsen: etcd 3.4.3", "url": JEPSEN_ETCD},
  {"title": "Cloudflare: A Byzantine failure in the real world", "url": CLOUDFLARE},
  {"title": "KIP-595: A Raft protocol for the metadata quorum", "url": KIP595}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/cons05_stage.py), added by another agent
from cons05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cons-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
