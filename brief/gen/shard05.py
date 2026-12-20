"""Lesson shard-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard05.py

The running example: the balances of the payments app in the three-node lab cluster (labs/env/cassandra-cluster.yml,
Cassandra 5.0.9), the account A-2002 above all. Each number and each output in the text comes from a run on the test
Mac (Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/shard-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :nosql:demo -Pmain={main}"
DC = "docker compose -f env/cassandra-cluster.yml"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


SPREAD = f"{lab}/demo/kotlin/sfz/shard/l05/demo/GossipSpreadDemo.kt"
PHI_SOLUTION = f"{lab}/solution/kotlin/sfz/shard/l05/PhiAccrual.kt"
CDOC = "https://cassandra.apache.org/doc/5.0/cassandra/"
FD_SRC = "https://github.com/apache/cassandra/blob/cassandra-5.0/src/java/org/apache/cassandra/gms/FailureDetector.java"

# ------------------------------------------------------------------ part 1
S0 = """Ask any node for the ring, and it answers from its own copy of the map. No node is in charge of the map.

The example of this lesson is the table `payments.balances` on the three-node lab cluster: `cass1`, `cass2` and `cass3`, Cassandra 5.0.9. The keyspace keeps 3 copies of each row, so each node holds each balance.

A client sends a write for `A-2002` to `cass2`. The node that takes a request is the coordinator, and any node can be one. Before it acts, `cass2` must answer two questions alone. Which nodes hold the copies of `A-2002`? Which of them are alive now?

Many systems keep the answers on one leader. Kafka with KRaft does this: the Kafka 4.1 docs name one active controller, with hot standbys. Cassandra copies the design of Dynamo instead: each node does the same job. So each node keeps the full map, one record for each node:

1. the address and the host ID, a name that the node picks on its first start;
2. the datacenter and the rack;
3. its 16 tokens, its places on the ring;
4. its state, such as NORMAL or shutdown, and its load;
5. its release and its schema version.

Each node also saves its view in two tables: `system.local` for itself and `system.peers_v2` for the others. After a restart, it starts from them.

From one map, each node computes the replicas alone. The same map and the same rules give the same answer on each node. Liveness is different: each node decides for itself who is up.

The box asks two nodes for the ring. On the test Mac, the two lists had the same three host IDs and 16 tokens each. Only the load differed, because each node measures its own load and hears the load of the others later.

Next action: run the box, and compare the Host ID columns of the two lists."""

def leader(s, x, y):
    s.card(x + 100, y + 6, 120, 44, "leader", "stone", sub="holds the map")
    for i, n in enumerate(("cass1", "cass2", "cass3")):
        s.card(x + 8 + i * 108, y + 106, 88, 34, n, "lilac")
        s.line(x + 52 + i * 108, y + 102, x + 160 + (i - 1) * 30, y + 56, "ln", True)

def everyone(s, x, y):
    for i, n in enumerate(("cass1", "cass2", "cass3")):
        s.card(x + 8 + i * 108, y + 90, 88, 50, n, "acc" if i == 1 else "lilac", sub="full map")
    s.line(x + 98, y + 115, x + 114, y + 115, "ln-b")
    s.line(x + 206, y + 115, x + 222, y + 115, "ln-b")
    s.text(x + 160, y + 40, "no leader to ask", "cap mute")

L0 = ("Two versions of one three-node cluster. With a leader, cass1, cass2 and cass3 each ask one leader that holds the "
      "map. In Cassandra, each of the three nodes holds the full map itself, and no leader exists.")
FIG0 = figure(
    "Each node holds the map; none asks a leader",
    "Where the map of the cluster lives, in two designs. A card is one node.",
    compare(L0, 150, ("One leader (KRaft)", leader), ("Cassandra", everyone)),
    compare(L0, 150, ("One leader (KRaft)", leader), ("Cassandra", everyone), wide=False),
    "On the test Mac, `nodetool status` on `cass1` and on `cass2` listed the same host IDs and 16 tokens for each node.")

TRY0 = sh("from the labs folder", f"""
{DC} up -d --wait
{DC} exec cass1 cqlsh -f /sfz/nosql-06-balances.cql
{DC} exec cass1 nodetool status
{DC} exec cass2 nodetool status payments
{DC} exec cass1 cqlsh -e "SELECT broadcast_address, data_center, rack, host_id, gossip_generation, release_version FROM system.local; SELECT peer, data_center, rack, host_id FROM system.peers_v2;"
""")

# ------------------------------------------------------------------ part 2
S1 = """Hash the key to a token, find the first token at or after it on the ring, and walk on clockwise. The first three different nodes hold the copies.

Murmur3 turns `A-2002` into the token 1517767796525818520. On the test Mac, `cqlsh` printed that number, and the lab function `TokenRing.murmur3` gives the same one. The ring is the range of 64-bit numbers, bent into a circle. Each node owns 16 tokens, so the ring of the lab has 48 ranges.

Where does a new node put its tokens? Random places give unequal shares with only 16 tokens. So `cassandra.yaml` in the lab image sets `allocate_tokens_for_local_replication_factor: 3`. The allocator places each token where the load of each node comes nearest to the average. On the test Mac, its tool `generatetokens` gave six nodes a load from 0.98 to 1.02 of the average.

The number of copies is the replication factor (RF). `NetworkTopologyStrategy` gives each datacenter its own RF, such as `{'dc1': 3}`. Inside a datacenter, it spreads the copies over racks:

1. Walk the ring once from the token of the key.
2. Take a node in a rack that holds no copy yet.
3. Skip a node in a used rack, unless the datacenter has fewer racks than copies.
4. Stop when each datacenter has its copies.

A rack is a set of machines that fail together, such as one power feed or one cloud zone. With three racks and RF 3, the loss of one rack leaves two copies. Keep the racks the same size. With racks of 2, 2 and 1 nodes and RF 3, the lone node holds a copy of each row. The lab test `the only node in its rack holds a copy of everything` checks it.

The snitch tells each node the datacenter and the rack of each node. The lab uses `GossipingPropertyFileSnitch`: each node reads its own rack from a file and announces it.

Next action: run the box, and find the replicas of `A-2002` in the output."""

FIG1 = figure(
    "A-2002 hashes to a token; the walk gives 3",
    "The stages from one account number to its three replicas, from left to right.",
    flow("Flow in four stages: the key A-2002, its Murmur3 token 1517767796525818520, the first token at or after it, "
         "which cass2 owns, and the walk clockwise that adds cass1 and cass3.",
         [("A-2002", "partition key", "peach"), ("Murmur3 token", ("1517...818520", "1517767796525818520"), "stone"),
          ("next token", "owner: cass2", "acc"), ("walk clockwise", "cass1, then cass3", "lilac")]),
    flow("Flow in four stages: the key A-2002, its token, the first token after it (cass2), and the walk that adds cass1 "
         "and cass3.",
         [("A-2002", "partition key", "peach"), ("Murmur3 token", "1517767796525818520", "stone"),
          ("next token", "owner: cass2", "acc"), ("walk clockwise", "cass1, then cass3", "lilac")], wide=False),
    "On the test Mac, `nodetool getendpoints payments balances A-2002` printed the addresses of cass2, cass1 and cass3, in this order.")

TRY1 = sh("from the labs folder", f"""
{DC} exec cass1 /opt/cassandra/tools/bin/generatetokens -n 6 -t 16 --rf 3 -v | grep "after allocating"
{DC} exec cass1 nodetool describering payments | grep -c "TokenRange("
{DC} exec cass1 cqlsh -e "SELECT account_id, token(account_id) FROM payments.balances;"
{DC} exec cass1 nodetool getendpoints payments balances A-2002
""")

# ------------------------------------------------------------------ part 3 (the video "cassandra-gossip" sits here)
S2 = """Once a second, each node picks one random peer, and the two swap what is new. That protocol is gossip.

Each node must hear each change, such as a new node with 16 tokens. It must also hear, again and again, that each node is alive. For that, each node raises its heartbeat, a counter, once a second.

The plain way is for each node to send its heartbeat to each other node each second. That is N × (N − 1) messages a second: 870 for 30 nodes. A node that missed a message, during a restart, never hears that news again.

Gossip spreads the news like a rumour. One node knows, then two, then about four. The number roughly doubles each round, so the news reaches N nodes in about log2(N) rounds. The demo of the box measured this, with 50 runs for each size:

| Nodes | log2(N) | Median rounds | Messages a round |
|---|---|---|---|
| 6 | 3 | 2 | 18 |
| 600 | 10 | 6 | 1,800 |
| 6,000 | 13 | 8 | 18,000 |

A node that missed the news hears it at its next exchange, so nothing is lost for good.

Each exchange sends only what is new. Each node numbers its own changes with one counter: each heartbeat and each change of a state takes the next version. An exchange has three messages:

1. Syn: the first node sends a digest, three numbers for each node: the name, the generation and the highest version that it knows.
2. Ack: the peer sends the states that it has in a newer version, and asks for the ones that are newer at the sender.
3. Ack2: the first node sends the states that the peer asked for.

On the test Mac, `nodetool gossipinfo` printed each state as `NAME:version:value`. The heartbeat of `cass3` went from 158 to 165 to 171 in two waits of 5 seconds, about one version a second.

Next action: run the demo of the box, and guess the median for 60 nodes first."""

def fig2(wide):
    return sequence(
        "Sequence between cass1 and cass2. cass1 knows the state of cass3 up to version 150, and cass2 knows it up to 157. "
        "cass1 sends a Syn with the digest cass3 at version 150. cass2 replies with an Ack that carries the states of cass3 "
        "newer than 150. cass1 answers with an Ack2 that carries what cass2 asked for.",
        [("cass1", "lilac"), ("cass2", "lilac")],
        [("note", 0, ("knows cass3 up to v150", "cass3: v150"), "stone"),
         ("note", 1, ("knows cass3 up to v157", "cass3: v157"), "stone"),
         ("call", 0, 1, ("Syn: digest cass3, v150", "Syn: cass3 v150")),
         ("reply*", 1, 0, ("Ack: cass3 states after v150", "Ack: newer states")),
         ("call", 0, 1, ("Ack2: states that cass2 asked for", "Ack2: what it asked")),
         ("note", 0, ("knows cass3 up to v157", "cass3: v157"), "mint")], wide=wide)

FIG2 = figure(
    "Two nodes swap digests; only new states go",
    "One exchange of gossip, from the top to the bottom. The versions 150 and 157 are an example.",
    fig2(True), fig2(False),
    "The order of the three messages is the order of `GossipCluster.exchange` in the lab, and of GossipDigestSyn, Ack and Ack2 in Cassandra.")

TRY2 = sh("from the labs folder", f"""
{DC} exec cass1 nodetool gossipinfo
for i in 1 2 3; do {DC} exec cass3 bash -c 'nodetool gossipinfo | grep -A2 "^/$(hostname -i)"'; sleep 5; done
./gradlew :nosql:demo -Pmain=sfz.shard.l05.demo.GossipSpreadDemoKt
""")

# ------------------------------------------------------------------ part 4
S3 = """A restarted node starts its version counter at 0 again, so each node compares the generation first. A higher generation wins, whatever the versions.

The generation is the start time of the node, in seconds since 1970. The block of `cass3` in the map of `cass1` shows it on the first line. Below it are the heartbeat and each state with its version. The figure reads one block.

The box stops `cass3` and starts it again. On the test Mac, this occurred:

1. Right after `stop`, `cass1` showed `heartbeat:2147483647` and `STATUS:314:shutdown,true`. A clean stop announces itself in gossip.
2. `cass1` and `cass2` each logged `is now DOWN` within 1 millisecond of each other, at once.
3. After `start`, the block showed the generation 1797777847, in place of 1797777700, and the heartbeat 25, in place of the old 157 and more.
4. `cass1` logged `Node /172.22.0.4:7000 has restarted, now UP`.

With versions only, the new heartbeat 25 loses to the old values, and the cluster keeps the old state of `cass3`. The lab has an experiment for that error.

A new node knows nobody. So its settings list seeds, the nodes to ask for the map first. In the lab, `CASSANDRA_SEEDS` is `cass1`. After the first contact, a seed is an ordinary node that the others also gossip with now and then. That keeps the cluster from splitting into two groups.

One rule matters. A seed does not bootstrap, the first-start step that copies data from the others: `shouldBootstrap` in the Cassandra source checks it. So a new node must not list itself as a seed. If it does, it joins the ring with none of the data of its ranges. The lesson on setting up a cluster runs that join.

Next action: run the box, and write the generation that you expect after the restart."""

def gossip_block(wide):
    W = 700 if wide else 340
    s = Svg(W, 200 if wide else 236, "The gossip block of cass3: the address, then generation 1797777847 (the start "
            "time), then heartbeat 25, then states such as DC:13:dc1, written as name, version and value.")
    rows = [("/172.22.0.4", "address of cass3", "stone"), ("generation:1797777847", "start time: compared first", "acc"),
            ("heartbeat:25", "version of the last beat", "lilac"), ("DC:13:dc1", "name : version : value", "lilac")]
    for i, (t, a, hue) in enumerate(rows):
        y = 12 + i * (46 if wide else 55)
        if wide:
            s.card(112, y, 260, 36, t, hue, "code")
            s.line(378, y + 18, 412, y + 18, "ln-b")
            s.text(422, y + 23, a, "lbl", "start")
        else:
            s.card(65, y, 210, 30, t, hue, "code sm")
            s.text(170, y + 46, a, "cap sm")
    return s.svg()

FIG3 = figure(
    "The generation comes first, then each version",
    "The block of `cass3` in the map of `cass1`, after the restart, with the meaning of each line.",
    gossip_block(True), gossip_block(False),
    "`nodetool gossipinfo` on the test Mac, trimmed. Before the restart, the same block had generation 1797777700.")

TRY3 = sh("from the labs folder", f"""
{DC} stop cass3
{DC} exec cass1 nodetool gossipinfo | grep -A4 "^/172"
{DC} start cass3
{DC} exec cass1 nodetool status          # again until each line shows UN
{DC} exec cass1 nodetool gossipinfo | grep -A2 "^/172"
{DC} logs cass1 | grep "has restarted"
""")

# ------------------------------------------------------------------ part 5
S4 = """A node marks a peer down when the silence is far longer than the usual gap between its heartbeats. The measure is phi, and the box freezes `cass3` to watch it.

Silence is the only evidence. A frozen program, a dead machine and a cut cable look the same from the other side: new heartbeats stop.

A fixed timeout fails. Heartbeats arrive only when some exchange carries them, so the gaps vary, and they grow across an ocean. A timeout tight enough for one building marks healthy nodes down on a long link.

The phi accrual failure detector learns the normal gap. For each peer, Cassandra keeps the last 1,000 gaps and their mean, m. Phi is t / (m × ln 10), with t the silence so far. Phi 1 means that a healthy node is this quiet 1 time in 10, and phi 8 means 1 time in 100 million. The node convicts the peer when phi passes `phi_convict_threshold`, 8 by default.

With m at 1 second, phi passes 8 after 8 × 2.303 × 1 = 18.4 seconds. On the test Mac, three freezes gave this:

- Phi of `cass3` rose by about 0.42 a second, so m was near 1 second.
- `cass1` logged `is now DOWN` 19.5, 19.8 and 20.3 seconds after the freeze.
- Phi of `cass2` stayed under 0.05.

Each node decides alone. In the first freeze, `cass2` marked `cass3` down 1.1 seconds before `cass1` did.

Two guards come from the Cassandra source. A gap over 2 seconds is not recorded, so one outage does not teach patience. A node that was frozen itself marks nobody down: `cass3` logged `Not marking nodes down due to local pause of 22944249011ns > 5000000000ns`.

Down is not gone. A down node keeps its tokens until a person removes it. A coordinator sends it no reads, and keeps hints of its writes for `max_hint_window`, 3 hours in the lab file.

Next action: run the box, and guess when phi passes 8."""

PHI = [("2 s", 0.87, "0.87"), ("5 s", 2.11, "2.11"), ("10 s", 4.18, "4.18"), ("14 s", 6.26, "6.26"),
       ("19 s", 7.93, "7.93"), ("22 s", 9.18, "9.18")]
def fig4(wide):
    return bars([(t, v, txt, "lilac") for t, v, txt in PHI], 10,
                "Bars of the phi of cass3 on cass1 after a freeze: 0.87 at 2 seconds, 2.11 at 5, 4.18 at 10, 6.26 at 14, "
                "7.93 at 19 and 9.18 at 22 seconds. A dashed mark shows the threshold 8.",
                5, wide=wide, ref=(8, "threshold 8"))

FIG4 = figure(
    "Phi grows with silence, passes 8 near 20 s",
    "The phi of `cass3` in the failure detector of `cass1`, by seconds after the freeze.",
    fig4(True), fig4(False),
    "First freeze on the test Mac, read with `nodetool failuredetector`. `cass1` logged `is now DOWN` 20.3 seconds after the freeze.")

TRY4 = sh("from the labs folder", f"""
{DC} pause cass3
{DC} exec cass1 bash -c 'echo "paused at $(date +%T)"; for i in $(seq 9); do sleep 2; echo "$(date +%T) $(nodetool failuredetector | grep 172 | tr -s " " | tr "\\n" " ")"; done; grep "is now DOWN" /var/log/cassandra/system.log | tail -1'
{DC} unpause cass3
{DC} logs cass3 | grep "local pause" | tail -1
""")

# ------------------------------------------------------------------ part 6
S5 = """A write at `QUORUM` goes to each live replica, and the coordinator answers after two of the three confirm. The box traces one write and one read of `A-2002` through `cass2`.

The write, step by step:

1. `cass2` hashes `A-2002` and walks its own ring: the replicas are `cass2`, `cass1` and `cass3`.
2. It asks its failure detector which replicas are up. `QUORUM` of 3 needs 2.
3. It sends the change, a mutation, to each live replica. As a replica itself, it appends to its commit log and its memtable.
4. It answers the client when two replicas confirm.

On the test Mac, the own write of `cass2` and the reply of `cass1` made two. The request completed after 28 milliseconds. `cass3` received the mutation after that, and applied it all the same.

If too few replicas are up, the coordinator refuses before it sends anything. With `cass3` stopped, a write at `ALL` failed at once: `Cannot achieve consistency level ALL`, with `required_replicas: 3` and `alive_replicas: 2`. The same write at `QUORUM` succeeded.

If fewer than two replies come within `write_request_timeout`, 2000 ms in the lab file, the client gets a write timeout.

A read at `QUORUM` repeats steps 1 and 2. Then it asks for the data from one replica and a digest, a short hash, from the next. In the trace, `cass2` read its own copy and asked `cass1` for a digest. `cass3` got no request, and the read took 7.4 milliseconds. Equal digests end the read. Different digests start a read repair, the subject of the lesson on leaderless replication.

The limit: gossip agrees within seconds, not at once. Two nodes can disagree about who is up for a second, as the freeze showed. That is acceptable for the choice of a replica.

Next action: run the box, and write which nodes get the mutation before you read the trace."""

def fig5(wide):
    return sequence(
        "Sequence with four parties: the client sends an UPDATE at QUORUM to cass2. cass2 writes its own copy and sends the "
        "mutation to cass1 and to cass3. cass1 confirms, and with its own write that is two, so cass2 answers the client "
        "after 28 milliseconds. cass3 applies the mutation later.",
        [("Client", "sky"), ("cass2", "lilac"), ("cass1", "lilac"), ("cass3", "lilac")],
        [("call", 0, 1, ("UPDATE A-2002, QUORUM", "UPDATE, QUORUM")),
         ("note", 1, ("own write: 1 of 2", "own: 1"), "stone"),
         ("call", 1, 2, "mutation"), ("call", 1, 3, "mutation"),
         ("reply", 2, 1, ("ack: 2 of 2", "ack: 2")),
         ("reply*", 1, 0, ("done, 28 ms", "done")),
         ("note", 3, ("applies it later", "later"), "stone")], wide=wide)

FIG5 = figure(
    "Two confirmations of three answer a QUORUM write",
    "The messages of one traced write, from the top to the bottom. The arrows to cass1 and cass3 leave together.",
    fig5(True), fig5(False),
    "`TRACING ON` in `cqlsh` on the test Mac: `Request complete` at 28 ms, before `cass3` received the mutation.")

TRY5 = sh("from the labs folder", f"""
{DC} exec cass2 cqlsh -e "CONSISTENCY QUORUM; TRACING ON; UPDATE payments.balances SET balance_minor = 4200 WHERE account_id = 'A-2002';"
{DC} exec cass2 cqlsh -e "CONSISTENCY QUORUM; TRACING ON; SELECT * FROM payments.balances WHERE account_id = 'A-2002';"
{DC} down -v
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "shard-05",
 "format": 2,
 "title": "Inside a Cassandra cluster: the token ring, gossip and failure detection",
 "minutes": 75,
 "goal": "By the end, you can find the replicas of a key on a Cassandra ring by hand. You can read the gossip state of a node, and say why a node marks a peer down.",
 "before": [
  {"id": "shard-02", "idea": "Consistent hashing puts each key on a ring of tokens, and each node owns several tokens, its vnodes."},
  {"id": "repl-07", "idea": "A leaderless write goes to each replica, and a quorum of the replies answers the client."}
 ],
 "warmup": {
  "q": "`cass3` of a three-node Cassandra 5.0 cluster freezes and sends nothing. With the default settings, about how long until `cass1` marks it down?",
  "options": ["About 1 second, because the nodes gossip each second",
              "About 20 seconds",
              "About 3 hours, the hint window",
              "Never: a person must mark it down"],
  "answer": 1,
  "why": "On the test Mac, three freezes gave 19.5, 19.8 and 20.3 seconds. Phi grows by about 0.43 for each mean gap of silence, and with gaps of 1 second it passes the threshold 8 after 18.4 seconds. The check runs once a second. Three hours is the hint window, and a person only removes a node for good."
 },
 "sections": [
  {"h": "Each node keeps the full map", "body": S0, "figure": FIG0,
   "refs": [{"title": "Cassandra 5.0: Dynamo (architecture)", "url": CDOC + "architecture/dynamo.html", "kind": "docs"},
            {"title": "Apache Kafka 4.1: KRaft (operations)", "url": "https://kafka.apache.org/41/operations/kraft/", "kind": "docs"}],
   "try": {"title": "See one map from two nodes", "minutes": 7,
    "steps": ["From the `labs` folder, start the cluster with the first line. On the test Mac, it took 3 minutes 24 seconds.",
              "Load the table `payments.balances` with the second line.",
              "Ask `cass1` and `cass2` for the ring, and compare the host IDs.",
              "Read the saved view of `cass1`. Leave the cluster on for the next boxes."],
    "code": TRY0,
    "expect": "The node lines of the two lists (your addresses and host IDs are different):\n\n```text\nUN  172.22.0.2  95.9 KiB    16      100.0%            19a9ccce-1c06-4ae3-9b2d-9fda5d61e80c  rack1\nUN  172.22.0.3  85.08 KiB   16      100.0%            83f3bc11-56b2-4d08-999c-d27057d82277  rack1\nUN  172.22.0.4  114.62 KiB  16      100.0%            f0c2bb2a-d8ac-4cf7-8e28-70ec11643898  rack1\n\nUN  172.22.0.2  119.81 KiB  16      100.0%            19a9ccce-1c06-4ae3-9b2d-9fda5d61e80c  rack1\nUN  172.22.0.3  112.97 KiB  16      100.0%            83f3bc11-56b2-4d08-999c-d27057d82277  rack1\nUN  172.22.0.4  114.62 KiB  16      100.0%            f0c2bb2a-d8ac-4cf7-8e28-70ec11643898  rack1\n```\n\n`UN` is Up and Normal. Owns is 100% on each node, because 3 copies on 3 nodes put each row on each node. `system.local` showed `release_version` 5.0.9 and `gossip_generation` 1797777571, and `system.peers_v2` listed the two other nodes. On the test Mac, `cass1` was 172.22.0.2, `cass2` 172.22.0.3 and `cass3` 172.22.0.4."}},
  {"h": "From a key to three nodes", "body": S1, "figure": FIG1,
   "refs": [{"title": "Cassandra 5.0: Dynamo, replication strategies and snitches", "url": CDOC + "architecture/dynamo.html", "kind": "docs"}],
   "try": {"title": "Find the replicas of A-2002", "minutes": 4,
    "steps": ["Run the token allocator for six nodes with 16 tokens each and RF 3.",
              "Count the ranges of the keyspace `payments`.",
              "Read the tokens of the three accounts.",
              "Ask for the replicas of `A-2002`."],
    "code": TRY1,
    "expect": "```text\nReplicated node load in rack=0 after allocating node 0: max 1.00 min 1.00 stddev 0.0000.\nReplicated node load in rack=0 after allocating node 1: max 1.00 min 1.00 stddev 0.0000.\nReplicated node load in rack=0 after allocating node 2: max 1.00 min 1.00 stddev 0.0000.\nReplicated node load in rack=0 after allocating node 3: max 1.03 min 0.98 stddev 0.0011.\nReplicated node load in rack=0 after allocating node 4: max 1.02 min 0.98 stddev 0.0005.\nReplicated node load in rack=0 after allocating node 5: max 1.02 min 0.98 stddev 0.0006.\n48\n\n account_id | system.token(account_id)\n------------+--------------------------\n     A-1001 |     -4994511478997274402\n     A-2002 |      1517767796525818520\n     M-0042 |      5210081981202411406\n\n172.22.0.3\n172.22.0.2\n172.22.0.4\n```\n\nThe first three nodes show 1.00, because with 3 copies on 3 nodes each node holds everything. The tokens of the accounts are the same on each machine. The replicas are `cass2`, `cass1` and `cass3`."}},
  {"h": "Gossip: one random peer a second", "body": S2, "figure": FIG2,
   "refs": [{"title": "Cassandra 5.0: Gossip (architecture)", "url": CDOC + "architecture/dynamo.html#gossip", "kind": "docs"}],
   "try": {"title": "Watch the heartbeat move", "minutes": 5,
    "steps": ["Print the full map of `cass1`, and find the block of `cass3`.",
              "Print the generation and the heartbeat of `cass3` three times, 5 seconds apart.",
              "Run the spread demo. It needs no Docker."],
    "code": TRY2,
    "expect": "The block of `cass3` (172.22.0.4 on the test Mac), trimmed:\n\n```text\n/172.22.0.4\n  generation:1797777700\n  heartbeat:157\n  LOAD:95:117371.0\n  SCHEMA:134:e83ea64b-2fe4-3799-913d-68435170a9ef\n  HOST_ID:2:f0c2bb2a-d8ac-4cf7-8e28-70ec11643898\n  STATUS_WITH_PORT:89:NORMAL,-1976979303913303890\n  TOKENS:88:<hidden>\n```\n\nThe loop printed heartbeat 158, 165 and 171. The demo:\n\n```text\nnodes   log2(N)   rounds: fastest  median  slowest   messages per round\n    6         3                 1       2        3   18\n   60         6                 3       4        5   180\n  600        10                 5       6        7   1,800\n 6000        13                 7       8        9   18,000\n```"}},
  {"h": "A restart: generation beats version", "body": S3, "figure": FIG3,
   "refs": [{"title": "Cassandra 5.0: seed_provider (configuration)", "url": CDOC + "managing/configuration/cass_yaml_file.html#seed_provider", "kind": "docs"},
            {"title": "Cassandra 5.0 source: StorageService.java (shouldBootstrap)", "url": "https://github.com/apache/cassandra/blob/cassandra-5.0/src/java/org/apache/cassandra/service/StorageService.java", "kind": "read"}],
   "try": {"title": "Restart a node, read its generation", "minutes": 4,
    "steps": ["Stop `cass3`, and print its block on `cass1` at once.",
              "Start `cass3`, and wait until `nodetool status` shows `UN` for it.",
              "Print the block again, and find the log line on `cass1`."],
    "code": TRY3,
    "expect": "Right after the stop:\n\n```text\n/172.22.0.4\n  generation:1797777700\n  heartbeat:2147483647\n  STATUS:314:shutdown,true\n```\n\nAfter the start (on the test Mac, `UN` came back after about 10 seconds):\n\n```text\n/172.22.0.4\n  generation:1797777847\n  heartbeat:25\ncass1-1  | INFO  [GossipStage:1] 2026-12-20T14:44:08,657 Gossiper.java:1546 - Node /172.22.0.4:7000 has restarted, now UP\n```"}},
  {"h": "Phi: when silence means down", "body": S4, "figure": FIG4,
   "refs": [{"title": "Cassandra 5.0 source: FailureDetector.java", "url": FD_SRC, "kind": "read"},
            {"title": "Hayashibara et al.: The phi accrual failure detector (2004)", "url": "https://doi.org/10.1109/RELDIS.2004.1353004", "kind": "read"}],
   "try": {"title": "Freeze a node, watch phi climb", "minutes": 4,
    "steps": ["Freeze `cass3` with `pause`: it sends no goodbye and no heartbeat.",
              "Print the phi of the two peers on `cass1` every 2 seconds. Guess when it passes 8.",
              "Unpause `cass3`, and read its own log line about the pause."],
    "code": TRY4,
    "expect": "```text\npaused at 14:44:40\n14:44:42 /172.22.0.4, 0.86664562 /172.22.0.3, 0.03427136\n14:44:45 /172.22.0.4, 2.11081675 /172.22.0.3, 0.03433829\n14:44:50 /172.22.0.4, 4.18495035 /172.22.0.3, 0.03442310\n14:44:54 /172.22.0.4, 6.26053301 /172.22.0.3, 0.03557963\n14:44:59 /172.22.0.4, 7.92845359 /172.22.0.3, 0.04360667\n14:45:02 /172.22.0.4, 9.17906570 /172.22.0.3, 0.00637570\nINFO  [GossipStage:1] 2026-12-20T14:45:00,339 Gossiper.java:1508 - InetAddress /172.22.0.4:7000 is now DOWN\n\ncass3-1  | WARN  [GossipTasks:1] 2026-12-20T14:45:02,718 FailureDetector.java:347 - Not marking nodes down due to local pause of 22944249011ns > 5000000000ns\n```\n\nNine lines print; three are cut here. The loop runs slower than every 2 seconds, because each `nodetool` call starts a new JVM. Three freezes on the test Mac gave the DOWN line 19.5, 19.8 and 20.3 seconds after the freeze."}},
  {"h": "One QUORUM write, one QUORUM read", "body": S5, "figure": FIG5,
   "refs": [{"title": "Cassandra 5.0: Tunable consistency", "url": CDOC + "architecture/dynamo.html#tunable-consistency", "kind": "docs"}],
   "try": {"title": "Trace a QUORUM write and read", "minutes": 4,
    "steps": ["Write the balance of `A-2002` at `QUORUM` through `cass2`, with tracing on.",
              "Read it back at `QUORUM`, and find which node sends a digest.",
              "Stop the cluster, and delete its data with the last line."],
    "code": TRY5,
    "expect": "The write trace, trimmed to the activity, the time and the source:\n\n```text\n Determining replicas for mutation                      | 14:47:22.753000 | 172.22.0.3\n Sending MUTATION_REQ message to cass1/172.22.0.2:7000  | 14:47:22.755000 | 172.22.0.3\n Sending MUTATION_REQ message to /172.22.0.4:7000       | 14:47:22.755001 | 172.22.0.3\n Appending to commitlog                                 | 14:47:22.755002 | 172.22.0.3\n MUTATION_RSP message received from /172.22.0.2:7000    | 14:47:22.767000 | 172.22.0.3\n Request complete                                       | 14:47:22.768960 | 172.22.0.3\n MUTATION_REQ message received from /172.22.0.3:7000    | 14:47:22.774000 | 172.22.0.4\n```\n\nThe read prints `A-2002 | 4200`, and its trace has `reading digest from /172.22.0.2:7000` and `Request complete` after 7429 microseconds. No line comes from 172.22.0.4. Your times are different."}}
 ],
 "analogy": "Picture an office with no manager, where each clerk keeps a copy of the staff list. Once a minute, each clerk calls one colleague at random, and the two copy the newer lines. A new clerk asks one known colleague, the seed, for the full list. A clerk back from leave writes a new start date, so the others replace the old line. The picture breaks at failure: a clerk hears a phone ring out. A node hears only silence, so it guesses from the usual gap between calls.",
 "in_your_world": "You meet this in each Cassandra or ScyllaDB cluster that your services use. `nodetool status` with a `DN` line is the failure detector of that node, not of the cluster: ask a second node before you act. When a driver logs that a host is down, compare the time with the `is now DOWN` lines of the nodes. A rack per cloud zone, with the same number of nodes in each zone, keeps a zone outage at one copy of three.",
 "mistake": "The usual mistake is a new node that lists itself in its own seed list. A seed does not bootstrap, so the node joins the ring with none of the data of its ranges. Nothing fails loudly. List only existing nodes as seeds, and check the load of the new node with `nodetool status` after the join.",
 "compare": {
  "title": "Who keeps the map: a leader, or each node",
  "head": ["", "A leader (Kafka with KRaft)", "Each node (Cassandra gossip)"],
  "rows": [["Where the map lives", "on the elected controller, copied to followers", "on each node, in full"],
           ["How a change spreads", "one log, in one order", "one random peer a second, Syn, Ack and Ack2"],
           ["Who decides that a node is down", "the controller", "each node, with its own phi"],
           ["When the decider dies", "an election, with no metadata changes meanwhile", "nothing to elect"],
           ["The price", "a second system to run and fail over", "two nodes can disagree for a second"]],
  "note": "On the test Mac, `cass2` marked `cass3` down 1.1 seconds before `cass1` did. The Kafka column comes from the design of KRaft, not from a run in this lesson."
 },
 "worked": {
  "title": "Place A-2002 by hand on the lab ring",
  "steps": [
   {"say": "Hash the key. The lab function gives the same token as `token(account_id)` in cqlsh.", "lang": "kotlin",
    "code": "TokenRing.murmur3(\"A-2002\")   // 1517767796525818520"},
   {"say": "Find the first token at or after the key in `nodetool ring`, then walk on and keep different nodes until there are three. All nodes are in rack1, so the walk skips only a node that is a replica already.", "lang": "text",
    "code": "1418945675984440840  cass3   before the key\n1655215616194562872  cass2   first token at or after the key: copy 1\n2108735200632395608  cass1   copy 2\n2481298075654792380  cass3   copy 3"},
   {"say": "Check the live replicas against the consistency level before anything goes out. This is the step that gives `Unavailable`.", "lang": "text",
    "code": "replicas          cass2, cass1, cass3\nQUORUM of RF 3    2 needed, 3 alive  -> send\nALL with cass3 down  3 needed, 2 alive  -> Unavailable, nothing sent"}
  ]
 },
 "lab": {
  "title": "Build gossip, phi and rack-aware placement",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/shard/l05/PhiAccrual.kt", f"{lab}/main/kotlin/sfz/shard/l05/Placement.kt", f"{lab}/main/kotlin/sfz/shard/l05/Gossip.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.shard.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, 21 of 22 failed; the `murmur3` test passed.",
   "In `PhiAccrual.kt`, write `heartbeat` and `phi` from their KDoc. The 6 tests of `PhiAccrualTest` pass.",
   "In `Placement.kt`, write `networkTopology`: one walk, one set of books for each datacenter. The 7 tests of `PlacementTest` pass.",
   "In `Gossip.kt`, write `examine` (five cases) and `apply` (generation first, then versions). All 22 tests pass.",
   "In `apply`, compare the versions only, and run the tests. The restart tests fail. Put the generation check back."
  ],
  "hints": [
   "The first heartbeat records `initialIntervalMillis`. A later gap over `maxIntervalMillis` stays out of the window. The heartbeat still becomes the last one.",
   "In `networkTopology`, `HashSet.add` returns false when the rack is in the set already.",
   "In `apply`, skip your own name. A higher generation replaces the full state. With equal generations, keep the higher version of each state."
  ],
  "done_when": "All 22 tests in `GossipTest`, `PhiAccrualTest` and `PlacementTest` pass."
 },
 "drill": {
  "title": "Write the phi detector from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `heartbeat` and `phi` of `PhiAccrualDetector`. Keep the last 1,000 gaps, and record no gap over 2 seconds. Phi is the silence over the mean gap, times 1 / ln 10. Then compare with the answer.",
  "answer": kt(PHI_SOLUTION)
 },
 "recap": [
  "Each Cassandra node keeps the full map of the cluster and computes the replicas of a key alone.",
  "A key hashes to a token, and a walk clockwise on the ring, with one copy for each rack, gives its replicas.",
  "Gossip sends each change to one random peer a second, so it reaches 6,000 nodes in a median of 8 rounds.",
  "The generation of a node is compared before its versions, so a restarted node wins with small versions.",
  "Phi measures the silence in mean gaps, and on the lab cluster it passed 8 about 20 seconds after a freeze.",
  "A QUORUM write goes to each live replica and answers after two confirmations; a read asks one node for data and one for a digest."
 ],
 "quiz": [
  {"q": "A cluster has 1,000 nodes, and one node changes its state. About how many rounds of gossip until each node knows?",
   "options": ["1,000 rounds, one for each node", "About 10 rounds", "1 round, because the node tells each peer", "About 100 rounds"],
   "answer": 1,
   "why": "The number of nodes that know roughly doubles each round, so it takes about log2(1,000), near 10, rounds. The demo measured a median of 6 rounds for 600 nodes and 8 for 6,000."},
  {"q": "`cass3` restarts. Its heartbeat is now 25, and the other nodes hold its old heartbeat 171. What do they do?",
   "options": ["Keep the old state, because 171 is higher than 25", "Ask a person to confirm the restart",
               "Replace the state, because the generation of cass3 is higher", "Mark cass3 down until its versions pass 171"],
   "answer": 2,
   "why": "Gossip compares the generation, the start time of the node, before the versions. On the test Mac, the generation went from 1797777700 to 1797777847, and `cass1` logged `has restarted, now UP`."},
  {"q": "A link between two datacenters has gaps of about 3 seconds between heartbeats in place of 1. What happens to the time until a dead peer is convicted?",
   "options": ["It stays at about 18 seconds", "It grows, because phi counts the silence in mean gaps",
               "It shrinks, because the threshold is lower", "It stops: phi never passes 8"],
   "answer": 1,
   "why": "Phi is t / (m × ln 10). A larger mean gap m needs a longer silence t for the same phi. The lab test `a faster rhythm convicts sooner` checks the same rule in the other direction. Cassandra records no gap over 2 seconds, so the real m has a limit."},
  {"q": "With RF 3 and all three nodes up, a client writes at `QUORUM` through `cass2`. To how many replicas does `cass2` send the mutation?",
   "options": ["To one, because two copies are enough with its own", "To two: itself and one other",
               "To each of the three live replicas", "To a quorum of the cluster, chosen at random"],
   "answer": 2,
   "why": "The coordinator sends each write to each live replica, whatever the level. The level only sets how many confirmations it waits for. In the trace, `cass3` received the mutation after the request was complete.",
   "from": "repl-07"},
  {"q": "`nodetool status` on `cass1` shows `DN` for `cass3`. What does that line prove?",
   "options": ["The failure detector of cass1 convicted cass3", "cass3 crashed and lost its data",
               "The cluster removed cass3 from the ring", "Each node now sees cass3 as down"],
   "answer": 0,
   "why": "Up and down are local decisions of each node, and they do not travel by gossip. A down node keeps its tokens until a person removes it. On the test Mac, `cass2` convicted `cass3` 1.1 seconds before `cass1` did."}
 ],
 "terms": [
  {"term": "Coordinator", "plain": "The node that takes a request and sends it to the replicas. Any node can be one."},
  {"term": "Endpoint state", "plain": "The record of one node in the map: generation, heartbeat and states such as DC, RACK, TOKENS and STATUS."},
  {"term": "Gossip", "plain": "Each second, each node swaps what is new with one random peer, in three messages: Syn, Ack and Ack2."},
  {"term": "Generation", "plain": "The start time of a node. It is compared before the versions, so a restart wins."},
  {"term": "Seed", "plain": "A node that a new node asks for the map first. A seed does not bootstrap."},
  {"term": "Snitch", "plain": "The part of Cassandra that knows the datacenter and the rack of each node."},
  {"term": "Phi accrual failure detector", "plain": "A detector that measures the silence of a peer in mean gaps, and convicts the peer when phi passes 8."}
 ],
 "explain_back": {
  "prompt": "A teammate sees `DN` for one node on one Cassandra node and wants to run `nodetool removenode` at once. Explain what `DN` means, what you check first, and why.",
  "answer": "`DN` means that the failure detector of that one node convicted the peer: its silence passed phi 8, about 20 seconds with gaps of 1 second. It is a local view. Other nodes can still see the peer as up, and a frozen or slow node also looks dead. So I ask a second node with `nodetool status`, check the log of the peer, and look at `nodetool gossipinfo` for a shutdown status. A down node keeps its tokens and gets hints for 3 hours. `removenode` is permanent, so I run it only for a node that will not come back."
 },
 "deeper": {
  "minutes": 10,
  "body": "SWIM is a membership protocol. Each member pings one random member each round, and asks other members to ping it if no answer comes. HashiCorp Consul uses a form of it, with the Lifeguard changes that stretch the timeouts of a slow member. Read the SWIM paper (Das, Gupta and Motivala, 2002) and compare its messages with Syn, Ack and Ack2.\n\nThe lab image ships `generatetokens`. Run it with `-n 12 --rf 3` and with racks, and compare the load lines with random tokens of the lesson on consistent hashing.\n\nThe file `labs/env/cassandra6.yml` starts Cassandra 6. Its Cluster Metadata Service keeps membership and tokens in one ordered log, which is the leader column of the compare table. This lesson did not run it."
 },
 "sources": [
  {"title": "Cassandra 5.0: Dynamo (architecture)", "url": CDOC + "architecture/dynamo.html"},
  {"title": "Cassandra 5.0 source: FailureDetector.java", "url": FD_SRC},
  {"title": "Hayashibara et al.: The phi accrual failure detector (2004)", "url": "https://doi.org/10.1109/RELDIS.2004.1353004"},
  {"title": "DeCandia et al.: Dynamo, Amazon's highly available key-value store (2007)", "url": "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/shard05_stage.py)
from shard05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
