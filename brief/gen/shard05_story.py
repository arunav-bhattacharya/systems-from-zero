#!/usr/bin/env python3
"""The story video of shard-05, "Inside a Cassandra cluster: the token ring, gossip and failure detection": writes
content/story/shard-05.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/shard05_stage.py):
the same office with no manager, the same three clerks, the same clock face, staff list and phi gauge, and it plays
alone.

The plan:
- The place: your payments office with no manager. Three clerks sit round a big clock face (the ring of consistent hashing), and each clerk keeps a copy of the staff list (the map of the cluster).
- The people: Ben (cass2), who takes the write of account A-2002 from your app; Anna (cass1), the seed; Cleo (cass3), who restarts and later freezes. A new clerk with no name comes once.
- The stake: Ben must decide alone which clerks hold A-2002 and which of them are alive. Nobody is in charge, and a wrong answer sends the write to the wrong desks or waits for a dead one.
- Steps 1 and 2 (part 1): the write comes to Ben; no manager, unlike the one controller of Kafka; each clerk keeps the full staff list (host ID, rack, 16 tokens, state, release); nodetool status on two nodes shows the same host IDs and a different load; system.local and system.peers_v2.
- Steps 3 to 5 (part 2): Murmur3 turns A-2002 into the token 1517767796525818520; 16 flags a clerk, 48 ranges; the allocator gives 0.98 to 1.02 of the average; the clockwise walk gives cass2, cass1, cass3 (getendpoints); NetworkTopologyStrategy skips a used rack; racks of 2, 2 and 1 put each row on the lone node; the snitch.
- Steps 6 to 9 (part 3): the first fix that fails, a call to each colleague each second (870 for 30, a missed call is lost); gossip, one random call a second, a guess, then the demo (6 rounds for 600, 8 for 6,000); Syn, Ack, Ack2 in a sequence diagram with GossipCluster.exchange; the gossipinfo block of cass3 with versions, heartbeat 158, 165, 171.
- Steps 10 to 12 (part 4): Cleo stops cleanly (heartbeat 2147483647, shutdown, DOWN within 1 ms) and returns with heartbeat 25 against 157; the generation (start time in seconds since 1970) is compared first, apply in Gossip.kt; the seed cass1 and the new clerk, a seed does not bootstrap (the usual mistake).
- Steps 13 to 15 (part 5): Cleo freezes with no goodbye; a fixed timeout fails; phi = t / (m ln 10) over the last 1,000 gaps, phi 8 is 1 time in 100 million, 18.4 s by the formula; measured DOWN 19.5 to 20.3 s, cass2 1.1 s before cass1, the two guards (gaps over 2 s, the local pause); down is not gone (tokens, no reads, hints for 3 hours).
- Steps 16 and 17 (part 6): the QUORUM write in a sequence diagram (Request complete at 28 ms before cass3 receives the mutation); ALL with cass3 stopped fails at once, the write timeout of 2000 ms; the QUORUM read with one digest (7.4 ms), read repair.
- Step 18: how to do it on your own computer (the lab tests: 21 of 22 fail, then all 22 pass; the spread demo). Step 19: the return.
- The first fix that fails: each clerk phones each colleague each second. The calls grow with the square of the office, and a missed call never comes again. Later, a count alone: the restarted Cleo with count 25 loses to her old 157.
- The turn: one random call a second with only the newer lines; a start date before the count; silence measured in usual gaps.
- The real thing: nodetool status, the cqlsh tokens, getendpoints, Placement.kt networkTopology, the demo output, GossipCluster.exchange, gossipinfo blocks, Gossip.kt apply, CASSANDRA_SEEDS, PhiAccrual.kt phi, the failuredetector output, the QUORUM trace, in code panels.
- The cost or the limit: gossip agrees in seconds, not at once, so two staff lists can disagree about who is up; phi needs about 20 s to convict; uneven racks overload one node; a self-seeded node joins with no data.
- The return: the next morning the write of A-2002 goes to three clerks and Ben answers after two. In your code, look for a DN line in nodetool status: it is the view of one node, so ask a second node before you act. Also look at your seed lists and the size of your racks.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from shard05_stage import STAGE, FLAGS, KEY, LIST      # noqa: E402
from flat import seq                                    # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = ROOT / "brief/gen/runs/shard-05"      # the lab tests and the demo, run on this computer for this video
LESSON = json.loads((ROOT / "content/lessons/shard-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "phi": (LAB / "solution/kotlin/sfz/shard/l05/PhiAccrual.kt").read_text(),
    "gossip": (LAB / "solution/kotlin/sfz/shard/l05/Gossip.kt").read_text(),
    "place": (LAB / "solution/kotlin/sfz/shard/l05/Placement.kt").read_text(),
    "ptest": (LAB / "test/kotlin/sfz/shard/l05/PlacementTest.kt").read_text(),
    "env": (ROOT / "labs/env/cassandra-cluster.yml").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "box5": _try_text(4), "box6": _try_text(5),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "stub": (RUN / "stubTest.txt").read_text(),
    "sol": (RUN / "solutionTest.txt").read_text(),
    "demo": (RUN / "demo.txt").read_text(),
    "task": "cd labs",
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


APP_B, B_A, B_C, N_A = "ab", "ba", "bc", "na"
BASE = ["clock", "card", "anna", "ben", "cleo", "app"]
DN = ["cass1 UN", "cass2 UN", "cass3 DN"]
OK = {"card": {"rows": LIST}}
TOKEN = {"clock": {"marks": FLAGS, "key": KEY}}
WALK = {"clock": {"marks": FLAGS, "key": KEY, "walk": [KEY, 4.1]}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a new clerk who joins the office and asks the seed (Anna) for the staff list
things["newbie"] = {"kind": "Person", "at": [-7, -14], "phone": None, "name": "A new clerk",
                    "opts": {"role": "person", "shirt": "teal", "face": "right", "hold": "none", "skin": "medium",
                             "hair": "#3a2a20"}}
links = json.loads(json.dumps(STAGE["links"]))
links[N_A] = ["newbie", "anna", {"heads": "both"}]
HIDE_N = {N_A: "hide"}

SEQ_GOSSIP = seq(["Ben", "Anna"], [
    {"from": "Ben", "to": "Anna", "label": "Syn: name, generation, version"},
    {"from": "Anna", "to": "Ben", "label": "Ack: newer lines + requests", "kind": "reply"},
    {"from": "Ben", "to": "Anna", "label": "Ack2: the lines Anna asked for"},
], label="One gossip exchange: Syn, Ack, Ack2, and only the newer lines travel")

SEQ_QUORUM = seq(["Your app", "Ben", "Anna", "Cleo"], [
    {"from": "Your app", "to": "Ben", "label": "UPDATE A-2002, QUORUM"},
    {"from": "Ben", "to": "Anna", "label": "MUTATION_REQ"},
    {"from": "Ben", "to": "Cleo", "label": "MUTATION_REQ", "kind": "async"},
    {"from": "Ben", "to": "Ben", "label": "commit log"},
    {"from": "Anna", "to": "Ben", "label": "MUTATION_RSP", "kind": "reply"},
    {"from": "Ben", "to": "Your app", "label": "Request complete: 28 ms", "kind": "reply"},
    {"from": "Cleo", "to": "Ben", "label": "MUTATION_RSP, later", "kind": "reply"},
], label="A QUORUM write: Ben answers after two of three copies, and Cleo gets the change later")

STORY = {
    "slug": "shard-05", "lesson": "shard-05", "section": 0,
    "title": "An office with no manager: the ring, gossip and phi",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: each node keeps the full map
        {"part": 0, "title": "A write arrives, and nobody is in charge",
         "chips": ["A write for `A-2002` to `cass2`", "Any node can coordinate", "No leader to ask"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "beats": [
             {"say": "It is morning in your payments office. Your app sends a new balance for account `A-2002` to Ben.",
              "voice": "It is morning in your payments office. Your app sends a new balance for account A two thousand two to Ben.",
              "mark": ["app"], "move": [[APP_B, "req", 0]], "notes": [["top", "a write for A-2002", "sand"]]},
             {"say": "The office has three clerks: Anna, Ben and Cleo. It has no manager.",
              "mark": ["anna", "cleo"], "notes": [["left", "Anna: cass1", "sand"], ["right", "Cleo: cass3", "sand"]]},
             {"say": "In the code, each clerk is one Cassandra node, and the office is a cluster of three nodes. Ben is the coordinator for this write.",
              "mark": ["ben"], "notes": [["top", "each clerk: one node", "sand"]]},
             {"say": "Ben must answer two questions alone: which clerks keep a copy of this account, and which of them are alive now?",
              "mark": ["ben"], "notes": [["top", "which desks? alive?", "plain"]]},
             {"say": "A wrong answer sends the write to the wrong desks, or Ben waits for a clerk who never answers.",
              "mark": ["cleo"], "notes": [["top", "a wrong answer: lost writes", "danger"]]},
         ]},
        {"part": 0, "title": "Each clerk keeps the full staff list",
         "chips": ["`nodetool status` on two nodes", "Same host IDs, 16 tokens each", "Each node decides alone"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "nodetool status, cass1 then cass2", "lines": cut("box1",
             "UN  172.22.0.2  95.9 KiB    16",
             "UN  172.22.0.3  85.08 KiB   16",
             "UN  172.22.0.4  114.62 KiB  16",
             "",
             "UN  172.22.0.2  119.81 KiB  16",
             "UN  172.22.0.3  112.97 KiB  16",
             "UN  172.22.0.4  114.62 KiB  16")},
         "beats": [
             {"say": "Many systems keep the answers on one leader. Kafka asks one active controller.",
              "mark": ["ben"]},
             {"say": "Cassandra copies the design of Dynamo: each node does the same job. So each clerk keeps the full staff list.",
              "mark": ["card"], "notes": [["top", "staff list: the map", "sand"]]},
             {"say": "One line for each clerk: the address, the host ID, the rack, 16 tokens, the state and the release.",
              "voice": "One line for each clerk: the address, the host ID, the rack, sixteen tokens, the state and the release.",
              "mark": ["card"]},
             {"say": "Ask Anna and Ben with `nodetool status`. The two lists show the same three host IDs, and only the load is different.",
              "voice": "Ask Anna and Ben with node tool status. The two lists show the same three host IDs, and only the load is different.",
              "mark": ["anna", "ben"], "line": [0, 4]},
             {"say": "Each node also saves its view in `system.local` and `system.peers_v2`. So where on the clock does `A-2002` go?",
              "voice": "Each node also saves its view in system dot local and system dot peers V two. So where on the clock does A two thousand two go?",
              "mark": ["clock"]},
         ]},
        # ================= part 2: from a key to three nodes
        {"part": 1, "title": "A-2002 becomes one place on the clock",
         "chips": ["Murmur3 to a 64-bit token", "`A-2002`: 1517767796525818520", "16 flags a clerk, 48 ranges"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "cqlsh, the tokens of the accounts", "lines": cut("box2 place",
             "SELECT account_id, token(account_id)",
             "  FROM payments.balances;",
             " account_id | system.token(account_id)",
             "     A-1001 |     -4994511478997274402",
             "     A-2002 |      1517767796525818520",
             "     M-0042 |      5210081981202411406",
             "fun murmur3(key: String): Long {")},
         "beats": [
             {"say": "Ben runs the account id through a hash function, Murmur3. It turns `A-2002` into one large number, the token.",
              "voice": "Ben runs the account id through a hash function, Murmur three. It turns A two thousand two into one large number, the token.",
              "mark": ["clock"], "set": TOKEN, "line": [4], "notes": [["top", "token 1517767796525818520", "plain"]]},
             {"say": "The ring is the range of 64-bit numbers, bent into a circle. The token is one place on the clock.",
              "voice": "The ring is the range of sixty-four bit numbers, bent into a circle. The token is one place on the clock.",
              "mark": ["clock"], "set": TOKEN},
             {"say": "Each clerk owns 16 flags on the rim. A flag is a token of a node, so the clock has 48 ranges.",
              "voice": "Each clerk owns sixteen flags on the rim. A flag is a token of a node, so the clock has forty-eight ranges.",
              "mark": ["clock"], "set": TOKEN, "notes": [["top", "48 ranges", "sand"]]},
             {"say": "Each machine gives the same token. The lab function `murmur3` prints the number of `cqlsh`.",
              "voice": "Each machine gives the same token. The lab function murmur three prints the number of C Q L S H.",
              "mark": ["clock"], "set": TOKEN, "line": [6]},
         ]},
        {"part": 1, "title": "The flags go where each share stays even",
         "chips": ["`generatetokens -n 6 -t 16 --rf 3`", "Loads from 0.98 to 1.02", "Random flags: unequal shares"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "generatetokens, six nodes", "lines": cut("box2",
             "generatetokens -n 6 -t 16 --rf 3 -v",
             "...node 0: max 1.00 min 1.00 stddev 0.0000.",
             "...node 3: max 1.03 min 0.98 stddev 0.0011.",
             "...node 4: max 1.02 min 0.98 stddev 0.0005.",
             "...node 5: max 1.02 min 0.98 stddev 0.0006.")},
         "beats": [
             {"say": "Where does a new clerk put the flags? With only 16 flags in random places, the shares are not equal.",
              "voice": "Where does a new clerk put the flags? With only sixteen flags in random places, the shares are not equal.",
              "mark": ["clock"], "set": {"clock": {"marks": FLAGS, "gap": [2.0, 3.6, "B"]}}},
             {"say": "So the lab file sets a token allocator. It puts each flag where the load of each node comes nearest to the average.",
              "mark": ["clock"]},
             {"say": "Its tool `generatetokens` placed six nodes. Each load was from 0.98 to 1.02 of the average.",
              "voice": "Its tool, generate tokens, placed six nodes. Each load was from zero point nine eight to one point zero two of the average.",
              "mark": ["clock"], "line": [0, 3, 4], "notes": [["top", "0.98 to 1.02 of average", "mint"]]},
             {"say": "Now the clock is ready. Which three clerks get the copies of `A-2002`?",
              "voice": "Now the clock is ready. Which three clerks get the copies of A two thousand two?",
              "mark": ["clock"], "set": TOKEN},
         ]},
        {"part": 1, "title": "A clockwise walk picks Ben, Anna and Cleo",
         "chips": ["`NetworkTopologyStrategy`, RF 3", "Replicas: cass2, cass1, cass3", "Racks of 2, 2, 1: one node holds all"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "Placement.kt and getendpoints", "lines": cut("place box2",
             "for (ep in walk(token)) {",
             "  b.racks.add(ep.rack) -> Unit",
             "  b.rackRepeatsAllowed > 0 -> ...",
             "  else -> continue",
             "...getendpoints payments balances A-2002",
             "172.22.0.3",
             "172.22.0.2",
             "172.22.0.4")},
         "beats": [
             {"say": "Ben walks clockwise from the token. The first three different clerks get the copies: Ben, Anna and Cleo.",
              "mark": ["clock"], "set": WALK, "line": [0], "notes": [["top", "cass2, cass1, cass3", "mint"]]},
             {"say": "The number of copies is the replication factor, here three. `nodetool getendpoints` prints the same three addresses, in this order.",
              "voice": "The number of copies is the replication factor, here three. Node tool get endpoints prints the same three addresses, in this order.",
              "mark": ["clock"], "set": WALK, "line": [4, 5, 6, 7]},
             {"say": "In the code, the walk is `NetworkTopologyStrategy`. It takes a node in a new rack, and skips a node in a used rack.",
              "voice": "In the code, the walk is network topology strategy. It takes a node in a new rack, and skips a node in a used rack.",
              "mark": ["clock"], "set": WALK, "line": [1, 2, 3]},
             {"say": "A rack is a set of machines that fail together, such as one cloud zone. With three racks, the loss of one rack leaves two copies.",
              "mark": ["anna", "cleo"]},
             {"say": "Keep the racks the same size. With racks of 2, 2 and 1 nodes, the lone node holds a copy of each row.",
              "voice": "Keep the racks the same size. With racks of two, two and one nodes, the lone node holds a copy of each row.",
              "mark": ["clock"], "notes": [["top", "a lone rack: every row", "danger"]]},
         ]},
        {"part": 1, "title": "The snitch tells each clerk the racks",
         "chips": ["`GossipingPropertyFileSnitch`", "Each node announces its rack", "Uneven racks overload one node"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "PlacementTest.kt", "lines": cut("ptest env",
             "// racks of sizes 2, 2 and 1: with RF 3,",
             "assertThat(copies.getValue(\"cass5\"))",
             "  .isEqualTo(keys.size)",
             "CASSANDRA_ENDPOINT_SNITCH: ...",
             "  GossipingPropertyFileSnitch",
             "CASSANDRA_RACK: rack1")},
         "beats": [
             {"say": "A lab test builds racks of two, two and one. The lone node, cass five, gets a copy of each key.",
              "mark": ["clock"], "line": [0, 1, 2]},
             {"say": "How does Ben know the rack of each clerk? A part of Cassandra, the snitch, tells him.",
              "mark": ["ben"]},
             {"say": "In the lab, each node reads its own rack from a file and announces it to the others.",
              "mark": ["card"], "line": [3, 4, 5]},
             {"say": "Announces it how? Each staff list must hear each new line, and nobody is in charge.",
              "mark": ["card"]},
         ]},
        # ================= part 3: gossip
        {"part": 2, "title": "A call to each colleague does not scale",
         "chips": ["N × (N − 1) calls a second", "870 calls for 30 nodes", "A missed call is lost"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "beats": [
             {"say": "Each clerk must hear each change, such as a new clerk with 16 flags. Each clerk must also hear that each colleague is alive.",
              "voice": "Each clerk must hear each change, such as a new clerk with sixteen flags. Each clerk must also hear that each colleague is alive.",
              "mark": ["card"]},
             {"say": "For that, each clerk raises a counter once a second. The counter is the heartbeat.",
              "mark": ["ben"], "notes": [["top", "heartbeat: +1 a second", "plain"]]},
             {"say": "The first fix: each clerk phones each colleague each second. With three clerks, that is easy.",
              "mark": ["ben"], "move": [[B_A, "msg", 0], [B_C, "msg", 0]]},
             {"say": "With 30 clerks, it is 870 calls a second. The calls grow with the square of the office.",
              "voice": "With thirty clerks, it is eight hundred seventy calls a second. The calls grow with the square of the office.",
              "mark": ["ben"], "move": [[B_A, "msg", 0], [B_C, "msg", 200]], "notes": [["top", "870 calls a second", "danger"]]},
             {"say": "And a clerk who misses a call, in a restart, never hears that news again.",
              "mark": ["cleo"], "dim": ["cleo"], "notes": [["right", "a missed call is lost", "danger"]]},
         ]},
        {"part": 2, "title": "One random call a second spreads the news",
         "chips": ["Gossip, once a second", "600 nodes: a median of 6 rounds", "3 messages for each node a round"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "The spread demo, 50 runs a size", "lines": cut("text",
             "| Nodes | log2(N) | Median rounds |...",
             "| 6 | 3 | 2 | 18 |",
             "| 600 | 10 | 6 | 1,800 |",
             "| 6,000 | 13 | 8 | 18,000 |")},
         "beats": [
             {"say": "So Ben changes the rule. Each second, he calls one colleague at random, and the two copy the newer lines.",
              "mark": ["anna"], "move": [[B_A, "msg", 0], [B_A, "back", 900, "back"]]},
             {"say": "In the code, this is gossip. One clerk knows the news, then two, then about four.",
              "mark": ["cleo"], "move": [[B_C, "msg", 0], [B_C, "back", 900, "back"]], "notes": [["top", "gossip: one random peer", "sand"]]},
             {"say": "Make a guess: how many rounds does the news need to reach six hundred clerks?",
              "mark": ["card"]},
             {"say": "The lab demo ran each size fifty times. Six hundred nodes needed a median of six rounds, and six thousand needed eight.",
              "mark": ["card"], "line": [2, 3], "notes": [["top", "600 nodes: 6 rounds", "mint"]]},
             {"say": "A clerk who missed the news hears it at the next call, so nothing is lost for good. But what does one call carry?",
              "mark": ["cleo"]},
         ]},
        {"part": 2, "title": "Three short messages carry only the newer lines",
         "chips": ["Syn, Ack, Ack2", "A digest: name, generation, version", "A Syn to a stopped node is lost"],
         "flat": {"svg": SEQ_GOSSIP},
         "code": {"title": "Gossip.kt, GossipCluster", "lines": cut("gossip",
             "fun exchange(from: GossipNode, toName: ...",
             "  val ack = to.examine(from.digests())",
             "  heard(from.name, from.apply(ack.states))",
             "  val ack2 = from.answer(ack.requests)",
             "  heard(to.name, to.apply(ack2))")},
         "beats": [
             {"say": "Here is one call, from top to bottom. First, Ben sends a short summary, the digest.",
              "n": 1, "hi": ["m0"], "line": [0, 1]},
             {"say": "A digest has three numbers for each clerk: the name, the generation and the highest version that Ben knows.",
              "n": 1, "hi": ["m0"], "line": [1]},
             {"say": "Anna compares. She sends the lines that are newer at her desk, and asks for the lines that are newer at Ben's desk.",
              "n": 2, "hi": ["m1"], "line": [2]},
             {"say": "Then Ben sends the lines that Anna asked for. In Cassandra, the three messages are Syn, Ack and Ack2.",
              "voice": "Then Ben sends the lines that Anna asked for. In Cassandra, the three messages are syn, ack and ack two.",
              "n": 3, "hi": ["m2"], "line": [3, 4]},
             {"say": "So each round costs three messages for each node, however large the office is.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
         ]},
        {"part": 2, "title": "Each line has a version, and the heartbeat moves",
         "chips": ["`nodetool gossipinfo`", "`NAME:version:value`", "Heartbeat 158, 165, 171"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "nodetool gossipinfo, block of cass3", "lines": cut("box3",
             "/172.22.0.4",
             "  generation:1797777700",
             "  heartbeat:157",
             "  LOAD:95:117371.0",
             "  HOST_ID:2:f0c2bb2a-...",
             "  STATUS_WITH_PORT:89:NORMAL,...",
             "  TOKENS:88:<hidden>")},
         "beats": [
             {"say": "What does a line look like? `nodetool gossipinfo` on Anna prints the block of Cleo.",
              "voice": "What does a line look like? Node tool gossip info on Anna prints the block of Cleo.",
              "mark": ["card"], "line": [0]},
             {"say": "Each state has a name, a version and a value. Cleo numbers her own changes with one counter.",
              "mark": ["cleo"], "line": [3, 4, 5, 6]},
             {"say": "The heartbeat takes the next version too. In two waits of five seconds, it went from 158 to 165 to 171.",
              "voice": "The heartbeat takes the next version too. In two waits of five seconds, it went from one hundred fifty-eight to one hundred sixty-five to one hundred seventy-one.",
              "mark": ["cleo"], "line": [2], "notes": [["right", "heartbeat 158, 165, 171", "plain"]]},
             {"say": "So a higher version is newer news. But what happens to the count when Cleo restarts?",
              "mark": ["cleo"]},
         ]},
        # ================= part 4: a restart, generation beats version
        {"part": 3, "title": "After a restart, Cleo's count starts again low",
         "chips": ["A clean stop announces itself", "Heartbeat 25, old line 157", "By count, the old line wins"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "gossipinfo on cass1, stop and start", "lines": cut("box4",
             "/172.22.0.4",
             "  generation:1797777700",
             "  heartbeat:2147483647",
             "  STATUS:314:shutdown,true",
             "/172.22.0.4",
             "  generation:1797777847",
             "  heartbeat:25")},
         "beats": [
             {"say": "Cleo stops for a restart. Her last line says shutdown, and her heartbeat jumps to the highest value of a Java int.",
              "mark": ["cleo"], "dim": ["cleo"], "line": [0, 1, 2, 3], "set": {"card": {"rows": DN}},
              "notes": [["right", "STATUS: shutdown", "plain"]]},
             {"say": "A clean stop announces itself. Anna and Ben mark Cleo down within one millisecond of each other.",
              "mark": ["card"], "dim": ["cleo"], "set": {"card": {"rows": DN}}},
             {"say": "Then Cleo starts again. A new process starts its version counter at zero.",
              "mark": ["cleo"], "set": {"card": {"rows": DN}}, "move": [[B_C, "msg", 0], [B_C, "back", 900, "back"]]},
             {"say": "Her new heartbeat is 25, but her old line says 157. Which line wins?",
              "voice": "Her new heartbeat is twenty-five, but her old line says one hundred fifty-seven. Which line wins?",
              "mark": ["cleo"], "line": [6], "set": {"card": {"rows": DN}}, "notes": [["right", "25 against 157", "danger"]]},
             {"say": "By the count alone, the old line wins. The office keeps the old state of Cleo, and nobody hears that she is back.",
              "mark": ["card"], "set": {"card": {"rows": DN}}, "notes": [["top", "count alone: old line wins", "danger"]]},
         ]},
        {"part": 3, "title": "The start date comes before the count",
         "chips": ["`generation`: start time in seconds", "1797777847 beats 1797777700", "Compare versions only: tests fail"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "Gossip.kt, apply", "lines": cut("gossip",
             "if (local == null ||",
             "    remote.generation > local.generation) {",
             "  endpoints[ep] = remote",
             "} else if (remote.generation ==",
             "    local.generation) {",
             "  if (value.version > (merged[key]?.version",
             "// remote.generation < local.generation: ...")},
         "beats": [
             {"say": "So each line starts with a start date, the generation. It is the start time of the node, in seconds since nineteen seventy.",
              "mark": ["card"], "notes": [["top", "generation: the start date", "sand"]]},
             {"say": "Cleo's new generation is later than her old one. A later generation wins, whatever the count.",
              "mark": ["cleo"], "line": [0, 1, 2], "set": OK, "notes": [["right", "gen 1797777847 > ...700", "mint"]]},
             {"say": "With equal generations, the clerks compare the versions. An older generation is old news, and they drop it.",
              "mark": ["card"], "line": [3, 4, 5, 6]},
             {"say": "Anna logs the line: has restarted, now up. The lab has an experiment: compare the versions only, and the restart tests fail.",
              "mark": ["anna"], "notes": [["left", "has restarted, now UP", "mint"]]},
         ]},
        {"part": 3, "title": "A new clerk asks a seed first",
         "chips": ["`CASSANDRA_SEEDS: cass1`", "A seed does not bootstrap", "A self-seeded node joins empty"],
         "callout": ["warn", "Rule", "Never list a new node as its own seed."],
         "show": BASE + ["newbie"], "set": OK, "links": {},
         "code": {"title": "cassandra-cluster.yml", "lines": cut("env",
             "CASSANDRA_SEEDS: cass1",
             "# new nodes ask cass1 who is in the ring")},
         "beats": [
             {"say": "Now a new clerk joins the office. The new clerk knows nobody, so the settings name a seed, a colleague to ask first.",
              "mark": ["newbie"], "notes": [["left", "a new clerk", "plain"]]},
             {"say": "In the lab, the seed is Anna, cass one. The new clerk asks her for the full staff list.",
              "mark": ["anna"], "line": [0, 1], "move": [[N_A, "msg", 0], [N_A, "back", 1000, "back"]],
              "notes": [["left", "the seed: cass1", "sand"]]},
             {"say": "After that, a seed is an ordinary clerk. The others also call it now and then, so the office does not split into two groups.",
              "mark": ["anna"]},
             {"say": "One rule matters. A seed does not bootstrap: it does not copy data from the others on its first start.",
              "mark": ["newbie"], "notes": [["top", "a seed does not bootstrap", "danger"]]},
             {"say": "So a new node that lists itself as a seed joins the ring with none of the data of its ranges. Nothing fails loudly.",
              "mark": ["newbie"], "notes": [["top", "it joins with no data", "danger"]]},
         ]},
        # ================= part 5: phi
        {"part": 4, "title": "Silence is the only clue, and timeouts fail",
         "chips": ["`docker compose pause cass3`", "No goodbye, no heartbeat", "A fixed timeout misjudges"],
         "show": BASE + ["gauge"], "set": dict(OK, gauge={"value": 0.05}), "links": dict(HIDE_N, **{B_C: "dashed"}),
         "beats": [
             {"say": "Another day, Cleo freezes. She sends no goodbye and no heartbeat.",
              "mark": ["cleo"], "dim": ["cleo"], "set": {"cleo": {"sleep": True}}},
             {"say": "A frozen program, a dead machine and a cut cable look the same from the other side: silence.",
              "mark": ["cleo"], "dim": ["cleo"], "set": {"cleo": {"sleep": True}}, "notes": [["right", "only silence", "danger"]]},
             {"say": "The plain fix is a fixed timeout. But a heartbeat arrives only when some call carries it, so the gaps vary.",
              "mark": ["gauge"], "set": {"cleo": {"sleep": True}}},
             {"say": "Across an ocean, the gaps grow. A timeout tight enough for one building marks healthy clerks down on a long link.",
              "mark": ["gauge"], "set": {"cleo": {"sleep": True}}, "notes": [["top", "fixed timeout: wrong", "danger"]]},
             {"say": "So how long is too long? The answer depends on the usual gap.",
              "mark": ["gauge"], "set": {"cleo": {"sleep": True}}},
         ]},
        {"part": 4, "title": "Phi measures the silence in usual gaps",
         "chips": ["Phi = t / (m × ln 10)", "Window of the last 1,000 gaps", "Phi 8: 1 time in 100 million"],
         "show": BASE + ["gauge"], "set": {"card": {"rows": LIST}, "gauge": {"value": 0.05}, "cleo": {"sleep": True}},
         "links": dict(HIDE_N, **{B_C: "dashed"}),
         "code": {"title": "PhiAccrual.kt", "lines": cut("phi",
             "val windowSize: Int = 1000,",
             "fun phi(nowMillis: Long): Double {",
             "  val last = lastHeartbeatMillis ...",
             "  return PHI_FACTOR * (nowMillis - last)",
             "    / meanMillis",
             "}",
             "val PHI_FACTOR = 1.0 / ln(10.0)",
             "const val DEFAULT_THRESHOLD = 8.0")},
         "beats": [
             {"say": "For each colleague, Anna keeps the last one thousand gaps between heartbeats, and their mean.",
              "mark": ["anna"], "line": [0]},
             {"say": "The silence so far, divided by the mean gap and by the natural log of ten, is phi.",
              "mark": ["gauge"], "line": [1, 2, 3, 4, 6], "set": {"gauge": {"value": 0.3}}, "notes": [["top", "phi: silence in mean gaps", "plain"]]},
             {"say": "Phi one means that a healthy clerk is this quiet one time in ten. Phi eight means one time in one hundred million.",
              "mark": ["gauge"], "set": {"gauge": {"value": 0.5}}},
             {"say": "At phi eight, the default threshold, Anna marks Cleo down. In the code, this is the phi accrual failure detector.",
              "mark": ["gauge"], "line": [7], "set": {"gauge": {"value": 0.7}}, "notes": [["top", "phi_convict_threshold: 8", "sand"]]},
             {"say": "With a mean gap of one second, phi passes eight after eighteen point four seconds. Make a guess: when did Anna mark Cleo down?",
              "mark": ["gauge"], "set": {"gauge": {"value": 0.7}}},
         ]},
        {"part": 4, "title": "Anna marks Cleo down after about 20 seconds",
         "chips": ["`nodetool failuredetector`", "DOWN after 19.5, 19.8, 20.3 s", "Each node decides alone"],
         "show": BASE + ["gauge"], "set": {"card": {"rows": LIST}, "gauge": {"value": 0.5}, "cleo": {"sleep": True}},
         "links": dict(HIDE_N, **{B_C: "dashed"}),
         "code": {"title": "failuredetector on cass1, phi", "lines": cut("box5",
             "paused at 14:44:40",
             "14:44:42 /172.22.0.4, 0.86664562",
             "14:44:50 /172.22.0.4, 4.18495035",
             "14:44:59 /172.22.0.4, 7.92845359",
             "14:45:02 /172.22.0.4, 9.17906570",
             "...14:45:00,339 Gossiper.java:1508 - ...",
             "InetAddress /172.22.0.4:7000 is now DOWN")},
         "beats": [
             {"say": "The lab froze Cleo three times. Her phi rose by about zero point four two each second.",
              "mark": ["gauge"], "line": [0, 1, 2, 3], "set": {"gauge": {"value": 0.6}}, "notes": [["top", "+0.42 a second", "plain"]]},
             {"say": "Anna logged the line is now down after nineteen point five, nineteen point eight and twenty point three seconds.",
              "mark": ["anna"], "line": [4, 5, 6], "set": {"gauge": {"value": 0.9}, "card": {"rows": DN}},
              "notes": [["top", "DOWN: 19.5, 19.8, 20.3 s", "danger"]]},
             {"say": "Each clerk decides alone. In the first freeze, Ben marked Cleo down one point one seconds before Anna did.",
              "mark": ["ben"], "set": {"gauge": {"value": 0.9}, "card": {"rows": DN}}},
             {"say": "Two guards protect the window. A gap over two seconds is not recorded, so one outage does not teach patience.",
              "mark": ["gauge"], "set": {"gauge": {"value": 0.9}, "card": {"rows": DN}}},
             {"say": "And a clerk who was frozen marks nobody down. Cleo logged a local pause of almost twenty-three seconds.",
              "mark": ["cleo"], "set": {"gauge": {"value": 0.9}, "card": {"rows": DN}}, "notes": [["right", "local pause: no verdict", "plain"]]},
         ]},
        # ================= part 6: one QUORUM write, one QUORUM read
        {"part": 5, "title": "Two of three copies answer the write",
         "chips": ["`CONSISTENCY QUORUM`", "Request complete at 28 ms", "Cleo gets it after the answer"],
         "flat": {"svg": SEQ_QUORUM},
         "beats": [
             {"say": "Down is not gone. A down clerk keeps the flags, gets no reads, and the coordinator keeps hints of its writes for three hours.",
              "n": 0},
             {"say": "Cleo is back, and your app sends the new balance to Ben at quorum. A quorum of three copies is two.",
              "n": 1, "hi": ["m0"]},
             {"say": "Ben walks his own clock, asks his failure detector who is up, and sends the change, a mutation, to Anna and Cleo.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "As a replica himself, Ben appends the change to his commit log. Then Anna confirms.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Two copies are enough. Ben answers your app after twenty-eight milliseconds.",
              "n": 6, "hi": ["m5"]},
             {"say": "Cleo gets the mutation after that answer, and she applies it all the same.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 5, "title": "Too few clerks up: the write stops early",
         "chips": ["`ALL`: required 3, alive 2", "Write timeout after 2000 ms", "A read asks for one digest"],
         "show": BASE, "set": OK, "links": HIDE_N,
         "code": {"title": "write trace on cass2, trimmed", "lines": cut("box6",
             " Determining replicas for mutation",
             " Sending MUTATION_REQ message to cass1...",
             " Sending MUTATION_REQ message to /172...",
             " Appending to commitlog",
             " MUTATION_RSP message received from ...",
             " Request complete",
             " MUTATION_REQ message received from ...")},
         "beats": [
             {"say": "In the trace of the write, the reply of Anna comes before request complete. The line of Cleo comes last.",
              "mark": ["anna"], "line": [4, 5, 6]},
             {"say": "Now stop Cleo, and write at the level all. The write fails at once: required replicas three, alive replicas two.",
              "mark": ["ben"], "dim": ["cleo"], "set": {"card": {"rows": DN}}, "notes": [["top", "ALL: required 3, alive 2", "danger"]]},
             {"say": "The same write at quorum succeeds. If fewer than two replies come in two thousand milliseconds, the client gets a write timeout.",
              "mark": ["ben"], "dim": ["cleo"], "set": {"card": {"rows": DN}}, "notes": [["top", "QUORUM: succeeds", "mint"]]},
             {"say": "A read at quorum asks one clerk for the data and the next for a digest, a short hash. Here the read took seven point four milliseconds.",
              "mark": ["anna"], "move": [[B_A, "msg", 0], [B_A, "back", 900, "back"]], "notes": [["left", "a digest from cass1", "plain"]]},
             {"say": "Equal digests end the read. Different digests start a read repair.",
              "mark": ["anna"]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["JDK 21 and Gradle, no Docker", "21 of 22 tests fail, then pass", "Versions only: restart tests fail"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text stub sol demo box3",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.shard.l05.*'",
             "22 tests completed, 21 failed",
             "labs/nosql/src/main/kotlin/sfz/shard/l05/PhiAccrual.kt",
             "labs/nosql/src/main/kotlin/sfz/shard/l05/Placement.kt",
             "labs/nosql/src/main/kotlin/sfz/shard/l05/Gossip.kt",
             "GossipTest > a higher generation wins...",
             "BUILD SUCCESSFUL in 34s",
             "./gradlew :nosql:demo -Pmain=sfz.shard.l05.demo...",
             "  600        10                 5       6        7   1,800")}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, run the tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "At first, twenty-one of the twenty-two tests fail. Only the Murmur3 test passes.",
              "voice": "At first, twenty-one of the twenty-two tests fail. Only the Murmur three test passes.",
              "line": [2]},
             {"say": "Write phi in the first file, the rack walk in the second, and examine and apply in the third.",
              "line": [3, 4, 5]},
             {"say": "With the reference answer, all twenty-two tests passed in thirty-four seconds on the test Mac.",
              "line": [6, 7]},
             {"say": "Last, run the spread demo, and guess the median for sixty nodes before you read it.",
              "line": [8, 9]},
         ]},
        {"part": 5, "title": "Back in the office, the write lands safely",
         "chips": ["Ring, gossip and phi", "Two of three answer", "A DN line is one node's view"],
         "show": BASE, "set": dict(OK, clock={"marks": FLAGS, "key": KEY, "walk": [KEY, 4.1]}), "links": HIDE_N,
         "code": {"title": "on your cluster", "lines": cut("box1 box2 env",
             "...exec cass1 nodetool status",
             "...exec cass2 nodetool status payments",
             "...getendpoints payments balances A-2002",
             "CASSANDRA_SEEDS: cass1")},
         "beats": [
             {"say": "The next morning, your app sends the balance of `A-2002` to Ben again.",
              "voice": "The next morning, your app sends the balance of A two thousand two to Ben again.",
              "mark": ["app"], "move": [[APP_B, "req", 0]]},
             {"say": "Ben walks the clock to Ben, Anna and Cleo. Gossip told him that all three are up.",
              "mark": ["clock"], "move": [[B_A, "msg", 0], [B_C, "msg", 0]]},
             {"say": "Two copies confirm, and Ben answers. Nobody asked a manager.",
              "mark": ["ben"], "move": [[B_A, "back", 0, "back"], [APP_B, "back", 900, "back"]], "notes": [["top", "two of three: done", "mint"]]},
             {"say": "The limit: gossip agrees in seconds, not at once. Two staff lists can disagree about who is up for a second.",
              "mark": ["card"], "notes": [["top", "views differ for a second", "danger"]]},
             {"say": "In your code, look for a DN line in `nodetool status`. It is the view of one node, so ask a second node before you act.",
              "voice": "In your code, look for a D N line in node tool status. It is the view of one node, so ask a second node before you act.",
              "mark": ["card"], "line": [0, 1], "notes": [["top", "ask a second node", "mint"]]},
             {"say": "Also check your seed lists and the size of your racks.",
              "mark": ["anna", "cleo"], "line": [3]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "ring", "building"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 25:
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
    out = ROOT / "content/story/shard-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
