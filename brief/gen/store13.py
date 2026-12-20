"""Lesson store-13, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store13.py

The running example: the fraud graph of labs/env/neo4j/nosql-11-fraud.cypher (13 accounts, 9 devices, 6 phones, 37
relationships), and account A-3101, node 2 of the store. Each number and each output comes from a run on the test Mac
(Apple M2 Max; Neo4j 2026.10.1 Community from env/neo4j.yml, Java 25.0.5 in its image) or from a source that the text
names. The runs are listed in brief/retrofit/store-13.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/nosql/src"
OPS = "https://neo4j.com/docs/operations-manual/current/"
DC = "docker compose -f env/neo4j.yml"


def sh(src):
    """The shell commands of a try box: the learner types them from the labs folder."""
    return {"lang": "bash", "title": "from the labs folder", "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1 (the video "graph-records" sits here)
S0 = """Neo4j finds record N of a file at byte N times the record size, so a hop costs one multiplication and one read. No index search sits between two neighbours.

The example is the fraud graph of the lesson "Graph databases with Neo4j and Cypher". It has 13 accounts, 9 devices, 6 phones and 37 relationships. Account A-3101 is node 2 of the store.

Store a graph in tables first. A link table has one row for each relationship, with the ids of its two ends. To find the links of A-3101, the database searches the link table through a B+tree index, one page for each level. The tree gets a level as the table grows. So in a table, a hop costs a search, and the search grows slowly with the whole graph.

Neo4j does not search. In the format of the lab, `aligned`, each record of one file has the same size:

- A node record has 15 bytes in `neostore.nodestore.db`. Node 2 starts at byte 30.
- A relationship record has 34 bytes in `neostore.relationshipstore.db`. Relationship 28 starts at byte 952.

The file moves in pages of 8,192 bytes. A record never crosses a page, so a page holds 546 node records or 240 relationship records.

A pointer in a record is the id of another record. Node 2 holds the id of its newest relationship, 28. Each relationship holds two pairs of pointers, one pair for each end node: the previous and the next relationship of that node. So the relationships of one node form a chain, newest first, and each relationship is in two chains. The head of a chain has no previous relationship. Neo4j keeps the degree of the node in that field, so a count needs two reads.

The box reads the real bytes. On the test Mac, the walk of A-3101 read node 2, then relationships 28, 26, 5 and 4: five reads for four relationships. The lab test adds 100,000 transfers to other accounts. The walk then reads the same records, and the B+tree model searches three levels in place of one. Neo4j still uses an index one time: to find node 2 from the text `A-3101`.

Next action: run the box, and predict the byte positions of relationships 28 and 26 before `od` prints them."""


def rel28(wide):
    cells = [("bytes 0 to 12", "node 5 → node 2", "type 1, in use", "stone"),
             ("bytes 13 to 20", "prev 4, next 27", "chain of A-3104", "lilac"),
             ("bytes 21 to 28", "prev 4, next 26", "chain of A-3101", "acc"),
             ("bytes 29 to 33", "prop 38, flag 3", "head of both", "stone")]
    label = ("The 34 bytes of relationship 28 in four groups: bytes 0 to 12 say in use, from node 5 to node 2, type 1. "
             "Bytes 13 to 20 are the chain of A-3104: previous 4, which is its degree, and next 27. Bytes 21 to 28 are the "
             "chain of A-3101: previous 4, its degree, and next 26. Bytes 29 to 33 are property record 38 and the flag 3: "
             "the head of both chains.")
    if wide:
        s = Svg(700, 104, label)
        s.text(350, 18, "relationship 28 at byte 952 of neostore.relationshipstore.db", "cap mute")
        for i, (b, t, sub, hue) in enumerate(cells):
            x = 11 + i * 172
            s.card(x, 30, 162, 50, t, hue, sub=sub)
            s.text(x + 81, 98, b, "cap sm mute")
        return s.svg()
    s = Svg(340, 4 * 70 + 30, label)
    s.text(170, 16, "relationship 28, byte 952", "cap mute")
    for i, (b, t, sub, hue) in enumerate(cells):
        y = 28 + i * 70
        s.text(18, y + 10, b, "cap sm mute", "start")
        s.card(10, y + 16, 320, 48, t, hue, sub=sub)
    return s.svg()


FIG0 = figure(
    "Relationship 28 holds a link into two chains",
    "The 34 bytes of relationship 28, as `od` printed them, in four groups. A pointer is the id of another relationship.",
    rel28(True), rel28(False),
    "Read with `od` from the store file of Neo4j 2026.10.1 on the test Mac. The two 4s are degrees: A-3104 and A-3101 each have 4 relationships.")

TRY0 = sh(f"""
{DC} exec neo4j cypher-shell --format verbose \\
  "MATCH (a:Account {{id: 'A-3101'}})-[r]-(x) RETURN id(a) AS node, id(r) AS rel, type(r) AS type, x.id AS other;"

{DC} stop neo4j
{DC} run --rm neo4j bash -c 'cd /data/databases/neo4j
wc -c neostore.nodestore.db neostore.relationshipstore.db
od -A d -t x1 -j 30 -N 15 neostore.nodestore.db
od -A d -t x1 -j 952 -N 34 neostore.relationshipstore.db
od -A d -t x1 -j 884 -N 34 neostore.relationshipstore.db'
{DC} up -d --wait
""")

EXPECT0 = """```text
+------------------------------------------+
| node | rel | type             | other    |
+------------------------------------------+
| 2    | 28  | "TRANSFERRED_TO" | "A-3104" |
| 2    | 26  | "TRANSFERRED_TO" | "A-3103" |
| 2    | 5   | "USES"           | "P-0177" |
| 2    | 4   | "USES"           | "D-77"   |
+------------------------------------------+

 8192 neostore.nodestore.db
 8192 neostore.relationshipstore.db
16384 total
0000030 01 00 00 00 1c 00 00 00 0a 00 00 00 00 10 00
0000045
0000952 01 00 00 00 05 00 00 00 02 00 00 00 01 00 00 00
0000968 04 00 00 00 1b 00 00 00 04 00 00 00 1a 00 00 00
0000984 26 03
0000986
0000884 01 00 00 00 02 00 00 00 04 00 00 00 01 00 00 00
0000900 1c 00 00 00 05 00 00 00 1b 00 00 00 19 00 00 00
0000916 24 00
0000918
```

The relationships come in chain order, newest first. Each number is 4 bytes, the biggest byte first, so `00 00 00 1c` is 28. Node 2 says: in use, first relationship 28, first property record 10. Relationship 26 belongs to A-3101 through its first pair: previous 28, next 5. The Compose lines and the timing line are not shown."""

# ------------------------------------------------------------------ part 2
S1 = """Give the page cache enough memory for all store files and indexes, plus room to grow. Give the Java heap enough for the queries that run at the same time.

A hop is one multiplication and one read, and the read sets the speed. On the test Mac, a copy of one 8 KB page from memory took about 0.56 microseconds. A read of one 8 KB page from the SSD, with the operating system cache off, took about 91 microseconds. So a walk that misses memory is more than 100 times slower.

The page cache is the buffer pool of Neo4j, the idea of the lesson "The buffer pool". It is a fixed area of memory in slots of 8 KB, and `server.memory.pagecache.size` sets its size. A read of a page in the cache is a hit. A miss reads the page from its file, and it can push out a page that nobody used recently. A changed page is dirty, and it stays in the cache until a checkpoint writes it.

The heap is the memory of the Java objects: query plans, the rows of a running query, and the changes of each open transaction. A `CREATE` of 2,000 relationships keeps all 2,000 in the heap until the commit.

Three rules come from the manual and from `neo4j-admin`:

1. Page cache: the size of the data and indexes, times 1.2. The memory page of the manual gives 35 GB of data and a page cache of 42 GB.
2. Heap: the same value for the initial and the maximum size, so that Java never resizes it. Stay at 31 GB or less: on the test Mac, Java turned off compressed pointers at 32 GB.
3. Operating system: the manual gives 1 GB as a start for a server that runs only Neo4j.

`neo4j-admin server memory-recommendation` suggests a split. For 64 GB, it gave a 24 GB heap and a 28 GB page cache. It also measured the files of the lab: 2 MB. So the tool does not know how big your graph will grow, and a small test graph fits any cache. Size the page cache from the files.

Next action: run the box, and predict which part of 64 GB gets more: the heap or the page cache."""

FIG1 = figure(
    "neo4j-admin splits 64 GB almost evenly",
    "The memory split that `neo4j-admin` gave for a server with 64 GB, in GB.",
    bars([("Page cache", 28, "28 GB", "butter"), ("Heap", 24, "24 GB", "sky"), ("OS and native", 12, "12 GB", "stone")],
         32, "Bars: neo4j-admin gives the page cache 28 GB, the heap 24 GB and the operating system 12 GB of 64 GB.", 0),
    bars([("Page cache", 28, "28 GB", "butter"), ("Heap", 24, "24 GB", "sky"), ("OS and native", 12, "12 GB", "stone")],
         32, "Bars: page cache 28 GB, heap 24 GB, operating system 12 GB.", 0, wide=False),
    "From `neo4j-admin server memory-recommendation --memory=64g` in Neo4j 2026.10.1 on the test Mac. The tool saw 2 MB of files, so 28 GB is a guess, not a fit.")

TRY1 = sh(f"""
{DC} exec neo4j cypher-shell --format plain \\
  "SHOW SETTINGS YIELD name, value WHERE name STARTS WITH 'server.memory.heap' OR name = 'server.memory.pagecache.size' RETURN name, value;"

{DC} exec neo4j neo4j-admin server memory-recommendation | grep -E '^server|^# Total'
{DC} exec neo4j neo4j-admin server memory-recommendation --memory=64g | grep -E '^server'
""")

EXPECT1 = """```text
name, value
"server.memory.heap.initial_size", "384.00MiB"
"server.memory.heap.max_size", "384.00MiB"
"server.memory.pagecache.size", "128.00MiB"

server.memory.heap.initial_size=409m
server.memory.heap.max_size=409m
server.memory.pagecache.size=283m
server.jvm.additional=-XX:+ExitOnOutOfMemoryError
# Total size of lucene indexes in all databases: 0k
# Total size of data and native indexes in all databases: 2m

server.memory.heap.initial_size=24g
server.memory.heap.max_size=24g
server.memory.pagecache.size=28g
server.jvm.additional=-XX:+ExitOnOutOfMemoryError
```

The lab runs a 384 MB heap and a 128 MB page cache, because `cypher-shell` starts a second Java program in the same container. The first recommendation sees the 1.5 GB limit of the container, not the memory of your computer. The 64 GB split gives the page cache only 4 GB more than the heap."""

# ------------------------------------------------------------------ part 3
S2 = """A commit waits only for the transaction log on disk. The store files get the change later, at a checkpoint, and recovery replays the log after a crash.

Right after the fraud graph loads, the relationship file is 0 bytes long. That is the answer of the guess. On the test Mac, all 37 relationships were in the page cache and in a log file of 15,715 bytes, `neostore.transaction.db.0`.

Why? One commit can change pages in four or five files: nodes, relationships, properties, an index. A write to each file at each commit scatters writes over the disk. A crash in the middle can also leave a relationship in the chain of one node and not of the other.

So Neo4j does what the lesson "Write-ahead logging and crash recovery" describes. The log is the notebook of the database: it only grows at the end. At commit, Neo4j appends the changes to the log and forces them to disk with fsync. Then it applies them to the pages in the page cache. The commit is durable when the log is on disk.

A checkpoint writes each dirty page to its file, and `checkpoint.0` records how far the files are complete. `SHOW SETTINGS` on the test Mac gave the defaults: a checkpoint each 15 minutes or each 100,000 transactions. A clean stop also writes one.

The box adds 2,000 transfers in one transaction and then kills the server. On the test Mac:

1. The log grew from 15,715 to 270,910 bytes. The relationship file stayed at 8,192.
2. After the kill, `neo4j-admin database info` said `Store needs recovery: true`, with the last transaction 18 in the files.
3. At start, recovery applied 1 transaction in 130 to 161 ms (three runs), and the count of transfers was 2,001.

After the next clean stop, the relationship file was 73,728 bytes: 2,037 relationships at 240 for each page is 9 pages.

Indexes answer one question: where does the walk start? Each database starts with two lookup indexes, one for labels and one for relationship types. A uniqueness constraint on `Account.id` adds a range index. In the plan, the start is `NodeUniqueIndexSeek`, and the hops are `Expand(All)`.

Next action: run the box, and predict which file grows after the 2,000 transfers."""


def fig2(wide):
    return sequence(
        "Sequence with four parties: the client commits 2,000 relationships. Neo4j appends them to the transaction log and "
        "forces it to disk, then applies them in the page cache and answers committed. The store files stay at 8,192 bytes. "
        "After a kill and a restart, Neo4j replays transaction 19 from the log into the page cache.",
        [("Client", "sky"), (("Transaction log", "Tx log"), "lilac"), (("Page cache", "Cache"), "butter"), (("Store files", "Files"), "lilac")],
        [("call", 0, 1, ("commit 2,000 rels", "commit")), ("note", 1, "append, fsync", "acc", ("270,910 bytes", "270,910 B")),
         ("call", 0, 2, ("apply the changes", "apply")), ("reply", 2, 0, "committed"),
         ("note", 3, ("still 8,192 bytes", "8,192 B"), "stone"), ("note", 0, "kill, start", "stone"),
         ("call", 1, 2, ("replay tx 19", "replay"))], wide=wide)


FIG2 = figure(
    "A commit waits only for the log on disk",
    "The steps of one commit and one crash, from the top to the bottom.",
    fig2(True), fig2(False),
    "The order of the box, run on the test Mac with Neo4j 2026.10.1. A checkpoint writes the dirty pages to the store files later.")

TRY2 = sh(f"""
{DC} exec neo4j bash -c 'cd /data && wc -c databases/neo4j/neostore.relationshipstore.db transactions/neo4j/*'
{DC} exec neo4j cypher-shell --format verbose \\
  "MATCH (a:Account {{id: 'A-4005'}}), (b:Account {{id: 'A-4006'}}) UNWIND range(1, 2000) AS i CREATE (a)-[:TRANSFERRED_TO {{amountMinor: i}}]->(b);"
{DC} exec neo4j bash -c 'cd /data && wc -c databases/neo4j/neostore.relationshipstore.db transactions/neo4j/*'

{DC} kill neo4j
{DC} run --rm neo4j bash -c 'neo4j-admin database info neo4j 2>/dev/null'
{DC} up -d --wait
{DC} exec neo4j cypher-shell --format plain "MATCH (:Account {{id: 'A-4005'}})-[t:TRANSFERRED_TO]->() RETURN count(t) AS transfers;"
{DC} exec neo4j bash -c "grep -o 'Recovery in .full. mode completed[^\\"]*' /logs/debug.log | tail -1"

{DC} exec neo4j cypher-shell --format plain "CREATE CONSTRAINT account_id IF NOT EXISTS FOR (a:Account) REQUIRE a.id IS UNIQUE;"
{DC} exec neo4j cypher-shell --format plain "SHOW INDEXES YIELD name, type, entityType RETURN name, type, entityType;"
""")

EXPECT2 = """```text
 8192 databases/neo4j/neostore.relationshipstore.db
 1100 transactions/neo4j/checkpoint.0
15715 transactions/neo4j/neostore.transaction.db.0
25007 total
0 rows
Created 2000 relationships, set 2000 properties
  8192 databases/neo4j/neostore.relationshipstore.db
  1100 transactions/neo4j/checkpoint.0
270910 transactions/neo4j/neostore.transaction.db.0
280202 total

Database name:                neo4j
Database in use:              false
Store format version:         record-aligned-1.1
Store format introduced in:   5.0.0
Last committed transaction id:18
Store needs recovery:         true

transfers
2001
Recovery in 'full' mode completed. Observed transactions range [first:19, last:19]: 1 transactions applied, 0 not completed transactions rolled back, skipped applying 0 previously rolled back transactions. Time spent: 130ms.

name, type, entityType
"account_id", "RANGE", "NODE"
"index_1b9dcc97", "LOOKUP", "RELATIONSHIP"
"index_460996c0", "LOOKUP", "NODE"
```

The 2,001 transfers are the 2,000 new ones and the one of the graph. Your recovery time and the names of the lookup indexes can be different. The Compose lines and the timing lines are not shown."""

# ------------------------------------------------------------------ part 4
S3 = """Run one server with one settings file, one data folder and the tool `neo4j-admin`. Community Edition backs up only when the server is stopped.

The settings file is `conf/neo4j.conf`, with one `key=value` line for each setting. In Docker, you set an environment variable in place of a line. Each variable that starts with `NEO4J_` becomes a setting: `_` stands for a dot, and `__` stands for `_`. So `NEO4J_server_memory_pagecache_size` is `server.memory.pagecache.size`. The box shows the lines that the image wrote from the Compose file.

The data folder has three parts:

- `data/databases/neo4j/`: the store files of the database `neo4j`, and its indexes in `schema/index/`.
- `data/transactions/neo4j/`: the transaction log and `checkpoint.0`.
- `data/dumps/`: the backups that `neo4j-admin` writes.

A server also has the database `system`, with the users and the list of databases.

`neo4j-admin` works on the files, and most of its jobs need the database offline:

| Command | What it does |
|---|---|
| `database import full` | builds the store files from CSV files, with no log: the fastest first load |
| `database dump` and `load` | writes one database to one file, and puts it back |
| `database info` | gives the store format and the need for recovery |
| `database check` | checks that the records agree with each other |

The free Community Edition runs one database for your data, so `CREATE DATABASE` fails. It has no online backup and no cluster. On the test Mac, the dump of the fraud graph with its 2,001 transfers was 70,893 to 71,016 bytes in three runs. A delete of the 2,001 transfers, then a `load` of that dump, gave back all 2,001. Each change after the dump is gone too, and the server is down for the dump and the load.

Enterprise Edition adds `neo4j-admin database backup` and `restore` from a running server, full or of the changes only, and the cluster of the next part. The backup page of the Operations Manual gives these commands.

Next action: run the box, and predict the count of transfers after the load."""

TRY3 = sh(f"""
{DC} exec neo4j cypher-shell -d system "CREATE DATABASE fraud2;"
{DC} exec neo4j bash -c "grep -E '^(server\\.(memory|default_listen_address)|dbms\\.security)' conf/neo4j.conf"

{DC} stop neo4j
{DC} run --rm neo4j neo4j-admin database dump neo4j > /dev/null 2>&1
{DC} run --rm neo4j wc -c /data/dumps/neo4j.dump
{DC} up -d --wait
{DC} exec neo4j cypher-shell --format verbose "MATCH (:Account {{id: 'A-4005'}})-[t:TRANSFERRED_TO]->() DELETE t;"

{DC} stop neo4j
{DC} run --rm neo4j neo4j-admin database load neo4j --from-path=/data/dumps --overwrite-destination=true > /dev/null 2>&1
{DC} up -d --wait
{DC} exec neo4j cypher-shell --format plain "MATCH (:Account {{id: 'A-4005'}})-[t:TRANSFERRED_TO]->() RETURN count(t) AS transfers;"
""")

EXPECT3 = """```text
51N27: system configuration or operation exception - not supported in this edition. 'CREATE DATABASE' is not supported in community edition.
server.default_listen_address=0.0.0.0
server.memory.pagecache.size=128m
server.memory.heap.max_size=384m
server.memory.heap.initial_size=384m
dbms.security.auth_enabled=false

70948 /data/dumps/neo4j.dump
0 rows
Deleted 2001 relationships
transfers
2001
```

The five settings are the environment variables of `env/neo4j.yml`. The dump of the database was about 71 KB. The delete committed, and the load replaced the full database with the dump. Your times and the size of the dump can be a little different. The Compose lines are not shown."""

# ------------------------------------------------------------------ part 5
S4 = """In a cluster, a write commits when a majority of the primaries have it. Secondaries copy the log later and answer reads. A cluster is in Enterprise Edition only.

One server is one thing that can fail. If it crashes, the graph is down until the log replay ends. If its disk dies, you have the last dump. A cluster keeps copies of one database on several servers. The clustering page of the Operations Manual gives these rules:

- Each copy is a primary or a secondary. The primaries replicate the log with Raft, the protocol of the track "Consistency and consensus".
- One primary is the writer. It sends each write to the other primaries, and it completes the commit only when enough of them confirm it. With 3 primaries, that is 2 of 3.
- To survive F failed primaries, a database needs 2F + 1 of them: 3 survive one failure, 5 survive two. The maximum is 11.
- If too many primaries fail, the database becomes read-only.
- A secondary never votes. It pulls the log from a primary at its own pace, so it can be a little behind. A database can have 20 secondaries.

Your program does not know which server is the writer. The driver finds out. With a `neo4j://` address, the driver gets a routing table from the server: the servers that can write, read and route. On the test Mac, the routing table had a time to live of 300 seconds, and one address in all three roles. With a `bolt://` address, the driver uses one machine and does not route. The Java driver manual says so.

A program that writes and then reads at once can land on a secondary that is behind. So the driver keeps a bookmark of its last commit, and the cluster runs the next read only on a server that has that commit. That is read-your-writes, the subject of the lesson "When followers lag: read-your-writes, monotonic reads and consistent prefix".

Choose by the cost of downtime. A copy of the graph that you can rebuild from the payment records can live on one Community server. If card payments wait for risk flags from the graph, run three primaries.

Next action: run the box, and read which roles the routing table gives to the one server of the lab."""


def fig4(wide):
    return sequence(
        "Sequence with four parties: the driver sends a write to the writer. The writer sends it to primary 2, which "
        "confirms. With 2 of 3 primaries, the writer commits and answers the driver with a bookmark. Later the secondary "
        "pulls the new log entries from the writer.",
        [("Driver", "sky"), ("Writer", "mint"), (("Primary 2", "Prim. 2"), "mint"), (("Secondary", "Second."), "lilac")],
        [("call", 0, 1, ("write transaction", "write")), ("call", 1, 2, ("append to log", "append")),
         ("reply", 2, 1, ("have it", "ok")), ("note", 1, ("2 of 3: commit", "2 of 3"), "acc"),
         ("reply", 1, 0, ("committed, bookmark", "bookmark")), ("call", 3, 1, ("pull the log", "pull")),
         ("reply", 1, 3, ("new entries", "entries"))], wide=wide)


FIG4 = figure(
    "A write commits on 2 of 3 primaries",
    "The messages of one write in a cluster of 3 primaries and 1 secondary, from the top to the bottom. Primary 3 gets the same messages as primary 2.",
    fig4(True), fig4(False),
    "From the clustering page of the Neo4j Operations Manual (2026.11). Not measured: the lab runs Community Edition, which has no cluster.")

TRY4 = sh(f"""
{DC} exec neo4j cypher-shell --format plain "CALL dbms.routing.getRoutingTable({{}}, 'neo4j');"
{DC} exec neo4j cypher-shell --format plain "CALL dbms.components() YIELD name, versions, edition;"
{DC} exec neo4j cypher-shell --format plain "SHOW SERVERS;"
{DC} down -v
""")

EXPECT4 = """```text
ttl, servers
300, [{addresses: ["localhost:7687"], role: "WRITE"}, {addresses: ["localhost:7687"], role: "READ"}, {addresses: ["localhost:7687"], role: "ROUTE"}]
name, versions, edition
"Neo4j Kernel", ["2026.10.1"], "community"
"Cypher", ["5", "25"], ""
51N27: system configuration or operation exception - not supported in this edition. 'SHOW SERVERS' is not supported in community edition.
```

On one server, one address has all three roles, so a `neo4j://` driver works here too. In a cluster, WRITE names the writer, and READ lists the other servers. The table says `localhost`, the advertised address of this server. A real server sets `server.default_advertised_address`, so that clients get an address that they can reach."""

# ------------------------------------------------------------------ the record
STORE_FILE = f"{lab}/main/kotlin/sfz/store/l13/RecordStore.kt"
L = {
 "id": "store-13",
 "format": 2,
 "title": "Inside Neo4j: native graph storage, memory and clustering",
 "minutes": 65,
 "goal": "By the end, you can read the records of a Neo4j store by hand and size its memory. You can also say what its log does in a crash, back up Community Edition, and say what a cluster adds.",
 "before": [
  {"id": "model-08", "idea": "A graph store follows the stored links of a node, and an index only finds the node where a walk starts."},
  {"id": "store-03", "idea": "A buffer pool keeps pages of the files in memory, and a miss reads the page from disk."},
  {"id": "store-06", "idea": "A commit is durable when its log record is on disk, and recovery replays the log after a crash."}
 ],
 "warmup": {
  "q": "Neo4j has just loaded the fraud graph: 37 relationships of 34 bytes each, and each commit returned. How big is the relationship file on disk now?",
  "options": ["1,258 bytes: one slot for each relationship",
              "8,192 bytes: one page of the file",
              "0 bytes: nothing is in the file yet",
              "More than 1,258 bytes, with an index for the relationships"],
  "answer": 2,
  "why": "On the test Mac, the file was 0 bytes and the transaction log was 15,715 bytes. A commit is safe when it is in the log on disk. The store files get the change at a checkpoint, and after a clean stop the file was one page, 8,192 bytes."
 },
 "sections": [
  {"h": "Fixed-size records: a hop is arithmetic", "body": S0, "figure": FIG0,
   "refs": [{"title": "Neo4j Operations Manual: store formats", "url": OPS + "database-internals/store-formats/", "kind": "docs"}],
   "try": {"title": "Read the records of A-3101 from disk", "minutes": 6,
    "steps": ["From the `labs` folder, start Neo4j: `docker compose -f env/neo4j.yml up -d --wait`.",
              "Load the graph: `docker compose -f env/neo4j.yml exec neo4j cypher-shell -f /sfz/nosql-11-fraud.cypher`.",
              "Run the query of the box, and write the bytes where relationships 28 and 26 start.",
              "Run the rest of the box. The stop writes the files, and `od` prints their bytes."],
    "code": TRY0, "expect": EXPECT0}},
  {"h": "Page cache for files, heap for queries", "body": S1, "figure": FIG1,
   "refs": [{"title": "Neo4j Operations Manual: memory configuration", "url": OPS + "performance/memory-configuration/", "kind": "docs"}],
   "try": {"title": "Ask neo4j-admin for a memory split", "minutes": 3,
    "steps": ["Keep Neo4j running from the box above.",
              "Run the first command, and read the memory of the lab.",
              "Predict the split for 64 GB. Then run the two `neo4j-admin` commands."],
    "code": TRY1, "expect": EXPECT1}},
  {"h": "Commits go to the log, files catch up", "body": S2, "figure": FIG2,
   "refs": [{"title": "Neo4j Operations Manual: transaction logs", "url": OPS + "database-internals/transaction-logs/", "kind": "docs"},
            {"title": "Neo4j Operations Manual: checkpointing and log pruning", "url": OPS + "database-internals/checkpointing/", "kind": "docs"}],
   "try": {"title": "Crash the server, watch the replay", "minutes": 5,
    "steps": ["Run the first block: the file sizes, the 2,000 transfers, the sizes again.",
              "Run the second block. `kill` stops the server at once, so no checkpoint runs.",
              "Read the recovery line, then create the constraint and list the indexes."],
    "code": TRY2, "expect": EXPECT2}},
  {"h": "One server: a file, a folder, a tool", "body": S3,
   "no_figure": "The file, the folder and the tool are lists and a table, and the commands are code in the box. The part has no relation between things that a drawing shows better.",
   "refs": [{"title": "Neo4j Operations Manual: default file locations", "url": OPS + "configuration/file-locations/", "kind": "docs"},
            {"title": "Neo4j Operations Manual: backup and restore planning", "url": OPS + "backup-restore/planning/", "kind": "docs"}],
   "try": {"title": "Back up Community: dump and load", "minutes": 5,
    "steps": ["Run the first block: the refused database and the settings lines.",
              "Run the second block: stop, dump, start, and a delete by mistake.",
              "Predict the count of transfers. Then run the last block: stop, load, start, count."],
    "code": TRY3, "expect": EXPECT3}},
  {"h": "Primaries vote, secondaries read", "body": S4, "figure": FIG4,
   "refs": [{"title": "Neo4j Operations Manual: clustering introduction", "url": OPS + "clustering/introduction/", "kind": "docs"},
            {"title": "Neo4j Java Driver Manual: advanced connection information", "url": "https://neo4j.com/docs/java-manual/current/connect-advanced/", "kind": "docs"}],
   "try": {"title": "Read the routing table of a driver", "minutes": 3,
    "steps": ["Run the first two commands: the routing table and the edition.",
              "Run `SHOW SERVERS`, and read the error.",
              "Stop Neo4j and delete its data with the last command."],
    "code": TRY4, "expect": EXPECT4}}
 ],
 "analogy": "The pinboard of the lesson on graph databases must go into files. Picture a wall of lockers at a station, each of the same width, with numbers from 0. Locker 2 holds a note: \"open 28\". Locker 28 says \"open 26\". You never need a map, because the number of a locker tells you where it is. A locker is a record, its number is the id, and the note is a pointer.\n\nThe picture breaks in two places. A walk to locker 30,000 takes longer than a walk to locker 3. But 30,000 times 34 is as fast to compute as 3 times 34, and the read is what costs time. And each locker has one size, so a long text does not fit and goes to more lockers.",
 "in_your_world": "You meet these files when you run Neo4j for a fraud check or an access graph. Run `neo4j-admin server memory-recommendation` on the real server, and compare its last line, the size of the data and indexes, with `server.memory.pagecache.size`. Put the transaction log on a fast disk, because each commit waits for it. If payments wait for the graph, you need Enterprise Edition and three primaries.",
 "mistake": "The usual mistake is to keep the default memory settings after a test. The fraud graph of the lab is 2 MB, and it fits any cache, so each walk looks fast. The real graph arrives, the page cache holds a small part of it, and each walk reads the disk. Size the page cache from the size of the data and indexes, times 1.2, before the real data loads.",
 "compare": {
  "title": "neo4j.conf for one server, and for one member of a cluster of three",
  "a": {"label": "Community: one server", "lang": "properties", "title": "graph-1",
        "src": "server.default_listen_address=0.0.0.0\nserver.default_advertised_address=graph-1.internal\nserver.memory.heap.initial_size=31g\nserver.memory.heap.max_size=31g\nserver.memory.pagecache.size=110g\nserver.directories.transaction.logs.root=/nvme1/neo4j-transactions\n# backup: stop the server, neo4j-admin database dump"},
  "b": {"label": "Enterprise: cluster member", "lang": "properties", "title": "graph-1 of graph-1..3",
        "src": "server.default_listen_address=0.0.0.0\nserver.default_advertised_address=graph-1.internal\nserver.memory.heap.initial_size=31g\nserver.memory.heap.max_size=31g\nserver.memory.pagecache.size=110g\nserver.directories.transaction.logs.root=/nvme1/neo4j-transactions\n# the cluster: each server lists each discovery endpoint\ndbms.cluster.endpoints=graph-1.internal:6000,graph-2.internal:6000,graph-3.internal:6000\ninitial.dbms.default_primaries_count=3\n# backup: neo4j-admin database backup, online"},
  "note": "The memory and disk lines are the same, because each primary holds a full copy and any primary can become the writer. The cluster adds the list of discovery addresses and the number of primaries for a new database. The advertised address matters more, because the routing table gives it to drivers. The two cluster settings come from the clustering pages of the Operations Manual; the lab did not run a cluster."
 },
 "worked": {
  "title": "Size the store files of a big fraud graph",
  "steps": [
   {"say": "Start from the counts that the team expects: 120 million nodes and 1 billion relationships. A page holds 546 node records or 240 relationship records.", "lang": "text",
    "code": "nodes           120,000,000   15 bytes each   546 for each 8 KB page\nrelationships 1,000,000,000   34 bytes each   240 for each page"},
   {"say": "Turn the counts into whole pages with `alignedStoreBytes` of the lab: the records divided by the records for each page, rounded up, times 8,192.", "lang": "kotlin",
    "code": "val gib = 1L shl 30\nval nodes = alignedStoreBytes(120_000_000, NODE_RECORD_SIZE)    // 1,800,445,952 bytes: 1.7 GiB\nval rels = alignedStoreBytes(1_000_000_000, REL_RECORD_SIZE)   // 34,133,336,064 bytes: 31.8 GiB"},
   {"say": "Add the files that this lab did not measure: properties, long strings and indexes. Do not guess them: load a sample and read the last line of `neo4j-admin server memory-recommendation`. Then take the total times 1.2 for the page cache.", "lang": "text",
    "code": "nodes + relationships      33.5 GiB\nproperties + indexes       measure on a sample\npage cache                 (all store files and indexes) x 1.2"},
   {"say": "Check the machine with the tool. On the test Mac, 128 GB gave a 31 GB heap and an 81 GB page cache. 192 GB gave 31 GB and 143 GB. Choose the machine whose page cache holds your total.", "lang": "text",
    "code": "--memory=128g  ->  heap 31g, page cache 81g\n--memory=192g  ->  heap 31g, page cache 143g"}
  ]
 },
 "lab": {
  "title": "Build the record store of Neo4j: records, chains and a walk",
  "minutes": 15,
  "needs": [],
  "files": [STORE_FILE],
  "run": "./gradlew :nosql:test --tests 'sfz.store.l13.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is necessary. On the test Mac, 1 of 8 passed: the test of `locate`, which is given.",
   "Write `alignedStoreBytes`: whole pages, one page at least. The test checks 8,192 bytes for 28 nodes and 73,728 for 2,037 relationships.",
   "Write `createRelationship` from its KDoc. A test builds the fraud graph and compares your records with the bytes that `od` printed.",
   "Write `relationshipsOf`, `degree` and `expand`, a walk in breadth-first order.",
   "Run the tests again. All 8 pass. The last test adds 100,000 transfers and checks that the walk reads the same records."
  ],
  "hints": [
   "`alignedStoreBytes`: `val perPage = PAGE_SIZE / recordSize`, then `max(1L, (records + perPage - 1) / perPage) * PAGE_SIZE`.",
   "In `createRelationship`, read the old head again after the work for `from`. If the last relationship joined the same two nodes, the two ends change the same record.",
   "In a chain, the node is `rel.firstNode` or `rel.secondNode`: use `firstNext` or `secondNext` to match it."
  ],
  "done_when": "All 8 tests in `RecordStoreTest` pass."
 },
 "drill": {
  "title": "A relationship record from memory",
  "minutes": 5,
  "prompt": "Close the lesson. (a) List the fields of the 34-byte relationship record. (b) A-3101 (node 2) has relationships 28, 26, 5 and 4, newest first. Write the pointers of relationship 26 for A-3101, and say what the previous field of relationship 28 for A-3101 holds. (c) Say where a commit goes first, and what occurs after a crash.",
  "answer": {"lang": "text", "src": "(a) in-use byte | first node | second node | type |\n    previous and next of the first node | previous and next of the second node |\n    first property record | flags: head of the first chain, head of the second chain\n    (1 + 8 x 4 + 1 = 34 bytes)\n(b) relationship 26 is A-3101 -> A-3103, so A-3101 uses the first pair:\n    previous = 28, next = 5\n    relationship 28 is the head of the chain of A-3101, so its previous field\n    holds the degree of A-3101: 4\n(c) to the transaction log, forced to disk with fsync, then into the page cache.\n    After a crash, recovery replays the log from the last checkpoint.\n"}
 },
 "recap": [
  "Each Neo4j file keeps records of one size, so record N is at byte N times the size, and a hop is one read.",
  "The relationships of a node form a chain, newest first, and the head of the chain keeps the degree.",
  "The page cache holds the store files and indexes at 1.2 times their size, and the heap holds plans and open transactions.",
  "A commit waits for the transaction log on disk, checkpoints write the store files, and recovery replays the log after a crash.",
  "Community Edition runs one database and backs up with a stopped server, and an Enterprise cluster commits each write on a majority of primaries."
 ],
 "quiz": [
  {"q": "The fraud graph grows from 1 million to 1 billion relationships. A query walks the four relationships of A-3101 from its node record. How many record reads does that walk take now?",
   "options": ["About 3 times as many, as in a deeper B+tree", "The same 5: one for the node, one for each relationship",
               "Twice as many, because each relationship is in two chains", "It depends on an index of the relationship type"],
   "answer": 1,
   "why": "Record N is at byte N times 34, so the next relationship of a chain is arithmetic on its id. The chain has as many records as the node has relationships. The last lab test adds 100,000 transfers and gets the same count of reads. The walk follows one pair of pointers, so two chains do not double it."},
  {"q": "The operating system kills Neo4j 10 minutes after its last checkpoint. Thousands of transactions committed in those 10 minutes. What occurs at the next start?",
   "options": ["The transactions are lost, because the files hold only the last checkpoint",
               "Neo4j replays the log from the last checkpoint, and each committed transaction comes back",
               "Neo4j does not start until you run `neo4j-admin database check`",
               "Only the transactions whose pages were in the page cache are lost"],
   "answer": 1,
   "why": "A commit returns after its changes are in the transaction log on disk. Recovery replays the log from the last checkpoint. In the box, it applied the 1 missing transaction, and all 2,001 transfers were there. The page cache is lost in a crash, but no committed change lived only there."},
  {"q": "A server has 64 GB of memory. The store files and indexes of Neo4j take 40 GB, and they grow. Which settings are a good start?",
   "options": ["Heap 48 GB, page cache 8 GB", "Heap 31 GB, page cache 31 GB",
               "Heap 12 GB, page cache 48 GB, the rest for the system", "No settings: the cache of the system holds the files"],
   "answer": 2,
   "why": "The page cache must hold the files and indexes times 1.2, which is 48 GB. If not, walks read the disk. 12 GB of heap is enough for most workloads. A heap of 48 GB also loses compressed pointers, which Java turned off at 32 GB on the test Mac."},
  {"q": "In the lesson on heap files, PostgreSQL finds a row through a slot list at the top of the page. Neo4j finds relationship 28 at byte 28 x 34. What does the slotted page give PostgreSQL?",
   "options": ["Rows of any length that can move inside the page with the same address",
               "Faster lookups, because a slot is faster than a multiplication",
               "Safety in a crash, with no write-ahead log",
               "Nothing, because both layouts keep rows of one size"],
   "answer": 0,
   "why": "Fixed sizes make the address arithmetic, but a long value must go to more records. A slot list adds one step, so rows can have different sizes and move inside the page while their address stays. Both designs still need a log for a crash.",
   "from": "store-02"},
  {"q": "A program connects to a cluster of three primaries with `bolt://graph-2:7687`. What is the risk, and what is the fix?",
   "options": ["No risk: graph-2 sends each write to the writer", "The driver uses only graph-2 and does not route; use a `neo4j://` address",
               "Writes go to graph-2 and copy to the others later", "Writes wait until graph-2 becomes the writer"],
   "answer": 1,
   "why": "`bolt://` targets one machine with no routing. Writes must go to the writer, and graph-2 is the writer only some of the time. With `neo4j://`, the driver gets a routing table and sends each write to the current writer."}
 ],
 "terms": [
  {"term": "Index-free adjacency", "plain": "Finding the neighbours of a node through ids in its records, with no index search."},
  {"term": "Relationship chain", "plain": "The relationships of one node as a doubly linked list through the relationship records, newest first."},
  {"term": "Degree", "plain": "The number of relationships of a node. Neo4j keeps it in the head record of the chain."},
  {"term": "Page cache", "plain": "The buffer pool of Neo4j: memory in 8 KB slots for the pages of its files and indexes."},
  {"term": "Java heap", "plain": "The memory of the Java objects: in Neo4j, plans, query rows and open transactions."},
  {"term": "Checkpoint", "plain": "The write of all dirty pages to the store files. Recovery starts from it."},
  {"term": "Primary and secondary", "plain": "Copies of a database in a cluster. Primaries vote on each write; secondaries pull the log and answer reads."},
  {"term": "Routing table", "plain": "The servers that can write, read and route, which a `neo4j://` driver gets and keeps for its time to live."}
 ],
 "explain_back": {
  "prompt": "A colleague who runs PostgreSQL will run Neo4j for the fraud team. Explain how Neo4j stores the graph, how to size its memory, what occurs in a crash, and what Community Edition gives next to a cluster.",
  "answer": "Neo4j keeps records of one size in each file: 15 bytes for a node and 34 for a relationship. Record N is at byte N times the size, so a hop is arithmetic on an id. The relationships of a node are a chain through the relationship records, and an index only finds the start node. The page cache holds the store files and indexes; size it at 1.2 times their size, because a miss reads the disk. The heap holds plans, rows and open transactions; give it the same initial and maximum size, at 31 GB or less. A commit goes to the transaction log on disk first, checkpoints write the files later, and recovery replays the log after a crash. Community runs one database, and a backup stops the server for `neo4j-admin database dump`. Enterprise adds online backups and clusters: three primaries survive one failure, secondaries answer reads, and `neo4j://` drivers send writes to the writer."
 },
 "deeper": {
  "minutes": 10,
  "body": "The format of the lab is `aligned`, which `SHOW SETTINGS` gave as `db.format` on Neo4j 2026.10.1. The store formats page of the Operations Manual says that new databases use the format `block`. Enterprise Edition does so since version 5.22, and Community Edition since 2026.11. In `block`, a node has a small block of 128 bytes with its labels, small properties and relationships. So one page read often gets the full node. Large nodes go to bigger blocks of up to 8,192 bytes.\n\nThe same page says that the formats `standard` and `high_limit` are deprecated. A node with many relationships, such as a kiosk that thousands of cards use, makes a long chain. `SHOW SETTINGS` gave `db.relationship_grouping_threshold` as 50: past that count, the record format keeps the relationships of a node in groups.\n\nThe cluster has a second job: where each database lives. A server can be a primary for one database and a secondary for another, and each database chooses its own writer. The clustering pages of the manual give the details. The track \"Consistency and consensus\" builds Raft step by step."
 },
 "sources": [
  {"title": "Neo4j Operations Manual: store formats", "url": OPS + "database-internals/store-formats/"},
  {"title": "Neo4j Operations Manual: memory configuration", "url": OPS + "performance/memory-configuration/"},
  {"title": "Neo4j Operations Manual: transaction logs", "url": OPS + "database-internals/transaction-logs/"},
  {"title": "Neo4j Operations Manual: clustering introduction", "url": OPS + "clustering/introduction/"},
  {"title": "Neo4j Java Driver Manual: advanced connection information", "url": "https://neo4j.com/docs/java-manual/current/connect-advanced/"}
 ]
}
out = ROOT / "content/lessons/store-13.json"
# the stage: the lesson in steps, at the top of the page (brief/gen/store13_stage.py)
from store13_stage import STAGE
L["stage"] = STAGE

out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
