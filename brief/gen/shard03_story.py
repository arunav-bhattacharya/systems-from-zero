#!/usr/bin/env python3
"""The story video of shard-03, "Rebalancing and request routing": writes content/story/shard-03.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/shard03_stage.py): the same cloakroom, the
same people and the same objects, and it plays alone.

The plan:
- The place: your cloakroom, with the coat rail of the lesson on Redis Cluster (coat rail = hash table): hooks, clerks at desks, and a board that says which clerk looks after which hooks. 100,000 coats, 10 clerks.
- The people: Leo, the manager, who keeps the board and decides each move (the rebalancer), and Mia, a guest who keeps her own copy of the board (a client with its own map). The clerks A, B and C are nodes.
- The stake: a new clerk starts, and with ticket mod clerks 91,032 of 100,000 coats change hooks, most of them from one old clerk to another, while the guests wait.
- Steps 1 to 3 (part 1): ten clerks and ticket mod 10; clerk C makes it mod 11 and 91,032 coats move; why (10 of each 110 stay), the fair share 1/11 and the three goals; the four designs of RebalanceDemo.
- Steps 4 to 7 (part 2): 1,000 fixed hooks and a table of owners; clerk C takes 90 hooks, 8,955 coats from all 10 clerks (FixedPartitions.addNode); a sequence diagram: copy, switch the board, drop; why 480 (even on each count of the demo but 13; 512 on 96 is 5 to 6, 1.13); the price: 12 hooks leave a thirteenth clerk with none, and a new P moves most coats.
- Steps 8 and 9 (part 3): stretches of the rail in ticket order split at the middle coat past a limit (MongoDB 128 MB), a split moves nothing (DynamicRanges.insert); the three tests, time-ordered keys on the last stretch, Cassandra 16 tokens a node, the MongoDB balancer with one migration for each shard.
- Steps 10 to 12 (part 4): heartbeats and a failure detector; five clerks at 880 against 1,000, hook 7 jumps to 660 and clerk B carries 1,320; the automatic move: 4,520, 4,000, then 0 (a cascading failure); the turn: Leo approves each move, 4,520 in each second; Dynamo's explicit command; move before a big sale.
- Steps 13 to 15 (part 5): three places for the map (any node, a router, the client); ASK for pay-103 while hook 0 moves, the map stays on A; a sequence diagram of ASK, then MOVED, and RoutingClient.get.
- Step 16: how to do it on your own computer (13 of 15 tests fail, then 15 pass, the demo). Step 17: the return.
- The first fix that fails: ticket mod clerks, and then an automatic move away from a slow clerk.
- The turn: fixed hooks that move whole, stretches that split, a person who approves each move, and a clerk who points (MOVED fixes the copy of the board, ASK sends one request and leaves it).
- The real thing: RebalanceDemo, PartitionCountDemo, CascadeDemo and RedirectDemo output, FixedPartitions.addNode, DynamicRanges.insert and RoutingClient.get of the lab, in code panels.
- The cost or the limit: P is chosen one time; a split makes a new last range for time-ordered keys; a stale map costs one extra hop; an automatic move can spread the overload.
- The return: the cloakroom serves again, and Mia's board names clerk C. In your code, look for where the map lives in your client, count the MOVED and ASK replies, and give the partition count many divisors.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from shard03_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/shard-03"
LESSON = json.loads((ROOT / "content/lessons/shard-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "place": (LAB / "solution/kotlin/sfz/shard/l03/Placement.kt").read_text(),
    "ranges": (LAB / "solution/kotlin/sfz/shard/l03/DynamicRanges.kt").read_text(),
    "redir": (LAB / "solution/kotlin/sfz/shard/l03/Redirects.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/shard/l03/RebalanceTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs",
}
for f in RUN.glob("*.txt"):   # the measured output of the test Mac
    SRC["run_" + f.stem] = f.read_text()


def _in_order(parts, line):
    i = 0
    for p in parts:
        j = line.find(p, i)
        if j < 0:
            return False
        i = j + len(p)
    return True


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        # a "..." inside a line leaves out a middle part: each piece must be in one source line, in order
        parts = [x.strip() for x in core.split("...") if x.strip()]
        ok = any(any(_in_order(parts, line) for line in SRC.get(k, "").splitlines()) for k in keys) if len(parts) > 1 \
            else (not core or any(core in SRC.get(k, "") for k in keys))
        if not ok:
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


M_A, M_C, B_A, B_C = "ma", "mc", "ba", "bc"
COATS = ["navy", "red", "camel", "grey"]
BASE = ["rail", "ca", "cb", "cc", "mia", "leo"]
HIDE_M = {M_A: "hide", M_C: "hide"}
HIDE_ALL = {M_A: "hide", M_C: "hide", B_A: "hide", B_C: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: Leo's board, the table of owners (partition to node), next to Leo
things["board"] = {"kind": "NoteCard", "at": [0, 14], "phone": None, "name": "Leo's board", "tag": "over",
                   "opts": {"title": "hooks", "rows": ["A: 100", "B: 100", "C: 0"]}}
BOARD0 = {"board": {"rows": ["A: 100", "B: 100", "C: 0"]}}
BOARD1 = {"board": {"rows": ["A: 91", "B: 91", "C: 90"]}}

SEQ_MOVE = seq(["Clerk B", "Leo's board", "Clerk C"], [
    {"from": "Clerk B", "to": "Clerk C", "label": "copy hook 199"},
    {"from": "Clerk B", "to": "Clerk B", "label": "serve guests"},
    {"from": "Clerk C", "to": "Leo's board", "label": "ready"},
    {"from": "Leo's board", "to": "Leo's board", "label": "hook 199: C"},
    {"from": "Leo's board", "to": "Clerk B", "label": "drop hook 199", "kind": "async"},
], label="A move of one fixed partition: copy while the old owner serves, switch the map, then drop the old copy")

SEQ_REDIR = seq(["Mia", "Clerk A", "Clerk C"], [
    {"from": "Mia", "to": "Clerk A", "label": "GET pay-103"},
    {"from": "Clerk A", "to": "Mia", "label": "ASK 0 C", "kind": "reply"},
    {"from": "Mia", "to": "Clerk C", "label": "ASKING, GET pay-103"},
    {"from": "Clerk C", "to": "Mia", "label": "value of pay-103", "kind": "reply"},
    {"from": "Mia", "to": "Clerk A", "label": "GET pay-103"},
    {"from": "Clerk A", "to": "Mia", "label": "MOVED 0 C", "kind": "reply"},
    {"from": "Mia", "to": "Clerk C", "label": "GET pay-117"},
    {"from": "Clerk C", "to": "Mia", "label": "value of pay-117", "kind": "reply"},
], label="ASK during the move sends one request to C; MOVED after the move switches the client map to C")

STORY = {
    "slug": "shard-03", "lesson": "shard-03", "section": 0,
    "title": "A new clerk, a fixed board and a guest who follows the pointer: rebalancing and routing",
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
        # ================= part 1: hash mod N moves 91% of the keys
        {"part": 0, "title": "A busy cloakroom gets one more clerk",
         "chips": ["`hash mod 10`", "100,000 keys on 10 nodes", "An eleventh node joins"],
         "show": BASE, "links": HIDE_ALL,
         "beats": [
             {"say": "This is your cloakroom. It holds 100,000 coats, and 10 clerks look after them.",
              "voice": "This is your cloakroom. It holds one hundred thousand coats, and ten clerks look after them.",
              "mark": ["rail"], "dim": ["cc"], "notes": [["top", "100,000 coats, 10 clerks", "sand"]]},
             {"say": "Clerk A and clerk B stand for the ten clerks. Each coat hangs at its ticket number mod 10.",
              "voice": "Clerk A and clerk B stand for the ten clerks. Each coat hangs at its ticket number modulo ten.",
              "mark": ["ca", "cb"], "dim": ["cc"], "notes": [["top", "clerk = ticket mod 10", "plain"]]},
             {"say": "In the code, a coat is a key, a clerk is a node, and the rail is a sharded store.",
              "mark": ["rail"], "dim": ["cc"], "notes": [["top", "coat: key; clerk: node", "sand"]]},
             {"say": "Leo is the manager. Mia is a guest, and she wants her coat back fast.",
              "mark": ["leo", "mia"], "dim": ["cc"]},
             {"say": "Today the queue is long, so Leo hires an eleventh clerk, clerk C. Make a guess: how many coats move?",
              "mark": ["cc"], "notes": [["right", "clerk C: the eleventh", "plain"]]},
         ]},
        {"part": 0, "title": "Ticket mod eleven moves 91,032 of 100,000 coats",
         "chips": ["`hash mod 11`", "91,032 keys move", "Old nodes trade keys"],
         "show": BASE, "links": {M_A: "hide", M_C: "hide", B_C: "hide"},
         "code": {"title": "Output of RebalanceDemo", "lines": cut("box1",
             "hash mod N",
             "  91,032 keys move (91.0%),",
             "  9,150 of them to node-11,",
             "  sent by 10 nodes")},
         "beats": [
             {"say": "With 11 clerks, the rule becomes ticket mod 11. Each coat with a new remainder must go to a new clerk.",
              "voice": "With eleven clerks, the rule becomes ticket modulo eleven. Each coat with a new remainder must go to a new clerk.",
              "mark": ["rail"], "line": [0]},
             {"say": "The demo counted it: 91,032 of the 100,000 coats changed clerk.",
              "voice": "The demo counted it: ninety-one thousand thirty-two of the one hundred thousand coats changed clerk.",
              "mark": ["rail"], "line": [1], "notes": [["top", "91,032 of 100,000 move", "danger"]]},
             {"say": "Only 9,150 of them went to clerk C. The rest went from one old clerk to another old clerk.",
              "voice": "Only nine thousand one hundred fifty of them went to clerk C. The rest went from one old clerk to another old clerk.",
              "mark": ["cb", "ca"], "line": [2, 3], "move": [[B_A, "write", 0], [B_A, "write", 400], [B_A, "write", 800]],
              "notes": [["left", "old clerk to old clerk", "danger"]]},
             {"say": "In a real store, each moved key crosses the network, while the nodes still serve requests.",
              "mark": ["ca"], "move": [[B_A, "write", 0], [B_A, "write", 500]]},
         ]},
        {"part": 0, "title": "The fair share is one eleventh",
         "chips": ["Move about 1/(N+1)", "Each moved key to the new node", "Many senders, not one"],
         "show": BASE, "links": {M_A: "hide", M_C: "hide", B_A: "hide"},
         "code": {"title": "Output of RebalanceDemo", "lines": cut("box1",
             "hash mod N                 91,032 ...",
             "1,000 fixed partitions      8,955 ...",
             "ring, 1 token(s) per node   9,212 ...",
             "ring, 16 token(s) per node 10,230 ...",
             "...sent by 10 nodes",
             "...sent by  1 node",
             "...sent by  9 nodes")},
         "beats": [
             {"say": "A coat stays only when its two remainders agree. That is true for 10 numbers of each 110.",
              "voice": "A coat stays only when its two remainders agree. That is true for ten numbers of each one hundred ten.",
              "mark": ["rail"], "line": [0], "notes": [["top", "10 of each 110 stay", "plain"]]},
             {"say": "Clerk C needs only its fair share, one eleventh of the coats. No design can move less.",
              "voice": "Clerk C needs only its fair share, one eleventh of the coats. No design can move less.",
              "mark": ["cc"], "move": [[B_C, "write", 0]], "notes": [["right", "fair share: 1/11", "mint"]]},
             {"say": "So a good move has three goals. It moves about the fair share, each coat goes to the new clerk, and many clerks share the work.",
              "mark": ["cc"], "move": [[B_C, "write", 0], [B_C, "write", 400]]},
             {"say": "The demo tried three better designs. Each one moved about nine or ten percent, all to the new node.",
              "mark": ["cc"], "line": [1, 2, 3]},
             {"say": "The ring of consistent hashing with one token had a single sender. The next design, fixed partitions, had all ten.",
              "mark": ["rail"], "line": [1, 2, 4, 5]},
         ]},
        # ================= part 2: fixed partitions, moved whole
        {"part": 1, "title": "Fixed hooks move whole, and only 8,955 coats move",
         "chips": ["`hash mod P`, then a table", "node-11 takes 90 of 1,000", "8,955 keys from 10 nodes"],
         "show": BASE + ["board"], "set": BOARD0, "links": {M_A: "hide", M_C: "hide", B_A: "hide"},
         "code": {"title": "Placement.kt", "lines": cut("place",
             "val target = partitionCount / nodes.size",
             "while (counts.getValue(node) < target) {",
             "  val donor = counts.entries...",
             "  val p = owner.indices.last {",
             "    owner[it] == donor }",
             "  owner[p] = node",
             "  moved += p",
             "}")},
         "beats": [
             {"say": "So Leo changes the plan. He hangs 1,000 fixed hooks, and a coat never changes its hook.",
              "voice": "So Leo changes the plan. He hangs one thousand fixed hooks, and a coat never changes its hook.",
              "mark": ["rail"], "notes": [["top", "ticket mod 1,000: the hook", "plain"]]},
             {"say": "His board says which clerk owns which hooks: 100 hooks for each clerk.",
              "voice": "His board says which clerk owns which hooks: one hundred hooks for each clerk.",
              "mark": ["board"], "notes": [["left", "the board: hook to clerk", "sand"]]},
             {"say": "In the code, a hook is a partition, and the board is the table from partition to node.",
              "mark": ["board"]},
             {"say": "Clerk C takes whole hooks from the busiest clerks, until it holds 1,000 divided by 11, rounded down: 90.",
              "voice": "Clerk C takes whole hooks from the busiest clerks, until it holds one thousand divided by eleven, rounded down: ninety.",
              "mark": ["cc"], "line": [0, 1, 2, 3, 4, 5], "set": BOARD1,
              "move": [[B_C, "write", 0], [B_C, "write", 400], [B_C, "write", 800]]},
             {"say": "Only the coats of those 90 hooks move: 8,955 coats, from all ten old clerks.",
              "voice": "Only the coats of those ninety hooks move: eight thousand nine hundred fifty-five coats, from all ten old clerks.",
              "mark": ["cc"], "set": BOARD1, "notes": [["right", "8,955 coats, 10 senders", "mint"]]},
         ]},
        {"part": 1, "title": "Copy first, then switch the board, then drop",
         "chips": ["A partition: a set of files", "The old owner serves during the copy", "The map switches once"],
         "flat": {"svg": SEQ_MOVE},
         "beats": [
             {"say": "How does one hook move? Clerk B copies hook 199 to clerk C.",
              "voice": "How does one hook move? Clerk B copies hook one hundred ninety-nine to clerk C.",
              "n": 1, "hi": ["m0"]},
             {"say": "During the copy, clerk B still serves the guests of that hook.",
              "n": 2, "hi": ["m1"]},
             {"say": "Then Leo's board names clerk C as the new owner.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Last, clerk B drops its old copy. In a real store, a partition is a set of files, so it is a good unit to move.",
              "n": 5, "hi": ["m4"]},
         ]},
        {"part": 1, "title": "Four hundred eighty hooks divide evenly",
         "chips": ["Busiest node: P/N rounded up", "480 even on 5, 32, 40, 48, 96", "512 on 96: 1.13 times"],
         "show": BASE + ["board"], "set": BOARD1, "links": HIDE_ALL,
         "code": {"title": "Output of PartitionCountDemo", "lines": cut("box2",
             "480      5         96 to 96",
             "480     13         36 to 37",
             "480     96          5 to 5",
             "512     32         16 to 16",
             "512     96          5 to 6",
             "...1.13")},
         "beats": [
             {"say": "Redis Cluster uses this design with 16,384 hooks. Notion runs 480 logical shards on PostgreSQL.",
              "voice": "Redis Cluster uses this design with sixteen thousand three hundred eighty-four hooks. Notion runs four hundred eighty logical shards on Postgres.",
              "mark": ["rail"], "notes": [["top", "Notion: 480 shards", "plain"]]},
             {"say": "Why 480? With P hooks on N clerks, the busiest clerk holds P divided by N, rounded up.",
              "voice": "Why four hundred eighty? With P hooks on N clerks, the busiest clerk holds P divided by N, rounded up.",
              "mark": ["board"]},
             {"say": "The demo showed 480 spread evenly on each clerk count but 13.",
              "voice": "The demo showed four hundred eighty spread evenly on each clerk count but thirteen.",
              "mark": ["board"], "line": [0, 1, 2], "notes": [["top", "480: even, but on 13", "mint"]]},
             {"say": "With 512 hooks on 96 clerks, some clerks held 5 and some held 6. The busiest carried 1.13 times the average.",
              "voice": "With five hundred twelve hooks on ninety-six clerks, some clerks held five and some held six. The busiest carried one point one three times the average.",
              "mark": ["cb"], "line": [4, 5], "notes": [["top", "512 on 96: 1.13 times", "danger"]]},
             {"say": "When Notion went from 32 to 96 machines, whole shards moved, and the count of 480 stayed.",
              "voice": "When Notion went from thirty-two to ninety-six machines, whole shards moved, and the count of four hundred eighty stayed.",
              "mark": ["cc"], "move": [[B_C, "write", 0], [B_C, "write", 400]]},
         ]},
        {"part": 1, "title": "The count of hooks is fixed forever",
         "chips": ["P is chosen one time", "12 partitions, 13 nodes", "A new P moves most keys"],
         "callout": ["insight", "Rule", "Choose P one time, for the size in some years, with many divisors."],
         "show": BASE + ["board"], "set": BOARD1, "links": HIDE_ALL,
         "code": {"title": "Output of PartitionCountDemo", "lines": cut("box2",
             "12      5          2 to 3",
             "12     13          0 to 1",
             "...<- some nodes hold nothing")},
         "beats": [
             {"say": "The price is the count. Leo chooses it one time, when he builds the rail.",
              "mark": ["rail"]},
             {"say": "With 12 hooks, a thirteenth clerk holds nothing. More clerks then do not help.",
              "voice": "With twelve hooks, a thirteenth clerk holds nothing. More clerks then do not help.",
              "mark": ["cc"], "line": [1, 2], "set": {"cc": {"sleep": True}}, "notes": [["right", "13th clerk: no hook", "danger"]]},
             {"say": "A new count changes ticket modulo P for most coats. That is a full move of the data.",
              "mark": ["rail"], "notes": [["top", "new P: full move", "danger"]]},
             {"say": "So choose the count for the size of the system in some years, with many divisors. But what if nobody knows the size?",
              "mark": ["board"], "notes": [["top", "many divisors, years ahead", "mint"]]},
         ]},
        # ================= part 3: ranges split as they grow
        {"part": 2, "title": "A full stretch of the rail splits",
         "chips": ["`DynamicRanges.insert`", "Split at the median key", "A split moves no data"],
         "show": BASE, "set": {"rail": {"coats": COATS, "signs": ["1", "2"]}}, "links": HIDE_ALL,
         "code": {"title": "DynamicRanges.kt", "lines": cut("ranges",
             "val range = rangeOf(key)",
             "range.keys += key",
             "if (range.keys.size <= maxKeys) return",
             "val median = range.keys.elementAt(",
             "  range.keys.size / 2)",
             "val upper = Range(median, range.node)",
             "byStart[median] = upper")},
         "beats": [
             {"say": "Some stores keep the coats in ticket order, in stretches of the rail. In the code, a stretch is a key range.",
              "mark": ["rail"], "notes": [["top", "a stretch: a key range", "sand"]]},
             {"say": "Nobody knows ahead how full a stretch gets. So the count of stretches cannot be fixed.",
              "mark": ["rail"]},
             {"say": "Each new coat goes into its stretch. When a stretch passes its limit, it splits at its middle coat.",
              "mark": ["rail"], "line": [0, 1, 2, 3, 4], "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}},
              "notes": [["top", "split at the median key", "plain"]]},
             {"say": "MongoDB uses a limit of 128 megabytes for a range by default.",
              "voice": "MongoDB uses a limit of one hundred twenty-eight megabytes for a range by default.",
              "mark": ["rail"], "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}},
              "notes": [["top", "MongoDB: 128 MB ranges", "plain"]]},
             {"say": "A split moves no coat to another clerk. It only makes a new unit that a clerk can take whole.",
              "mark": ["cc"], "line": [5, 6], "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}},
              "move": [[B_C, "write", 0]], "links": {B_C: "solid"}},
         ]},
        {"part": 2, "title": "New coats in time order hit the last stretch",
         "chips": ["Ranges follow the data", "Cassandra: 16 tokens a node", "Time-ordered keys: the last range"],
         "show": BASE, "set": {"rail": {"coats": COATS, "signs": ["1", "2", "3"]}}, "links": HIDE_ALL,
         "code": {"title": "RebalanceTest.kt", "lines": cut("test",
             "a range splits at its median",
             "  when it passes maxKeys",
             "the number of ranges follows",
             "  the amount of data",
             "time-ordered keys always land",
             "  in the last range, however often it splits",
             "a new node takes whole ranges")},
         "beats": [
             {"say": "The lab tests check this. A small table has a few ranges, and a big table has thousands.",
              "mark": ["rail"], "line": [0, 1, 2, 3]},
             {"say": "But if each new ticket number is higher than all others, each new coat lands on the last stretch.",
              "mark": ["rail"], "line": [4, 5],
              "set": {"rail": {"coats": ["navy", "red", ["camel", "mark"], ["grey", "mark"]], "signs": ["1", "2", "3"]}},
              "notes": [["top", "time order: the last range", "danger"]]},
             {"say": "A split only makes a new last stretch, and the next coat goes there too.",
              "mark": ["rail"],
              "set": {"rail": {"coats": ["navy", "red", "camel", ["grey", "mark"]], "signs": ["1", "2", "3"]}}},
             {"say": "Cassandra takes a third path. Each node has 16 tokens, so 10 nodes make 160 ranges.",
              "voice": "Cassandra takes a third path. Each node has sixteen tokens, so ten nodes make one hundred sixty ranges.",
              "mark": ["cc"], "line": [6]},
             {"say": "The balancer of MongoDB moves ranges when the shards differ too much. Each shard takes part in one migration at a time.",
              "mark": ["leo"], "notes": [["top", "one migration per shard", "mint"]]},
         ]},
        # ================= part 4: automatic moves can cascade
        {"part": 3, "title": "One hot hook overloads clerk B",
         "chips": ["Heartbeats, a failure detector", "880 a node, a limit of 1,000", "node-3 carries 1,320"],
         "show": BASE + ["gauge"], "set": {"gauge": {"value": 0.88}}, "links": HIDE_ALL,
         "code": {"title": "Output of CascadeDemo", "lines": cut("box4",
             "automatic: move a dead node's partitions...",
             "  second 0: node-1=880 node-2=880 ...",
             "  ...served 4,400 of 4,400 a second",
             "  second 1: ... node-3=1320 ...",
             "  ...served 4,520 of 4,840 a second")},
         "beats": [
             {"say": "Leo can let a program decide each move alone. In the code, that program is the rebalancer.",
              "mark": ["leo"]},
             {"say": "Each clerk sends a heartbeat at a fixed interval: a short message that says I am alive.",
              "mark": ["cb"]},
             {"say": "A failure detector watches the heartbeats. When the heartbeats of a clerk are late, it calls that clerk dead.",
              "mark": ["leo"]},
             {"say": "On another day, five clerks each carry 880 requests a second, against a limit of 1,000.",
              "voice": "On another day, five clerks each carry eight hundred eighty requests a second, against a limit of one thousand.",
              "mark": ["gauge"], "line": [0, 1, 2], "notes": [["top", "880 against 1,000", "plain"]]},
             {"say": "At second 1, hook 7 at clerk B gets a busy shop, and jumps to 660. Clerk B now carries 1,320.",
              "voice": "At second one, hook seven at clerk B gets a busy shop, and jumps to six hundred sixty. Clerk B now carries one thousand three hundred twenty.",
              "mark": ["cb"], "line": [3, 4], "set": {"gauge": {"value": 1}}, "notes": [["top", "clerk B: 1,320", "danger"]]},
             {"say": "Clerk B answers late, and its heartbeats are late too. Make a guess: what does the rebalancer do?",
              "mark": ["cb"], "set": {"gauge": {"value": 1}}},
         ]},
        {"part": 3, "title": "The automatic fix spreads the overload",
         "chips": ["Partitions go to busy nodes", "4,520, then 4,000, then 0", "A cascading failure"],
         "show": BASE + ["gauge"], "set": {"gauge": {"value": 1}}, "links": HIDE_M,
         "code": {"title": "Output of CascadeDemo", "lines": cut("box4",
             "  second 2: node-1=1100 node-2=1540 ...",
             "  ...served 4,000 of 4,840 a second",
             "  second 3: no nodes left",
             "  ...served 0 of 4,840 a second")},
         "beats": [
             {"say": "The detector calls clerk B dead. The rebalancer gives its hooks to the other clerks, who were busy already.",
              "mark": ["cb"], "dim": ["cb"], "move": [[B_A, "write", 0], [B_C, "write", 0], [B_A, "write", 500], [B_C, "write", 500]]},
             {"say": "Now they pass 1,000 too. At second 2, the cluster served 4,000 requests.",
              "voice": "Now they pass one thousand too. At second two, the cluster served four thousand requests.",
              "mark": ["ca", "cc"], "dim": ["cb"], "line": [0, 1], "notes": [["top", "second 2: 4,000 served", "danger"]]},
             {"say": "The detector calls them dead too. At second 3, no clerk is left, and the cluster served 0.",
              "voice": "The detector calls them dead too. At second three, no clerk is left, and the cluster served zero.",
              "mark": ["gauge"], "dim": ["cb", "ca", "cc"], "line": [2, 3], "notes": [["top", "second 3: 0 served", "danger"]]},
             {"say": "That is a cascading failure: the fix spreads the overload.",
              "mark": ["gauge"], "dim": ["cb", "ca", "cc"], "notes": [["top", "a cascading failure", "sand"]]},
         ]},
        {"part": 3, "title": "Leo approves each move, and the cloakroom stays open",
         "chips": ["An alert to a person", "4,520 of 4,840 each second", "Move before the peak"],
         "callout": ["warn", "Rule", "Let a person approve a move that a failure detector starts."],
         "show": BASE, "links": HIDE_ALL,
         "code": {"title": "Output of CascadeDemo", "lines": cut("box4",
             "manual: alert a person, move nothing",
             "  second 1: ... node-3=1320 ...",
             "  ...served 4,520 of 4,840 a second",
             "  second 2: ... node-3=1320 ...",
             "  ...served 4,520 of 4,840 a second",
             "  second 3: ... node-3=1320 ...",
             "  ...served 4,520 of 4,840 a second")},
         "beats": [
             {"say": "Now run the same day again. The detector only sends an alert to Leo, and nothing moves.",
              "mark": ["leo"], "line": [0], "notes": [["top", "an alert to a person", "mint"]]},
             {"say": "Clerk B stays slow, but the cluster served 4,520 of 4,840 requests in each second.",
              "voice": "Clerk B stays slow. But in each second, the cluster served four thousand five hundred twenty of four thousand eight hundred forty requests.",
              "mark": ["cb"], "line": [1, 2, 3, 4, 5, 6], "notes": [["top", "4,520 in each second", "mint"]]},
             {"say": "Dynamo, the Amazon design of 2007, did the same. An administrator adds or removes a node with a command.",
              "voice": "Dynamo, the Amazon design of two thousand seven, did the same. An administrator adds or removes a node with a command.",
              "mark": ["leo"]},
             {"say": "A big sale is a peak that you can see. Before it, move the hooks by hand while the cloakroom is quiet.",
              "mark": ["board"], "add": ["board"], "set": BOARD1},
             {"say": "Hooks move, so the board changes. How does Mia find her coat now?",
              "mark": ["mia"], "add": ["board"]},
         ]},
        # ================= part 5: MOVED and ASK
        {"part": 4, "title": "Mia keeps her own copy of the board",
         "chips": ["Any node, a router, or the client", "Cassandra, `mongos`, Redis Cluster", "Each copy goes stale"],
         "show": BASE + ["card"], "set": {"card": {"rows": ["slot 0: A", "", ""]}}, "links": {B_A: "hide", B_C: "hide", M_C: "hide"},
         "beats": [
             {"say": "Somebody must hold the map. A store can do it in three ways.",
              "mark": ["rail"]},
             {"say": "Mia can ask any clerk, and that clerk sends the request to the owner. Cassandra works this way.",
              "mark": ["ca"], "move": [[M_A, "req", 0]]},
             {"say": "She can ask a router that knows the map and holds no coats. MongoDB has mongos.",
              "voice": "She can ask a router that knows the map and holds no coats. MongoDB has mongos.",
              "mark": ["mia"], "notes": [["top", "a router: mongos", "plain"]]},
             {"say": "Or she keeps her own copy and goes straight to the owner. In the code, Mia is a Redis Cluster client.",
              "mark": ["card"], "move": [[M_A, "req", 0], [M_A, "back", 1100, "back"]], "notes": [["left", "Mia: the client", "sand"]]},
             {"say": "Her copy says hook 0 is at clerk A. But each copy goes stale when a hook moves.",
              "voice": "Her copy says hook zero is at clerk A. But each copy goes stale when a hook moves.",
              "mark": ["card"], "notes": [["top", "slot 0: A, for now", "plain"]]},
         ]},
        {"part": 4, "title": "Ask her, just this once: ASK",
         "chips": ["`ASK 0 C`, then `ASKING`", "One request to the new node", "The client map stays on A"],
         "show": BASE + ["card"], "set": {"card": {"rows": ["slot 0: A", "", ""]}}, "links": {B_A: "hide", B_C: "hide"},
         "code": {"title": "Output of RedirectDemo", "lines": cut("box5 run_redirect",
             "slot 0 starts moving to C;",
             "  pay-103 has been copied",
             "GET pay-103 -> A: ASK 0 C",
             "  -> ASKING, C: \"value of pay-103\"",
             "  (client map: slot 0 on A)",
             "GET pay-117 -> A: \"value of pay-117\"")},
         "beats": [
             {"say": "Now Leo moves hook 0 from clerk A to clerk C. Coat pay-103 goes first.",
              "voice": "Now Leo moves hook zero from clerk A to clerk C. Coat pay one hundred three goes first.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "Mia asks clerk A for pay-103. Clerk A says: ask clerk C, just this once.",
              "voice": "Mia asks clerk A for pay one hundred three. Clerk A says: ask clerk C, just this once.",
              "mark": ["ca"], "line": [2], "move": [[M_A, "req", 0], [M_A, "back", 1100, "back"]],
              "notes": [["left", "ASK 0 C", "plain"]]},
             {"say": "In Redis, that answer is ASK, with the hook and the new node.",
              "mark": ["ca"], "line": [2]},
             {"say": "Mia says ASKING to clerk C, then asks for the coat, and gets it.",
              "voice": "Mia says asking to clerk C, then asks for the coat, and gets it.",
              "mark": ["cc"], "line": [3], "move": [[M_C, "req", 0], [M_C, "back", 1100, "back"]],
              "notes": [["right", "ASKING, then GET", "plain"]]},
             {"say": "She does not change her board, because most coats of hook 0 are still at clerk A.",
              "voice": "She does not change her board, because most coats of hook zero are still at clerk A.",
              "mark": ["card"], "line": [4, 5], "notes": [["top", "the map stays on A", "mint"]]},
         ]},
        {"part": 4, "title": "After the move, MOVED corrects the board",
         "chips": ["`MOVED 0 C`", "The client updates its map", "At most one extra hop"],
         "flat": {"svg": SEQ_REDIR},
         "code": {"title": "Redirects.kt", "lines": cut("redir",
             "is Reply.Value -> return reply.value",
             "is Reply.Moved -> {",
             "  slotMap[reply.slot] = reply.node",
             "  node = reply.node",
             "is Reply.Ask -> {",
             "  node = reply.node",
             "  asking = true")},
         "beats": [
             {"say": "Here is the order. During the move, A answers ASK, and C gives the coat after ASKING.",
              "voice": "Here is the order. During the move, A answers ask, and C gives the coat after asking.",
              "n": 4, "hi": ["m1", "m2", "m3"], "line": [4, 5, 6]},
             {"say": "Then the move ends, and clerk C owns hook 0. Mia asks clerk A again.",
              "voice": "Then the move ends, and clerk C owns hook zero. Mia asks clerk A again.",
              "n": 5, "hi": ["m4"]},
             {"say": "Clerk A answers MOVED 0 C: the hook lives there now.",
              "voice": "Clerk A answers moved, zero, C: the hook lives there now.",
              "n": 6, "hi": ["m5"], "line": [1]},
             {"say": "Mia corrects her board, and her next reads go straight to clerk C.",
              "n": 8, "hi": ["m6", "m7"], "line": [2, 3]},
             {"say": "In the code, MOVED writes the new node into the slot map, and ASK changes only the next node. A stale map costs one extra hop.",
              "voice": "In the code, moved writes the new node into the slot map, and ask changes only the next node. A stale map costs one extra hop.",
              "n": 8, "line": [1, 2, 4, 5]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "13 of 15 tests fail, then 15 pass", "Three files to write"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest box5 run_redirect",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.shard.l03.*'",
             "15 tests completed, 13 failed",
             "labs/sim/src/main/kotlin/sfz/shard/l03/Placement.kt",
             "labs/sim/src/main/kotlin/sfz/shard/l03/DynamicRanges.kt",
             "labs/sim/src/main/kotlin/sfz/shard/l03/Redirects.kt",
             "RedirectsTest > a key that has already moved is reached...",
             "BUILD SUCCESSFUL in 15s",
             "./gradlew :sim:demo -Pmain=sfz.shard.l03.demo.RedirectDemoKt",
             "GET pay-103 -> A: MOVED 0 C -> C: \"value of pay-103\"")}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, run the tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, 13 of the 15 tests failed at first.",
              "voice": "On the test Mac, thirteen of the fifteen tests failed at first.",
              "line": [2]},
             {"say": "Write `addNode` in `Placement.kt`, and `insert` in `DynamicRanges.kt`. Then write `get` in `Redirects.kt`.",
              "voice": "Write add node in placement dot K T, and insert in dynamic ranges dot K T. Then write get in redirects dot K T.",
              "line": [3, 4, 5]},
             {"say": "With the reference answer, all 15 tests passed in 15 seconds.",
              "voice": "With the reference answer, all fifteen tests passed in fifteen seconds.",
              "line": [6, 7]},
             {"say": "Last, run the redirect demo, and mark each line where the client map changes.",
              "line": [8, 9]},
         ]},
        {"part": 4, "title": "The cloakroom serves again, and Mia's board says C",
         "chips": ["Fixed partitions or ranges", "A person approves moves", "Count MOVED replies"],
         "show": BASE + ["card", "board"], "set": dict({"card": {"rows": ["slot 0: C", "", ""]}}, **BOARD1),
         "links": {B_A: "hide", B_C: "hide", M_A: "hide"},
         "beats": [
             {"say": "Back at the cloakroom. Clerk C holds its fair share of whole hooks, and the guests did not wait for a full move.",
              "mark": ["cc"], "notes": [["top", "only the fair share moved", "mint"]]},
             {"say": "Leo approves each move, and Mia's board says clerk C. Her reads go straight there.",
              "mark": ["card"], "move": [[M_C, "req", 0], [M_C, "back", 1100, "back"]]},
             {"say": "In your code, find the place of the map: in each node, in a router, or in your client.",
              "mark": ["mia"], "notes": [["left", "where is your map?", "sand"]]},
             {"say": "In a Redis Cluster client, count the MOVED and ASK replies. A steady stream of MOVED means that the map does not refresh.",
              "voice": "In a Redis Cluster client, count the moved and ask replies. A steady stream of moved replies means that the map does not refresh.",
              "mark": ["card"], "notes": [["top", "count the MOVED replies", "mint"]]},
             {"say": "Before you create a sharded table, choose its partition count for the size in some years, with many divisors.",
              "mark": ["board"], "notes": [["top", "a count with many divisors", "mint"]]},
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
                if w.lower() not in {"nothing", "thing", "string", "sharding", "hashing", "ring", "during", "cascading", "asking"}:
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
    out = ROOT / "content/story/shard-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
