"""Lesson shard-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard06.py

The running example: the lab cluster of labs/env/cassandra-cluster.yml (Cassandra 5.0.9), with 50,000 ledger rows
(env/cassandra/nosql-14-ledger.sh), a fourth node cass4 that joins and leaves, and a node cass5 in a second
datacenter. Each number and each output comes from a run on the test Mac (Apple M2 Max) or from a source that the
text names. The runs are listed in brief/retrofit/shard-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
DC = "docker compose -f env/cassandra-cluster.yml"
CDOC = "https://cassandra.apache.org/doc/5.0/cassandra/"


def kt(path):
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


SOLUTION = f"{lab}/solution/kotlin/sfz/shard/l06/RangeMovement.kt"

# ------------------------------------------------------------------ part 1
S0 = """Set the heap by hand, and give the rest of the RAM to the page cache. A Cassandra node is one Java program and the files that it owns, so these two choices decide most of its memory.

The program is `org.apache.cassandra.service.CassandraDaemon`. The image `cassandra:5.0.9` runs it on OpenJDK 17. In the lab image, `/etc/cassandra` holds the settings, `/var/lib/cassandra` the data and `/var/log/cassandra` the logs.

The data folder has four parts. Each one is a mechanism of an earlier lesson:

1. `commitlog/`: the log that each write goes to first. On the test Mac, it held two files of 32 MiB each, mostly empty.
2. `data/`: one folder for each keyspace, and in it one folder for each table, such as `balances-135634f0...`. The SSTables live there.
3. `hints/`: writes that wait for a replica that is down.
4. `saved_caches/`: the key cache, saved every 4 hours (`key_cache_save_period: 4h`), so a restarted node does not start cold.

Memory has two users. The heap holds the objects of Cassandra. The page cache of the kernel holds recent SSTable pages, and it serves most reads.

If you do not set the heap, the start script `cassandra-env.sh` sizes it from the memory that `free` reports. In a container, `free` reports the memory of the Docker VM, not the limit of the container. On the test Mac, `free -g` inside a lab node showed 7 GB, and the container limit is 1 GB. So the Compose file sets `MAX_HEAP_SIZE: 320M`, and the process runs with `-Xms320M -Xmx320M`. A node over its container limit is killed by the kernel.

The box lists the folders, the JVM flags and `nodetool info`. On the test Mac, the heap read 83.87 of 320.00 MB, and the bootstrap state was COMPLETED.

Next action: run the box, and find the line `Heap Memory (MB)` in `nodetool info`."""

def folders(wide):
    W = 700 if wide else 340
    s = Svg(W, 172 if wide else 300, "The data folder /var/lib/cassandra and its four parts: commitlog, the log of each write; "
            "data, the SSTables of each table; hints, writes for a replica that is down; saved_caches, the key cache.")
    rows = [("commitlog/", "each write first", "stone"), ("data/", "SSTables by table", "acc"),
            ("hints/", "for a down replica", "butter"), ("saved_caches/", "key cache, 4 h", "butter")]
    if wide:
        s.card(250, 8, 200, 36, "/var/lib/cassandra", "lilac", "code")
        for i, (t, a, hue) in enumerate(rows):
            x = 14 + i * 172
            s.line(350, 48, x + 76, 92, "ln-b")
            s.card(x, 96, 152, 36, t, hue, "code")
            s.text(x + 76, 156, a, "cap sm")
        return s.svg()
    s.card(70, 6, 200, 34, "/var/lib/cassandra", "lilac", "code")
    for i, (t, a, hue) in enumerate(rows):
        y = 60 + i * 60
        s.card(70, y, 200, 32, t, hue, "code")
        s.text(170, y + 48, a, "cap sm")
    return s.svg()

FIG0 = figure(
    "The data folder has four parts, one for each job",
    "The folder `/var/lib/cassandra` of `cass1` and what each part holds.",
    folders(True), folders(False),
    "`ls` and `du -sh` in `cass1` on the test Mac: data 776K, commitlog 76K, hints 4.0K, saved_caches 4.0K.")

TRY0 = sh("from the labs folder", f"""
{DC} up -d --wait
{DC} exec cass1 cqlsh -f /sfz/nosql-06-balances.cql
{DC} exec cass1 bash -c 'ls /var/lib/cassandra; du -sh /var/lib/cassandra/*; ls /var/lib/cassandra/data/payments; ps -o args= -C java | tr " " "\\n" | grep -E "^-Xm|^org.apache"; free -g | head -2'
{DC} exec cass1 nodetool info
""")

# ------------------------------------------------------------------ part 2
S1 = """Decide six settings before the first start of a node. Most of the 2,486 lines of `cassandra.yaml` in the lab image stay as they are. Some of the six cannot change in place later.

| Setting | Lab value | Why it matters |
|---|---|---|
| `cluster_name` | `sfz-ring` | gossip refuses a node with another name |
| `seeds` | `cass1` | the nodes that a new node asks first; never a new node |
| `listen_address` | the address of the node | the file says that 0.0.0.0 "is always wrong" |
| `endpoint_snitch` | `GossipingPropertyFileSnitch` | reads `dc=` and `rack=` from `cassandra-rackdc.properties` |
| `num_tokens` | 16 | read only at the first start |
| `commitlog_sync` | `periodic`, 10000ms | the commit log reaches the disk every 10 seconds |

The last row has a cost. With `periodic`, a node confirms a write before the commit log reaches the disk. A power cut of one machine can lose its last 10 seconds of writes. The other replicas still hold them, so RF 3 is part of the durability.

The production page of the Cassandra 5.0 docs gives two rules. Production clusters must not use `SimpleStrategy`. A change of the racks after the cluster is set up is not supported.

The keyspaces of the lab break the first rule. `describecluster` printed `system_auth` on `SimpleStrategy` with one copy, and `system_traces` with two. `system_auth` holds the users and passwords. With logins on and one copy, the loss of one node can lock out each user. Before real traffic, change `system_auth` to `NetworkTopologyStrategy` with 3 copies in each datacenter, and repair it.

The keyspace names a datacenter: `{'dc1': 3}`. The name must match what the snitch reports, character for character.

Next action: run the box, and find the one keyspace with one copy."""

TRY1 = sh("from the labs folder", f"""
{DC} exec cass1 bash -c 'grep -nE "^(cluster_name|num_tokens|listen_address|rpc_address|endpoint_snitch|commitlog_sync|commitlog_sync_period):|- seeds:" /etc/cassandra/cassandra.yaml; grep -v "^#" /etc/cassandra/cassandra-rackdc.properties | grep .'
{DC} exec cass1 nodetool describecluster
""")

# ------------------------------------------------------------------ part 3 (the video "cassandra-join" sits here)
S2 = """Start the new node with the same cluster name, the same seeds and empty data folders. It bootstraps: it takes 16 tokens and streams its share from the old nodes. On the test Mac, `cass4` went from start to NORMAL in about 70 seconds.

The log of `cass4` shows the steps:

1. `JOINING: waiting for ring information`: it asks the seed for the map and the schema.
2. `getting bootstrap token`, then `Selected tokens [...]`: the allocator picks 16 tokens. Gossip announces them, and the others show `cass4` as `UJ`, up and joining. From now, coordinators also send `cass4` each new write for its future ranges.
3. `sleeping 30000 ms for pending range setup`: the wait gives gossip time to reach each node.
4. `Starting to bootstrap...`: it streams. `cass4` received 266, 292 and 297 KiB from the three old nodes.
5. `state jump to NORMAL`: it shows `UN`, and owns 73.2% of the data.

Which old node sends a range? For the keyspace `payments`, `cass4` logged 47 lines `Bootstrap: range ... exists on ...`. Each range comes from the replica that `cass4` replaces: the node that held the range before and does not hold it after. A write that only the replaced node and one other confirmed stays on two nodes. A copy from another replica can leave that write on one node. The lab models this rule and checks it against a captured log.

Join one node at a time, and wait for `UN`. Two joins at once each compute their ranges against a ring that is about to change.

On the test Mac, the old nodes kept their data. Each one showed 1.18 MiB of load during and after the join, the same as before it. The next part removes the extra copies.

Next action: run the box, and run `nodetool status payments` every 20 seconds until `cass4` shows `UN`."""

def fig2(wide):
    return sequence(
        "Sequence with three parties: cass4 asks the seed cass1 for the map and the schema. cass4 announces 16 tokens by "
        "gossip and shows UJ. It sleeps 30 seconds. Then it asks the old replicas for its ranges, and they stream about "
        "280 KiB each. cass4 switches to NORMAL.",
        [("cass4 (new)", "peach"), (("cass1 (seed)", "seed"), "lilac"), (("old replicas", "old"), "lilac")],
        [("call", 0, 1, ("map and schema?", "map?")),
         ("reply", 1, 0, ("48 tokens, the tables", "48 tokens")),
         ("call", 0, 2, ("gossip: 16 tokens, BOOT", "16 tokens")),
         ("note", 0, ("sleep 30 s: UJ", "sleep 30 s"), "stone"),
         ("call", 0, 2, ("stream my 47 ranges", "47 ranges?")),
         ("reply*", 2, 0, ("266, 292, 297 KiB", "about 280 KiB each")),
         ("note", 0, ("NORMAL: UN", "UN"), "mint")], wide=wide)

FIG2 = figure(
    "A new node waits 30 s, then streams each range",
    "The messages of one bootstrap, from the top to the bottom. The old replicas are cass1, cass2 and cass3.",
    fig2(True), fig2(False),
    "The log of `cass4` on the test Mac: from the first JOINING line to NORMAL in 62 seconds, 30 of them the sleep.")

TRY2 = sh("from the labs folder", f"""
{DC} exec cass1 bash /sfz/nosql-14-ledger.sh
for n in cass1 cass2 cass3; do {DC} exec $n nodetool flush payments; done
{DC} --profile grow up -d cass4
{DC} exec cass1 nodetool status payments        # again until cass4 shows UN
{DC} logs cass4 | grep -E "JOINING|Receiving|state jump"
""")

# ------------------------------------------------------------------ part 4
S3 = """Run `nodetool cleanup` on each old node after the last join, one node at a time. Cassandra does not delete the rows of a range that a node no longer owns, so without cleanup the extra copies stay on disk.

On the test Mac, each old node held all 5,000 partitions of `payments.ledger` after the join. Cleanup rewrote the SSTables of each node without the ranges that it gave away. Each run took less than a second on this small table:

| Node | Owns after the join | Partitions before | Partitions after |
|---|---|---|---|
| cass1 | 74.7% | 5,000 | 3,700 |
| cass2 | 74.7% | 5,000 | 3,725 |
| cass3 | 77.4% | 5,000 | 3,886 |

The counts are estimates of `tablestats`, and they follow the shares. A minute later, the load of the old nodes read 930 to 972 KiB, down from 1.18 MiB. The new load travels by gossip, so it shows late.

Cleanup is a compaction: it reads and writes each SSTable. On a real node with terabytes, it costs hours of disk work. That is why you run it on one node at a time, after the last join of a growth step.

Removal is a join in reverse. `nodetool decommission` runs on the node that leaves. It marks the node LEAVING, sleeps 30 seconds, streams its ranges and its hints to the new owners, and announces that it left. On the test Mac, the decommission of `cass4` took 63 seconds, and the three old nodes went back to 100%.

A dead node cannot stream. For it, `nodetool removenode` with its host ID makes the other replicas stream its ranges. Run it only for a node that will not come back.

Next action: run the box, and compare the partition counts before and after cleanup."""

PARTS = [("cass1 before", 5000, "5,000", "lilac"), ("cass1 after", 3700, "3,700", "lilac"),
         ("cass2 after", 3725, "3,725", "lilac"), ("cass3 after", 3886, "3,886", "lilac")]
def fig3(wide):
    return bars(PARTS, 5000, "Bars of the partitions of payments.ledger: cass1 held 5,000 before cleanup, and after cleanup cass1 "
                "held 3,700, cass2 3,725 and cass3 3,886.", 1, wide=wide)

FIG3 = figure(
    "Cleanup cuts each old node to its share",
    "Partitions of `payments.ledger` on the old nodes, from `nodetool tablestats` (an estimate).",
    fig3(True), fig3(False),
    "Test Mac, after `cass4` joined. Before cleanup, each old node showed 5,000; after it, near its share of 74.7% or 77.4%.")

TRY3 = sh("from the labs folder", f"""
{DC} exec cass1 nodetool tablestats payments.ledger | grep "Number of partitions"
for n in cass1 cass2 cass3; do {DC} exec $n nodetool cleanup payments; done
for n in cass1 cass2 cass3; do {DC} exec $n nodetool tablestats payments.ledger | grep "Number of partitions"; done
{DC} exec cass4 nodetool decommission
{DC} --profile grow rm -sfv cass4
""")

# ------------------------------------------------------------------ part 5
S4 = """Schedule repair, drain before each restart, and copy snapshots off the node. Cassandra starts none of these jobs by itself.

Repair compares the copies range by range with Merkle trees, and streams the ranges that differ. Hints cover a replica that is down for up to 3 hours, and read repair covers the keys that clients read. Repair covers the rest.

Deletes give repair a deadline. A tombstone, the mark of a delete, stays for `gc_grace_seconds`: 864000, 10 days, on the lab table. A replica that misses the tombstone for longer can bring the deleted row back. The repair page of the docs suggests an incremental repair every 1 to 3 days and a full repair every 1 to 3 weeks. It says that a repair of each node at least once every 7 days prevents the old rows.

The box makes `cass3` miss a write. With hints off on `cass1` and `cass2`, `cass3` stops, and a write at `QUORUM` succeeds on the other two. On the test Mac, `cass3` then read the row at `ONE` as 0 rows. `nodetool repair --preview --full` found 3 mismatching ranges. `nodetool repair --full` on `cass3` took 1.6 seconds, and the same read returned the row.

A restart starts with `nodetool drain`. It announces the shutdown in gossip, so the peers mark the node down at once, and it flushes each memtable. On the test Mac, `cass2` logged `DRAINED`, and after the restart `Log replay complete, 0 replayed mutations in 19 ms`. `cass1` saw it up again 10 seconds after the drain. Restart one node at a time, and wait for `UN` before the next one.

`nodetool snapshot` flushes and hard-links each SSTable into `snapshots/<tag>/`, with a `schema.cql`. The live file and its snapshot copy had the same inode, 1969037. A snapshot is not a backup until you copy it off the node. Then clear it with `nodetool clearsnapshot`, or it keeps old SSTables on the disk.

Next action: run the repair block of the box, and read the row on `cass3` before and after."""

def fig4(wide):
    return sequence(
        "Sequence with three parties: cass3 is stopped while a client writes at QUORUM to cass1 and cass2, which confirm. "
        "cass3 starts and reads 0 rows at ONE. Then nodetool repair on cass3 compares Merkle trees with cass1 and cass2, "
        "and they stream the mismatching ranges. cass3 then returns the row.",
        [("Client", "sky"), (("cass1, cass2", "cass1, 2"), "lilac"), ("cass3", "lilac")],
        [("note", 2, "stopped", "stone"),
         ("call", 0, 1, ("INSERT at QUORUM", "INSERT")),
         ("reply", 1, 0, ("2 of 3 confirm", "2 of 3")),
         ("note", 2, ("started: 0 rows at ONE", "0 rows"), "stone"),
         ("call", 2, 1, ("repair: Merkle trees", "Merkle trees")),
         ("reply*", 1, 2, ("stream 3 ranges", "3 ranges")),
         ("note", 2, ("the row, at ONE", "the row"), "mint")], wide=wide)

FIG4 = figure(
    "Repair streams the ranges that a replica missed",
    "The messages around one missed write, from the top to the bottom. Hints are off, so only repair fixes `cass3`.",
    fig4(True), fig4(False),
    "Test Mac: the preview found 3 mismatching ranges; the full repair on `cass3` took 1.6 seconds.")

TRY4 = sh("from the labs folder", f"""
for n in cass1 cass2; do {DC} exec $n nodetool disablehandoff; done
{DC} stop cass3
{DC} exec cass1 cqlsh -e "CONSISTENCY QUORUM; INSERT INTO payments.ledger (account_id, entry_id, amount_minor, memo) VALUES ('A-01001', 900004, 700, 'refund pay-81726');"
{DC} start cass3                                 # wait until cqlsh on cass3 answers
for n in cass1 cass2; do {DC} exec $n nodetool enablehandoff; done
{DC} exec cass3 cqlsh -e "CONSISTENCY ONE; SELECT * FROM payments.ledger WHERE account_id = 'A-01001' AND entry_id = 900004;"
{DC} exec cass1 nodetool repair --preview --full payments
{DC} exec cass3 nodetool repair --full payments
{DC} exec cass3 cqlsh -e "CONSISTENCY ONE; SELECT * FROM payments.ledger WHERE account_id = 'A-01001' AND entry_id = 900004;"

{DC} exec cass2 nodetool drain
{DC} restart cass2
{DC} logs cass2 | grep -E "DRAINED|Log replay complete"

{DC} exec cass1 nodetool snapshot -t before-upgrade payments
{DC} exec cass1 bash -c 'cd /var/lib/cassandra/data/payments/ledger-*/ && ls -i *-Data.db snapshots/before-upgrade/*-Data.db'
{DC} exec cass1 nodetool clearsnapshot -t before-upgrade payments
""")

# ------------------------------------------------------------------ part 6
S5 = """Add the second datacenter, then rebuild its nodes from the first one, and only then send clients to it. Before the rebuild, a read in the new datacenter returns no rows, and no error.

A second datacenter serves three needs: the loss of a region, users far away, and heavy reports away from the payment nodes. Each datacenter keeps full copies with its own replication factor. A client in a region reads and writes at `LOCAL_QUORUM`, a majority of the copies in its own datacenter. So no round trip to the other region is in its path.

The steps, as the box ran them:

1. Start `cass5` with `dc=dc2` and `auto_bootstrap: false`. It joins with no stream, and owns 0.0% of `payments`. On the test Mac, it was up after 40 seconds.
2. Run `ALTER KEYSPACE payments` with `'dc2': 1`. Cassandra warns: `When increasing replication factor you need to run a full (-full) repair to distribute the data.`
3. A read on `cass5` at `LOCAL_ONE` now asks the one dc2 replica, which holds nothing: `(0 rows)`.
4. `nodetool rebuild -- dc1` on `cass5` streams its share from dc1. On the test Mac, it received 396, 447 and 402 KiB from the three dc1 nodes.
5. The same read returns `A-01001 | 900001 | 4200 | refund pay-81723`, and `cass5` owns 100.0% in dc2.

In production, use 3 copies in each datacenter, and add dc2 to `system_auth`, `system_distributed` and `system_traces` too.

The checklist below the parts collects the choices of this lesson. Most of it is decided before the first node starts. The cluster name, the tokens, the snitch and the racks do not change in place.

Next action: run the box, and read the row on `cass5` before and after the rebuild."""

FIG5 = figure(
    "A new datacenter reads 0 rows until its rebuild",
    "The stages of adding dc2 with one node, from left to right.",
    flow("Flow in four stages: cass5 starts in dc2 with auto_bootstrap false and owns 0 percent; ALTER KEYSPACE adds dc2 "
         "with one copy; a read at LOCAL_ONE on cass5 returns 0 rows; rebuild from dc1 streams the data, and the read "
         "returns the row.",
         [("cass5 starts", "owns 0.0%", "peach"), ("ALTER KEYSPACE", "'dc2': 1", "stone"),
          ("LOCAL_ONE read", "0 rows", "acc"), ("rebuild -- dc1", "the row is back", "mint")]),
    flow("Flow in four stages: cass5 starts and owns 0 percent; ALTER KEYSPACE adds dc2; a LOCAL_ONE read returns 0 rows; "
         "rebuild from dc1 brings the row.",
         [("cass5 starts", "owns 0.0%", "peach"), ("ALTER KEYSPACE", "'dc2': 1", "stone"),
          ("LOCAL_ONE read", "0 rows", "acc"), ("rebuild -- dc1", "the row is back", "mint")], wide=False),
    "Test Mac: the rebuild took 1.3 seconds and streamed about 1.2 MiB in all from three nodes.")

TRY5 = sh("from the labs folder", f"""
{DC} --profile dc2 up -d --wait cass5
{DC} exec cass1 nodetool status
{DC} exec cass1 cqlsh -e "ALTER KEYSPACE payments WITH replication = {{'class': 'NetworkTopologyStrategy', 'dc1': 3, 'dc2': 1}};"
{DC} exec cass5 cqlsh -e "CONSISTENCY LOCAL_ONE; SELECT * FROM payments.ledger WHERE account_id = 'A-01001' AND entry_id = 900001;"
{DC} exec cass5 nodetool rebuild -- dc1
{DC} exec cass5 cqlsh -e "CONSISTENCY LOCAL_ONE; SELECT * FROM payments.ledger WHERE account_id = 'A-01001' AND entry_id = 900001;"
{DC} --profile grow --profile dc2 down -v
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "shard-06",
 "format": 2,
 "title": "Setting up and running a Cassandra cluster",
 "minutes": 75,
 "goal": "By the end, you can set up a Cassandra node, add and remove a node, and say which data moves. You can keep a cluster healthy with cleanup, repair, drain and snapshots, and add a second datacenter.",
 "before": [
  {"id": "shard-05", "idea": "Each Cassandra node keeps the full map, and the replicas of a key come from a walk clockwise on the token ring."},
  {"id": "shard-03", "idea": "When a node joins, some ranges move to it, and the other nodes keep serving during the move."},
  {"id": "repl-07", "idea": "Hints and read repair fix some missed writes; anti-entropy repair fixes the rest."}
 ],
 "warmup": {
  "q": "A fourth node joins a three-node Cassandra cluster with RF 3. It streams its share and shows `UN`. What do the three old nodes do with the rows that they no longer own?",
  "options": ["They delete them when the stream ends",
              "They keep them until `nodetool cleanup` runs on each",
              "They drop them at the next routine compaction",
              "They move them to the hints folder"],
  "answer": 1,
  "why": "On the test Mac, each old node still held all 5,000 partitions of the ledger after the join. `nodetool cleanup` cut `cass1` to 3,700. A routine compaction keeps each row that it finds, and the hints folder holds writes for a replica that is down."
 },
 "sections": [
  {"h": "A node: one JVM and four folders", "body": S0, "figure": FIG0,
   "refs": [{"title": "Cassandra 5.0: Production recommendations", "url": CDOC + "getting-started/production.html", "kind": "docs"}],
   "try": {"title": "Look inside a node", "minutes": 7,
    "steps": ["From the `labs` folder, start the cluster. On the test Mac, it took 3 minutes 30 seconds.",
              "Load the table `payments.balances`.",
              "List the data folder and the JVM flags of `cass1`.",
              "Read `nodetool info`, and find the heap and the bootstrap state."],
    "code": TRY0,
    "expect": "```text\ncommitlog\ndata\nhints\nsaved_caches\n76K\t/var/lib/cassandra/commitlog\n776K\t/var/lib/cassandra/data\n4.0K\t/var/lib/cassandra/hints\n4.0K\t/var/lib/cassandra/saved_caches\nbalances-135634f0fc8611f184af47bafbf5e2e3\n-Xms320M\n-Xmx320M\norg.apache.cassandra.service.CassandraDaemon\n               total        used        free      shared  buff/cache   available\nMem:               7           6           0           0           1           0\n```\n\n`nodetool info`, trimmed:\n\n```text\nGeneration No          : 1797778592\nHeap Memory (MB)       : 83.87 / 320.00\nData Center            : dc1\nRack                   : rack1\nKey Cache              : entries 13, size 1.02 KiB, capacity 16 MiB, ..., 14400 save period in seconds\nBootstrap state        : COMPLETED\n```\n\nThe table folder has the table ID in its name. `free` shows the memory of the Docker VM, not the 1 GB limit of the container."}},
  {"h": "cassandra.yaml: six early choices", "body": S1,
   "no_figure": "The part is six settings with the same three properties: a table shows them better than a drawing.",
   "refs": [{"title": "Cassandra 5.0: cassandra.yaml reference", "url": CDOC + "managing/configuration/cass_yaml_file.html", "kind": "docs"},
            {"title": "Cassandra 5.0: Production recommendations", "url": CDOC + "getting-started/production.html", "kind": "docs"}],
   "try": {"title": "Read the real settings", "minutes": 3,
    "steps": ["Print the six settings with their line numbers, and the rack file.",
              "Print `nodetool describecluster`, and read the keyspaces at the end."],
    "code": TRY1,
    "expect": "```text\n26:cluster_name: sfz-ring\n42:num_tokens: 16\n634:commitlog_sync: periodic\n636:commitlog_sync_period: 10000ms\n706:      - seeds: \"cass1\"\n981:listen_address: 172.23.0.2\n1090:rpc_address: 0.0.0.0\n1556:endpoint_snitch: GossipingPropertyFileSnitch\ndc= dc1\nrack= rack1\n```\n\nThe end of `describecluster`:\n\n```text\nKeyspaces:\n\tsystem_traces -> Replication class: SimpleStrategy {replication_factor=2}\n\tsystem_distributed -> Replication class: SimpleStrategy {replication_factor=3}\n\tsystem_auth -> Replication class: SimpleStrategy {replication_factor=1}\n\tpayments -> Replication class: NetworkTopologyStrategy {dc1=3}\n\tsystem_schema -> Replication class: LocalStrategy {}\n\tsystem -> Replication class: LocalStrategy {}\n```\n\n`system_auth` has one copy. `LocalStrategy` keyspaces belong to one node and are not copied. Your address is different."}},
  {"h": "A new node joins and streams", "body": S2, "figure": FIG2,
   "refs": [{"title": "Cassandra 5.0: Adding, replacing, moving and removing nodes", "url": CDOC + "managing/operating/topo_changes.html", "kind": "docs"}],
   "try": {"title": "Add cass4 to the ring", "minutes": 5,
    "steps": ["Load 50,000 ledger rows (about 27 seconds), and flush each node.",
              "Start `cass4`, which the Compose file keeps behind the profile `grow`.",
              "Run `nodetool status payments` until `cass4` shows `UN`. Guess its Owns first.",
              "Read the log of `cass4`."],
    "code": TRY2,
    "expect": "While `cass4` (172.23.0.5) joins, then after:\n\n```text\nUJ  172.23.0.5  30.89 KiB  16      ?                 4e648018-b676-4689-95fd-57efd7a23307  rack1\n\nUN  172.23.0.3  1.18 MiB    16      74.7%             5207043b-c767-45b4-8566-0ace55b381e7  rack1\nUN  172.23.0.5  110.26 KiB  16      73.2%             4e648018-b676-4689-95fd-57efd7a23307  rack1\nUN  172.23.0.4  1.18 MiB    16      77.4%             3d40d79a-0394-4441-82ac-8c1bf907bf24  rack1\nUN  172.23.0.2  1.18 MiB    16      74.7%             78e90f9a-e67e-4447-b1e4-7917209fcd23  rack1\n```\n\nThe log of `cass4`, trimmed to the messages:\n\n```text\n15:01:17 JOINING: waiting for ring information\n15:01:33 JOINING: schema complete, ready to bootstrap\n15:01:33 JOINING: getting bootstrap token\n15:01:49 JOINING: sleeping 30000 ms for pending range setup\n15:02:19 JOINING: Starting to bootstrap...\n15:02:19 Prepare completed. Receiving 2 files(266.286KiB), sending 0 files(0B)\n15:02:19 Prepare completed. Receiving 2 files(291.702KiB), sending 0 files(0B)\n15:02:19 Prepare completed. Receiving 2 files(296.520KiB), sending 0 files(0B)\n15:02:19 Node /172.23.0.5:7000 state jump to NORMAL\n```"}},
  {"h": "Cleanup, then decommission", "body": S3, "figure": FIG3,
   "refs": [{"title": "Cassandra 5.0: Cleanup data after range movements", "url": CDOC + "managing/operating/topo_changes.html", "kind": "docs"}],
   "try": {"title": "Clean up, then remove cass4", "minutes": 4,
    "steps": ["Read the partition count on `cass1`.",
              "Run `nodetool cleanup payments` on the three old nodes, one after the other, and count again.",
              "Decommission `cass4` (about 60 seconds), then remove its container."],
    "code": TRY3,
    "expect": "```text\n\t\tNumber of partitions (estimate): 5000\n\t\tNumber of partitions (estimate): 3700\n\t\tNumber of partitions (estimate): 3725\n\t\tNumber of partitions (estimate): 3886\n```\n\nThe decommission returns after about 63 seconds. The log of `cass4` has `LEAVING: sleeping 30000 ms`, `LEAVING: streaming hints to other nodes`, `Announcing that I have left the ring for 30000ms` and `DECOMMISSIONED`. Then `nodetool status` shows three nodes at 100.0%. Your counts are close to these, not equal: the tokens of `cass4` are different on each run."}},
  {"h": "Repair, drain and snapshots", "body": S4, "figure": FIG4,
   "refs": [{"title": "Cassandra 5.0: Repair", "url": CDOC + "managing/operating/repair.html", "kind": "docs"},
            {"title": "Cassandra 5.0: Backups (snapshots)", "url": CDOC + "managing/operating/backups.html", "kind": "docs"}],
   "try": {"title": "Repair a missed write", "minutes": 6,
    "steps": ["Switch hints off, stop `cass3`, write one row at `QUORUM`, and start `cass3`.",
              "Read the row on `cass3` at `ONE`. Guess the result first.",
              "Preview a full repair, run it on `cass3`, and read the row again.",
              "Drain and restart `cass2`, then take a snapshot and compare the inodes."],
    "code": TRY4,
    "expect": "Before the repair, then the preview (trimmed), then after:\n\n```text\n(0 rows)\n\nTotal estimated streaming: 3 ranges, 22 sstables, 71.923KiB bytes\n    /172.23.0.2:7000 -> /172.23.0.4:7000: 2 ranges, 8 sstables, 15.254KiB bytes\n    /172.23.0.3:7000 -> /172.23.0.4:7000: 2 ranges, 8 sstables, 15.407KiB bytes\n[2026-12-20 15:06:27,283] Repair completed successfully\n\n account_id | entry_id | amount_minor | memo\n------------+----------+--------------+------------------\n    A-01001 |   900004 |          700 | refund pay-81726\n```\n\nThe drain and the restart:\n\n```text\nAnnouncing shutdown\nDRAINED\nLog replay complete, 0 replayed mutations in 19 ms\n```\n\nThe snapshot: `1969037 nb-13-big-Data.db` and `1969037 snapshots/before-upgrade/nb-13-big-Data.db`, one inode for two names."}},
  {"h": "A second datacenter", "body": S5, "figure": FIG5,
   "refs": [{"title": "Cassandra 5.0: Adding, replacing, moving and removing nodes", "url": CDOC + "managing/operating/topo_changes.html", "kind": "docs"}],
   "try": {"title": "Add dc2, then rebuild it", "minutes": 4,
    "steps": ["Start `cass5` in dc2 behind the profile `dc2` (about 40 seconds), and print `nodetool status`.",
              "Add dc2 to the keyspace, and read one row on `cass5` at `LOCAL_ONE`. Guess first.",
              "Rebuild `cass5` from dc1, and read the row again.",
              "Stop each container, also the ones behind a profile, and delete the data."],
    "code": TRY5,
    "expect": "```text\nDatacenter: dc2\n===============\nUN  172.23.0.5  25.93 KiB  16      0.0%              9b3e141a-d763-48a6-aaf2-1cb8e41a10cb  rack1\n\nWarnings :\nWhen increasing replication factor you need to run a full (-full) repair to distribute the data.\n\n(0 rows)\n\n account_id | entry_id | amount_minor | memo\n------------+----------+--------------+------------------\n    A-01001 |   900001 |         4200 | refund pay-81723\n```\n\nThe rebuild log of `cass5` has three lines `Receiving ... files`: 396.397, 446.623 and 401.513 KiB. A plain `down -v` leaves the containers of a profile running, so the last line names both profiles."}}
 ],
 "analogy": "Picture the office with no manager from the lesson on the Cassandra ring. Three clerks each keep a full copy of the account files. A fourth clerk is hired, takes over a share of the alphabet, and copies those files from the colleagues that hand them over. The old clerks keep their copies until somebody tells them to shred: that is cleanup. The picture breaks here: a clerk notices a full cabinet, and a node never does.",
 "in_your_world": "You meet these jobs when your team runs Cassandra itself, not a managed service. Put repair on a schedule shorter than `gc_grace_seconds`, and alert when it fails. In a deploy script, drain each node and wait for `UN` before the next one. After a growth step, run cleanup node by node, and watch the disk during it. Check `system_auth` before you switch on logins.",
 "mistake": "The usual mistake is to add nodes for disk space and skip cleanup. The new nodes fill up, and the old ones keep each row that they gave away. So the disks of the cluster grow with each step. Cassandra does not warn. After the last node of a growth step shows `UN`, run `nodetool cleanup` on each old node, one at a time.",
 "compare": {
  "title": "A checklist for a real cluster",
  "head": ["Area", "Do this", "Because"],
  "rows": [["Racks", "3 per datacenter, the same size", "one copy per rack; a small rack carries more"],
           ["First start", "cluster name, snitch, dc, rack, num_tokens", "a change of racks later is not supported"],
           ["Seeds", "2 or 3 per datacenter, never a new node", "a seed does not bootstrap"],
           ["Keyspaces", "NetworkTopologyStrategy, 3 copies, system keyspaces too", "system_auth starts with one copy"],
           ["Memory", "MAX_HEAP_SIZE by hand", "the default reads the memory of the host"],
           ["Changes", "one node at a time; cleanup after growth; drain before restart", "ranges move against a ring that holds still"],
           ["Repair", "each node within gc_grace_seconds", "deleted rows come back after 10 days"],
           ["Backups", "snapshots copied off the node, then cleared", "a hard link dies with its disk"]],
  "note": "Each row comes from a run of this lesson or from the Cassandra 5.0 docs in the parts above."
 },
 "worked": {
  "title": "Plan the growth from three nodes to four",
  "steps": [
   {"say": "Before the join, check the free disk on each old node. Cleanup writes new SSTables before it deletes the old ones, so it needs room.", "lang": "text",
    "code": "load before the join   1.18 MiB on each old node\nafter the join        1.18 MiB (no change)\nafter cleanup         930 to 972 KiB"},
   {"say": "Start the new node, and wait for `UN`. Do not start a second join meanwhile.", "lang": "text",
    "code": "15:01:10  up -d cass4\n15:01:49  tokens selected, sleep 30 s\n15:02:19  stream 266 + 292 + 297 KiB\n15:02:19  NORMAL"},
   {"say": "Then run cleanup on each old node, one at a time, and check the partitions.", "lang": "text",
    "code": "cass1  5,000 -> 3,700\ncass2  5,000 -> 3,725\ncass3  5,000 -> 3,886"}
  ]
 },
 "lab": {
  "title": "Model range movement, check it on real logs",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/shard/l06/RangeMovement.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.shard.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. They read `nodetool` output captured from a lab cluster, so they need no Docker. On the test Mac, 5 of 8 failed.",
   "Write `bootstrapSources`: for each range of the new node, the one old replica that is not a new replica.",
   "Write `cleanup`: for each range of the new ring, the old replicas that are not replicas any more.",
   "Write `decommissionTargets`: for each range of the leaving node, the replica that appears when it is gone. All 8 tests pass.",
   "Stream each range from the first old replica in place of the replaced one, and run the tests. The test against the real log fails. Put it back."
  ],
  "hints": [
   "Each range of the new ring sits inside one range of the old ring, so `before.replicasOf(range.end)` gives its old replicas.",
   "`old - new.toSet()` keeps the order of `old`; `.singleOrNull() ?: old.first()` covers a small cluster.",
   "For decommission, compare `ring.replicas(range)` with `ring.withoutNode(leaving).replicasOf(range.end)`."
  ],
  "done_when": "All 8 tests in `RangeMovementTest` pass."
 },
 "drill": {
  "title": "Write the bootstrap plan from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `bootstrapSources`: for each range that the joining node holds after the join, find the old replica that it replaces. Then compare with the answer.",
  "answer": kt(SOLUTION)
 },
 "recap": [
  "A node is one JVM with four data folders, and its heap must be set by hand in a container.",
  "Six settings, such as the cluster name, the seeds, the snitch and the tokens, are chosen before the first start.",
  "A new node waits 30 seconds after it announces its tokens, then streams each range from the replica that it replaces.",
  "The old nodes keep the rows that they gave away until `nodetool cleanup`, and decommission is a join in reverse.",
  "Repair within `gc_grace_seconds`, drain before a restart, and copy snapshots off the node.",
  "A second datacenter reads no rows until `nodetool rebuild` streams its share from the first one."
 ],
 "quiz": [
  {"q": "A new node lists only itself in its seed list, and starts. What is the result?",
   "options": ["It refuses to start", "It joins and streams its share as usual",
               "It joins without its share of the data", "It becomes the leader of the ring"],
   "answer": 2,
   "why": "A seed does not bootstrap: `shouldBootstrap` in the Cassandra source returns false for a seed. So the node takes tokens, but it streams nothing for its ranges."},
  {"q": "You add two nodes to a cluster in one growth step. When do you run `nodetool cleanup`?",
   "options": ["After each join, on the new node", "After the last join, on each old node, one at a time",
               "Before the joins, on each node at once", "Never: compaction does it"],
   "answer": 1,
   "why": "Cleanup deletes the ranges that a node no longer owns. A second join moves ranges again, so a cleanup in between does work twice. It is a compaction, so one node at a time keeps the disk load low."},
  {"q": "A replica was down for 5 hours. Hints cover 3 hours. Which job brings it fully up to date?",
   "options": ["`nodetool drain`", "`nodetool cleanup`", "`nodetool repair`", "`nodetool rebuild`"],
   "answer": 2,
   "why": "Repair compares the copies with Merkle trees and streams the ranges that differ. Read repair fixes only the keys that clients read. In the box, a full repair gave `cass3` a row that it missed.",
   "from": "repl-07"},
  {"q": "Before a restart, you run `nodetool drain`. What does the restart gain?",
   "options": ["It skips the bootstrap", "It replays no commit log, and the peers mark the node down at once",
               "It keeps the client connections open", "It repairs the node"],
   "answer": 1,
   "why": "Drain announces the shutdown in gossip and flushes each memtable. On the test Mac, the restart logged `0 replayed mutations in 19 ms`."},
  {"q": "You add dc2 to a keyspace, and a client in dc2 reads at `LOCAL_ONE` before any rebuild. What does it get?",
   "options": ["An error: no replica", "The row, from dc1", "No rows, and no error", "A timeout"],
   "answer": 2,
   "why": "`LOCAL_ONE` asks one replica in dc2, and that replica holds nothing yet. On the test Mac, the read printed `(0 rows)`. Send clients to dc2 only after `nodetool rebuild -- dc1`."}
 ],
 "terms": [
  {"term": "Bootstrap", "plain": "The first start of a new node: it takes tokens and streams the data of its ranges from the old replicas."},
  {"term": "Streaming", "plain": "The copy of SSTable data for a range from one node to another."},
  {"term": "Cleanup", "plain": "A compaction that deletes the ranges that a node no longer owns."},
  {"term": "Decommission", "plain": "The planned removal of a node: it streams its ranges to the new owners, then leaves."},
  {"term": "Repair", "plain": "A comparison of the copies with Merkle trees that streams the ranges that differ."},
  {"term": "Drain", "plain": "Stops client traffic, announces the shutdown and flushes each memtable before a stop."},
  {"term": "Snapshot", "plain": "Hard links to each SSTable of a keyspace, with the schema, in a folder of the node."},
  {"term": "Rebuild", "plain": "Streams the data of a node from another datacenter, after the keyspace adds its datacenter."}
 ],
 "explain_back": {
  "prompt": "Your team grows a Cassandra cluster from 6 to 9 nodes for disk space. A week later, the old nodes are as full as before. Explain what happened and the fix.",
  "answer": "Each new node streamed its share from the replicas that it replaced, but Cassandra does not delete the rows of a range that a node no longer owns. So the old nodes still hold each row that they gave away. The fix is `nodetool cleanup` on each of the 6 old nodes, one at a time, after the last new node shows UN. Cleanup is a compaction, so it needs some free disk and takes time on a big node. In the lab, cleanup cut each old node from 5,000 partitions to near its share."
 },
 "deeper": {
  "minutes": 10,
  "body": "The file `labs/env/cassandra6.yml` starts Cassandra 6. Its Transactional Cluster Metadata puts each join, token change and schema change in one ordered log. A join waits for the other nodes to confirm each step, in place of the sleep of 30 seconds. This lesson did not run it. Start it, and compare its join log with the log of `cass4`.\n\nRead the repair page of the Cassandra 5.0 docs on incremental repair and on `-pr`. That option repairs only the primary ranges of a node. Then plan a repair schedule for six nodes that keeps each node within 7 days."
 },
 "sources": [
  {"title": "Cassandra 5.0: Production recommendations", "url": CDOC + "getting-started/production.html"},
  {"title": "Cassandra 5.0: Adding, replacing, moving and removing nodes", "url": CDOC + "managing/operating/topo_changes.html"},
  {"title": "Cassandra 5.0: Repair", "url": CDOC + "managing/operating/repair.html"},
  {"title": "Cassandra 5.0: Backups", "url": CDOC + "managing/operating/backups.html"},
  {"title": "Cassandra 5.0 source: StorageService.java", "url": "https://github.com/apache/cassandra/blob/cassandra-5.0/src/java/org/apache/cassandra/service/StorageService.java"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/shard06_stage.py)
from shard06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
