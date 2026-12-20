"""Lesson shard-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard09.py

The running example: the merchants index of lesson store-08, now with 3 primaries and 1 replica on the three-node
cluster of labs/env/opensearch-cluster.yml (OpenSearch 3.9.0). Each number and output comes from a run on the test
Mac (Apple M2 Max) or a source that the text names. See brief/retrofit/shard-09.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
DOCS = "https://docs.opensearch.org/latest/"
DC = "docker compose -f env/opensearch-cluster.yml"
J = "-H 'Content-Type: application/json'"


def kt(path):
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


SOLUTION = f"{lab}/solution/kotlin/sfz/shard/l09/SearchCluster.kt"

# ------------------------------------------------------------------ part 1
S0 = """Split an index into a fixed number of primary shards, and copy each shard to another node as a replica. A shard is a complete Lucene index of its own, so three nodes can each hold a part and search in parallel.

The example is the merchants index of the lesson on text, time and vector indexes, now on three nodes with OpenSearch 3.9.0. The script creates it with `number_of_shards: 3` and `number_of_replicas: 1`, then loads twelve shops.

Each document lives in exactly one primary shard. OpenSearch picks it from a hash of the routing value, which is the `_id` unless you give another:

```text
shard = hash(_routing) % number_of_primary_shards
```

That remainder is why the number of primaries is fixed when you create the index. Change 3 to 4, and most remainders change. The lesson on consistent hashing measured the same effect for `hash mod S`. To change the count, you reindex into a new index, or `_split` into a multiple, such as 3 into 6.

The split works because OpenSearch hashes into more slots than shards. On the test Mac, the merchants index had `routing_num_shards: 768`, so each shard owns 256 slots in a row. A split of 3 into 6 cuts each run in two. The lab checks this.

A replica is a full copy of a primary on another node. It serves searches, and it takes over when its node dies. The rule of placement: no node holds two copies of one shard. On the test Mac, the twelve shops split 6, 2 and 4 over the shards, and each node held one primary and one replica.

You can change `number_of_replicas` at any time. An index created with no settings got 1 primary and 1 replica.

Next action: run the box, and guess whether any node holds both copies of a shard."""

PLACE = [("os1", [("shard 0", "replica", "lilac"), ("shard 1", "primary", "lilac")]),
         ("os2", [("shard 1", "replica", "lilac"), ("shard 2", "primary", "acc")]),
         ("os3", [("shard 0", "primary", "lilac"), ("shard 2", "replica", "lilac")])]
def fig0(wide):
    label = ("Three nodes and the six shard copies of the merchants index. os1 holds the replica of shard 0 and the primary "
             "of shard 1. os2 holds the replica of shard 1 and the primary of shard 2, which holds M-0042. os3 holds the "
             "primary of shard 0 and the replica of shard 2. No node holds two copies of one shard.")
    if wide:
        s = Svg(700, 190, label)
        for i, (node, shards) in enumerate(PLACE):
            x = 20 + i * 230
            s.rect(x, 6, 200, 178, "card stone")
            s.text(x + 100, 30, node, "lbl")
            for j, (sh_, role, hue) in enumerate(shards):
                s.card(x + 20, 46 + j * 66, 160, 52, sh_, hue, sub=role)
        return s.svg()
    s = Svg(340, 330, label)
    for i, (node, shards) in enumerate(PLACE):
        y = 6 + i * 108
        s.rect(10, y, 320, 98, "card stone")
        s.text(170, y + 22, node, "lbl")
        for j, (sh_, role, hue) in enumerate(shards):
            s.card(24 + j * 152, y + 34, 140, 52, sh_, hue, sub=role)
    return s.svg()

FIG0 = figure(
    "Six copies, three nodes, no shard twice",
    "Where the cluster put each primary and replica of the merchants index, by node.",
    fig0(True), fig0(False),
    "`_cat/shards` on the test Mac. M-0042 hashes to shard 2. Which node gets which copy can differ on your run.")

TRY0 = sh("from the labs folder", f"""
curl -s 'localhost:9200/_cat/nodes?v&h=name,node.roles,cluster_manager,heap.max&s=name'
curl -s 'localhost:9200/_cat/shards/merchants?v&h=index,shard,prirep,state,docs,node&s=shard,prirep'

# which shard holds each merchant? explain=true adds the shard to every hit
curl -s 'localhost:9200/merchants/_search?explain=true&size=12&filter_path=hits.hits._id,hits.hits._shard' \\
  | python3 -c 'import json,sys; [print(h["_id"], h["_shard"]) for h in sorted(json.load(sys.stdin)["hits"]["hits"], key=lambda h: h["_id"])]'

# the routing slots behind hash % 3
curl -s 'localhost:9200/_cluster/state/metadata/merchants?filter_path=**.routing_num_shards'; echo
""")

# ------------------------------------------------------------------ part 2
S1 = """One elected node, the cluster manager, is the only node that changes the cluster state. The state holds the nodes, the settings and mappings of each index, and the routing table. Each node keeps a copy of that state and routes requests with it.

A node's roles say what it may do, set with `node.roles`:

| Role | What the node does |
|---|---|
| `cluster_manager` | can be elected manager, and votes |
| `data` | holds shards, indexes documents and runs searches |
| `ingest` | runs pipelines that change documents before they are stored |
| coordinating | each node: takes a request, sends it to shards, merges answers |

The three lab nodes are `cluster_manager` and `data`. The install docs advise dedicated cluster manager nodes for production, so that a busy data node cannot delay the state.

The eligible nodes elect the manager by majority. The OpenSearch docs on voting say that a quorum of eligible nodes must agree, which prevents split brain. With three eligible nodes, any two carry on. With two, the loss of one stops each change that needs the manager.

On the test Mac, a `docker compose stop` of the manager gave a new manager within 0.4 seconds in three runs. The term went from 2 to 3. A stopped node closes its connections, so the others notice at once.

A frozen node is slower to detect. With `docker compose pause`, a new manager answered after 63.1 seconds in each of three runs. The defaults explain the wait. Each leader check has a timeout of 10 seconds and 3 retries. The state publication has a timeout of 30 seconds.

`discovery.seed_hosts` lists where a starting node looks for the others. `cluster.initial_cluster_manager_nodes` names the voters of the first election, and only the first start reads it.

Next action: run the box, and guess the new term before you look."""

def fig1(wide):
    return sequence(
        "Sequence with three parties: os2, the manager, is stopped. os1 and os3 lose their connection to it. os1 asks os3 "
        "for its vote in a new term, os3 votes yes, so os1 has 2 of 3 votes and becomes the manager. It publishes a new "
        "version of the cluster state to os3.",
        [(("os2 (manager)", "os2"), "lilac"), ("os1", "lilac"), ("os3", "lilac")],
        [("note", 0, "stopped", "stone"),
         ("note", 1, ("connection lost", "lost"), "stone"),
         ("call", 1, 2, ("term 3: vote for me?", "vote?")),
         ("reply", 2, 1, ("yes: 2 of 3", "yes")),
         ("note", 1, ("manager, term 3", "manager"), "acc"),
         ("call", 1, 2, ("new cluster state", "new state"))], wide=wide)

FIG1 = figure(
    "Two of three votes elect a new manager",
    "The steps after the manager `os2` stops, from the top to the bottom.",
    fig1(True), fig1(False),
    "On the test Mac, both survivors named os1, and the term went from 2 to 3. Your node names and terms can differ.")

TRY1 = sh("from the labs folder", f"""
curl -s 'localhost:9200/_cluster/state?filter_path=cluster_manager_node,version,metadata.cluster_coordination.term&pretty'
M=$(curl -s 'localhost:9200/_cat/cluster_manager?h=node'); echo "the manager is $M"
{DC} stop $M

for p in 9200 9201 9202; do curl -s -m 3 "localhost:$p/_cat/cluster_manager?h=node"; done
for p in 9200 9201 9202; do curl -s -m 3 "localhost:$p/_cluster/state?filter_path=version,metadata.cluster_coordination.term" && echo && break; done

{DC} up -d --wait
curl -s 'localhost:9200/_cluster/health?wait_for_status=green&wait_for_no_relocating_shards=true&timeout=180s&filter_path=status,number_of_nodes'; echo
""")

# ------------------------------------------------------------------ part 3 (the video "query-then-fetch" sits here)
S2 = """A write goes to one shard: its primary, then each replica. A search goes to one copy of each shard, in two rounds: query, then fetch.

Send `PUT merchants/_doc/M-0054` to any node, and that node coordinates. It hashes `M-0054` to shard 2 and forwards the write to the primary of shard 2. The primary writes it to its translog, the log on disk, and sends it to each in-sync replica. The index settings docs say that with `index.translog.durability: request`, the default, each copy fsyncs the translog before the write is acknowledged. On the test Mac, the answer said `"total":2,"successful":2`.

A confirmed write is not yet searchable. Each copy turns its buffer into a new Lucene segment at each refresh, every second by default. With the refresh off, the search on the test Mac found 0 hits, and a `GET` by id found the document at once. After `_refresh`, the search found 1 hit.

A search cannot pick one shard. Each shard indexes only its own documents, like the index at the back of one volume. So the coordinator sends the query to one copy of each shard, and `use_adaptive_replica_selection` was `true` on the test Mac.

1. Query phase: each shard scores its own documents with BM25 and returns the ids and scores of its top `from + size`.
2. The coordinator merges the lists into one ranking.
3. Fetch phase: it asks for the full documents of the page only.

A deep page is expensive. With `from: 9990, size: 10` on 5 shards, each shard returns 10,000 hits, and the coordinator sorts 50,000 to return 10. The paginate docs say that OpenSearch rejects `from + size` above `index.max_result_window`, 10,000 by default. On the test Mac, `from=9995&size=10` failed with `Result window is too large`. Use `search_after` for deep pages.

Each shard also counts how rare a word is from its own documents. With few documents, the ranking can change: the plain search ranked M-0045 first, and `dfs_query_then_fetch` ranked M-0042 first.

Next action: run the box, and guess both answers before the refresh."""

def fig2(wide):
    return sequence(
        "Sequence with four parties: the coordinator and shards 0, 1 and 2. In the query phase, the coordinator sends the "
        "query to each shard, and each returns only the ids and scores of its top from plus size. The coordinator merges "
        "them into one ranking. In the fetch phase, it asks only the shards that hold the page for the full documents.",
        [(("coordinator", "coord"), "sky"), ("shard 0", "lilac"), ("shard 1", "lilac"), ("shard 2", "lilac")],
        [("call", 0, 1, ("query", "query")),
         ("call", 0, 2, ("query", "query")),
         ("call", 0, 3, ("query", "query")),
         ("reply", 3, 0, ("ids, scores: top from + size", "ids, scores")),
         ("note", 0, ("merge into one ranking", "merge"), "acc"),
         ("call", 0, 1, ("fetch the page docs", "fetch")),
         ("call", 0, 3, ("fetch the page docs", "fetch")),
         ("reply", 3, 0, ("full documents", "docs"))], wide=wide)

FIG2 = figure(
    "A search asks each shard, then fetches one page",
    "One search through the coordinator, from the top to the bottom. Only one reply of the query phase is drawn.",
    fig2(True), fig2(False),
    "Each shard sends a reply in the query phase. The fetch goes only to the shards that hold a hit of the page; here shards 0 and 2 are an example.")

TRY2 = sh("from the labs folder", f"""
curl -s -X PUT 'localhost:9200/merchants/_settings' {J} -d '{{ "index": {{ "refresh_interval": "-1" }} }}'; echo
curl -s -X PUT 'localhost:9200/merchants/_doc/M-0054' {J} -d '{{ "name": "Northwind Scooters", "city": "Leeds" }}'; echo
curl -s 'localhost:9200/merchants/_search?filter_path=hits.total.value' {J} -d '{{ "query": {{ "match": {{ "name": "scooters" }} }} }}'; echo
curl -s 'localhost:9200/merchants/_doc/M-0054?filter_path=found,_source'; echo

curl -s -X POST 'localhost:9200/merchants/_refresh'; echo
curl -s 'localhost:9200/merchants/_search?filter_path=hits.total.value' {J} -d '{{ "query": {{ "match": {{ "name": "scooters" }} }} }}'; echo
curl -s -X PUT 'localhost:9200/merchants/_settings' {J} -d '{{ "index": {{ "refresh_interval": null }} }}'; echo
curl -s 'localhost:9200/_cat/segments/merchants?v&h=shard,prirep,segment,docs.count,committed,searchable&s=shard,prirep'

curl -s 'localhost:9200/merchants/_search?filter_path=_shards.total,hits.hits._id,hits.hits._score' {J} \\
  -d '{{ "query": {{ "match": {{ "name": "northwind bikes" }} }} }}'; echo
curl -s 'localhost:9200/merchants/_search?search_type=dfs_query_then_fetch&filter_path=_shards.total,hits.hits._id,hits.hits._score' {J} \\
  -d '{{ "query": {{ "match": {{ "name": "northwind bikes" }} }} }}'; echo
""")

# ------------------------------------------------------------------ part 4
S3 = """When a node leaves, the manager promotes a replica for each lost primary at once. It waits one minute, then copies new replicas to the remaining nodes. Health goes from green to yellow and back to green.

Health sums up the routing table in one colour:

1. Green: each primary and each replica has a node.
2. Yellow: each primary has a node, and at least one replica does not. All data is searchable.
3. Red: at least one primary has no node, so some documents are gone from searches.

On the test Mac, stopping `os3` left `os1` and `os2`. The health was yellow at once, with 2 unassigned replicas, both `NODE_LEFT` and both delayed. The replica of shard 2 on `os2` became its primary at once. The count stayed at 13 documents.

The manager then waits for `index.unassigned.node_left.delayed_timeout`, 1 minute by default on the test Mac. A node that only restarts comes back with its copies, and no copy is wasted.

After the minute, the manager gives each missing replica a node that holds no copy of that shard. The new copy pulls the segments from the primary: a peer recovery. The default limit, `indices.recovery.max_bytes_per_sec`, was 41943040 bytes, 40 MB a second. At that rate, a 30 GB shard takes about 13 minutes. In three runs on the test Mac, the cluster was green on two nodes 60.3 to 61.2 seconds after the stop. When the node came back, the balancer moved copies onto it.

Red needs each copy of a shard gone at once. With one replica, that is two nodes lost before a new copy is built. An empty new node cannot fix it. Only the old disk or a snapshot brings the shard back. Two replicas make it a three-node failure, at the price of a third copy.

Next action: run the box, and guess which copies become unassigned."""

FLOW_STEPS = [("node left", None, "stone"), ("promote", "a replica", "lilac"), ("yellow", "wait 1 min", "acc"),
              ("recovery", "new copy", "lilac"), ("green", None, "mint")]
def fig3(wide):
    return flow("Flow of five stages: a node leaves; the manager promotes a replica for each lost primary; health is yellow "
                "for one minute while the lost replicas wait; a peer recovery copies new replicas; health is green again.",
                FLOW_STEPS, wide=wide)

FIG3 = figure(
    "Yellow for a minute, then copies, then green",
    "What the cluster manager does after a node leaves, in order.",
    fig3(True), fig3(False),
    "On the test Mac, green on two nodes came 60.3 to 61.2 seconds after a node stopped, in three runs. The minute is `delayed_timeout`.")

TRY3 = sh("from the labs folder", f"""
curl -s 'localhost:9200/_cat/shards/merchants?v&h=shard,prirep,state,docs,node&s=shard,prirep'
V=$(curl -s 'localhost:9200/_cat/shards/merchants?h=prirep,node' | awk '$1=="p" && $2!="os1" {{print $2; exit}}')
echo "stopping $V"; {DC} stop $V

curl -s 'localhost:9200/_cluster/health?filter_path=status,number_of_nodes,unassigned_shards,delayed_unassigned_shards'; echo
curl -s 'localhost:9200/_cat/shards/merchants?v&h=shard,prirep,state,docs,node,unassigned.reason&s=shard,prirep'
curl -s 'localhost:9200/merchants/_count?filter_path=count'; echo

curl -s 'localhost:9200/_cluster/health?wait_for_status=green&timeout=180s&filter_path=status,number_of_nodes,unassigned_shards'; echo
curl -s 'localhost:9200/_cat/shards/merchants?v&h=shard,prirep,state,docs,node&s=shard,prirep'
curl -s 'localhost:9200/_cat/recovery/merchants?v&h=shard,type,stage,source_node,target_node&s=shard'

{DC} up -d --wait
sleep 60
curl -s 'localhost:9200/_cluster/health?wait_for_no_relocating_shards=true&timeout=180s&filter_path=status,number_of_nodes'; echo
curl -s 'localhost:9200/_cat/shards/merchants?v&h=shard,prirep,state,docs,node&s=shard,prirep'
""")

# ------------------------------------------------------------------ part 5
S4 = """Keep each shard between 10 and 50 GB, as the OpenSearch introduction advises. Choose the number of primaries from the size you expect. 120 GB of dispute notes at about 30 GB a shard is 4 primaries.

Both limits have reasons. A big shard is slow to move. At 40 MB a second, a peer recovery of 200 GB takes over an hour, with one copy fewer. Many small shards cost more. Each shard is a Lucene index with its own files and memory, and each search pays one request for each shard. The test Mac showed `cluster.max_shards_per_node: 1000`.

For data that grows without end, such as logs, create one index for each day or week. Old data then leaves by deleting whole indexes.

| Setting | Value on the test Mac | What it does |
|---|---|---|
| heap (`-Xms`, `-Xmx`) | 512mb, compressed pointers true | the install docs advise half the RAM, with both values equal |
| `vm.max_map_count` | 262144 | the docs require at least 262144 for production |
| disk watermarks | 85%, 90%, 95% | no new shards, move shards away, then read-only indexes |
| `max_result_window` | 10000 | the limit of `from + size` |
| `refresh_interval` | 1s | how soon a write shows in searches |

The other half of the RAM is not wasted. Lucene reads its segment files through memory maps, so the page cache of the operating system holds the busy segments. The install docs say to keep the heap out of swap.

A node that binds to a real address runs bootstrap checks, and the install docs say that it fails to start if one fails. On the test Mac, the log of `os1` said `enforcing bootstrap checks`.

The lab switches the security plugin off, so it runs plain HTTP with no users. A real cluster needs TLS between clients and nodes, and users with roles.

Next action: run the box, and guess the shards and replicas of an index with no settings."""

TRY4 = sh("from the labs folder", f"""
{DC} logs os1 | grep -o -E 'heap size \\[[^]]*\\], compressed ordinary object pointers \\[[a-z]*\\]|enforcing bootstrap checks'
{DC} exec os1 cat /proc/sys/vm/max_map_count

curl -s -X PUT 'localhost:9200/scratch' > /dev/null
curl -s 'localhost:9200/scratch/_settings?include_defaults=true&filter_path=*.settings.index.number_of_shards,*.settings.index.number_of_replicas,*.defaults.index.refresh_interval,*.defaults.index.max_result_window,*.defaults.index.unassigned.node_left.delayed_timeout&pretty'
curl -s 'localhost:9200/_cluster/settings?include_defaults=true&filter_path=defaults.cluster.max_shards_per_node,defaults.cluster.routing.allocation.disk.watermark.low,defaults.cluster.routing.allocation.disk.watermark.high,defaults.cluster.routing.allocation.disk.watermark.flood_stage,defaults.indices.recovery.max_bytes_per_sec&pretty'

{DC} down -v
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "shard-09",
 "format": 2,
 "title": "Inside a search cluster: OpenSearch nodes, shards and replicas",
 "minutes": 65,
 "goal": "By the end, you can explain how OpenSearch splits an index into shards and copies each one, and why each search asks each shard. You can say what the cluster manager does, read the health after a node failure, and size the shards.",
 "before": [
  {"id": "store-08", "idea": "An inverted index lists each word with the documents that contain it, and BM25 ranks the matches."},
  {"id": "shard-03", "idea": "A key picks a shard with a hash, and `hash mod S` moves most keys when S changes."},
  {"id": "shard-07", "idea": "A router sends a query without the shard key to each shard and merges the answers."}
 ],
 "warmup": {
  "q": "A search index has 5 shards. A user asks for page 1,000: skip 9,990 hits, show 10. How many hits does the coordinator sort?",
  "options": ["10", "10,000", "2,000", "50,000"],
  "answer": 3,
  "why": "No shard knows where its hits fall in the overall order, so each returns its own top 10,000. The coordinator sorts 5 times 10,000 to return 10. That is why OpenSearch limits `from + size` to 10,000 by default."
 },
 "sections": [
  {"h": "Split an index into shards and copies", "body": S0, "figure": FIG0,
   "refs": [{"title": "OpenSearch: Introduction (indexes and shards)", "url": DOCS + "getting-started/intro/", "kind": "docs"},
            {"title": "OpenSearch: Index settings", "url": DOCS + "install-and-configure/configuring-opensearch/index-settings/", "kind": "docs"}],
   "try": {"title": "Start three nodes, place twelve shops", "minutes": 5,
    "steps": ["From the `labs` folder, start the cluster: `docker compose -f env/opensearch-cluster.yml up -d --wait`.",
              "On the test Mac, it took 21 seconds and needs about 3 GB of Docker memory.",
              "Load the index: `sh env/opensearch-cluster/nosql-18-merchants.sh`. It prints `{\"status\":\"green\"}`.",
              "Run the box. Guess the split of the twelve shops first."],
    "code": TRY0,
    "expect": "```text\nname node.roles           cluster_manager heap.max\nos1  cluster_manager,data -                  512mb\nos2  cluster_manager,data *                  512mb\nos3  cluster_manager,data -                  512mb\nindex     shard prirep state   docs node\nmerchants 0     p      STARTED    6 os3\nmerchants 0     r      STARTED    6 os1\nmerchants 1     p      STARTED    2 os1\nmerchants 1     r      STARTED    2 os2\nmerchants 2     p      STARTED    4 os2\nmerchants 2     r      STARTED    4 os3\nM-0042 [merchants][2]\nM-0043 [merchants][2]\nM-0044 [merchants][0]\n...\nM-0053 [merchants][1]\n{\"metadata\":{\"indices\":{\"merchants\":{\"routing_num_shards\":768}}}}\n```\n\nThe `*` marks the manager. The shard of each shop is the same on each machine, because it depends only on the id. The node of each copy can differ."}},
  {"h": "One elected manager keeps the map", "body": S1, "figure": FIG1,
   "refs": [{"title": "OpenSearch: Voting and quorums", "url": DOCS + "tuning-your-cluster/discovery-cluster-formation/voting-quorums/", "kind": "docs"},
            {"title": "OpenSearch: Creating a cluster", "url": DOCS + "tuning-your-cluster/", "kind": "docs"}],
   "try": {"title": "Stop the manager, watch a new one", "minutes": 4,
    "steps": ["Read the state version, the manager and the term. The box then stops the manager.",
              "Ask all three ports for the manager, and read the term. Guess the term first.",
              "The box brings the node back and waits for green."],
    "code": TRY1,
    "expect": "Trimmed: the container lines of Compose are left out.\n\n```text\n{\n  \"version\" : 19,\n  \"cluster_manager_node\" : \"3jA3QGNyRUG2NJpVuto_yg\",\n  \"metadata\" : {\n    \"cluster_coordination\" : {\n      \"term\" : 2\n    }\n  }\n}\nthe manager is os2\nos1\nos1\n{\"version\":21,\"metadata\":{\"cluster_coordination\":{\"term\":3}}}\n{\"status\":\"green\",\"number_of_nodes\":3}\n```\n\nThe stopped node stays silent, and the two others name the same new manager. The old manager rejoins as an ordinary member."}},
  {"h": "Writes hit one shard, searches all", "body": S2, "figure": FIG2,
   "refs": [{"title": "OpenSearch: Search API (search_type)", "url": DOCS + "api-reference/search-apis/search/", "kind": "docs"},
            {"title": "OpenSearch: Paginate results", "url": DOCS + "search-plugins/searching-data/paginate/", "kind": "docs"}],
   "try": {"title": "Write, refresh, search three shards", "minutes": 5,
    "steps": ["Turn off the refresh, write M-0054, then search for it and get it by id. Guess both answers.",
              "Refresh, search again, reset the refresh interval, and list the segments.",
              "Search \"northwind bikes\" the plain way and with `dfs_query_then_fetch`. Compare the order."],
    "code": TRY2,
    "expect": "```text\n{\"acknowledged\":true}\n{\"_index\":\"merchants\",\"_id\":\"M-0054\",\"_version\":1,\"result\":\"created\",\"_shards\":{\"total\":2,\"successful\":2,\"failed\":0},\"_seq_no\":4,\"_primary_term\":4}\n{\"hits\":{\"total\":{\"value\":0}}}\n{\"found\":true,\"_source\":{\"name\":\"Northwind Scooters\",\"city\":\"Leeds\"}}\n{\"_shards\":{\"total\":6,\"successful\":6,\"failed\":0}}\n{\"hits\":{\"total\":{\"value\":1}}}\n{\"acknowledged\":true}\nshard prirep segment docs.count committed searchable\n...\n2     p      _1               1 false     true\n2     r      _1               1 false     true\n{\"_shards\":{\"total\":3},\"hits\":{\"hits\":[{\"_id\":\"M-0045\",\"_score\":0.76921046},{\"_id\":\"M-0042\",\"_score\":0.566262},...]}}\n{\"_shards\":{\"total\":3},\"hits\":{\"hits\":[{\"_id\":\"M-0042\",\"_score\":0.92877096},{\"_id\":\"M-0045\",\"_score\":0.8496999},...]}}\n```\n\nThe new shop got its own segment `_1` on both copies of shard 2. `_primary_term` counts the promotions of that shard, so yours depends on your earlier stops."}},
  {"h": "A node leaves: yellow, then green", "body": S3, "figure": FIG3,
   "refs": [{"title": "OpenSearch: Cluster settings", "url": DOCS + "install-and-configure/configuring-opensearch/cluster-settings/", "kind": "docs"}],
   "try": {"title": "Take a node away, watch it heal", "minutes": 5,
    "steps": ["Read the shard table. The box stops a node other than `os1` that holds a primary.",
              "Read the health, the table and the count at once. Guess which copies are unassigned.",
              "The box waits for green, reads the recoveries, then brings the node back."],
    "code": TRY3,
    "expect": "Trimmed: the container lines of Compose are left out.\n\n```text\nshard prirep state   docs node\n0     p      STARTED    6 os1\n0     r      STARTED    6 os3\n1     p      STARTED    2 os1\n1     r      STARTED    2 os2\n2     p      STARTED    5 os3\n2     r      STARTED    5 os2\nstopping os3\n{\"status\":\"yellow\",\"number_of_nodes\":2,\"unassigned_shards\":2,\"delayed_unassigned_shards\":2}\nshard prirep state      docs node unassigned.reason\n0     p      STARTED       6 os1\n0     r      UNASSIGNED           NODE_LEFT\n1     p      STARTED       2 os1\n1     r      STARTED       2 os2\n2     p      STARTED       5 os2\n2     r      UNASSIGNED           NODE_LEFT\n{\"count\":13}\n{\"status\":\"green\",\"number_of_nodes\":2,\"unassigned_shards\":0}\n...\n{\"status\":\"green\",\"number_of_nodes\":3}\n```\n\nThe replica of shard 2 on `os2` became its primary. After the minute, each shard had two copies on the two nodes left."}},
  {"h": "Size the shards, set up the nodes", "body": S4,
   "no_figure": "Five settings with the same three properties (name, value, purpose): the part gives them as a table.",
   "refs": [{"title": "OpenSearch: Installing OpenSearch (important settings)", "url": DOCS + "install-and-configure/install-opensearch/index/", "kind": "docs"},
            {"title": "OpenSearch: Introduction (shard size)", "url": DOCS + "getting-started/intro/", "kind": "docs"}],
   "try": {"title": "Read the settings that size a node", "minutes": 3,
    "steps": ["Find the heap and the bootstrap line in the log of `os1`, and read `vm.max_map_count`.",
              "Create an index with no settings, and read what it got.",
              "Read the limits of the cluster. The last command stops it and deletes its data."],
    "code": TRY4,
    "expect": "Trimmed: the container lines of Compose are left out.\n\n```text\nheap size [512mb], compressed ordinary object pointers [true]\nenforcing bootstrap checks\n262144\n{\n  \"scratch\" : {\n    \"settings\" : {\n      \"index\" : {\n        \"number_of_shards\" : \"1\",\n        \"number_of_replicas\" : \"1\"\n      }\n    },\n    \"defaults\" : {\n      \"index\" : {\n        \"max_result_window\" : \"10000\",\n        \"unassigned\" : {\n          \"node_left\" : {\n            \"delayed_timeout\" : \"1m\"\n          }\n        },\n        \"refresh_interval\" : \"1s\"\n      }\n    }\n  }\n}\n{\n  \"defaults\" : {\n    \"cluster\" : {\n      \"routing\" : { \"allocation\" : { \"disk\" : { \"watermark\" : {\n        \"flood_stage\" : \"95%\", \"high\" : \"90%\", \"low\" : \"85%\" } } } },\n      \"max_shards_per_node\" : \"1000\"\n    },\n    \"indices\" : { \"recovery\" : { \"max_bytes_per_sec\" : \"41943040b\" } }\n  }\n}\n```\n\nThe log prints the two lines once for each start of `os1`, so twice if you stopped it. The JSON is joined on fewer lines here."}}
 ],
 "analogy": "Picture the index at the back of the café notebook, now for an encyclopedia in three volumes. Each volume has its own index at the back. To find each page about bicycles, you read all three indexes and put the pages together. A careful librarian keeps a photocopy of each volume on another shelf. The head librarian keeps the catalogue of which shelf holds what. The picture breaks at the cut: a volume is cut by letter, while a shard comes from a hash fixed when the index is created.",
 "in_your_world": "You meet this in an OpenSearch or Elasticsearch cluster behind a product or log search. A yellow health after a deploy is often one node in restart, and it turns green alone. A slow search page often has too many small shards. Read `_cat/shards` and `_cluster/health` first.",
 "mistake": "The usual mistake is to create an index with many primaries \"for growth\". Each search then pays a request for each shard, and the count cannot change without a reindex or a split. Choose primaries from the expected size at 10 to 50 GB a shard, and roll over to new indexes for data that keeps growing.",
 "compare": {
  "title": "The same jobs in a MongoDB sharded cluster and in OpenSearch",
  "head": ["Job", "MongoDB sharded cluster", "OpenSearch"],
  "rows": [
   ["Who keeps the map", "config server replica set", "the elected cluster manager"],
   ["Pick the shard", "chunk ranges of the shard key", "`hash(_routing) % primaries`, fixed at creation"],
   ["Query without the key", "scatter-gather: `SHARD_MERGE`", "each search: query phase on each shard, then fetch"],
   ["Copies", "each shard is a replica set", "replicas on other nodes; changeable at any time"],
   ["Move data", "the balancer moves chunks", "the manager allocates and recovers shard copies"]
  ],
  "note": "The MongoDB column comes from Running MongoDB: replica sets, sharding and the balancer."
 },
 "worked": {
  "title": "Cost a deep page by hand",
  "steps": [
   {"say": "Take 5 shards and a page with `from: 9990, size: 10`. Each shard returns its top `from + size`.", "lang": "text",
    "code": "each shard: 9,990 + 10 = 10,000 hits"},
   {"say": "The coordinator merges the lists of all shards.", "lang": "text",
    "code": "5 shards x 10,000 = 50,000 hits sorted to return 10"},
   {"say": "The fetch phase asks only for the 10 documents of the page.", "lang": "text",
    "code": "fetch: 10 documents, from the shards that hold them"}
  ]
 },
 "lab": {
  "title": "Model a search cluster",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/shard/l09/SearchCluster.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.shard.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, 1 passed and 9 failed.",
   "Write `shardFor`. One test checks it against the shards of M-0042 to M-0054 on the real cluster.",
   "Write `health`, then `allocate`: replicas only, never next to a copy of their shard, fewest copies first.",
   "Write `nodeLeft`: take the node's copies away and promote a replica for each lost primary.",
   "Write `ShardedIndex.search`: top `from + size` from each shard, merge, keep the page, fetch it. All 10 pass."
  ],
  "hints": [
   "`shardFor`: `Math.floorMod(routingHash(routing), slots) / (slots / primaries)`, with `slots = routingNumShards(primaries)`.",
   "`allocate`: scan the nodes from the one after the primary. Drop nodes with a copy of the shard, then take the one with the fewest copies.",
   "`search`: order hits by score, then id. Each shard gives `take(from + size)`; the page is `drop(from).take(size)` of the merge."
  ],
  "done_when": "All 10 tests in `SearchClusterTest` pass."
 },
 "drill": {
  "title": "Write query then fetch from memory",
  "minutes": 5,
  "prompt": "Close the lab and write `ShardedIndex.search`. Ask each shard for its top `from + size`, merge by score, keep the page, and fetch only those documents. Then compare with the answer.",
  "answer": kt(SOLUTION)
 },
 "recap": [
  "An index has a fixed number of primary shards, picked by a hash of the routing value; replicas can change at any time.",
  "One elected cluster manager changes the cluster state, and a majority of eligible nodes elects it.",
  "A write goes to the primary of one shard, then to each replica; a refresh makes it searchable.",
  "A search asks one copy of each shard for ids and scores, merges, then fetches only the page.",
  "After a node leaves, health is yellow, the manager waits one minute, then copies new replicas.",
  "Keep shards at 10 to 50 GB, and give the heap half the RAM, with the rest for the page cache."
 ],
 "quiz": [
  {"q": "Support fetches shop M-0054 by its id. How many shards get the request?",
   "options": ["One", "Each primary", "One copy of each shard", "Each copy of each shard"],
   "answer": 0,
   "why": "A `GET` by id hashes the id to one shard, so the coordinator sends it to one copy of that shard. Words make a search ask each shard; an id does not."},
  {"q": "You change an index from 3 primaries to 4 in place. Why does OpenSearch not allow it?",
   "options": ["Lucene cannot hold 4 segments", "Most documents then belong to another shard",
               "The cluster manager only counts odd numbers", "Replicas need a restart"],
   "answer": 1,
   "why": "The shard is `hash % primaries`, so a new count changes most remainders. You reindex, or `_split` into a multiple such as 6."},
  {"q": "A three-node cluster loses one node that held a replica of shard 0. What is the health at once?",
   "options": ["Green", "Red", "Yellow", "Grey"],
   "answer": 2,
   "why": "Each primary still has a node, and one replica does not, so the health is yellow. On the test Mac it said yellow with 2 unassigned, delayed replicas."},
  {"q": "With refresh turned off, you index M-0054 and get `successful: 2`. What does a search for it return?",
   "options": ["The document", "An error", "1 hit after one second", "0 hits until a refresh"],
   "answer": 3,
   "why": "The write is in the translog and the buffer, not yet in a searchable segment. On the test Mac, the search found 0 hits and a `GET` by id found the document."},
  {"q": "In Running MongoDB, a query without the shard key went to each shard. What is the same in OpenSearch?",
   "options": ["Each search by words", "Each `GET` by id", "Each write", "Each refresh"],
   "answer": 0,
   "why": "In both systems, nothing tells the router which shard holds the matches, so it asks each one and merges. In OpenSearch, that is each search by words.",
   "from": "shard-07"}
 ],
 "terms": [
  {"term": "Primary shard", "plain": "One of a fixed number of parts of an index, each a complete Lucene index."},
  {"term": "Replica", "plain": "A full copy of a primary shard on another node. It serves searches and can become the primary."},
  {"term": "Cluster manager", "plain": "The one elected node that changes the cluster state: nodes, indexes and the routing table."},
  {"term": "Refresh", "plain": "Turning the buffer of a shard copy into a searchable segment, every second by default."},
  {"term": "Query then fetch", "plain": "A search in two rounds: ids and scores from each shard, then the documents of the page only."},
  {"term": "Health", "plain": "Green, yellow or red: whether each primary and each replica has a node."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Search is slow, so we go from 5 shards to 50, and each shard will be smaller and faster.\" Explain what changes.",
  "answer": "Each search asks one copy of each shard, so 50 shards means 50 requests and 50 lists to merge for each search, and the slowest shard sets the time. Each shard also costs files and memory. With few documents per shard, the ranking can change too. I keep shards at 10 to 50 GB, check the slow query first, and add replicas if I need more searches a second."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the OpenSearch page on voting and quorums, then the paginate page on `search_after`.\n\nIn the lab, run the deep-page test and print the number of hits that each shard sends back for `from = 990, size = 10`."
 },
 "sources": [
  {"title": "OpenSearch: Introduction (indexes, shards and shard size)", "url": DOCS + "getting-started/intro/"},
  {"title": "OpenSearch: Voting and quorums", "url": DOCS + "tuning-your-cluster/discovery-cluster-formation/voting-quorums/"},
  {"title": "OpenSearch: Paginate results", "url": DOCS + "search-plugins/searching-data/paginate/"},
  {"title": "OpenSearch: Installing OpenSearch (important settings)", "url": DOCS + "install-and-configure/install-opensearch/index/"},
  {"title": "OpenSearch: Index settings", "url": DOCS + "install-and-configure/configuring-opensearch/index-settings/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/shard09_stage.py)
from shard09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
