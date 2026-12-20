#!/usr/bin/env python3
"""The story video of shard-09, "Inside a search cluster: OpenSearch nodes, shards and replicas": writes
content/story/shard-09.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/shard09_stage.py):
the same library, the same people and the same objects, and it plays alone.

The plan:
- The place: your library, with an encyclopedia of shops in three volumes, each with its own index at the back, at three librarian desks (the nodes os1, os2 and os3 of an OpenSearch cluster).
- The people: Mia, a reader (your app), and Ivy, the head librarian at desk os2, who keeps the catalogue (the elected cluster manager). The two other librarians have no names.
- The stake: Mia needs each page about a shop, fast, also on the day a librarian goes home.
- Steps 1 to 4 (part 1): a volume is a primary shard; a hash of the id, modulo three, picks the volume, so the count is fixed; 768 slots let three volumes split into six; a photocopy (a replica) on another desk, never two copies on one desk.
- Steps 5 to 7 (part 2): Ivy alone writes the catalogue (the cluster state, node roles); two of three elect a new head in 0.4 s after a stop (term 2 to 3); a frozen librarian takes 63.1 s (leader checks of 10 s, 3 retries).
- Steps 8 to 11 (part 3): a new shop goes to the primary and its photocopy (translog, total 2, successful 2); hidden until the refresh (0 hits, then 1); a sequence diagram of query then fetch over each volume; a deep page sorts 50,000 hits for 10, and each volume counts rare words alone.
- Steps 12 to 14 (part 4): os3 goes home, the health light turns yellow, a photocopy becomes the primary, 13 shops stay; the manager waits one minute, then a peer recovery (the photocopier) at 40 MB a second, green after 60.3 to 61.2 s; red needs each copy of one volume gone.
- Steps 15 to 18 (part 5): 10 to 50 GB a shard, 120 GB is 4 primaries; heap and page cache, bootstrap checks; how to do it on your computer; the return.
- The first fix that fails: ask one volume only. Its index knows only its own pages, so each question must go to each volume, and a deep page sorts 50,000 hits to return 10.
- The turn: two rounds (query, then fetch), a photocopy of each volume on another desk, and a fixed count of volumes chosen from the size.
- The real thing: _cat/nodes, _cat/shards, the election output, the write and refresh output, the health output, the default settings, and shardFor and ShardedIndex.search of the lab, in code panels.
- The cost or the limit: the count of primaries is fixed; a frozen node costs a minute; a big shard is slow to copy; many small shards cost a request each; one replica survives only one lost desk.
- The return: the next day a librarian goes home again, the light turns yellow and then green, and Mia never notices. In your code, look for the number of shards where you create an index, and read _cat/shards and _cluster/health first.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from shard09_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
LESSON = json.loads((ROOT / "content/lessons/shard-09.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "sol": (LAB / "solution/kotlin/sfz/shard/l09/SearchCluster.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/shard/l09/SearchClusterTest.kt").read_text(),
    **{f"box{i}": _try_text(i) for i in range(5)},
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the command of the lab, as the lesson gives it ("Run the tests from the labs folder")
    "task": "cd labs && ./gradlew :nosql:test --tests 'sfz.shard.l09.*'",
}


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


M_1, M_2, N_13, REP = "m1", "m2", "n13", "rep"
BASE = ["n1", "n2", "n3", "mia", "card"]
CAT0 = ["0: os3,os1", "1: os1,os2", "2: os2,os3"]          # the catalogue of the first run (shard: primary, replica)
CAT3 = ["0: os1,os3", "1: os1,os2", "2: os3,os2"]          # the run of the node failure, before the stop
CAT3_LEFT = ["0: os1, -", "1: os1,os2", "2: os2, -"]
CAT3_GREEN = ["0: os1,os2", "1: os1,os2", "2: os2,os1"]
ASK = [[M_1, "req", 0], [M_2, "req", 0], [N_13, "req", 500], [N_13, "back", 1300, "back"], [M_1, "back", 1700, "back"],
       [M_2, "back", 1700, "back"]]
HIDE_R = {REP: "hide"}
START = {"card": {"rows": CAT0}, "book": {"rows": ["0042", "0043", ""]}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the health light (green, yellow, red) and the photocopier of a peer recovery
things["light"] = {"kind": "TrafficLight", "at": [0, -15], "phone": None, "name": "Health", "opts": {"on": "green"}}
things["copier"] = {"kind": "CopyMachine", "at": [3, 5], "phone": None, "name": "Peer recovery", "tag": "over", "opts": {"sheets": 1}}

SEQ_SEARCH = seq(["Mia", "os1", "os2", "os3"], [
    {"from": "Mia", "to": "os1", "label": "search: northwind bikes"},
    {"from": "os1", "to": "os2", "label": "query: shard 2"},
    {"from": "os1", "to": "os3", "label": "query: shard 0"},
    {"from": "os2", "to": "os1", "label": "top ids, scores", "kind": "reply"},
    {"from": "os3", "to": "os1", "label": "top ids, scores", "kind": "reply"},
    {"from": "os1", "to": "os1", "label": "merge, keep the page"},
    {"from": "os1", "to": "os2", "label": "fetch M-0042"},
    {"from": "os1", "to": "Mia", "label": "the page", "kind": "reply"},
], label="Query then fetch: the coordinator asks one copy of each shard, merges, then fetches the page only")

STORY = {
    "slug": "shard-09", "lesson": "shard-09", "section": 0,
    "title": "Three volumes, three desks, one catalogue: a search cluster",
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
        # ================= part 1: shards and replicas
        {"part": 0, "title": "Mia needs each page about a shop, fast",
         "chips": ["Three desks: `os1`, `os2`, `os3`", "OpenSearch 3.9.0, index `merchants`", "A librarian can go home"],
         "show": BASE + ["book"], "set": START, "links": HIDE_R,
         "beats": [
             {"say": "Mia walks into your library. She needs each page about a shop, and she needs it fast.",
              "mark": ["mia"]},
             {"say": "The encyclopedia of shops has three volumes. Each volume has its own index at the back.",
              "mark": ["book"], "notes": [["top", "3 volumes, 3 indexes", "sand"]]},
             {"say": "Three librarians sit at three desks, and each desk holds part of the books. Ivy is the head librarian.",
              "mark": ["n2"]},
             {"say": "The stake: Mia needs her answer also on the day a librarian goes home.",
              "mark": ["n3"], "notes": [["top", "a librarian goes home", "danger"]]},
             {"say": "In the code, the library is an OpenSearch cluster. Each desk is a node, and each volume is a primary shard.",
              "mark": ["n1"], "notes": [["top", "a volume: a primary shard", "sand"], ["left", "a desk: a node", "sand"]]},
         ]},
        {"part": 0, "title": "A hash of the id picks one volume",
         "chips": ["`hash(_routing) % number_of_primary_shards`", "`M-0042` is in shard 2", "The count of primaries is fixed"],
         "show": BASE + ["book"], "set": START, "links": HIDE_R,
         "code": {"title": "The rule, and the shard of each hit", "lines": cut("text box0",
             "shard = hash(_routing)",
             "  % number_of_primary_shards",
             "M-0042 [merchants][2]",
             "M-0043 [merchants][2]",
             "M-0044 [merchants][0]",
             "M-0053 [merchants][1]")},
         "beats": [
             {"say": "Mia asks for the shop M-0042. Which volume holds it?",
              "voice": "Mia asks for the shop M zero zero four two. Which volume holds it?",
              "mark": ["mia"], "move": [[M_1, "req", 0]]},
             {"say": "The desk takes a hash of the id, a number made from its letters. The remainder after a division by three picks the volume.",
              "mark": ["n1"], "line": [0, 1], "notes": [["top", "hash(id) % 3", "plain"]]},
             {"say": "For M-0042, it picks volume 2. Each machine gives the same answer, because the answer depends only on the id.",
              "voice": "For M zero zero four two, it picks volume two. Each machine gives the same answer, because the answer depends only on the id.",
              "mark": ["book"], "line": [2], "set": {"book": {"rows": ["0042", "0043", ""], "hot": 0}},
              "notes": [["top", "M-0042: volume 2", "mint"]]},
             {"say": "So the count of volumes is fixed when you create the index. Change 3 to 4, and most remainders change.",
              "voice": "So the count of volumes is fixed when you create the index. Change three to four, and most remainders change.",
              "mark": ["card"], "notes": [["right", "3 to 4: most move", "danger"]]},
             {"say": "To change the count, you reindex into a new index. Or you split each volume into a multiple, such as 3 into 6.",
              "voice": "To change the count, you reindex into a new index. Or you split each volume into a multiple, such as three into six.",
              "mark": ["book"]},
         ]},
        {"part": 0, "title": "Hidden slots let three volumes split into six",
         "chips": ["`routing_num_shards: 768`", "256 slots in a row for each shard", "`hash % 3` misplaces 7 of 13"],
         "show": BASE + ["book"], "set": START, "links": HIDE_R,
         "code": {"title": "SearchCluster.kt, and its test", "lines": cut("sol test box0",
             "...shardFor(routing: String, primaries: Int)",
             "  val slots = routingNumShards(primaries)",
             "  return Math.floorMod(routingHash(routing),",
             "    slots) / (slots / primaries)",
             "routingNumShards(3)).isEqualTo(768)",
             "...\"routing_num_shards\":768...",
             "Math.floorMod(routingHash(id), 3) != shard")},
         "beats": [
             {"say": "Behind the remainder, OpenSearch hashes into more slots than volumes. The merchants index has 768 slots.",
              "voice": "Behind the remainder, OpenSearch hashes into more slots than volumes. The merchants index has seven hundred sixty-eight slots.",
              "mark": ["card"], "line": [4, 5], "notes": [["top", "768 slots", "plain"]]},
             {"say": "Each volume owns 256 slots in a row. A split of 3 into 6 cuts each run in two.",
              "voice": "Each volume owns two hundred fifty-six slots in a row. A split of three into six cuts each run in two.",
              "mark": ["book"], "notes": [["top", "256 slots for each volume", "plain"]]},
             {"say": "So the pages of one volume stay together after a split. The lab checks this.",
              "mark": ["book"]},
             {"say": "In the code, `shardFor` takes the hash modulo the slots. Then it divides by the slots of one volume.",
              "voice": "In the code, shard for takes the hash modulo the slots. Then it divides by the slots of one volume.",
              "mark": ["n1"], "line": [0, 1, 2, 3]},
             {"say": "The lab test also shows that a plain hash modulo 3 puts 7 of 13 shops in the wrong volume.",
              "voice": "The lab test also shows that a plain hash modulo three puts seven of thirteen shops in the wrong volume.",
              "mark": ["card"], "line": [6], "notes": [["right", "hash % 3: 7 wrong", "danger"]]},
         ]},
        {"part": 0, "title": "A photocopy of each volume sits at another desk",
         "chips": ["`number_of_replicas: 1`", "Shops split 6, 2 and 4", "Never two copies on one node"],
         "show": BASE + ["book"], "set": START,
         "code": {"title": "_cat/shards on the test Mac", "lines": cut("box0",
             "index     shard prirep state   docs node",
             "merchants 0     p      STARTED    6 os3",
             "merchants 0     r      STARTED    6 os1",
             "merchants 1     p      STARTED    2 os1",
             "merchants 1     r      STARTED    2 os2",
             "merchants 2     p      STARTED    4 os2",
             "merchants 2     r      STARTED    4 os3")},
         "beats": [
             {"say": "A careful librarian keeps a photocopy of each volume at another desk. In the code, the photocopy is a replica.",
              "mark": ["n3"], "move": [[REP, "write", 0]], "notes": [["left", "a photocopy: a replica", "sand"]]},
             {"say": "A replica is a full copy of a primary. It serves searches, and it takes over when its node dies.",
              "mark": ["n3"]},
             {"say": "The rule: no desk holds two copies of one volume. A photocopy next to its original protects nothing.",
              "mark": ["card"], "line": [1, 2], "notes": [["top", "never two on one desk", "mint"]]},
             {"say": "On the test Mac, the twelve shops split 6, 2 and 4. Each desk held one primary and one replica.",
              "voice": "On the test Mac, the twelve shops split six, two and four. Each desk held one primary and one replica.",
              "mark": ["n1", "n3"], "line": [1, 2, 3, 4, 5, 6]},
             {"say": "You can change the number of replicas at any time. But who keeps the list of which desk holds what?",
              "mark": ["card"]},
         ]},
        # ================= part 2: the cluster manager
        {"part": 1, "title": "Ivy alone writes the catalogue",
         "chips": ["`node.roles`: `cluster_manager`, `data`", "The `*` marks the manager", "A busy data node can delay it"],
         "show": BASE, "set": START, "links": HIDE_R,
         "code": {"title": "_cat/nodes on the test Mac", "lines": cut("box0",
             "name node.roles           cluster_manager",
             "os1  cluster_manager,data -",
             "os2  cluster_manager,data *",
             "os3  cluster_manager,data -")},
         "beats": [
             {"say": "Ivy keeps the catalogue: which desk holds each volume and each photocopy. In the code, she is the elected cluster manager.",
              "mark": ["n2"], "line": [2], "notes": [["top", "the catalogue: the cluster state", "sand"]]},
             {"say": "The cluster state holds the nodes, the settings and mappings of each index, and the routing table.",
              "mark": ["card"]},
             {"say": "Only Ivy changes the state. Each librarian keeps a copy and routes each request with it.",
              "mark": ["card"], "move": [[M_1, "req", 0]]},
             {"say": "The star in the output marks the manager. All three lab nodes can be elected, and all three hold data.",
              "mark": ["n2"], "line": [0, 1, 2, 3], "notes": [["right", "roles: cluster_manager, data", "plain"]]},
             {"say": "For production, the docs advise dedicated manager nodes. Then a busy data node cannot delay the state.",
              "mark": ["n2"]},
         ]},
        {"part": 1, "title": "Two of three librarians elect a new head",
         "chips": ["`docker compose stop` of the manager", "A new manager in 0.4 s; term 2 to 3",
                   "Two eligible nodes: one loss stops changes"],
         "show": BASE + ["watch"], "set": dict(START, watch={"value": 0.1}), "links": HIDE_R,
         "code": {"title": "Output of the election box", "lines": cut("box1",
             "\"version\" : 19,",
             "\"term\" : 2",
             "...opensearch-cluster.yml stop $M",
             "the manager is os2",
             "os1",
             "os1",
             "...{\"cluster_coordination\":{\"term\":3}}}")},
         "beats": [
             {"say": "Then Ivy goes home: the lab stops her container. Who keeps the catalogue now?",
              "mark": ["n2"], "line": [2, 3], "set": {"n2": {"clerk": False}}, "notes": [["right", "the manager stops", "danger"]]},
             {"say": "The other librarians vote. A majority of the eligible nodes, two of three, must agree on a new manager.",
              "mark": ["n1", "n3"], "set": {"n2": {"clerk": False}}, "move": [[N_13, "req", 0], [N_13, "back", 900, "back"]],
              "notes": [["top", "2 of 3 votes", "plain"]]},
             {"say": "This majority rule prevents split brain, two managers at once. With two eligible nodes, the loss of one stops each change.",
              "mark": ["card"], "set": {"n2": {"clerk": False}}},
             {"say": "On the test Mac, a new manager came within 0.4 seconds, in three runs. The term went from 2 to 3.",
              "voice": "On the test Mac, a new manager came within zero point four seconds, in three runs. The term went from two to three.",
              "mark": ["n1"], "line": [1, 4, 5, 6], "set": {"n2": {"clerk": False}, "watch": {"value": 0.05}},
              "notes": [["left", "os1 manager, term 3", "mint"]]},
             {"say": "A stopped node closes its connections, so the others notice at once. Ivy comes back as an ordinary librarian.",
              "mark": ["n2"], "set": {"watch": {"value": 0.05}}},
         ]},
        {"part": 1, "title": "A frozen librarian takes a minute to replace",
         "chips": ["`docker compose pause`", "A new manager after 63.1 s", "Leader checks: 10 s, 3 retries"],
         "show": BASE + ["watch"], "set": dict(START, watch={"value": 0.1}), "links": HIDE_R,
         "code": {"title": "Named in the lesson", "lines": cut("text",
             "docker compose pause",
             "discovery.seed_hosts",
             "cluster.initial_cluster_manager_nodes")},
         "beats": [
             {"say": "In a worse case, the manager at desk `os1` does not go home. The desk freezes, and its connections stay open.",
              "voice": "In a worse case, the manager at desk O S one does not go home. The desk freezes, and its connections stay open.",
              "mark": ["n1"], "line": [0], "set": {"n1": {"sleep": True}}, "notes": [["left", "frozen, not stopped", "danger"]]},
             {"say": "The others wait for an answer. With a pause, a new manager answered after 63.1 seconds, in each of three runs.",
              "voice": "The others wait for an answer. With a pause, a new manager answered after sixty-three point one seconds, in each of three runs.",
              "mark": ["watch"], "set": {"n1": {"sleep": True}, "watch": {"value": 0.9}}, "notes": [["right", "63.1 s to a manager", "danger"]]},
             {"say": "The defaults explain the wait. Each leader check has a timeout of 10 seconds and 3 retries.",
              "voice": "The defaults explain the wait. Each leader check has a timeout of ten seconds and three retries.",
              "mark": ["watch"], "set": {"n1": {"sleep": True}, "watch": {"value": 0.9}}},
             {"say": "The publication of the state has a timeout of 30 seconds. So a frozen node costs a minute, and a stopped node less than a second.",
              "voice": "The publication of the state has a timeout of thirty seconds. So a frozen node costs a minute, and a stopped node less than a second.",
              "mark": ["card"], "set": {"n1": {"sleep": True}, "watch": {"value": 0.9}}},
             {"say": "A node that starts finds the others from the seed hosts. Only the first start reads the voters of the first election.",
              "mark": ["n3"], "line": [1, 2], "set": {"watch": {"value": 0.9}}},
         ]},
        # ================= part 3: writes and searches
        {"part": 2, "title": "Both copies of volume two store the new shop",
         "chips": ["`PUT merchants/_doc/M-0054`", "`\"total\":2,\"successful\":2`", "Both copies sync the translog"],
         "show": BASE + ["book"], "set": START,
         "code": {"title": "The write and its answer", "lines": cut("text box2",
             "PUT merchants/_doc/M-0054",
             "index.translog.durability: request",
             "\"result\":\"created\",",
             "\"_shards\":{\"total\":2,\"successful\":2,",
             "\"_primary_term\":4}")},
         "beats": [
             {"say": "Now Mia adds a new shop, M-0054. Any desk can take it, and that desk coordinates.",
              "voice": "Now Mia adds a new shop, M zero zero five four. Any desk can take it, and that desk coordinates.",
              "mark": ["mia"], "line": [0], "move": [[M_2, "write", 0]]},
             {"say": "The hash sends M-0054 to volume 2. Its primary is at Ivy's desk, `os2`.",
              "voice": "The hash sends M zero zero five four to volume two. Its primary is at Ivy's desk, O S two.",
              "mark": ["n2"], "notes": [["top", "M-0054: volume 2", "plain"]]},
             {"say": "Ivy writes the shop to the translog, the log on disk. Then she sends it to the photocopy at desk `os3`.",
              "voice": "Ivy writes the shop to the translog, the log on disk. Then she sends it to the photocopy at desk O S three.",
              "mark": ["n3"], "move": [[REP, "write", 0]]},
             {"say": "With translog durability set to request, the default, each copy syncs the log to disk before the answer.",
              "mark": ["n2", "n3"], "line": [1]},
             {"say": "The answer says total 2, successful 2. Both copies have the new shop.",
              "voice": "The answer says total two, successful two. Both copies have the new shop.",
              "mark": ["n2", "n3"], "line": [2, 3], "move": [[M_2, "back", 0, "back"]],
              "notes": [["right", "total 2, successful 2", "mint"]]},
         ]},
        {"part": 2, "title": "A confirmed shop stays hidden until the refresh",
         "chips": ["`refresh_interval: -1`, then `_refresh`", "0 hits, then 1 hit", "A search lags a write by a second"],
         "show": BASE + ["book"], "set": START,
         "code": {"title": "Output of the refresh box", "lines": cut("box2",
             "{\"hits\":{\"total\":{\"value\":0}}}",
             "{\"found\":true,...",
             "...'localhost:9200/merchants/_refresh'",
             "{\"hits\":{\"total\":{\"value\":1}}}")},
         "beats": [
             {"say": "Mia searches for scooters at once. Make a guess: does she find the new shop?",
              "mark": ["mia"], "move": [[M_2, "req", 0]]},
             {"say": "With the refresh off, the search found 0 hits. But a get by id found the shop at once.",
              "voice": "With the refresh off, the search found zero hits. But a get by id found the shop at once.",
              "mark": ["book"], "line": [0, 1], "notes": [["right", "0 hits; GET: found", "danger"]]},
             {"say": "Each copy keeps new writes in a buffer. A refresh turns the buffer into a new Lucene segment, every second by default.",
              "mark": ["book"], "line": [2], "notes": [["top", "refresh: every 1 s", "plain"]]},
             {"say": "After the refresh, the search found 1 hit. The new shop got its own segment on both copies of volume 2.",
              "voice": "After the refresh, the search found one hit. The new shop got its own segment on both copies of volume two.",
              "mark": ["book"], "line": [3], "set": {"book": {"rows": ["0042", "0043", "0054"], "hot": 2}},
              "notes": [["right", "after _refresh: 1 hit", "mint"]]},
             {"say": "So a confirmed write is not yet searchable. And a search has a bigger question: which volume does it ask?",
              "mark": ["mia"], "set": {"book": {"rows": ["0042", "0043", "0054"], "hot": 2}}},
         ]},
        {"part": 2, "title": "Each volume answers each question, in two rounds",
         "chips": ["Query phase, then fetch phase", "One copy of each shard", "Ids and scores first, pages last"],
         "flat": {"svg": SEQ_SEARCH},
         "code": {"title": "ShardedIndex.search, SearchCluster.kt", "lines": cut("sol",
             "...shards.flatMapIndexed { s, docs ->",
             "  shardRequests++",
             "    .take(from + size)",
             "val page = partial.sortedWith(order)",
             "  .drop(from).take(size)",
             "return page.map { it to fetch(it) }")},
         "beats": [
             {"say": "Mia asks about northwind bikes. One volume cannot answer, because its index at the back knows only its own pages.",
              "n": 1, "hi": ["m0"]},
             {"say": "So the coordinator, desk `os1`, sends the query to one copy of each volume. Volume 1 lives at `os1` itself.",
              "voice": "So the coordinator, desk O S one, sends the query to one copy of each volume. Volume one lives at O S one itself.",
              "n": 3, "hi": ["m1", "m2"], "line": [0, 1]},
             {"say": "Query phase: each volume scores its own pages with BM25. It returns only ids and scores.",
              "voice": "Query phase: each volume scores its own pages with B M twenty-five. It returns only ids and scores.",
              "n": 5, "hi": ["m3", "m4"], "line": [2]},
             {"say": "The coordinator merges the lists into one ranking, and it keeps the page.",
              "n": 6, "hi": ["m5"], "line": [3, 4]},
             {"say": "Fetch phase: it asks for the full documents of that page only. In the lab test, one search made 3 shard requests and fetched 3 documents.",
              "voice": "Fetch phase: it asks for the full documents of that page only. In the lab test, one search made three shard requests and fetched three documents.",
              "n": 8, "hi": ["m6", "m7"], "line": [5]},
         ]},
        {"part": 2, "title": "A deep page sorts 50,000 hits for ten",
         "chips": ["`from + size` at most 10,000", "5 shards x 10,000 hits", "Use `search_after` for deep pages"],
         "show": BASE + ["book"], "set": START,
         "code": {"title": "Deep pages and ranking", "lines": cut("text box2",
             "from: 9990, size: 10",
             "index.max_result_window",
             "from=9995&size=10",
             "Result window is too large",
             "search_after",
             "{\"_id\":\"M-0045\",\"_score\":0.76921046}",
             "search_type=dfs_query_then_fetch",
             "{\"_id\":\"M-0042\",\"_score\":0.92877096}")},
         "beats": [
             {"say": "On five volumes, Mia wants page 1,000: skip 9,990 hits, and show 10. How many hits does the coordinator sort?",
              "voice": "On five volumes, Mia wants page one thousand: skip nine thousand nine hundred ninety hits, and show ten. How many hits does the coordinator sort?",
              "mark": ["mia"], "line": [0], "move": ASK},
             {"say": "No volume knows where its hits fall in the full order. So each volume returns its own top 10,000.",
              "voice": "No volume knows where its hits fall in the full order. So each volume returns its own top ten thousand.",
              "mark": ["book"], "notes": [["top", "5 x 10,000 = 50,000", "danger"]]},
             {"say": "The coordinator sorts 50,000 hits to return 10. So OpenSearch rejects `from + size` above 10,000, the max result window.",
              "voice": "The coordinator sorts fifty thousand hits to return ten. So OpenSearch rejects from plus size above ten thousand, the max result window.",
              "mark": ["n1"], "line": [1]},
             {"say": "On the test Mac, a page from 9,995 failed: the result window is too large. For deep pages, use `search_after`.",
              "voice": "On the test Mac, a page from nine thousand nine hundred ninety-five failed: the result window is too large. For deep pages, use search after.",
              "mark": ["n1"], "line": [2, 3, 4], "notes": [["left", "Result window is too large", "danger"]]},
             {"say": "Each volume also counts how rare a word is from its own pages alone. With few pages, the ranking can change.",
              "mark": ["book"], "line": [5, 6, 7]},
             {"say": "The plain search put M-0045 first. DFS query then fetch put M-0042 first.",
              "voice": "The plain search put M zero zero four five first. D F S query then fetch put M zero zero four two first.",
              "mark": ["book"], "line": [5, 6, 7]},
         ]},
        # ================= part 4: a node leaves
        {"part": 3, "title": "A librarian leaves, and the light turns yellow",
         "chips": ["`_cluster/health`, `_cat/shards`", "2 unassigned replicas, 13 shops", "Fewer copies, all data searchable"],
         "show": BASE + ["light"], "set": {"card": {"rows": CAT3}, "light": {"on": "green"}}, "links": HIDE_R,
         "code": {"title": "Output after the stop of os3", "lines": cut("box3",
             "{\"status\":\"yellow\",\"number_of_nodes\":2,",
             "...\"unassigned_shards\":2,...",
             "shard prirep state      docs node",
             "0     r      UNASSIGNED           NODE_LEFT",
             "2     p      STARTED       5 os2",
             "2     r      UNASSIGNED           NODE_LEFT",
             "{\"count\":13}")},
         "beats": [
             {"say": "Back to the stake. The librarian at desk `os3` goes home, with the copies of volumes 0 and 2.",
              "voice": "Back to the stake. The librarian at desk O S three goes home, with the copies of volumes zero and two.",
              "mark": ["n3"], "set": {"n3": {"clerk": False}}, "notes": [["top", "os3 stops", "danger"]]},
             {"say": "The health light turns yellow at once. Health sums up the catalogue in one colour.",
              "mark": ["light"], "line": [0], "set": {"n3": {"clerk": False}, "light": {"on": "yellow"}}},
             {"say": "Green: each copy has a desk. Yellow: each primary has a desk, but a photocopy has none.",
              "mark": ["light"], "line": [0, 1], "set": {"n3": {"clerk": False}, "light": {"on": "yellow"}},
              "notes": [["top", "yellow: a replica, no node", "plain"]]},
             {"say": "Two photocopies have no desk, with the reason node left. Ivy's photocopy of volume 2 becomes its primary at once.",
              "voice": "Two photocopies have no desk, with the reason node left. Ivy's photocopy of volume two becomes its primary at once.",
              "mark": ["n2"], "line": [2, 3, 4, 5],
              "set": {"n3": {"clerk": False}, "light": {"on": "yellow"}, "card": {"rows": CAT3_LEFT}}},
             {"say": "The count stays at 13 shops, so each page is still searchable. But what about the lost photocopies?",
              "voice": "The count stays at thirteen shops, so each page is still searchable. But what about the lost photocopies?",
              "mark": ["mia"], "line": [6], "move": [[M_1, "req", 0], [M_2, "req", 0], [M_1, "back", 900, "back"], [M_2, "back", 900, "back"]],
              "set": {"n3": {"clerk": False}, "light": {"on": "yellow"}, "card": {"rows": CAT3_LEFT}},
              "notes": [["right", "count: 13", "mint"]]},
         ]},
        {"part": 3, "title": "The manager waits a minute, then makes photocopies",
         "chips": ["`delayed_timeout`: 1m", "Green after 60.3 to 61.2 s", "30 GB at 40 MB/s: about 13 min"],
         "show": BASE + ["light", "watch"],
         "set": {"card": {"rows": CAT3_LEFT}, "light": {"on": "yellow"}, "n3": {"clerk": False}, "watch": {"value": 0.1}},
         "links": HIDE_R,
         "code": {"title": "Defaults and health on the test Mac", "lines": cut("box3 box4",
             "\"delayed_timeout\" : \"1m\"",
             "\"max_bytes_per_sec\" : \"41943040b\"",
             "{\"status\":\"green\",\"number_of_nodes\":2,",
             "...\"unassigned_shards\":0}")},
         "beats": [
             {"say": "The manager, now at desk `os1`, waits one minute first. A desk that only restarts comes back with its copies.",
              "voice": "The manager, now at desk O S one, waits one minute first. A desk that only restarts comes back with its copies.",
              "mark": ["watch"], "line": [0], "set": {"watch": {"value": 0.5}}, "notes": [["top", "wait 1 minute", "plain"]]},
             {"say": "After the minute, each lost photocopy gets a desk that holds no copy of its volume.",
              "mark": ["card"], "set": {"watch": {"value": 0.5}, "card": {"rows": CAT3_GREEN}}},
             {"say": "The new copy pulls the segments from the primary, as a photocopier does. In the code, this is a peer recovery.",
              "mark": ["copier"], "add": ["copier"], "set": {"watch": {"value": 0.5}, "card": {"rows": CAT3_GREEN}},
              "notes": [["right", "a peer recovery", "sand"]]},
             {"say": "The default limit is 40 MB a second. At that rate, a 30 GB volume takes about 13 minutes.",
              "voice": "The default limit is forty megabytes a second. At that rate, a thirty gigabyte volume takes about thirteen minutes.",
              "mark": ["copier"], "line": [1], "set": {"watch": {"value": 0.5}, "card": {"rows": CAT3_GREEN}}},
             {"say": "In three runs, green came back on two desks. It took 60.3 to 61.2 seconds after the stop.",
              "voice": "In three runs, green came back on two desks. It took sixty point three to sixty-one point two seconds after the stop.",
              "mark": ["light"], "line": [2, 3],
              "set": {"watch": {"value": 0.6}, "card": {"rows": CAT3_GREEN}, "light": {"on": "green"}},
              "notes": [["top", "green: 60.3 to 61.2 s", "mint"]]},
         ]},
        {"part": 3, "title": "Red means each copy of one volume is gone",
         "chips": ["`nodeLeft` twice, then `nodeJoined`", "A primary with no node", "An empty node cannot help"],
         "show": BASE + ["light"], "set": {"card": {"rows": CAT0}, "light": {"on": "green"}}, "links": HIDE_R,
         "code": {"title": "SearchClusterTest.kt", "lines": cut("test",
             "c.createIndex(primaries = 3, replicas = 1)",
             "c.nodeLeft(\"os2\")",
             "c.nodeLeft(\"os3\")",
             "assertThat(c.primaryOf(1).node).isNull()",
             "assertThat(c.health()).isEqualTo(Health.RED)",
             "c.nodeJoined(\"os4\")")},
         "beats": [
             {"say": "Red needs each copy of one volume gone at once. Then some pages are gone from each search.",
              "mark": ["light"], "set": {"light": {"on": "red"}}, "notes": [["top", "red: a primary, no node", "danger"]]},
             {"say": "With one replica, that is two desks lost before a new photocopy is built. The lab test loses two nodes in a row.",
              "mark": ["n2", "n3"], "line": [0, 1, 2],
              "set": {"light": {"on": "red"}, "n2": {"clerk": False}, "n3": {"clerk": False}}},
             {"say": "The primary of volume 1 has no node, and the health is red.",
              "voice": "The primary of volume one has no node, and the health is red.",
              "mark": ["light"], "line": [3, 4],
              "set": {"light": {"on": "red"}, "n2": {"clerk": False}, "n3": {"clerk": False}}},
             {"say": "A new, empty desk cannot fix it. Only the old disk or a snapshot brings the volume back.",
              "mark": ["card"], "line": [5],
              "set": {"light": {"on": "red"}, "n2": {"clerk": False}, "n3": {"clerk": False}}},
             {"say": "Two replicas make it a failure of three desks, at the price of a third copy. So how big must each volume be?",
              "mark": ["n1"], "set": {"light": {"on": "red"}, "n2": {"clerk": False}, "n3": {"clerk": False}}},
         ]},
        # ================= part 5: size the shards
        {"part": 4, "title": "Choose the count of volumes from the size",
         "chips": ["10 to 50 GB a shard", "120 GB at 30 GB: 4 primaries", "Many primaries \"for growth\""],
         "callout": ["warn", "Rule", "Choose primaries from the expected size, at 10 to 50 GB a shard."],
         "show": BASE + ["watch"], "set": dict(START, watch={"value": 0.1}), "links": HIDE_R,
         "code": {"title": "Defaults on the test Mac", "lines": cut("box4",
             "\"number_of_shards\" : \"1\",",
             "\"number_of_replicas\" : \"1\"",
             "\"max_shards_per_node\" : \"1000\"")},
         "beats": [
             {"say": "Now you plan a new index: 120 GB of dispute notes. How many volumes does it need?",
              "voice": "Now you plan a new index: one hundred twenty gigabytes of dispute notes. How many volumes does it need?",
              "mark": ["card"], "notes": [["top", "120 GB of dispute notes", "plain"]]},
             {"say": "Keep each shard between 10 and 50 GB. At about 30 GB a shard, that is 4 primaries.",
              "voice": "Keep each shard between ten and fifty gigabytes. At about thirty gigabytes a shard, that is four primaries.",
              "mark": ["card"], "notes": [["top", "120 GB: 4 primaries", "mint"]]},
             {"say": "A big shard is slow to move. At 40 MB a second, a recovery of 200 GB takes over an hour.",
              "voice": "A big shard is slow to move. At forty megabytes a second, a recovery of two hundred gigabytes takes over an hour.",
              "mark": ["watch"], "set": {"watch": {"value": 0.95}}, "notes": [["right", "200 GB: over an hour", "danger"]]},
             {"say": "Many small shards cost more: each search pays one request for each shard. The test Mac showed a limit of 1,000 shards on each node.",
              "voice": "Many small shards cost more: each search pays one request for each shard. The test Mac showed a limit of one thousand shards on each node.",
              "mark": ["mia"], "line": [2], "move": ASK, "set": {"watch": {"value": 0.95}}},
             {"say": "An index with no settings got 1 primary and 1 replica. For logs, create one index for each day or week, and delete old ones whole.",
              "voice": "An index with no settings got one primary and one replica. For logs, create one index for each day or week, and delete old ones whole.",
              "mark": ["book"], "line": [0, 1], "add": ["book"], "set": {"watch": {"value": 0.95}}},
         ]},
        {"part": 4, "title": "Half the memory is heap, half page cache",
         "chips": ["`-Xms512m`, `vm.max_map_count: 262144`", "Watermarks 85%, 90%, 95%", "Security off in the lab only"],
         "show": BASE + ["book"], "set": START, "links": HIDE_R,
         "code": {"title": "Output of the last box", "lines": cut("box4",
             "heap size [512mb]...",
             "enforcing bootstrap checks",
             "262144",
             "\"refresh_interval\" : \"1s\"",
             "\"max_result_window\" : \"10000\",",
             "\"flood_stage\" : \"95%\",",
             "\"high\" : \"90%\", \"low\" : \"85%\"")},
         "beats": [
             {"say": "Each librarian needs memory too. The install docs advise half the RAM for the heap, with both values equal.",
              "mark": ["n1"], "line": [0], "notes": [["left", "lab heap: 512mb", "plain"]]},
             {"say": "The other half is not wasted. Lucene reads segment files through memory maps, so the page cache holds the busy segments.",
              "mark": ["book"]},
             {"say": "The docs require a map count of at least 262,144. Keep the heap out of swap.",
              "voice": "The docs require a map count of at least two hundred sixty-two thousand one hundred forty-four. Keep the heap out of swap.",
              "mark": ["n1"], "line": [2]},
             {"say": "Disk watermarks at 85, 90 and 95 percent stop new shards, move shards away, then make indexes read-only.",
              "voice": "Disk watermarks at eighty-five, ninety and ninety-five percent stop new shards, move shards away, then make indexes read-only.",
              "mark": ["n3"], "line": [5, 6]},
             {"say": "A node on a real address runs bootstrap checks, and it fails to start if one fails. The lab turns security off, so a real cluster needs TLS and users.",
              "voice": "A node on a real address runs bootstrap checks, and it fails to start if one fails. The lab turns security off, so a real cluster needs T L S and users.",
              "mark": ["n2"], "line": [1], "notes": [["right", "a real cluster: TLS, users", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, curl and Gradle", "1 of 10 tests passes, then 10", "About 3 GB of Docker memory"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text box0 box3 box4 task",
             "docker compose -f env/opensearch-cluster.yml up -d --wait",
             "sh env/opensearch-cluster/nosql-18-merchants.sh",
             "{\"status\":\"green\"}",
             "curl -s 'localhost:9200/_cat/shards/merchants?v...",
             "curl -s 'localhost:9200/_cluster/health?...",
             "./gradlew :nosql:test --tests 'sfz.shard.l09.*'",
             "labs/nosql/src/main/kotlin/sfz/shard/l09/SearchCluster.kt",
             "./gradlew :nosql:test --tests 'sfz.shard.l09.*'",
             "docker compose -f env/opensearch-cluster.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, start the three nodes with Docker Compose.",
              "line": [0]},
             {"say": "On the test Mac, the start took 21 seconds and needed about 3 GB of Docker memory. Then the script loads the merchants index.",
              "voice": "On the test Mac, the start took twenty-one seconds and needed about three gigabytes of Docker memory. Then the script loads the merchants index.",
              "line": [1, 2]},
             {"say": "Read the shard table and the health with curl. Then stop a node, and read them again.",
              "line": [3, 4]},
             {"say": "Run the lab tests with Gradle, with no Docker. On the test Mac, 1 test passed and 9 failed at first.",
              "voice": "Run the lab tests with Gradle, with no Docker. On the test Mac, one test passed and nine failed at first.",
              "line": [5]},
             {"say": "Write `shardFor`, `health`, `allocate`, `nodeLeft` and `search` in `SearchCluster.kt`. Then all 10 tests pass.",
              "voice": "Write shard for, health, allocate, node left and search in search cluster dot K T. Then all ten tests pass.",
              "line": [6, 7]},
             {"say": "Last, stop the cluster and delete its data.",
              "line": [8]},
         ]},
        {"part": 4, "title": "Back at the front desk, three volumes answer",
         "chips": ["`number_of_shards`, `number_of_replicas`", "Yellow, then green, alone", "Too many small shards"],
         "show": BASE + ["book", "light"], "set": dict(START, light={"on": "green"}),
         "code": {"title": "In your code and your cluster", "lines": cut("text box0 box3",
             "number_of_shards: 3",
             "number_of_replicas: 1",
             "...localhost:9200/_cat/shards/merchants?v...",
             "...localhost:9200/_cluster/health?...")},
         "beats": [
             {"say": "The next day, a librarian goes home again. The light turns yellow, then green, and Mia never notices.",
              "mark": ["light"], "set": {"light": {"on": "green"}}, "notes": [["top", "yellow, then green", "mint"]]},
             {"say": "Back at the front desk, Mia asks about bicycles, and the three volumes answer together.",
              "mark": ["mia"], "move": ASK, "notes": [["top", "three volumes answer", "mint"]]},
             {"say": "One hash picks the volume of each shop. Each question goes to each volume, and a photocopy waits at another desk.",
              "mark": ["book"]},
             {"say": "In your code, look for the number of shards where you create an index. Did someone choose it from the size you expect?",
              "mark": ["card"], "line": [0, 1], "notes": [["right", "shards: from the size", "sand"]]},
             {"say": "When a search is slow or the light is yellow, read the shard table and the health first.",
              "mark": ["light"], "line": [2, 3]},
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
                if w.lower() not in {"nothing", "thing", "string", "setting", "routing", "ranking"}:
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
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/shard-09.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
