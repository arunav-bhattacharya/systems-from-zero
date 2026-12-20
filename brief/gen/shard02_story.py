#!/usr/bin/env python3
"""The story video of shard-02, "Partitioning: consistent hashing and hot keys": writes content/story/shard-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/shard02_stage.py): the same office floor with
the big clock face, the same people (Nina and Omar) and the same objects, and it plays alone.

The plan:
- The place: your payments cluster as a big clock face on the office floor (the clock face = the hash ring). Each node puts coloured flags on the rim, and each key walks clockwise to the next flag.
- The people: Nina, who runs the cluster, and Omar, who opens the desk of a new node, node-E.
- The stake: with hash mod N, a new node moves most keys; with one flag for each of six nodes, node-E owns 44.0% of the clock and node-C 1.6%, so one machine stores and answers almost half of everything. On Black Friday, one shop sends a fifth of all payments to one key.
- Steps 1 to 4 (part 1): the clock and the walk (ownerOf, the wrap, "consistent" is not consistent data); one flag each gives 44.0%; random flags (16: 24.3%, worse than 4: 23.4%); virtual nodes, 64: 18.6%, 256: 17.4% (addNode, RingBalanceDemo).
- Steps 5 to 8 (part 2): Omar adds node-E to four nodes and 100,000 keys: hash mod S moves 80,221; one flag moves 43,894, all from node-D; 16 flags move 17,842 from A, B and D; a node that leaves; rendezvous 19,897 and jump hash 19,792 with their costs; copies and the preference list (preferenceList).
- Steps 9 to 11 (part 3): Cassandra 5.0.9: Murmur3, num_tokens 16, the allocator, 256 before 3.0; fewer tokens for repair and failures (2 * (RF - 1), 33.3% unreadable); the real ring of the lab cluster: 48 tokens, the token of A-1001, the walk .4, .3, skip, skip, .2, nodetool getendpoints, racks.
- Steps 12 to 16 (part 4): Black Friday, M-0042 4,000 writes a second on one key, 1,000 a partition, about 3,000 throttled; more flags do not help (6,777 against 2,489 to 2,906); count each key in each second (HotKeyDetector, Contributor Insights, nodetool toppartitions); write sharding with a calculated suffix, busiest 454; the scatter-gather read (a sequence diagram).
- Step 17: how to do it on your own computer. Step 18: the return.
- The first fix that fails: more flags at random (16 random flags give 24.3%, more than 4). For the busy key, more nodes or more flags: the key is one point on the clock.
- The turn: many flags, or flags placed on purpose (Cassandra), so each node owns many short gaps and a new node takes keys from many nodes; for a busy key, a count for each key and a split into ten calculated keys.
- The real thing: HashRing.kt (position, ownerOf, addNode, preferenceList), the output of RingBalanceDemo, RingJoinDemo and HotKeyDemo, cassandra.yaml, nodetool ring and getendpoints, HotKeys.kt (record, hotKeys, shardKey), in code panels.
- The cost or the limit: a move copies data while the old nodes serve; more tokens mean more repair work and more data lost when two nodes fail; rendezvous hashes each node on each lookup, jump hash only adds or removes the last bucket; a split key turns one read into ten.
- The return: the next Black Friday, the clock stays even and no key is over the limit. In your code, look for the key that gets a fifth of the requests, and read the Owns column of nodetool status.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from shard02_stage import STAGE, ONE_EACH, EVEN, FOUR, CASS, spread, N_C, C_O   # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = ROOT / "brief/gen/runs/shard-02"
LESSON = json.loads((ROOT / "content/lessons/shard-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "ring": (LAB / "solution/kotlin/sfz/shard/l02/HashRing.kt").read_text(),
    "hot": (LAB / "solution/kotlin/sfz/shard/l02/HotKeys.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs",
}
for f in RUN.glob("*.txt"):    # the measured runs of the lab tests on the test Mac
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


BASE = ["clock", "nina"]
HIDE_O = {C_O: "hide"}
SIXTEEN = spread("ABCDE", 4, 11)
RAND16 = spread("ABCDEF", 4, 7)

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: Nina's tally card of requests per key in one second (the hot key counter), in the place of the gauge
things["card"] = {"kind": "NoteCard", "at": [10, 0], "phone": None, "name": "Count per key",
                  "opts": {"title": "one second", "rows": ["M-0042: 4000", "limit: 1000"]}}

SEQ_SG = seq(["Payment code", "MERCH#M-0042#0", "MERCH#M-0042#1", "MERCH#M-0042#9"], [
    {"from": "Payment code", "to": "MERCH#M-0042#0", "label": "failed since 09:00?"},
    {"from": "MERCH#M-0042#0", "to": "Payment code", "label": "its rows", "kind": "reply"},
    {"from": "Payment code", "to": "MERCH#M-0042#1", "label": "failed since 09:00?"},
    {"from": "MERCH#M-0042#1", "to": "Payment code", "label": "its rows", "kind": "reply"},
    {"from": "Payment code", "to": "MERCH#M-0042#9", "label": "... and #9"},
    {"from": "MERCH#M-0042#9", "to": "Payment code", "label": "its rows", "kind": "reply"},
    {"from": "Payment code", "to": "Payment code", "label": "merge"},
], label="A scatter-gather read: one query for each of the ten keys, then the code merges the answers")

STORY = {
    "slug": "shard-02", "lesson": "shard-02", "section": 0,
    "title": "A clock face of flags: consistent hashing and hot keys",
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
        # ================= part 1: a ring with many tokens per node
        {"part": 0, "title": "Your cluster is a clock face with flags",
         "chips": ["A ring of hash values", "Each key walks clockwise", "`hash mod N` moves most keys"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": ONE_EACH}, "gauge": {"value": 0.3}}, "links": HIDE_O,
         "beats": [
             {"say": "Nina runs the payments cluster of your company. Six nodes store the payments, and each payment key must live on one node.",
              "mark": ["nina"], "notes": [["top", "six nodes store payments", "plain"]]},
             {"say": "The old plan was hash mod N. But when N changes, most keys move to a new node.",
              "voice": "The old plan was hash modulo N. But when N changes, most keys move to a new node.",
              "mark": ["clock"], "notes": [["top", "hash mod N: keys move", "danger"]]},
             {"say": "So Nina draws a big clock face on the floor. Each node puts a flag of its own colour on the rim.",
              "mark": ["clock"], "notes": [["top", "a flag: a token", "sand"]]},
             {"say": "In the code, the clock face is the hash ring, and a flag is a token. This idea comes from Dynamo, the Amazon design of 2007.",
              "voice": "In the code, the clock face is the hash ring, and a flag is a token. This idea comes from Dynamo, the Amazon design of two thousand seven.",
              "mark": ["clock"], "notes": [["top", "clock face: the hash ring", "sand"]]},
         ]},
        {"part": 0, "title": "A key walks clockwise to the next flag",
         "chips": ["`ownerOf(key)`", "First token at or after the key", "Past the top, wrap"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": ONE_EACH}, "gauge": {"value": 0.3}}, "links": HIDE_O,
         "code": {"title": "HashRing.kt", "lines": cut("ring",
             "fun position(text: String): Long =",
             "  ByteBuffer.wrap(MessageDigest",
             "    .getInstance(\"MD5\")...",
             "private val tokens = TreeMap<Long, String>()",
             "fun ownerOf(key: String): String {",
             "  return (tokens.ceilingEntry(position(key))",
             "    ?: tokens.firstEntry()).value",
             "}")},
         "beats": [
             {"say": "Each key sits at the hash of the key. The lab uses the first eight bytes of M D five.",
              "voice": "Each key sits at the hash of the key. The lab uses the first eight bytes of M D five.",
              "mark": ["clock"], "line": [0, 1, 2], "set": {"clock": {"marks": ONE_EACH, "key": 6.5}},
              "move": [[N_C, "req", 0]]},
             {"say": "The key walks clockwise to the first flag at or after it. That node owns the key.",
              "mark": ["clock"], "line": [4, 5], "set": {"clock": {"marks": ONE_EACH, "key": 6.5, "walk": [6.5, 8.4]}},
              "notes": [["top", "next flag clockwise owns it", "plain"]]},
             {"say": "Past the top of the clock, the walk wraps to the first flag. In the code, a tree map finds the next token in one lookup.",
              "mark": ["clock"], "line": [3, 6], "set": {"clock": {"marks": ONE_EACH, "key": 11.2, "walk": [11.2, 0.6]}},
              "notes": [["top", "past the top: wrap", "plain"]]},
             {"say": "So a node owns the gap before its flag. A new flag takes only one gap, and no other key moves.",
              "mark": ["clock"], "set": {"clock": {"marks": ONE_EACH, "gap": [0.6, 2.0, "B"]}}},
             {"say": "That is consistent hashing: most keys stay when the nodes change. It has nothing to do with consistent data.",
              "mark": ["clock"], "notes": [["top", "most keys stay", "mint"]]},
         ]},
        {"part": 0, "title": "One flag each: one node owns 44%",
         "chips": ["Six nodes, one token each", "Fair share: 16.7%", "`node-E` owns 44.0%"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": ONE_EACH}, "gauge": {"value": 0.3}}, "links": HIDE_O,
         "code": {"title": "Output of RingBalanceDemo", "lines": cut("box1",
             "one token per node:",
             "  node-A owns  13.6%",
             "  node-B owns  26.1%",
             "  node-C owns   1.6%",
             "  node-D owns   7.9%",
             "  node-E owns  44.0%",
             "  node-F owns   6.8%")},
         "beats": [
             {"say": "Each of the six nodes puts one flag on the clock. A fair share is one sixth, sixteen point seven percent.",
              "mark": ["clock"], "notes": [["top", "fair share: 16.7%", "plain"]]},
             {"say": "Make a guess: how big is the biggest gap?",
              "mark": ["clock"]},
             {"say": "On the test Mac, node E owned forty-four percent of the clock. Node C owned one point six percent.",
              "mark": ["gauge"], "line": [3, 5],
              "set": {"clock": {"marks": ONE_EACH, "gap": [3.1, 8.4, "E"]}, "gauge": {"value": 0.95}},
              "notes": [["top", "node-E 44.0%, node-C 1.6%", "danger"]]},
             {"say": "Six random points on a circle leave some long gaps. Node E stores almost half the payments, and it answers almost half the requests.",
              "mark": ["gauge"], "set": {"clock": {"marks": ONE_EACH, "gap": [3.1, 8.4, "E"]}, "gauge": {"value": 0.95}}},
         ]},
        {"part": 0, "title": "Many flags each bring every node near fair",
         "chips": ["Virtual nodes: `node-A#0` ...", "256 tokens: 17.4%", "16 random tokens: 24.3%"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": RAND16}, "gauge": {"value": 0.6}}, "links": HIDE_O,
         "code": {"title": "HashRing.kt; tokens, smallest, largest", "lines": cut("ring box1",
             "fun addNode(node: String) {",
             "  for (i in 0 until tokensPerNode)",
             "    tokens[position(\"$node#$i\")] = node",
             "}",
             "  4            12.8%           23.4%",
             " 16             9.3%           24.3%",
             " 64            15.2%           18.6%",
             "256            16.1%           17.4%...")},
         "beats": [
             {"say": "Nina tries a first fix: more flags for each node, at random places. Each node puts sixteen flags on the clock.",
              "mark": ["nina"], "line": [0, 1, 2], "notes": [["top", "16 random flags each", "plain"]]},
             {"say": "One node still owned twenty-four point three percent. With four flags, the top share was twenty-three point four percent.",
              "mark": ["gauge"], "line": [4, 5], "notes": [["top", "16: 24.3%; 4: 23.4%", "danger"]]},
             {"say": "So a few random flags are noisy. More flags help: sixty-four gave eighteen point six percent.",
              "mark": ["clock"], "line": [6], "set": {"clock": {"marks": EVEN}, "gauge": {"value": 0.35}}},
             {"say": "With two hundred fifty-six flags each, the top share fell to seventeen point four percent, near fair.",
              "mark": ["gauge"], "line": [7], "set": {"clock": {"marks": EVEN}, "gauge": {"value": 0.3}},
              "notes": [["top", "256 flags: 17.4%", "mint"]]},
             {"say": "In the code, each extra flag is a virtual node, at the hash of the node name and a number. A bigger machine gets more flags.",
              "mark": ["clock"], "line": [2], "set": {"clock": {"marks": EVEN}, "gauge": {"value": 0.3}},
              "notes": [["top", "a flag: a virtual node", "sand"]]},
         ]},
        # ================= part 2: a join takes keys from token neighbours
        {"part": 1, "title": "Omar opens node-E, and hash mod S moves 80%",
         "chips": ["100,000 keys, 4 nodes, then 5", "`modOwner`: 80,221 keys move", "A move copies data"],
         "show": BASE + ["omar"], "set": {"clock": {"marks": FOUR}}, "links": {N_C: "hide"},
         "code": {"title": "RingJoinDemo.kt and its output", "lines": cut("box2",
             "fun modOwner(key: String,",
             "  nodes: List<String>) =",
             "  nodes[Math.floorMod(position(key),",
             "    nodes.size.toLong()).toInt()]",
             "hash mod S, 4 -> 5 nodes: 80,221 of...",
             "  ...100,000 keys move")},
         "beats": [
             {"say": "In a smaller test, four nodes hold one hundred thousand payment keys. Then Omar opens the desk of a fifth node, node E.",
              "mark": ["omar"], "notes": [["top", "100,000 keys, then node-E", "plain"]]},
             {"say": "A move is not free. The old owners copy each moved key to node E, and they still serve payments.",
              "mark": ["omar"], "move": [[C_O, "write", 0]], "notes": [["right", "a move copies data", "plain"]]},
             {"say": "First, the old plan. Make a guess: how many keys move with hash modulo S?",
              "mark": ["clock"], "line": [0, 1, 2, 3]},
             {"say": "Eighty thousand two hundred twenty-one keys moved, and they shuffled among all five nodes.",
              "mark": ["clock"], "line": [4, 5], "notes": [["top", "hash mod S: 80,221 move", "danger"]]},
         ]},
        {"part": 1, "title": "Sixteen flags spread the join over three nodes",
         "chips": ["Ring, 1 token: 43,894 keys", "Ring, 16 tokens: 17,842 keys", "1 token: one node gives all"],
         "show": BASE + ["omar"], "set": {"clock": {"marks": FOUR}}, "links": {N_C: "hide"},
         "code": {"title": "Output of RingJoinDemo", "lines": cut("box2",
             "ring,  1 token(s) per node: 43,894 keys...",
             "  ...given up by {node-D=43894}",
             "ring, 16 token(s) per node: 17,842 keys...",
             "  ...{node-A=6997, node-B=5576, node-D=5269}")},
         "beats": [
             {"say": "Now the clock with one flag for each node. Node E puts its flag inside the long gap of node D.",
              "mark": ["clock"], "set": {"clock": {"marks": FOUR + [[8.0, "E"]], "gap": [5.5, 8.0, "E"]}}},
             {"say": "Forty-three thousand eight hundred ninety-four keys moved, and node D gave all of them.",
              "mark": ["omar"], "line": [0, 1], "set": {"clock": {"marks": FOUR + [[8.0, "E"]], "gap": [5.5, 8.0, "E"]}},
              "move": [[C_O, "write", 0]], "notes": [["top", "1 flag: 43,894, all node-D", "danger"]]},
             {"say": "Then sixteen flags for each node. Only seventeen thousand eight hundred forty-two keys moved, all to node E.",
              "mark": ["clock"], "line": [2], "set": {"clock": {"marks": SIXTEEN}}},
             {"say": "Nodes A, B and D gave them at the same time, so three machines shared the copy work.",
              "mark": ["omar"], "line": [3], "set": {"clock": {"marks": SIXTEEN}},
              "move": [[C_O, "write", 0], [C_O, "write", 350], [C_O, "write", 700]],
              "notes": [["top", "17,842 from A, B, D", "mint"]]},
             {"say": "A node that leaves runs the same film backwards. Each of its gaps falls to the next flag clockwise.",
              "mark": ["clock"], "set": {"clock": {"marks": SIXTEEN}}},
         ]},
        {"part": 1, "title": "Rendezvous and jump hash move one key in five",
         "chips": ["Rendezvous: 19,897 keys", "Jump hash: 19,792 keys", "One hash for each node"],
         "show": BASE + ["omar"], "set": {"clock": {"marks": SIXTEEN}}, "links": {N_C: "hide"},
         "code": {"title": "RingJoinDemo.kt and its output", "lines": cut("box2",
             "fun rendezvous(key: String,",
             "  nodes: List<String>): String =",
             "  nodes.maxBy { position(\"$key|$it\") }",
             "jump hash:               19,792 keys move",
             "rendezvous:              19,897 keys move")},
         "beats": [
             {"say": "Two designs need no clock. Rendezvous hashing gives each node a score for each key, and the highest score wins.",
              "voice": "Two designs need no clock. Rendezvous hashing gives each node a score for each key, and the highest score wins.",
              "mark": ["omar"], "dim": ["clock"], "line": [0, 1, 2]},
             {"say": "It moved nineteen thousand eight hundred ninety-seven keys, about five thousand from each old node. The price is one hash for each node on each lookup.",
              "mark": ["omar"], "dim": ["clock"], "line": [4], "move": [[C_O, "write", 0], [C_O, "write", 300]]},
             {"say": "Jump consistent hash turns a key into a bucket number with a short loop and no table. It moved nineteen thousand seven hundred ninety-two keys.",
              "mark": ["omar"], "dim": ["clock"], "line": [3]},
             {"say": "Its limit: you can only add or remove the last bucket.",
              "mark": ["omar"], "dim": ["clock"], "notes": [["right", "jump: only the last bucket", "danger"]]},
         ]},
        {"part": 1, "title": "Copies walk on to the next different node",
         "chips": ["`preferenceList(key, n)`", "Skip a node already listed", "Two copies on one machine die together"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": SIXTEEN}, "gauge": {"value": 0.3}}, "links": HIDE_O,
         "code": {"title": "HashRing.kt", "lines": cut("ring",
             "val want = minOf(n, nodes.size)",
             "val clockwise =",
             "  tokens.tailMap(position(key), true)",
             "  .values.asSequence() +",
             "  tokens.values.asSequence()",
             "for (node in clockwise) {",
             "  result += node",
             "  if (result.size == want) break")},
         "beats": [
             {"say": "Each payment needs three copies, on the first three nodes that the key meets clockwise.",
              "mark": ["clock"], "set": {"clock": {"marks": SIXTEEN, "key": 1.0, "walk": [1.0, 3.0]}},
              "move": [[N_C, "req", 0]]},
             {"say": "With many flags, the next flag often belongs to a node that is already on the list. Two copies on one machine die together.",
              "mark": ["clock"], "set": {"clock": {"marks": SIXTEEN, "key": 1.0, "walk": [1.0, 3.0]}},
              "notes": [["top", "same node twice: one copy", "danger"]]},
             {"say": "So the walk skips each node that is already on the list, and it wraps past the top one time.",
              "mark": ["clock"], "line": [1, 2, 3, 4, 5], "set": {"clock": {"marks": SIXTEEN, "key": 1.0, "walk": [1.0, 3.0]}}},
             {"say": "Dynamo calls the result the preference list. In the lab, a linked hash set ignores a node that it holds already.",
              "mark": ["clock"], "line": [0, 6, 7], "notes": [["top", "the preference list", "mint"]]},
             {"say": "So which nodes does a real database pick?",
              "mark": ["nina"]},
         ]},
        # ================= part 3: Cassandra, Murmur3 and 16 tokens
        {"part": 2, "title": "Cassandra uses sixteen flags, placed on purpose",
         "chips": ["`num_tokens: 16`", "Murmur3 and an allocator", "Random tokens needed 256"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": CASS}, "gauge": {"value": 0.3}}, "links": HIDE_O,
         "code": {"title": "cassandra.yaml in cassandra:5.0.9", "lines": cut("text",
             "partitioner:",
             "  ...dht.Murmur3Partitioner",
             "num_tokens: 16",
             "allocate_tokens_for_local_replication_...",
             "  ...factor: 3")},
         "beats": [
             {"say": "Nina starts a real Cassandra cluster with three nodes. Cassandra puts each key on a clock of sixty-four bit tokens.",
              "mark": ["nina"], "notes": [["top", "three nodes: .2, .3, .4", "plain"]]},
             {"say": "Its hash is Murmur3, a fast hash that spreads keys. The file cassandra dot yaml gives each node sixteen tokens.",
              "voice": "Its hash is Murmur three, a fast hash that spreads keys. The file Cassandra dot yaml gives each node sixteen tokens.",
              "mark": ["clock"], "line": [0, 1, 2], "notes": [["top", "num_tokens: 16", "plain"]]},
             {"say": "Before release three point zero, tokens were random, so the default was two hundred fifty-six flags.",
              "mark": ["clock"]},
             {"say": "Now an allocator places the flags of a new node on purpose. With it, sixteen flags give an even clock.",
              "mark": ["clock"], "line": [3, 4], "notes": [["top", "flags placed on purpose", "mint"]]},
         ]},
        {"part": 2, "title": "Fewer flags mean less repair and safer failures",
         "chips": ["Up to `2 * (RF - 1)` neighbours", "1 token: all data readable", "3 tokens: 33.3% unreadable"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": CASS}, "gauge": {"value": 0.3}}, "links": HIDE_O,
         "beats": [
             {"say": "Why fewer flags? Each token adds neighbours, and repair work grows with the tokens.",
              "mark": ["clock"]},
             {"say": "The docs say: up to two times R F minus one neighbours for each token. R F, the replication factor, is the number of copies.",
              "voice": "The docs say: up to two times R F minus one neighbours for each token. R F, the replication factor, is the number of copies.",
              "mark": ["clock"], "notes": [["top", "neighbours: 2 x (RF-1)", "plain"]]},
             {"say": "The Last Pickle stopped two of six nodes, with three copies and quorum reads.",
              "mark": ["gauge"], "dim": ["nina"]},
             {"say": "With one token for each node, all data stayed readable. With three tokens, thirty-three point three percent was not readable.",
              "mark": ["gauge"], "set": {"gauge": {"value": 0.7}}, "notes": [["top", "3 tokens: 33.3% unreadable", "danger"]]},
             {"say": "With many gaps for each node, nearly each pair of nodes shares some gap. So any two failures leave some rows with one copy.",
              "mark": ["clock"]},
         ]},
        {"part": 2, "title": "The real ring keeps .4, .3, then .2",
         "chips": ["`nodetool ring`, `getendpoints`", "48 tokens, 16 for each node", "Your tokens differ"],
         "callout": ["insight", "Rule", "Walk clockwise, and keep only nodes that are not on the list yet."],
         "flat": {"code": {"title": "Output of the Cassandra box on the test Mac", "lines": cut("box3",
             " account_id | system.token(account_id)",
             "     A-1001 |     -4994511478997274402",
             "$ nodetool ring      (the lines after the token of A-1001)",
             "172.22.0.4  ...  -4740732655297478488",
             "172.22.0.3  ...  -4450706929153599254",
             "172.22.0.3  ...  -4024420427872469864",
             "172.22.0.4  ...  -3593408946941801780",
             "172.22.0.2  ...  -3326691513446041243",
             "$ nodetool getendpoints payments balances A-1001",
             "172.22.0.4",
             "172.22.0.3",
             "172.22.0.2")}},
         "beats": [
             {"say": "On the test Mac, nodetool ring listed forty-eight tokens, sixteen for each node.",
              "voice": "On the test Mac, node tool ring listed forty-eight tokens, sixteen for each node.",
              "line": [2]},
             {"say": "The token function gave key A one zero zero one its token. The token depends only on the key, so each cluster computes the same one.",
              "line": [0, 1]},
             {"say": "Clockwise, the next tokens belong to dot four, dot three, dot three, dot four and dot two.",
              "line": [3, 4, 5, 6, 7]},
             {"say": "The walk keeps dot four and dot three, skips the two repeats, and ends on dot two.",
              "line": [3, 4, 7]},
             {"say": "Node tool get endpoints printed the same three nodes, in the same order. With racks, Cassandra also puts the copies on different racks.",
              "line": [8, 9, 10, 11]},
         ]},
        # ================= part 4: the ring spreads keys, not requests
        {"part": 3, "title": "On Black Friday, one shop is one key",
         "chips": ["`M-0042`: 4,000 writes a second", "A partition: 1,000 write units", "About 3,000 throttled"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": True}, "gauge": {"value": 0.5}},
         "links": HIDE_O,
         "beats": [
             {"say": "Now Black Friday comes. Shop M zero zero four two takes four thousand payments a second, a fifth of all.",
              "mark": ["clock"], "move": [[N_C, "req", 0], [N_C, "req", 250], [N_C, "req", 500]],
              "notes": [["top", "M-0042: 4,000 a second", "danger"]]},
             {"say": "An index by shop has the shop id as its partition key. So all four thousand writes have one key, at one place on the clock.",
              "mark": ["clock"], "notes": [["top", "one key: one place", "plain"]]},
             {"say": "In DynamoDB, a partition takes at most one thousand write units a second. One write unit is one write of up to one kilobyte.",
              "voice": "In Dynamo D B, a partition takes at most one thousand write units a second. One write unit is one write of up to one kilobyte.",
              "mark": ["gauge"], "set": {"gauge": {"value": 0.95}}, "notes": [["top", "1,000 write units a second", "plain"]]},
             {"say": "So about three thousand of the four thousand writes a second are throttled, whatever the capacity of the table.",
              "mark": ["gauge"], "set": {"gauge": {"value": 0.95}}, "notes": [["top", "about 3,000 throttled", "danger"]]},
         ]},
        {"part": 3, "title": "More flags cannot split one busy key",
         "chips": ["6 nodes, 256 tokens each", "Its node: 6,777 writes", "Others: 2,489 to 2,906"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": True}, "gauge": {"value": 0.95}},
         "links": HIDE_O,
         "code": {"title": "Output of HotKeyDemo", "lines": cut("box4",
             "partition key MERCH#<merchant>:",
             "writes per node: {node-1=2553, node-2=2778,",
             "  node-3=6777, node-4=2489, node-5=2906,...",
             "  node-6=2497}",
             "busiest key: MERCH#M-0042 with 4000 writes")},
         "beats": [
             {"say": "Nina tries the usual fix: more flags. The demo uses six nodes with two hundred fifty-six flags each, an even clock.",
              "mark": ["nina"]},
             {"say": "It sends one second of Black Friday: twenty thousand payments over two thousand shops. Make a guess: how even are the nodes?",
              "mark": ["clock"], "move": [[N_C, "req", 0], [N_C, "req", 300]]},
             {"say": "The busy key got four thousand writes, and its node got six thousand seven hundred seventy-seven. The others got about two and a half to three thousand.",
              "mark": ["gauge"], "line": [1, 2, 3, 4], "notes": [["top", "its node 6,777", "danger"]]},
             {"say": "A gap on the clock counts places, not visits. Tokens balance the keys, and one busy key is still one key.",
              "mark": ["clock"], "notes": [["top", "keys, not requests", "sand"]]},
         ]},
        {"part": 3, "title": "First, count each key in each second",
         "chips": ["`HotKeyDetector.record`", "Over 1,000 in one second: hot", "Contributor Insights, `toppartitions`"],
         "show": BASE + ["card"], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": True}}, "links": HIDE_O,
         "code": {"title": "HotKeys.kt", "lines": cut("hot",
             "fun record(key: String, atMillis: Long) {",
             "  val second = Math.floorDiv(atMillis,",
             "    1000L)",
             "  counts.getOrPut(second) { HashMap() }",
             "    .merge(key, 1, Int::plus)",
             "fun hotKeys(): Map<String, Int> {",
             "  return busiest.filterValues {",
             "    it > limitPerSecond }")},
         "beats": [
             {"say": "So first, Nina finds the busy keys. She counts the requests of each key in each second on a card.",
              "mark": ["card"], "line": [0, 1, 2], "move": [[N_C, "req", 0]]},
             {"say": "In the code, the card is a map from each second to a count for each key.",
              "mark": ["card"], "line": [3, 4], "notes": [["right", "card: count per key", "sand"]]},
             {"say": "A key is hot when it gets more than the limit of one partition in any one second.",
              "mark": ["card"], "line": [5, 6, 7], "set": {"card": {"mark": "bad"}}, "notes": [["right", "M-0042: over 1,000", "danger"]]},
             {"say": "In production, DynamoDB has CloudWatch Contributor Insights, and Cassandra has nodetool toppartitions.",
              "voice": "In production, Dynamo D B has CloudWatch Contributor Insights, and Cassandra has node tool top partitions.",
              "mark": ["card"]},
         ]},
        {"part": 3, "title": "Ten calculated suffixes cut the busy key to 454",
         "chips": ["`MERCH#M-0042#0` to `#9`", "`hash(paymentId) mod 10`", "Busiest key: 454 writes"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": True}, "gauge": {"value": 0.95}},
         "links": HIDE_O,
         "code": {"title": "HotKeys.kt and HotKeyDemo", "lines": cut("hot box4",
             "fun shardKey(merchantId: String,",
             "  paymentId: String, shards: Int): String {",
             "  val shard = Math.floorMod(",
             "    HashRing.position(paymentId),",
             "    shards.toLong())",
             "  return \"${merchantKey(merchantId)}#$shard\"",
             "...MERCH#<merchant>#<shard of 10>:",
             "busiest key: MERCH#M-0042#5 with 454 writes")},
         "beats": [
             {"say": "Then Nina splits the busy key into ten keys, M zero zero four two hash zero to hash nine. That is write sharding.",
              "mark": ["clock"], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": False}}, "notes": [["top", "one key into ten", "plain"]]},
             {"say": "A random suffix spreads well, but a reader cannot find one payment again.",
              "mark": ["clock"], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": False}}},
             {"say": "So the suffix is calculated: the hash of the payment id, modulo ten. Each reader can compute it again.",
              "mark": ["clock"], "line": [2, 3, 4, 5], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": False}}},
             {"say": "In the demo, the busiest of the ten keys got four hundred fifty-four writes, under the limit.",
              "mark": ["gauge"], "line": [6, 7], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": False}, "gauge": {"value": 0.35}},
              "notes": [["top", "busiest key: 454", "mint"]]},
             {"say": "The nodes were still not equal in one second: one node got four thousand eight hundred seventy-six. Ten keys are few places on a clock.",
              "mark": ["gauge"], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": False}, "gauge": {"value": 0.5}}},
         ]},
        {"part": 3, "title": "The price moves to the reads",
         "chips": ["Ten queries, one merge", "A scatter-gather read", "Split only the busy keys"],
         "flat": {"svg": SEQ_SG},
         "beats": [
             {"say": "Now a reader asks for the failed payments of the shop since nine o'clock. One key became ten keys.",
              "voice": "Now a reader asks for the failed payments of the shop since nine in the morning. One key became ten keys.",
              "n": 0},
             {"say": "So the payment code asks key zero, and key zero sends its rows.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then it asks key one, and each key up to key nine. That is ten queries in place of one.",
              "n": 6, "hi": ["m2", "m3", "m4", "m5"]},
             {"say": "Last, your code merges the ten answers. That is a scatter-gather read.",
              "n": 7, "hi": ["m6"]},
             {"say": "So split only the keys that your counts say are busy.",
              "n": 7, "hi": ["p:Payment code"]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker for the lab", "12 of 13 tests fail, then 13 pass", "The cluster needs 3 GB"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box3 box4 run_stubTest run_solutionTest",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.shard.l02.*'",
             "13 tests completed, 12 failed",
             "labs/nosql/src/main/kotlin/sfz/shard/l02/HashRing.kt",
             "labs/nosql/src/main/kotlin/sfz/shard/l02/HotKeys.kt",
             "./gradlew :nosql:solutionTest --tests 'sfz.shard.l02.*'",
             "...HashRingTest\" tests=\"8\" skipped=\"0\" failures=\"0\"",
             "...HotKeysTest\" tests=\"5\" skipped=\"0\" failures=\"0\"",
             "./gradlew :nosql:demo -Pmain=sfz.shard.l02.demo.HotKeyDemoKt",
             "busiest key: MERCH#M-0042#5 with 454 writes",
             "docker compose -f env/cassandra-cluster.yml up -d --wait",
             "docker compose -f env/cassandra-cluster.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, twelve of thirteen tests failed at first. The test of hash modulo S passed, because its code is given.",
              "line": [2]},
             {"say": "Write add node, owner of and preference list in hash ring dot K T. Then write the counter and the shard key in hot keys dot K T.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all thirteen tests passed.",
              "line": [5, 6, 7]},
             {"say": "Run the hot key demo, and read the busiest key. For the real ring, start the three Cassandra nodes with Docker, and stop them after.",
              "line": [8, 9, 10, 11]},
         ]},
        {"part": 3, "title": "Next Black Friday, the clock stays even",
         "chips": ["Many tokens, placed on purpose", "A count for each key", "One key over 1,000 a second"],
         "show": BASE + ["gauge"], "set": {"clock": {"marks": EVEN}, "gauge": {"value": 0.35}}, "links": HIDE_O,
         "code": {"title": "nodetool status: load, tokens, owns", "lines": cut("box3",
             "172.22.0.2  95.88 KiB   16      100.0%",
             "172.22.0.3  85.08 KiB   16      100.0%",
             "172.22.0.4  114.62 KiB  16      100.0%")},
         "beats": [
             {"say": "The next Black Friday, each node owns many short gaps. The busy shop writes to ten keys, and no key is over the limit.",
              "mark": ["clock"], "move": [[N_C, "req", 0], [N_C, "req", 250], [N_C, "req", 500]],
              "notes": [["top", "no key over the limit", "mint"]]},
             {"say": "When Omar opens a new node, it takes a small share of keys from many nodes at once.",
              "mark": ["clock"], "add": ["omar"], "remove": ["gauge"]},
             {"say": "Tokens balance keys. A count for each key catches the requests that tokens cannot balance.",
              "mark": ["clock"], "notes": [["top", "tokens: keys; counts: requests", "sand"]]},
             {"say": "On a Cassandra cluster, run node tool status and read the column Owns. An uneven column means a bad token plan.",
              "mark": ["clock"], "line": [0, 1, 2]},
             {"say": "In your code, look for the key that gets a fifth of the requests. Count it before the next sale.",
              "mark": ["nina"], "notes": [["top", "which key gets a fifth?", "sand"]]},
         ]},
    ],
}


def _full_clock(story):
    """Each set of the clock names each option, so no gap, key or walk of an earlier beat stays on the face."""
    for st in story["steps"]:
        for holder in [st] + st["beats"]:
            c = holder.get("set", {}).get("clock")
            if c is not None:
                for k in ("gap", "key", "walk", "hot"):
                    c.setdefault(k, None)


_full_clock(STORY)


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "ring", "hashing", "sharding", "everything", "something"}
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
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/shard-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
